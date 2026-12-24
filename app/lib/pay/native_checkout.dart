import 'dart:async';

import 'package:flutter/services.dart';
import 'package:flutter/widgets.dart';
import 'package:razorpay_flutter/razorpay_flutter.dart';

import '../api.dart';
import 'gateway.dart';

/// Razorpay's own Android SDK, for physical goods and puja bookings only (see [providerFor]). What it reports back is
/// not sent anywhere: the gateway tells the server itself. Whatever is not a success for this order is a failure here,
/// and the screen then asks the server how the order stands.
class NativeCheckout implements Checkout {
  NativeCheckout({this.resumeGrace = const Duration(seconds: 5)});

  /// How long after the app is in front again a lost sheet is still waited for.
  final Duration resumeGrace;

  static const _channel = MethodChannel('razorpay_flutter');

  /// A result the plugin kept because nobody was waiting for it.
  Future<Object?> _resync() async {
    try {
      return await _channel.invokeMethod<Object?>('resync');
    } catch (_) {
      return null;
    }
  }

  @override
  Future<void> open(Map<String, Object> options) async {
    await _resync(); // what an earlier sheet left behind is not about this one
    final done = Completer<void>();
    final order = options['order_id'];
    final sheet = Razorpay();
    Timer? wait;
    AppLifecycleListener? life;
    void finish([String? error]) {
      if (done.isCompleted) return;
      wait?.cancel();
      life?.dispose();
      sheet.clear();
      error == null ? done.complete() : done.completeError(ApiException(error));
    }

    sheet.on(Razorpay.EVENT_PAYMENT_SUCCESS, (PaymentSuccessResponse r) {
      if (r.orderId == order) finish(); // another order's success says nothing about this one
    });
    sheet.on(
      Razorpay.EVENT_PAYMENT_ERROR,
      (PaymentFailureResponse r) => finish(r.code == Razorpay.PAYMENT_CANCELLED ? 'paymentCancelled' : 'paymentFailed'),
    );
    sheet.on(Razorpay.EVENT_EXTERNAL_WALLET, (ExternalWalletResponse _) => finish('paymentPending'));
    sheet.on('error', (Object? _) => finish('paymentFailed')); // a reply of a kind the plugin does not know
    // the app can come to the front without the sheet having answered (closed from the launcher, activity lost)
    life = AppLifecycleListener(
      onInactive: () => wait?.cancel(),
      onResume: () {
        wait?.cancel();
        wait = Timer(resumeGrace, () async {
          final late = await _resync();
          final data = late is Map && late['type'] == 0 ? late['data'] : null;
          finish(data is Map && data['razorpay_order_id'] == order ? null : 'paymentPending');
        });
      },
    );
    runZonedGuarded(() => sheet.open(options), (_, _) => finish('paymentFailed'));
    return done.future;
  }
}
