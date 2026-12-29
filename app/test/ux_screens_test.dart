// The long pages and the forms: tabs and folded parts on a kundli, and nothing that fails without a word.
import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:kundli/widgets/data_rows.dart';
import 'package:material_ui/material_ui.dart';

import 'review_ui_test.dart' as ui;

Future<void> tap(WidgetTester tester, Finder finder) async {
  await tester.ensureVisible(finder);
  await tester.tap(finder);
  await tester.pumpAndSettle();
}

void main() {
  setUpAll(ui.loadFonts);

  testWidgets('a kundli opens on its summary with the chart, and the rest is one tab away', (tester) async {
    await ui.open(tester, '/kundli/k1', size: const Size(360, 800), textScale: 1.3);
    expect(tester.takeException(), isNull);
    expect(find.text('Summary'), findsOneWidget);
    expect(find.text('North Indian'), findsOneWidget);
    expect(find.text('Planet table'), findsNothing);
    for (final tab in ['Chart and planets', 'Dasha and transits', 'Guidance']) {
      await tap(tester, find.widgetWithText(Tab, tab));
      expect(tester.takeException(), isNull, reason: tab);
    }
  });

  testWidgets('a missing kundli says so and offers no retry that cannot work', (tester) async {
    for (final route in ['/kundli/nope', '/progress/nope', '/profiles/nope']) {
      await ui.open(tester, route);
      expect(find.byIcon(Icons.search_off_outlined), findsOneWidget, reason: route);
      expect(find.text('Try again'), findsNothing, reason: route);
    }
  });

  testWidgets('a save that is refused says why, next to the button', (tester) async {
    await ui.open(tester, '/profiles/new', size: const Size(390, 700));
    await tester.tap(find.text('Save'));
    await tester.pumpAndSettle();
    expect(find.text('Please check the highlighted details.'), findsOneWidget);
    expect(find.text('This is required.').hitTestable(), findsOneWidget);
  });

  testWidgets('leaving a changed profile asks first', (tester) async {
    final router = await ui.open(tester, '/profiles/p1');
    await tester.enterText(find.widgetWithText(TextFormField, 'Full name'), 'Meera');
    await ui.systemBack(tester);
    expect(find.text('Discard changes?'), findsOneWidget);
    await tester.tap(find.text('Cancel'));
    await tester.pumpAndSettle();
    expect(ui.path(router), '/profiles/p1');
    await ui.systemBack(tester);
    await tester.tap(find.widgetWithText(FilledButton, 'Discard'));
    await tester.pumpAndSettle();
    expect(ui.path(router), '/profiles');
  });

  testWidgets('a question that is too short is not dropped silently', (tester) async {
    final draft = {
      ...ui.draft,
      'questions': [
        {'category': 'career', 'text': 'ab'},
      ],
    };
    await ui.open(tester, '/new?step=2', stored: {'draft': jsonEncode(draft)});
    await tester.tap(find.text('Next'));
    await tester.pumpAndSettle();
    expect(find.text('Write at least 3 letters.'), findsOneWidget);
    expect(find.text('Questions'), findsNothing);
    expect(find.textContaining('Step 3 of 4'), findsOneWidget);
  });

  testWidgets('a wide table becomes cards on a phone, so no column is cut off', (tester) async {
    for (final (width, cards) in [(360.0, true), (900.0, false)]) {
      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(
            body: Center(
              child: SizedBox(
                width: width,
                child: const ResponsiveTable(
                  head: ['Planet', 'Sign', 'House'],
                  rows: [
                    ['Saturn', 'Leo', '5'],
                  ],
                ),
              ),
            ),
          ),
        ),
      );
      expect(find.byType(DataTable), cards ? findsNothing : findsOneWidget);
      expect(find.textContaining('Leo'), findsOneWidget);
    }
  });
}
