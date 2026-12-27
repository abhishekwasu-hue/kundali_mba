import 'package:flutter_test/flutter_test.dart';
import 'package:kundli/l10n/gen/app_localizations.dart';
import 'package:kundli/theme.dart';
import 'package:kundli/widgets/report_block.dart';
import 'package:material_ui/material_ui.dart';

void main() {
  testWidgets('a Part B block shows its lines, groups, tables and link', (tester) async {
    await tester.pumpWidget(
      MaterialApp(
        theme: buildTheme(Brightness.light, 'en'),
        localizationsDelegates: AppLocalizations.localizationsDelegates,
        supportedLocales: AppLocalizations.supportedLocales,
        home: const Scaffold(
          body: SingleChildScrollView(
            child: ReportBlock(
              block: {
                'title': 'At a glance',
                'lines': ['First line.'],
                'groups': [
                  {
                    'heading': 'Now',
                    'lines': ['Second line.'],
                    'cards': [
                      {
                        'what': 'Saturn is weak here.',
                        'why': 'Why line.',
                        'source': '',
                        'daily': 'Daily line.',
                        'reduces': 'Reduces line.',
                        'actions': ['Write it down.', 'Check it weekly.'],
                        'improves': 'Improves line.',
                        'closing': 'Closing line.',
                      },
                    ],
                    'notes': ['A note after the card.'],
                  },
                  {'heading': '', 'lines': <String>[]},
                ],
                'tables': [
                  {
                    'caption': 'Periods',
                    'head': ['Period'],
                    'rows': [
                      ['Jupiter Mahadasha'],
                    ],
                    'marked': [0],
                  },
                ],
                'link': {'label': 'Open', 'route': '/vastu'},
              },
            ),
          ),
        ),
      ),
    );
    for (final text in ['At a glance', 'First line.', 'Now', 'Second line.', 'Periods', 'Jupiter Mahadasha', 'Open']) {
      expect(find.text(text), findsOneWidget);
    }
    for (final text in ['Saturn is weak here.', 'What you can do', 'A note after the card.', 'Closing line.']) {
      expect(find.text(text), findsOneWidget);
    }
    expect(find.textContaining('Check it weekly.'), findsOneWidget);
  });
}
