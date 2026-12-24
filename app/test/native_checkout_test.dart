import 'dart:async';

import 'package:flutter/services.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:kundli/api.dart';
import 'package:kundli/pay/gateway.dart';
import 'package:kundli/pay/native_checkout.dart';
import 'package:kundli/payments.dart';

class _Pay implements PaymentProvider {
  @override
  Future<void> pay(Map<String, dynamic> intent) async {}
}

class _Sheet implements Checkout {
  _Sheet(this.opened);
  final List<Map<String, Object>> opened;

  @override
  Future<void> open(Map<String, Object> options) async => opened.add(options);
}

void main() {
  test('the Android gateway takes only physical goods and puja bookings', () {
    final gateway = {'gateway': _Pay() as PaymentProvider};
    PaymentProvider? of(String product, [String platform = 'android']) =>
        providerFor(gateway, {'path': 'gateway', 'product': product}, platform);
    expect(of('physical_good'), isNotNull);
    expect(of('physical_service'), isNotNull);
    for (final digital in ['report', 'subscription', 'wallet_recharge', 'live_session']) {
      expect(of(digital), isNull);
      expect(of(digital, 'web'), isNotNull);
    }
  });

  const channel = MethodChannel('razorpay_flutter');
  const options = {'key': 'k', 'order_id': 'order_1', 'amount': 100};

  Map<String, Object> paid(String order) => {
    'type': 0,
    'data': {'razorpay_payment_id': 'pay_1', 'razorpay_order_id': order},
  };

  /// [open] answers the sheet; [kept] are results the plugin holds, one per resync.
  Future<List<String>> mock(WidgetTester tester, {Future<Object?> Function()? open, List<Object?>? kept}) async {
    final calls = <String>[];
    tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(channel, (call) async {
      calls.add(call.method);
      if (call.method == 'open') return open == null ? Completer<Object?>().future : open();
      return kept == null || kept.isEmpty ? null : kept.removeAt(0);
    });
    addTearDown(() => tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(channel, null));
    return calls;
  }

  /// '' on success, the error code on failure, null while the sheet is still waited for.
  String? Function() start(NativeCheckout checkout) {
    String? result;
    unawaited(
      checkout.open(options).then((_) => result = '', onError: (Object e) => result = (e as ApiException).code),
    );
    return () => result;
  }

  testWidgets('success, a closed sheet, a failure and an external wallet', (tester) async {
    for (final (reply, result) in [
      (paid('order_1'), ''),
      (
        {
          'type': 1,
          'data': {'code': 2, 'message': 'x'},
        },
        'paymentCancelled',
      ),
      (
        {
          'type': 1,
          'data': {'code': 0, 'message': 'x'},
        },
        'paymentFailed',
      ),
      (
        {
          'type': 2,
          'data': {'external_wallet': 'w'},
        },
        'paymentPending',
      ),
      ({'type': 9, 'data': <String, Object>{}}, 'paymentFailed'),
    ]) {
      await mock(tester, open: () async => reply);
      final done = start(NativeCheckout());
      await tester.pump(const Duration(milliseconds: 10));
      expect(done(), result, reason: '$reply');
    }
  });

  testWidgets('a result kept from an earlier sheet, or for another order, completes nothing', (tester) async {
    final answer = Completer<Object?>();
    final calls = await mock(tester, open: () => answer.future, kept: [paid('order_1')]);
    final done = start(NativeCheckout());
    await tester.pump(const Duration(milliseconds: 10));
    expect(calls.first, 'resync');
    expect(done(), isNull);
    answer.complete(paid('order_0'));
    await tester.pump(const Duration(milliseconds: 10));
    expect(done(), isNull);
    for (final state in [AppLifecycleState.inactive, AppLifecycleState.resumed]) {
      tester.binding.handleAppLifecycleStateChanged(state);
    }
    await tester.pump(const Duration(seconds: 6)); // the app is back: it does not wait for ever
    expect(done(), 'paymentPending');
  });

  testWidgets('back in front with no answer: the kept result of this order, else still pending', (tester) async {
    for (final (kept, result) in [(paid('order_1'), ''), (paid('order_0'), 'paymentPending')]) {
      final held = <Object?>[];
      await mock(tester, kept: held);
      final done = start(NativeCheckout(resumeGrace: const Duration(seconds: 1)));
      await tester.pump(const Duration(milliseconds: 10));
      held.add(kept);
      for (final state in [AppLifecycleState.inactive, AppLifecycleState.resumed]) {
        tester.binding.handleAppLifecycleStateChanged(state);
      }
      await tester.pump(const Duration(seconds: 2));
      expect(done(), result);
    }
  });

  test('the sheet is told when the hold ends', () async {
    final opened = <Map<String, Object>>[];
    await GatewayPayment(_Sheet(opened)).pay({
      'amount_paise': 100,
      'currency': 'INR',
      'expires_in': 90,
      'gateway': {'key_id': 'k', 'order_id': 'o'},
    });
    expect(opened.single['timeout'], 90);
  });
}
