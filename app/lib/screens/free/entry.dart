import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../state.dart';
import '../../widgets/common.dart';
import '../engage.dart';

/// Whether `/meta` lists a module as on. While the settings are not known (offline), only the Phase 1 pages show.
final flagProvider = Provider.family<bool, String>(
  (ref, name) => ((ref.watch(metaProvider).value?['features'] as List?) ?? const []).contains(name),
);

const defaultPlace = {'name': 'Pune', 'name_mr': 'पुणे', 'name_hi': 'पुणे', 'latitude': 18.5204, 'longitude': 73.8567};

/// The place chosen on the panchang page, shared by panchang, festivals and muhurta.
Map<String, dynamic> panchangPlace(String? stored) =>
    (stored == null ? null : jsonDecode(stored) as Map<String, dynamic>?) ?? defaultPlace;

Map<String, String> placeQuery(Map<String, dynamic> place) => {
  'lat': '${place['latitude']}',
  'lon': '${place['longitude']}',
};

/// ISO calendar day of a date, as the API takes it.
String isoDay(DateTime d) => d.toIso8601String().substring(0, 10);

/// A wrapping row of equal buttons: one column on narrow phones, two or three on wider screens.
class TileGrid extends StatelessWidget {
  const TileGrid({super.key, required this.tiles});

  final List<(IconData, String, String)> tiles;

  @override
  Widget build(BuildContext context) => LayoutBuilder(
    builder: (context, box) {
      final columns = box.maxWidth >= 700 ? 3 : 2;
      final width = (box.maxWidth - 8 * (columns - 1)) / columns;
      return Wrap(
        spacing: 8,
        runSpacing: 8,
        children: [
          for (final (icon, label, path) in tiles)
            SizedBox(
              width: width,
              child: OutlinedButton(
                onPressed: () => context.push(path),
                style: OutlinedButton.styleFrom(
                  padding: const EdgeInsets.all(12),
                  minimumSize: const Size(48, 72),
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
                ),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Icon(icon),
                    const SizedBox(height: 4),
                    Text(label, textAlign: TextAlign.center),
                  ],
                ),
              ),
            ),
        ],
      );
    },
  );
}

/// Home page entry points; a module that is off has none.
class FreeTools extends ConsumerWidget {
  const FreeTools({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    bool on(String flag) => ref.watch(flagProvider(flag));
    final perProfile = [
      for (final f in ['varshaphal', 'alerts', 'dasha_explorer', 'vargas']) on(f),
    ].contains(true);
    final tiles = [
      if (on('kundli_upload')) (Icons.upload_file, l.uploadTitle, '/upload'),
      if (on('horoscope')) (Icons.wb_twilight, l.horoscope, '/horoscope'),
      if (on('matching')) (Icons.favorite_border, l.matching, '/matching'),
      if (on('muhurta')) (Icons.event_available_outlined, l.muhurta, '/muhurta'),
      if (on('vastu')) (Icons.home_work_outlined, l.vastu, '/vastu'),
      if (on('calendar')) (Icons.celebration_outlined, l.festivals, '/festivals'),
      if (perProfile && on('accounts')) (Icons.people_outline, l.profiles, '/profiles'),
      if (on('learn')) (Icons.menu_book_outlined, l.learn, '/learn'),
    ];
    if (tiles.isEmpty) return const SizedBox.shrink();
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 8),
      child: Panel(
        title: l.freeTools,
        child: TileGrid(tiles: tiles),
      ),
    );
  }
}

/// Per profile pages, shown in the profile editor.
class ProfileTools extends ConsumerWidget {
  const ProfileTools({super.key, required this.id});

  final String id;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    bool on(String flag) => ref.watch(flagProvider(flag));
    final tiles = [
      if (on('varshaphal')) (Icons.cake_outlined, l.annualChart, '/profiles/$id/varshaphal'),
      if (on('alerts')) (Icons.notifications_none, l.upcoming, '/profiles/$id/alerts'),
      if (on('dasha_explorer')) (Icons.timeline, l.dashaExplorer, '/profiles/$id/dasha'),
      if (on('vargas')) (Icons.grid_view, l.chartViewer, '/profiles/$id/charts'),
      if (on('assistant')) (Icons.question_answer_outlined, l.askTitle, '/profiles/$id/ask'),
    ];
    final share = on('share_cards');
    if (tiles.isEmpty && !share) return const SizedBox.shrink();
    return Panel(
      title: l.profileTools,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          TileGrid(tiles: tiles),
          if (share) ShareChart(id: id),
        ],
      ),
    );
  }
}

/// A narrator document `{title, sections: [{id, heading, items}]}` as cards.
class DocView extends StatelessWidget {
  const DocView({super.key, required this.doc});

  final Map<String, dynamic> doc;

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      if ('${doc['title']}'.isNotEmpty) ...[
        Semantics(header: true, child: Text('${doc['title']}', style: context.text.titleMedium)),
        const SizedBox(height: 8),
      ],
      for (final s in (doc['sections'] as List).cast<Map<String, dynamic>>())
        if ((s['items'] as List).isNotEmpty)
          Panel(
            title: '${s['heading']}',
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                for (final item in s['items'] as List)
                  Padding(padding: const EdgeInsets.symmetric(vertical: 3), child: Text('$item')),
              ],
            ),
          ),
    ],
  );
}

/// `‹ label ›` to step through months or years.
class Pager extends StatelessWidget {
  const Pager({super.key, required this.label, required this.step, this.onLabel});

  /// Tapping the label, e.g. to pick a date.
  final VoidCallback? onLabel;

  final String label;
  final void Function(int) step;

  @override
  Widget build(BuildContext context) => Row(
    mainAxisAlignment: MainAxisAlignment.center,
    children: [
      IconButton(tooltip: context.l.previous, onPressed: () => step(-1), icon: const Icon(Icons.chevron_left)),
      Flexible(
        child: onLabel == null
            ? Text(label, style: context.text.titleMedium, textAlign: TextAlign.center)
            : TextButton.icon(
                onPressed: onLabel,
                icon: const Icon(Icons.calendar_month_outlined, size: 20),
                label: Text(label, style: context.text.titleMedium, textAlign: TextAlign.center),
              ),
      ),
      IconButton(tooltip: context.l.nextOne, onPressed: () => step(1), icon: const Icon(Icons.chevron_right)),
    ],
  );
}
