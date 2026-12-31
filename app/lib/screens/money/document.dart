import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../charts/doc_chart.dart';
import '../../generated/strings.g.dart';
import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../../widgets/factor_card.dart';
import '../pages.dart';
import 'common.dart';
import 'reports.dart';

/// A detailed or complete report, one section at a time. Every string of the document is already in the report's language.
class DocumentScreen extends ConsumerWidget {
  const DocumentScreen({super.key, required this.orderId});

  final String orderId;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    String? kind;
    return StatefulBuilder(
      builder: (context, setTitle) => Shell(
        title: kind == null ? l.paidReports : lookup(l, itemKey('report', kind)),
        child: AccountGate(
          builder: (context) => Loader<Map<String, dynamic>>(
            id: orderId,
            load: () async {
              final document = await ref.read(apiProvider).read('/reports/orders/$orderId/document', auth: true);
              if (context.mounted) setTitle(() => kind = '${document['kind'] ?? 'detailed'}');
              return document;
            },
            builder: (context, document) => _Reader(orderId: orderId, document: document),
          ),
        ),
      ),
    );
  }
}

class _Reader extends ConsumerStatefulWidget {
  const _Reader({required this.orderId, required this.document});

  final String orderId;
  final Map<String, dynamic> document;

  @override
  ConsumerState<_Reader> createState() => _ReaderState();
}

class _ReaderState extends ConsumerState<_Reader> with Busy {
  int _section = 0;
  final _scroll = ScrollController();

  @override
  void dispose() {
    _scroll.dispose();
    super.dispose();
  }

  void _go(int index) {
    setState(() => _section = index);
    if (_scroll.hasClients) _scroll.jumpTo(0);
  }

  // the complete patrika always has health and family chapters, which the copy to share leaves out
  bool get _hasPrivate =>
      widget.document['kind'] == 'complete' ||
      (widget.document['sections'] as List).any(
        (s) => ((s as Map)['blocks'] as List).any((b) => (b as Map)['id'] == 'private'),
      );

  Future<void> _download({bool share = false}) => run(() async {
    final bytes = await ref
        .read(apiProvider)
        .download('/reports/orders/${widget.orderId}/pdf', query: share ? {'share': 'true'} : null);
    await ref.read(savePdfProvider)(bytes, 'report-${widget.document['kind'] ?? 'detailed'}.pdf');
  });

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = widget.document['lang'] as String;
    final style = widget.document['chart_style'] as String? ?? 'north';
    final sections = (widget.document['sections'] as List).cast<Map<String, dynamic>>();
    if (sections.isEmpty) return Center(child: Text(l.somethingWrong));
    final section = sections[_section];
    return PageBody(
      maxWidth: 800,
      controller: _scroll,
      children: [
        Text('${widget.document['name']}', style: context.text.titleLarge),
        const SizedBox(height: 8),
        OutlinedButton.icon(
          onPressed: busy ? null : _download,
          icon: const Icon(Icons.picture_as_pdf_outlined),
          label: Text(l.downloadPdf),
        ),
        if (_hasPrivate) ...[
          const SizedBox(height: 8),
          OutlinedButton.icon(
            onPressed: busy ? null : () => _download(share: true),
            icon: const Icon(Icons.share_outlined),
            label: Text(l.sharePdf),
          ),
        ],
        const SizedBox(height: 12),
        DropdownButtonFormField<int>(
          key: ValueKey('contents_$_section'),
          initialValue: _section,
          isExpanded: true,
          decoration: InputDecoration(labelText: l.dpContents),
          items: [
            for (final (i, s) in sections.indexed)
              DropdownMenuItem(value: i, child: Text('${digits(i + 1, lang)}. ${s['title']}')),
          ],
          onChanged: (i) => _go(i!),
        ),
        const SizedBox(height: 12),
        Semantics(header: true, child: Text('${section['title']}', style: context.text.headlineSmall)),
        if (section['system'] != null) _Boxed(dashed: true, children: [Text(l.dpSeparateSystem)]),
        if ((section['intro'] as List).isNotEmpty)
          _Boxed(
            children: [
              Text(l.dpWhatTells, style: context.text.titleSmall),
              for (final line in section['intro'] as List) Text('$line'),
            ],
          ),
        for (final block in (section['blocks'] as List).cast<Map<String, dynamic>>())
          Padding(
            key: ValueKey('${section['id']}_${identityHashCode(block)}'),
            padding: const EdgeInsets.only(top: 12),
            child: DocBlock(
              block: block,
              lang: lang,
              style: style,
              titles: {for (final s in sections) '${s['id']}': '${s['title']}'},
              onSection: (id) => _go(sections.indexWhere((s) => s['id'] == id)),
            ),
          ),
        const SizedBox(height: 16),
        Row(
          children: [
            if (_section > 0) OutlinedButton(onPressed: () => _go(_section - 1), child: Text(l.back)),
            const Spacer(),
            if (_section < sections.length - 1) FilledButton(onPressed: () => _go(_section + 1), child: Text(l.next)),
          ],
        ),
      ],
    );
  }
}

