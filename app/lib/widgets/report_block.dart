import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import 'common.dart';
import 'factor_card.dart';

/// One Part B block of a report (change order 10): everything in it is already written in the report's language by
/// the server, so it is only laid out here.
class ReportBlock extends StatelessWidget {
  const ReportBlock({super.key, required this.block});

  final Map<String, dynamic> block;

  static List<String> _strings(dynamic value) => ((value as List?) ?? const []).map((x) => '$x').toList();

  Widget _line(String text) => Padding(padding: const EdgeInsets.only(bottom: 8), child: Text(text));

  /// A server-written table: {caption, head, rows, marked}.
  static Widget table(BuildContext context, Map<String, dynamic> table) {
    final caption = '${table['caption'] ?? ''}';
    final marked = ((table['marked'] as List?) ?? const []).cast<int>().toSet();
    final rows = (table['rows'] as List).map(_strings).toList();
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        if (caption.isNotEmpty) Text(caption, style: context.text.titleSmall),
        SingleChildScrollView(
          scrollDirection: Axis.horizontal,
          child: DataTable(
            columnSpacing: 20,
            dataRowMaxHeight: double.infinity,
            headingTextStyle: context.text.titleSmall,
            dataTextStyle: context.text.bodyMedium,
            columns: [for (final h in _strings(table['head'])) DataColumn(label: Text(h))],
            rows: [
              for (final (i, row) in rows.indexed)
                DataRow(
                  color: marked.contains(i)
                      ? WidgetStatePropertyAll(context.tokens.primary.withValues(alpha: .22))
                      : null,
                  cells: [
                    for (final cell in row)
                      DataCell(ConstrainedBox(constraints: const BoxConstraints(maxWidth: 320), child: Text(cell))),
                  ],
                ),
            ],
          ),
        ),
        const SizedBox(height: 8),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    final link = block['link'] as Map?;
    return Panel(
      title: '${block['title']}',
      child: SelectionArea(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            for (final line in _strings(block['lines'])) _line(line),
            ...FactorCardView.beneath(block['cards'], block['notes']),
            for (final group in ((block['groups'] as List?) ?? const []).cast<Map<String, dynamic>>()) ...[
              if ('${group['heading'] ?? ''}'.isNotEmpty)
                Padding(
                  padding: const EdgeInsets.only(top: 6, bottom: 6),
                  child: Text('${group['heading']}', style: context.text.titleMedium),
                ),
              for (final line in _strings(group['lines'])) _line(line),
              ...FactorCardView.beneath(group['cards'], group['notes']),
            ],
            for (final t in ((block['tables'] as List?) ?? const []).cast<Map<String, dynamic>>()) ...[
              table(context, t),
              if ('${t['note'] ?? ''}'.isNotEmpty) _line('${t['note']}'),
            ],
            if (link != null)
              Align(
                alignment: AlignmentDirectional.centerStart,
                child: OutlinedButton(
                  onPressed: () => context.push('${link['route']}'),
                  child: Text('${link['label']}'),
                ),
              ),
          ],
        ),
      ),
    );
  }
}
