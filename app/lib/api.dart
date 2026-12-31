import 'dart:convert';
import 'dart:typed_data';

import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

import 'form_model.dart';

/// Same origin on the web; the Android build passes --dart-define=API_BASE=https://domain/api/v1.
const apiBase = String.fromEnvironment('API_BASE', defaultValue: '/api/v1');

class ApiException implements Exception {
  ApiException(this.code, [this.status = 0, this.field]);

  /// The part of a plan that a validation error names, when it names one.
  final String? field;

  /// A translation key when the server sends one, otherwise 'offline' or 'somethingWrong'.
  final String code;
  final int status;

  @override
  String toString() => 'ApiException($code, $status)';
}

class Api {
  Api(this.prefs, {http.Client? client, String base = apiBase})
    : client = client ?? http.Client(),
      base = base.startsWith('http') ? base : Uri.base.resolve(base).toString();

  final SharedPreferences prefs;
  final http.Client client;
  final String base;

  /// Called after each sign-in (a purchase may be waiting for an account).
  void Function()? onSignedIn;

  /// A token belongs to the server that gave it and is never sent to another. (One saved before this was noted has
  /// no address, and is the built-in server's.)
  bool get _ours => (prefs.getString('tokenServer') ?? base) == base;
  String? get token => _ours ? prefs.getString('token') : null;
  bool get signedIn => _ours && (prefs.getBool('signedIn') ?? false);

  Future<void> _keep(Object token) async {
    await prefs.setString('tokenServer', base);
    await prefs.setString('token', token as String);
  }

  Uri uri(String path, [Map<String, String>? query]) => Uri.parse('$base$path').replace(queryParameters: query);

  Future<Map<String, dynamic>> _send(
    String method,
    String path, {
    Object? body,
    Map<String, String>? query,
    bool auth = false,
  }) async => _decode(await _raw(method, path, body: body, query: query, auth: auth));

  Map<String, dynamic> _decode(http.Response response) {
    final text = utf8.decode(response.bodyBytes);
    return text.isEmpty ? {} : jsonDecode(text) as Map<String, dynamic>;
  }

  Future<http.Response> _raw(
    String method,
    String path, {
    Object? body,
    Map<String, String>? query,
    String? key,
    Uint8List? bytes,
    String? contentType,
    bool auth = false,
    bool retried = false,
  }) async {
    if (auth && token == null) await _guest();
    final request = http.Request(method, uri(path, query));
    if (body != null) {
      request.headers['content-type'] = 'application/json';
      request.body = jsonEncode(body);
    }
    if (bytes != null) {
      request.headers['content-type'] = contentType ?? 'application/octet-stream';
      request.bodyBytes = bytes;
    }
    if (key != null) request.headers['idempotency-key'] = key;
    final sent = token, account = signedIn;
    if (sent != null) request.headers['authorization'] = 'Bearer $sent';
    http.Response response;
    try {
      response = await http.Response.fromStream(await client.send(request).timeout(const Duration(seconds: 60)));
    } catch (_) {
      throw ApiException('offline');
    }
    if (response.statusCode == 401 && auth && !retried) {
      // the token is revoked or expired. A guest carries on as a new guest (another request may have made one
      // already). Somebody with an account is told: the same request as a new guest would act on the wrong account.
      if (token == sent) await _forget(const ['token', 'signedIn']);
      if (account && path != '/me') throw ApiException('signInAgain', 401);
      return _raw(
        method,
        path,
        body: body,
        query: query,
        key: key,
        bytes: bytes,
        contentType: contentType,
        auth: auth,
        retried: true,
      );
    }
    // the request timed out on the way: the same as a lost connection, so it may be sent again as it was
    if (response.statusCode == 408) throw ApiException('offline', 408);
    if (response.statusCode >= 400) {
      Object? detail;
      String? field;
      try {
        detail = (jsonDecode(utf8.decode(response.bodyBytes)) as Map)['detail'];
        if (detail is List) {
          final loc = (detail.first as Map)['loc'] as List;
          if (loc.length > 2 && loc[1] == 'plan') field = '${loc[2]}';
        }
      } catch (_) {}
      throw ApiException(detail is String ? detail : 'somethingWrong', response.statusCode, field);
    }
    return response;
  }

