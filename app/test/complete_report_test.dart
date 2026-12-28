import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kundli/api.dart';
import 'package:kundli/complete_model.dart';
import 'package:kundli/main.dart';
import 'package:kundli/state.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// An invented person.
Map<String, dynamic> profile([Map<String, dynamic>? complete]) => {
  'id': 'p1',
  'name': 'नमुना',
  'gender': 'female',
  'birth': {
    'birth_date': '1990-04-12',
    'birth_time': '07:45:00',
    'time_accuracy': 'exact',
    'place_name': 'Pune',
    'latitude': 18.52,
    'longitude': 73.86,
  },
  'karma': {'activity': 'job_private'},
  'questions': <Object>[],
  'relation': 'self',
  'permission_confirmed': false,
  'daily_horoscope': false,
  'complete': ?complete,
};

class Calls {
  Map<String, dynamic>? saved, order;
  int writes = 0;
}

Future<Calls> open(
  WidgetTester tester,
  String route, {
  double width = 390,
  Map<String, dynamic>? complete,
  String lang = 'mr',
  List<String> features = const ['paid_reports', 'report_complete'],
}) async {
  tester.view.physicalSize = Size(width, 8000);
  tester.view.devicePixelRatio = 1;
  addTearDown(tester.view.reset);
  SharedPreferences.setMockInitialValues({'lang': lang, 'token': 't', 'signedIn': true});
  final prefs = await SharedPreferences.getInstance();
  final calls = Calls();
  http.Response json(Object body) => http.Response.bytes(
    utf8.encode(jsonEncode(body)),
    200,
    headers: {'content-type': 'application/json; charset=utf-8'},
  );
  final client = MockClient((r) async {
    final path = r.url.path.replaceFirst('/api/v1', '');
    if (path == '/meta') return json({'max_questions': 5, 'free_sections': '*', 'features': features});
    if (path == '/me') return json({'age_confirmed': true});
    if (path == '/me/wallet') return json({'balance_paise': 100000, 'lots': <Object>[]});
    if (path == '/profiles') {
      return json({
        'profiles': [profile(complete)],
      });
    }
    if (path == '/profiles/p1' && r.method == 'PUT') {
      calls.writes++;
      calls.saved = jsonDecode(utf8.decode(r.bodyBytes)) as Map<String, dynamic>;
      return json({'id': 'p1'});
    }
    if (path == '/profiles/p1/history') return json({'items': <Object>[]});
    if (path == '/reports/catalogue') {
      return json({
        'items': [
          {
            'id': 'complete',
            'name': 'reportComplete',
            'about': 'reportCompleteAbout',
            'price_paise': 100,
            'max_questions': 0,
            'on_sale': true,
          },
        ],
      });
    }
    if (path == '/quotes') {
      return json({
        'id': 'q1',
        'product_id': 'complete',
        'path': 'gateway',
        'price_paise': 100,
        'discount_paise': 0,
        'tax_rate_bps': 1800,
        'tax_inclusive': true,
        'tax_paise': 15,
        'total_paise': 100,
        'refund_terms': 'refundTermsDigital',
      });
    }
    if (path == '/reports/orders' && r.method == 'POST') {
      calls.order = jsonDecode(r.body) as Map<String, dynamic>;
      return json({'payment': <String, Object>{}});
    }
    if (path == '/reports/orders') {
      return json({
        'items': [
          {'id': 'o1', 'report_id': 'complete', 'status': 'ready', 'created_at': '2026-12-20T10:00:00Z'},
        ],
        'next_cursor': null,
      });
    }
    if (path == '/reports/orders/o1/document') {
      return json({
        'kind': 'complete',
        'name': 'नमुना',
        'lang': 'mr',
        'chart_style': 'north',
        'sections': [
          {
            'id': 'glance',
            'title': 'एका नजरेत',
            'intro': <String>[],
            'system': null,
            'blocks': [
              {'type': 'note', 'text': 'करिअर: चांगले.'},
            ],
          },
        ],
      });
    }
    return http.Response('{}', 404);
  });
  await tester.pumpWidget(
    ProviderScope(
      key: UniqueKey(),
      overrides: [
        prefsProvider.overrideWithValue(prefs),
        apiProvider.overrideWithValue(Api(prefs, client: client, base: 'http://test/api/v1')),
      ],
      child: const MediaQuery(data: MediaQueryData(disableAnimations: true), child: KundliApp()),
    ),
  );
  await tester.pumpAndSettle();
  GoRouter.of(tester.element(find.byType(Scaffold).first)).go(route);
  await tester.pumpAndSettle();
  return calls;
}

Finder field(String name) => find.byKey(ValueKey('cp_${name}0'));

Future<void> expand(WidgetTester tester) async {
  await tester.tap(find.byKey(const ValueKey('cp_details')));
  await tester.pumpAndSettle();
}

Future<void> tap(WidgetTester tester, Finder finder) async {
  await tester.ensureVisible(finder);
  await tester.tap(finder);
  await tester.pumpAndSettle();
}

