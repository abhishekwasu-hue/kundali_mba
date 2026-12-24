import 'dart:math';
import 'dart:typed_data';

import 'package:flutter/semantics.dart';
import 'package:material_ui/material_ui.dart';

import '../../widgets/common.dart';
import 'common.dart';
import 'plan.dart';

enum PlanTool { select, outline, room, door, water, tree, north }

/// What is selected: a room, a water point, a tree or the door.
typedef Picked = ({String kind, int index});

/// The drawing surface: one finger draws or moves, two fingers zoom and pan.
class PlanCanvas extends StatefulWidget {
  const PlanCanvas({
    super.key,
    required this.plan,
    required this.tool,
    required this.roomType,
    required this.species,
    required this.snap,
    required this.draft,
    required this.picked,
    required this.onPicked,
    required this.onDraft,
    this.backdrop,
    this.backdropWidth = 40,
    required this.onRefused,
  });

  final PlanController plan;
  final PlanTool tool;
  final String roomType, species;
  final bool snap;

  /// Corners of an outline that is being drawn.
  final List<Offset> draft;
  final Picked? picked;
  final ValueChanged<Picked?> onPicked;
  final ValueChanged<List<Offset>> onDraft;
  final Uint8List? backdrop;
  final double backdropWidth;

  /// Says why something was not added or changed.
  final ValueChanged<String> onRefused;

  @override
  State<PlanCanvas> createState() => PlanCanvasState();
}

class PlanCanvasState extends State<PlanCanvas> {
  double scale = 0;
  Offset origin = Offset.zero;
  Size _size = Size.zero;
  String? _units;

  double _startScale = 1;
  Offset _startOrigin = Offset.zero, _startFocal = Offset.zero, _down = Offset.zero;
  Rect? _rect;
  String? _drag;
  int _vertex = 0;
  List<Offset> _was = const [];

  PlanController get plan => widget.plan;
  bool get _metres => plan.data['units'] == 'm';
  double get _step => _metres ? .5 : 1;
  double get _roomSize => _metres ? 3 : 10;

  Offset toPlan(Offset screen) => (screen - origin) / scale;
  Offset toScreen(Offset p) => origin + p * scale;

  Offset _snapped(Offset p) => widget.snap ? Offset((p.dx / _step).round() * _step, (p.dy / _step).round() * _step) : p;

  void fit() {
    final points = [...plan.outline, ...widget.draft, for (final r in plan.rooms) ...polygonOf((r as Map)['polygon'])];
    var box = Rect.fromLTWH(0, 0, _metres ? 12 : 40, _metres ? 12 : 40);
    if (points.length > 1) {
      box = points
          .skip(1)
          .fold(Rect.fromPoints(points.first, points.first), (r, p) => r.expandToInclude(Rect.fromPoints(p, p)));
    }
    // room at the top for the north arrow, so that it does not lie on the plan
    final area = Rect.fromLTRB(0, _size.height > 220 ? 64 : 0, _size.width, _size.height);
    scale = min(area.width / max(box.width, 1), area.height / max(box.height, 1)) * .86;
    origin = area.center - box.center * scale;
  }

  void zoom(double factor) => setState(() {
    final centre = _size.center(Offset.zero);
    final at = toPlan(centre);
    scale = (scale * factor).clamp(1, 400);
    origin = centre - at * scale;
  });

  /// Index of the room under a plan point, the top one first.
  int? _roomAt(Offset p) {
    for (var i = plan.rooms.length - 1; i >= 0; i--) {
      if (inPolygon(p, polygonOf((plan.rooms[i] as Map)['polygon']))) return i;
    }
    return null;
  }

  Picked? _hit(Offset screen) {
    bool near(Offset p) => (toScreen(p) - screen).distance < 24;
    final door = plan.entrance;
    if (door != null && near(door)) return (kind: 'door', index: 0);
    for (var i = 0; i < plan.water.length; i++) {
      if (near(off((plan.water[i] as Map)['point']))) return (kind: 'water', index: i);
    }
    for (var i = 0; i < plan.trees.length; i++) {
      if (near(off((plan.trees[i] as Map)['point']))) return (kind: 'tree', index: i);
    }
    final room = _roomAt(toPlan(screen));
    return room == null ? null : (kind: 'room', index: room);
  }

  void _north(Offset screen) =>
      plan.update((d) => d['north_deg'] = bearing(_size.center(Offset.zero), screen).round() % 360);

