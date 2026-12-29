import 'package:flutter/semantics.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../pages.dart';
import 'checks.dart';
import 'client.dart';
import 'common.dart';
import 'plan.dart';

const mandalaLayers = ['grid', 'deities', 'brahma', 'marmas', 'diagonals', 'rooms'];

class MandalaTab extends ConsumerStatefulWidget {
  const MandalaTab({super.key, required this.plan});

  final PlanController plan;

  @override
  ConsumerState<MandalaTab> createState() => _MandalaState();
}

class _MandalaState extends ConsumerState<MandalaTab> {
  int _grid = 81;
  final _layers = {...mandalaLayers};

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    if (hasNoOutline(widget.plan)) {
      return PageBody(maxWidth: 700, children: [SavedNote(widget.plan), const DrawFirst()]);
    }
    return PageBody(
      maxWidth: 700,
      children: [
        SavedNote(widget.plan),
        Choices<int>(
          options: {81: l.vastuGrid(digits(81, lang)), 64: l.vastuGrid(digits(64, lang))},
          selected: _grid,
          onSelected: (g) => setState(() => _grid = g),
        ),
        const SizedBox(height: 8),
        Wrap(
          alignment: WrapAlignment.center,
          spacing: 8,
          runSpacing: 4,
          children: [
            for (final layer in mandalaLayers)
              FilterChip(
                key: ValueKey('layer_$layer'),
                label: Text(vk(context, 'vastuLayer', layer)),
                selected: _layers.contains(layer),
                onSelected: (on) => setState(() => on ? _layers.add(layer) : _layers.remove(layer)),
              ),
          ],
        ),
        const SizedBox(height: 8),
        Loader<Json>(
          id: '$_grid$lang',
          load: () async {
            // not during the build that started this load: saving tells its listeners at once
            await null;
            await widget.plan.flush();
            return ref.read(vastuApiProvider).mandala(widget.plan.propertyId, _grid, widget.plan.floor, lang);
          },
          builder: (context, data) => _Overlay(data: data, layers: _layers, lang: lang),
        ),
      ],
    );
  }
}

Offset? _point(Object? p) {
  final v = p is Map ? p['point'] : p;
  return v is List && v.length >= 2 ? off(v) : null;
}

class _Square {
  _Square(this.row, this.col, this.polygon, this.deities, this.brahma);

  final int row, col;
  final List<Offset> polygon;
  final List<String> deities;
  final bool brahma;
}

class _Overlay extends StatelessWidget {
  const _Overlay({required this.data, required this.layers, required this.lang});

  final Json data;
  final Set<String> layers;
  final String lang;

