// Regression tests for the UI defects of the independent review (docs/review/INDEPENDENT_REVIEW.md).
import 'dart:convert';
import 'dart:io';

import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kundli/api.dart';
import 'package:kundli/main.dart';
import 'package:kundli/state.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'consult_test.dart' as consult;

const place = {'name': 'Pune', 'latitude': 18.52, 'longitude': 73.86, 'district': 'Pune'};
const draft = {
  'name': 'Asha',
  'day': '15',
  'month': '8',
  'year': '1990',
  'hour': '10',
  'minute': '30',
  'pm': false,
  'place': place,
};
const birth = {
  'birth_date': '1990-08-15',
  'birth_time': '10:30:00',
  'time_accuracy': 'exact',
  'place_name': 'Pune',
  'latitude': 18.52,
  'longitude': 73.86,
};

var unknownTime = false;

Map<String, Object?> kundli() {
  final chart = {
    'lagna_sign': 0,
    'planets_by_sign': List.generate(12, (i) => i == 1 ? [planet] : <Object>[]),
  };
  return {
    'name': 'Asha',
    'lang': 'en',
    'status': 'ready',
    'birth': birth,
    'sections': <Object>[],
    'part1': {
      'header': {
        'lagna_sign': 0,
        'lagna_degree': 1.5,
        'moon_sign': 1,
        'nakshatra': 3,
        'pada': 2,
        'dasha': unknownTime ? <String>[] : ['jupiter', 'venus'],
        'time_unknown': unknownTime,
        'generated': '2026-12-24',
      },
      'charts': {'d1': chart, 'd9': chart, 'd10': chart, 'moon': chart},
      'sav': {'by_house': List.filled(12, 28), 'total': 337},
      for (final k in ['planets', 'shadbala', 'house_scores', 'yogas', 'dashas', 'pratyantar', 'transits', 'focus'])
        k: <Object>[],
    },
  };
}

const planet = {'id': 'saturn'};

class Server {
  final calls = <String>[];

  Future<http.Response> handle(http.Request r) async {
    final call = '${r.method} ${r.url.path.replaceFirst('/api/v1', '')}';
    calls.add(call);
    final profile = {'id': 'p1', 'name': 'Asha', 'relation': 'self', 'birth': birth};
    final Object? body = switch (call) {
      'GET /meta' => {'max_questions': 5, 'free_sections': '*', 'features': <String>[]},
      'GET /kundli/k1' => kundli(),
      'GET /kundli' => {'items': <Object>[]},
      'GET /profiles' => {
        'profiles': calls.contains('DELETE /profiles/p1') ? <Object>[] : [profile],
        'items': calls.contains('DELETE /profiles/p1') ? <Object>[] : [profile],
      },
      'GET /profiles/p1/history' => {'items': <Object>[]},
      'DELETE /profiles/p1' => <String, Object>{},
      'GET /festivals' => {
        'text': {'title': 'F', 'sections': <Object>[]},
      },
      'GET /profiles/p1/vargas/9' => {'lagna_sign': 0, 'planets_by_sign': List.generate(12, (i) => <Object>[])},
      'GET /me' => <String, Object?>{'horoscope_profile_id': null},
      'POST /places/search' => {
        'results': [place],
      },
      'POST /charts/preview' => {'lagna_sign': 0, 'lagna_degree': 1, 'options': <Object>[]},
      _ => null,
    };
    return http.Response.bytes(
      utf8.encode(jsonEncode(body ?? {'detail': 'x'})),
      body == null ? 404 : 200,
      headers: {'content-type': 'application/json; charset=utf-8'},
    );
  }
}

late SharedPreferences prefs;

