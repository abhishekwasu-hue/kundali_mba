import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../pages.dart';
import 'entry.dart';

/// Names of panchang items, from the labels the API sends with the data.
class _Names {
  _Names(Map<String, dynamic> reply) : _all = (reply['labels'] as Map)['labels'] as Map;

  final Map _all;

  String call(String group, Object key) => '${(_all[group] as Map?)?['$key'] ?? key}';
}

/// HH:mm of an ISO time, with the date when it falls on another day.
String _time(String iso, String day, String lang) {
  final clock = digits(iso.substring(11, 16), lang);
  if (iso.startsWith(day)) return clock;
  final date = DateTime.parse(iso.substring(0, 10));
  return '$clock (${digits(date.day, lang)} ${term('months', date.month, lang)})';
}

/// The full panchang of one day.
class PanchangDay extends ConsumerStatefulWidget {
  const PanchangDay({super.key});

  @override
  ConsumerState<PanchangDay> createState() => _DayState();
}

class _DayState extends ConsumerState<PanchangDay> {
  DateTime _day = DateTime.now();

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final place = panchangPlace(ref.watch(prefsProvider).getString('panchangPlace'));
    final day = isoDay(_day);
    return Panel(
      title: l.panchang,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Pager(
            label: '${formatDate(day, lang)} · ${place['name']}',
            step: (n) => setState(() => _day = DateTime(_day.year, _day.month, _day.day + n)),
          ),
          Loader<Map<String, dynamic>>(
            id: '$day$lang${place['latitude']},${place['longitude']}',
            load: () =>
                ref.read(apiProvider).read('/panchang', query: {...placeQuery(place), 'date': day, 'lang': lang}),
            builder: (context, reply) => _body(context, reply, day, lang),
          ),
        ],
      ),
    );
  }

  Widget _body(BuildContext context, Map<String, dynamic> reply, String day, String lang) {
    final l = context.l;
    final p = reply['panchang'] as Map<String, dynamic>;
    final names = _Names(reply);
    String at(Object? iso) => iso == null ? '—' : _time('$iso', day, lang);
    Widget row(String label, String value) => Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SizedBox(width: 112, child: Text(label, style: context.text.titleSmall)),
          const SizedBox(width: 8),
          Expanded(child: Text(value)),
        ],
      ),
    );
    String series(String group, String key) =>
        [for (final e in (p[key] as List).cast<Map>()) '${names(group, e['id'])} · ${l.upto(at(e['ends']))}']
            .join('\n');
    String span(Object? w) => w == null ? '—' : '${at((w as Map)['start'])} – ${at(w['end'])}';
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        row(names('vara', p['vara']), '${l.moonSign}: ${names('moon_sign', p['moon_sign'])}'),
        row(l.tithi, series('tithi', 'tithi')),
        row(l.nakshatra, series('nakshatra', 'nakshatra')),
        row(l.yogaName, series('yoga', 'yoga')),
        row(l.karana, series('karana', 'karana')),
        row(l.sunrise, at(p['sunrise'])),
        row(l.sunset, at(p['sunset'])),
        row(l.moonrise, at(p['moonrise'])),
        row(l.moonset, at(p['moonset'])),
        const SizedBox(height: 12),
        Text(l.dayTimings, style: context.text.titleMedium),
        for (final key in ['rahu_kalam', 'yamaganda', 'gulika']) row(names('timing', key), span(p[key])),
        if ((p['abhijit'] as Map?)?['usable'] == true) row(names('timing', 'abhijit'), span(p['abhijit'])),
        ExpansionTile(
          tilePadding: EdgeInsets.zero,
          title: Text(l.choghadiya, style: context.text.titleMedium),
          children: [
            for (final c in (p['choghadiya'] as List).cast<Map>())
              row(names('choghadiya', c['id']), '${span(c)}\n${names('quality', c['quality'])}'),
          ],
        ),
      ],
    );
  }
}

class PanchangLinks extends ConsumerWidget {
  const PanchangLinks({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final tiles = [
      if (ref.watch(flagProvider('panchang'))) (Icons.calendar_month_outlined, l.monthView, '/panchang/month'),
      if (ref.watch(flagProvider('calendar'))) (Icons.celebration_outlined, l.festivals, '/festivals'),
    ];
    return tiles.isEmpty ? const SizedBox.shrink() : TileGrid(tiles: tiles);
  }
}

class PanchangMonthScreen extends ConsumerStatefulWidget {
  const PanchangMonthScreen({super.key});

