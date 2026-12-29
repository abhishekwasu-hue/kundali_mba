import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kundli/api.dart';
import 'package:kundli/main.dart';
import 'package:kundli/payments.dart';
import 'package:kundli/screens/money/common.dart';
import 'package:kundli/screens/money/reports.dart';
import 'package:kundli/state.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

class FakePay implements PaymentProvider {
  final paid = <Map<String, dynamic>>[];

  @override
  Future<void> pay(Map<String, dynamic> intent) async => paid.add(intent);
}

class Server {
  Server({this.features = const ['paid_reports', 'subscriptions'], this.signedIn = true});

  final List<String> features;
  final bool signedIn;
  final calls = <String>[];
  final bodies = <String, Map<String, dynamic>>{};
  final keys = <String>[];
  final saved = <String>[];
  final pay = FakePay();
  bool adult = true, held = false, cancelled = false;
  int balance = 0;
  String subPath = 'gateway';

  http.Response _json(Object body, [int status = 200]) => http.Response.bytes(
    utf8.encode(jsonEncode(body)),
    status,
    headers: {'content-type': 'application/json; charset=utf-8'},
  );

  Map<String, dynamic> _list(List<Object> items) => {'items': items, 'next_cursor': null};

  static const invoice = {
    'id': 'i1',
    'number': 'KM/26-27/000001',
    'issued_at': '2026-12-20T10:00:00Z',
    'description': 'reportCareer',
    'taxable_paise': 42288,
    'tax_rate_bps': 1800,
    'tax_inclusive': true,
    'tax_paise': 7612,
    'total_paise': 49900,
    'sac': '999',
    'gstin': '',
    'seller': {'name': 'Test seller', 'address': 'Pune'},
    'buyer': {'email': 'a@b.in', 'phone': null},
    'credit_notes': [
      {'number': 'CN/26-27/000001', 'issued_at': '2026-12-21T10:00:00Z', 'total_paise': 49900},
    ],
  };

  Future<http.Response> handle(http.Request r) async {
    final call = '${r.method} ${r.url.path.replaceFirst('/api/v1', '')}';
    calls.add(call);
    if (r.body.isNotEmpty) bodies[call] = jsonDecode(r.body) as Map<String, dynamic>;
    if (r.headers['idempotency-key'] case final key?) keys.add(key);
    switch (call) {
      case 'GET /meta':
        return _json({'max_questions': 5, 'free_sections': '*', 'features': features});
      case 'GET /me':
        return _json({'age_confirmed': adult});
      case 'PATCH /me':
        adult = true;
        return _json({});
      case 'GET /profiles':
        return _json({
          'profiles': [
            {'id': 'p1', 'name': 'Asha', 'relation': 'self'},
          ],
        });
      case 'GET /reports/catalogue':
        return _json(
          _list([
            {
              'id': 'questions',
              'name': 'reportQuestions',
              'about': 'reportQuestionsAbout',
              'price_paise': 49900,
              'max_questions': 5,
              'on_sale': true,
            },
          ]),
        );
      case 'POST /quotes':
        return _json({
          'id': 'q1',
          'product_id': bodies[call]!['product_id'],
          'path': 'gateway',
          'price_paise': 49900,
          'discount_paise': 0,
          'tax_rate_bps': 1800,
          'tax_inclusive': false,
          'tax_paise': 8982,
          'total_paise': 58882,
          'refund_terms': 'refundTermsDigital',
        }, 201);
      case 'POST /reports/orders':
      case 'POST /subscriptions':
        return _json({
          'payment': {'payment_id': 'pay1', 'path': 'gateway'},
        }, 201);
      case 'POST /me/wallet/recharges':
        return _json({'payment_id': 'pay2', 'path': 'gateway'}, 201);
      case 'GET /reports/orders':
        return _json(
          _list([
            if (held || calls.contains('POST /reports/orders'))
              {'id': 'o1', 'report_id': 'career', 'status': 'ready', 'created_at': '2026-12-20T10:00:00Z'},
          ]),
        );
      case 'GET /reports/orders/o1/pdf':
        return http.Response.bytes([37, 80, 68, 70], 200, headers: {'content-type': 'application/pdf'});
      case 'GET /me/invoices':
        return _json(_list([if (held) invoice]));
      case 'GET /me/invoices/i1':
        return _json(invoice);
      case 'GET /me/wallet':
        return _json({
          'balance_paise': balance,
          'lots': [
            if (balance > 0) {'funding': 'gateway_web', 'remaining_paise': balance, 'promo': false},
          ],
        });
      case 'GET /me/wallet/history':
        return _json(
          _list([
            if (balance > 0) {'id': 2, 'kind': 'recharge', 'amount_paise': balance, 'at': '2026-12-20T10:00:00Z'},
          ]),
        );
      case 'GET /plans':
        return _json(
          _list([
            {'id': 'monthly', 'name': 'planMonthly', 'price_paise': 9900, 'period_days': 30, 'on_sale': true},
            {'id': 'yearly', 'name': 'planYearly', 'price_paise': null, 'period_days': 365, 'on_sale': false},
          ]),
        );
      case 'GET /me/subscription':
      case 'POST /me/subscription/cancel':
        if (call.startsWith('POST')) cancelled = true;
        return _json({
          'subscription': held
              ? {
                  'plan_id': 'monthly',
                  'status': 'active',
                  'path': subPath,
                  'cancel_at_period_end': cancelled,
                  'period_end': '2027-01-20T10:00:00Z',
                }
              : null,
          'entitlements': <String>[],
        });
      default:
        return _json({}, 404);
    }
  }

