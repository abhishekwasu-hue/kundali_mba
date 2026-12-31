import 'package:material_ui/material_ui.dart';

import '../names.dart';
import '../widgets/common.dart';
import 'charts.dart';

/// Chart of a detailed report document in the three styles, with the same marks as the PDF: (R)(C) in letters,
/// exalted and debilitated as arrows.
const chartStyles = ['north', 'south', 'east'];

/// Exaltation sign of each planet (BPHS ch. 3; nodes ch. 47); debilitation is the seventh from it.
const _exaltation = {
  'sun': 0,
  'moon': 1,
  'mars': 9,
  'mercury': 5,
  'jupiter': 3,
  'venus': 11,
  'saturn': 6,
  'rahu': 1,
  'ketu': 7,
};

String markedLabel(Map<String, dynamic> p, int sign, String lang, String retro, String combust) {
  final id = p['id'] as String;
  final arrow = p['exalted'] == true ? '↑' : (sign == (_exaltation[id]! + 6) % 12 ? '↓' : '');
  return '${planetAbbr(id, lang)}${p['retrograde'] == true ? '($retro)' : ''}'
      '${p['combust'] == true ? '($combust)' : ''}$arrow';
}

// Centres in a unit square, Aries first, anticlockwise from the top; the corner squares are cut in two.
const _east = [
  Offset(.50, .17),
  Offset(.22, .09),
  Offset(.10, .23),
  Offset(.17, .50),
  Offset(.10, .77),
  Offset(.22, .90),
  Offset(.50, .83),
  Offset(.77, .90),
  Offset(.90, .77),
  Offset(.83, .50),
  Offset(.90, .23),
  Offset(.77, .10),
];

/// Where the sign's cell is, as a fraction of the square.
Offset cellCentre(String style, int sign, int? lagna) {
  if (style == 'north' && lagna != null) return northCentres[(sign - lagna) % 12];
  if (style == 'east') return _east[sign];
  return Offset((southCells[sign].$1 + .5) / 4, (southCells[sign].$2 + .53) / 4);
}

String bandOf(List<int> points, int value) {
  final bav = points.reduce((a, b) => a > b ? a : b) <= 8;
  return value >= (bav ? 5 : 30)
      ? 'good'
      : value >= (bav ? 4 : 25)
      ? 'mid'
      : 'low';
}

class _DocPainter extends CustomPainter {
  _DocPainter(this.data, this.style, this.points, this.labels, this.lang, this.lagnaMark, this.ink, this.muted);

  final Map<String, dynamic> data;
  final String style, lang, lagnaMark;
  final List<int>? points;
  final List<List<String>> labels;
  final Color ink, muted;

  void _write(Canvas canvas, String value, Offset centre, double size, Color color) {
    final painter = TextPainter(
      text: TextSpan(
        text: value,
        style: TextStyle(
          fontSize: size,
          color: color,
          height: 1.15,
          fontWeight: FontWeight.w700,
          fontFamily: lang == 'en' ? 'Inter' : 'Mukta',
          fontFamilyFallback: const ['Inter'],
        ),
      ),
      textAlign: TextAlign.center,
      textDirection: TextDirection.ltr,
    )..layout();
    painter.paint(canvas, centre - Offset(painter.width / 2, painter.height / 2));
  }

