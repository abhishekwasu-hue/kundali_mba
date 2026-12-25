import 'package:flutter_test/flutter_test.dart';
import 'package:kundli/theme.dart';
import 'package:kundli/widgets/report_block.dart';
import 'package:material_ui/material_ui.dart';

void main() {
  testWidgets('a Part B block shows its lines, groups, tables and link', (tester) async {
    await tester.pumpWidget(
      MaterialApp(
        theme: buildTheme(Brightness.light, 'en'),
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
                  },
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
  });
}