  @override
  ConsumerState<PanchangMonthScreen> createState() => _MonthState();
}

class _MonthState extends ConsumerState<PanchangMonthScreen> {
  DateTime _month = DateTime(DateTime.now().year, DateTime.now().month);

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final place = panchangPlace(ref.watch(prefsProvider).getString('panchangPlace'));
    return Shell(
      title: l.monthView,
      child: PageBody(
        children: [
          Pager(
            label: '${term('months', _month.month, lang)} ${digits(_month.year, lang)} · ${place['name']}',
            step: (n) => setState(() => _month = DateTime(_month.year, _month.month + n)),
          ),
          Loader<Map<String, dynamic>>(
            id: '$_month$lang${place['latitude']},${place['longitude']}',
            load: () => ref
                .read(apiProvider)
                .read(
                  '/panchang/month',
                  query: {...placeQuery(place), 'year': '${_month.year}', 'month': '${_month.month}', 'lang': lang},
                ),
            builder: (context, reply) {
              final names = _Names(reply);
              final days = (reply['days'] as List).cast<Map<String, dynamic>>();
              final wide = MediaQuery.sizeOf(context).width >= 800;
              Widget cell(Map<String, dynamic> d) {
                final number = digits(DateTime.parse('${d['date']}').day, lang);
                final tithi = names('tithi', ((d['tithi'] as List).first as Map)['id']);
                final star = names('nakshatra', ((d['nakshatra'] as List).first as Map)['id']);
                if (!wide) {
                  return Card(
                    child: ListTile(
                      leading: Text(number, style: context.text.titleLarge),
                      title: Text(tithi),
                      subtitle: Text('${names('vara', d['vara'])} · $star'),
                    ),
                  );
                }
                return Card(
                  child: Padding(
                    padding: const EdgeInsets.all(8),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(number, style: context.text.titleMedium),
                        Text(tithi, style: context.text.bodySmall),
                        Text(star, style: context.text.bodySmall),
                      ],
                    ),
                  ),
                );
              }

              if (!wide) {
                return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: days.map(cell).toList());
              }
              // Monday first; the API sends the days in order
              final blanks = DateTime.parse('${days.first['date']}').weekday - 1;
              final slots = <Widget>[...List.filled(blanks, const SizedBox.shrink()), ...days.map(cell)];
              while (slots.length % 7 != 0) {
                slots.add(const SizedBox.shrink());
              }
              return Column(
                children: [
                  Row(
                    children: [
                      for (final v in ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'])
                        Expanded(child: Text(names('vara', v), textAlign: TextAlign.center)),
                    ],
                  ),
                  for (var i = 0; i < slots.length; i += 7)
                    IntrinsicHeight(
                      child: Row(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [for (final s in slots.sublist(i, i + 7)) Expanded(child: s)],
                      ),
                    ),
                ],
              );
            },
          ),
          TextButton(onPressed: () => context.go('/panchang'), child: Text(l.panchang)),
        ],
      ),
    );
  }
}

class FestivalsScreen extends ConsumerStatefulWidget {
  const FestivalsScreen({super.key});

  @override
  ConsumerState<FestivalsScreen> createState() => _FestivalsState();
}

class _FestivalsState extends ConsumerState<FestivalsScreen> {
  int _year = DateTime.now().year;
  String? _tradition;

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final tradition = _tradition ?? (lang == 'hi' ? 'hi' : 'mr');
    final place = panchangPlace(ref.watch(prefsProvider).getString('panchangPlace'));
    return Shell(
      title: l.festivals,
      child: PageBody(
        maxWidth: 700,
        children: [
          SegmentedButton<String>(
            showSelectedIcon: false,
            segments: [
              ButtonSegment(
                value: 'mr',
                label: Text(l.traditionMr, textAlign: TextAlign.center),
              ),
              ButtonSegment(
                value: 'hi',
                label: Text(l.traditionHi, textAlign: TextAlign.center),
              ),
            ],
            selected: {tradition},
            onSelectionChanged: (v) => setState(() => _tradition = v.first),
          ),
          Pager(label: digits(_year, lang), step: (n) => setState(() => _year += n)),
          Loader<Map<String, dynamic>>(
            id: '$_year$tradition$lang${place['latitude']},${place['longitude']}',
            load: () => ref
                .read(apiProvider)
                .read(
                  '/festivals',
                  query: {...placeQuery(place), 'year': '$_year', 'tradition': tradition, 'lang': lang},
                ),
            builder: (context, reply) => DocView(doc: reply['text'] as Map<String, dynamic>),
          ),
        ],
      ),
    );
  }
}
