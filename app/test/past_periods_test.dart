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

Map<String, dynamic> view(String lang, bool? happened) => {
  'lang': lang,
  'flagged': true,
  'time_unknown': false,
  'questions': [
    {'id': 'pp.a', 'start': '2010-02-01', 'end': '2011-03-04', 'age': 20, 'text': 'QUESTION', 'happened': happened},
  ],
  'answered': happened == null ? 0 : 1,
  'min_answers': 4,
  'ranking': happened == null
      ? []
      : [
          {'birth_time': '07:45', 'offset_minutes': 0, 'match': 80, 'lagna': 0, 'd9_lagna': 1, 'd10_lagna': 2},
        ],
  'available': happened == null ? [] : ['D1'],
};

void main() {
  const yes = {'mr': 'होय', 'hi': 'हाँ', 'en': 'Yes'};
  const ranked = {
    'mr': 'उत्तरांशी जुळणाऱ्या संभाव्य जन्मवेळा',
    'hi': 'उत्तरों से मेल खाते संभावित जन्म समय',
    'en': 'Possible birth times that fit your answers',
  };

  for (final lang in yes.keys) {
    testWidgets('an answer is sent, shown and taken back in $lang', (tester) async {
      tester.view.physicalSize = const Size(390, 1400);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.reset);
      SharedPreferences.setMockInitialValues({'lang': lang, 'token': 't'});
      final prefs = await SharedPreferences.getInstance();
      bool? happened;
      final sent = <Object?>[];
      final client = MockClient((request) async {
        if (request.url.path.endsWith('/past-periods')) {
          if (request.method == 'PUT') {
            happened = (jsonDecode(request.body) as Map)['answers']['pp.a'] as bool?;
            sent.add(happened);
          }
          return http.Response.bytes(utf8.encode(jsonEncode(view(lang, happened))), 200);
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
      GoRouter.of(tester.element(find.byType(Scaffold).first)).go('/kundli/k1/past');
      await tester.pumpAndSettle();
      expect(find.text('QUESTION'), findsOneWidget);
      expect(find.text(ranked[lang]!), findsNothing);
      await tester.tap(find.text(yes[lang]!));
      await tester.pumpAndSettle();
      expect(find.text(ranked[lang]!), findsOneWidget);
      await tester.tap(find.text(yes[lang]!));
      await tester.pumpAndSettle();
      expect(sent, [true, null]);
      expect(tester.takeException(), isNull);
    });
  }
}
