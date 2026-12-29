import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kundli/api.dart';
import 'package:kundli/main.dart';
import 'package:kundli/screens/income_plan.dart';
import 'package:kundli/state.dart';
import 'package:kundli/widgets/data_rows.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  test('amounts and months as typed', () {
    expect(parseAmount('१,००,०००'), 100000);
    expect(parseAmount('two'), isNull);
    expect(parseMonth('२०२७-4'), '2027-04-01');
    expect(parseMonth('2027-13'), isNull);
    expect(grouped(1234567), '12,34,567');
    expect(grouped(-1000), '-1,000');
    expect(grouped(999.4), '999');
  });

  const calculate = {'mr': 'हिशेब करा', 'hi': 'हिसाब करें', 'en': 'Calculate'};
  for (final lang in calculate.keys) {
    testWidgets('the calculator sends the user numbers as fractions in $lang', (tester) async {
      tester.view.physicalSize = const Size(390, 2400);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.reset);
      SharedPreferences.setMockInitialValues({'lang': lang, 'token': 't'});
      final prefs = await SharedPreferences.getInstance();
      Map<String, dynamic>? sent;
      final client = MockClient((request) async {
        if (request.url.path.endsWith('/income-plan')) {
          sent = jsonDecode(request.body) as Map<String, dynamic>;
          return http.Response(
            jsonEncode({
              'months': [
                {'date': '2027-01-01', 'opening': 1000, 'profit': 20, 'taken_out': 10, 'closing': 1010},
              ],
              'totals': {'closing': 1010, 'taken_out': 10, 'added': 0},
            }),
            200,
          );
        }
        return http.Response('{}', 200);
      });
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
      GoRouter.of(tester.element(find.byType(Scaffold).first)).go('/income-plan');
      await tester.pumpAndSettle();
      // an empty form is not sent
      await tester.tap(find.text(calculate[lang]!));
      await tester.pumpAndSettle();
      expect(sent, isNull);
      await tester.enterText(find.byType(TextFormField).at(0), '1000');
      await tester.enterText(find.byType(TextFormField).at(1), '2');
      await tester.tap(find.text(calculate[lang]!));
      await tester.pumpAndSettle();
      expect(sent!['monthly_return'], 0.02);
      expect(sent!['reinvest_share'], 0.5);
      expect(find.byType(ResponsiveTable), findsOneWidget);
      expect(tester.takeException(), isNull);
    });
  }
}
