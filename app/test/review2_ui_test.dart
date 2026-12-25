// Regression tests for the UI defects of independent review 2 (docs/review/independent2/ui/REPORT.md).
import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kundli/api.dart';
import 'package:kundli/charts/charts.dart';
import 'package:kundli/l10n/gen/app_localizations.dart';
import 'package:kundli/main.dart';
import 'package:kundli/screens/consult/astrologer.dart';
import 'package:kundli/screens/free/tools.dart';
import 'package:kundli/state.dart';
import 'package:kundli/theme.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'consult_test.dart' as consult;
import 'review_ui_test.dart' show expectWholeWords, loadFonts;

const london = {'name': 'London', 'latitude': 51.51, 'longitude': -0.13, 'district': 'England'};

final queries = <Uri>[];

Map<String, Object?> panchang() => {
  'labels': {'labels': <String, Object>{}},
  'panchang': {
    'vara': 'ravi',
    'moon_sign': 1,
    for (final k in ['tithi', 'nakshatra', 'yoga', 'karana', 'choghadiya']) k: <Object>[],
  },
};

Future<http.Response> handle(http.Request r) async {
  queries.add(r.url);
  final Object? body = switch (r.url.path.replaceFirst('/api/v1', '')) {
    '/meta' => {
      'max_questions': 5,
      'free_sections': '*',
      'features': ['panchang'],
    },
    '/panchang' => panchang(),
    '/places/search' => {
      'results': [london],
    },
    '/profiles' => {
      'profiles': [
        {'id': 'p1', 'name': 'Asha', 'relation': 'self'},
      ],
    },
    '/horoscope' => {
      'date': '2026-12-25',
      'end': '2026-12-25',
      'moon_sign': 1,
      'text': {'title': 'H', 'sections': <Object>[]},
    },
    _ => null,
  };
  return http.Response(
    jsonEncode(body ?? {'detail': 'x'}),
    body == null ? 404 : 200,
    headers: {'content-type': 'application/json; charset=utf-8'},
  );
}