  /// A deity comes as an object with names, or as an id listed in `deities`.
  String _deity(Object? d, Map<String, Json> byId) {
    final entry = d is Map ? asJson(d) : byId['$d'] ?? <String, dynamic>{'id': d};
    final names = entry['names'] ?? byId['${entry['id']}']?['names'];
    return '${entry['name'] ?? (names is Map ? names[lang] : null) ?? entry['id']}';
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final byId = {for (final d in jsonList(data['deities'])) '${d['id']}': d};
    final squares = [
      for (final s in jsonList(data['squares']))
        _Square(s['row'] as int, s['col'] as int, polygonOf(s['polygon']), [
          for (final d in s['deities'] as List? ?? const []) _deity(d, byId),
        ], s['brahma'] == true),
    ];
    if (squares.isEmpty) return Notice(icon: Icons.grid_on, message: l.vastuNeedOutline);
    final rooms = jsonList(data['rooms']);
    // the door's place in words: the side its wall faces, the number along it and the deity of that square
    String pada(Object? id) {
      final m = RegExp(r'^([NESW])(\d+)$').firstMatch('$id');
      final size = data['grid'] == 64 ? 8 : 9;
      if (m == null) return '$id';
      final side = m[1]!, n = int.parse(m[2]!);
      final (row, col) = switch (side) {
        'N' => (0, n - 1),
        'E' => (n - 1, size - 1),
        'S' => (size - 1, size - n),
        _ => (size - n, 0),
      };
      final deity = squares.where((s) => s.row == row && s.col == col).firstOrNull?.deities.join(', ') ?? '';
      final where = l.vastuPadaName(zoneName(context, side), digits(n, lang));
      return deity.isEmpty ? where : '$where ($deity)';
    }

    String roomsIn(_Square s) => [
      for (final r in rooms)
        if ((r['cells'] as List? ?? const []).any((c) => (c as List)[0] == s.row && c[1] == s.col))
          vk(context, 'vastuRoom', r['type']),
    ].join(', ');
    String describe(_Square s) => [
      l.vastuSquare(digits(s.row + 1, lang), digits(s.col + 1, lang)),
      if (s.deities.isNotEmpty) s.deities.join(', '),
      if (s.brahma) l.vastuLayer_brahma,
      if (roomsIn(s).isNotEmpty) roomsIn(s),
    ].join('; ');

    final outline = polygonOf(data['outline']);
    final points = [...outline, for (final s in squares) ...s.polygon];
    final box = points
        .skip(1)
        .fold(Rect.fromPoints(points.first, points.first), (r, p) => r.expandToInclude(Rect.fromPoints(p, p)));
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        AspectRatio(
          aspectRatio: (box.width / box.height).clamp(.6, 1.6),
          child: InteractiveViewer(
            maxScale: 8,
            child: LayoutBuilder(
              builder: (context, c) {
                final scale = [c.maxWidth / box.width, c.maxHeight / box.height].reduce((a, b) => a < b ? a : b) * .96;
                final origin = c.biggest.center(Offset.zero) - box.center * scale;
                Offset at(Offset p) => origin + p * scale;
                return GestureDetector(
                  onTapUp: (d) {
                    final p = (d.localPosition - origin) / scale;
                    final hit = squares.where((s) => inPolygon(p, s.polygon)).firstOrNull;
                    if (hit == null) return;
                    showModalBottomSheet<void>(
                      context: context,
                      builder: (_) => SafeArea(
                        child: SingleChildScrollView(
                          padding: const EdgeInsets.all(24),
                          child: Text(describe(hit), style: context.text.titleMedium),
                        ),
                      ),
                    );
                  },
                  child: CustomPaint(
                    key: const ValueKey('vastuMandala'),
                    size: c.biggest,
                    painter: _MandalaOverlayPainter(context, squares, data, outline, layers, at, describe, roomsIn, [
                      for (final (i, r) in rooms.indexed) (digits(i + 1, lang), r['cells'] as List? ?? const []),
                    ]),
                  ),
                );
              },
            ),
          ),
        ),
        const SizedBox(height: 8),
        Text(l.vastuTapSquare, style: context.text.bodySmall, textAlign: TextAlign.center),
        Panel(
          title: l.vastuInSquares,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              if (data['entrance_unclear'] == true)
                BandTag('needs_attention', text: '${data['entrance_text'] ?? l.vastuEntranceUnclear}')
              else if (data['entrance_pada'] != null)
                Text(l.vastuEntrancePada(pada(data['entrance_pada']))),
              if (rooms.isEmpty) Text(l.vastuNoRooms),
              for (final (i, r) in rooms.indexed)
                Text(
                  '${digits(i + 1, lang)}. '
                  '${l.vastuRoomSquares(vk(context, 'vastuRoom', r['type']), digits((r['cells'] as List? ?? const []).length, lang))}',
                ),
            ],
          ),
        ),
      ],
    );
  }
}

class _MandalaOverlayPainter extends CustomPainter {
  _MandalaOverlayPainter(
    this.context,
    this.squares,
    this.data,
    this.outline,
    Set<String> layers,
    this.at,
    this.describe,
    this.roomsIn,
    this.badges,
  ) : layers = {...layers},
      scaler = MediaQuery.textScalerOf(context);

  final BuildContext context;
  final List<_Square> squares;
  final Json data;
  final List<Offset> outline;
  final Set<String> layers;
  final Offset Function(Offset) at;
  final String Function(_Square) describe, roomsIn;

  /// The number of each room in the list below, with the squares it covers.
  final List<(String, List<dynamic>)> badges;
  final TextScaler scaler;

  Path _path(List<Offset> points) => Path()..addPolygon([for (final p in points) at(p)], true);

