import 'package:material_ui/material_ui.dart';

import '../names.dart';
import '../widgets/common.dart';

/// Centres of houses 1..12 of the North Indian chart in a unit square, anticlockwise from the top.
const northCentres = [
  Offset(.5, .24),
  Offset(.25, .10),
  Offset(.10, .25),
  Offset(.24, .5),
  Offset(.10, .75),
  Offset(.25, .90),
  Offset(.5, .76),
  Offset(.75, .90),
  Offset(.90, .75),
  Offset(.76, .5),
  Offset(.90, .25),
  Offset(.75, .10),
];

/// Column and row of each sign (Aries first) in the fixed South Indian grid.
const southCells = [(1, 0), (2, 0), (3, 0), (3, 1), (3, 2), (3, 3), (2, 3), (1, 3), (0, 3), (0, 2), (0, 1), (0, 0)];

class PlanetMark {
  const PlanetMark(this.id, this.label, this.centre);

  final String id, label;
  final Offset centre;
}

String planetLabel(Map<String, dynamic> p, String lang, String retro, String combust, String exalted) {
  final marks =
      '${p['retrograde'] == true ? retro : ''}${p['combust'] == true ? combust : ''}'
      '${p['exalted'] == true ? exalted : ''}';
  final abbr = planetAbbr(p['id'] as String, lang);
  return marks.isEmpty ? abbr : '$abbr($marks)';
}

/// The side houses of the North Indian chart are narrow: their planets go one under another, not two in a row.
bool _narrow(Offset centre, bool fixedSigns) => !fixedSigns && (centre.dx < .15 || centre.dx > .85);

/// Where each planet label goes, shared by painting and tapping.
List<PlanetMark> layoutPlanets(
  Map<String, dynamic> data,
  Size size,
  String lang,
  bool south,
  String Function(Map<String, dynamic>) label,
) {
  final bySign = data['planets_by_sign'] as List;
  // null without a birth time: the signs keep fixed places and no house is claimed
  final lagna = data['lagna_sign'] as int?;
  final out = <PlanetMark>[];
  for (var sign = 0; sign < 12; sign++) {
    final planets = (bySign[sign] as List).cast<Map<String, dynamic>>();
    if (planets.isEmpty) continue;
    final centre = south || lagna == null
        ? Offset((southCells[sign].$1 + .5) / 4, (southCells[sign].$2 + .52) / 4)
        : northCentres[(sign - lagna) % 12];
    final single = _narrow(centre, south || lagna == null);
    final perRow = single ? 1 : 2;
    final rows = (planets.length + perRow - 1) ~/ perRow;
    for (var i = 0; i < planets.length; i++) {
      final alone = single || (i == planets.length - 1 && i.isEven);
      final dx = alone ? 0.0 : (i.isEven ? -.052 : .052);
      final dy = (i ~/ perRow - (rows - 1) / 2) * .06 + .015;
      out.add(
        PlanetMark(
          planets[i]['id'] as String,
          label(planets[i]),
          Offset((centre.dx + dx) * size.width, (centre.dy + dy) * size.height),
        ),
      );
    }
  }
  return out;
}

void _write(Canvas canvas, String value, Offset centre, TextStyle style) {
  final painter = TextPainter(
    text: TextSpan(text: value, style: style),
    textDirection: TextDirection.ltr,
  )..layout();
  painter.paint(canvas, centre - Offset(painter.width / 2, painter.height / 2));
}

class _ChartPainter extends CustomPainter {
  _ChartPainter({
    required this.data,
    required this.lang,
    required this.south,
    required this.label,
    required this.line,
    required this.ink,
    required this.muted,
    required this.family,
    this.points,
  });

  final Map<String, dynamic> data;
  final String lang, family;
  final bool south;
  final String Function(Map<String, dynamic>) label;
  final Color line, ink, muted;

  /// SAV points by house; drawn as circles instead of planets.
  final List<dynamic>? points;