  Future<void> _guest() async {
    final reply = await _send('POST', '/auth/guest');
    await prefs.remove('signedIn');
    await _keep(reply['token'] as Object);
  }

  /// Module B routes: plain reads and writes; [auth] signs the caller in as a guest when needed.
  Future<Map<String, dynamic>> read(String path, {Map<String, String>? query, bool auth = false}) =>
      _send('GET', path, query: query, auth: auth);

  Future<Map<String, dynamic>> write(String path, Object body, {Map<String, String>? query}) =>
      _send('POST', path, body: body, query: query, auth: true);

  /// A purchase: [key] makes a repeated request count once.
  Future<Map<String, dynamic>> order(String path, Object body, String key) async =>
      _decode(await _raw('POST', path, body: body, key: key, auth: true));

  /// A file that needs the sign-in, so a plain link cannot fetch it.
  Future<Uint8List> download(String path, {Map<String, String>? query, bool auth = true}) async =>
      (await _raw('GET', path, query: query, auth: auth)).bodyBytes;

  /// A file sent as the request body, typed by its content type.
  Future<void> upload(String path, Uint8List bytes, String contentType) =>
      _raw('POST', path, bytes: bytes, contentType: contentType, auth: true);

  /// The same, for a route that answers with what it made of the file.
  Future<Map<String, dynamic>> sendFile(String path, Uint8List bytes, String contentType) async =>
      _decode(await _raw('POST', path, bytes: bytes, contentType: contentType, auth: true));

  Future<void> remove(String path) => _send('DELETE', path, auth: true);

  Future<Map<String, dynamic>> put(String path, Object body) => _send('PUT', path, body: body, auth: true);

  /// The chat socket's address; the token goes in the first frame, never in the address.
  Uri socketUri(String path) {
    final http = uri(path);
    return Uri.parse('${http.scheme == 'https' ? 'wss' : 'ws'}://${http.authority}${http.path}');
  }

  Future<Uri> matchingPdfUri(String id, String lang) async {
    final reply = await read('/matching/$id/pdf-key', auth: true);
    return uri('/matching/$id/pdf', {'lang': lang, 'key': reply['key'] as String});
  }

  Future<List<Map<String, dynamic>>> searchPlaces(String q, String lang) async {
    final reply = await _send('POST', '/places/search', query: {'q': q, 'lang': lang});
    return (reply['results'] as List).cast<Map<String, dynamic>>();
  }

  Future<Map<String, dynamic>> preview(Map<String, dynamic> birth) =>
      _send('POST', '/charts/preview', body: {'birth': birth});

  Future<String> createKundli(Map<String, dynamic> body) async {
    final reply = await _send('POST', '/kundli', body: body, auth: true);
    return reply['id'] as String;
  }

  Future<void> chooseTopic(String id, int question, String topic) =>
      _send('POST', '/kundli/$id/questions/$question/topic', body: {'topic': topic}, auth: true);

  /// The last copy of each report stays on the device, so it can be read offline.
  /// Questions about past periods with the answers given so far (S8).
  Future<Map<String, dynamic>> pastPeriods(String id) => _send('GET', '/kundli/$id/past-periods', auth: true);

  /// [happened] null takes the answer back.
  Future<Map<String, dynamic>> answerPastPeriod(String id, String period, bool? happened) => _send(
    'PUT',
    '/kundli/$id/past-periods',
    body: {
      'answers': {period: happened},
    },
    auth: true,
  );

  Future<Map<String, dynamic>> kundli(String id) async {
    try {
      final document = await _send('GET', '/kundli/$id', auth: true);
      await keep('doc_$id', jsonEncode(document));
      return document;
    } on ApiException catch (e) {
      final cached = prefs.getString('doc_$id');
      if (cached != null && (e.code == 'offline' || e.status == 404)) {
        return jsonDecode(cached) as Map<String, dynamic>;
      }
      rethrow;
    }
  }

