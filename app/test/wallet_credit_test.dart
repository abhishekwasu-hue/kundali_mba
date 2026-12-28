import 'package:flutter_test/flutter_test.dart';
import 'package:kundli/screens/money/common.dart';

void main() {
  test('only the credit that may pay for a report on this platform counts', () {
    final wallet = {
      'balance_paise': 500,
      'usable': {
        'report': {'web': 500, 'android': 0},
      },
    };
    expect(reportCredit(wallet, 'android'), 0);
    expect(reportCredit(wallet, 'web'), 500);
    expect(reportCredit(wallet, 'ios'), 0);
  });

  test('an older server says only the whole balance', () {
    expect(reportCredit({'balance_paise': 500}, 'android'), 500);
  });
}