Future<GoRouter> open(
  WidgetTester tester,
  String route, {
  Size size = const Size(390, 1400),
  double textScale = 1,
  String lang = 'en',
  Map<String, Object> stored = const {},
}) async {
  tester.view.physicalSize = size;
  tester.view.devicePixelRatio = 1;
  tester.platformDispatcher.textScaleFactorTestValue = textScale;
  addTearDown(tester.view.reset);
  addTearDown(tester.platformDispatcher.clearTextScaleFactorTestValue);
  SharedPreferences.setMockInitialValues({'lang': lang, 'theme': 'light', 'token': 't', 'signedIn': true, ...stored});
  prefs = await SharedPreferences.getInstance();
  await tester.pumpWidget(
    ProviderScope(
      key: UniqueKey(),
      overrides: [
        prefsProvider.overrideWithValue(prefs),
        apiProvider.overrideWithValue(Api(prefs, client: MockClient(Server().handle), base: 'http://test/api/v1')),
      ],
      child: MediaQuery(
        data: MediaQueryData.fromView(tester.view).copyWith(disableAnimations: true),
        child: const KundliApp(),
      ),
    ),
  );
  await tester.pumpAndSettle();
  final router = GoRouter.of(tester.element(find.byType(Scaffold).first));
  router.go(route);
  await tester.pumpAndSettle();
  return router;
}

String path(GoRouter router) => router.routerDelegate.currentConfiguration.uri.path;

Future<void> systemBack(WidgetTester tester) async {
  await tester.binding.handlePopRoute();
  await tester.pumpAndSettle();
}

/// The app's own fonts: the test font would break words that fit on a phone, and the other way round.
Future<void> loadFonts() async {
  for (final (family, files) in [
    ('Inter', ['Inter.ttf']),
    ('Mukta', ['Mukta-Regular.ttf', 'Mukta-Bold.ttf']),
  ]) {
    final loader = FontLoader(family);
    for (final file in files) {
      loader.addFont(File('assets/fonts/$file').readAsBytes().then(ByteData.sublistView));
    }
    await loader.load();
  }
}

/// Every word of the text under [finder] is drawn on one line and nothing is cut off.
void expectWholeWords(WidgetTester tester, Finder finder) {
  final paragraph = tester.renderObject<RenderParagraph>(find.descendant(of: finder, matching: find.byType(RichText)));
  final text = paragraph.text.toPlainText();
  expect(paragraph.didExceedMaxLines, isFalse, reason: text);
  for (final word in RegExp(r'\S+').allMatches(text)) {
    final boxes = paragraph.getBoxesForSelection(TextSelection(baseOffset: word.start, extentOffset: word.end));
    expect(boxes.map((b) => b.top.round()).toSet(), hasLength(1), reason: '"${word[0]}" is split in "$text"');
  }
}

