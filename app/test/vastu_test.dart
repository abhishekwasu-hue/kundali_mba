import 'dart:async';
import 'dart:convert';

import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kundli/api.dart';
import 'package:kundli/l10n/gen/app_localizations.dart';
import 'package:kundli/main.dart';
import 'package:kundli/screens/vastu/canvas.dart';
import 'package:kundli/screens/vastu/client.dart';
import 'package:kundli/screens/vastu/common.dart';
import 'package:kundli/screens/vastu/compass.dart';
import 'package:kundli/screens/vastu/plan.dart';
import 'package:kundli/screens/vastu/plan_tab.dart';
import 'package:kundli/screens/vastu/report.dart';
import 'package:kundli/state.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// A stand-in for the Vastu routes, in the shapes the app expects.
class Fake {
  Fake({this.features = const ['vastu', 'vastu_report', 'vastu_experts']});

  List<String> features;
  Map<String, dynamic> extraChecks = {}, extraAyadi = {}, extraMandala = {};
  final calls = <String>[];
  final bodies = <String, Object?>{};
  bool needConsent = false, conflict = false, hasPlan = true, offline = false;
  Uint8List? image;
  int version = 3, loseReplies = 0;
  String? refusePart;
  String name = 'Our home';

  Map<String, dynamic> plan = {
    'units': 'ft',
    'north_deg': 0,
    'outline': [
      [0, 0],
      [30, 0],
      [30, 40],
      [0, 40],
    ],
    'rooms': [
      {
        'type': 'kitchen',
        'polygon': [
          [20, 30],
          [30, 30],
          [30, 40],
          [20, 40],
        ],
      },
    ],
    'entrance': {
      'point': [15, 0],
    },
    'trees': [
      {
        'species': 'peepal',
        'point': [33, 10],
      },
    ],
    'water': [
      {
        'point': [28, 2],
      },
    ],
  };

  static const basis = {
    'text': 'brihat_samhita',
    'chapter': 53,
    'verse': '118',
    'page': 42,
    'quote': 'the kitchen in the south-east',
    'verified': true,
    'variants': [
      {'text': 'mayamata', 'ref': '26.207', 'says': 'cooking in the south-east'},
    ],
  };

  static const result = {
    'rule_id': 'bs53.room.kitchen_se',
    'category': 'room_placement',
    'band': 'favourable',
    'text_id': 'vastu.rule.kitchen_se',
    'text': 'The kitchen in the south-east matches the tradition.',
    'source_type': 'classical',
    'basis': basis,
  };

  static const look = {
    'rule_id': 'x',
    'category': 'water',
    'band': 'needs_attention',
    'text': 'Keep the drain clean.',
    'step': 'no_cost',
    'step_text': 'Clean it every week.',
    'source_type': 'traditional',
    'basis': {'text': 'mayamata', 'chapter': 9, 'verse': '1', 'verified': false},
  };

  static const checks = {
    'results': [result, look],
    'not_checked': [
      {
        'rule_id': 'y',
        'category': 'slope',
        'missing': ['slope_down'],
      },
    ],
    'summary': {
      'counts': {'favourable': 1, 'neutral': 0, 'needs_attention': 1, 'not_checked': 1},
      'strengths': [result],
      'look_at': [look],
    },
  };

  static const property = {
    'id': 'v1',
    'type': 'house',
    'name': 'Our home',
    'place_name': 'Pune',
    'owner_profile_id': 'p1',
  };

  Map<String, dynamic> get mandala => {
    'grid': 81,
    'outline': plan['outline'],
    'deities': [
      {
        'id': 'agni',
        'names': {'mr': 'अग्नी', 'hi': 'अग्नि', 'en': 'Agni'},
      },
    ],
    'squares': [
      for (var r = 0; r < 9; r++)
        for (var c = 0; c < 9; c++)
          {
            'row': r,
            'col': c,
            'polygon': [
              [c * 30 / 9, r * 40 / 9],
              [(c + 1) * 30 / 9, r * 40 / 9],
              [(c + 1) * 30 / 9, (r + 1) * 40 / 9],
              [c * 30 / 9, (r + 1) * 40 / 9],
            ],
            'deities': r == 0 && c == 8 ? ['agni'] : [],
            'brahma': r >= 3 && r <= 5 && c >= 3 && c <= 5,
          },
    ],
    'marmas': [
      [10, 10],
    ],
    'diagonals': [
      [
        [0, 0],
        [30, 40],
      ],
    ],
    'rooms': [
      {
        'type': 'kitchen',
        'cells': [
          [7, 7],
          [8, 8],
        ],
      },
    ],
    'entrance_pada': 'N5',
  };

  http.Response _json(Object body, [int status = 200]) => http.Response.bytes(
    utf8.encode(jsonEncode(body)),
    status,
    headers: {'content-type': 'application/json; charset=utf-8'},
  );

