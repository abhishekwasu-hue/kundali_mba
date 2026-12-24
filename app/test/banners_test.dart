import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kundli/api.dart';
import 'package:kundli/state.dart';
import 'package:kundli/widgets/banners.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  testWidgets('a banner shows as plain text and opens a page of the app', (tester) async {
    SharedPreferences.setMockInitialValues({'lang': 'en'});
    final prefs = await SharedPreferences.getInstance();
    final client = MockClient((r) async {
      if (!r.url.path.endsWith('/banners')) return http.Response('{}', 200);
      return http.Response(
        jsonEncode({
          'items': [
            {'id': '1', 'title': '<b>Diwali</b>', 'body': 'New reports', 'link': '/reports'},
            {'id': '2', 'title': 'Note', 'body': '', 'link': 'https://evil.example'},
          ],
        }),
        200,
        headers: {'content-type': 'application/json'},
      );
    });
    final router = GoRouter(
      routes: [
        GoRoute(
          path: '/',
          builder: (c, s) => const Scaffold(body: Banners()),
        ),
        GoRoute(path: '/reports', builder: (c, s) => const Text('reports page')),
      ],
    );
    await tester.pumpWidget(
      ProviderScope(
        overrides: [
          prefsProvider.overrideWithValue(prefs),
          apiProvider.overrideWithValue(Api(prefs, client: client, base: 'http://test/api/v1')),
        ],
        child: MaterialApp.router(routerConfig: router),
      ),
    );
    await tester.pumpAndSettle();
    expect(find.text('<b>Diwali</b>'), findsOneWidget);
    await tester.tap(find.text('Note'));
    await tester.pumpAndSettle();
    expect(find.text('reports page'), findsNothing);
    await tester.tap(find.text('New reports'));
    await tester.pumpAndSettle();
    expect(find.text('reports page'), findsOneWidget);
  });
}
