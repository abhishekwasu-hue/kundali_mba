import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kundli/api.dart';
import 'package:kundli/main.dart';
import 'package:kundli/payments.dart';
import 'package:kundli/screens/consult/call.dart';
import 'package:kundli/state.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

class Pay extends PaymentProvider {
  final paid = <Map<String, dynamic>>[];
  String? fails;

  @override
  Future<void> pay(Map<String, dynamic> intent) async {
    paid.add(intent);
    if (fails case final code?) throw ApiException(code);
  }
}

class Media extends CallMedia {
  bool on = false;
  Map<String, dynamic>? ticket;

  @override
  bool get connected => on;
  @override
  Future<void> connect(Map<String, dynamic> t) async {
    ticket = t;
    on = true;
    notifyListeners();
  }

  @override
  Future<void> setMicrophone(bool value) async {}
  @override
  Future<void> setCamera(bool value) async {}
  @override
  Future<void> leave() async {
    on = false;
    notifyListeners();
  }

  @override
  Widget? remoteVideo() => const Placeholder();
}

const quote = {
  'price_paise': 10000,
  'discount_paise': 0,
  'tax_rate_bps': 500,
  'tax_inclusive': false,
  'tax_paise': 500,
  'total_paise': 10500,
  'product': 'physical_good',
  'path': 'gateway',
  'refund_terms': 'refundTermsGoods',
};

class Server {
  Server({this.features = const ['store', 'puja', 'live_sessions']});

  final List<String> features;
  final calls = <String>[];
  final bodies = <String, dynamic>{};
  bool unpaid = false;

  http.Response _json(Object body, [int status = 200]) => http.Response.bytes(
    utf8.encode(jsonEncode(body)),
    status,
    headers: {'content-type': 'application/json; charset=utf-8'},
  );

  Future<http.Response> handle(http.Request r) async {
    final path = r.url.path.replaceFirst('/api/v1', '');
    final call = '${r.method} $path';
    calls.add(call);
    if (r.body.isNotEmpty) bodies[call] = jsonDecode(r.body);
    switch (call) {
      case 'GET /meta':
        return _json({'features': features, 'max_questions': 5, 'free_sections': '*'});
      case 'GET /me':
        return _json({'age_confirmed': true});
      case 'GET /store/items':
        final puja = r.url.queryParameters['kind'] == 'puja';
        return _json({
          'items': [
            {
              'id': 'i1',
              'name': puja ? 'Evening puja' : 'Brass lamp',
              'about': 'A traditional item.',
              'price_paise': 10000,
              if (!puja) 'available': true,
              if (puja)
                'slots': [
                  {'id': 's1', 'starts_at': '2027-01-01T05:00:00Z', 'left': 3},
                ],
            },
          ],
        });
      case 'POST /store/price':
        return _json(quote);
      case 'POST /store/orders':
        return _json({
          'order': {'id': 'o0'},
          'payment': {'path': 'gateway', 'payment_id': 'p1'},
        }, 201);
      case 'GET /store/orders/o0':
        return _json({'status': 'awaiting_payment'});
      case 'POST /store/orders/o0/pay':
        return _json({
          'payment': {'path': 'gateway', 'payment_id': 'p0'},
        });
      case 'GET /store/orders':
        return _json({
          'items': [
            if (unpaid)
              {
                'id': 'o0',
                'status': 'awaiting_payment',
                'lines': [
                  {'name': 'Brass lamp'},
                ],
                'price_paise': 10000,
                'tracking': '',
                'can_cancel': true,
                'can_return': false,
                'can_pay': true,
                'pay_paise': 10500,
                'product': 'physical_good',
                'starts_at': null,
                'live_id': null,
              },
            {
              'id': 'o1',
              'status': 'delivered',
              'lines': [
                {'name': 'Brass lamp'},
              ],
              'price_paise': 10000,
              'tracking': 'AWB1',
              'can_cancel': true,
              'can_return': true,
              'starts_at': null,
              'live_id': null,
            },
            {
              'id': 'o2',
              'status': 'paid',
              'lines': [
                {'name': 'Evening talk'},
              ],
              'price_paise': 0,
              'tracking': '',
              'can_cancel': false,
              'can_return': false,
              'starts_at': '2027-01-01T05:00:00Z',
              'live_id': 'l1',
            },
          ],
        });
      case 'POST /store/orders/o1/cancel':
      case 'POST /store/orders/o1/return':
        return _json({});
      case 'GET /live/sessions':
        return _json({
          'items': [
            {
              'id': 'l1',
              'title': 'Evening talk',
              'about': 'A talk.',
              'host': 'Host',
              'starts_at': '2027-01-01T05:00:00Z',
              'left': 5,
              'free': true,
            },
          ],
        });
      case 'GET /me/live/hosting':
        return _json({
          'items': [
            {'id': 'l1', 'title': 'Evening talk', 'state': 'scheduled'},
          ],
        });
      case 'POST /live/sessions/l1/orders':
        return _json({'payment': null}, 201);
      case 'POST /live/sessions/l1/join':
        return _json({'url': 'wss://x', 'token': 't', 'host': true});
      case 'POST /live/sessions/l1/start':
        return _json({'state': 'live'});
      case 'POST /live/sessions/l1/end':
        return _json({'state': 'ended'});
    }
    return _json({'detail': 'featureOff'}, 404);
  }
}

/// The stars turn for ever, so pumpAndSettle would never return.
Future<void> settle(WidgetTester tester) async {
  for (var i = 0; i < 8; i++) {
    await tester.pump(const Duration(milliseconds: 300));
  }
}