  Future<http.Response> handle(http.Request r) async {
    final path = r.url.path.replaceFirst('/api/v1', '');
    final key = '${r.method} $path';
    calls.add('$key${r.url.hasQuery ? '?${r.url.query}' : ''}');
    if (r.headers['content-type']?.startsWith('application/json') == true && r.body.isNotEmpty) {
      bodies[key] = jsonDecode(r.body);
    } else if (r.bodyBytes.isNotEmpty) {
      bodies[key] = r.headers['content-type'];
    }
    switch (key) {
      case 'GET /meta':
        return _json({'features': features});
      case 'GET /profiles':
        return _json({
          'profiles': [
            {'id': 'p1', 'name': 'Rohan'},
          ],
        });
      case 'GET /notices':
        return _json({
          'items': [
            {'purpose': 'storage', 'version': '1'},
          ],
        });
      case 'POST /me/consents':
        needConsent = false;
        return _json({}, 201);
      case 'GET /vastu/properties':
        return _json({
          'items': [property],
        });
      case 'POST /vastu/properties':
        if (needConsent) return _json({'detail': 'needConsent'}, 403);
        return _json({'id': 'v1'}, 201);
      case 'GET /vastu/properties/v1':
        return _json({...property, 'name': name, 'latitude': 18.5, 'longitude': 73.9});
      case 'PUT /vastu/properties/v1':
        return _json({});
      case 'GET /vastu/properties/v1/history':
        return _json({'items': []});
      case 'GET /vastu/properties/v1/plans/0':
        return hasPlan ? _json({'version': version, 'plan': plan}) : _json({'detail': 'not found'}, 404);
      case 'PUT /vastu/properties/v1/plans/0':
        if (offline) throw http.ClientException('offline');
        if (conflict) return _json({'detail': 'conflict'}, 409);
        if (refusePart != null) {
          return _json({
            'detail': [
              {
                'loc': ['body', 'plan', refusePart],
                'msg': 'refused',
              },
            ],
          }, 422);
        }
        if ((bodies[key] as Map)['version'] != (hasPlan ? version : 0)) {
          return _json({'detail': 'vastuVersionConflict'}, 409);
        }
        plan = (bodies[key] as Map)['plan'] as Map<String, dynamic>;
        version = hasPlan ? version + 1 : 1;
        hasPlan = true;
        if (loseReplies > 0) {
          loseReplies--;
          throw http.ClientException('the reply was lost');
        }
        return _json({'version': version});
      case 'GET /vastu/properties/v1/plans/0/image':
        return image == null ? _json({'detail': 'not found'}, 404) : http.Response.bytes(image!, 200);
      case 'POST /vastu/properties/v1/plans/0/image':
        return _json({}, 201);
      case 'POST /vastu/properties/v1/compass':
        return _json({
          'magnetic': 90.0,
          'declination': 0.5,
          'true': 90.5,
          'zone8': 'E',
          'zone16': 'E',
          'zone32': 'E',
          'spread': 2,
          'accuracy': 5,
        });
      case 'GET /vastu/properties/v1/mandala':
        return _json({...mandala, ...extraMandala});
      case 'GET /vastu/properties/v1/checks':
        return _json({...checks, ...extraChecks});
      case 'POST /vastu/ayadi':
        return _json({
          'values': {
            'aya': {'value': 12, 'favourable': null},
            'yoni': {
              'value': 8,
              'favourable': false,
              'name': {'en': 'Crow', 'mr': 'काक', 'hi': 'काक'},
            },
          },
          'aya_gt_vyaya': true,
          'nakshatra_relation': {'name': 'sampat', 'favourable': true},
          'all_favourable': false,
          ...extraAyadi,
        });
      case 'POST /vastu/ayadi/find':
        return _json({
          'results': [
            {'length': 25, 'breadth': 17},
          ],
        });
      case 'POST /vastu/properties/v1/muhurta':
        return _json({
          'text': {
            'title': 'Good times',
            'sections': [
              {
                'id': 'a',
                'heading': 'Days',
                'items': ['10 January'],
              },
            ],
          },
        });
      case 'GET /vastu/guide/site':
        return _json({
          'title': 'Site guide',
          'intro': 'Look carefully.',
          'engineer_note': 'Ask a civil engineer.',
          'steps': [
            {
              'id': 'pit_refill',
              'title': 'Pit test',
              'how': 'Dig a pit.',
              'meaning': 'Dense soil.',
              'options': [
                {'value': 'surplus', 'label': 'Earth is left over'},
              ],
              'rules': [result],
            },
          ],
        });
      case 'GET /vastu/properties/v1/report':
        return _json({
          'product_id': 'vastu',
          'price_paise': null,
          'currency': 'INR',
          'on_sale': false,
          'orders': [
            {'id': 'o1', 'report_id': 'vastu', 'status': 'ready', 'property_id': 'v1'},
          ],
        });
      case 'GET /vastu/properties/v1/report/pdf':
        return http.Response.bytes(utf8.encode('%PDF-1.4'), 200);
      case 'GET /sessions':
        return _json({
          'items': [
            {'id': 's1', 'astrologer_name': 'Asha', 'as': 'user', 'created_at': '2026-12-20T10:00:00Z'},
          ],
        });
      case 'POST /vastu/properties/v1/share':
        return _json({}, 201);
      case 'GET /vastu/shares/s1':
        return _json({'as': 'astrologer', 'property': property, 'plan': plan, 'checks': checks, 'notes': []});
      case 'POST /vastu/shares/s1/notes':
        return _json({}, 201);
    }
    return _json({'detail': 'featureOff'}, 404);
  }
}

Future<void> settle(WidgetTester tester) async {
  for (var i = 0; i < 10; i++) {
    await tester.pump(const Duration(milliseconds: 300));
  }
}

Future<List<Uint8List>> start(
  WidgetTester tester,
  Fake server,
  String path, {
  Size size = const Size(390, 844),
  String lang = 'en',
  String theme = 'dark',
  double textScale = 1,
  Stream<Heading> Function()? sensor,
  Future<Uint8List?> Function()? pick,
}) async {
  tester.view.physicalSize = size;
  tester.view.devicePixelRatio = 1;
  tester.platformDispatcher.textScaleFactorTestValue = textScale;
  addTearDown(tester.view.reset);
  addTearDown(tester.platformDispatcher.clearAllTestValues);
  SharedPreferences.setMockInitialValues({'lang': lang, 'theme': theme, 'token': 't', 'signedIn': true});
  final prefs = await SharedPreferences.getInstance();
  final shared = <Uint8List>[];
  await tester.pumpWidget(
    ProviderScope(
      overrides: [
        prefsProvider.overrideWithValue(prefs),
        apiProvider.overrideWithValue(Api(prefs, client: MockClient(server.handle), base: 'http://x/api/v1')),
        headingStreamProvider.overrideWithValue(sensor),
        shareReportProvider.overrideWithValue((bytes) async => shared.add(bytes)),
        if (pick != null) pickPlanFileProvider.overrideWithValue(pick),
      ],
      child: const KundliApp(),
    ),
  );
  await settle(tester);
  GoRouter.of(tester.element(find.byType(Scaffold).first)).go(path);
  await settle(tester);
  return shared;
}

Future<void> tap(WidgetTester tester, Finder finder) async {
  // on a phone the plan's less used actions are behind "More"
  final more = find.byKey(const ValueKey('vastuMore'));
  if (finder.evaluate().isEmpty && more.evaluate().isNotEmpty) {
    await tester.ensureVisible(more);
    await tester.tap(more);
    await settle(tester);
  }
  await tester.ensureVisible(finder);
  await settle(tester);
  await tester.tap(finder);
  await settle(tester);
}