  @override
  void paint(Canvas canvas, Size size) {
    final w = size.width, h = size.height;
    final stroke = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.5
      ..color = line;
    final lagna = data['lagna_sign'] as int?;
    // house numbers stay readable on a small phone
    final small = TextStyle(fontSize: (w * .034).clamp(11.5, double.infinity), color: muted, fontFamily: family);
    final big = TextStyle(fontSize: w * .042, color: ink, fontFamily: family, fontWeight: FontWeight.w700);
    canvas.drawRect(Offset.zero & size, stroke);
    if (south || lagna == null) {
      for (var sign = 0; sign < 12; sign++) {
        final (col, row) = southCells[sign];
        final cell = Rect.fromLTWH(col * w / 4, row * h / 4, w / 4, h / 4);
        canvas.drawRect(cell, stroke);
        _write(canvas, signName(sign, lang), cell.topCenter + Offset(0, h * .025), small);
        if (sign == lagna) {
          canvas.drawLine(cell.topLeft, cell.topLeft + Offset(w / 16, h / 16), stroke..strokeWidth = 3);
        }
        stroke.strokeWidth = 1.5;
      }
    } else {
      canvas.drawLine(Offset.zero, Offset(w, h), stroke);
      canvas.drawLine(Offset(w, 0), Offset(0, h), stroke);
      canvas.drawPath(
        Path()
          ..moveTo(w / 2, 0)
          ..lineTo(w, h / 2)
          ..lineTo(w / 2, h)
          ..lineTo(0, h / 2)
          ..close(),
        stroke,
      );
      for (var house = 0; house < 12; house++) {
        final c = Offset(northCentres[house].dx * w, northCentres[house].dy * h);
        final number = digits((lagna + house) % 12 + 1, lang);
        if (points != null) {
          final value = points![house] as int;
          final fill = value >= 30
              ? const Color(0xFF7BC67E)
              : value >= 25
              ? const Color(0xFFF0C15C)
              : const Color(0xFFD5D7E0);
          canvas.drawCircle(c + Offset(0, h * .012), w * .048, Paint()..color = fill);
          _write(canvas, digits(value, lang), c + Offset(0, h * .012), big.copyWith(color: const Color(0xFF1D1300)));
          _write(canvas, number, c - Offset(0, h * .058), small);
        } else {
          final count = ((data['planets_by_sign'] as List)[(lagna + house) % 12] as List).length;
          final rows = _narrow(northCentres[house], false) ? count : (count + 1) ~/ 2;
          _write(canvas, number, c - Offset(0, h * (.03 * rows + .01)), small);
        }
      }
    }
    if (points == null) {
      for (final mark in layoutPlanets(data, size, lang, south, label)) {
        _write(canvas, mark.label, mark.centre, big);
      }
    }
  }

  @override
  bool shouldRepaint(_ChartPainter old) =>
      old.data != data || old.lang != lang || old.south != south || old.line != line;
}

/// A kundli chart: pinch to zoom, tap a planet for its meaning, read aloud house by house.
class KundliChart extends StatelessWidget {
  const KundliChart({super.key, required this.data, required this.lang, this.south = false, this.points, this.title});

  final Map<String, dynamic> data;
  final String lang;
  final bool south;
  final List<dynamic>? points;
  final String? title;

  String _planetsIn(int sign, BuildContext context) {
    final names = ((data['planets_by_sign'] as List)[sign] as List).map(
      (p) => planetName((p as Map)['id'] as String, lang),
    );
    return names.isEmpty ? context.l.noPlanets : names.join(', ');
  }