  @override
  void paint(Canvas canvas, Size size) {
    final w = size.width;
    final stroke = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.2
      ..color = ink;
    void line(double x1, double y1, double x2, double y2) =>
        canvas.drawLine(Offset(x1 * w, y1 * w), Offset(x2 * w, y2 * w), stroke);
    canvas.drawRect(Offset.zero & size, stroke);
    final lagna = data['lagna_sign'] as int?;
    final drawn = style == 'north' && lagna == null ? 'south' : style;
    if (drawn == 'north') {
      for (final (a, b, c, d) in [(0.0, 0.0, 1.0, 1.0), (1.0, 0.0, 0.0, 1.0), (.5, 0.0, 1.0, .5)]) {
        line(a, b, c, d);
      }
      line(1, .5, .5, 1);
      line(.5, 1, 0, .5);
      line(0, .5, .5, 0);
    } else if (drawn == 'east') {
      for (final t in [1 / 3, 2 / 3]) {
        line(t, 0, t, 1);
        line(0, t, 1, t);
      }
      line(0, 0, 1 / 3, 1 / 3);
      line(1, 0, 2 / 3, 1 / 3);
      line(0, 1, 1 / 3, 2 / 3);
      line(1, 1, 2 / 3, 2 / 3);
    } else {
      line(.25, 0, .25, 1);
      line(.75, 0, .75, 1);
      line(0, .25, 1, .25);
      line(0, .75, 1, .75);
      line(.5, 0, .5, .25);
      line(.5, .75, .5, 1);
      line(0, .5, .25, .5);
      line(.75, .5, 1, .5);
    }
    for (var sign = 0; sign < 12; sign++) {
      final centre = cellCentre(drawn, sign, lagna) * w;
      var number = digits(sign + 1, lang);
      if (drawn != 'north' && sign == lagna) number = '$number $lagnaMark';
      final values = points;
      if (values != null) {
        final value = values[(sign - (lagna ?? 0)) % 12];
        final band = bandOf(values, value);
        final at = centre + Offset(0, w * .02);
        final fill = band == 'good'
            ? const Color(0xFFDDF0DE)
            : band == 'mid'
            ? const Color(0xFFFCEFC7)
            : const Color(0xFFFBE0D6);
        canvas.drawCircle(at, w * .045, Paint()..color = fill);
        canvas.drawCircle(at, w * .045, stroke);
        // a second ring marks the strong band without colour, no ring at all the weak one
        if (band == 'good') canvas.drawCircle(at, w * .058, stroke);
        _write(canvas, digits(value, lang), at, w * .045, const Color(0xFF1D2040));
        _write(canvas, number, centre - Offset(0, w * .055), w * .03, muted);
        continue;
      }
      final here = labels[sign];
      final font = w * (here.length <= 3 ? .046 : .036);
      final narrow = drawn == 'east' || (drawn == 'north' && (centre.dx < .15 * w || centre.dx > .85 * w));
      final rows = <String>[];
      for (final label in here) {
        if (rows.isNotEmpty && rows.last.length + 1 + label.length <= (narrow ? 5 : 9)) {
          rows.last = '${rows.last} $label';
        } else {
          rows.add(label);
        }
      }
      _write(canvas, [number, ...rows].join('\n'), centre, font, ink);
    }
  }

  @override
  bool shouldRepaint(_DocPainter old) => old.data != data || old.style != style || old.lang != lang || old.ink != ink;
}

class DocChart extends StatelessWidget {
  const DocChart({super.key, required this.block, required this.style, required this.lang});

  /// A "chart" block of the document.
  final Map<String, dynamic> block;
  final String style, lang;

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final data = block['chart'] as Map<String, dynamic>;
    final points = (block['points'] as List?)?.cast<int>();
    final cells = data['planets_by_sign'] as List;
    final labels = [
      for (var sign = 0; sign < 12; sign++)
        [
          for (final p in (cells[sign] as List).cast<Map<String, dynamic>>())
            markedLabel(p, sign, lang, l.markRetro, l.markCombust),
        ],
    ];
    final lagna = data['lagna_sign'] as int? ?? 0;
    final spoken = [
      for (var sign = 0; sign < 12; sign++)
        if (points != null)
          '${signName(sign, lang)}: ${digits(points[(sign - lagna) % 12], lang)} ${l.points}'
        else if (labels[sign].isNotEmpty)
          '${signName(sign, lang)}: ${labels[sign].join(', ')}',
    ].join('. ');
    final title = '${block['title']}';
    return Column(
      children: [
        Text(title, style: context.text.titleSmall),
        const SizedBox(height: 4),
        ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 440),
          child: AspectRatio(
            aspectRatio: 1,
            child: Semantics(
              label: '$title. $spoken',
              child: InteractiveViewer(
                maxScale: 4,
                panEnabled: false,
                child: CustomPaint(
                  size: Size.infinite,
                  painter: _DocPainter(
                    data,
                    style,
                    points,
                    labels,
                    lang,
                    l.dpLagnaShort,
                    context.tokens.text,
                    context.tokens.textMuted,
                  ),
                ),
              ),
            ),
          ),
        ),
        if (block['mark'] != null && block['mark'] != '*') Text('* ${block['mark']}', style: context.text.bodySmall),
      ],
    );
  }
}

/// (symbol, meaning) of every abbreviation and mark, shown under the charts.
class ChartKey extends StatelessWidget {
  const ChartKey({super.key, required this.lang});

  final String lang;

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    return Wrap(
      spacing: 12,
      children: [
        for (final id in _exaltation.keys)
          Text('${planetAbbr(id, lang)} ${planetName(id, lang)}', style: context.text.bodySmall),
        for (final mark in [
          '(${l.markRetro}) ${l.dpRetro}',
          '(${l.markCombust}) ${l.dpCombust}',
          '↑ ${l.dpExalted}',
          '↓ ${l.dpDebilitated}',
        ])
          Text(mark, style: context.text.bodySmall),
      ],
    );
  }
}
