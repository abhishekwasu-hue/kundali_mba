import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:http/http.dart' as http;

import 'state.dart';

/// Only a test build made with --dart-define=ALLOW_SERVER_SETUP=true lets the user choose the server.
final serverSetupProvider = Provider<bool>((ref) => const bool.fromEnvironment('ALLOW_SERVER_SETUP'));

/// The client used to try an address before it is saved.
final serverClientProvider = Provider<http.Client>((ref) => http.Client());

/// 'https://host[:port][/prefix]' from what was typed, or null when it is not a plain https address.
String? serverAddress(String typed) {
  var text = typed.trim();
  if (text.isEmpty) return null;
  if (!text.contains('://')) text = 'https://$text';
  final uri = Uri.tryParse(text);
  if (uri == null || uri.scheme != 'https' || uri.host.isEmpty) return null;
  if (uri.userInfo.isNotEmpty || uri.hasQuery || uri.hasFragment) return null;
  if (uri.host.contains('%')) return null; // spaces and the like
  return uri.toString().replaceFirst(RegExp(r'(/api(/v1)?)?/*$'), '');
}

/// Whether a Kundli server answers at [address] (no redirects: the address must be the server's own).
Future<bool> serverAnswers(http.Client client, Uri health) async {
  try {
    final request = http.Request('GET', health)..followRedirects = false;
    final response = await http.Response.fromStream(await client.send(request).timeout(const Duration(seconds: 10)));
    return response.statusCode == 200 && (jsonDecode(response.body) as Map)['ok'] == true;
  } catch (_) {
    return false;
  }
}

enum ServerStatus { ok, notSet, unreachable }

final serverStatusProvider = FutureProvider<ServerStatus>((ref) async {
  final api = ref.watch(apiProvider);
  if (!api.base.startsWith('http')) return ServerStatus.notSet;
  final health = Uri.parse('${api.base.replaceFirst(RegExp(r'/v1/?$'), '')}/health');
  return await serverAnswers(ref.watch(serverClientProvider), health) ? ServerStatus.ok : ServerStatus.unreachable;
});