const full = {
  'education': 'B.Com',
  'profession': 'लेखापाल',
  'experience_years': 9,
  'current_role': 'व्यवस्थापक',
  'employer_type': 'both',
  'family_business': {'kind': 'दुकान', 'run_by': 'वडील', 'wish': 'expand'},
  'country': 'भारत',
  'abroad': 'planning',
  'marital_status': 'married',
  'spouse_profession': 'शिक्षक',
  'children_count': 2,
  'children_birth_years': [2016, 2019],
  'trading': 'learning',
  'trading_years': 1,
  'events': [
    {'kind': 'marriage', 'year': 2014, 'month': 5},
  ],
  'questions': ['परदेशात जाणे जमेल का?'],
  'compare': {
    'lagna_sign': 0,
    'lagna_degree': 12.5,
    'moon_nakshatra': 3,
    'balance_lord': 'moon',
    'balance_years': 4,
    'balance_months': 0,
    'balance_days': 12,
  },
};

void main() {
  group('the details object', () {
    test('goes through the form unchanged', () {
      expect(completeProblems(completeForm(full)), isEmpty);
      expect(completeOf(completeForm(full)), full);
    });

    test('is absent when nothing was filled in', () {
      expect(completeOf(completeForm(null)), isNull);
    });

    test('takes Devanagari digits and names what cannot be used', () {
      final form = completeForm(null)
        ..['experience_years'] = '१२'
        ..['children_birth_years'] = '२०१६ २०१९';
      expect(completeOf(form), {
        'experience_years': 12,
        'children_birth_years': [2016, 2019],
      });
      form
        ..['experience_years'] = '75'
        ..['children_birth_years'] = '16'
        ..['lagna_degree'] = '30'
        ..['balance_years'] = '4'
        ..['events'] = [
          {'kind': 'marriage', 'month': '13', 'year': '2014'},
        ];
      expect(completeProblems(form), {
        'experience_years',
        'children_birth_years',
        'lagna_degree',
        'events',
        'balance_lord',
      });
    });
  });

  for (final (lang, width) in [('mr', 320.0), ('hi', 390.0), ('en', 1280.0)]) {
    testWidgets('every input shows without overflow ($lang, $width)', (tester) async {
      await open(tester, '/reports/order/complete', width: width, complete: full, lang: lang);
      expect(find.byType(SwitchListTile), findsNWidgets(2));
      await expand(tester);
      expect(tester.takeException(), isNull);
      expect(find.text('B.Com'), findsOneWidget);
      expect(find.text('परदेशात जाणे जमेल का?'), findsOneWidget);
    });
  }

  testWidgets('the details are saved to the profile, then the report is ordered', (tester) async {
    final calls = await open(tester, '/reports/order/complete');
    await expand(tester);
    await tester.enterText(field('profession'), 'लेखापाल');
    await tap(tester, find.byKey(const ValueKey('cp_abroad_planning')));
    await tap(tester, find.byKey(const ValueKey('cp_add_event')));
    await tester.enterText(field('month'), '५');
    await tester.enterText(field('year'), '2014');
    await tap(tester, find.byKey(const ValueKey('cp_add_question')));
    await tester.enterText(find.byKey(const ValueKey('cp_question_00')), 'परदेशात जाणे जमेल का?');
    await tester.pumpAndSettle();
    await tap(tester, find.byType(FilledButton).first);
    expect(calls.saved!['complete'], {
      'profession': 'लेखापाल',
      'abroad': 'planning',
      'events': [
        {'kind': 'first_job', 'year': 2014, 'month': 5},
      ],
      'questions': ['परदेशात जाणे जमेल का?'],
    });
    expect(calls.saved!['birth'], profile()['birth']);
    expect(calls.saved, isNot(contains('id')));
    await tap(tester, find.byIcon(Icons.account_balance_wallet_outlined));
    expect(calls.writes, 1);
    expect(calls.order, containsPair('report_id', 'complete'));
    expect(calls.order, containsPair('chart_style', 'north'));
    expect(calls.order, containsPair('kp', true));
    expect(calls.order, containsPair('lalkitab', true));
  });

  testWidgets('a wrong value stops the order', (tester) async {
    final calls = await open(tester, '/reports/order/complete');
    await expand(tester);
    await tester.enterText(field('experience_years'), '99');
    await tester.pumpAndSettle();
    await tap(tester, find.byType(FilledButton).first);
    expect(calls.writes, 0);
    expect(find.byIcon(Icons.account_balance_wallet_outlined), findsNothing);
  });

  testWidgets('nothing changed, nothing saved', (tester) async {
    final calls = await open(tester, '/reports/order/complete', complete: full);
    await tap(tester, find.byType(FilledButton).first);
    expect(calls.writes, 0);
    expect(find.byIcon(Icons.account_balance_wallet_outlined), findsOneWidget);
  });

  testWidgets('the profile editor keeps the details', (tester) async {
    final calls = await open(tester, '/profiles/p1', complete: full);
    await tap(tester, find.widgetWithText(FilledButton, 'जतन करा'));
    expect(calls.saved!['complete'], full);
  });

  testWidgets('the profile editor leaves the details alone while the report is off', (tester) async {
    final calls = await open(tester, '/profiles/p1', features: const ['paid_reports']);
    expect(find.byKey(const ValueKey('cp_details')), findsNothing);
    await tap(tester, find.widgetWithText(FilledButton, 'जतन करा'));
    expect(calls.saved, isNot(contains('complete')));
  });

  testWidgets('a ready complete report opens in the app', (tester) async {
    await open(tester, '/reports/library');
    await tap(tester, find.byKey(const ValueKey('read_o1')));
    expect(find.text('संपूर्ण महापत्रिका'), findsOneWidget);
    expect(find.text('करिअर: चांगले.'), findsOneWidget);
    // a copy to share is always offered: it leaves out health, marriage and children
    expect(find.byIcon(Icons.share_outlined), findsOneWidget);
  });
}