  Future<void> open(
    WidgetTester tester,
    String route, {
    bool gateway = false,
    double width = 390,
    String lang = 'en',
  }) async {
    tester.view.physicalSize = Size(width, 3000);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    SharedPreferences.setMockInitialValues({
      'lang': lang,
      if (signedIn) ...{'token': 't', 'signedIn': true},
    });
    final prefs = await SharedPreferences.getInstance();
    await tester.pumpWidget(
      ProviderScope(
        key: UniqueKey(),
        overrides: [
          prefsProvider.overrideWithValue(prefs),
          apiProvider.overrideWithValue(Api(prefs, client: MockClient(handle), base: 'http://test/api/v1')),
          paymentProvidersProvider.overrideWithValue({if (gateway) 'gateway': pay}),
          platformProvider.overrideWithValue('web'),
          savePdfProvider.overrideWithValue((Uint8List bytes, name) async => saved.add(name)),
        ],
        child: const MediaQuery(data: MediaQueryData(disableAnimations: true), child: KundliApp()),
      ),
    );
    await tester.pumpAndSettle();
    GoRouter.of(tester.element(find.byType(Scaffold).first)).go(route);
    await tester.pumpAndSettle();
  }
}

Future<void> tap(WidgetTester tester, Finder finder) async {
  await tester.ensureVisible(finder);
  await tester.tap(finder);
  await tester.pumpAndSettle();
}

Future<void> fillOrder(WidgetTester tester) async {
  await tester.enterText(find.widgetWithText(TextField, 'Your question (up to 300 characters)'), 'Career change?');
  await tap(tester, find.text('See the price'));
}

