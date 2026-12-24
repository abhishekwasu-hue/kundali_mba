import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:kundli/api.dart';
import 'package:kundli/pay/native_checkout.dart';
import 'package:kundli/payments.dart';

class _Pay implements PaymentProvider {
  @override
  Future<void> pay(Map<String, dynamic> intent) async {}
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

  test('the native sheet reports success, a closed sheet and a failure', () async {
    TestWidgetsFlutterBinding.ensureInitialized();
    const channel = MethodChannel('razorpay_flutter');
    final messenger = TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger;
    addTearDown(() => messenger.setMockMethodCallHandler(channel, null));
    Map<String, Object?> reply = {};
    Object? opened;
    messenger.setMockMethodCallHandler(channel, (call) async {
      if (call.method != 'open') return null;
      opened = call.arguments;
      return reply;
    });
    Future<void> open() => NativeCheckout().open({'key': 'k', 'order_id': 'order_1', 'amount': 100});
    reply = {
      'type': 0,
      'data': {'razorpay_payment_id': 'pay_1'},
    };
    await open();
    expect((opened! as Map)['order_id'], 'order_1');
    for (final (code, error) in [(2, 'paymentCancelled'), (0, 'paymentFailed')]) {
      reply = {
        'type': 1,
        'data': {'code': code, 'message': 'x'},
      };
      await expectLater(open(), throwsA(isA<ApiException>().having((e) => e.code, 'code', error)));
    }
  });
}
