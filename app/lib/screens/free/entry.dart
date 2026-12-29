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
      Widget tile((IconData, String, String) t) => OutlinedButton(
        onPressed: () => context.push(t.$3),
        style: OutlinedButton.styleFrom(
          padding: const EdgeInsets.all(12),
          minimumSize: const Size(48, 72),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
        ),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(t.$1),
            const SizedBox(height: 4),
            Text(t.$2, textAlign: TextAlign.center),
          ],
        ),
      );
      return Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        spacing: 8,
        children: [
          for (var row = 0; row < tiles.length; row += columns)
            // the tiles of a row are as high as its highest
            IntrinsicHeight(
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                spacing: 8,
                children: [
                  for (var i = row; i < row + columns; i++)
                    Expanded(child: i < tiles.length ? tile(tiles[i]) : const SizedBox.shrink()),
                ],
              ),
            ),
        ],
      );
    },
  );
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
          if (share) ...[if (tiles.isNotEmpty) const SizedBox(height: 8), ShareChart(id: id)],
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
