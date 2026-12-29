import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kundli/api.dart';
import 'package:kundli/l10n/gen/app_localizations.dart';
import 'package:kundli/main.dart';
import 'package:kundli/screens/pages.dart';
import 'package:kundli/state.dart';
import 'package:kundli/widgets/common.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

Future<GoRouter> open(WidgetTester tester, String route) async {
  tester.view.physicalSize = const Size(390, 1400);
  tester.view.devicePixelRatio = 1;
  addTearDown(tester.view.reset);
  SharedPreferences.setMockInitialValues({'lang': 'en'});
  final prefs = await SharedPreferences.getInstance();
  final client = MockClient((r) async => http.Response(jsonEncode({'detail': 'not found'}), 404));
  await tester.pumpWidget(
    ProviderScope(
      key: UniqueKey(),
      overrides: [
        prefsProvider.overrideWithValue(prefs),
        apiProvider.overrideWithValue(Api(prefs, client: client, base: 'http://test/api/v1')),
      ],
      child: MediaQuery(
        data: MediaQueryData.fromView(tester.view).copyWith(disableAnimations: true),
        child: const KundliApp(),
      ),
    ),
  );
  await tester.pumpAndSettle();
  final router = GoRouter.of(tester.element(find.byType(Scaffold).first))..go(route);
  await tester.pumpAndSettle();
  return router;
}

String path(GoRouter router) => router.routerDelegate.currentConfiguration.uri.path;

Future<void> show(WidgetTester tester, Widget body) async {
  SharedPreferences.setMockInitialValues({'lang': 'en'});
  final prefs = await SharedPreferences.getInstance();
  await tester.pumpWidget(
    ProviderScope(
      overrides: [prefsProvider.overrideWithValue(prefs)],
      child: MaterialApp(
        localizationsDelegates: AppLocalizations.localizationsDelegates,
        supportedLocales: AppLocalizations.supportedLocales,
        home: Scaffold(body: body),
      ),
    ),
  );
  await tester.pumpAndSettle();
}

void main() {
  test('every screen below the tabs has a parent to go back to', () {
    expect(parentOf('/bookings/7'), '/bookings');
    expect(parentOf('/reports/document/7'), '/reports/library');
    expect(parentOf('/rites/shraddha/book'), '/rites');
    expect(parentOf('/family/calendar'), '/family/board');
    expect(parentOf('/wallet'), '/');
  });

  testWidgets('a screen opened by its address has Back, for the button and the system', (tester) async {
    for (final back in [() => tester.tap(find.byType(BackButton)), () => tester.binding.handlePopRoute()]) {
      final router = await open(tester, '/help/new');
      await back();
      await tester.pumpAndSettle();
      expect(path(router), '/help');
    }
  });

  testWidgets('a tab has no Back, and the address follows a pushed screen', (tester) async {
    final router = await open(tester, '/settings');
    expect(find.byType(BackButton), findsNothing);
    router.push('/help');
    await tester.pumpAndSettle();
    expect(router.routeInformationProvider.value.uri.path, '/help');
    await tester.tap(find.byType(BackButton));
    await tester.pumpAndSettle();
    expect(path(router), '/settings');
  });

  testWidgets('on the first step of the form opened by its address, Back leads home', (tester) async {
    final router = await open(tester, '/new');
    await tester.tap(find.byType(BackButton));
    await tester.pumpAndSettle();
    expect(path(router), '/');
  });

  testWidgets('what does not exist or is switched off offers no retry', (tester) async {
    for (final error in [ApiException('not found', 404), ApiException('featureOff')]) {
      await show(
        tester,
        Loader<int>(key: UniqueKey(), id: '', load: () async => throw error, builder: (_, _) => const Text('')),
      );
      expect(find.text('Try again'), findsNothing);
    }
    await show(
      tester,
      Loader<int>(
        key: UniqueKey(),
        id: '',
        load: () async => throw ApiException('offline'),
        builder: (_, _) => const Text(''),
      ),
    );
    expect(find.text('Try again'), findsOneWidget);
  });

  testWidgets('what needs an account asks to sign in', (tester) async {
    await show(
      tester,
      SingleChildScrollView(
        child: Loader<int>(
          id: '',
          load: () async => throw ApiException('signInFirst', 403),
          builder: (_, _) => const Text(''),
        ),
      ),
    );
    expect(find.text('Please sign in first.'), findsOneWidget);
    expect(find.text('Try again'), findsNothing);
  });

  testWidgets('a price added below the fold is scrolled into view', (tester) async {
    tester.view.physicalSize = const Size(400, 600);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    var shown = false;
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: StatefulBuilder(
            builder: (context, setState) => SingleChildScrollView(
              child: Column(
                children: [
                  TextButton(onPressed: () => setState(() => shown = true), child: const Text('choose')),
                  const SizedBox(height: 900),
                  if (shown) const Reveal(child: SizedBox(height: 200, child: Text('pay'))),
                ],
              ),
            ),
          ),
        ),
      ),
    );
    await tester.tap(find.text('choose'));
    await tester.pumpAndSettle();
    expect(tester.getBottomLeft(find.byType(Reveal)).dy, lessThanOrEqualTo(600));
  });
}
