import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../api.dart';
import '../../charts/charts.dart';
import '../../generated/strings.g.dart';
import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../pages.dart';
import 'entry.dart';

const _vargas = [1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60];

/// A page of one saved profile, with the profile's name in the body.
class _ProfilePage extends ConsumerWidget {
  const _ProfilePage({required this.id, required this.title, required this.children});

  final String id, title;
  final List<Widget> children;

  @override
  Widget build(BuildContext context, WidgetRef ref) => Shell(
    title: title,
    back: '/profiles/$id',
    child: PageBody(
      maxWidth: 700,
      children: [
        Loader<String>(
          id: id,
          load: () async =>
              '${(await ref.read(apiProvider).profiles()).where((p) => p['id'] == id).firstOrNull?['name'] ?? ''}',
          builder: (context, name) => Text(name, style: context.text.titleMedium),
        ),
        const SizedBox(height: 8),
        ...children,
      ],
    ),
  );
}

class AlertsScreen extends ConsumerWidget {
  const AlertsScreen({super.key, required this.id});

  final String id;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final lang = ref.watch(settingsProvider).lang;
    return _ProfilePage(
      id: id,
      title: context.l.upcoming,
      children: [
        Loader<Map<String, dynamic>>(
          id: '$id$lang',
          load: () => ref.read(apiProvider).read('/profiles/$id/alerts', query: {'lang': lang}, auth: true),
          builder: (context, reply) => DocView(doc: reply['text'] as Map<String, dynamic>),
        ),
      ],
    );
  }
}

class VarshaphalScreen extends ConsumerStatefulWidget {
  const VarshaphalScreen({super.key, required this.id});

  final String id;

  @override
  ConsumerState<VarshaphalScreen> createState() => _VarshaphalState();
}

class _VarshaphalState extends ConsumerState<VarshaphalScreen> {
  int _year = DateTime.now().year;

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return _ProfilePage(
      id: widget.id,
      title: l.annualChart,
      children: [
        Pager(label: digits(_year, lang), step: (n) => setState(() => _year += n)),
        Loader<Map<String, dynamic>>(
          id: '$_year$lang',
          load: () => ref
              .read(apiProvider)
              .read('/profiles/${widget.id}/varshaphal', query: {'year': '$_year', 'lang': lang}, auth: true),
          builder: (context, reply) => Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              KundliChart(data: (reply['varshaphal'] as Map)['chart'] as Map<String, dynamic>, lang: lang),
              const SizedBox(height: 12),
              DocView(doc: reply['text'] as Map<String, dynamic>),
            ],
          ),
        ),
      ],
    );
  }
}

class DashaScreen extends ConsumerStatefulWidget {
  const DashaScreen({super.key, required this.id});

  final String id;

  @override
  ConsumerState<DashaScreen> createState() => _DashaState();
}

class _DashaState extends ConsumerState<DashaScreen> {
  String _system = 'vimshottari';