Future<void> openTab(WidgetTester tester, String tab) => tap(tester, find.byKey(ValueKey('tab_$tab')));

const disclaimer =
    'Traditional guidance; not engineering, medical, legal or financial advice, and no promise of any result.';

SharedPreferences? _prefs;

void main() {
  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    SharedPreferences.setMockInitialValues({});
    _prefs = await SharedPreferences.getInstance();
  });

  test('the heading of the top edge, flat and tilted', () {
    const flat = (0.0, 0.0, 9.8);
    expect(headingOf(flat, (0, 20, -40)), closeTo(0, .1));
    expect(headingOf(flat, (-20, 0, -40)), closeTo(90, .1));
    expect(headingOf(flat, (0, -20, -40)), closeTo(180, .1));
    expect(headingOf(flat, (20, 0, -40)), closeTo(270, .1));
    // the top lifted by 30 degrees, still pointing north
    expect(headingOf((0, 4.9, 8.487), (0, -2.68, -44.64)), closeTo(0, .5));
    expect(headingOf((0, 0, 0), (0, 20, -40)), isNull);
    expect(circular([350, 10]).mean, closeTo(0, .1));
    expect(circular([350, 10]).spread, closeTo(10, .1));
    expect(nearMetal(45), isFalse);
    expect(nearMetal(90), isTrue);
  });

  test('file types by their first bytes', () {
    expect(planFileType(Uint8List.fromList([0x89, 0x50, 0x4e, 0x47, 1])), 'image/png');
    expect(planFileType(Uint8List.fromList(utf8.encode('%PDF-1.7'))), 'application/pdf');
    expect(planFileType(Uint8List.fromList([1, 2, 3, 4])), isNull);
  });

  testWidgets('the home entry follows the switch', (tester) async {
    await start(tester, Fake(), '/', size: const Size(390, 2400));
    expect(find.text('Vastu'), findsOneWidget);
    await tap(tester, find.text('Vastu'));
    expect(find.text('Our home'), findsOneWidget);
    expect(find.text(disclaimer), findsOneWidget);
  });

  testWidgets('with the switch off there is no entry and no screen', (tester) async {
    final server = Fake(features: const ['horoscope']);
    await start(tester, server, '/', size: const Size(390, 2400));
    expect(find.text('Vastu'), findsNothing);
    GoRouter.of(tester.element(find.byType(Scaffold).first)).go('/vastu/property/v1');
    await settle(tester);
    expect(find.text('Our home'), findsNothing);
    expect(server.calls.where((c) => c.contains('/vastu/')), isEmpty);
  });

  testWidgets('a new property asks for consent first', (tester) async {
    final server = Fake()..needConsent = true;
    await start(tester, server, '/vastu/new', size: const Size(390, 2400));
    await tester.enterText(find.byKey(const ValueKey('vastuName')), 'Our home');
    await tap(tester, find.byKey(const ValueKey('vastuSave')));
    await tap(tester, find.text('I agree'));
    expect(server.calls, contains('POST /me/consents'));
    final body = server.bodies['POST /vastu/properties'] as Map;
    expect(body['type'], 'house');
    expect(body['name'], 'Our home');
  });

  testWidgets('drawing: outline, rooms, undo, redo and autosave', (tester) async {
    final server = Fake()..hasPlan = false;
    await start(tester, server, '/vastu/property/v1', size: const Size(360, 740));
    await tap(tester, find.byKey(const ValueKey('tool_outline')));
    await tap(tester, find.text('Rectangle outline'));
    await tap(tester, find.text('Save'));
    await tap(tester, find.byKey(const ValueKey('tool_room')));
    final canvas = find.byKey(const ValueKey('vastuCanvas'));
    final centre = tester.getCenter(canvas);
    await tester.tapAt(centre);
    await settle(tester);
    // a drag draws a rectangle
    await tester.dragFrom(centre + const Offset(-80, -80), const Offset(60, 60));
    await settle(tester);
    await settle(tester);
    var saved = (server.bodies['PUT /vastu/properties/v1/plans/0'] as Map)['plan'] as Map;
    expect((saved['outline'] as List).length, 4);
    expect((saved['rooms'] as List).length, 2);
    expect((saved['rooms'] as List).first['type'], 'kitchen');
    expect(((saved['rooms'] as List).last['polygon'] as List).length, 4);
    await tap(tester, find.byKey(const ValueKey('undo')));
    await settle(tester);
    saved = (server.bodies['PUT /vastu/properties/v1/plans/0'] as Map)['plan'] as Map;
    expect((saved['rooms'] as List).length, 1);
    await tap(tester, find.byKey(const ValueKey('redo')));
    await settle(tester);
    saved = (server.bodies['PUT /vastu/properties/v1/plans/0'] as Map)['plan'] as Map;
    expect((saved['rooms'] as List).length, 2);
    expect(tester.takeException(), isNull);
  });

  testWidgets('the door snaps to the wall, and two fingers zoom without drawing', (tester) async {
    final server = Fake();
    await start(tester, server, '/vastu/property/v1');
    final canvas = find.byKey(const ValueKey('vastuCanvas'));
    final centre = tester.getCenter(canvas);
    await tap(tester, find.byKey(const ValueKey('tool_room')));
    final one = await tester.startGesture(centre + const Offset(-30, 0));
    final two = await tester.startGesture(centre + const Offset(30, 0));
    await one.moveBy(const Offset(-50, 0));
    await two.moveBy(const Offset(50, 0));
    await one.up();
    await two.up();
    await settle(tester);
    expect(server.calls.where((c) => c.startsWith('PUT')), isEmpty);
    await tap(tester, find.byKey(const ValueKey('tool_door')));
    await tester.tapAt(centre);
    await settle(tester);
    await settle(tester);
    final point =
        ((server.bodies['PUT /vastu/properties/v1/plans/0'] as Map)['plan'] as Map)['entrance']['point'] as List;
    expect(point[0] == 0 || point[0] == 30 || point[1] == 0 || point[1] == 40, isTrue, reason: '$point');
  });

  testWidgets('a plan changed elsewhere is not overwritten', (tester) async {
    final server = Fake()..conflict = true;
    await start(tester, server, '/vastu/property/v1', size: const Size(390, 900));
    await tap(tester, find.byKey(const ValueKey('siteDetails')));
    await tap(tester, find.widgetWithText(FilterChip, 'Road'));
    await tester.tapAt(const Offset(5, 5));
    await settle(tester);
    expect((server.bodies['PUT /vastu/properties/v1/plans/0'] as Map)['version'], 3);
    expect((server.bodies['PUT /vastu/properties/v1/plans/0'] as Map)['plan']['obstructions'], ['road']);
    expect(find.text('Plan changed elsewhere'), findsOneWidget);
    expect(find.textContaining('Your changes here are not saved'), findsOneWidget);
    server.conflict = false;
    await tap(tester, find.text('Load latest').first);
    // asked before the changes are thrown away
    expect(find.textContaining('will be lost'), findsOneWidget);
    await tap(tester, find.widgetWithText(FilledButton, 'Load latest').last);
    expect(find.text('Saved.'), findsOneWidget);
  });

  testWidgets('a picture is uploaded as the request body', (tester) async {
    final server = Fake();
    await start(tester, server, '/vastu/property/v1', pick: () async => Uint8List.fromList([0xff, 0xd8, 0xff, 0, 1]));
    await tap(tester, find.byKey(const ValueKey('upload')));
    expect(server.bodies['POST /vastu/properties/v1/plans/0/image'], 'image/jpeg');
  });

  testWidgets('typed degrees set the north of the plan', (tester) async {
    final server = Fake();
    await start(tester, server, '/vastu/property/v1', size: const Size(390, 1600));
    await openTab(tester, 'compass');
    await tester.enterText(find.byKey(const ValueKey('degrees')), '90');
    await tap(tester, find.byKey(const ValueKey('takeReading')));
    await tap(tester, find.byKey(const ValueKey('calculate')));
    expect((server.bodies['POST /vastu/properties/v1/compass'] as Map)['readings'], [
      {'heading': 90.0, 'accuracy': null},
    ]);
    await tap(tester, find.byKey(const ValueKey('useNorth')));
    final saved = (server.bodies['PUT /vastu/properties/v1/plans/0'] as Map)['plan'] as Map;
    expect(saved['north_deg'], 269.5);
  });

  testWidgets('the phone compass warns about metal and records its accuracy', (tester) async {
    final server = Fake();
    final stream = StreamController<Heading>.broadcast();
    addTearDown(stream.close);
    await start(tester, server, '/vastu/property/v1', size: const Size(390, 1600), sensor: () => stream.stream);
    await openTab(tester, 'compass');
    stream.add((heading: 90, field: 90));
    await settle(tester);
    expect(find.textContaining('Metal or an appliance'), findsOneWidget);
    expect(find.textContaining('figure of 8'), findsOneWidget);
    await tap(tester, find.byKey(const ValueKey('takeReading')));
    await tap(tester, find.byKey(const ValueKey('calculate')));
    expect((server.bodies['POST /vastu/properties/v1/compass'] as Map)['readings'], [
      {'heading': 90.0, 'accuracy': 30.0},
    ]);
  });

  testWidgets('mandala, checks, Ayadi, muhurta, report and sharing', (tester) async {
    final semantics = tester.ensureSemantics();
    final server = Fake();
    final shared = await start(tester, server, '/vastu/property/v1', size: const Size(390, 2000));
    await openTab(tester, 'mandala');
    expect(server.calls.any((c) => c.startsWith('GET /vastu/properties/v1/mandala?grid=81&floor=0')), isTrue);
    expect(find.semantics.byLabel('Row 1, column 9; Agni'), findsOne);
    expect(find.textContaining('North side, number 5'), findsOneWidget);
    expect(find.textContaining('N5'), findsNothing);
    await tap(tester, find.byKey(const ValueKey('layer_deities')));
    await tap(tester, find.text('64 squares'));
    expect(server.calls.any((c) => c.contains('grid=64')), isTrue);

    await openTab(tester, 'checks');
    expect(find.text('1 Favourable'), findsOneWidget);
    expect(find.text('Strengths of your place'), findsOneWidget);
    expect(find.textContaining('No cost: Clean it every week.'), findsOneWidget);
    await tap(tester, find.text('Source').first);
    expect(find.textContaining('Brihat Samhita, chapter 53, verse 118'), findsOneWidget);

    await openTab(tester, 'ayadi');
    await tester.enterText(find.byKey(const ValueKey('ayLength')), '24');
    await tester.enterText(find.byKey(const ValueKey('ayBreadth')), '16');
    await tap(tester, find.byKey(const ValueKey('ayCalculate')));
    expect(server.bodies['POST /vastu/ayadi'], {'length': 24.0, 'breadth': 16.0, 'unit': 'hasta', 'profile_id': 'p1'});
    expect(find.text('Aya: 12'), findsOneWidget);
    expect(find.text('Yoni: 8 · Crow'), findsOneWidget);
    expect(find.textContaining('not been checked in the original text'), findsOneWidget);
    await tap(tester, find.byKey(const ValueKey('ayFind')));
    expect(find.text('25 × 17'), findsOneWidget);

    await openTab(tester, 'muhurta');
    await tap(tester, find.byKey(const ValueKey('muhFind')));
    expect((server.bodies['POST /vastu/properties/v1/muhurta'] as Map)['kind'], 'bhoomi_puja');
    expect(find.text('10 January'), findsOneWidget);

    await openTab(tester, 'report');
    await tap(tester, find.byKey(const ValueKey('pdf')));
    expect(shared, hasLength(1));
    await tap(tester, find.byType(DropdownButton<String>));
    await tap(tester, find.textContaining('Asha').last);
    await tap(tester, find.byKey(const ValueKey('shareConsent')));
    await tap(tester, find.byKey(const ValueKey('shareSend')));
    expect(server.bodies['POST /vastu/properties/v1/share'], {'session_id': 's1', 'consent': true});
    semantics.dispose();
  });

  testWidgets('without the paid and expert switches there is no report tab', (tester) async {
    await start(tester, Fake(features: const ['vastu']), '/vastu/property/v1');
    expect(find.byKey(const ValueKey('tab_ayadi')), findsOneWidget);
    expect(find.byKey(const ValueKey('tab_report')), findsNothing);
  });

  testWidgets('UI2-3: a consultation with nothing shared says so, with nothing to retry', (tester) async {
    await start(tester, Fake(), '/vastu/shared/s2');
    expect(find.text('No property has been shared for this consultation.'), findsOneWidget);
    expect(find.text('Try again'), findsNothing);
  });

  testWidgets('the expert sees the shared snapshot and adds a note', (tester) async {
    final server = Fake();
    await start(tester, server, '/vastu/shared/s1', size: const Size(390, 2400));
    expect(find.text('Our home'), findsOneWidget);
    await tester.enterText(find.byType(TextField), 'Keep the centre open.');
    await tap(tester, find.widgetWithText(FilledButton, 'Save'));
    expect(server.bodies['POST /vastu/shares/s1/notes'], {'text': 'Keep the centre open.'});
    expect(find.text(disclaimer), findsOneWidget);
  });

  Map<String, dynamic> saved(Fake server) =>
      (server.bodies['PUT /vastu/properties/v1/plans/0'] as Map)['plan'] as Map<String, dynamic>;

  Future<void> closeSheet(WidgetTester tester) async {
    await tester.tapAt(const Offset(5, 5));
    await settle(tester);
  }

  void go(WidgetTester tester, String path) => GoRouter.of(tester.element(find.byType(Scaffold).first)).go(path);

  /// Taps the corners of an outline on an empty plan.
  Future<void> drawCorners(WidgetTester tester, int count) async {
    await tap(tester, find.byKey(const ValueKey('tool_outline')));
    final centre = tester.getCenter(find.byKey(const ValueKey('vastuCanvas')));
    const corners = [Offset(-60, -60), Offset(60, -60), Offset(60, 60), Offset(-60, 60)];
    for (final c in corners.take(count)) {
      await tester.tapAt(centre + c);
      await settle(tester);
    }
  }

  testWidgets('the room list follows every change, and removes the room that was tapped', (tester) async {
    final server = Fake();
    server.plan['rooms'] = [
      for (final type in ['kitchen', 'puja', 'toilet'])
        {
          'type': type,
          'polygon': [
            [0, 0],
            [5, 0],
            [5, 5],
          ],
        },
    ];
    await start(tester, server, '/vastu/property/v1', size: const Size(390, 900));
    await tap(tester, find.text('Room list'));
    await tap(tester, find.byTooltip('Remove: Kitchen'));
    expect(find.byTooltip('Remove: Kitchen'), findsNothing);
    await tap(tester, find.byTooltip('Remove: Toilet'));
    await settle(tester);
    expect([for (final r in saved(server)['rooms'] as List) r['type']], ['puja']);
  });

  testWidgets('several choices in the site details are all kept', (tester) async {
    final server = Fake();
    await start(tester, server, '/vastu/property/v1', size: const Size(390, 900));
    await tap(tester, find.byKey(const ValueKey('siteDetails')));
    await tap(tester, find.widgetWithText(FilterChip, 'Road'));
    await tap(tester, find.widgetWithText(FilterChip, 'Well'));
    await settle(tester);
    expect(saved(server)['obstructions'], ['road', 'well']);
    expect(tester.widget<FilterChip>(find.widgetWithText(FilterChip, 'Road')).selected, isTrue);
  });

  testWidgets('a typed north is kept when the sheet is closed without pressing done', (tester) async {
    final server = Fake();
    await start(tester, server, '/vastu/property/v1', size: const Size(390, 900));
    await tap(tester, find.byKey(const ValueKey('siteDetails')));
    await tester.enterText(find.byKey(const ValueKey('northDegrees')), '135');
    await closeSheet(tester);
    await settle(tester);
    expect(saved(server)['north_deg'], 135);
  });

  testWidgets('changing the unit converts the numbers', (tester) async {
    final server = Fake();
    server.plan['building_height'] = 10;
    await start(tester, server, '/vastu/property/v1', size: const Size(390, 900));
    await tap(tester, find.byKey(const ValueKey('siteDetails')));
    await tap(tester, find.text('Feet'));
    await tap(tester, find.text('Metres').last);
    await settle(tester);
    expect(saved(server)['units'], 'm');
    expect((saved(server)['outline'] as List)[2], [9.144, 12.192]);
    expect((saved(server)['entrance'] as Map)['point'], [4.572, 0.0]);
    expect(saved(server)['building_height'], 3.048);
  });

  testWidgets('the drawing keeps its place when the row of controls changes', (tester) async {
    await start(tester, Fake(), '/vastu/property/v1', size: const Size(360, 740));
    final canvas = find.byKey(const ValueKey('vastuCanvas'));
    final before = tester.getRect(canvas);
    for (final tool in ['outline', 'room', 'tree', 'north', 'select']) {
      await tap(tester, find.byKey(ValueKey('tool_$tool')));
      expect(tester.getRect(canvas), before, reason: tool);
    }
  });

  testWidgets('finish and cancel of an outline are on a narrow screen', (tester) async {
    for (final lang in ['mr', 'hi', 'en']) {
      final server = Fake()..hasPlan = false;
      await start(tester, server, '/vastu/property/v1', size: const Size(360, 740), lang: lang);
      await drawCorners(tester, 3);
      expect(tester.getRect(find.byType(FilledButton).first).right, lessThanOrEqualTo(360), reason: lang);
      expect(tester.getRect(find.byIcon(Icons.close)).right, lessThanOrEqualTo(360), reason: lang);
      await tester.pumpWidget(const SizedBox());
    }
  });

  testWidgets('a half drawn outline is closed and saved on another tool, tab or screen', (tester) async {
    for (final leave in ['tool', 'tab', 'screen']) {
      final server = Fake()..hasPlan = false;
      await start(tester, server, '/vastu/property/v1', size: const Size(390, 900));
      await drawCorners(tester, 3);
      expect(server.calls.where((c) => c.startsWith('PUT')), isEmpty);
      switch (leave) {
        case 'tool':
          await tap(tester, find.byKey(const ValueKey('tool_room')));
        case 'tab':
          await openTab(tester, 'checks');
        default:
          go(tester, '/vastu');
          await settle(tester);
      }
      await settle(tester);
      expect((saved(server)['outline'] as List).length, 3, reason: leave);
      await tester.pumpWidget(const SizedBox());
    }
  });

  testWidgets('offline: warned before leaving, and saved by itself when back', (tester) async {
    final server = Fake()..offline = true;
    await start(tester, server, '/vastu/property/v1', size: const Size(390, 900));
    await tap(tester, find.byKey(const ValueKey('siteDetails')));
    await tap(tester, find.widgetWithText(FilterChip, 'Road'));
    await closeSheet(tester);
    expect(find.text('Not saved'), findsOneWidget);
    go(tester, '/vastu');
    await settle(tester);
    expect(find.text('Leave without saving?'), findsOneWidget);
    await tap(tester, find.text('Cancel'));
    expect(find.byKey(const ValueKey('vastuCanvas')), findsOneWidget);
    await openTab(tester, 'checks');
    expect(find.textContaining('shows the saved plan'), findsOneWidget);
    server.offline = false;
    await tester.pump(const Duration(seconds: 31));
    await settle(tester);
    expect(saved(server)['obstructions'], ['road']);
    expect(find.textContaining('shows the saved plan'), findsNothing);
    go(tester, '/vastu');
    await settle(tester);
    expect(find.text('Leave without saving?'), findsNothing);
  });

  testWidgets('leaving anyway drops the unsaved change', (tester) async {
    final server = Fake()..conflict = true;
    await start(tester, server, '/vastu/property/v1', size: const Size(390, 900));
    await tap(tester, find.byKey(const ValueKey('siteDetails')));
    await tap(tester, find.widgetWithText(FilterChip, 'Road'));
    await closeSheet(tester);
    go(tester, '/vastu');
    await settle(tester);
    await tap(tester, find.widgetWithText(FilledButton, 'Leave'));
    expect(find.text('Add a property'), findsOneWidget);
  });

  testWidgets('tab switches keep readings, Ayadi input and results', (tester) async {
    await start(tester, Fake(), '/vastu/property/v1', size: const Size(390, 1600));
    await openTab(tester, 'compass');
    await tester.enterText(find.byKey(const ValueKey('degrees')), '90');
    await tap(tester, find.byKey(const ValueKey('takeReading')));
    await openTab(tester, 'ayadi');
    await tester.enterText(find.byKey(const ValueKey('ayLength')), '24');
    await tester.enterText(find.byKey(const ValueKey('ayBreadth')), '16');
    await tap(tester, find.byKey(const ValueKey('ayCalculate')));
    await openTab(tester, 'muhurta');
    await tap(tester, find.byKey(const ValueKey('muhFind')));
    await openTab(tester, 'plan');
    await openTab(tester, 'compass');
    expect(find.textContaining('Reading 1'), findsOneWidget);
    await openTab(tester, 'ayadi');
    expect(find.text('24'), findsOneWidget);
    expect(find.text('Yoni: 8 · Crow'), findsOneWidget);
    await openTab(tester, 'muhurta');
    expect(find.text('10 January'), findsOneWidget);
  });

  testWidgets('other readings are shown in the reader\'s language only', (tester) async {
    Map<String, dynamic> basis(List<Map<String, dynamic>> variants) => {
      'text': 'brihat_samhita',
      'verified': true,
      'quote': 'an English quote',
      'variants': variants,
    };
    final data = basis([
      {
        'text': 'mayamata',
        'ref': '1',
        'pages': 26,
        'says': {'mr': 'दुसरे', 'en': 'second view'},
      },
      {'text': 'manasara', 'ref': '2', 'says': 'raw english only'},
      {'text': 'open_point', 'ref': 'V3', 'says': 'internal note', 'internal': true},
      {
        'text': 'manasara',
        'ref': '3',
        'says': {'mr': 'तिसरे', 'en': 'third view'},
        'verified': false,
      },
    ]);
    for (final lang in ['mr', 'en']) {
      final server = Fake();
      final prefs = await (() async {
        SharedPreferences.setMockInitialValues({'lang': lang});
        return SharedPreferences.getInstance();
      })();
      await tester.pumpWidget(
        ProviderScope(
          overrides: [
            prefsProvider.overrideWithValue(prefs),
            apiProvider.overrideWithValue(Api(prefs, client: MockClient(server.handle), base: 'http://x/api/v1')),
          ],
          child: MaterialApp(
            localizationsDelegates: AppLocalizations.localizationsDelegates,
            supportedLocales: AppLocalizations.supportedLocales,
            locale: Locale(lang),
            home: Scaffold(
              body: ListView(children: [Citation(basis: data)]),
            ),
          ),
        ),
      );
      await settle(tester);
      await tester.tap(find.byType(ExpansionTile));
      await settle(tester);
      expect(find.textContaining('raw english'), findsNothing, reason: lang);
      expect(find.textContaining(lang == 'mr' ? 'पृ. २६: दुसरे' : 'p. 26: second view'), findsOneWidget);
      expect(find.textContaining('internal note'), findsNothing, reason: lang);
      expect(find.textContaining('English quote'), lang == 'en' ? findsOneWidget : findsNothing, reason: lang);
      // no book or verse is named for an unverified reading
      expect(find.text(lang == 'mr' ? 'पारंपरिक संकेत: तिसरे' : 'Traditional guideline: third view'), findsOneWidget);
      await tester.pumpWidget(const SizedBox());
    }
  });

  testWidgets('rooms without a rule, a short length and an unclear door are all said', (tester) async {
    final server = Fake();
    server.extraChecks = {
      'no_rule_rooms': ['balcony'],
      'silent_rooms': [
        {'type': 'toilet', 'index': 1},
      ],
      'silent_trees': [
        {'species': 'peepal', 'index': 0},
      ],
    };
    server.extraAyadi = {'length_shorter': true};
    server.extraMandala = {'entrance_pada': null, 'entrance_cell': null, 'entrance_unclear': true};
    await start(tester, server, '/vastu/property/v1', size: const Size(390, 2400));
    await openTab(tester, 'mandala');
    expect(find.textContaining('No place can be given'), findsOneWidget);
    await openTab(tester, 'checks');
    expect(find.text('No rule is about these rooms: Balcony'), findsOneWidget);
    expect(find.text('Toilet (2): nothing is said about this place.'), findsOneWidget);
    expect(find.text('Peepal (1): nothing is said about this place.'), findsOneWidget);
    await openTab(tester, 'ayadi');
    await tester.enterText(find.byKey(const ValueKey('ayLength')), '10');
    await tester.enterText(find.byKey(const ValueKey('ayBreadth')), '16');
    await tap(tester, find.byKey(const ValueKey('ayCalculate')));
    expect(find.textContaining('Length means the longer side'), findsOneWidget);
  });

  testWidgets('articles of the module carry its disclaimer', (tester) async {
    await start(tester, Fake(features: const ['vastu', 'learn']), '/learn/vastu-what');
    expect(find.text(disclaimer), findsOneWidget);
  });

  // every screen and tab, on narrow and wide pages, both themes, all languages, at 130 % text
  for (final (lang, theme, size) in [
    ('mr', 'dark', const Size(360, 740)),
    ('hi', 'light', const Size(360, 740)),
    ('en', 'light', const Size(360, 740)),
    ('mr', 'light', const Size(390, 844)),
    ('en', 'dark', const Size(1280, 800)),
    ('hi', 'light', const Size(1280, 800)),
  ]) {
    testWidgets('no overflow: $lang $theme ${size.width}', (tester) async {
      final server = Fake();
      await start(tester, server, '/vastu', size: size, lang: lang, theme: theme, textScale: 1.3);
      final router = GoRouter.of(tester.element(find.byType(Scaffold).first));
      for (final path in ['/vastu/new', '/vastu/guide', '/vastu/shared/s1', '/vastu/property/v1']) {
        router.go(path);
        await settle(tester);
        expect(tester.takeException(), isNull, reason: path);
      }
      for (final tool in ['outline', 'room', 'tree', 'north']) {
        await tap(tester, find.byKey(ValueKey('tool_$tool')));
        expect(tester.takeException(), isNull, reason: tool);
      }
      for (final tab in ['compass', 'mandala', 'checks', 'ayadi', 'muhurta', 'report']) {
        await openTab(tester, tab);
        expect(tester.takeException(), isNull, reason: tab);
      }
    });
  }

  group('second review', () {
    int puts(Fake server) => server.calls.where((c) => c.startsWith('PUT')).length;

    testWidgets('a height or distance the server would refuse is said at the field', (tester) async {
      final server = Fake();
      await start(tester, server, '/vastu/property/v1', size: const Size(390, 1600));
      await tap(tester, find.byKey(const ValueKey('siteDetails')));
      final height = find.byKey(const ValueKey('field_building_height'));
      final distance = find.byKey(const ValueKey('field_entrance_obstruction_distance'));
      for (final wrong in ['0', '-4']) {
        await tester.enterText(height, wrong);
        await settle(tester);
        expect(find.textContaining('more than 0'), findsOneWidget, reason: wrong);
      }
      await tester.enterText(distance, '-1');
      await settle(tester);
      expect(find.textContaining('must be 0 or more'), findsOneWidget);
      expect(puts(server), 0);
      await tester.enterText(height, '12');
      await tester.enterText(distance, '0');
      await settle(tester);
      await settle(tester);
      expect(saved(server)['building_height'], 12);
      expect(saved(server)['entrance_obstruction_distance'], 0);
    });

    for (final (tool, key, limit, words) in [
      ('water', 'water', 10, 'at most 10 water points'),
      ('tree', 'trees', 40, 'at most 40 trees'),
      ('room', 'rooms', 40, 'at most 40 rooms'),
    ]) {
      testWidgets('no more $key than the server takes', (tester) async {
        final server = Fake();
        server.plan[key] = [
          for (var i = 0; i < limit; i++)
            {
              if (key != 'rooms') 'point': [1, 1],
              if (key == 'trees') 'species': 'peepal',
              if (key == 'rooms') 'type': 'store',
              if (key == 'rooms')
                'polygon': [
                  [0, 0],
                  [2, 0],
                  [2, 2],
                ],
            },
        ];
        await start(tester, server, '/vastu/property/v1');
        await tap(tester, find.byKey(ValueKey('tool_$tool')));
        await tester.tapAt(tester.getCenter(find.byKey(const ValueKey('vastuCanvas'))));
        await tester.pump(const Duration(milliseconds: 300));
        expect(find.textContaining(words), findsOneWidget);
        await settle(tester);
        expect(puts(server), 0);
      });
    }

    testWidgets('a refused plan says which part, and is not offered again as it is', (tester) async {
      final server = Fake()..refusePart = 'water';
      await start(tester, server, '/vastu/property/v1', size: const Size(390, 900));
      await tap(tester, find.byKey(const ValueKey('siteDetails')));
      await tap(tester, find.widgetWithText(FilterChip, 'Road'));
      await closeSheet(tester);
      expect(find.textContaining('did not accept this part: Water'), findsOneWidget);
      expect(find.text('Retry'), findsNothing);
    });

    testWidgets('a failed save is on the screen at 360, also from another floor', (tester) async {
      final server = Fake()..offline = true;
      await start(tester, server, '/vastu/property/v1', size: const Size(360, 740));
      await tap(tester, find.byKey(const ValueKey('siteDetails')));
      await tap(tester, find.widgetWithText(FilterChip, 'Road'));
      await closeSheet(tester);
      final banner = find.textContaining('Ground floor: changes are not saved');
      expect(banner, findsOneWidget);
      expect(tester.getRect(banner).right, lessThanOrEqualTo(360));
      await tap(tester, find.byKey(const ValueKey('floor')));
      await tap(tester, find.text('Floor 1'));
      expect(banner, findsOneWidget);
      expect(tester.takeException(), isNull);
    });

    testWidgets('changing the unit converts a half drawn outline, and back again without drift', (tester) async {
      final server = Fake()..hasPlan = false;
      await start(tester, server, '/vastu/property/v1', size: const Size(390, 900));
      await drawCorners(tester, 3);
      List<Offset> draft() => tester.widget<PlanCanvas>(find.byType(PlanCanvas)).draft;
      final feet = draft();
      final plan = tester.widget<PlanCanvas>(find.byType(PlanCanvas)).plan;
      plan.setUnits('m');
      await settle(tester);
      expect(draft().first.dx, closeTo(feet.first.dx * .3048, 1e-9));
      plan.undo();
      await settle(tester);
      expect(draft().first.dx, closeTo(feet.first.dx, 1e-9));
    });

    test('feet to metres and back gives the same numbers', () {
      for (final from in ['ft', 'm']) {
        final plan = PlanController(VastuApi(Api(_prefs!)), 'v1', 0, delay: const Duration(days: 1));
        plan.data['units'] = from;
        plan.data['outline'] = [
          [0, 0],
          [30.01, 0],
          [17.37, 40.99],
        ];
        plan.data['building_height'] = 11.11;
        final before = jsonEncode(plan.data);
        for (var i = 0; i < 3; i++) {
          plan.setUnits(from == 'ft' ? 'm' : 'ft');
          plan.setUnits(from);
        }
        expect(samePlan(jsonDecode(before), plan.data), isTrue, reason: '$from ${jsonEncode(plan.data)}');
        plan.discard();
        plan.dispose();
      }
    });

    testWidgets('a lost reply is not a change made elsewhere', (tester) async {
      final server = Fake()..loseReplies = 1;
      await start(tester, server, '/vastu/property/v1', size: const Size(390, 900));
      await tap(tester, find.byKey(const ValueKey('siteDetails')));
      await tap(tester, find.widgetWithText(FilterChip, 'Road'));
      await tap(tester, find.widgetWithText(FilterChip, 'Well'));
      await tester.pump(const Duration(seconds: 31));
      await settle(tester);
      await closeSheet(tester);
      await settle(tester);
      expect(find.textContaining('changed elsewhere'), findsNothing);
      expect(find.text('Saved.'), findsOneWidget);
      expect(saved(server)['obstructions'], ['road', 'well']);
    });

    // a guard, not a fix: go_router already puts the address back
    testWidgets('Back and then Cancel keeps the address of the screen', (tester) async {
      final server = Fake()..conflict = true;
      await start(tester, server, '/vastu/property/v1', size: const Size(390, 900));
      await tap(tester, find.byKey(const ValueKey('siteDetails')));
      await tap(tester, find.widgetWithText(FilterChip, 'Road'));
      await closeSheet(tester);
      final reported = <String>[];
      tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(SystemChannels.navigation, (call) async {
        if (call.method == 'routeInformationUpdated') reported.add('${(call.arguments as Map)['uri']}');
        return null;
      });
      addTearDown(
        () => tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(SystemChannels.navigation, null),
      );
      final router = GoRouter.of(tester.element(find.byType(Scaffold).first));
      // what the browser's Back does: it has changed the address before the app is asked
      await router.routeInformationProvider.didPushRouteInformation(RouteInformation(uri: Uri.parse('/vastu')));
      await settle(tester);
      await tap(tester, find.text('Cancel'));
      expect(find.byKey(const ValueKey('vastuCanvas')), findsOneWidget);
      expect(router.routeInformationProvider.value.uri.path, '/vastu/property/v1');
      expect(reported.last, endsWith('/vastu/property/v1'));
      expect(find.textContaining('changed elsewhere'), findsWidgets);
    });

    testWidgets('a half drawn outline is not shown as saved', (tester) async {
      await start(tester, Fake()..hasPlan = false, '/vastu/property/v1', size: const Size(390, 900));
      expect(find.text('Saved.'), findsOneWidget);
      await drawCorners(tester, 2);
      expect(find.text('Saved.'), findsNothing);
      expect(find.text('Not saved yet'), findsOneWidget);
    });

    testWidgets('an outline whose sides cross is not made', (tester) async {
      final server = Fake()..hasPlan = false;
      await start(tester, server, '/vastu/property/v1', size: const Size(390, 900));
      await tap(tester, find.byKey(const ValueKey('tool_outline')));
      final centre = tester.getCenter(find.byKey(const ValueKey('vastuCanvas')));
      for (final c in const [Offset(-80, -80), Offset(80, 80), Offset(80, -80), Offset(-80, 80)]) {
        await tester.tapAt(centre + c);
        await settle(tester);
      }
      await tap(tester, find.text('Finish outline'));
      expect(puts(server), 0);
    });

    test('a room name is never broken in the middle of a word', () {
      for (final name in ['Kitchen', 'Master bedroom', 'स्वयंपाकघर']) {
        final painter = TextPainter(
          text: TextSpan(text: name, style: const TextStyle(fontSize: 13)),
          textDirection: TextDirection.ltr,
          maxLines: 2,
        );
        layoutLabel(painter, 24);
        var start = 0;
        for (final word in name.split(' ')) {
          final boxes = painter.getBoxesForSelection(
            TextSelection(baseOffset: start, extentOffset: start + word.length),
          );
          expect({for (final b in boxes) b.top}.length, 1, reason: word);
          start += word.length + 1;
        }
      }
    });

    testWidgets('the site details stay above the keyboard', (tester) async {
      await start(tester, Fake(), '/vastu/property/v1', size: const Size(360, 740));
      await tap(tester, find.byKey(const ValueKey('siteDetails')));
      tester.view.viewInsets = const FakeViewPadding(bottom: 300);
      await settle(tester);
      final height = find.byKey(const ValueKey('field_building_height'));
      await tester.ensureVisible(height);
      await settle(tester);
      expect(tester.getRect(height).bottom, lessThanOrEqualTo(440));
    });

    testWidgets('the rectangle starts from a size in the plan\'s unit', (tester) async {
      final server = Fake()..hasPlan = false;
      await start(tester, server, '/vastu/property/v1', size: const Size(390, 900));
      tester.widget<PlanCanvas>(find.byType(PlanCanvas)).plan.setUnits('m');
      await tap(tester, find.byKey(const ValueKey('tool_outline')));
      await tap(tester, find.text('Rectangle outline'));
      await tap(tester, find.text('Save'));
      await settle(tester);
      expect((saved(server)['outline'] as List)[2], [9, 12]);
    });

    testWidgets('the property header follows an edit', (tester) async {
      final server = Fake();
      await start(tester, server, '/vastu/property/v1', size: const Size(390, 2400));
      await tap(tester, find.byTooltip('Edit property'));
      server.name = 'New name';
      await tester.enterText(find.byKey(const ValueKey('vastuName')), 'New name');
      await tap(tester, find.byKey(const ValueKey('vastuSave')));
      await settle(tester);
      expect(find.text('New name'), findsOneWidget);
    });
  });
}
