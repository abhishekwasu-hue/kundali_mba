import 'dart:async';
import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:in_app_purchase_android/billing_client_wrappers.dart';
import 'package:in_app_purchase_android/in_app_purchase_android.dart';
import 'package:in_app_purchase_platform_interface/in_app_purchase_platform_interface.dart';
import 'package:kundli/api.dart';
import 'package:kundli/main.dart';
import 'package:kundli/pay/gateway.dart';
import 'package:kundli/pay/native_checkout.dart';
import 'package:kundli/pay/play.dart';
import 'package:kundli/payments.dart';
import 'package:kundli/state.dart';
import 'package:shared_preferences/shared_preferences.dart';

class FakeCheckout implements Checkout {
  final opened = <Map<String, Object>>[];

  @override
  Future<void> open(Map<String, Object> options) async => opened.add(options);
}

class FakeShop implements PlayShop {
  final events = StreamController<PlayPurchase>.broadcast(sync: true);
  final bought = <(String, String)>[];
  final plans = <String?>[];
  List<PlayPurchase> answer = const [];
  bool offered = true, restoreFails = false;
  int restored = 0;

  @override
  Stream<PlayPurchase> get purchases => events.stream;

  @override
  Future<bool> buy(String productId, String accountId, {String? basePlanId}) async {
    bought.add((productId, accountId));
    plans.add(basePlanId);
    if (offered) answer.forEach(events.add);
    return offered;
  }

  @override
  Future<void> restore() async {
    restored++;
    if (restoreFails) throw StateError('no billing');
  }
}

class FakePlatform extends InAppPurchasePlatform {
  final events = StreamController<List<PurchaseDetails>>.broadcast(sync: true);
  bool available = true;
  List<ProductDetails> products = [];
  PurchaseParam? bought;
  int restored = 0;

  @override
  Stream<List<PurchaseDetails>> get purchaseStream => events.stream;

  @override
  Future<bool> isAvailable() async => available;

  @override
  Future<ProductDetailsResponse> queryProductDetails(Set<String> identifiers) async =>
      ProductDetailsResponse(productDetails: products, notFoundIDs: const []);

  @override
  Future<bool> buyNonConsumable({required PurchaseParam purchaseParam}) async {
    bought = purchaseParam;
    return true;
  }

  @override
  Future<void> restorePurchases({String? applicationUserName}) async => restored++;
}

SubscriptionOfferDetailsWrapper offer(String? id) => SubscriptionOfferDetailsWrapper(
  basePlanId: 'monthly',
  offerId: id,
  offerTags: const [],
  offerIdToken: id ?? 'base',
  pricingPhases: const [
    PricingPhaseWrapper(
      billingCycleCount: 0,
      billingPeriod: 'P1M',
      formattedPrice: '₹99',
      priceAmountMicros: 99000000,
      priceCurrencyCode: 'INR',
      recurrenceMode: RecurrenceMode.infiniteRecurring,
    ),
  ],
);

const intent = {
  'payment_id': 'pay1',
  'store': {'product_id': 'career_play', 'account_id': 'pay1'},
};
const done = PlayPurchase(PlayState.purchased, accountId: 'pay1', token: 'token-1');

Matcher fails(String code) => throwsA(isA<ApiException>().having((e) => e.code, 'code', code));