  @override
  void paint(Canvas canvas, Size size) {
    final t = context.tokens;
    Paint stroke(Color c, double w) => Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = w
      ..color = c;
    void text(String value, Rect box, Color color, double font) {
      final painter = TextPainter(
        text: TextSpan(
          text: value,
          style: context.text.labelSmall!.copyWith(color: color, fontSize: font, height: 1.15),
        ),
        textAlign: TextAlign.center,
        textDirection: TextDirection.ltr,
        textScaler: scaler,
        maxLines: 2,
        ellipsis: '…',
      )..layout(maxWidth: box.width);
      painter.paint(canvas, box.center - Offset(painter.width / 2, painter.height / 2));
    }

    for (final s in squares) {
      if (s.polygon.length < 3) continue;
      final path = _path(s.polygon);
      if (layers.contains('brahma') && s.brahma) {
        canvas.drawPath(path, Paint()..color = t.primary.withValues(alpha: .35));
      }
      if (layers.contains('rooms') && roomsIn(s).isNotEmpty) {
        canvas.drawPath(path, Paint()..color = t.teal.withValues(alpha: .25));
      }
      if (layers.contains('grid')) canvas.drawPath(path, stroke(t.textMuted, 1));
      if (layers.contains('deities') && s.deities.isNotEmpty) {
        final box = path.getBounds().deflate(1);
        // small squares show the first letters; a tap or a pinch shows the whole name
        text(s.deities.first, box, t.text, (box.width / 3.5).clamp(9, 13));
      }
    }
    if (outline.length >= 3) canvas.drawPath(_path(outline), stroke(t.text, 2.5));
    // the square of the main door
    if (data['entrance_cell'] case [final int row, final int col]) {
      for (final s in squares.where((s) => s.row == row && s.col == col && s.polygon.length >= 3)) {
        canvas.drawPath(_path(s.polygon), stroke(t.primaryInk, 4));
      }
    }
    if (layers.contains('rooms')) {
      // each room's number on the middle of its squares, so that it is not told by the tint alone
      for (final (number, cells) in badges) {
        final centres = [
          for (final s in squares)
            if (s.polygon.length >= 3 && cells.any((c) => (c as List)[0] == s.row && c[1] == s.col))
              _path(s.polygon).getBounds().center,
        ];
        if (centres.isEmpty) continue;
        final centre = centres.reduce((a, b) => a + b) / centres.length.toDouble();
        final radius = scaler.scale(10);
        canvas.drawCircle(centre, radius, Paint()..color = t.surface);
        canvas.drawCircle(centre, radius, stroke(t.teal, 2));
        text(number, Rect.fromCircle(center: centre, radius: radius), t.text, 12);
      }
    }
    if (layers.contains('diagonals')) {
      for (final d in data['diagonals'] as List? ?? const []) {
        final a = _point(d is Map ? d['from'] : (d as List)[0]);
        final b = _point(d is Map ? d['to'] : (d as List)[1]);
        if (a != null && b != null) canvas.drawLine(at(a), at(b), stroke(t.attention, 1.5));
      }
    }
    if (layers.contains('marmas')) {
      for (final m in data['marmas'] as List? ?? const []) {
        final p = _point(m);
        // a diamond, so that it is not told apart by colour alone
        if (p != null) {
          final c = at(p);
          canvas.drawPath(
            Path()..addPolygon([
              c + const Offset(0, -6),
              c + const Offset(6, 0),
              c + const Offset(0, 6),
              c + const Offset(-6, 0),
            ], true),
            Paint()..color = t.attention,
          );
        }
      }
    }
  }

  @override
  SemanticsBuilderCallback get semanticsBuilder =>
      (size) => [
        for (final s in squares)
          if (s.polygon.length >= 3)
            CustomPainterSemantics(
              rect: _path(s.polygon).getBounds(),
              properties: SemanticsProperties(label: describe(s), textDirection: TextDirection.ltr),
            ),
      ];

  @override
  bool shouldRepaint(_MandalaOverlayPainter old) => true;

  @override
  bool shouldRebuildSemantics(_MandalaOverlayPainter old) => true;
}