  String _describe(BuildContext context) {
    final lagna = data['lagna_sign'] as int?;
    if (lagna == null) {
      return [for (var sign = 0; sign < 12; sign++) '${signName(sign, lang)}: ${_planetsIn(sign, context)}'].join('. ');
    }
    return [
      for (var house = 0; house < 12; house++)
        points != null
            ? '${digits(house + 1, lang)}: ${signName((lagna + house) % 12, lang)}, '
                  '${digits(points![house] as int, lang)} ${context.l.points}'
            : context.l.chartDescription(
                digits(house + 1, lang),
                signName((lagna + house) % 12, lang),
                _planetsIn((lagna + house) % 12, context),
              ),
    ].join('. ');
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    String label(Map<String, dynamic> p) => planetLabel(p, lang, l.markRetro, l.markCombust, l.markExalted);
    return Column(
      children: [
        if (title != null) Text(title!, style: context.text.titleSmall),
        const SizedBox(height: 8),
        ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 440),
          child: AspectRatio(
            aspectRatio: 1,
            child: LayoutBuilder(
              builder: (context, box) {
                final size = box.biggest;
                return Semantics(
                  label: _describe(context),
                  child: InteractiveViewer(
                    maxScale: 4,
                    panEnabled: false,
                    child: GestureDetector(
                      onTapUp: (tap) {
                        if (points != null) return;
                        final marks = layoutPlanets(data, size, lang, south, label)
                          ..sort(
                            (a, b) => (a.centre - tap.localPosition).distance.compareTo(
                              (b.centre - tap.localPosition).distance,
                            ),
                          );
                        if (marks.isNotEmpty && (marks.first.centre - tap.localPosition).distance <= 28) {
                          showPlanet(context, marks.first.id, lang);
                        }
                      },
                      child: CustomPaint(
                        size: size,
                        painter: _ChartPainter(
                          data: data,
                          lang: lang,
                          south: south,
                          label: label,
                          points: points,
                          line: context.tokens.primary,
                          ink: context.tokens.text,
                          muted: context.tokens.textMuted,
                          family: lang == 'en' ? 'Inter' : 'Mukta',
                        ),
                      ),
                    ),
                  ),
                );
              },
            ),
          ),
        ),
      ],
    );
  }
}

void showPlanet(BuildContext context, String id, String lang) {
  final l = context.l;
  final about = switch (id) {
    'sun' => l.about_sun,
    'moon' => l.about_moon,
    'mars' => l.about_mars,
    'mercury' => l.about_mercury,
    'jupiter' => l.about_jupiter,
    'venus' => l.about_venus,
    'saturn' => l.about_saturn,
    'rahu' => l.about_rahu,
    _ => l.about_ketu,
  };
  showModalBottomSheet<void>(
    context: context,
    showDragHandle: true,
    builder: (sheet) => SafeArea(
      child: Padding(
        padding: const EdgeInsets.fromLTRB(24, 0, 24, 24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text(planetName(id, lang), style: context.text.titleLarge),
            const SizedBox(height: 8),
            Text(about),
            const SizedBox(height: 12),
            TextButton(onPressed: () => Navigator.pop(sheet), child: Text(l.close)),
          ],
        ),
      ),
    ),
  );
}

/// Bars with the value written beside them, so colour is never the only signal.
class Bar extends StatelessWidget {
  const Bar({super.key, required this.label, required this.fraction, required this.value, required this.color});

  final String label, value;
  final double fraction;
  final Color color;

  @override
  Widget build(BuildContext context) => MergeSemantics(
    child: Padding(
      padding: const EdgeInsets.symmetric(vertical: 3),
      child: Row(
        children: [
          SizedBox(width: 90, child: Text(label)),
          Expanded(
            child: ClipRRect(
              borderRadius: BorderRadius.circular(4),
              child: LinearProgressIndicator(
                value: fraction.clamp(0, 1),
                minHeight: 14,
                color: color,
                backgroundColor: context.tokens.textMuted.withValues(alpha: .18),
              ),
            ),
          ),
          SizedBox(width: 56, child: Text(value, textAlign: TextAlign.end)),
        ],
      ),
    ),
  );
}