  void _tap(Offset at) {
    final p = _snapped(toPlan(at));
    switch (widget.tool) {
      case PlanTool.select:
        widget.onPicked(_hit(at));
      case PlanTool.outline:
        final draft = widget.draft;
        if (draft.length >= 3 && (toScreen(draft.first) - at).distance < 24) {
          if (!plan.closeDraft()) return widget.onRefused(context.l.vastuOutlineCrosses);
          widget.onDraft(const []);
        } else if (draft.length >= maxCorners) {
          widget.onRefused(context.l.vastuMaxCorners);
        } else {
          widget.onDraft([...draft, p]);
        }
      case PlanTool.room:
        final half = Offset(_roomSize / 2, _roomSize / 2);
        final from = _snapped(toPlan(at) - half);
        _addRoom(Rect.fromPoints(from, from + half * 2));
      case PlanTool.door:
        final outline = plan.outline;
        final point = outline.length < 3 ? p : nearestOnOutline(toPlan(at), outline);
        plan.edit((d) => d['entrance'] = {'point': pt(point)});
      case PlanTool.water:
        if (plan.water.length >= maxWater) return widget.onRefused(context.l.vastuMaxWater);
        plan.edit((d) => (d['water'] as List).add({'point': pt(p)}));
      case PlanTool.tree:
        if (plan.trees.length >= maxTrees) return widget.onRefused(context.l.vastuMaxTrees);
        plan.edit((d) => (d['trees'] as List).add({'species': widget.species, 'point': pt(p)}));
      case PlanTool.north:
        plan.begin();
        _north(at);
        plan.commit();
    }
  }

  void _addRoom(Rect r) {
    if (plan.rooms.length >= maxRooms) return widget.onRefused(context.l.vastuMaxRooms);
    plan.edit(
      (d) => (d['rooms'] as List).add({
        'type': widget.roomType,
        'polygon': [pt(r.topLeft), pt(r.topRight), pt(r.bottomRight), pt(r.bottomLeft)],
      }),
    );
    widget.onPicked((kind: 'room', index: plan.rooms.length - 1));
  }

  void _start(ScaleStartDetails d) {
    _startScale = scale;
    _startOrigin = origin;
    _startFocal = d.localFocalPoint;
    _drag = 'pan';
    _rect = null;
    if (d.pointerCount > 1) return;
    if (widget.tool == PlanTool.room) {
      _drag = 'draw';
    } else if (widget.tool == PlanTool.north) {
      _drag = 'north';
      plan.begin();
    } else if (widget.tool == PlanTool.select) {
      final outline = plan.outline;
      final vertex = outline.indexWhere((v) => (toScreen(v) - _down).distance < 24);
      final picked = widget.picked;
      final hit = _hit(_down);
      if (picked?.kind == 'room' && picked!.index < plan.rooms.length) {
        final poly = polygonOf((plan.rooms[picked.index] as Map)['polygon']);
        final corner = poly.indexWhere((v) => (toScreen(v) - _down).distance < 24);
        if (corner >= 0 && poly.length == 4) {
          _drag = 'resize';
          _vertex = corner;
          _was = poly;
          plan.begin();
          return;
        }
      }
      if (vertex >= 0) {
        _drag = 'vertex';
        _vertex = vertex;
        _was = outline;
      } else if (hit != null) {
        widget.onPicked(hit);
        _drag = hit.kind;
        _vertex = hit.index;
        _was = hit.kind == 'room' ? polygonOf((plan.rooms[hit.index] as Map)['polygon']) : const [];
      }
      if (_drag != 'pan') plan.begin();
    }
  }

  void _update(ScaleUpdateDetails d) {
    final at = d.localFocalPoint;
    if (d.pointerCount > 1 || _drag == 'pan') {
      setState(() {
        final anchor = (_startFocal - _startOrigin) / _startScale;
        scale = (_startScale * d.scale).clamp(1, 400);
        origin = at - anchor * scale;
      });
      return;
    }
    switch (_drag) {
      case 'draw':
        setState(() => _rect = Rect.fromPoints(_snapped(toPlan(_down)), _snapped(toPlan(at))));
      case 'north':
        _north(at);
      case 'vertex':
        plan.update((data) => (data['outline'] as List)[_vertex] = pt(_snapped(toPlan(at))));
      case 'resize':
        final r = Rect.fromPoints(_was[(_vertex + 2) % 4], _snapped(toPlan(at)));
        plan.update(
          (data) => ((data['rooms'] as List)[widget.picked!.index] as Map)['polygon'] = [
            pt(r.topLeft),
            pt(r.topRight),
            pt(r.bottomRight),
            pt(r.bottomLeft),
          ],
        );
      case 'room':
        final move = _snapped((at - _down) / scale);
        plan.update(
          (data) => ((data['rooms'] as List)[_vertex] as Map)['polygon'] = [for (final c in _was) pt(c + move)],
        );
      case 'water' || 'tree':
        final key = _drag == 'tree' ? 'trees' : 'water';
        plan.update((data) => ((data[key] as List)[_vertex] as Map)['point'] = pt(_snapped(toPlan(at))));
      case 'door':
        final outline = plan.outline;
        final p = outline.length < 3 ? _snapped(toPlan(at)) : nearestOnOutline(toPlan(at), outline);
        plan.update((data) => data['entrance'] = {'point': pt(p)});
    }
  }