class _Boxed extends StatelessWidget {
  const _Boxed({required this.children, this.dashed = false});

  final List<Widget> children;
  final bool dashed;

  @override
  Widget build(BuildContext context) => Container(
    margin: const EdgeInsets.only(top: 8),
    padding: const EdgeInsets.all(12),
    decoration: BoxDecoration(
      color: context.tokens.surface,
      borderRadius: BorderRadius.circular(8),
      border: Border.all(color: dashed ? context.tokens.primary : context.tokens.teal, width: 1.5),
    ),
    child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: children),
  );
}

const _toneMarks = {'good': '▲', 'mid': '■', 'low': '▼'};

/// Green, amber and red-orange; each comes with its own mark, so colour is never the only signal.
Color toneColor(BuildContext context, String tone) {
  final dark = Theme.of(context).brightness == Brightness.dark;
  return switch (tone) {
    'good' => dark ? const Color(0xFF7BC67E) : const Color(0xFF1B6B2A),
    'mid' => dark ? const Color(0xFFF0C15C) : const Color(0xFF7A5000),
    _ => dark ? const Color(0xFFFF9E80) : const Color(0xFFA3330F),
  };
}

/// One typed block of the document.
class DocBlock extends StatelessWidget {
  const DocBlock({
    super.key,
    required this.block,
    required this.lang,
    required this.style,
    this.titles = const {},
    this.onSection,
  });

  final Map<String, dynamic> block;
  final String lang, style;

  /// The sections of the document, for the links to where a point was explained in full.
  final Map<String, String> titles;
  final ValueChanged<String>? onSection;

  Widget _see(List<dynamic> ids) => Wrap(
    children: [
      for (final id in ids.where(titles.containsKey))
        TextButton(onPressed: onSection == null ? null : () => onSection!('$id'), child: Text('→ ${titles[id]}')),
    ],
  );

  Widget _child(Map<String, dynamic> b) => Padding(
    padding: const EdgeInsets.only(top: 8),
    child: DocBlock(block: b, lang: lang, style: style, titles: titles, onSection: onSection),
  );

  Widget _toneKey(BuildContext context) => Text(
    '▲ ${context.l.dpToneGood}   ■ ${context.l.dpToneMid}   ▼ ${context.l.dpToneLow}',
    style: context.text.bodySmall,
  );

  Widget _rule(BuildContext context, Map<String, dynamic> r) {
    final l = context.l;
    final (mark, label, tone) = switch (r['polarity']) {
      'good' => ('▲', l.dpGood, 'good'),
      'care' => ('!', l.dpCare, 'low'),
      _ => ('◆', l.dpMixed, 'mid'),
    };
    return Container(
      margin: const EdgeInsets.symmetric(vertical: 4),
      padding: const EdgeInsets.only(left: 8),
      decoration: BoxDecoration(
        border: Border(left: BorderSide(color: toneColor(context, tone), width: 4)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text('$mark $label', style: context.text.labelMedium?.copyWith(color: toneColor(context, tone))),
          Text('${r['text']}'),
          Text('${l.dpSource}: ${r['source']}', style: context.text.bodySmall),
          if (r['detail'] != null)
            ExpansionTile(
              tilePadding: EdgeInsets.zero,
              title: Text(l.dpMore, style: context.text.labelMedium),
              children: [Text('${r['detail']}')],
            ),
        ],
      ),
    );
  }

