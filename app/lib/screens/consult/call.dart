import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'package:livekit_client/livekit_client.dart' hide ConnectionState;
import 'package:material_ui/material_ui.dart';

import '../../api.dart';
import '../../state.dart';
import '../../widgets/common.dart';

/// The audio and video of one call, so tests can stand in for the media server.
abstract class CallMedia extends ChangeNotifier {
  bool get connected;
  Future<void> connect(Map<String, dynamic> ticket);
  Future<void> setMicrophone(bool on);
  Future<void> setCamera(bool on);
  Future<void> leave();

  /// The other side's picture, or null while there is none.
  Widget? remoteVideo();
}

class LiveKitMedia extends CallMedia {
  Room? _room;

  @override
  bool get connected => _room?.connectionState.name == 'connected';

  @override
  Future<void> connect(Map<String, dynamic> ticket) async {
    await leave();
    final room = Room(roomOptions: const RoomOptions(adaptiveStream: true, dynacast: true));
    _room = room;
    room.addListener(notifyListeners);
    final ice = [
      for (final s in (ticket['ice_servers'] as List? ?? const []).cast<Map<String, dynamic>>())
        RTCIceServer(
          urls: (s['urls'] as List).cast<String>(),
          username: s['username'] as String,
          credential: s['credential'] as String,
        ),
    ];
    await room.connect(
      '${ticket['url']}',
      '${ticket['token']}',
      connectOptions: ice.isEmpty
          ? const ConnectOptions()
          : ConnectOptions(rtcConfiguration: RTCConfiguration(iceServers: ice)),
    );
    await room.startAudio();
    // a live-session viewer publishes nothing; every other ticket has no `host` key
    if (ticket['host'] != false) await room.localParticipant?.setMicrophoneEnabled(true);
    if (ticket['video'] == true) await room.localParticipant?.setCameraEnabled(true);
    notifyListeners();
  }

  @override
  Future<void> setMicrophone(bool on) async => _room?.localParticipant?.setMicrophoneEnabled(on);

  @override
  Future<void> setCamera(bool on) async => _room?.localParticipant?.setCameraEnabled(on);

  @override
  Widget? remoteVideo() {
    for (final person in _room?.remoteParticipants.values ?? const <RemoteParticipant>[]) {
      for (final publication in person.videoTrackPublications) {
        final track = publication.track;
        if (track != null && publication.subscribed && !publication.muted) return VideoTrackRenderer(track);
      }
    }
    return null;
  }

  @override
  Future<void> leave() async {
    final room = _room;
    if (room == null) return;
    _room = null;
    room.removeListener(notifyListeners);
    await room.disconnect();
    await room.dispose();
    notifyListeners();
  }
}

final callMediaProvider = Provider<CallMedia Function()>((ref) => LiveKitMedia.new);

/// Join, mute, camera and leave. The money is the server's business: it counts only what the media server confirms.
class CallPanel extends ConsumerStatefulWidget {
  const CallPanel({super.key, required this.sessionId, required this.video});

  final String sessionId;
  final bool video;

  @override
  ConsumerState<CallPanel> createState() => _CallPanelState();
}

class _CallPanelState extends ConsumerState<CallPanel> with Busy {
  late final CallMedia _media = ref.read(callMediaProvider)();
  bool _mic = true, _camera = true, _recording = false;

  @override
  void initState() {
    super.initState();
    _media.addListener(_changed);
  }

  void _changed() {
    if (mounted) setState(() {});
  }

  @override
  void dispose() {
    _media.removeListener(_changed);
    // leaving the screen (or the session ending) hangs up
    _media.leave().catchError((_) {});
    super.dispose();
  }

  Future<bool> _consent() async {
    final l = context.l;
    return await showDialog<bool>(
          context: context,
          builder: (dialog) => AlertDialog(
            title: Text(l.recordingTitle),
            content: Text(l.recordingNotice),
            actions: [
              TextButton(onPressed: () => Navigator.pop(dialog, false), child: Text(l.cancel)),
              FilledButton(onPressed: () => Navigator.pop(dialog, true), child: Text(l.recordingAgree)),
            ],
          ),
        ) ??
        false;
  }

  Future<void> _join() => run(() async {
    final api = ref.read(apiProvider);
    final path = '/sessions/${widget.sessionId}/rtc-token';
    Map<String, dynamic> ticket;
    try {
      ticket = await api.write(path, const {});
    } on ApiException catch (e) {
      if (e.code != 'recordingConsentNeeded' || !mounted) rethrow;
      if (!await _consent()) return;
      ticket = await api.write(path, const {'recording_consent': true});
    }
    try {
      await _media.connect(ticket);
    } catch (_) {
      await _media.leave();
      throw ApiException('callFailed');
    }
    if (mounted) {
      setState(() {
        _mic = _camera = true;
        _recording = ticket['recording'] == true;
      });
    }
  });

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final on = _media.connected;
    final picture = widget.video && on ? _media.remoteVideo() : null;
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(8),
        child: Column(
          children: [
            if (picture != null) SizedBox(height: 220, width: double.infinity, child: picture),
            Semantics(
              liveRegion: true,
              child: Text(
                busy ? l.callConnecting : (on ? l.callJoined : l.callBillingNote),
                textAlign: TextAlign.center,
                style: context.text.bodySmall,
              ),
            ),
            if (on && _recording) Text(l.recordingNotice, textAlign: TextAlign.center, style: context.text.bodySmall),
            const SizedBox(height: 4),
            Wrap(
              alignment: WrapAlignment.center,
              crossAxisAlignment: WrapCrossAlignment.center,
              spacing: 8,
              runSpacing: 4,
              children: [
                if (!on)
                  FilledButton.icon(
                    onPressed: busy ? null : _join,
                    icon: Icon(widget.video ? Icons.videocam : Icons.call),
                    label: Text(l.joinCall),
                  )
                else ...[
                  IconButton.filledTonal(
                    tooltip: _mic ? l.muteMic : l.unmuteMic,
                    icon: Icon(_mic ? Icons.mic : Icons.mic_off),
                    onPressed: () => run(() async {
                      await _media.setMicrophone(!_mic);
                      setState(() => _mic = !_mic);
                    }),
                  ),
                  if (widget.video)
                    IconButton.filledTonal(
                      tooltip: _camera ? l.cameraOff : l.cameraOn,
                      icon: Icon(_camera ? Icons.videocam : Icons.videocam_off),
                      onPressed: () => run(() async {
                        await _media.setCamera(!_camera);
                        setState(() => _camera = !_camera);
                      }),
                    ),
                  OutlinedButton.icon(
                    onPressed: () => run(_media.leave),
                    icon: const Icon(Icons.call_end),
                    label: Text(l.leaveCall),
                  ),
                ],
              ],
            ),
          ],
        ),
      ),
    );
  }
}
