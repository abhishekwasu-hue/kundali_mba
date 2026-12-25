import 'dart:convert';
import 'dart:io';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kundli/api.dart';
import 'package:kundli/main.dart';
import 'package:kundli/payments.dart';
import 'package:kundli/screens/money/common.dart';
import 'package:kundli/state.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'calls_test.dart' as voice;
import 'consult_test.dart' as consult;
import 'money_test.dart' as money_test;
import 'vastu_test.dart' as vastu;

http.Response reply(Object body, [int status = 200]) => http.Response.bytes(
  utf8.encode(jsonEncode(body)),
  status,
  headers: {'content-type': 'application/json; charset=utf-8'},
);

/// The Vastu routes with the report on sale or not, and the money routes its purchase uses.
class Shop extends vastu.Fake {
  Shop({super.features});

  int? price = 29900;
  bool consentNeeded = false, noPlanThere = false, waiting = false, ordered = false;
  int balance = 100000;
  final orders = <Map<String, Object>>[];
  final keys = <String>[];
  final pay = money_test.FakePay();

  @override
  Future<http.Response> handle(http.Request r) async {
    final call = '${r.method} ${r.url.path.replaceFirst('/api/v1', '')}';
    final handled = switch (call) {
      'GET /me' => reply({'age_confirmed': true}),
      'GET /me/wallet' => reply({'balance_paise': balance}),
      'GET /reports/orders' => reply({'items': orders, 'next_cursor': null}),
      'GET /vastu/properties/v1/report' => reply({
        'product_id': 'vastu',
        'price_paise': price,
        'currency': 'INR',
        'on_sale': price != null,
        'waiting': waiting,
        'orders': [
          for (final o in orders)
            if (o['status'] != 'awaiting_payment') o,
        ],
      }),
      'POST /quotes' => reply({
        'id': 'q1',
        'product': 'report',
        'product_id': 'vastu',
        'path': 'gateway',
        'price_paise': 29900,
        'discount_paise': 0,
        'tax_rate_bps': 1800,
        'tax_inclusive': true,
        'tax_paise': 4561,
        'total_paise': 29900,
        'refund_terms': 'refundTermsDigital',
      }, 201),
      _ => null,
    };
    if (handled != null) {
      calls.add(call);
      if (r.body.isNotEmpty) bodies[call] = jsonDecode(r.body);
      return handled;
    }
    if (call == 'POST /vastu/properties/v1/report/orders') {
      calls.add(call);
      if (consentNeeded) return reply({'detail': 'needConsent'}, 422);
      if (ordered) {
        // another screen or device bought it meanwhile
        orders.add({'id': 'o0', 'report_id': 'vastu', 'status': 'queued', 'created_at': '2026-12-25T10:00:00Z'});
        return reply({'detail': 'reportOrdered'}, 409);
      }
      final body = jsonDecode(r.body) as Map<String, dynamic>;
      bodies[call] = body;
      keys.add('${r.headers['idempotency-key']}');
      final order = <String, Object>{
        'id': 'o1',
        'report_id': 'vastu',
        'property_id': 'v1',
        'status': body['pay_with'] == 'wallet' ? 'queued' : 'awaiting_payment',
        'created_at': '2026-12-25T10:00:00Z',
      };
      orders.add(order);
      return reply({
        'order': order,
        'quote': {'id': 'q1'},
        'payment': {'payment_id': 'pay1'},
      }, 201);
    }
    if (call == 'POST /me/consents') consentNeeded = false;
    if (noPlanThere && r.url.path.endsWith('/checks') && r.url.queryParameters.containsKey('floor')) {
      calls.add('$call?${r.url.query}');
      return reply({'detail': 'not found'}, 404);
    }
    return super.handle(r);
  }
}

Future<void> start(WidgetTester tester, Shop server) async {
  tester.view.physicalSize = const Size(390, 2400);
  tester.view.devicePixelRatio = 1;
  addTearDown(tester.view.reset);
  SharedPreferences.setMockInitialValues({'lang': 'en', 'token': 't', 'signedIn': true});
  final prefs = await SharedPreferences.getInstance();
  await tester.pumpWidget(
    ProviderScope(
      overrides: [
        prefsProvider.overrideWithValue(prefs),
        apiProvider.overrideWithValue(Api(prefs, client: MockClient(server.handle), base: 'http://x/api/v1')),
        paymentProvidersProvider.overrideWithValue({'gateway': server.pay}),
        platformProvider.overrideWithValue('web'),
      ],
      child: const KundliApp(),
    ),
  );
  await vastu.settle(tester);
  GoRouter.of(tester.element(find.byType(Scaffold).first)).go('/vastu/property/v1');
  await vastu.settle(tester);
}

final buy = find.byKey(const ValueKey('buyVastu'));
final download = find.byKey(const ValueKey('pdf'));

class Risen extends consult.Server {
  @override
  Future<http.Response> handle(http.Request r) async {
    final reply_ = await super.handle(r);
    return r.method == 'POST' && r.url.path.endsWith('/sessions') ? reply({'detail': 'priceChanged'}, 409) : reply_;
  }
}

class RisenSlot extends voice.CallServer {
  @override
  Future<http.Response> handle(http.Request r) async {
    final answer = await super.handle(r);
    return r.method == 'POST' && r.url.path.endsWith('/appointments') ? reply({'detail': 'priceChanged'}, 409) : answer;
  }
}

