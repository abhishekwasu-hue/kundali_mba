import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kundli/api.dart';
import 'package:kundli/main.dart';
import 'package:kundli/screens/free/entry.dart';
import 'package:kundli/state.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

const all = [
  'accounts',
  'horoscope',
  'panchang',
  'calendar',
  'matching',
  'muhurta',
  'varshaphal',
  'alerts',
  'dasha_explorer',
  'vargas',
  'learn',
];

const doc = {
  'title': 'Doc title',
  'sections': [
    {
      'id': 'a',
      'heading': 'Heading',
      'items': ['One line'],
    },
  ],
};

const chart = {
  'lagna_sign': 0,
  'planets_by_sign': [
    [
      {'id': 'sun', 'retrograde': false, 'combust': false, 'exalted': true},
    ],
    [],
    [],
    [],
    [],
    [],
    [],
    [],
    [],
    [],
    [],
    [],
  ],
};

class Server {
  Server({this.features = all, this.storage = true});

  final List<String> features;
  bool storage;
  final calls = <String>[];

  http.Response _json(Object body, [int status = 200]) => http.Response.bytes(
    utf8.encode(jsonEncode(body)),
    status,
    headers: {'content-type': 'application/json; charset=utf-8'},
  );

  Future<http.Response> handle(http.Request r) async {
    final path = r.url.path.replaceFirst('/api/v1', '');
    calls.add('${r.method} $path${r.url.hasQuery ? '?${r.url.query}' : ''}');
    switch ('${r.method} $path') {
      case 'GET /meta':
        return _json({'max_questions': 5, 'free_sections': '*', 'features': features});
      case 'POST /auth/guest':
        return _json({'token': 't'});
      case 'GET /profiles':
        return _json({
          'profiles': [
            {'id': 'p1', 'name': 'Asha', 'relation': 'self'},
            {'id': 'p2', 'name': 'Ravi', 'relation': 'spouse'},
          ],
        });
      case 'GET /horoscope':
        return _json({'period': 'day', 'date': '2026-12-23', 'end': '2026-12-23', 'moon_sign': 3, 'text': doc});
      case 'GET /matching':
      case 'GET /muhurta':
        return _json({'items': []});
      case 'POST /matching':
        return storage ? _json({'id': 'm1'}, 201) : _json({'detail': 'needConsent'}, 422);
      case 'GET /matching/m1':
        return _json({
          'a': {'name': 'Asha'},
          'b': {'name': 'Ravi'},
          'time_unknown': [false, false],
          'text': doc,
        });
      case 'GET /notices':
        return _json({
          'items': [
            {'purpose': 'storage', 'version': '1'},
          ],
        });
      case 'POST /me/consents':
        storage = true;
        return _json({}, 201);
      case 'POST /muhurta':
        return _json({'id': storage ? 's1' : null, 'result': {}, 'text': doc});
      case 'GET /profiles/p1/dasha':
        final sys = r.url.queryParameters['system'];
        final lord = sys == 'yogini' ? 'mangala' : (sys == 'char' ? 'aries' : 'moon');
        final p = {'lord': lord, 'start': '2020-01-01', 'end': '2030-01-01'};
        return _json({
          'system': sys,
          'time_unknown': false,
          'running': [p],
          'periods': [
            {
              ...p,
              'children': [p],
            },
          ],
        });
      case 'GET /profiles/p1/vargas/9':
        return _json({'division': 9, 'time_unknown': false, ...chart});
      case 'GET /profiles/p1/chalit':
        return _json({
          'houses': {'sun': 2},
          'shifted': ['sun'],
        });
      case 'GET /profiles/p1/varshaphal':
        return _json({
          'varshaphal': {'chart': chart},
          'text': doc,
        });
      case 'GET /profiles/p1/alerts':
        return _json({'events': [], 'text': doc});
      case 'GET /learn':
        return _json({
          'items': [
            {'slug': 'houses', 'title': 'Houses'},
          ],
        });
      case 'GET /learn/houses':
        return _json({'slug': 'houses', 'title': 'Houses', 'body': '# Houses\n\nText.\n\n- One'});
      case 'GET /festivals':
        return _json({'calendar': {}, 'text': doc});
    }
    return _json({'detail': 'featureOff'}, 404);
  }
}