void main() {
  testWidgets('no money entry points with the flags off and nothing held', (tester) async {
    for (final route in ['/settings', '/']) {
      await Server(features: []).open(tester, route);
      for (final title in ['Detailed reports', 'My reports', 'Plans', 'Wallet', 'Invoices', 'My subscription']) {
        expect(find.text(title), findsNothing, reason: '$route $title');
      }
    }
  });

  testWidgets('what the account holds stays reachable with the flags off', (tester) async {
    final server = Server(features: [])
      ..held = true
      ..balance = 100;
    await server.open(tester, '/settings');
    expect(find.text('Detailed reports'), findsNothing);
    expect(find.text('Plans'), findsNothing);
    for (final title in ['My reports', 'My subscription', 'Wallet', 'Invoices']) {
      expect(find.text(title), findsOneWidget);
    }
    await tap(tester, find.text('Wallet'));
    expect(find.text('Add money'), findsNothing);
    expect(find.textContaining('Added credit'), findsOneWidget);
  });

  testWidgets('price, tax, total and terms come before paying; no order without a payment path', (tester) async {
    final server = Server();
    await server.open(tester, '/reports/order/questions');
    await fillOrder(tester);
    for (final text in ['₹499.00', 'Tax 18%', '₹89.82', '₹588.82']) {
      expect(find.text(text), findsOneWidget);
    }
    expect(find.textContaining('A full refund is given'), findsOneWidget);
    expect(find.textContaining('Payments are not available yet'), findsOneWidget);
    expect(find.textContaining('Pay ₹'), findsNothing);
    expect(server.calls, isNot(contains('POST /reports/orders')));
  });

  testWidgets('a configured path orders with the quote, after the age is confirmed once', (tester) async {
    final server = Server()..adult = false;
    await server.open(tester, '/reports/order/questions', gateway: true);
    await fillOrder(tester);
    await tap(tester, find.text('Cancel'));
    expect(server.calls, isNot(contains('POST /quotes')));
    await tap(tester, find.text('See the price'));
    await tap(tester, find.text('I am 18 or older'));
    expect(server.bodies['PATCH /me'], {'age_confirmed': true});
    await tap(tester, find.text('Pay ₹588.82'));
    final body = server.bodies['POST /reports/orders']!;
    expect(body['quote_id'], 'q1');
    expect(body['profile_ids'], ['p1']);
    expect(body['questions'], [
      {'text': 'Career change?'},
    ]);
    expect(body['pay_with'], 'new_payment');
    expect(server.keys, ['report-q1']);
    expect(server.pay.paid.single['payment_id'], 'pay1');
    expect(find.text('Download PDF'), findsOneWidget);
  });

  testWidgets('wallet credit pays without a payment provider', (tester) async {
    final server = Server()..balance = 100000;
    await server.open(tester, '/reports/order/questions');
    await fillOrder(tester);
    await tap(tester, find.textContaining('Pay from wallet'));
    expect(server.bodies['POST /reports/orders']!['pay_with'], 'wallet');
    expect(server.pay.paid, isEmpty);
  });

  testWidgets('a finished report gives its PDF', (tester) async {
    final server = Server()..held = true;
    await server.open(tester, '/reports/library');
    await tap(tester, find.text('Download PDF'));
    expect(server.saved, ['report-career.pdf']);
  });

  testWidgets('a guest is asked to sign in before buying', (tester) async {
    await Server(signedIn: false).open(tester, '/reports/order/questions');
    expect(find.text('Please sign in first.'), findsOneWidget);
    expect(find.text('See the price'), findsNothing);
  });

  testWidgets('recharge packs follow the consultation flags and quote first', (tester) async {
    final server = Server(features: ['consult_chat']);
    await server.open(tester, '/wallet', gateway: true);
    await tap(tester, find.text('₹200'));
    expect(server.bodies['POST /quotes']!['amount_paise'], 20000);
    await tap(tester, find.text('Pay ₹588.82'));
    expect(server.bodies['POST /me/wallet/recharges'], {'quote_id': 'q1'});
    expect(server.pay.paid.single['payment_id'], 'pay2');
  });

  testWidgets('invoice list and detail with its credit note', (tester) async {
    final server = Server(features: [])..held = true;
    await server.open(tester, '/invoices');
    await tap(tester, find.text('Career report'));
    expect(find.text('KM/26-27/000001'), findsOneWidget);
    expect(find.text('CN/26-27/000001'), findsOneWidget);
    expect(find.text('Tax 18% (included)'), findsOneWidget);
  });

  testWidgets('plans: choose, see the quote, subscribe', (tester) async {
    final server = Server();
    await server.open(tester, '/plans', gateway: true);
    expect(find.text('This is not on sale right now.'), findsOneWidget);
    await tap(tester, find.text('Choose this plan'));
    await tap(tester, find.text('Pay ₹588.82'));
    expect(server.bodies['POST /subscriptions']!['plan_id'], 'monthly');
    expect(server.keys, ['subscribe-q1']);
  });

  testWidgets('the summary names what is bought and how it renews', (tester) async {
    await Server().open(tester, '/plans', gateway: true);
    await tap(tester, find.text('Choose this plan'));
    expect(tester.widget<Text>(find.byKey(const ValueKey('quoteItem'))).data, 'Monthly plan');
    expect(
      tester.widget<Text>(find.byKey(const ValueKey('quoteRenewal'))).data,
      'Renews every 30 days at ₹99.00 until you cancel.',
    );
  });

  testWidgets('the wallet lists its movements and marks the pack that a shortfall needs', (tester) async {
    final server = Server(features: ['consult_chat'])..balance = 100000;
    await server.open(tester, '/wallet?need=15000');
    expect(find.text('Money added'), findsOneWidget);
    expect(find.text('+₹1,000.00'), findsOneWidget);
    expect(find.text('To continue, add at least ₹150.00.'), findsOneWidget);
    expect(
      find.ancestor(
        of: find.text('₹200'),
        matching: find.byWidgetPredicate((w) => w is Semantics && w.properties.selected == true),
      ),
      findsOneWidget,
    );
  });

  test('rupees are grouped the Indian way, and whole amounts may drop the paise', () {
    expect(money(179900, 'en'), '₹1,799.00');
    expect(money(1234567800, 'en'), '₹1,23,45,678.00');
    expect(money(-5, 'en'), '-₹0.05');
    expect(money(100000, 'mr', whole: true), '₹१,०००');
  });

  testWidgets('cancelling keeps the paid period; a store plan is cancelled in the store', (tester) async {
    final server = Server()..held = true;
    await server.open(tester, '/subscription');
    expect(find.text('Renews on 20 January 2027'), findsOneWidget);
    await tap(tester, find.text('Cancel subscription'));
    await tap(tester, find.widgetWithText(FilledButton, 'Cancel subscription'));
    expect(find.text('Ends on 20 January 2027'), findsOneWidget);

    final store = Server()
      ..held = true
      ..subPath = 'play';
    await store.open(tester, '/subscription');
    expect(find.text('Cancel this subscription in the app store.'), findsOneWidget);
    expect(find.text('Cancel subscription'), findsNothing);
  });

  testWidgets('the screens fit 320 px in every language', (tester) async {
    final server = Server()
      ..held = true
      ..balance = 100000;
    const routes = ['/settings', '/reports', '/reports/library', '/plans', '/subscription', '/wallet', '/invoices/i1'];
    for (final lang in ['mr', 'hi', 'en']) {
      for (final route in [...routes, '/reports/order/questions', '/invoices']) {
        await server.open(tester, route, width: 320, lang: lang);
        expect(tester.takeException(), isNull, reason: '$lang $route');
      }
      // the quote with both pay buttons
      await server.open(tester, '/reports/order/questions', width: 320, lang: lang, gateway: true);
      await tester.enterText(find.byType(TextField).first, 'Career change?');
      await tap(tester, find.byType(FilledButton).first);
      expect(find.byType(OutlinedButton), findsOneWidget);
      expect(tester.takeException(), isNull, reason: '$lang quote');
    }
  });
}
