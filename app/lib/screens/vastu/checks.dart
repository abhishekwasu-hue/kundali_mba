import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../pages.dart';
import 'client.dart';
import 'common.dart';
import 'plan.dart';

class ChecksTab extends ConsumerWidget {
  const ChecksTab({super.key, required this.plan});

  final PlanController plan;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final lang = ref.watch(settingsProvider).lang;
    return PageBody(
      maxWidth: 700,
      children: [
        SavedNote(plan),
        if (hasNoOutline(plan)) const DrawFirst(),
        Loader<Json>(
          id: '$lang/${plan.floor}',
          load: () async {
            // not during the build that started this load: saving tells its listeners at once
            await null;
            await plan.flush();
            final api = ref.read(vastuApiProvider);
            final reply = await api.checks(plan.propertyId, lang, floor: plan.version > 0 ? plan.floor : null);
            // the reply names its floor, which is not the one on the screen when that has no plan: its rooms give
            // the numbers
            final floor = reply['floor'];
            var rooms = plan.rooms;
            if (floor is int && floor != plan.floor) {
              rooms = asJson((await api.plan(plan.propertyId, floor))?['plan'])['rooms'] as List? ?? const [];
            }
            return {...reply, 'plan_rooms': rooms};
          },
          builder: (context, data) => ChecksView(data: data, rooms: jsonList(data['plan_rooms'])),
        ),
      ],
    );
  }
}

/// Says so when what is shown comes from the saved plan while the screen holds other changes.
class SavedNote extends StatelessWidget {
  const SavedNote(this.plan, {super.key});

  final PlanController plan;

  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: plan,
    builder: (context, _) => plan.state == SaveState.failed || plan.state == SaveState.conflict
        ? Panel(
            child: Row(
              children: [
                Icon(Icons.sync_problem_outlined, color: context.tokens.attention),
                const SizedBox(width: 8),
                Expanded(child: Text(context.l.vastuShowsSaved)),
              ],
            ),
          )
        : const SizedBox.shrink(),
  );
}

/// The reply of `GET /checks` (also the snapshot an expert sees): counts first, strengths, then what to look at.
class ChecksView extends ConsumerWidget {
  const ChecksView({super.key, required this.data, this.rooms = const []});

  final Json data;

