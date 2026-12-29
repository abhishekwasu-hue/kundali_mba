import 'package:material_ui/material_ui.dart';

import '../l10n/gen/app_localizations.dart';
import 'common.dart';

/// The guidance card of a weak point (change order 15, K2): what, why, daily life, what it can delay, what to do,
/// what improves it. The text is the server's; the headings follow the language of the widgets around it.
class FactorCardView extends StatefulWidget {
  const FactorCardView({super.key, required this.card});

  final Map<String, dynamic> card;

  /// The cards of a `cards` list, then the sentences of a `notes` list; either may be missing (older reports).
  static List<Widget> beneath(dynamic cards, [dynamic notes]) => [
    for (final c in ((cards as List?) ?? const []).cast<Map<String, dynamic>>()) FactorCardView(card: c),
    for (final n in (notes as List?) ?? const []) Padding(padding: const EdgeInsets.only(bottom: 8), child: Text('$n')),
  ];

  @override
  State<FactorCardView> createState() => _FactorCardState();
}

/// Below this widget a card shows what the point is and keeps the rest behind a button.
class FoldCards extends InheritedWidget {
  const FoldCards({super.key, required super.child});

  @override
  bool updateShouldNotify(FoldCards old) => false;
}

class _FactorCardState extends State<FactorCardView> {
  bool _open = false;

  @override
  Widget build(BuildContext context) {
    final l = AppLocalizations.of(context);
    final card = widget.card;
    final folds = context.dependOnInheritedWidgetOfExactType<FoldCards>() != null;
    final full = !folds || _open;
    final compact = card['compact'] == true;
    final practice = card['practice'] as Map<String, dynamic>?;
    final source = '${card['source'] ?? ''}';
    Widget part(String label, String text) => Padding(
      padding: const EdgeInsets.only(top: 6),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(label, style: context.text.labelLarge?.copyWith(color: context.tokens.teal)),
          Text(text),
        ],
      ),
    );
    return Container(
      margin: const EdgeInsets.only(top: 4, bottom: 10),
      padding: const EdgeInsets.only(left: 8),
      decoration: BoxDecoration(
        border: Border(left: BorderSide(color: context.tokens.attention, width: 3)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          part(card['mixed'] == true ? l.karmaCardWatch : l.karmaCardWhat, '${card['what']}'),
          if (source.isNotEmpty) Text('${l.dpSource}: $source', style: context.text.bodySmall),
          if (full && !compact) ...[
            part(l.karmaCardWhy, '${card['why']}'),
            part(l.karmaCardDaily, '${card['daily']}'),
            part(l.karmaCardReduces, '${card['reduces']}'),
          ],
          if (full) ...[
            part(l.karmaCardActions, (card['actions'] as List).map((a) => '• $a').join('\n')),
            if (practice != null) part(l.karmaCardPractice, '${practice['text']} (${practice['source']})'),
            if (!compact) part(l.karmaCardImproves, '${card['improves']}'),
            Padding(
              padding: const EdgeInsets.only(top: 6),
              child: Text('${card['closing']}', style: const TextStyle(fontStyle: FontStyle.italic)),
            ),
          ],
          if (folds)
            Align(
              alignment: AlignmentDirectional.centerStart,
              child: TextButton.icon(
                onPressed: () => setState(() => _open = !_open),
                icon: Icon(_open ? Icons.expand_less : Icons.expand_more),
                label: Text(_open ? l.cardLess : l.cardMore),
              ),
            ),
        ],
      ),
    );
  }
}