  Widget _table(BuildContext context) {
    final head = (block['head'] as List).cast<String>();
    final marked = (block['marked'] as List? ?? []).cast<int>();
    final rows = (block['rows'] as List).cast<List<dynamic>>();
    var toned = false;
    Widget cell(Object? value, {bool bold = false, String prefix = ''}) {
      final map = value is Map ? value : null;
      final tone = map?['tone'] as String?;
      if (tone != null) toned = true;
      return Padding(
        padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 4),
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 220),
          child: Text(
            '$prefix${tone == null ? '' : '${_toneMarks[tone]} '}${map == null ? value : map['v']}',
            style: context.text.labelMedium?.copyWith(
              color: tone == null ? null : toneColor(context, tone),
              fontWeight: bold || tone != null ? FontWeight.w700 : FontWeight.w400,
            ),
          ),
        ),
      );
    }

    final table = Table(
      defaultColumnWidth: const IntrinsicColumnWidth(),
      border: TableBorder.all(color: context.tokens.textMuted.withValues(alpha: .4)),
      children: [
        TableRow(children: [for (final h in head) cell(h, bold: true)]),
        for (final (i, row) in rows.indexed)
          TableRow(
            children: [
              for (final (j, value) in row.indexed)
                cell(value, bold: marked.contains(i), prefix: j == 0 && marked.contains(i) ? '● ' : ''),
            ],
          ),
      ],
    );
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Text('${block['caption']}', style: context.text.titleSmall),
        SingleChildScrollView(scrollDirection: Axis.horizontal, child: table),
        if (toned) _toneKey(context),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    switch (block['type']) {
      case 'heading':
        return Semantics(
          header: true,
          child: Text(
            '${block['text']}',
            style: block['level'] == 3 ? context.text.titleSmall : context.text.titleMedium,
          ),
        );
      case 'note':
        return Text('${block['text']}');
      case 'rule':
        return _rule(context, block);
      case 'factor':
        return FactorCardView(card: block);
      case 'see':
        return _see(block['sections'] as List);
      case 'claim':
        final (mark, label) = switch (block['status']) {
          'met' => ('✓', l.dpMet),
          'partly' => ('±', l.dpPartly),
          _ => ('!', l.dpNotMet),
        };
        // the order of a domain: verdict, strengths, weak points each with its card
        return Panel(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text('$mark ${block['label'] ?? label}', style: context.text.labelMedium),
              Text('${block['title']}', style: context.text.titleSmall),
              if ('${block['net'] ?? ''}'.isNotEmpty) ...[
                const SizedBox(height: 8),
                Text('${l.dpNet}: ${block['net']}', style: context.text.titleSmall),
              ],
              if ((block['see'] as List? ?? const []).isNotEmpty) _see(block['see'] as List),
              for (final line in block['notes'] as List? ?? const []) Text('$line'),
              for (final (name, rules) in [(l.dpSupports, block['for']), (l.dpWeakens, block['against'])])
                if ((rules as List? ?? const []).isNotEmpty) ...[
                  const SizedBox(height: 8),
                  Text(name, style: context.text.labelLarge),
                  for (final r in (rules as List).cast<Map<String, dynamic>>())
                    r['type'] == 'factor' ? FactorCardView(card: r) : _rule(context, r),
                ],
            ],
          ),
        );
      case 'kv':
        return Column(
          children: [
            for (final row in (block['rows'] as List).cast<List<dynamic>>())
              Padding(
                padding: const EdgeInsets.symmetric(vertical: 2),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Expanded(flex: 2, child: Text('${row[0]}', style: context.text.titleSmall)),
                    const SizedBox(width: 8),
                    Expanded(flex: 3, child: Text('${row[1]}')),
                  ],
                ),
              ),
          ],
        );
      case 'table':
        return _table(context);
      case 'chart':
        return Column(
          children: [
            DocChart(block: block, style: style, lang: lang),
            ChartKey(lang: lang),
          ],
        );
      case 'grid':
        final items = (block['items'] as List).cast<Map<String, dynamic>>();
        return LayoutBuilder(
          builder: (context, box) {
            final columns = box.maxWidth >= 600 ? block['columns'] as int? ?? 2 : 1;
            final width = (box.maxWidth - 12 * (columns - 1)) / columns;
            return Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Wrap(
                  spacing: 12,
                  runSpacing: 16,
                  children: [
                    for (final item in items)
                      SizedBox(
                        width: width,
                        child: DocChart(block: item, style: style, lang: lang),
                      ),
                  ],
                ),
                const SizedBox(height: 8),
                ChartKey(lang: lang),
              ],
            );
          },
        );
      case 'bars':
        final rows = (block['rows'] as List).cast<Map<String, dynamic>>();
        String n(num v) => digits(v == v.roundToDouble() ? v.round() : v, lang);
        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text('${block['title']}', style: context.text.titleSmall),
            for (final r in rows)
              () {
                final value = r['value'] as num, ref = r['ref'] as num?;
                final top = [r['max'] as num, value, ref ?? 0, 0.000001].reduce((a, b) => a > b ? a : b);
                final tone = r['tone'] as String;
                return MergeSemantics(
                  child: Padding(
                    padding: const EdgeInsets.symmetric(vertical: 4),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        Text(
                          '${r['label']}  ${_toneMarks[tone]} ${n(value)}'
                          '${ref == null ? '' : ' / ${n(ref)} (${l.dpRefMark})'}',
                        ),
                        LinearProgressIndicator(
                          value: (value / top).clamp(0, 1).toDouble(),
                          minHeight: 12,
                          color: toneColor(context, tone),
                          backgroundColor: context.tokens.textMuted.withValues(alpha: .18),
                        ),
                      ],
                    ),
                  ),
                );
              }(),
            _toneKey(context),
          ],
        );
      case 'legend':
        return Wrap(
          spacing: 16,
          children: [for (final item in (block['items'] as List).cast<List<dynamic>>()) Text('${item[0]} ${item[1]}')],
        );
      case 'collapse':
        return ExpansionTile(
          tilePadding: EdgeInsets.zero,
          expandedCrossAxisAlignment: CrossAxisAlignment.stretch,
          title: Text('${block['summary']}'),
          children: [for (final b in (block['blocks'] as List).cast<Map<String, dynamic>>()) _child(b)],
        );
      default:
        return const SizedBox.shrink();
    }
  }
}
