// Regression tests for the minor defects of the independent review and of the Vastu review.
import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kundli/api.dart';
import 'package:kundli/charts/charts.dart';
import 'package:kundli/main.dart';
import 'package:kundli/screens/profiles.dart';
import 'package:kundli/state.dart';
import 'package:kundli/theme.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'review_ui_test.dart' as ui;
import 'vastu_test.dart' as vastu;

/// The fake server of the UI review with some answers replaced.
class Server extends ui.Server {
  Server([this.replies = const {}]);

  final Map<String, Object?> replies;
  final bodies = <String, Object?>{};

  @override
  Future<http.Response> handle(http.Request r) async {
    final call = '${r.method} ${r.url.path.replaceFirst('/api/v1', '')}';
    if (r.body.isNotEmpty) bodies[call] = jsonDecode(r.body);
    if (!replies.containsKey(call)) return super.handle(r);
    calls.add(call);
    return http.Response.bytes(
      utf8.encode(jsonEncode(replies[call])),
      200,
      headers: {'content-type': 'application/json; charset=utf-8'},
    );
  }
}

Future<SharedPreferences> open(
  WidgetTester tester,
  Server server,
  String route, {
  String lang = 'en',
  Size size = const Size(390, 3000),
  Map<String, Object> stored = const {},
}) async {
  tester.view.physicalSize = size;
  tester.view.devicePixelRatio = 1;
  addTearDown(tester.view.reset);
  SharedPreferences.setMockInitialValues({'lang': lang, 'theme': 'light', 'token': 't', 'signedIn': true, ...stored});
  final prefs = await SharedPreferences.getInstance();
  await tester.pumpWidget(
    ProviderScope(
      key: UniqueKey(),
      overrides: [
        prefsProvider.overrideWithValue(prefs),
        apiProvider.overrideWithValue(Api(prefs, client: MockClient(server.handle), base: 'http://test/api/v1')),
      ],
      child: MediaQuery(
        data: MediaQueryData.fromView(tester.view).copyWith(disableAnimations: true),
        child: const KundliApp(),
      ),
    ),
  );
  await tester.pumpAndSettle();
  GoRouter.of(tester.element(find.byType(Scaffold).first)).go(route);
  await tester.pumpAndSettle();
  return prefs;
}

/// A Vastu fake with some answers replaced.
class Vastu extends vastu.Fake {
  Vastu(this.replies);

  final Map<String, Object?> replies;

  @override
  Future<http.Response> handle(http.Request r) async {
    final call = '${r.method} ${r.url.path.replaceFirst('/api/v1', '')}';
    if (!replies.containsKey(call)) return super.handle(r);
    return http.Response.bytes(
      utf8.encode(jsonEncode(replies[call])),
      200,
      headers: {'content-type': 'application/json; charset=utf-8'},
    );
  }
}

const otherBirth = {
  'birth_date': '1985-01-01',
  'birth_time': '06:00:00',
  'time_accuracy': 'exact',
  'place_name': 'Pune',
  'latitude': 18.52,
  'longitude': 73.86,
};

/// Another Asha, born on another day.
const namesake = {'id': 'p2', 'name': 'Asha', 'relation': 'friend', 'birth': otherBirth};
const asha = {'id': 'p1', 'name': 'Asha', 'relation': 'self', 'birth': ui.birth};

