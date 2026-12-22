import 'dart:convert';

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

Future<void> open(WidgetTester tester, String lang) async {
  SharedPreferences.setMockInitialValues({'lang': lang});
  final prefs = await SharedPreferences.getInstance();
  final client = MockClient((request) async => http.Response(jsonEncode({'detail': 'x'}), 500));
  await tester.pumpWidget(
    ProviderScope(
      overrides: [
        prefsProvider.overrideWithValue(prefs),
        apiProvider.overrideWithValue(Api(prefs, client: client, base: 'http://test/api/v1')),
      ],
      child: const MediaQuery(data: MediaQueryData(disableAnimations: true), child: KundliApp()),
    ),
  );
  await tester.pumpAndSettle();
}

void main() {
  const create = {'mr': 'मोफत कुंडली बनवा', 'hi': 'मुफ़्त कुंडली बनाएँ', 'en': 'Create free kundli'};
  const required = {'mr': 'हे भरणे आवश्यक आहे.', 'hi': 'यह भरना ज़रूरी है।', 'en': 'This is required.'};
  const next = {'mr': 'पुढे', 'hi': 'आगे', 'en': 'Next'};

  for (final lang in create.keys) {
    testWidgets('home and form validation in $lang', (tester) async {
      tester.view.physicalSize = const Size(390, 1400);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.reset);
      await open(tester, lang);
      await tester.tap(find.text(create[lang]!));
      await tester.pumpAndSettle();
      await tester.tap(find.text(next[lang]!));
      await tester.pumpAndSettle();
      expect(find.text(required[lang]!), findsOneWidget);
      expect(tester.takeException(), isNull);
    });
  }

  testWidgets('every route opens and an unknown one gets the translated page', (tester) async {
    await open(tester, 'mr');
    for (final route in ['/kundlis', '/settings', '/privacy', '/admin', '/panchang', '/no-such-page']) {
      GoRouter.of(tester.element(find.byType(Scaffold).first)).go(route);
      await tester.pumpAndSettle();
      expect(tester.takeException(), isNull, reason: route);
      expect(find.textContaining('GoException'), findsNothing, reason: route);
    }
    expect(find.byIcon(Icons.explore_off_outlined), findsOneWidget);
  });
}
