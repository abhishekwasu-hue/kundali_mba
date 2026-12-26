import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../l10n/gen/app_localizations.dart';
import '../names.dart';
import '../state.dart';
import '../widgets/common.dart';

/// "The chart points to X in this period: did it happen?" The answers only order candidate birth times.
class PastPeriodsScreen extends ConsumerStatefulWidget {
  const PastPeriodsScreen({super.key, required this.id});

  final String id;

  @override
  ConsumerState<PastPeriodsScreen> createState() => _PastPeriodsScreenState();
}

class _PastPeriodsScreenState extends ConsumerState<PastPeriodsScreen> with Busy {
  Map<String, dynamic>? _data;
  Object? _error;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() => _error = null);
    try {
      final data = await ref.read(apiProvider).pastPeriods(widget.id);
      if (mounted) setState(() => _data = data);
    } catch (error) {
      if (mounted) setState(() => _error = error);
    }
  }

  Future<void> _answer(String period, bool? happened) => run(() async {
    final data = await ref.read(apiProvider).answerPastPeriod(widget.id, period, happened);
    if (mounted) setState(() => _data = data);
  });

  @override
  Widget build(BuildContext context) {
    final data = _data;
    final back = '/kundli/${widget.id}';
    if (data == null) {
      return Shell(
        tab: 1,
        back: back,
        child: _error == null
            ? const PageBody(children: [Skeleton()])
            : Notice(
                icon: Icons.cloud_off_outlined,
                message: context.message(_error!),
                action: context.l.retry,
                onAction: _load,
              ),
      );
    }
    // like the report: everything is written in the report's language
    final lang = data['lang'] as String;
    final l = lookupAppLocalizations(Locale(lang));
    final questions = (data['questions'] as List).cast<Map<String, dynamic>>();
    return Shell(
      tab: 1,
      back: back,
      title: l.pastTitle,
      child: Localizations.override(
        context: context,
        locale: Locale(lang),
        child: Builder(
          builder: (context) => PageBody(
            children: [
              if (questions.isEmpty) Text(l.pastNone) else Text(l.pastIntro),
              if (data['flagged'] != true) Text(l.pastNotFlagged, style: context.text.bodySmall),
              if (data['flagged'] == true && (data['answered'] as int) > 0) _ranking(context, data, lang),
              for (final q in questions) _question(context, q, lang),
              Text(l.disclaimer, style: context.text.bodySmall),
            ],
          ),
        ),
      ),
    );
  }

  Widget _question(BuildContext context, Map<String, dynamic> q, String lang) {
    final l = context.l;
    final happened = q['happened'] as bool?;
    return Panel(
      key: ValueKey(q['id']),
      title: l.pastPeriodSpan(
        formatDate(q['start'] as String, lang),
        formatDate(q['end'] as String, lang),
        digits(q['age'] as int, lang),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('${q['text']}'),
          const SizedBox(height: 8),
          Wrap(
            spacing: 8,
            children: [
              for (final (value, label) in [(true, l.pastYes), (false, l.pastNo)])
                ChoiceChip(
                  label: Text(label),
                  selected: happened == value,
                  onSelected: (_) => _answer(q['id'] as String, happened == value ? null : value),
                ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _ranking(BuildContext context, Map<String, dynamic> data, String lang) {
    final l = context.l;
    final rows = (data['ranking'] as List).cast<Map<String, dynamic>>();
    final available = (data['available'] as List).cast<String>();
    final few = (data['answered'] as int) < (data['min_answers'] as int);
    return Panel(
      title: l.pastRankTitle,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(l.pastRankNote, style: TextStyle(color: context.tokens.attention)),
          if (few) Text(l.pastNeedMore(digits(data['min_answers'] as int, lang))),
          for (final r in rows) ...[
            const SizedBox(height: 8),
            Text(
              l.pastCandidate(digits(r['birth_time'] as String, lang), digits(r['match'] as int, lang)),
              style: context.text.titleSmall,
            ),
            Text(
              l.pastLagnas(
                signName(r['lagna'] as int, lang),
                signName(r['d9_lagna'] as int, lang),
                signName(r['d10_lagna'] as int, lang),
              ),
            ),
          ],
          const SizedBox(height: 8),
          Text(available.isEmpty ? l.pastAvailableNone : l.pastAvailable(available.join(', '))),
        ],
      ),
    );
  }
}
