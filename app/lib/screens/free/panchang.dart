import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../pages.dart';
import '../place_field.dart';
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
  const PanchangDay({super.key, this.chosen, this.initial, this.onPlace});

  /// The day shown first; today unless said otherwise.
  final DateTime? initial;

  /// Takes the person to where the place is changed.
  final VoidCallback? onPlace;

  /// The stored place, passed by the screen that can change it.
  final String? chosen;

  @override
  ConsumerState<PanchangDay> createState() => _DayState();
}

class _DayState extends ConsumerState<PanchangDay> {
  late DateTime _day = widget.initial ?? DateTime.now();

  Future<void> _pick() async {
    final picked = await showDatePicker(
      context: context,
      initialDate: _day,
      firstDate: DateTime(1900),
      lastDate: DateTime(2100, 12, 31),
    );
    if (picked != null && mounted) setState(() => _day = picked);
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final place = panchangPlace(widget.chosen ?? ref.watch(prefsProvider).getString('panchangPlace'));
    final day = isoDay(_day);
    final name = placeName(ref, place, lang);
    return Panel(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Pager(
            label: '${formatDate(day, lang)} · $name',
            step: (n) => setState(() => _day = DateTime(_day.year, _day.month, _day.day + n)),
            onLabel: _pick,
          ),
          Wrap(
            alignment: WrapAlignment.center,
            spacing: 8,
            children: [
              if (day != isoDay(DateTime.now()))
                ActionChip(
                  avatar: const Icon(Icons.today, size: 18),
                  label: Text(l.today),
                  onPressed: () => setState(() => _day = DateTime.now()),
                ),
              if (widget.onPlace != null)
                ActionChip(
                  avatar: const Icon(Icons.place_outlined, size: 18),
                  label: Text(l.changePlace),
                  onPressed: widget.onPlace,
                ),
            ],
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
    // on a narrow phone, or with larger text, the label goes above its value
    final stacked = MediaQuery.sizeOf(context).width / MediaQuery.textScalerOf(context).scale(1) < 360;
    Widget row(String label, String value) => Padding(
      padding: EdgeInsets.symmetric(vertical: stacked ? 6 : 4),
      child: stacked
          ? Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(label, style: context.text.titleSmall),
                Text(value),
              ],
            )
          : Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                SizedBox(
                  width: MediaQuery.textScalerOf(context).scale(112),
                  child: Text(label, style: context.text.titleSmall),
                ),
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

  /// The full panchang of the tapped day.
  void _openDay(String date) => showModalBottomSheet<void>(
    context: context,
    isScrollControlled: true,
    showDragHandle: true,
    useSafeArea: true,
    builder: (_) => SingleChildScrollView(
      padding: const EdgeInsets.fromLTRB(12, 0, 12, 16),
      child: PanchangDay(initial: DateTime.parse(date)),
    ),
  );

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final place = panchangPlace(ref.watch(prefsProvider).getString('panchangPlace'));
    final name = placeName(ref, place, lang);
    return Shell(
      title: l.monthView,
      child: PageBody(
        children: [
          Pager(
            label: '${term('months', _month.month, lang)} ${digits(_month.year, lang)} · $name',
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
                final today = d['date'] == isoDay(DateTime.now());
                // today: a border, the word, and it is brought into view
                Widget marked(Widget card) => !today
                    ? card
                    : _Today(
                        key: const ValueKey('today'),
                        scroll: !wide,
                        child: Semantics(label: l.today, container: true, child: card),
                      );
                final shape = today
                    ? RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(16),
                        side: BorderSide(color: context.tokens.primaryInk, width: 2.5),
                      )
                    : null;
                if (!wide) {
                  return marked(
                    Card(
                      shape: shape,
                      clipBehavior: Clip.antiAlias,
                      child: ListTile(
                        onTap: () => _openDay('${d['date']}'),
                        leading: Text(number, style: context.text.titleLarge),
                        title: Text(tithi),
                        subtitle: Text('${names('vara', d['vara'])} · $star'),
                        trailing: today
                            ? Text(l.today, style: context.text.titleSmall)
                            : const Icon(Icons.chevron_right),
                      ),
                    ),
                  );
                }
                return marked(
                  Card(
                    shape: shape,
                    clipBehavior: Clip.antiAlias,
                    child: InkWell(
                      onTap: () => _openDay('${d['date']}'),
                      child: Padding(
                        padding: const EdgeInsets.all(8),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(today ? '$number · ${l.today}' : number, style: context.text.titleMedium),
                            Text(tithi, style: context.text.bodySmall),
                            Text(star, style: context.text.bodySmall),
                          ],
                        ),
                      ),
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
          Choices<String>(
            options: {'mr': l.traditionMr, 'hi': l.traditionHi},
            selected: tradition,
            onSelected: (v) => setState(() => _tradition = v),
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
            builder: (context, reply) => _Festivals(
              key: ValueKey('$_year$tradition'),
              reply: reply,
              lang: lang,
              onNextYear: () => setState(() => _year += 1),
            ),
          ),
        ],
      ),
    );
  }
}

/// The year as a list by month with a date column: the next festival first, and the current month brought into view.
class _Festivals extends StatelessWidget {
  const _Festivals({super.key, required this.reply, required this.lang, required this.onNextYear});

  final Map<String, dynamic> reply;
  final String lang;
  final VoidCallback onNextYear;

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final doc = reply['text'] as Map<String, dynamic>;
    final dates = ((reply['calendar'] as Map?)?['festivals'] as List?)?.cast<Map>();
    final sections = (doc['sections'] as List).cast<Map<String, dynamic>>();
    if (dates == null) return DocView(doc: doc);
    final now = DateTime.now(), today = isoDay(now);
    // a month's lines are "date: name", in the order of the calendar
    final months = <(String, int, List<(String, String)>)>[];
    for (final s in sections) {
      final month = int.tryParse('${s['id']}'.replaceFirst('month_', ''));
      if (month == null) return DocView(doc: doc);
      final of = [
        for (final f in dates)
          if (DateTime.parse('${f['date']}').month == month) '${f['date']}',
      ];
      final items = (s['items'] as List).cast<String>();
      if (of.length != items.length) return DocView(doc: doc);
      months.add((
        '${s['heading']}',
        month,
        [for (final (i, line) in items.indexed) (of[i], line.substring(line.indexOf(': ') + 2))],
      ));
    }
    final next = [for (final m in months) ...m.$3].where((f) => f.$1.compareTo(today) >= 0).firstOrNull;
    final current = int.parse('${(reply['calendar'] as Map)['year']}') == now.year;
    Widget row((String, String) f) {
      final date = DateTime.parse(f.$1);
      final isNext = current && f == next;
      return Container(
        padding: const EdgeInsets.symmetric(vertical: 6, horizontal: 6),
        decoration: isNext
            ? BoxDecoration(
                color: Theme.of(context).colorScheme.primaryContainer,
                borderRadius: BorderRadius.circular(12),
              )
            : null,
        child: MergeSemantics(
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              SizedBox(
                width: MediaQuery.textScalerOf(context).scale(44),
                child: Semantics(
                  label: formatDate(f.$1, lang),
                  excludeSemantics: true,
                  child: Text(digits(date.day, lang), style: context.text.titleLarge, textAlign: TextAlign.center),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(child: Text(f.$2, style: context.text.bodyLarge)),
            ],
          ),
        ),
      );
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Semantics(header: true, child: Text('${doc['title']}', style: context.text.titleMedium)),
        const SizedBox(height: 8),
        if (current && next != null)
          Panel(
            title: l.nextFestival,
            child: Text('${formatDate(next.$1, lang)} · ${next.$2}', style: context.text.titleMedium),
          ),
        if (current && now.month == 12)
          OutlinedButton.icon(
            onPressed: onNextYear,
            icon: const Icon(Icons.chevron_right),
            label: Text(l.festivalsOfYear(digits(now.year + 1, lang))),
          ),
        for (final (heading, month, items) in months)
          Builder(
            builder: (context) {
              final panel = Panel(
                title: heading,
                child: Column(children: [for (final f in items) row(f)]),
              );
              // January needs no scrolling
              // with no festival left this year the top stays, where the way to the next year is
              return current && next != null && month == now.month && month > 1
                  ? _Today(scroll: true, child: panel)
                  : panel;
            },
          ),
      ],
    );
  }
}

class _Today extends StatefulWidget {
  const _Today({super.key, required this.child, required this.scroll});

  final Widget child;
  final bool scroll;

  @override
  State<_Today> createState() => _TodayState();
}

class _TodayState extends State<_Today> {
  @override
  void initState() {
    super.initState();
    if (!widget.scroll) return;
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) Scrollable.ensureVisible(context, alignment: .3);
    });
  }

  @override
  Widget build(BuildContext context) => widget.child;
}
