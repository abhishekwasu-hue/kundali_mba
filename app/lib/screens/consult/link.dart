import 'dart:async';
import 'dart:collection';
import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:web_socket_channel/web_socket_channel.dart';

import '../../api.dart';

const openStates = {'requested', 'accepted', 'active', 'paused'};

/// The two ends of the chat socket the app needs, so tests can stand in for the server.
abstract class ChatSocket {
  Stream<dynamic> get incoming;
  int? get closeCode;
  void send(String frame);
  void close();
}

class _WebChatSocket implements ChatSocket {
  _WebChatSocket(Uri uri) : _channel = WebSocketChannel.connect(uri) {
    // a failed connection is reported on the stream as well
    _channel.ready.catchError((_) {});
  }

  final WebSocketChannel _channel;

  @override
  Stream<dynamic> get incoming => _channel.stream;
  @override
  int? get closeCode => _channel.closeCode;
  @override
  void send(String frame) => _channel.sink.add(frame);
  @override
  void close() => _channel.sink.close();
}

final chatSocketProvider = Provider<ChatSocket Function(Uri)>((ref) => _WebChatSocket.new);

/// One session as this device sees it: the server's view, the messages, the running cost and the live connection.
/// After a drop it connects again and asks for what it missed; unsent messages go again with the same id.
class ChatLink extends ChangeNotifier {
  ChatLink(this.api, this.id, this.connectSocket);

  final Api api;
  final String id;
  final ChatSocket Function(Uri) connectSocket;

  Map<String, dynamic>? view;
  Object? error;
  final messages = SplayTreeMap<int, Map<String, dynamic>>();
  final pending = <String, String>{}; // client_id -> text
  bool connected = false, typing = false;

  /// The server saw words of distress in what this person wrote.
  bool care = false;
  int billedSeconds = 0, costPaise = 0;
  int? balancePaise, lowSeconds;
  String? failure;

  /// The server warns only once, when the balance turns low; a device that connects later works it out itself, with
  /// the server's default margin.
  static const lowMargin = 120;

  /// The server drops a side it has not heard from for a while.
  static const pingEvery = Duration(seconds: 9);
  int? get lowFor {
    if (lowSeconds != null) return lowSeconds;
    final available = availablePaise, rate = view?['rate_paise'] as int? ?? 0;
    if (state != 'active' || available == null || rate <= 0) return null;
    final left = available * 60 ~/ rate;
    return left < lowMargin ? left : null;
  }

  ChatSocket? _socket;
  StreamSubscription<dynamic>? _frames;
  Timer? _ping, _second, _retry, _typingOff, _poll;
  DateTime? _costAt;
  DateTime _typedAt = DateTime(2000);
  int _attempt = 0, _sent = 0;
  bool _closed = false;

  String get state => '${view?['state'] ?? ''}';
  String get side => '${view?['as'] ?? 'user'}';
  bool get open => openStates.contains(state);

  /// The server's count, carried forward on the device between two of its ticks.
  int get seconds =>
      billedSeconds + (state == 'active' && _costAt != null ? DateTime.now().difference(_costAt!).inSeconds : 0);

  /// What is left to talk with: the wallet plus the part of the hold not yet used.
  int? get availablePaise =>
      balancePaise == null ? null : balancePaise! + (view?['hold_paise'] as int? ?? 0) - costPaise;

  Future<void> start() async {
    await refresh();
    if (_closed || view == null || !open) return;
    _connect();
    _ping = Timer.periodic(pingEvery, (_) => _write({'type': 'ping'}));
    _second = Timer.periodic(const Duration(seconds: 1), (_) {
      if (state == 'active') notifyListeners();
    });
    _poll = Timer.periodic(const Duration(seconds: 20), (_) => refresh());
  }

  Future<void> refresh() async {
    try {
      final next = await api.read('/sessions/$id', auth: true);
      if (_closed) return;
      final resumed = state != 'active' && next['state'] == 'active';
      view = next;
      if (resumed && connected) _resend();
      error = null;
      billedSeconds = next['billed_seconds'] as int? ?? 0;
      costPaise = next['cost_paise'] as int? ?? 0;
      _costAt = DateTime.now();
      if (side == 'user' && open) {
        balancePaise = (await api.read('/me/wallet', auth: true))['balance_paise'] as int?;
      }
      if (!open) await _ended();
    } catch (e) {
      if (view == null) error = e;
    }
    if (!_closed) notifyListeners();
  }

  Future<void> _ended() async {
    _stopLive();
    var cursor = 0;
    while (true) {
      final page = await api.read('/sessions/$id/messages', query: {'cursor': '$cursor'}, auth: true);
      for (final m in (page['items'] as List).cast<Map<String, dynamic>>()) {
        messages[m['seq'] as int] = m;
      }
      final next = page['next_cursor'] as int?;
      if (next == null) return;
      cursor = next;
    }
  }

  /// The last number after which the server should send again: everything missed, and own messages whose
  /// receipts may have changed while the line was down.
  int get _resumeAfter {
    if (messages.isEmpty) return 0;
    final waiting = messages.entries.where((e) => e.value['sender'] == side && e.value['read'] != true);
    return waiting.isEmpty ? messages.lastKey()! : waiting.first.key - 1;
  }

  void _connect() {
    if (_closed || !open) return;
    final socket = connectSocket(api.socketUri('/realtime/sessions/$id'));
    _socket = socket;
    _frames = socket.incoming.listen(
      (frame) => _on(jsonDecode(frame as String) as Map<String, dynamic>),
      onError: (_) => _dropped(socket),
      onDone: () => _dropped(socket),
      cancelOnError: true,
    );
    _write({'type': 'auth', 'token': api.token, 'last_seq': _resumeAfter});
  }