void main() {
  setUpAll(loadFonts);

  testWidgets('UI-01: a kundli has a back arrow and the bottom bar, and Back goes to the list', (tester) async {
    for (final back in [() => tester.tap(find.byType(BackButton)), () => tester.binding.handlePopRoute()]) {
      final router = await open(tester, '/kundli/k1');
      expect(find.byType(NavigationBar), findsOneWidget);
      await back();
      await tester.pumpAndSettle();
      expect(path(router), '/kundlis');
    }
  });

  testWidgets('N1: without a birth time a kundli shows no current dasha and no dasha tables', (tester) async {
    unknownTime = true;
    addTearDown(() => unknownTime = false);
    await open(tester, '/kundli/k1', size: const Size(390, 6000));
    expect(tester.takeException(), isNull);
    expect(find.textContaining('Current dasha'), findsNothing);
    expect(find.textContaining('Pratyantar'), findsNothing);
  });

  testWidgets('UI-01: the progress page is replaced in the history, so Back does not loop', (tester) async {
    final reports = <Map<dynamic, dynamic>>[];
    tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(SystemChannels.navigation, (call) async {
      if (call.method == 'routeInformationUpdated') reports.add(call.arguments as Map);
      return null;
    });
    addTearDown(() => tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(SystemChannels.navigation, null));
    final router = await open(tester, '/progress/k1');
    expect(path(router), '/kundli/k1');
    expect(reports.last['uri'], endsWith('/kundli/k1'));
    expect(reports.last['replace'], isTrue);
  });

  testWidgets('UI-01: system Back goes back one step of the form, then home', (tester) async {
    final router = await open(tester, '/new', stored: {'draft': jsonEncode(draft)});
    await tester.tap(find.text('Next'));
    await tester.pumpAndSettle();
    expect(find.text('Work and daily life'), findsOneWidget);
    await systemBack(tester);
    expect(path(router), '/new');
    expect(find.text('Birth details'), findsOneWidget);
    await systemBack(tester);
    expect(path(router), '/');
  });

  testWidgets('UI-03: a chart is read as house, sign, then planets', (tester) async {
    final handle = tester.ensureSemantics();
    await open(tester, '/kundli/k1');
    expect(find.bySemanticsLabel(RegExp(r'2: Taurus\. Planets: Saturn')), findsWidgets);
    handle.dispose();
  });

  testWidgets('UI-04: place suggestions are not hidden under the buttons', (tester) async {
    await open(tester, '/new', size: const Size(360, 640));
    final field = find.byIcon(Icons.place_outlined);
    await tester.ensureVisible(field);
    await tester.enterText(find.ancestor(of: field, matching: find.byType(TextField)), 'Pu');
    await tester.pump(const Duration(milliseconds: 400));
    await tester.pumpAndSettle();
    final suggestion = find.widgetWithText(ListTile, 'Pune').first;
    expect(suggestion.hitTestable(), findsOneWidget);
    expect(tester.getRect(suggestion).bottom, lessThan(tester.getRect(find.widgetWithText(FilledButton, 'Next')).top));
  });

  testWidgets('UI-05: bottom bar labels stay whole at 130% text', (tester) async {
    for (final lang in ['mr', 'hi', 'en']) {
      await open(tester, '/', size: const Size(360, 800), textScale: 1.3, lang: lang);
      final bar = tester.getRect(find.byType(NavigationBar));
      for (var i = 0; i < 4; i++) {
        final item = find.byType(NavigationDestination).at(i);
        final label = find.descendant(of: item, matching: find.byType(Text)).last;
        expectWholeWords(tester, label);
        expect(tester.getRect(label).bottom, lessThanOrEqualTo(bar.bottom), reason: '$lang $i');
      }
      expect(tester.takeException(), isNull);
    }
  });

  testWidgets('UI-06: chart style and horoscope periods keep their words at 360 px and 130%', (tester) async {
    for (final (route, lang, labels) in [
      ('/kundli/k1', 'en', ['North Indian', 'South Indian']),
      ('/horoscope', 'en', ['Today', 'Week', 'Month', 'Year']),
      ('/horoscope', 'mr', ['आज', 'आठवडा', 'महिना', 'वर्ष']),
    ]) {
      await open(tester, route, size: const Size(360, 1400), textScale: 1.3, lang: lang);
      for (final label in labels) {
        expectWholeWords(tester, find.widgetWithText(ChoiceChip, label));
      }
      expect(tester.takeException(), isNull);
    }
  });

  testWidgets('SEC-04: deleting a saved profile also removes the person kept on the device', (tester) async {
    final people = [
      {...draft},
      {...draft, 'name': 'Ravi'},
    ];
    final other = {...birth, 'birth_date': '1985-01-01'};
    await open(
      tester,
      '/profiles/p1',
      stored: {
        'people': jsonEncode(people),
        'draft': jsonEncode(draft),
        'doc_named': jsonEncode({'name': 'Asha', 'birth': other}),
        'doc_renamed': jsonEncode({'name': 'Asha P', 'birth': birth}),
        'doc_other': jsonEncode({'name': 'Ravi', 'birth': other}),
      },
    );
    await tester.ensureVisible(find.text('Delete profile'));
    await tester.tap(find.text('Delete profile'));
    await tester.pumpAndSettle();
    await tester.tap(find.widgetWithText(FilledButton, 'Remove'));
    await tester.pumpAndSettle();
    expect([for (final p in jsonDecode(prefs.getString('people')!) as List) (p as Map)['name']], ['Ravi']);
    expect(prefs.getString('draft'), isNull);
    expect(prefs.getKeys().where((k) => k.startsWith('doc_')), ['doc_other']);
  });

  testWidgets('a guest deletes a saved person, with the offline copies of their reports', (tester) async {
    final other = {...birth, 'birth_date': '1985-01-01'};
    await open(
      tester,
      '/kundlis',
      stored: {
        'signedIn': false,
        'people': jsonEncode([
          {...draft},
          {...draft, 'name': 'Ravi', 'year': '1985'},
        ]),
        'draft': jsonEncode(draft),
        'doc_named': jsonEncode({'name': 'Asha', 'birth': other, 'status': 'ready', 'id': 'a'}),
        'doc_renamed': jsonEncode({'name': 'Asha P', 'birth': birth, 'status': 'ready', 'id': 'b'}),
        'doc_other': jsonEncode({'name': 'Meera', 'birth': other, 'status': 'ready', 'id': 'c'}),
      },
    );
    final row = find.widgetWithText(ListTile, 'Asha').last;
    await tester.ensureVisible(row);
    // each delete button names its person
    await tester.tap(find.descendant(of: row, matching: find.byTooltip(RegExp('^Delete person: Asha'))));
    await tester.pumpAndSettle();
    await tester.tap(find.widgetWithText(FilledButton, 'Remove'));
    await tester.pumpAndSettle();
    expect([for (final p in jsonDecode(prefs.getString('people')!) as List) (p as Map)['name']], ['Ravi']);
    expect(prefs.getString('draft'), isNull);
    expect(prefs.getKeys().where((k) => k.startsWith('doc_')), ['doc_other']);
    expect(find.byTooltip('Delete person: Ravi'), findsOneWidget);
  });

  testWidgets('chart style and festival tradition keep their words at 360 px and 130%', (tester) async {
    for (final (route, lang) in [
      ('/profiles/p1/charts', 'en'),
      ('/profiles/p1/charts', 'mr'),
      ('/festivals', 'en'),
      ('/festivals', 'hi'),
      ('/festivals', 'mr'),
    ]) {
      await open(tester, route, size: const Size(360, 1400), textScale: 1.3, lang: lang);
      expect(find.byType(SegmentedButton<bool>), findsNothing);
      expect(find.byType(SegmentedButton<String>), findsNothing);
      final chips = find.byType(ChoiceChip);
      expect(chips, findsNWidgets(2));
      for (var i = 0; i < 2; i++) {
        expectWholeWords(tester, chips.at(i));
      }
      expect(tester.takeException(), isNull);
    }
  });

  testWidgets('each form step has its own address, so the browser\'s Back goes to the step before', (tester) async {
    final reports = <Map<dynamic, dynamic>>[];
    tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(SystemChannels.navigation, (call) async {
      if (call.method == 'routeInformationUpdated') reports.add(call.arguments as Map);
      return null;
    });
    addTearDown(() => tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(SystemChannels.navigation, null));
    await open(tester, '/new', stored: {'draft': jsonEncode(draft)});
    await tester.tap(find.text('Next'));
    await tester.pumpAndSettle();
    expect(reports.last['uri'], endsWith('/new?step=1'));
    expect(reports.last['replace'], isFalse);
    // what the engine sends when the browser goes back in its history
    await tester.binding.defaultBinaryMessenger.handlePlatformMessage(
      'flutter/navigation',
      const JSONMethodCodec().encodeMethodCall(const MethodCall('pushRouteInformation', {'location': '/new'})),
      (_) {},
    );
    await tester.pumpAndSettle();
    expect(find.text('Birth details'), findsOneWidget);
  });

  testWidgets('a later step of a form already sent is not opened again', (tester) async {
    final router = await open(tester, '/new?step=2');
    expect(path(router), '/kundlis');
  });

  testWidgets('GEN-1: a dispute decided without a refund no longer says it is being checked', (tester) async {
    final server = DecidedDispute()..state = 'ended';
    await server.open(tester, '/consult/session/s1');
    expect(find.text('The dispute was decided. No refund was given.'), findsOneWidget);
    expect(find.text('The dispute is being checked.'), findsNothing);
    await consult.close(tester);
  });
}

class DecidedDispute extends consult.Server {
  @override
  Map<String, dynamic> get session => {
    ...super.session,
    'dispute': {'status': 'rejected', 'refund_paise': 0},
  };
}