  /// The rooms of the plan that was checked, in its order: `room_indices` of a result are places in this list.
  final List<Json> rooms;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final summary = asJson(data['summary'] ?? data);
    final counts = asJson(summary['counts']);
    final results = jsonList(data['results']);
    final missing = jsonList(data['not_checked']);
    final strengths = jsonList(summary['strengths']);
    final lookAt = jsonList(summary['look_at']);
    // which room, when the plan holds several of one kind
    String which(Json r) => [
      for (final i in r['room_indices'] as List? ?? const [])
        if (i is int && i >= 0 && i < rooms.length && rooms.where((x) => x['type'] == rooms[i]['type']).length > 1)
          _numbered(context, 'vastuRoom', rooms[i]['type'], i, lang),
    ].join(', ');
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Panel(
          child: Wrap(
            spacing: 16,
            runSpacing: 8,
            children: [
              for (final band in ['favourable', 'needs_attention', 'neutral', 'not_checked'])
                BandTag(
                  band,
                  text:
                      '${digits(counts[band] ?? (band == 'not_checked' ? missing.length : 0), lang)} '
                      '${bandStyle(context, band).label}',
                ),
            ],
          ),
        ),
        if (strengths.isNotEmpty)
          Panel(
            title: l.vastuStrengths,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [for (final r in strengths) _Result(r, 'favourable', which: which(r))],
            ),
          ),
        if (lookAt.isNotEmpty)
          Panel(
            title: l.vastuLookAt,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [for (final r in lookAt) _Result(r, 'needs_attention', step: true, which: which(r))],
            ),
          ),
        if (data['ladder'] is List)
          Panel(
            title: l.vastuSteps,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                for (final s in data['ladder'] as List)
                  Text('• ${s is Map ? s['text'] ?? vk(context, 'vastuStep', s['step']) : s}'),
              ],
            ),
          ),
        if ([data['no_rule_rooms'], data['silent_rooms'], data['silent_trees']].any((v) => v is List && v.isNotEmpty))
          Panel(
            title: l.vastuNoRuleTitle,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                if (data['no_rule_rooms'] case final List<dynamic> types when types.isNotEmpty)
                  Text(l.vastuNoRuleRooms([for (final t in types) vk(context, 'vastuRoom', t)].join(', '))),
                for (final r in jsonList(data['silent_rooms']))
                  Text(l.vastuSilentHere(_numbered(context, 'vastuRoom', r['type'], r['index'], lang))),
                for (final t in jsonList(data['silent_trees']))
                  Text(l.vastuSilentHere(_numbered(context, 'vastuTree', t['species'], t['index'], lang))),
              ],
            ),
          ),
        for (final band in ['favourable', 'needs_attention', 'neutral'])
          if (results.any((r) => r['band'] == band))
            Card(
              child: ExpansionTile(
                key: ValueKey('band_$band'),
                title: BandTag(
                  band,
                  text:
                      '${bandStyle(context, band).label} '
                      '(${digits(results.where((r) => r['band'] == band).length, lang)})',
                ),
                childrenPadding: const EdgeInsets.all(12),
                expandedCrossAxisAlignment: CrossAxisAlignment.stretch,
                children: [for (final r in results.where((r) => r['band'] == band)) _Result(r, band, which: which(r))],
              ),
            ),
        if (missing.isNotEmpty)
          Card(
            child: ExpansionTile(
              title: BandTag('not_checked', text: '${l.vastuBand_not_checked} (${digits(missing.length, lang)})'),
              childrenPadding: const EdgeInsets.all(12),
              expandedCrossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                for (final m in missing)
                  Padding(
                    padding: const EdgeInsets.symmetric(vertical: 4),
                    child: Text(
                      '${m['text'] ?? vk(context, 'vastuCategory', m['category'])}: '
                      '${l.vastuMissing([for (final f in m['missing'] as List? ?? const []) vk(context, 'vastuFact', f)].join(', '))}',
                    ),
                  ),
              ],
            ),
          ),
      ],
    );
  }
}

/// "Kitchen (2)": the number is the place in the room or tree list, as the mandala tab numbers them.
String _numbered(BuildContext context, String group, Object? id, Object? index, String lang) =>
    '${vk(context, group, id)}${index is int ? ' (${digits(index + 1, lang)})' : ''}';

class _Result extends StatelessWidget {
  const _Result(this.result, this.band, {this.step = false, this.which = ''});

  final Json result;
  final String band, which;
  final bool step;

  @override
  Widget build(BuildContext context) {
    final r = result;
    final fear = r['fear_rewrite_text'];
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          BandTag('${r['band'] ?? band}', text: vk(context, 'vastuCategory', r['category'])),
          if (which.isNotEmpty) Text(which, style: context.text.titleSmall),
          Text('${r['text'] ?? r['text_id'] ?? ''}'),
          if (fear != null) Text('$fear'),
          if (step && r['step'] != null)
            Text(
              '${vk(context, 'vastuStep', r['step'])}${r['step_text'] == null ? '' : ': ${r['step_text']}'}',
              style: context.text.titleSmall,
            ),
          if (r['basis'] != null) Citation(basis: asJson(r['basis']), sourceType: r['source_type'] as String?),
        ],
      ),
    );
  }
}

/// True when the floor on screen has no outline yet.
bool hasNoOutline(PlanController plan) => plan.ready && (plan.data['outline'] as List? ?? const []).isEmpty;

/// What to do first, with the way there (the plan is the first tab).
class DrawFirst extends StatelessWidget {
  const DrawFirst({super.key});

  @override
  Widget build(BuildContext context) => Notice(
    icon: Icons.architecture,
    message: context.l.vastuDrawFirst,
    action: context.l.vastuGoToPlan,
    onAction: () => DefaultTabController.of(context).animateTo(0),
  );
}
