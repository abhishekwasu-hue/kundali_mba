import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kundli/api.dart';
import 'package:kundli/main.dart';
import 'package:kundli/screens/account.dart';
import 'package:kundli/state.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// A small stand-in for the module A and H routes; `calls` records what the app sent.
class Server {
  Server({this.features = const [], this.signedIn = false});

  final List<String> features;
  final bool signedIn;
  final calls = <String>[];
  final bodies = <String, Map<String, dynamic>>{};
  String? deleteAfter, exportError;
  final saved = <Uint8List>[];
  final queries = <String>[];
  bool storage = true, expired = false;

  static const birth = {
    'birth_date': '1989-03-23',
    'birth_time': '07:45:00',
    'time_accuracy': 'exact',
    'place_name': 'Pune',
    'latitude': 18.52,
    'longitude': 73.86,
  };

  http.Response _json(Object body, [int status = 200]) => http.Response.bytes(
    utf8.encode(jsonEncode(body)),
    status,
    headers: {'content-type': 'application/json; charset=utf-8'},
  );

  Future<http.Response> handle(http.Request r) async {
    final call = '${r.method} ${r.url.path.replaceFirst('/api/v1', '')}';
    calls.add(call);
    if (r.url.hasQuery) queries.add('$call?${r.url.query}');
    if (expired && r.headers['authorization'] == 'Bearer t') return _json({'detail': 'not signed in'}, 401);
    if (r.body.isNotEmpty) bodies[call] = jsonDecode(r.body) as Map<String, dynamic>;
    switch (call) {
      case 'GET /meta':
        return _json({'max_questions': 5, 'free_sections': '*', 'features': features});
      case 'POST /auth/guest':
        return _json({'token': 'guest2'});
      case 'GET /notices':
        return _json({
          'items': [
            for (final p in ['age', 'privacy', 'storage', 'marketing']) {'purpose': p, 'version': '7'},
          ],
        });
      case 'POST /auth/otp/verify':
      case 'POST /auth/phone/verify':
        return _json({'token': 't'});
      case 'GET /me':
        return _json({'email': 'a@b.in', 'phone': null, 'delete_after': deleteAfter, 'horoscope_profile_id': null});
      case 'GET /profiles':
        final p = {'id': 'p1', 'name': 'स्नेहा', 'relation': 'child', 'permission_confirmed': true, 'birth': birth};
        return _json({
          'profiles': [p],
          'items': [p],
        });
      case 'GET /profiles/p1/history':
        return _json({
          'items': [
            {'birth': birth, 'changed_at': '2026-12-01T10:00:00Z'},
          ],
        });
      case 'POST /profiles':
        return storage ? _json({'id': 'p2'}, 201) : _json({'detail': 'needConsent'}, 422);
      case 'POST /me/consents':
        storage = true;
        return _json({}, 201);
      case 'PUT /profiles/p1':
        return storage ? _json({'id': 'p1'}) : _json({'detail': 'needConsent'}, 422);
      case 'GET /me/consents':
        return _json({
          'items': [
            {'purpose': 'privacy', 'withdrawn_at': null},
            {'purpose': 'storage', 'withdrawn_at': storage ? null : '2026-12-23T10:00:00Z'},
          ],
        });
      case 'POST /me/export':
        return exportError == null ? _json({'id': 'e1', 'status': 'queued'}, 202) : _json({'detail': exportError}, 403);
      case 'GET /me/export/e1':
        return http.Response.bytes([80, 75, 3, 4], 200, headers: {'content-type': 'application/zip'});
      case 'POST /me/delete':
        deleteAfter = '2026-12-30T10:00:00Z';
        return _json({'delete_after': deleteAfter}, 202);
      case 'DELETE /me/delete':
        deleteAfter = null;
        return http.Response('', 204);
      case 'GET /notifications':
        return _json({
          'items': [
            {
              'id': 'n1',
              'category': 'account',
              'code': 'deletionScheduled',
              'params': {'delete_after': '2026-12-30T10:00:00Z'},
              'created_at': '2026-12-23T10:00:00Z',
              'read_at': null,
            },
          ],
          'next_cursor': null,
        });
      case 'GET /me/notification-settings':
      case 'PUT /me/notification-settings':
        return _json({
          'categories': {'account': true, 'offers': true},
          'quiet_hours': null,
          'utc_offset_minutes': 330,
        });
      default:
        return _json({}, call.startsWith('GET') ? 404 : 200);
    }
  }