  /// Vimshottari lords are planets, char lords are signs, yogini lords have their own names.
  String _lord(String lord, String lang) => switch (_system) {
    'yogini' => lookup(context.l, 'yogini_$lord'),
    'char' => signName(signIds.indexOf(lord), lang),
    _ => planetName(lord, lang),
  };

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return _ProfilePage(
      id: widget.id,
      title: l.dashaExplorer,
      children: [
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: [
            for (final (id, label) in [
              ('vimshottari', l.dashaVimshottari),
              ('yogini', l.dashaYogini),
              ('char', l.dashaChar),
            ])
              ChoiceChip(label: Text(label), selected: _system == id, onSelected: (_) => setState(() => _system = id)),
          ],
        ),
        const SizedBox(height: 12),
        Loader<Map<String, dynamic>>(
          id: _system,
          load: () => ref
              .read(apiProvider)
              .read('/profiles/${widget.id}/dasha', query: {'system': _system, 'level': '2'}, auth: true),
          builder: (context, reply) {
            // the reply names its own system, so an old reply is never read with the new names
            if (reply['system'] != _system) return const Skeleton(rows: 3);
            final running = (reply['running'] as List).cast<Map>();
            bool current(Map p, int level) =>
                running.length > level && running[level]['lord'] == p['lord'] && running[level]['start'] == p['start'];
            String span(Map p) => '${formatDate('${p['start']}', lang)} – ${formatDate('${p['end']}', lang)}';
            return Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                if (reply['time_unknown'] == true) Text(l.accUnknown),
                if (running.isNotEmpty)
                  Panel(
                    title: l.runningNow,
                    child: Text(
                      [for (final (i, p) in running.take(3).indexed) periodName(_lord('${p['lord']}', lang), i, lang)]
                          .join(' – '),
                    ),
                  ),
                for (final p in (reply['periods'] as List).cast<Map>())
                  Card(
                    child: ExpansionTile(
                      shape: const Border(),
                      initiallyExpanded: current(p, 0),
                      title: Text(periodName(_lord('${p['lord']}', lang), 0, lang), style: context.text.titleSmall),
                      subtitle: Text('${span(p)}${current(p, 0) ? ' · ${l.runningNow}' : ''}'),
                      children: [
                        for (final c in ((p['children'] as List?) ?? const []).cast<Map>())
                          ListTile(
                            dense: true,
                            selected: current(p, 0) && current(c, 1),
                            title: Text(periodName(_lord('${c['lord']}', lang), 1, lang)),
                            subtitle: Text('${span(c)}${current(p, 0) && current(c, 1) ? ' · ${l.runningNow}' : ''}'),
                          ),
                      ],
                    ),
                  ),
              ],
            );
          },
        ),
      ],
    );
  }
}

/// Divisional charts and the bhava chalit.
class ChartsScreen extends ConsumerStatefulWidget {
  const ChartsScreen({super.key, required this.id});

  final String id;

  @override
  ConsumerState<ChartsScreen> createState() => _ChartsState();
}

class _ChartsState extends ConsumerState<ChartsScreen> {
  int _division = 9; // 0 is the chalit
  bool _south = false;

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    String name(int d) => d == 0 ? l.chalitChart : vargaName(d, lang);
    return _ProfilePage(
      id: widget.id,
      title: l.chartViewer,
      children: [
        DropdownButton<int>(
          isExpanded: true,
          value: _division,
          items: [
            for (final d in [..._vargas, 0]) DropdownMenuItem(value: d, child: Text(name(d))),
          ],
          onChanged: (v) => setState(() => _division = v!),
        ),
        if (_division != 0)
          Choices<bool>(
            options: {false: l.northIndian, true: l.southIndian},
            selected: _south,
            onSelected: (v) => setState(() => _south = v),
          ),
        const SizedBox(height: 12),
        Loader<(int, Map<String, dynamic>)>(
          id: '$_division',
          load: () async {
            final d = _division;
            final path = '/profiles/${widget.id}/${d == 0 ? 'chalit' : 'vargas/$d'}';
            try {
              return (d, await ref.read(apiProvider).read(path, auth: true));
            } on ApiException catch (e) {
              // without a birth time only D1 exists: open it instead of an error that no retry can fix
              if (e.code != 'birthTimeNeeded' || d == 1) rethrow;
              if (mounted && d == _division) setState(() => _division = 1);
              return (d, <String, dynamic>{});
            }
          },
          builder: (context, data) {
            final (d, chart) = data;
            if (d != _division) return const Skeleton(rows: 3);
            if (d != 0) {
              return Column(
                children: [
                  // D1 only: the server refuses the other divisions without a birth time
                  if (chart['time_unknown'] == true) Text(l.timeUnknownNote),
                  KundliChart(data: chart, lang: lang, south: _south, title: name(d)),
                ],
              );
            }
            final houses = chart['houses'] as Map;
            final shifted = (chart['shifted'] as List).toSet();
            return Panel(
              title: l.chalitChart,
              child: Column(
                children: [
                  for (final e in houses.entries)
                    ListTile(
                      contentPadding: EdgeInsets.zero,
                      title: Text(planetName('${e.key}', lang)),
                      subtitle: shifted.contains(e.key) ? Text(l.chalitShifted) : null,
                      trailing: Text('${l.colHouse} ${digits(e.value as int, lang)}'),
                    ),
                ],
              ),
            );
          },
        ),
      ],
    );
  }
}
