import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

/// Where the server is told the purchase is made.
final platformProvider = Provider<String>(
  (ref) => kIsWeb ? 'web' : (defaultTargetPlatform == TargetPlatform.iOS ? 'ios' : 'android'),
);

/// Takes the money for one payment path the server chose ('gateway', 'play', 'storekit'), from the payment intent it
/// returned. Returning only means the payment sheet finished: the server grants from its own verified events.
abstract class PaymentProvider {
  Future<void> pay(Map<String, dynamic> intent);
}

/// The configured paths. None yet: no payment SDK is built in, so the app says that payments are not available and
/// creates no order.
final paymentProvidersProvider = Provider<Map<String, PaymentProvider>>((ref) => const {});
