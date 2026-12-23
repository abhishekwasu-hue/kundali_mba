import 'dart:convert';

import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

/// Same origin on the web; the Android build passes --dart-define=API_BASE=https://domain/api/v1.
const apiBase = String.fromEnvironment('API_BASE', defaultValue: '/api/v1');

class ApiException implements Exception {
  ApiException(this.code, [this.status = 0]);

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

  String? get token => prefs.getString('token');
  bool get signedIn => prefs.getBool('signedIn') ?? false;

  Uri uri(String path, [Map<String, String>? query]) => Uri.parse('$base$path').replace(queryParameters: query);

  Future<Map<String, dynamic>> _send(
    String method,
    String path, {
    Object? body,
    Map<String, String>? query,
    bool auth = false,
    bool retried = false,
  }) async {
    if (auth && token == null) await _guest();
    final request = http.Request(method, uri(path, query));
    if (body != null) {
      request.headers['content-type'] = 'application/json';
      request.body = jsonEncode(body);
    }
    if (token != null) request.headers['authorization'] = 'Bearer $token';
    http.Response response;
    try {
      response = await http.Response.fromStream(await client.send(request).timeout(const Duration(seconds: 60)));
    } catch (_) {
      throw ApiException('offline');
    }
    if (response.statusCode == 401 && auth && !retried) {
      await prefs.remove('token');
      await prefs.remove('signedIn');
      return _send(method, path, body: body, query: query, auth: auth, retried: true);
    }
    final text = utf8.decode(response.bodyBytes);
    if (response.statusCode >= 400) {
      Object? detail;
      try {
        detail = (jsonDecode(text) as Map)['detail'];
      } catch (_) {}
      throw ApiException(detail is String ? detail : 'somethingWrong', response.statusCode);
    }
    return text.isEmpty ? {} : jsonDecode(text) as Map<String, dynamic>;
  }

  Future<void> _guest() async {
    final reply = await _send('POST', '/auth/guest');
    await prefs.setString('token', reply['token'] as String);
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
  Future<Map<String, dynamic>> kundli(String id) async {
    try {
      final document = await _send('GET', '/kundli/$id', auth: true);
      await prefs.setString('doc_$id', jsonEncode(document));
      return document;
    } on ApiException catch (e) {
      final cached = prefs.getString('doc_$id');
      if (cached != null && (e.code == 'offline' || e.status == 404)) {
        return jsonDecode(cached) as Map<String, dynamic>;
      }
      rethrow;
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

  Future<Uri> pdfUri(String id, String theme) async {
    final reply = await _send('GET', '/kundli/$id/pdf-key', auth: true);
    return uri('/kundli/$id/pdf', {'theme': theme, 'key': reply['key'] as String});
  }

  Future<Map<String, dynamic>> panchang(double lat, double lon, String lang) =>
      _send('GET', '/panchang/today', query: {'lat': '$lat', 'lon': '$lon', 'lang': lang});

  /// Owner settings the app follows: question limit and free sections.
  Future<Map<String, dynamic>> meta() => _send('GET', '/meta');

  Future<Map<String, dynamic>> adminStats() => _send('GET', '/admin/stats', auth: true);

  Future<List<Map<String, dynamic>>> profiles() async =>
      ((await _send('GET', '/profiles', auth: true))['profiles'] as List).cast<Map<String, dynamic>>();

  /// One profile per name in the account; saving the same name again replaces it.
  Future<void> saveProfile(Map<String, dynamic> profile) async {
    final same = (await profiles()).where((p) => p['name'] == profile['name']).firstOrNull;
    await _send(
      same == null ? 'POST' : 'PUT',
      same == null ? '/profiles' : '/profiles/${same['id']}',
      body: profile,
      auth: true,
    );
  }

  /// The server fills in the owner's contact address.
  Future<String> privacyText(String lang) async =>
      (await _send('GET', '/privacy', query: {'lang': lang}))['body'] as String;

  Future<void> requestCode(String email) => _send('POST', '/auth/otp/request', body: {'email': email});

  Future<void> verifyCode(String email, String code) async {
    final reply = await _send('POST', '/auth/otp/verify', body: {'email': email, 'code': code});
    await prefs.setString('token', reply['token'] as String);
    await prefs.setBool('signedIn', true);
  }

  /// Removes everything on the server and on this device (language and theme stay).
  Future<void> deleteMyData() async {
    if (token != null) await _send('DELETE', '/me/data', auth: true);
    for (final key in prefs.getKeys().toList()) {
      if (key.startsWith('doc_') || const ['token', 'signedIn', 'draft', 'people'].contains(key)) {
        await prefs.remove(key);
      }
    }
  }
}