Future<GoRouter> start(WidgetTester tester, Server server, {String path = '/', double width = 390}) async {
  tester.view.physicalSize = Size(width, 2400);
  tester.view.devicePixelRatio = 1;
  addTearDown(tester.view.reset);
  SharedPreferences.setMockInitialValues({'lang': 'en', 'token': 't'});
  final prefs = await SharedPreferences.getInstance();
  await tester.pumpWidget(
    ProviderScope(
      overrides: [
        prefsProvider.overrideWithValue(prefs),
        apiProvider.overrideWithValue(Api(prefs, client: MockClient(server.handle), base: 'http://x/api/v1')),
      ],
      child: const KundliApp(),
    ),
  );
  await settle(tester);
  final router = GoRouter.of(tester.element(find.byType(Scaffold).first));
  if (path != '/') {
    router.go(path);
    await settle(tester);
  }
  return router;
}

/// The stars turn for ever, so pumpAndSettle would never return.
Future<void> settle(WidgetTester tester) async {
  for (var i = 0; i < 8; i++) {
    await tester.pump(const Duration(milliseconds: 300));
  }
}

void main() {
  testWidgets('home shows only the modules that are on', (tester) async {
    await start(tester, Server(features: ['horoscope', 'learn']));
    expect(find.byType(FreeTools), findsOneWidget);
    expect(find.text('Horoscope'), findsOneWidget);
    expect(find.text('Learn'), findsOneWidget);
    expect(find.text('Matching'), findsNothing);
    expect(find.text('Muhurta'), findsNothing);
    expect(find.text("Today's panchang"), findsNothing);
  });

  testWidgets('horoscope by moon sign and by period', (tester) async {
    final server = Server();
    await start(tester, server, path: '/horoscope');
    expect(find.text('Doc title'), findsOneWidget);
    // the person's own profile is the one shown until another choice is made
    expect(server.calls.any((c) => c.contains('profile=p1') && c.contains('period=day')), isTrue);
    await tester.tap(find.text('Week'));
    await settle(tester);
    expect(server.calls.any((c) => c.contains('period=week')), isTrue);
  });

  testWidgets('matching asks for storage consent, then shows the result', (tester) async {
    final server = Server(storage: false);
    await start(tester, server, path: '/matching');
    for (var i = 0; i < 2; i++) {
      await tester.tap(find.byType(DropdownButton<String>).at(i));
      await settle(tester);
      await tester.tap(find.text('Saved profile: ${i == 0 ? 'Asha' : 'Ravi'}').last);
      await settle(tester);
    }
    await tester.tap(find.text('Check the match'));
    await settle(tester);
    await tester.tap(find.text('I agree'));
    await settle(tester);
    expect(server.calls, contains('POST /me/consents'));
    expect(find.text('Doc title'), findsOneWidget);
  });

  testWidgets('muhurta offers to save when nothing was saved', (tester) async {
    final server = Server(storage: false);
    await start(tester, server, path: '/muhurta');
    await tester.tap(find.text('Find times'));
    await settle(tester);
    await tester.tap(find.text('Save this search'));
    await settle(tester);
    await tester.tap(find.text('I agree'));
    await settle(tester);
    expect(server.calls, contains('POST /me/consents'));
    expect(find.text('Save this search'), findsNothing);
  });

  testWidgets('dasha systems name their lords', (tester) async {
    await start(tester, Server(), path: '/profiles/p1/dasha');
    expect(find.text('Moon Mahadasha'), findsWidgets);
    await tester.tap(find.text('Yogini'));
    await settle(tester);
    expect(find.text('Mangala Mahadasha'), findsWidgets);
    await tester.tap(find.text('Char'));
    await settle(tester);
    expect(find.text('Aries Mahadasha'), findsWidgets);
  });

  testWidgets('the other pages open', (tester) async {
    final router = await start(tester, Server());
    for (final (path, text) in [
      ('/profiles/p1/varshaphal', 'Doc title'),
      ('/profiles/p1/alerts', 'Doc title'),
      ('/profiles/p1/charts', 'Navamsha (D9)'),
      ('/festivals', 'Doc title'),
      ('/learn', 'Houses'),
      ('/learn/houses', 'Text.'),
    ]) {
      router.go(path);
      await settle(tester);
      expect(find.text(text), findsWidgets, reason: path);
      expect(tester.takeException(), isNull, reason: path);
    }
  });
}
