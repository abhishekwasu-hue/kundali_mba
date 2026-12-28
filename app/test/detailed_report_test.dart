import 'dart:convert';
import 'dart:io';

import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kundli/api.dart';
import 'package:kundli/charts/doc_chart.dart';
import 'package:kundli/main.dart';
import 'package:kundli/screens/money/reports.dart';
import 'package:kundli/state.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// The same fixture the PDF renderer is tested against.
Map<String, dynamic> fixture() =>
    jsonDecode(File('../backend/tests/fixtures/detailed_document.json').readAsStringSync()) as Map<String, dynamic>;

final saved = <String>[];
final pdfQueries = <String>[];

Future<void> open(
  WidgetTester tester,
  Map<String, dynamic> document,
  String style,
  double width, {
  String route = '/reports/document/o1',
  void Function(Map<String, dynamic>)? orders,
}) async {
  tester.view.physicalSize = Size(width, 4000);
  tester.view.devicePixelRatio = 1;
  addTearDown(tester.view.reset);
  SharedPreferences.setMockInitialValues({'lang': 'mr', 'token': 't', 'signedIn': true});
  final prefs = await SharedPreferences.getInstance();
  http.Response json(Object body) => http.Response.bytes(
    utf8.encode(jsonEncode(body)),
    200,
    headers: {'content-type': 'application/json; charset=utf-8'},
  );
  final client = MockClient((r) async {
    final path = r.url.path.replaceFirst('/api/v1', '');
    if (path == '/reports/orders/o1/document') return json({...document, 'chart_style': style});
    if (path == '/reports/orders/o1/pdf') {
      pdfQueries.add(r.url.query);
      return http.Response.bytes([37, 80, 68, 70], 200);
    }
    if (path == '/meta') return json({'max_questions': 5, 'free_sections': '*', 'features': <String>[]});
    if (path == '/me') return json({'age_confirmed': true});
    if (path == '/me/wallet') return json({'balance_paise': 100000, 'lots': <Object>[]});
    if (path == '/profiles') {
      return json({
        'profiles': [
          {'id': 'p1', 'name': 'नमुना', 'relation': 'self'},
        ],
      });
    }
    if (path == '/reports/catalogue') {
      return json({
        'items': [
          {
            'id': 'detailed',
            'name': 'reportDetailed',
            'about': 'reportDetailedAbout',
            'price_paise': 100,
            'max_questions': 0,
            'on_sale': true,
          },
        ],
      });
    }
    if (path == '/quotes') {
      return json({
        'id': 'q1',
        'product_id': 'detailed',
        'path': 'gateway',
        'price_paise': 100,
        'discount_paise': 0,
        'tax_rate_bps': 1800,
        'tax_inclusive': true,
        'tax_paise': 15,
        'total_paise': 100,
        'refund_terms': 'refundTermsDigital',
      });
    }
    if (path == '/reports/orders' && r.method == 'POST') {
      orders?.call(jsonDecode(r.body) as Map<String, dynamic>);
      return json({'payment': <String, Object>{}});
    }
    if (path == '/reports/orders') return json({'items': <Object>[], 'next_cursor': null});
    return http.Response('{}', 404);
  });
  await tester.pumpWidget(
    ProviderScope(
      key: UniqueKey(),
      overrides: [
        prefsProvider.overrideWithValue(prefs),
        apiProvider.overrideWithValue(Api(prefs, client: client, base: 'http://test/api/v1')),
        savePdfProvider.overrideWithValue((Uint8List bytes, name) async => saved.add(name)),
      ],
      child: const MediaQuery(data: MediaQueryData(disableAnimations: true), child: KundliApp()),
    ),
  );
  await tester.pumpAndSettle();
  GoRouter.of(tester.element(find.byType(Scaffold).first)).go(route);
  await tester.pumpAndSettle();
}

void main() {
  testWidgets('a report with private answers can be shared without them', (tester) async {
    final document = fixture();
    final blocks = (document['sections'] as List).first as Map<String, dynamic>;
    (blocks['blocks'] as List).add({'type': 'note', 'id': 'private', 'text': 'x', 'rule_ids': <Object>[]});
    await open(tester, document, 'north', 390);
    final share = find.byIcon(Icons.share_outlined);
    await tester.ensureVisible(share);
    pdfQueries.clear();
    await tester.tap(share);
    await tester.pumpAndSettle();
    expect(pdfQueries, ['share=true']);
  });

  for (final style in chartStyles) {
    testWidgets('every block of a section shows on a narrow phone ($style)', (tester) async {
      await open(tester, fixture(), style, 320);
      expect(tester.takeException(), isNull);
      expect(find.text('हे पान काय सांगते'), findsOneWidget);
      expect(find.byType(DocChart), findsNWidgets(2));
      expect(find.byType(ChartKey), findsOneWidget);
      expect(find.text('▲ उत्तम'), findsOneWidget);
      expect(find.text('▼ कमी'), findsOneWidget);
      expect(find.text('तुम्ही काय करू शकता'), findsOneWidget);
      expect(find.textContaining('महत्त्वाचा निर्णय आधी लिहून काढा.'), findsOneWidget);
      expect(find.textContaining('BPHS 12.3'), findsOneWidget);
      expect(find.text('तपशील.'), findsNothing);
      await tester.tap(find.text('अधिक'));
      await tester.pumpAndSettle();
      expect(find.text('तपशील.'), findsOneWidget);
      expect(tester.takeException(), isNull);
    });
  }

  testWidgets('moves between sections and downloads the PDF', (tester) async {
    final document = fixture();
    (document['sections'] as List).add({
      'id': 'kp',
      'title': 'के.पी.',
      'intro': <String>[],
      'system': 'kp',
      'blocks': <Object>[],
    });
    await open(tester, document, 'north', 390);
    await tester.tap(find.text('पुढे'));
    await tester.pumpAndSettle();
    expect(find.textContaining('स्वतंत्र पद्धती'), findsOneWidget);
    saved.clear();
    await tester.tap(find.byIcon(Icons.picture_as_pdf_outlined));
    await tester.pumpAndSettle();
    expect(saved, ['report-detailed.pdf']);
  });

  testWidgets('the order carries the chart style and the two optional systems', (tester) async {
    Map<String, dynamic>? ordered;
    await open(tester, fixture(), 'north', 390, route: '/reports/order/detailed', orders: (body) => ordered = body);
    await tester.tap(find.byType(DropdownButtonFormField<String>).last);
    await tester.pumpAndSettle();
    await tester.tap(find.text('पूर्व भारतीय').last);
    await tester.pumpAndSettle();
    await tester.tap(find.byType(SwitchListTile).last);
    await tester.tap(find.byType(FilledButton).first);
    await tester.pumpAndSettle();
    await tester.tap(find.byIcon(Icons.account_balance_wallet_outlined));
    await tester.pumpAndSettle();
    expect(ordered, containsPair('chart_style', 'east'));
    expect(ordered, containsPair('kp', true));
    expect(ordered, containsPair('lalkitab', false));
    expect(ordered, containsPair('report_id', 'detailed'));
  });

  test('exalted and debilitated arrows', () {
    expect(markedLabel({'id': 'sun'}, 6, 'en', 'R', 'C'), endsWith('↓'));
    expect(markedLabel({'id': 'sun', 'exalted': true, 'retrograde': true}, 0, 'en', 'R', 'C'), endsWith('(R)↑'));
  });
}