  /// Keeps a copy on the device. When the storage is full, the kundlis opened longest ago make room; if there is
  /// still none, there is simply no copy.
  Future<void> keep(String key, String text) async {
    final opened = [...?prefs.getStringList('docOrder')]..remove(key);
    if (key.startsWith('doc_')) opened.add(key);
    final old = [
      for (final k in prefs.getKeys())
        if (k.startsWith('doc_') && !opened.contains(k)) k,
      ...opened.where((k) => k != key),
    ];
    while (true) {
      try {
        await prefs.setString(key, text);
        await prefs.setStringList('docOrder', opened);
        return;
      } catch (_) {
        if (old.isEmpty) {
          try {
            await prefs.remove(key);
          } catch (_) {}
          return;
        }
        final first = old.removeAt(0);
        opened.remove(first);
        await prefs.remove(first);
      }
    }
  }

  List<Map<String, dynamic>> localKundlis() => [
    for (final key in prefs.getKeys())
      if (key.startsWith('doc_')) jsonDecode(prefs.getString(key)!) as Map<String, dynamic>,
  ];

  Future<List<Map<String, dynamic>>> kundlis() async {
    final local = localKundlis();
    if (token == null) return local;
    try {
      final reply = await _send('GET', '/kundli', auth: true);
      final remote = (reply['kundlis'] as List).cast<Map<String, dynamic>>();
      final ids = remote.map((r) => r['id']).toSet();
      return [...remote, ...local.where((d) => !ids.contains(d['id']))];
    } on ApiException {
      if (local.isEmpty) rethrow;
      return local;
    }
  }

  /// [lang] is the language of the page shown when the server refuses the download.
  Future<Uri> pdfUri(String id, String theme, String lang) async {
    final reply = await _send('GET', '/kundli/$id/pdf-key', auth: true);
    return uri('/kundli/$id/pdf', {'theme': theme, 'lang': lang, 'key': reply['key'] as String});
  }

  Future<Map<String, dynamic>> panchang(double lat, double lon, String lang) =>
      _send('GET', '/panchang/today', query: {'lat': '$lat', 'lon': '$lon', 'lang': lang});

  /// Owner settings the app follows: question limit and free sections.
  /// The income planning projection over the user's own numbers (change order 13, C4.3).
  Future<Map<String, dynamic>> incomePlan(Map<String, dynamic> body) =>
      _send('POST', '/career/income-plan', body: body);

  Future<Map<String, dynamic>> meta() => _send('GET', '/meta');

  Future<List<Map<String, dynamic>>> profiles() async =>
      ((await _send('GET', '/profiles', auth: true))['profiles'] as List).cast<Map<String, dynamic>>();

  /// One profile per name in the account; saving the same name again replaces it.
  Future<void> saveProfile(Map<String, dynamic> profile) async {
    // never over a namesake: two people of one name are two profiles
    final key = profileKey(profile);
    final same = (await profiles()).where((p) => profileKey(p) == key).firstOrNull;
    await writeProfile(same?['id'] as String?, {
      // a replace must not undo what was chosen in the profile editor
      if (same != null) ...{
        'relation': same['relation'] ?? 'self',
        'permission_confirmed': same['permission_confirmed'] ?? false,
        'daily_horoscope': same['daily_horoscope'] ?? false,
      },
      ...profile,
    });
  }

  Future<String> writeProfile(String? id, Map<String, dynamic> profile) async {
    final reply = await _send(
      id == null ? 'POST' : 'PUT',
      id == null ? '/profiles' : '/profiles/$id',
      body: profile,
      auth: true,
    );
    return reply['id'] as String;
  }

  Future<void> deleteProfile(String id) => _send('DELETE', '/profiles/$id', auth: true);

  Future<List<Map<String, dynamic>>> profileHistory(String id) async => _items('/profiles/$id/history');

  Future<List<Map<String, dynamic>>> _items(String path) async =>
      ((await _send('GET', path, auth: true))['items'] as List).cast<Map<String, dynamic>>();

  /// The server fills in the owner's contact address.
  Future<String> privacyText(String lang) async =>
      (await _send('GET', '/privacy', query: {'lang': lang}))['body'] as String;

  Future<void> requestCode(String email) => _send('POST', '/auth/otp/request', body: {'email': email});

