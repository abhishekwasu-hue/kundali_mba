import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kundli/api.dart';
import 'package:kundli/main.dart';
import 'package:kundli/server.dart';
import 'package:kundli/state.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  test('only https addresses', () {
    expect(serverAddress(' example.org/ '), 'https://example.org');
    expect(serverAddress('https://example.org:8443/api/v1/'), 'https://example.org:8443');
    for (final bad in ['', 'http://example.org', 'https://', 'https://u:p@example.org', 'https://a.org?x=1', 'a b']) {
      expect(serverAddress(bad), isNull, reason: bad);
    }
  });

  test('a token is sent only to the server that gave it', () async {
    SharedPreferences.setMockInitialValues({});
    final prefs = await SharedPreferences.getInstance();
    final seen = <String, String?>{};
    var issued = 0;
    final client = MockClient((r) async {
      seen[r.url.host] = r.headers['authorization'];
      return http.Response(jsonEncode({'token': 't${++issued}', 'items': []}), 200);
    });
    Api api(String host) => Api(prefs, client: client, base: 'https://$host/api/v1');
    await api('a.test').verifyCode('x@example.org', '1');
    expect(api('a.test').signedIn, isTrue);
    expect(api('b.test').token, isNull);
    expect(api('b.test').signedIn, isFalse);
    await api('b.test').consents();
    expect(seen['b.test'], 'Bearer t2'); // its own guest token, not a.test's
    expect(api('b.test').signedIn, isFalse);
    expect(api('a.test').token, isNull);
  });

  Future<SharedPreferences> start(WidgetTester tester, bool setup, {Map<String, Object> stored = const {}}) async {
    tester.view.physicalSize = const Size(390, 1400);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    SharedPreferences.setMockInitialValues({'lang': 'en', ...stored});
    final prefs = await SharedPreferences.getInstance();
    final client = MockClient(
      (r) async => r.url.host == 'good.test' && r.url.path == '/api/health'
          ? http.Response(jsonEncode({'ok': true}), 200)
          : http.Response('', 404),
    );
    await tester.pumpWidget(
      ProviderScope(
        overrides: [
          prefsProvider.overrideWithValue(prefs),
          serverSetupProvider.overrideWithValue(setup),
          serverClientProvider.overrideWithValue(client),
          metaProvider.overrideWith((ref) async => {'max_questions': 5}),
        ],
        child: const MediaQuery(data: MediaQueryData(disableAnimations: true), child: KundliApp()),
      ),
    );
    await tester.pumpAndSettle();
    return prefs;
  }

  testWidgets('a normal build shows nothing about a server', (tester) async {
    await start(tester, false);
    expect(find.byKey(const ValueKey('setServer')), findsNothing);
  });

  testWidgets('a test build sets the server, and changing it forgets the sign-in', (tester) async {
    final prefs = await start(tester, true, stored: {'token': 't', 'signedIn': true});
    expect(find.byKey(const ValueKey('setServer')), findsOneWidget);
    await tester.tap(find.byKey(const ValueKey('setServer')));
    await tester.pumpAndSettle();

    await tester.enterText(find.byKey(const ValueKey('serverAddress')), 'http://good.test');
    await tester.tap(find.text('Check and save'));
    await tester.pumpAndSettle();
    expect(find.text('This is not an https address.'), findsOneWidget);
    expect(prefs.getString('token'), 't');

    await tester.enterText(find.byKey(const ValueKey('serverAddress')), 'https://good.test');
    await tester.tap(find.text('Check and save'));
    await tester.pumpAndSettle();
    expect(prefs.getString('serverUrl'), 'https://good.test');
    expect(prefs.getString('token'), isNull);
    expect(find.byKey(const ValueKey('setServer')), findsNothing);
  });
}