  void _end(ScaleEndDetails d) {
    final rect = _rect;
    // another finger came down: what was being drawn is dropped
    if (d.pointerCount == 0 && _drag == 'draw' && rect != null && rect.width > 0 && rect.height > 0) {
      _addRoom(rect);
    }
    if (_drag == 'vertex' && sidesCross(plan.outline)) {
      plan.update((d) => d['outline'] = [for (final p in _was) pt(p)]);
      widget.onRefused(context.l.vastuOutlineCrosses);
    }
    plan.commit();
    _drag = null;
    if (_rect != null) setState(() => _rect = null);
  }

  @override
  Widget build(BuildContext context) => LayoutBuilder(
    builder: (context, box) {
      final size = box.biggest;
      // a row of controls growing or shrinking must not move the drawing under the finger: fit only at first,
      // when the width changes (rotation) and when the unit changes
      final units = '${plan.data['units']}';
      final refit = scale <= 0 || size.width != _size.width || units != _units;
      _size = size;
      _units = units;
      if (refit) fit();
      final image = widget.backdrop;
      return ClipRect(
        child: Listener(
          onPointerDown: (e) => _down = e.localPosition,
          child: GestureDetector(
            behavior: HitTestBehavior.opaque,
            onTapUp: (d) => _tap(d.localPosition),
            onScaleStart: _start,
            onScaleUpdate: _update,
            onScaleEnd: _end,
            child: Stack(
              children: [
                if (image != null)
                  Positioned(
                    left: origin.dx,
                    top: origin.dy,
                    width: widget.backdropWidth * scale,
                    child: Opacity(
                      opacity: .55,
                      child: Image.memory(
                        image,
                        fit: BoxFit.fitWidth,
                        gaplessPlayback: true,
                        excludeFromSemantics: true,
                        errorBuilder: (_, _, _) => const SizedBox.shrink(),
                      ),
                    ),
                  ),
                Positioned.fill(
                  child: Semantics(
                    label: _describe(context),
                    child: CustomPaint(
                      key: const ValueKey('vastuCanvas'),
                      painter: _PlanPainter(this, context, draft: widget.draft, picked: widget.picked, rect: _rect),
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),
      );
    },
  );

  String _describe(BuildContext context) => context.l.vastuPlanSummary(
    '${plan.outline.length}',
    [for (final r in plan.rooms) vk(context, 'vastuRoom', (r as Map)['type'])].join(', '),
    '${plan.north.round()}',
  );
}

/// Lays a label out as wide as [width], or as its longest word where that is wider: a word is never broken in two.
void layoutLabel(TextPainter painter, double width) {
  painter.layout();
  painter.layout(maxWidth: max(max(width, 24), painter.minIntrinsicWidth.ceilToDouble()));
}

class _PlanPainter extends CustomPainter {
  _PlanPainter(this.view, this.host, {required this.draft, required this.picked, required this.rect})
    : scaler = MediaQuery.textScalerOf(host);

  final PlanCanvasState view;
  final BuildContext host;
  final TextScaler scaler;
  final List<Offset> draft;
  final Picked? picked;
  final Rect? rect;

  void _text(Canvas canvas, String text, Offset centre, Color color, {double width = 200, double size = 13}) {
    final painter = TextPainter(
      text: TextSpan(
        text: text,
        style: host.text.labelSmall!.copyWith(color: color, fontSize: size, height: 1.3),
      ),
      textAlign: TextAlign.center,
      textDirection: TextDirection.ltr,
      textScaler: scaler,
      maxLines: 2,
      ellipsis: '…',
    );
    layoutLabel(painter, width);
    painter.paint(canvas, centre - Offset(painter.width / 2, painter.height / 2));
  }

  @override
  void paint(Canvas canvas, Size size) {
    final t = host.tokens;
    final plan = view.plan;
    final line = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1;

    // the grid, thinned out when zoomed far out
    var step = view._metres ? 1.0 : 5.0;
    while (step * view.scale < 14) {
      step *= 2;
    }
    line.color = t.textMuted.withValues(alpha: .18);
    final from = view.toPlan(Offset.zero), to = view.toPlan(size.bottomRight(Offset.zero));
    for (var x = (from.dx / step).floor() * step; x <= to.dx; x += step) {
      final s = view.toScreen(Offset(x, 0)).dx;
      canvas.drawLine(Offset(s, 0), Offset(s, size.height), line);
    }
    for (var y = (from.dy / step).floor() * step; y <= to.dy; y += step) {
      final s = view.toScreen(Offset(0, y)).dy;
      canvas.drawLine(Offset(0, s), Offset(size.width, s), line);
    }

    Path path(List<Offset> points, {bool close = true}) =>
        Path()..addPolygon([for (final p in points) view.toScreen(p)], close);

    final outline = plan.outline;
    if (outline.length >= 2) {
      canvas.drawPath(
        path(outline),
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 3
          ..color = t.text,
      );
      for (final v in outline) {
        canvas.drawCircle(view.toScreen(v), 5, Paint()..color = t.text);
      }
    }

    for (var i = 0; i < plan.rooms.length; i++) {
      final room = plan.rooms[i] as Map;
      final poly = polygonOf(room['polygon']);
      if (poly.length < 3) continue;
      final selected = picked?.kind == 'room' && picked?.index == i;
      final color = selected ? t.primaryInk : t.teal;
      canvas.drawPath(path(poly), Paint()..color = color.withValues(alpha: .18));
      canvas.drawPath(
        path(poly),
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = selected ? 3 : 1.5
          ..color = color,
      );
      if (selected) {
        for (final v in poly) {
          canvas.drawRect(Rect.fromCircle(center: view.toScreen(v), radius: 6), Paint()..color = color);
        }
      }
      final bounds = path(poly).getBounds();
      _text(canvas, vk(host, 'vastuRoom', room['type']), bounds.center, t.text, width: bounds.width);
    }

    void marker(Offset p, IconData icon, Color color, bool selected, [String? label]) {
      final at = view.toScreen(p);
      canvas.drawCircle(at, selected ? 15 : 12, Paint()..color = color);
      final glyph = TextPainter(
        text: TextSpan(
          text: String.fromCharCode(icon.codePoint),
          style: TextStyle(fontFamily: icon.fontFamily, fontSize: 16, color: t.surface),
        ),
        textDirection: TextDirection.ltr,
      )..layout();
      glyph.paint(canvas, at - Offset(glyph.width / 2, glyph.height / 2));
      if (label != null) _text(canvas, label, at + const Offset(0, 24), t.text, width: 100, size: 12);
    }

    final door = plan.entrance;
    if (door != null) {
      marker(door, Icons.door_front_door_outlined, t.primaryInk, picked?.kind == 'door', host.l.vastuDoor);
    }
    for (var i = 0; i < plan.water.length; i++) {
      marker(
        off((plan.water[i] as Map)['point']),
        Icons.water_drop_outlined,
        t.teal,
        picked?.kind == 'water' && picked?.index == i,
      );
    }
    for (var i = 0; i < plan.trees.length; i++) {
      final tree = plan.trees[i] as Map;
      marker(
        off(tree['point']),
        Icons.park_outlined,
        t.strength,
        picked?.kind == 'tree' && picked?.index == i,
        vk(host, 'vastuTree', tree['species']),
      );
    }

    if (draft.isNotEmpty) {
      line
        ..color = t.primaryInk
        ..strokeWidth = 2;
      canvas.drawPath(path(draft, close: false), line);
      for (final v in draft) {
        canvas.drawCircle(view.toScreen(v), 6, Paint()..color = t.primaryInk);
      }
    }
    final r = rect;
    if (r != null) {
      canvas.drawRect(
        Rect.fromPoints(view.toScreen(r.topLeft), view.toScreen(r.bottomRight)),
        Paint()..color = t.primaryInk.withValues(alpha: .3),
      );
    }

    // the north arrow, turned clockwise from the plan's "up"
    final centre = Offset(size.width - 34, 34);
    canvas.drawCircle(centre, 28, Paint()..color = t.surface.withValues(alpha: .92));
    canvas.save();
    canvas.translate(centre.dx, centre.dy);
    canvas.rotate(plan.north * pi / 180);
    canvas.drawPath(
      Path()
        ..moveTo(0, -24)
        ..lineTo(7, -8)
        ..lineTo(-7, -8)
        ..close(),
      Paint()..color = t.primaryInk,
    );
    canvas.drawLine(
      const Offset(0, -8),
      const Offset(0, 1),
      Paint()
        ..strokeWidth = 2
        ..color = t.primaryInk,
    );
    canvas.restore();
    _text(canvas, host.l.vastuNorthShort, centre + const Offset(0, 13), t.text, width: 40, size: 12);
  }

  @override
  SemanticsBuilderCallback get semanticsBuilder =>
      (size) => [
        for (final room in view.plan.rooms.cast<Map>())
          if (polygonOf(room['polygon']).length >= 3)
            CustomPainterSemantics(
              rect: (Path()..addPolygon([for (final p in polygonOf(room['polygon'])) view.toScreen(p)], true))
                  .getBounds(),
              properties: SemanticsProperties(
                label: vk(host, 'vastuRoom', room['type']),
                textDirection: TextDirection.ltr,
              ),
            ),
      ];

  @override
  bool shouldRepaint(_PlanPainter old) => true;

  @override
  bool shouldRebuildSemantics(_PlanPainter old) => true;
}
