import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:material_ui/material_ui.dart';

import 'account_test.dart' as account;
import 'free_test.dart' as free;
import 'vastu_test.dart' as vastu;

class _Data extends free.Server {
  http.Response _reply(Object body) =>
      http.Response.bytes(utf8.encode(jsonEncode(body)), 200, headers: {'content-type': 'application/json'});

  @override
  Future<http.Response> handle(http.Request r) async {
    final year = DateTime.now().year;
    if (r.url.path.endsWith('/festivals')) {
      return _reply({
        'calendar': {
          'year': year,
          'festivals': [
            {'date': '$year-12-31', 'id': 'x'},
          ],
        },
        'text': {
          'title': 'Festivals',
          'sections': [
            {
              'id': 'month_12',
              'heading': 'December',
              'items': ['31/12/$year: Year end feast'],
            },
          ],
        },
      });
    }
    if (r.url.path.endsWith('/muhurta') && r.method == 'POST') {
      return _reply({
        'id': 's1',
        'text': {
          'title': 'Times',
          'sections': <Object>[],
          'windows': [
            for (var i = 1; i <= 5; i++)
              {
                'date': '2027-01-0$i',
                'time': '0$i:00 – 0$i:30',
                'good': ['Good star'],
                'bad': <String>[],
              },
          ],
        },
      });
    }
    return super.handle(r);
  }
}

void main() {
  testWidgets('the next festival is shown first', (tester) async {
    await free.start(tester, _Data(), path: '/festivals');
    expect(find.text('Next festival'), findsOneWidget);
    expect(find.textContaining('Year end feast'), findsNWidgets(2));
  });

  testWidgets('muhurta times are cards, the best three days first', (tester) async {
    await free.start(tester, _Data(), path: '/muhurta');
    await tester.tap(find.text('Find times'));
    await free.settle(tester);
    expect(find.text('Good star'), findsNWidgets(3));
    await tester.ensureVisible(find.text('Show all 5 days'));
    await tester.tap(find.text('Show all 5 days'));
    await free.settle(tester);
    expect(find.text('Good star'), findsNWidgets(5));
  });

  testWidgets('matching says what is missing and does not choose AM for the person', (tester) async {
    final server = free.Server();
    await free.start(tester, server, path: '/matching');
    await tester.tap(find.text('Check the match'));
    await free.settle(tester);
    expect(find.text('This is required.'), findsNWidgets(2));
    expect(find.text('Choose AM or PM.'), findsNWidgets(2));
    expect(find.textContaining('Enter a real date'), findsNWidgets(2));
    expect(tester.widgetList<ChoiceChip>(find.byType(ChoiceChip)).where((c) => c.selected), isEmpty);
    expect(server.calls, isNot(contains('POST /matching')));
    // the message goes as soon as the value is put right
    await tester.enterText(find.widgetWithText(TextFormField, 'Full name').first, 'Asha');
    await free.settle(tester);
    expect(find.text('This is required.'), findsOneWidget);
  });

  testWidgets('the sign-in code step can be left, and waits before sending again', (tester) async {
    final server = account.Server();
    await server.open(tester, '/signin');
    await account.tap(tester, find.byType(Checkbox));
    await tester.enterText(find.byType(TextField), 'a@b.in');
    await account.tap(tester, find.text('Send code'));
    expect(find.text('A code was sent to a@b.in.'), findsOneWidget);
    final resend = find.widgetWithText(TextButton, 'You can send the code again in 30 s');
    expect(resend.evaluate().isEmpty || tester.widget<TextButton>(resend).onPressed == null, isTrue);
    await account.tap(tester, find.text('Change email'));
    expect(find.text('Verify'), findsNothing);
    expect(tester.widget<TextField>(find.byType(TextField)).enabled, isNot(false));
  });

  testWidgets('an empty plan asks for the drawing first', (tester) async {
    await vastu.start(tester, vastu.Fake()..hasPlan = false, '/vastu/property/v1', size: const Size(390, 900));
    await vastu.openTab(tester, 'mandala');
    expect(find.text('Draw the plan'), findsOneWidget);
    await vastu.tap(tester, find.text('Draw the plan'));
    expect(find.byKey(const ValueKey('vastuCanvas')), findsOneWidget);
  });

  testWidgets('on a phone every drawing tool is on the screen, and the rest is one tap away', (tester) async {
    for (final lang in ['mr', 'hi', 'en']) {
      await vastu.start(tester, vastu.Fake(), '/vastu/property/v1', size: const Size(320, 640), lang: lang);
      for (final tool in ['select', 'outline', 'room', 'door', 'water', 'tree', 'north']) {
        expect(tester.getRect(find.byKey(ValueKey('tool_$tool'))).right, lessThanOrEqualTo(320), reason: '$lang $tool');
      }
      expect(tester.getRect(find.byKey(const ValueKey('vastuMore'))).right, lessThanOrEqualTo(320), reason: lang);
      await vastu.tap(tester, find.byKey(const ValueKey('vastuMore')));
      expect(find.byKey(const ValueKey('siteDetails')), findsOneWidget);
      expect(find.byKey(const ValueKey('upload')), findsOneWidget);
      expect(tester.takeException(), isNull, reason: lang);
      await tester.pumpWidget(const SizedBox());
    }
  });
}