void main() {
  testWidgets('the report is not offered when it is not on sale or its switch is off', (tester) async {
    final server = Shop()..price = null;
    await start(tester, server);
    await vastu.openTab(tester, 'report');
    expect(server.calls, contains('GET /vastu/properties/v1/report'));
    expect(buy, findsNothing);
    expect(download, findsNothing);
    expect(find.textContaining('₹'), findsNothing);

    await tester.pumpWidget(const SizedBox());
    final off = Shop(features: const ['vastu', 'vastu_experts']);
    await start(tester, off);
    await vastu.openTab(tester, 'report');
    expect(buy, findsNothing);
    expect(off.calls, isNot(contains('GET /vastu/properties/v1/report')));
  });

  testWidgets('bought with the wallet: the floor on screen, one order, then it is in the library', (tester) async {
    final server = Shop()..consentNeeded = true;
    await start(tester, server);
    await vastu.openTab(tester, 'report');
    expect(find.textContaining('₹299.00'), findsOneWidget);
    await vastu.tap(tester, buy);
    expect(server.bodies['POST /quotes'], containsPair('product_id', 'vastu'));
    await vastu.tap(tester, find.textContaining('wallet'));
    // storage consent first, then the same order again
    await vastu.tap(tester, find.widgetWithText(FilledButton, 'I agree'));
    final body = server.bodies['POST /vastu/properties/v1/report/orders']! as Map;
    expect(body, containsPair('pay_with', 'wallet'));
    expect(body, containsPair('floor', 0));
    expect(body, containsPair('quote_id', 'q1'));
    expect(body, containsPair('lang', 'en'));
    expect(server.keys, ['wallet-q1']);
    expect(find.text('Vastu report'), findsWidgets);
    expect(server.pay.paid, isEmpty);
  });

  testWidgets('paid through the payment sheet: not offered again while it is confirmed', (tester) async {
    final server = Shop()..balance = 0;
    await start(tester, server);
    await vastu.openTab(tester, 'report');
    await vastu.tap(tester, buy);
    expect(find.textContaining('wallet'), findsNothing);
    await vastu.tap(tester, find.textContaining('Pay ₹299.00'));
    expect(server.pay.paid, [
      {'payment_id': 'pay1'},
    ]);
    expect(server.keys, ['vastu-q1']);
    await vastu.tap(tester, find.byType(BackButton));
    expect(buy, findsNothing);
    server.orders.single['status'] = 'ready';
    await vastu.tap(tester, find.widgetWithText(TextButton, 'Refresh'));
    expect(download, findsOneWidget);
  });

  testWidgets('an order waiting for its payment or for its report has no second buy button', (tester) async {
    final server = Shop()..waiting = true;
    await start(tester, server);
    await vastu.openTab(tester, 'report');
    expect(buy, findsNothing);
    expect(find.textContaining('Waiting for the payment'), findsOneWidget);
    server.waiting = false; // the quote expired without a payment
    await vastu.tap(tester, find.widgetWithText(TextButton, 'Refresh'));
    expect(buy, findsOneWidget);

    server.ordered = true;
    await vastu.tap(tester, buy);
    await vastu.tap(tester, find.textContaining('wallet'));
    expect(find.textContaining('still being prepared'), findsOneWidget);
    expect(buy, findsNothing);
    expect(find.textContaining('wallet'), findsNothing);
    expect(find.text('Being prepared'), findsOneWidget);
  });

  testWidgets('the checks are asked for the floor on the screen, and fall back when it holds no plan', (tester) async {
    final server = Shop();
    await start(tester, server);
    await vastu.openTab(tester, 'checks');
    expect(server.calls, contains('GET /vastu/properties/v1/checks?lang=en&floor=0'));

    await tester.pumpWidget(const SizedBox());
    final empty = Shop()..noPlanThere = true;
    await start(tester, empty);
    await vastu.openTab(tester, 'checks');
    expect(empty.calls, contains('GET /vastu/properties/v1/checks?lang=en'));
    expect(find.textContaining('matches the tradition'), findsWidgets);
  });

  testWidgets('a changed price is fetched again, and the rate shown goes with the request', (tester) async {
    final server = Risen();
    await server.open(tester, '/consult/request/a1');
    await consult.tap(tester, find.widgetWithText(FilledButton, 'Request a chat'));
    expect(server.bodies['POST /sessions'], containsPair('rate_paise', 1500));
    expect(find.text('The price has changed. Please check it again.'), findsOneWidget);
    expect(server.calls.where((c) => c == 'GET /astrologers/a1'), hasLength(2));
    await consult.close(tester);
  });

  testWidgets('the same for an appointment', (tester) async {
    final server = RisenSlot();
    await server.open(tester, '/consult/book/a1?type=voice');
    await consult.tap(tester, find.byType(ChoiceChip).first);
    await consult.tap(tester, find.text('Confirm booking'));
    expect(server.bodies['POST /appointments'], containsPair('rate_paise', 2000));
    expect(find.text('The price has changed. Please check it again.'), findsOneWidget);
    expect(server.calls.where((c) => c == 'GET /appointments/slots'), hasLength(2));
    await consult.close(tester);
  });

  test('the wallet is topped up only for what it pays for', () {
    expect(rechargeFlags, ['consult_chat', 'consult_voice', 'consult_video']);
  });

  test('nothing is backed up or moved to another device by Android', () {
    final manifest = File('android/app/src/main/AndroidManifest.xml').readAsStringSync();
    expect(manifest, contains('android:allowBackup="false"'));
    expect(manifest, contains('android:dataExtractionRules="@xml/data_extraction_rules"'));
    final rules = File('android/app/src/main/res/xml/data_extraction_rules.xml').readAsStringSync();
    for (final part in ['cloud-backup', 'device-transfer', 'domain="sharedpref"']) {
      expect(rules, contains(part));
    }
  });
}