Future<(Pay, Media)> start(WidgetTester tester, Server server, String path) async {
  tester.view.physicalSize = const Size(390, 3200);
  tester.view.devicePixelRatio = 1;
  addTearDown(tester.view.reset);
  SharedPreferences.setMockInitialValues({'lang': 'en', 'token': 't', 'signedIn': true});
  final prefs = await SharedPreferences.getInstance();
  final pay = Pay();
  final media = Media();
  await tester.pumpWidget(
    ProviderScope(
      overrides: [
        prefsProvider.overrideWithValue(prefs),
        apiProvider.overrideWithValue(Api(prefs, client: MockClient(server.handle), base: 'http://x/api/v1')),
        paymentProvidersProvider.overrideWithValue({'gateway': pay}),
        callMediaProvider.overrideWithValue(() => media),
      ],
      child: const KundliApp(),
    ),
  );
  await settle(tester);
  GoRouter.of(tester.element(find.byType(Scaffold).first)).go(path);
  await settle(tester);
  return (pay, media);
}

Future<void> tap(WidgetTester tester, Finder finder) async {
  await tester.ensureVisible(finder);
  await tester.tap(finder);
  await settle(tester);
}

void main() {
  testWidgets('a closed payment sheet leads to the same order in My orders, where it is paid', (tester) async {
    final server = Server()..unpaid = true;
    final (pay, _) = await start(tester, server, '/store');
    pay.fails = 'paymentCancelled';
    await tap(tester, find.byTooltip('More'));
    await tap(tester, find.text('See the price'));
    for (final field in ['name', 'phone', 'line1', 'city', 'state', 'pincode']) {
      await tester.enterText(find.byKey(ValueKey('address_$field')), '411001');
    }
    await tap(tester, find.textContaining('105.00').last);
    expect(server.calls, contains('GET /store/orders/o0'));
    expect(find.text('The payment was not completed.'), findsOneWidget);
    pay.fails = null;
    await tap(tester, find.widgetWithText(FilledButton, 'Pay ₹105.00'));
    expect(server.calls, contains('POST /store/orders/o0/pay'));
    expect(server.calls.where((c) => c == 'POST /store/orders'), hasLength(1));
    expect(pay.paid.last['payment_id'], 'p0');
  });

  testWidgets('goods: price with tax and refund terms first, then an order with the address', (tester) async {
    final server = Server();
    final (pay, _) = await start(tester, server, '/store');
    expect(find.text('Delivery address'), findsNothing);
    await tap(tester, find.byTooltip('More'));
    await tap(tester, find.text('See the price'));
    expect(server.calls, isNot(contains('POST /store/orders')));
    await tap(tester, find.textContaining('105.00').last);
    expect(find.text('Please fill in the needed details.'), findsOneWidget);
    for (final (field, value) in [
      ('name', 'Test Buyer'),
      ('phone', '9876543210'),
      ('line1', '1 Road'),
      ('city', 'Pune'),
      ('state', 'MH'),
      ('pincode', '411001'),
    ]) {
      await tester.enterText(find.byKey(ValueKey('address_$field')), value);
    }
    await tap(tester, find.textContaining('105.00').last);
    expect(server.bodies['POST /store/orders']['expected_total_paise'], 10500);
    expect(server.bodies['POST /store/orders']['lines'], [
      {'item_id': 'i1', 'qty': 1},
    ]);
    expect(pay.paid.single['payment_id'], 'p1');
  });

  testWidgets('puja: a slot and places', (tester) async {
    final server = Server();
    await start(tester, server, '/puja');
    await tap(tester, find.byKey(const ValueKey('slot_s1')));
    await tap(tester, find.byTooltip('More'));
    await tap(tester, find.text('See the price'));
    expect(server.bodies['POST /store/price'], containsPair('slot_id', 's1'));
    expect(server.bodies['POST /store/price'], containsPair('places', 2));
  });

  testWidgets('orders: cancel after a question, return with a reason, join a live ticket', (tester) async {
    final server = Server();
    final (_, media) = await start(tester, server, '/store/orders');
    await tap(tester, find.text('Cancel order'));
    await tap(tester, find.widgetWithText(FilledButton, 'Cancel order'));
    expect(server.calls, contains('POST /store/orders/o1/cancel'));
    await tap(tester, find.text('Return the item'));
    await tester.enterText(find.byKey(const ValueKey('returnReason')), 'broken');
    await tap(tester, find.widgetWithText(FilledButton, 'Return the item'));
    expect(server.bodies['POST /store/orders/o1/return'], {'reason': 'broken'});
    await tap(tester, find.text('Join the session'));
    expect(media.on, isTrue);
  });

  testWidgets('live: reserve a free place; the host starts, joins and ends', (tester) async {
    final server = Server();
    await start(tester, server, '/live');
    expect(find.text('This session is not recorded.'), findsOneWidget);
    await tap(tester, find.textContaining('Reserve a place'));
    expect(server.calls, contains('POST /live/sessions/l1/orders'));
    await tap(tester, find.text('Start the session'));
    await tap(tester, find.text('Join the session'));
    await tap(tester, find.text('End the session'));
    expect(server.calls, contains('POST /live/sessions/l1/end'));
  });

  testWidgets('with the modules off there is no link to them', (tester) async {
    await start(tester, Server(features: const []), '/');
    expect(find.text('Shop'), findsNothing);
    expect(find.text('Puja booking'), findsNothing);
    expect(find.text('Live sessions'), findsNothing);
  });
}
