import 'dart:ui';

import 'package:material_ui/material_ui.dart';

import 'common.dart';

/// A table that is never silently cut off. On a narrow screen each row is a small card (the first cell is its title,
/// the others are "heading: value" lines); on a wide one it is a table with a visible scrollbar, which a mouse can
/// drag too.
class ResponsiveTable extends StatefulWidget {
  const ResponsiveTable({super.key, required this.head, required this.rows, this.marked = const {}});

  final List<String> head;
  final List<List<String>> rows;

  /// Rows to highlight.
  final Set<int> marked;

  /// Below this width three or more columns do not fit.
  static const narrow = 600.0;

  @override
  State<ResponsiveTable> createState() => _ResponsiveTableState();
}

class _ResponsiveTableState extends State<ResponsiveTable> {
  final _scroll = ScrollController();

  @override
  void dispose() {
    _scroll.dispose();
    super.dispose();
  }

  Color get _mark => context.tokens.primary.withValues(alpha: .22);

  @override
  Widget build(BuildContext context) => LayoutBuilder(
    builder: (context, box) =>
        box.maxWidth < ResponsiveTable.narrow && widget.head.length > 2 ? _cards(context) : _table(context),
  );

  Widget _cards(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      for (final (i, row) in widget.rows.indexed)
        MergeSemantics(
          child: Container(
            margin: const EdgeInsets.only(top: 6),
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(10),
              color: widget.marked.contains(i) ? _mark : context.tokens.textMuted.withValues(alpha: .10),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                if (row.isNotEmpty) Text(row.first, style: context.text.titleSmall),
                for (var c = 1; c < row.length; c++)
                  Text.rich(
                    TextSpan(
                      children: [
                        if (c < widget.head.length)
                          TextSpan(
                            text: '${widget.head[c]}: ',
                            style: TextStyle(color: context.tokens.textMuted),
                          ),
                        TextSpan(text: row[c]),
                      ],
                    ),
                  ),
              ],
            ),
          ),
        ),
    ],
  );

  Widget _table(BuildContext context) => ScrollConfiguration(
    behavior: ScrollConfiguration.of(context)
        .copyWith(dragDevices: PointerDeviceKind.values.toSet(), scrollbars: false),
    child: Scrollbar(
      controller: _scroll,
      thumbVisibility: true,
      child: SingleChildScrollView(
        controller: _scroll,
        scrollDirection: Axis.horizontal,
        padding: const EdgeInsets.only(bottom: 12),
        child: DataTable(
          columnSpacing: 20,
          dataRowMaxHeight: double.infinity,
          headingTextStyle: context.text.titleSmall,
          dataTextStyle: context.text.bodyMedium,
          columns: [for (final h in widget.head) DataColumn(label: Text(h))],
          rows: [
            for (final (i, row) in widget.rows.indexed)
              DataRow(
                color: widget.marked.contains(i) ? WidgetStatePropertyAll(_mark) : null,
                cells: [
                  for (final cell in row)
                    DataCell(ConstrainedBox(constraints: const BoxConstraints(maxWidth: 320), child: Text(cell))),
                ],
              ),
          ],
        ),
      ),
    ),
  );
}
