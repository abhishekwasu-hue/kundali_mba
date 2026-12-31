import 'package:flutter_test/flutter_test.dart';
import 'package:kundli/l10n/gen/app_localizations.dart';
import 'package:kundli/screens/money/document.dart';
import 'package:kundli/theme.dart';
import 'package:material_ui/material_ui.dart';

/// KUNDLI_RULES 14: what a report has already said is absent from its later blocks, and leaves no heading or gap.
void main() {
  Future<void> show(WidgetTester tester, List<Map<String, dynamic>> blocks, {ValueChanged<String>? onSection}) =>
      tester.pumpWidget(
        MaterialApp(
          theme: buildTheme(Brightness.light, 'en'),
          localizationsDelegates: AppLocalizations.localizationsDelegates,
          supportedLocales: AppLocalizations.supportedLocales,
          home: Scaffold(
            body: SingleChildScrollView(
              child: Column(
                children: [
                  for (final b in blocks)
                    DocBlock(
                      block: b,
                      lang: 'en',
                      style: 'north',
                      titles: const {'nature': 'Your nature'},
                      onSection: onSection,
                    ),
                ],
              ),
            ),
          ),
        ),
      );

  testWidgets('a short card shows only what is new', (tester) async {
    await show(tester, [
      {
        'type': 'factor',
        'factor_id': 'g.a',
        'rule_ids': ['g.a'],
        'what': '',
        'why': 'A new chart fact.',
        'source': '[3]',
        'daily': '',
        'reduces': '',
        'actions': <String>[],
        'practice': null,
        'improves': '',
        'mixed': false,
        'compact': true,
        'closing': '',
        'said': ['what', 'daily'],
      },
    ]);
    expect(tester.takeException(), isNull);
    expect(find.textContaining('A new chart fact.'), findsOneWidget);
    final l = await AppLocalizations.delegate.load(const Locale('en'));
    for (final heading in [l.karmaCardWhat, l.karmaCardDaily, l.karmaCardReduces, l.karmaCardActions]) {
      expect(find.textContaining(heading), findsNothing);
    }
  });

  testWidgets('a claim explained elsewhere links to that section', (tester) async {
    final opened = <String>[];
    await show(tester, [
      {
        'type': 'claim',
        'title': 'Rahu',
        'status': 'met',
        'for': <dynamic>[],
        'against': <dynamic>[],
        'net': '',
        'label': null,
        'notes': <String>[],
        'see': ['nature'],
      },
      {
        'type': 'see',
        'sections': ['nature', 'not_in_this_copy'],
      },
    ], onSection: opened.add);
    expect(tester.takeException(), isNull);
    expect(find.text('→ Your nature'), findsNWidgets(2));
    await tester.tap(find.text('→ Your nature').first);
    expect(opened, ['nature']);
  });

  testWidgets('a short card stored before this rule still opens', (tester) async {
    await show(tester, [
      {
        'type': 'factor',
        'factor_id': 'g.a',
        'rule_ids': ['g.a'],
        'what': 'An old weak point.',
        'why': 'Hidden reason.',
        'source': '',
        'daily': 'Hidden example.',
        'reduces': 'Hidden.',
        'actions': ['One step.'],
        'practice': null,
        'improves': 'Hidden.',
        'mixed': false,
        'compact': true,
        'closing': 'Pointer.',
      },
    ]);
    expect(tester.takeException(), isNull);
    expect(find.textContaining('An old weak point.'), findsOneWidget);
    expect(find.textContaining('One step.'), findsOneWidget);
    expect(find.textContaining('Hidden'), findsNothing); // as before this rule
  });
}