  void _dropped(ChatSocket socket) {
    if (_closed || socket != _socket) return;
    _socket = null;
    connected = false;
    typing = false;
    notifyListeners();
    final code = socket.closeCode;
    // 4401 sign-in refused, 4403/4404 not a participant: trying again would not help
    if (code == 4401) failure = 'signInFirst';
    if (const [4401, 4403, 4404].contains(code) || !open) {
      notifyListeners();
      return;
    }
    // 4429: too much was sent; wait well before coming back. Anything else (a 408 at the handshake too) backs off.
    if (code == 4429) failure = 'rateLimited';
    final wait = code == 4429 ? 30 : [1, 2, 4, 8][_attempt < 3 ? _attempt : 3];
    notifyListeners();
    _attempt++;
    _retry = Timer(Duration(seconds: wait), () async {
      await refresh();
      _connect();
    });
  }

  void _write(Map<String, dynamic> frame) {
    try {
      _socket?.send(jsonEncode(frame));
    } catch (_) {}
  }

  /// The server takes a message once, however often it is sent with the same id.
  void _resend() {
    for (final e in pending.entries) {
      _write({'type': 'message', 'client_id': e.key, 'text': e.value});
    }
  }

  void _on(Map<String, dynamic> frame) {
    switch (frame['type']) {
      case 'state':
        final changed = frame['state'] != state;
        view = {...?view, 'state': frame['state']};
        if (frame['billed_seconds'] != null) _cost(frame);
        if (!connected) {
          connected = true;
          _attempt = 0;
          _resend();
        } else if (changed && state == 'active') {
          _resend(); // written while the session was paused
        }
        if (changed) unawaited(refresh());
      case 'message':
        final seq = frame['seq'] as int;
        messages[seq] = frame;
        if (frame['care'] == true) care = true;
        if (frame['sender'] == side) {
          pending.remove(frame['client_id']);
        } else {
          typing = false;
          if (frame['read'] != true) {
            _write({'type': 'delivered', 'seq': seq});
            _write({'type': 'read', 'seq': seq});
          }
        }
      case 'ack':
        final text = pending.remove(frame['client_id']);
        final seq = frame['seq'] as int;
        if (text != null) {
          messages[seq] = {
            'seq': seq,
            'sender': side,
            'client_id': frame['client_id'],
            'text': text,
            if (frame['held'] == true) 'held': true,
          };
        }
        if (frame['care'] == true) care = true;
      case 'delivered' || 'read':
        for (final e in messages.entries) {
          if (e.key <= (frame['seq'] as int) && e.value['sender'] == side) {
            messages[e.key] = {...e.value, 'delivered': true, if (frame['type'] == 'read') 'read': true};
          }
        }
      case 'typing':
        typing = true;
        _typingOff?.cancel();
        _typingOff = Timer(const Duration(seconds: 4), () {
          typing = false;
          notifyListeners();
        });
      case 'tick':
        _cost(frame);
      case 'extension':
        unawaited(refresh());
      case 'low_balance':
        lowSeconds = frame['seconds_left'] as int?;
      case 'ended':
        _cost(frame);
        view = {...?view, 'state': 'ended', 'end_reason': frame['reason']};
        unawaited(refresh());
      case 'error':
        failure = '${frame['code']}';
        // refused for good; one written during a pause waits for the session to go on
        if (failure != 'sessionNotActive') pending.remove(frame['client_id']);
    }
    notifyListeners();
  }

  void _cost(Map<String, dynamic> frame) {
    billedSeconds = frame['billed_seconds'] as int? ?? billedSeconds;
    costPaise = frame['cost_paise'] as int? ?? costPaise;
    _costAt = DateTime.now();
  }

  void send(String text) {
    final clientId = 'c${DateTime.now().microsecondsSinceEpoch.toRadixString(36)}-${_sent++}';
    pending[clientId] = text;
    failure = null;
    if (connected) {
      _write({'type': 'message', 'client_id': clientId, 'text': text});
    } else {
      unawaited(_post(clientId, text));
    }
    notifyListeners();
  }

  Future<void> _post(String clientId, String text) async {
    try {
      final m = await api.write('/sessions/$id/messages', {'client_id': clientId, 'text': text});
      pending.remove(clientId);
      messages[m['seq'] as int] = m;
      if (m['care'] == true) care = true;
    } on ApiException catch (e) {
      // offline: it stays pending and goes when the socket is back
      if (e.code != 'offline' && !(e.code == 'sessionNotActive' && open)) {
        pending.remove(clientId);
        failure = e.code;
      }
    }
    if (!_closed) notifyListeners();
  }

  /// At most one "typing" every three seconds.
  void typed() {
    if (DateTime.now().difference(_typedAt).inSeconds < 3) return;
    _typedAt = DateTime.now();
    _write({'type': 'typing'});
  }

  /// After a top-up the warning goes; the server sends it again if the balance is still low.
  Future<void> toppedUp() async {
    lowSeconds = null;
    await refresh();
  }

  void _stopLive() {
    for (final t in [_ping, _second, _retry, _typingOff, _poll]) {
      t?.cancel();
    }
    final socket = _socket;
    _socket = null;
    connected = false;
    typing = false;
    _frames?.cancel();
    socket?.close();
  }

  @override
  void dispose() {
    _closed = true;
    _stopLive();
    super.dispose();
  }
}
