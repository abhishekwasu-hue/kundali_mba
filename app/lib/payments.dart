import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'pay/gateway.dart';
import 'pay/native_checkout.dart';
import 'pay/play.dart';
import 'pay/web_checkout_stub.dart' if (dart.library.js_interop) 'pay/web_checkout.dart';
import 'state.dart';

/// Where the server is told the purchase is made.
final platformProvider = Provider<String>(
  (ref) => kIsWeb ? 'web' : (defaultTargetPlatform == TargetPlatform.iOS ? 'ios' : 'android'),
);

/// Takes the money for one payment path the server chose ('gateway', 'play', 'storekit'), from the payment intent it
/// returned. Returning only means the payment sheet finished: the server grants from its own verified events.
abstract class PaymentProvider {
  Future<void> pay(Map<String, dynamic> intent);
}

/// Razorpay Checkout in a browser and in the Android app; null elsewhere.
final checkoutProvider = Provider<Checkout?>(
  (ref) => !kIsWeb && defaultTargetPlatform == TargetPlatform.android ? NativeCheckout() : webCheckout(),
);

/// What the Android app may pay with the card gateway (docs/modules/billing_router.md). Everything digital goes
/// through Google Play there, whatever a server's configuration says.
const physicalProducts = {'physical_good', 'physical_service'};

/// Also allowed by the gateway on Android: credit for one-to-one live sessions with a person (never digital goods,
/// never AI), sent there by the owner's switch (docs/STORE_BILLING.md). The server decides the path.
const gatewayOnAndroid = {...physicalProducts, 'session_credit'};

/// The provider for a server quote, or null when this build must not or cannot take that money.
PaymentProvider? providerFor(Map<String, PaymentProvider> providers, Map<String, dynamic> quote, String platform) {
  if (platform == 'android' && quote['path'] == 'gateway' && !gatewayOnAndroid.contains(quote['product'])) return null;
  return providers[quote['path']];
}

/// Google Play in the Android app; null elsewhere.
final playShopProvider = Provider<PlayShop?>(
  (ref) => !kIsWeb && defaultTargetPlatform == TargetPlatform.android ? GooglePlayShop() : null,
);

/// The paths this build can take money on. A path is there only when the server has that provider's keys (/meta);
/// otherwise the app says that payments are not available and creates no order. There is no StoreKit path yet.
final paymentProvidersProvider = Provider<Map<String, PaymentProvider>>((ref) {
  final ready = ref.watch(metaProvider).value?['payments'];
  if (ready is! Map) return const {};
  final checkout = ready['gateway'] == true ? ref.watch(checkoutProvider) : null;
  final shop = ready['play'] == true ? ref.watch(playShopProvider) : null;
  PlayPayment? play;
  if (shop != null) {
    final api = ref.watch(apiProvider);
    play = PlayPayment(shop, api);
    final found = play;
    void restore() => unawaited(found.restore()); // a purchase paid for but not yet reported
    api.onSignedIn = restore;
    ref.onDispose(() {
      api.onSignedIn = null;
      found.dispose();
    });
    if (api.signedIn) restore();
  }
  return {if (checkout != null) 'gateway': GatewayPayment(checkout), 'play': ?play};
});
