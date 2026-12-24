import '../api.dart';
import '../payments.dart';

/// Opens the gateway's payment sheet with these options. Throws `ApiException('paymentCancelled')` when it was
/// closed without paying.
abstract class Checkout {
  Future<void> open(Map<String, Object> options);
}

/// The server created the order or subscription and set its price; the sheet only collects the money. What the sheet
/// reports back is not sent anywhere: the gateway tells the server itself.
class GatewayPayment implements PaymentProvider {
  GatewayPayment(this.checkout);

  final Checkout checkout;

  @override
  Future<void> pay(Map<String, dynamic> intent) {
    final gateway = intent['gateway'];
    if (gateway is! Map) throw ApiException('paymentsUnavailable');
    return checkout.open({
      'key': gateway['key_id'] as String,
      'name': 'Kundli',
      if (gateway['order_id'] case final String order) ...{
        'order_id': order,
        'amount': intent['amount_paise'] as int,
        'currency': intent['currency'] as String,
      },
      // the sheet closes when the server stops holding the goods or the place
      if (intent['expires_in'] case final int seconds) 'timeout': seconds,
      if (gateway['subscription_id'] case final String subscription) 'subscription_id': subscription,
    });
  }
}