  Future<void> _signedInWith(String path, Map<String, dynamic> body) async {
    // the current token (a guest's, or the account to link to) goes along, so the server can join them
    final reply = await _send('POST', path, body: body);
    await _keep(reply['token'] as Object);
    await prefs.setBool('signedIn', true);
    onSignedIn?.call();
  }

  Future<void> verifyCode(String email, String code) =>
      _signedInWith('/auth/otp/verify', {'email': email, 'code': code});

  Future<void> requestPhoneCode(String phone) => _send('POST', '/auth/phone/request', body: {'phone': phone});

  Future<void> verifyPhone(String phone, String code, {bool link = false}) =>
      _signedInWith('/auth/phone/verify', {'phone': phone, 'code': code, 'link': link});

  Future<void> signOut() async {
    try {
      if (token != null) await _send('POST', '/auth/logout', auth: true);
    } finally {
      await _forget(const ['token', 'signedIn', 'exportId']);
      await clearDevice();
    }
  }

  Future<Map<String, dynamic>> me() => _send('GET', '/me', auth: true);

  Future<void> patchMe(Map<String, dynamic> changes) => _send('PATCH', '/me', body: changes, auth: true);

  Future<List<Map<String, dynamic>>> consents() => _items('/me/consents');

  /// Consent is recorded against the notice version the server publishes now.
  Future<void> giveConsent(String purpose) async {
    final notices = (await _send('GET', '/notices'))['items'] as List;
    final notice = notices.cast<Map<String, dynamic>>().firstWhere(
      (n) => n['purpose'] == purpose,
      orElse: () => throw ApiException('unknownNotice'),
    );
    await _send('POST', '/me/consents', body: {'purpose': purpose, 'version': notice['version']}, auth: true);
  }

  /// [erase] also removes the saved profiles and kundlis (storage consent only).
  Future<void> withdrawConsent(String purpose, {bool erase = false}) async {
    await _send('DELETE', '/me/consents/$purpose', query: erase ? {'erase': 'true'} : null, auth: true);
    if (erase) {
      await prefs.remove('exportId');
      await clearDevice();
    }
  }

  Future<void> requestExport() async {
    final reply = await _send('POST', '/me/export', auth: true);
    await prefs.setString('exportId', reply['id'] as String);
  }

  String? get exportId => prefs.getString('exportId');

  /// The zip once it is ready; otherwise the job's status.
  Future<({Uint8List? zip, String status})> export(String id) async {
    final response = await _raw('GET', '/me/export/$id', auth: true);
    if ((response.headers['content-type'] ?? '').startsWith('application/zip')) {
      return (zip: response.bodyBytes, status: 'ready');
    }
    return (zip: null, status: _decode(response)['status'] as String);
  }

  /// Starts the cooling-off. The server keeps everything until then, so the copies on this device can go now.
  Future<void> requestDeletion() async {
    await _send('POST', '/me/delete', auth: true);
    await clearDevice();
  }

  Future<void> cancelDeletion() => _send('DELETE', '/me/delete', auth: true);

  Future<Map<String, dynamic>> notifications(String? cursor) =>
      _send('GET', '/notifications', query: cursor == null ? null : {'cursor': cursor}, auth: true);

  Future<void> markRead(String id) => _send('POST', '/notifications/$id/read', auth: true);

  Future<Map<String, dynamic>> notificationSettings() => _send('GET', '/me/notification-settings', auth: true);

  Future<void> saveNotificationSettings(Map<String, dynamic> settings) =>
      _send('PUT', '/me/notification-settings', body: settings, auth: true);

  Future<void> _forget(List<String> keys) async {
    for (final key in keys) {
      await prefs.remove(key);
    }
  }

  /// Personal copies kept on this device (the sign-in, language and theme stay).
  Future<void> clearDevice() => _forget([
    for (final key in prefs.getKeys())
      if (key.startsWith('doc_') || key == 'docOrder' || key == 'draft' || key == 'people') key,
  ]);

  /// A guest has no account to keep: the server deletes at once.
  Future<void> deleteGuestData() async {
    if (token != null) await _send('DELETE', '/me/data', auth: true);
    await _forget(const ['token', 'exportId']);
    await clearDevice();
  }
}
