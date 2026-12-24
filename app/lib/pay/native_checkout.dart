import 'dart:async';

import 'package:razorpay_flutter/razorpay_flutter.dart';

import '../api.dart';
import 'gateway.dart';

/// Razorpay's own Android SDK, for physical goods and puja bookings only (see [providerFor]). What it reports back is
/// not sent anywhere: the gateway tells the server itself.
class NativeCheckout implements Checkout {
  @override
  Future<void> open(Map<String, Object> options) {
    final done = Completer<void>();
    final sheet = Razorpay();
    void finish([String? error]) {
      if (done.isCompleted) return;
      sheet.clear();
      error == null ? done.complete() : done.completeError(ApiException(error));
    }

    sheet.on(Razorpay.EVENT_PAYMENT_SUCCESS, (PaymentSuccessResponse _) => finish());
    sheet.on(
      Razorpay.EVENT_PAYMENT_ERROR,
      (PaymentFailureResponse r) => finish(r.code == Razorpay.PAYMENT_CANCELLED ? 'paymentCancelled' : 'paymentFailed'),
    );
    sheet.open(options);
    return done.future;
  }
}
