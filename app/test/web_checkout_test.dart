@TestOn('browser')
library;

import 'dart:js_interop';
import 'dart:js_interop_unsafe';

import 'package:flutter_test/flutter_test.dart';
import 'package:kundli/api.dart';
import 'package:kundli/pay/web_checkout.dart';

/// Run with `flutter test --platform chrome test/web_checkout_test.dart`. Razorpay is stood in for on the page, so
/// nothing is fetched.
void main() {
  JSObject? options;

  /// A stand-in for `new Razorpay(options).open()` that presses [button] of the sheet.
  void razorpay(String button) {
    globalContext['Razorpay'] = ((JSObject given) {
      options = given;
      return <String, Object?>{}.jsify()! as JSObject
        ..['open'] = (() {
          if (button == 'pay') {
            (given['handler']! as JSFunction).callAsFunction(null, <String, Object?>{}.jsify());
          } else {
            ((given['modal']! as JSObject)['ondismiss']! as JSFunction).callAsFunction();
          }
        }).toJS;
    }).toJS;
  }

  test('paying completes, closing the sheet is a cancellation', () async {
    razorpay('pay');
    await webCheckout()!.open({'key': 'k', 'order_id': 'order_1', 'amount': 100});
    expect((options!['order_id']! as JSString).toDart, 'order_1');
    razorpay('close');
    await expectLater(
      webCheckout()!.open({'key': 'k'}),
      throwsA(isA<ApiException>().having((e) => e.code, 'code', 'paymentCancelled')),
    );
  });
}