void main() {
  late FakeShop shop;
  late List<Map<String, dynamic>> verified;
  String? refusal;
  late Api api;
  late PlayPayment play;

  setUp(() async {
    SharedPreferences.setMockInitialValues({'token': 't', 'signedIn': true});
    shop = FakeShop();
    verified = [];
    refusal = null;
    api = Api(
      await SharedPreferences.getInstance(),
      base: 'http://test/api/v1',
      client: MockClient((r) async {
        verified.add(jsonDecode(r.body) as Map<String, dynamic>);
        return refusal == null ? http.Response('{}', 200) : http.Response(jsonEncode({'detail': refusal}), 503);
      }),
    );
    play = PlayPayment(shop, api);
  });

  test('the gateway sheet gets what the server made, and nothing else', () async {
    final checkout = FakeCheckout();
    await GatewayPayment(checkout).pay({
      'amount_paise': 100,
      'currency': 'INR',
      'gateway': {'key_id': 'k', 'order_id': 'order_1'},
    });
    await GatewayPayment(checkout).pay({
      'amount_paise': 100,
      'currency': 'INR',
      'gateway': {'key_id': 'k', 'subscription_id': 'sub_1'},
    });
    expect(checkout.opened, [
      {'key': 'k', 'name': 'Kundli', 'order_id': 'order_1', 'amount': 100, 'currency': 'INR'},
      {'key': 'k', 'name': 'Kundli', 'subscription_id': 'sub_1'},
    ]);
    expect(() => GatewayPayment(checkout).pay({}), fails('paymentsUnavailable'));
  });

  test('a Play purchase is done only when the server has verified its token', () async {
    shop.answer = [done];
    await play.pay(intent);
    expect(shop.bought, [('career_play', 'pay1')]);
    expect(verified, [
      {'payment_id': 'pay1', 'purchase_token': 'token-1'},
    ]);
    refusal = 'purchaseNotVerified';
    await expectLater(play.pay(intent), fails('purchaseNotVerified'));
    expect(() => play.pay({}), fails('paymentsUnavailable'));
  });

  test('cancelled, failed, pending and unstartable purchases say so and verify nothing', () async {
    for (final (state, code) in [
      (PlayState.cancelled, 'paymentCancelled'),
      (PlayState.failed, 'paymentFailed'),
      (PlayState.pending, 'paymentPending'),
    ]) {
      shop.answer = [PlayPurchase(state)];
      await expectLater(play.pay(intent), fails(code));
    }
    shop.offered = false;
    await expectLater(play.pay(intent), fails('paymentFailed'));
    expect(verified, isEmpty);
  });

  test('one sheet at a time; purchases found later are reported once each', () async {
    final first = play.pay(intent);
    await expectLater(play.pay(intent), fails('paymentPending'));
    for (final other in const [
      PlayPurchase(PlayState.cancelled, accountId: 'other'),
      PlayPurchase(PlayState.failed, accountId: 'other'),
      PlayPurchase(PlayState.pending, accountId: 'other'),
      PlayPurchase(PlayState.purchased, accountId: 'old', token: 'seen', acknowledged: true),
      PlayPurchase(PlayState.purchased, token: 'nobody'),
      PlayPurchase(PlayState.purchased, accountId: 'earlier', token: 'late'),
    ]) {
      shop.events.add(other);
    }
    await pumpEventQueue();
    expect([for (final v in verified) v['payment_id']], ['earlier']);
    shop.events.add(done);
    await first;
    refusal = 'somethingWrong';
    shop.events.add(done); // nobody waits: the failure stays with the server's own notification
    await pumpEventQueue();
    shop.restoreFails = true;
    await play.restore();
    await play.restore();
    expect(shop.restored, 2);
    play.dispose();
  });

  test('what the store plugin reports is read by its state and our payment id', () {
    PlayPurchase read(PurchaseStatus status, {bool android = true}) {
      final data = PurchaseVerificationData(localVerificationData: '', serverVerificationData: 'tok', source: 'x');
      final details = android
          ? GooglePlayPurchaseDetails(
              productID: 'p',
              verificationData: data,
              transactionDate: '0',
              status: status,
              billingClientPurchase: const PurchaseWrapper(
                orderId: 'o',
                packageName: 'n',
                purchaseTime: 0,
                purchaseToken: 'tok',
                signature: '',
                products: ['p'],
                isAutoRenewing: false,
                originalJson: '',
                isAcknowledged: true,
                purchaseState: PurchaseStateWrapper.purchased,
                obfuscatedAccountId: 'pay1',
              ),
            )
          : PurchaseDetails(productID: '', verificationData: data, transactionDate: null, status: status);
      return playPurchase(details);
    }

    expect(read(PurchaseStatus.purchased).state, PlayState.purchased);
    expect(read(PurchaseStatus.restored).accountId, 'pay1');
    expect(read(PurchaseStatus.restored).acknowledged, isTrue);
    expect(read(PurchaseStatus.pending).state, PlayState.pending);
    expect(read(PurchaseStatus.canceled, android: false).state, PlayState.cancelled);
    expect(read(PurchaseStatus.error, android: false).accountId, '');
  });

  test('the Play shop buys the base plan and carries our payment id', () async {
    debugDefaultTargetPlatformOverride = TargetPlatform.linux; // keeps the plugin from installing its real platform
    addTearDown(() => debugDefaultTargetPlatformOverride = null);
    final platform = InAppPurchasePlatform.instance = FakePlatform();
    final real = GooglePlayShop();
    final seen = <PlayPurchase>[];
    final listening = real.purchases.listen(seen.add);
    addTearDown(listening.cancel);

    platform.available = false;
    expect(await real.buy('m_play', 'pay1'), isFalse);
    platform.available = true;
    expect(await real.buy('m_play', 'pay1'), isFalse, reason: 'Play has no such product');

    platform.products = GooglePlayProductDetails.fromProductDetails(
      ProductDetailsWrapper(
        description: 'd',
        name: 'n',
        productId: 'm_play',
        productType: ProductType.subs,
        title: 't',
        subscriptionOfferDetails: [offer('trial'), offer(null)],
      ),
    );
    expect(await real.buy('m_play', 'pay1'), isTrue);
    expect(platform.bought!.applicationUserName, 'pay1');
    expect((platform.bought!.productDetails as GooglePlayProductDetails).offerToken, 'base');

    platform.bought = null;
    expect(await real.buy('m_play', 'pay1', basePlanId: 'yearly'), isFalse, reason: 'no such base plan');
    expect(platform.bought, isNull);
    expect(await real.buy('m_play', 'pay1', basePlanId: 'monthly'), isTrue);
    expect((platform.bought!.productDetails as GooglePlayProductDetails).offerToken, 'base');

    platform.products = [
      ProductDetails(id: 'career_play', title: 't', description: 'd', price: '1', rawPrice: 1, currencyCode: 'INR'),
    ];
    expect(await real.buy('career_play', 'pay2'), isTrue);
    expect(platform.bought!.productDetails.id, 'career_play');

    platform.events.add([
      PurchaseDetails(
        productID: '',
        verificationData: PurchaseVerificationData(localVerificationData: '', serverVerificationData: '', source: 'x'),
        transactionDate: null,
        status: PurchaseStatus.canceled,
      ),
    ]);
    await pumpEventQueue();
    expect(seen.single.state, PlayState.cancelled);
    await real.restore();
    expect(platform.restored, 1);
  });

  test('a path is offered only when the server has its keys and the build has its sheet', () async {
    Future<Set<String>> paths(Object? payments, {Checkout? checkout, PlayShop? store}) async {
      final container = ProviderContainer(
        overrides: [
          apiProvider.overrideWithValue(api),
          metaProvider.overrideWith((ref) async => {'payments': ?payments}),
          checkoutProvider.overrideWithValue(checkout),
          playShopProvider.overrideWithValue(store),
        ],
      );
      addTearDown(container.dispose);
      container.listen(paymentProvidersProvider, (_, _) {});
      await container.read(metaProvider.future);
      return container.read(paymentProvidersProvider).keys.toSet();
    }

    final checkout = FakeCheckout();
    expect(await paths(null, checkout: checkout, store: shop), isEmpty);
    expect(await paths({'gateway': false, 'play': false}, checkout: checkout, store: shop), isEmpty);
    expect(await paths({'gateway': true, 'play': true}), isEmpty);
    expect(await paths({'gateway': true, 'play': true}, checkout: checkout), {'gateway'});
    expect(await paths({'gateway': true, 'play': true}, store: shop), {'play'});
    expect(shop.restored, 1);
  });

  test('a subscription is bought on the base plan the server named', () async {
    shop.answer = [done];
    await play.pay({
      'payment_id': 'pay1',
      'store': {'product_id': 'm_play', 'account_id': 'pay1', 'base_plan_id': 'monthly'},
    });
    expect(shop.plans, ['monthly']);
  });

  testWidgets('purchases are listened for and restored from the start, and again after each sign-in', (tester) async {
    SharedPreferences.setMockInitialValues({});
    final prefs = await SharedPreferences.getInstance();
    final guest = Api(
      prefs,
      base: 'http://test/api/v1',
      client: MockClient(
        (r) async => http.Response(
          r.url.path.endsWith('/meta')
              ? jsonEncode({
                  'payments': {'play': true},
                })
              : r.url.path.endsWith('/verify') && r.url.path.contains('otp')
              ? jsonEncode({'token': 't2'})
              : '{}',
          200,
        ),
      ),
    );
    tester.view
      ..physicalSize = const Size(1280, 900)
      ..devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    Future<void> settle() async {
      for (var i = 0; i < 5; i++) {
        await tester.pump(const Duration(milliseconds: 100));
      }
    }

    await tester.pumpWidget(
      ProviderScope(
        overrides: [
          prefsProvider.overrideWithValue(prefs),
          apiProvider.overrideWithValue(guest),
          playShopProvider.overrideWithValue(shop),
        ],
        child: const KundliApp(),
      ),
    );
    await settle();
    expect(shop.events.hasListener, isTrue);
    expect(shop.restored, 0, reason: 'nobody is signed in');
    await guest.verifyCode('a@example.com', '123456');
    await settle();
    expect(shop.restored, 1);
  });

  test('the Android app has Play, the native gateway sheet', () {
    final container = ProviderContainer();
    addTearDown(container.dispose);
    debugDefaultTargetPlatformOverride = TargetPlatform.android;
    expect(container.read(playShopProvider), isA<GooglePlayShop>());
    expect(container.read(checkoutProvider), isA<NativeCheckout>());
    debugDefaultTargetPlatformOverride = null;
  });
}