  Future<void> open(WidgetTester tester, String route, {String lang = 'en', double width = 390}) async {
    tester.view.physicalSize = Size(width, 2400);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    SharedPreferences.setMockInitialValues({
      'lang': lang,
      if (signedIn) ...{'token': 't', 'signedIn': true},
    });
    final prefs = await SharedPreferences.getInstance();
    await tester.pumpWidget(
      ProviderScope(
        overrides: [
          prefsProvider.overrideWithValue(prefs),
          apiProvider.overrideWithValue(Api(prefs, client: MockClient(handle), base: 'http://test/api/v1')),
          saveFileProvider.overrideWithValue((bytes) async => saved.add(bytes)),
        ],
        child: const MediaQuery(data: MediaQueryData(disableAnimations: true), child: KundliApp()),
      ),
    );
    await tester.pumpAndSettle();
    GoRouter.of(tester.element(find.byType(Scaffold).first)).go(route);
    await tester.pumpAndSettle();
  }
}

Future<void> tap(WidgetTester tester, Finder finder) async {
  await tester.ensureVisible(finder);
  await tester.tap(finder);
  await tester.pumpAndSettle();
}

void main() {
  testWidgets('phone sign-in shows only when the server has it, and needs the notice accepted', (tester) async {
    await Server().open(tester, '/signin');
    expect(find.text('Sign in with mobile number'), findsNothing);
    expect(find.textContaining('Google'), findsNothing);

    final server = Server(features: ['signin_phone', 'signin_google', 'signin_apple']);
    await server.open(tester, '/signin');
    await tap(tester, find.text('Sign in with mobile number'));
    await tester.enterText(find.byType(TextField), '+91 98123 45678');
    await tap(tester, find.text('Send code'));
    expect(find.text('Tick this box to continue.'), findsOneWidget);
    expect(server.calls, isNot(contains('POST /auth/phone/request')));
    await tap(tester, find.byType(Checkbox));
    await tap(tester, find.text('Send code'));
    expect(server.bodies['POST /auth/phone/request'], {'phone': '+919812345678'});
    await tester.enterText(find.byType(TextField).last, '123456');
    await tap(tester, find.text('Verify'));
    expect(server.calls, containsAll(['POST /auth/phone/verify', 'POST /me/consents', 'PATCH /me']));
    expect(find.text('Signed in as a@b.in.'), findsOneWidget);
    expect(find.textContaining('Google'), findsNothing);
  });

  testWidgets("another person's profile needs their permission", (tester) async {
    final server = Server(signedIn: true);
    await server.open(tester, '/profiles/new');
    await tester.enterText(find.widgetWithText(TextFormField, 'Full name'), 'Asha');
    await tap(tester, find.text('Child'));
    await tap(tester, find.text('Save'));
    expect(find.textContaining('permission to keep'), findsOneWidget);
    expect(server.calls, isNot(contains('POST /profiles')));
  });

  testWidgets('editing keeps the birth details and shows their history', (tester) async {
    final server = Server(signedIn: true);
    await server.open(tester, '/profiles');
    await tap(tester, find.text('स्नेहा'));
    expect(find.text('Changed on 1/12/2026'), findsOneWidget);
    await tap(tester, find.byType(SwitchListTile));
    await tap(tester, find.text('Save'));
    final body = server.bodies['PUT /profiles/p1']!;
    expect(body['relation'], 'child');
    expect(body['daily_horoscope'], true);
    expect((body['birth'] as Map)['birth_time'], '07:45');
  });

  testWidgets('export is saved; deletion waits and can be cancelled', (tester) async {
    final server = Server(signedIn: true);
    await server.open(tester, '/privacy-centre');
    await tap(tester, find.text('Request a copy'));
    await tap(tester, find.text('Check and download'));
    expect(server.saved.single, [80, 75, 3, 4]);
    await tap(tester, find.text('Delete my account').last);
    await tap(tester, find.text('Remove'));
    expect(find.textContaining('will be deleted on 30/12/2026'), findsOneWidget);
    await tap(tester, find.text('Cancel deletion'));
    expect(server.calls, contains('DELETE /me/delete'));
    expect(find.text('Cancel deletion'), findsNothing);
    expect(server.calls, isNot(contains('DELETE /me/data')));
  });

  testWidgets('an old sign-in is asked for again', (tester) async {
    final server = Server(signedIn: true)..exportError = 'recentSignInNeeded';
    await server.open(tester, '/privacy-centre');
    await tap(tester, find.text('Request a copy'));
    expect(find.text('For your safety, please sign in once more.'), findsWidgets);
    expect(find.byType(SignInForm), findsOneWidget);
    expect(find.byType(Checkbox), findsNothing);
  });

  testWidgets('consents can be given, inbox items are read, categories switched', (tester) async {
    final server = Server(signedIn: true);
    await server.open(tester, '/consents');
    await tap(tester, find.text('Offers and news'));
    expect(server.bodies['POST /me/consents'], {'purpose': 'marketing', 'version': '7'});
    await tap(tester, find.text('Privacy notice').first);
    expect(server.calls, contains('DELETE /me/consents/privacy'));

    GoRouter.of(tester.element(find.byType(Scaffold).first)).go('/inbox');
    await tester.pumpAndSettle();
    await tap(tester, find.textContaining('will be deleted on 30/12/2026'));
    expect(server.calls, contains('POST /notifications/n1/read'));

    GoRouter.of(tester.element(find.byType(Scaffold).first)).go('/notification-settings');
    await tester.pumpAndSettle();
    await tap(tester, find.text('Offers'));
    expect((server.bodies['PUT /me/notification-settings']!['categories'] as Map)['offers'], false);
  });

  for (final signedIn in [true, false]) {
    testWidgets('storing a profile without consent asks first (signed in: $signedIn)', (tester) async {
      final server = Server(signedIn: signedIn)..storage = false;
      await server.open(tester, '/profiles/p1', lang: 'mr');
      await tap(tester, find.text('जतन करा'));
      expect(tester.takeException(), isNull);
      await tap(tester, find.text('रद्द करा'));
      expect(server.calls, isNot(contains('POST /me/consents')));
      await tap(tester, find.text('जतन करा'));
      await tap(tester, find.text('संमती द्या'));
      expect(server.bodies['POST /me/consents'], {'purpose': 'storage', 'version': '7'});
      expect(server.calls.where((c) => c == 'PUT /profiles/p1'), hasLength(3));
    });
  }

  testWidgets('a revoked sign-in leads to the sign-in form, not to a new guest', (tester) async {
    final server = Server(signedIn: true)..expired = true;
    await server.open(tester, '/signin');
    expect(server.calls, isNot(contains('POST /auth/guest')));
    expect(find.byType(SignInForm), findsOneWidget);
  });

  testWidgets('withdrawing storage offers erasure', (tester) async {
    const erase = {'mr': 'साठवलेली माहिती हटवा', 'hi': 'सहेजी जानकारी हटाएँ', 'en': 'Delete saved data'};
    for (final lang in erase.keys) {
      final server = Server(signedIn: true);
      await server.open(tester, '/consents', lang: lang);
      await tap(tester, find.byType(SwitchListTile).at(1));
      expect(tester.takeException(), isNull, reason: lang);
      await tap(tester, find.text(erase[lang]!));
      expect(server.queries, contains('DELETE /me/consents/storage?erase=true'), reason: lang);
    }
  });

  for (final lang in ['mr', 'hi', 'en']) {
    testWidgets('account screens fit a phone in $lang', (tester) async {
      final server = Server(signedIn: true, features: ['signin_phone']);
      await server.open(tester, '/settings', lang: lang);
      for (final route in [
        '/signin',
        '/profiles',
        '/profiles/new',
        '/profiles/p1',
        '/consents',
        '/privacy-centre',
        '/inbox',
        '/notification-settings',
      ]) {
        GoRouter.of(tester.element(find.byType(Scaffold).first)).go(route);
        await tester.pumpAndSettle();
        expect(tester.takeException(), isNull, reason: route);
      }
    });
  }
}