void main() {
  setUpAll(ui.loadFonts);

  testWidgets('a property with a place name and no latitude can be edited', (tester) async {
    final server = Vastu({
      'GET /vastu/properties/v1': {'id': 'v1', 'type': 'house', 'name': 'Home', 'place_name': 'Pune'},
    });
    await vastu.start(tester, server, '/vastu/property/v1/edit');
    expect(tester.takeException(), isNull);
    expect(find.byKey(const ValueKey('vastuSave')), findsOneWidget);
  });

  testWidgets('the Marathi property list writes the place in Marathi when the gazetteer has the name', (tester) async {
    const at = {'latitude': 18.52, 'longitude': 73.86};
    final server = Vastu({
      'GET /vastu/properties': {
        'items': [
          {'id': 'v1', 'type': 'house', 'name': 'Home', 'place_name': 'Pune', ...at},
        ],
      },
      'POST /places/search': {
        'results': [
          {'name': 'पुणे', ...at},
        ],
      },
    });
    await vastu.start(tester, server, '/vastu', lang: 'mr');
    expect(find.textContaining('पुणे'), findsOneWidget);
    expect(find.textContaining('Pune'), findsNothing);
  });

  testWidgets('a check result says which of two kitchens it is about', (tester) async {
    final server = vastu.Fake();
    final kitchen = (server.plan['rooms'] as List).first as Map;
    server.plan['rooms'] = [
      kitchen,
      {...kitchen},
    ];
    server.extraChecks = {
      'floor': 0,
      'results': [
        {
          'category': 'room',
          'band': 'needs_attention',
          'text': 'Look at this.',
          'room_indices': [1],
        },
      ],
      'summary': {'counts': <String, int>{}, 'strengths': <Object>[], 'look_at': <Object>[]},
    };
    await vastu.start(tester, server, '/vastu/property/v1');
    await vastu.openTab(tester, 'checks');
    await vastu.tap(tester, find.byKey(const ValueKey('band_needs_attention')));
    expect(find.text('Kitchen (2)'), findsOneWidget);
  });

  test('UI-07: no planet label of the North chart leaves the chart', () {
    const size = Size(328, 328);
    Map<String, dynamic> planet(String id) => {'id': id, 'exalted': true};
    for (var sign = 0; sign < 12; sign++) {
      final data = {
        'lagna_sign': 0,
        'planets_by_sign': List.generate(
          12,
          (i) => i == sign
              ? [
                  for (final id in ['sun', 'jupiter', 'venus', 'ketu']) planet(id),
                ]
              : <Object>[],
        ),
      };
      for (final mark in layoutPlanets(data, size, 'en', false, (p) => planetLabel(p, 'en', 'R', 'C', '+'))) {
        final painter = TextPainter(
          text: TextSpan(
            text: mark.label,
            style: TextStyle(fontSize: size.width * .042, fontFamily: 'Inter', fontWeight: FontWeight.w700),
          ),
          textDirection: TextDirection.ltr,
        )..layout();
        expect(mark.centre.dx - painter.width / 2, greaterThanOrEqualTo(0), reason: '$sign ${mark.label}');
        expect(mark.centre.dx + painter.width / 2, lessThanOrEqualTo(size.width), reason: '$sign ${mark.label}');
      }
    }
  });

  testWidgets('UI-08: a Marathi report read with an English app has no half-English sentences', (tester) async {
    final doc = ui.kundli()..['lang'] = 'mr';
    await open(tester, Server({'GET /kundli/k1': doc}), '/kundli/k1');
    for (final english in ['Your lagna', 'Kundli of', 'Current dasha', 'Report language', 'Planet table']) {
      expect(find.textContaining(english), findsNothing, reason: english);
    }
    expect(find.text('Download PDF'), findsOneWidget);
  });

  test('UI-09: selected rows and opened tiles are readable in the light theme', () {
    final theme = buildTheme(Brightness.light, 'mr');
    for (final colour in [
      theme.listTileTheme.selectedColor,
      theme.expansionTileTheme.textColor,
      theme.expansionTileTheme.iconColor,
    ]) {
      expect(contrast(colour!, Tokens.light.surface), greaterThanOrEqualTo(4.5));
    }
  });

  test('UI-10: saving a profile never writes over a namesake', () async {
    SharedPreferences.setMockInitialValues({'token': 't', 'signedIn': true});
    final server = Server({
      'GET /profiles': {
        'profiles': [namesake],
      },
      'POST /profiles': {'id': 'p3'},
      'PUT /profiles/p2': {'id': 'p2'},
    });
    final api = Api(await SharedPreferences.getInstance(), client: MockClient(server.handle), base: 'http://t/api/v1');
    await api.saveProfile({'name': 'Asha', 'birth': ui.birth});
    expect(server.calls.last, 'POST /profiles');
    // the same person with a corrected birth time is still that person
    await api.saveProfile({
      'name': 'Asha',
      'birth': {...otherBirth, 'birth_time': '06:10'},
    });
    expect(server.calls.last, 'PUT /profiles/p2');
  });

  test('UI-10: deleting one of two namesakes leaves the other', () async {
    final other = {...ui.draft, 'year': '1985'};
    SharedPreferences.setMockInitialValues({
      'token': 't',
      'signedIn': true,
      'people': jsonEncode([ui.draft, other]),
      'doc_a': jsonEncode({'name': 'Asha', 'birth': ui.birth}),
      'doc_b': jsonEncode({
        'name': 'Asha',
        'birth': {...ui.birth, 'birth_date': '1985-08-15'},
      }),
    });
    final prefs = await SharedPreferences.getInstance();
    final server = Server({
      'GET /profiles': {
        'profiles': [asha, namesake],
      },
    });
    final api = Api(prefs, client: MockClient(server.handle), base: 'http://t/api/v1');
    await deletePerson(api, {...ui.draft}, use24h: false);
    expect(server.calls.where((c) => c.startsWith('DELETE')), ['DELETE /profiles/p1']);
    expect([for (final p in jsonDecode(prefs.getString('people')!) as List) (p as Map)['year']], ['1985']);
    expect(prefs.getKeys().where((k) => k.startsWith('doc_')), ['doc_b']);
  });

  testWidgets('UI-10: namesakes are both listed, told apart by the birth date', (tester) async {
    await open(
      tester,
      Server({
        'GET /profiles': {
          'profiles': [namesake],
        },
      }),
      '/kundlis',
      stored: {
        'people': jsonEncode([ui.draft]),
      },
    );
    expect(find.text('Asha · 15 August 1990'), findsOneWidget);
    expect(find.text('Asha · 1 January 1985'), findsOneWidget);
  });

  testWidgets('UI-13: today is marked in the month view', (tester) async {
    final now = DateTime.now();
    final date = '${now.year}-${'${now.month}'.padLeft(2, '0')}-${'${now.day}'.padLeft(2, '0')}';
    final server = Server({
      'GET /panchang/month': {
        'labels': {'labels': <String, Object>{}},
        'days': [
          {
            'date': date,
            'vara': 'monday',
            'tithi': [
              {'id': 1},
            ],
            'nakshatra': [
              {'id': 1},
            ],
          },
        ],
      },
    });
    for (final size in [const Size(390, 800), const Size(1280, 900)]) {
      await open(tester, server, '/panchang/month', size: size);
      expect(find.byKey(const ValueKey('today')), findsOneWidget);
      expect(find.textContaining('Today'), findsOneWidget);
    }
  });

  testWidgets('UI-15: settings do not offer "Sign in" to a signed-in person', (tester) async {
    await open(tester, Server(), '/settings');
    expect(find.text('Sign in'), findsNothing);
    expect(find.text('My account'), findsOneWidget);
  });

  testWidgets('UI-16: a chosen place shows Marathi digits and no typing hint', (tester) async {
    await open(tester, Server(), '/new', lang: 'mr', stored: {'draft': jsonEncode(ui.draft)});
    expect(find.textContaining('१८.५२०'), findsOneWidget);
    expect(find.textContaining('दोन अक्षरे'), findsNothing);
  });
}