Future<void> open(WidgetTester tester, String route, {Size size = const Size(390, 2400), double scale = 1}) async {
  queries.clear();
  tester.view.physicalSize = size;
  tester.view.devicePixelRatio = 1;
  tester.platformDispatcher.textScaleFactorTestValue = scale;
  addTearDown(tester.view.reset);
  addTearDown(tester.platformDispatcher.clearTextScaleFactorTestValue);
  SharedPreferences.setMockInitialValues({'lang': 'en', 'token': 't', 'signedIn': true});
  final prefs = await SharedPreferences.getInstance();
  await tester.pumpWidget(
    ProviderScope(
      key: UniqueKey(),
      overrides: [
        prefsProvider.overrideWithValue(prefs),
        apiProvider.overrideWithValue(Api(prefs, client: MockClient(handle), base: 'http://test/api/v1')),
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
}

void main() {
  setUpAll(loadFonts);

  testWidgets('UI2-1: dialog titles can be read in both themes', (tester) async {
    for (final brightness in Brightness.values) {
      final tokens = brightness == Brightness.dark ? Tokens.dark : Tokens.light;
      await tester.pumpWidget(
        MaterialApp(
          key: ValueKey(brightness),
          theme: buildTheme(brightness, 'en'),
          home: const AlertDialog(title: Text('End the session?')),
        ),
      );
      await tester.pumpAndSettle();
      final color = DefaultTextStyle.of(tester.element(find.text('End the session?'))).style.color!;
      expect(contrast(color, tokens.surface), greaterThanOrEqualTo(4.5), reason: '$brightness');
    }
  });

  testWidgets('UI2-2: choosing a place shows that place\'s panchang at once', (tester) async {
    await open(tester, '/panchang');
    expect(find.textContaining('· Pune'), findsOneWidget);
    await tester.enterText(find.byType(TextField), 'Lon');
    await tester.pump(const Duration(milliseconds: 400));
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull);
    await tester.tap(find.widgetWithText(ListTile, 'London'));
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull);
    expect(find.textContaining('· London'), findsOneWidget);
    expect(queries.where((u) => u.path.endsWith('/panchang')).last.queryParameters['lat'], '51.51');
  });

  testWidgets('UI2-8: a long timing name stays whole at 360 px and 130%', (tester) async {
    await open(tester, '/panchang', size: const Size(360, 2400), scale: 1.3);
    expectWholeWords(tester, find.text('yamaganda'));
  });

  testWidgets('UI2-9: the horoscope opens on the person\'s own profile', (tester) async {
    await open(tester, '/horoscope');
    expect(queries.where((u) => u.path.endsWith('/horoscope')).single.queryParameters['profile'], 'p1');
  });

  testWidgets('UI2-5: a skills test that did not load offers to try again', (tester) async {
    var fail = true;
    Future<http.Response> server(http.Request r) async {
      if (r.url.path.endsWith('/astrologer/test')) {
        return fail ? http.Response('{}', 500) : http.Response('{"charts": []}', 200);
      }
      return handle(r);
    }

    SharedPreferences.setMockInitialValues({'token': 't', 'signedIn': true});
    final prefs = await SharedPreferences.getInstance();
    await tester.pumpWidget(
      ProviderScope(
        overrides: [
          prefsProvider.overrideWithValue(prefs),
          apiProvider.overrideWithValue(Api(prefs, client: MockClient(server), base: 'http://test/api/v1')),
        ],
        child: MaterialApp(
          localizationsDelegates: AppLocalizations.localizationsDelegates,
          supportedLocales: AppLocalizations.supportedLocales,
          home: Scaffold(body: SkillsTest(send: (action) async => true)),
        ),
      ),
    );
    await tester.pumpAndSettle();
    expect(find.text('Try again'), findsOneWidget);
    fail = false;
    await tester.tap(find.text('Try again'));
    await tester.pumpAndSettle();
    expect(find.text('Try again'), findsNothing);
    expect(find.byType(FilledButton), findsOneWidget);
  });

  testWidgets('UI2-7: titles and date labels are not cut off at 360 px and 130%', (tester) async {
    await open(tester, '/new', size: const Size(360, 2400), scale: 1.3);
    for (final text in ['Day', 'Month', 'Year']) {
      expectWholeWords(tester, find.text(text).first);
    }
    await open(tester, '/astrologer', size: const Size(360, 2400), scale: 1.3);
    expectWholeWords(tester, find.descendant(of: find.byType(AppBar), matching: find.byType(FittedBox)));
  });

  testWidgets('V2-S1: without a birth time the chart viewer opens D1, not an error', (tester) async {
    Future<http.Response> server(http.Request r) async {
      final path = r.url.path.replaceFirst('/api/v1', '');
      if (path == '/profiles/p1/vargas/9') return http.Response('{"detail": "birthTimeNeeded"}', 422);
      if (path == '/profiles/p1/vargas/1') {
        return http.Response(
          jsonEncode({
            'time_unknown': true,
            'lagna_sign': 0,
            'planets_by_sign': List.generate(12, (i) => <Object>[]),
          }),
          200,
          headers: {'content-type': 'application/json; charset=utf-8'},
        );
      }
      return handle(r);
    }

    SharedPreferences.setMockInitialValues({'token': 't', 'signedIn': true});
    final prefs = await SharedPreferences.getInstance();
    await tester.pumpWidget(
      ProviderScope(
        overrides: [
          prefsProvider.overrideWithValue(prefs),
          apiProvider.overrideWithValue(Api(prefs, client: MockClient(server), base: 'http://test/api/v1')),
        ],
        child: const MaterialApp(
          localizationsDelegates: AppLocalizations.localizationsDelegates,
          supportedLocales: AppLocalizations.supportedLocales,
          home: ChartsScreen(id: 'p1'),
        ),
      ),
    );
    await tester.pumpAndSettle();
    expect(find.text('Try again'), findsNothing);
    expect(find.byType(KundliChart), findsOneWidget);
  });

  testWidgets('UI2-12: an empty month choice says what it is for', (tester) async {
    await consult.Server().open(tester, '/astrologer/earnings');
    expect(find.text('Choose a month'), findsOneWidget);
    await consult.close(tester);
  });

  testWidgets('UI2-4: the private notes area has a name', (tester) async {
    final handle = tester.ensureSemantics();
    final server = consult.Server()
      ..applied = true
      ..side = 'astrologer'
      ..state = 'ended';
    await server.open(tester, '/consult/session/s1');
    await consult.settle(tester);
    expect(find.bySemanticsLabel(RegExp('Private notes')), findsWidgets);
    expect(tester.getSemantics(find.widgetWithText(TextField, '').first).label, isNotEmpty);
    await consult.close(tester);
    handle.dispose();
  });
}
