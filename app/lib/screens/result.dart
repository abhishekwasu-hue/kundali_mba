import 'dart:async';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';
import 'package:url_launcher/url_launcher.dart';

import '../charts/charts.dart';
import '../generated/strings.g.dart';
import '../l10n/gen/app_localizations.dart';
import '../names.dart';
import '../state.dart';
import '../widgets/common.dart';
import '../widgets/factor_card.dart';
import '../widgets/report_block.dart';
import 'trust/trust.dart';

/// What to say about a birth time that is unknown or approximate; null when there is nothing to say.
/// `data` is a report header or a chart preview.
String? timeNote(BuildContext context, Map<String, dynamic> data) {
  final l = context.l;
  final items = ((data['time_sensitive'] as List?) ?? const []).map((x) => lookup(l, 'sens_$x')).join(', ');
  if (data['time_unknown'] == true) {
    return items.isEmpty ? l.timeUnknownNote : '${l.timeUnknownNote} ${l.timeUnknownDiffers(items)}';
  }
  return items.isEmpty ? null : l.timeApproxDiffers(items);
}

class ResultScreen extends ConsumerStatefulWidget {
  const ResultScreen({super.key, required this.id});

  final String id;

  @override
  ConsumerState<ResultScreen> createState() => _ResultScreenState();
}

class _ResultScreenState extends ConsumerState<ResultScreen> {
  Map<String, dynamic>? _doc;
  Object? _error;
  Timer? _timer;
  bool _south = false;
  final _anchors = <String, GlobalKey>{};

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    _timer?.cancel();
    try {
      final doc = await ref.read(apiProvider).kundli(widget.id);
      if (!mounted) return;
      setState(() {
        _doc = doc;
        _error = null;
      });
      // the analysis arrives later: keep looking, less often when it was delayed
      if (doc['status'] != 'ready') {
        _timer = Timer(Duration(seconds: doc['status'] == 'queued' ? 4 : 60), _load);
      }
    } catch (error) {
      if (mounted) setState(() => _error = error);
    }
  }

  /// The words of a question did not settle its topic: the user picks one and that answer is written again.
  Future<void> _choose(String section, String topic) async {
    try {
      await ref.read(apiProvider).chooseTopic(widget.id, int.parse(section.split('_').last), topic);
      await _load();
    } catch (error) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(context.message(error))));
    }
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  Future<void> _download(String theme) async {
    try {
      final url = await ref.read(apiProvider).pdfUri(widget.id, theme, ref.read(settingsProvider).lang);
      await launchUrl(url, mode: LaunchMode.externalApplication);
    } catch (error) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(context.message(error))));
    }
  }

  bool _isFree(String section) {
    final free = ref.watch(metaProvider).value?['free_sections'] ?? '*';
    return free == '*' || (free as List).contains(section.startsWith('question_') ? 'questions' : section);
  }

  Widget _anchor(String id, Widget child) => KeyedSubtree(key: _anchors.putIfAbsent(id, GlobalKey.new), child: child);

  @override
  Widget build(BuildContext context) {
    final doc = _doc;
    if (doc == null) {
      return Shell(
        tab: 1,
        back: '/kundlis',
        child: _error == null
            ? const PageBody(children: [Skeleton()])
            : Notice(
                icon: Icons.cloud_off_outlined,
                message: context.message(_error!),
                action: context.l.retry,
                onAction: _load,
              ),
      );
    }
    final app = context.l;
    // everything about the report is written in its own language, so that no sentence mixes two; the bars of the app
    // and the buttons follow the app language
    final lang = doc['lang'] as String;
    final l = lookupAppLocalizations(Locale(lang));
    final part1 = doc['part1'] as Map<String, dynamic>;
    final sections = (doc['sections'] as List?)?.cast<Map<String, dynamic>>();
    // reports stored before change order 10 carry no Part B blocks
    final partb = (((part1['partb'] as Map?)?['blocks'] as List?) ?? const []).cast<Map<String, dynamic>>();
    Iterable<Widget> blocks(String place) => [
      for (final b in partb)
        if (b['place'] == place) _anchor(b['id'] as String, ReportBlock(block: b)),
    ];
    Iterable<(String, String)> chips(String place) => [
      for (final b in partb)
        if (b['place'] == place) (b['id'] as String, b['title'] as String),
    ];
    final menu = <(String, String)>[
      ...chips('top'),
      ('charts', (part1['header'] as Map)['time_unknown'] == true ? l.moonChart : l.lagnaChart),
      ...chips('charts'),
      ('planets', l.planetTable),
      ('sav', l.savChart),
      ...chips('strength'),
      ('dasha', l.dashaTimeline),
      ...chips('dasha'),
      ...chips('career'),
      ('transits', l.transitsTitle),
      ('analysis', l.analysisSection),
      for (final s in sections ?? const <Map<String, dynamic>>[]) (s['id'] as String, s['title'] as String),
      ...chips('end'),
    ];
    return Shell(
      tab: 1,
      back: '/kundlis',
      title: '${doc['name']}',
      child: Localizations.override(
        context: context,
        locale: Locale(lang),
        child: Builder(
          builder: (context) => Column(
            children: [
              SingleChildScrollView(
                scrollDirection: Axis.horizontal,
                padding: const EdgeInsets.symmetric(horizontal: 12),
                child: Row(
                  children: [
                    for (final (id, label) in menu)
                      Padding(
                        padding: const EdgeInsets.only(right: 8),
                        child: ActionChip(
                          label: Text(label),
                          onPressed: () {
                            final target = _anchors[id]?.currentContext;
                            if (target != null) {
                              Scrollable.ensureVisible(
                                target,
                                duration: context.reduceMotion ? Duration.zero : const Duration(milliseconds: 300),
                              );
                            }
                          },
                        ),
                      ),
                  ],
                ),
              ),
              Expanded(
                child: PageBody(
                  children: [
                    _header(context, doc, part1, lang),
                    const WellbeingCard(), // a question in the form may have asked for care
                    Wrap(
                      spacing: 8,
                      runSpacing: 8,
                      children: [
                        FilledButton.icon(
                          onPressed: () => _download('light'),
                          icon: const Icon(Icons.picture_as_pdf),
                          label: Text(app.downloadPdf),
                        ),
                        OutlinedButton.icon(
                          onPressed: () => _download('dark'),
                          icon: const Icon(Icons.dark_mode),
                          label: Text(app.darkPdf),
                        ),
                        OutlinedButton.icon(
                          onPressed: () => context.push('/kundli/${widget.id}/past'),
                          icon: const Icon(Icons.history),
                          label: Text(app.pastTitle),
                        ),
                      ],
                    ),
                    ...blocks('top'),
                    _anchor('charts', _charts(context, part1, lang)),
                    ...blocks('charts'),
                    _anchor('planets', _planets(context, part1, lang)),
                    _anchor('sav', _strengths(context, part1, lang)),
                    ...blocks('strength'),
                    _anchor('dasha', _dashas(context, part1, lang)),
                    ...blocks('dasha'),
                    ...blocks('career'),
                    _anchor('transits', _transits(context, part1, lang)),
                    _anchor(
                      'analysis',
                      Padding(
                        padding: const EdgeInsets.only(top: 16),
                        child: Text(l.analysisSection, style: context.text.headlineMedium),
                      ),
                    ),
                    if (sections == null)
                      Panel(
                        child: Column(
                          children: [const Mandala(size: 80), const SizedBox(height: 12), Text(l.analysisSoon)],
                        ),
                      )
                    else
                      for (final s in sections)
                        _anchor(
                          s['id'] as String,
                          Panel(
                            title: s['title'] as String,
                            child: SelectionArea(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.stretch,
                                children: [
                                  if (!_isFree(s['id'] as String))
                                    const Align(alignment: AlignmentDirectional.centerStart, child: PremiumBadge()),
                                  for (final p in (s['paragraphs'] as List).where((p) => p['kind'] != 'basis')) ...[
                                    if ('${(p as Map)['heading'] ?? ''}'.isNotEmpty)
                                      Padding(
                                        padding: const EdgeInsets.only(top: 6, bottom: 6),
                                        child: Text('${p['heading']}', style: context.text.titleMedium),
                                      ),
                                    Padding(padding: const EdgeInsets.only(bottom: 10), child: Text('${p['text']}')),
                                    ...FactorCardView.beneath(p['cards'], p['notes']),
                                  ],
                                  for (final t
                                      in ((s['tables'] as List?) ?? const []).cast<Map<String, dynamic>>()) ...[
                                    ReportBlock.table(context, t),
                                    if ('${t['note'] ?? ''}'.isNotEmpty)
                                      Padding(padding: const EdgeInsets.only(bottom: 8), child: Text('${t['note']}')),
                                  ],
                                  for (final p in (s['paragraphs'] as List).where((p) => p['kind'] == 'basis'))
                                    Padding(padding: const EdgeInsets.only(bottom: 10), child: Text('${p['text']}')),
                                  if ((s['choices'] as List?)?.isNotEmpty ?? false) ...[
                                    Text(l.chooseTopic, style: context.text.titleSmall),
                                    const SizedBox(height: 8),
                                    Wrap(
                                      spacing: 8,
                                      runSpacing: 8,
                                      children: [
                                        for (final t in (s['choices'] as List).cast<String>())
                                          ChoiceChip(
                                            label: Text(lookup(l, 'topic_$t')),
                                            selected: s['topic'] == t,
                                            onSelected: (_) => _choose(s['id'] as String, t),
                                          ),
                                      ],
                                    ),
                                  ],
                                ],
                              ),
                            ),
                          ),
                        ),
                    ...blocks('end'),
                    Text(l.disclaimer, style: context.text.bodySmall),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _header(BuildContext context, Map<String, dynamic> doc, Map<String, dynamic> part1, String lang) {
    final l = context.l;
    final h = part1['header'] as Map<String, dynamic>;
    final birth = doc['birth'] as Map<String, dynamic>;
    final time = birth['time_accuracy'] == 'unknown'
        ? ''
        : ', ${digits('${birth['birth_time']}'.substring(0, 5), lang)}';
    return Panel(
      title: l.kundliOf('${doc['name']}'),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('${formatDate(birth['birth_date'] as String, lang)}$time · ${birth['place_name']}'),
          if (h['time_unknown'] != true)
            Text(
              l.yourLagna(
                signName(h['lagna_sign'] as int, lang),
                digits((h['lagna_degree'] as num).toStringAsFixed(2), lang),
              ),
              style: context.text.titleMedium,
            ),
          Text(
            '${term('terms', 'moon_sign', lang)}: ${signName(h['moon_sign'] as int, lang)} · '
            '${nakshatraName(h['nakshatra'] as int, lang)}-${digits(h['pada'] as int, lang)}',
          ),
          if (h['time_unknown'] != true) Text('${l.currentDasha}: ${dashaLabel(h['dasha'] as List, lang)}'),
          Text(
            '${l.reportLanguage}: ${languages[lang]} · ${l.generatedOn}: ${formatDate(h['generated'] as String, lang)}',
            style: context.text.bodySmall,
          ),
          if (h['near_border'] == true && !((h['time_sensitive'] as List?)?.contains('lagna') ?? false))
            Text(l.checkTime, style: TextStyle(color: context.tokens.attention)),
          if (timeNote(context, h) case final note?) Text(note, style: TextStyle(color: context.tokens.attention)),
        ],
      ),
    );
  }

  Widget _charts(BuildContext context, Map<String, dynamic> part1, String lang) {
    final l = context.l;
    final charts = part1['charts'] as Map<String, dynamic>;
    final sav = part1['sav'] as Map<String, dynamic>;
    final wide = MediaQuery.sizeOf(context).width >= 800;
    Widget chart(String key, String title) =>
        KundliChart(data: charts[key] as Map<String, dynamic>, lang: lang, south: _south, title: title);
    // without a birth time there is no lagna, D9 or D10 chart: the Moon chart leads
    final unknown = (part1['header'] as Map)['time_unknown'] == true;
    final others = [
      if (!unknown) ...[chart('moon', l.moonChart), chart('d9', l.d9Chart), chart('d10', l.d10Chart)],
      KundliChart(
        data: charts[unknown ? 'moon' : 'd1'] as Map<String, dynamic>,
        lang: lang,
        points: sav['by_house'] as List,
        title: '${l.savChart} (${l.total}: ${digits(sav['total'] as int, lang)})',
      ),
    ];
    return Panel(
      child: Column(
        children: [
          Choices<bool>(
            options: {false: l.northIndian, true: l.southIndian},
            selected: _south,
            onSelected: (v) => setState(() => _south = v),
          ),
          const SizedBox(height: 12),
          unknown ? chart('moon', l.moonChart) : chart('d1', l.lagnaChart),
          Text('${l.markers} · ${l.tapPlanet}', style: context.text.bodySmall),
          const SizedBox(height: 12),
          LayoutBuilder(
            builder: (context, box) => Wrap(
              spacing: 24,
              runSpacing: 16,
              children: [
                for (final c in others) SizedBox(width: wide ? (box.maxWidth - 24) / 2 : box.maxWidth, child: c),
              ],
            ),
          ),
          Text('${l.legendStrong} · ${l.legendMid} · ${l.legendLow}', style: context.text.bodySmall),
        ],
      ),
    );
  }

  Widget _table(BuildContext context, List<String> head, List<List<String>> rows) => SingleChildScrollView(
    scrollDirection: Axis.horizontal,
    child: DataTable(
      columnSpacing: 20,
      dataRowMaxHeight: double.infinity,
      headingTextStyle: context.text.titleSmall,
      dataTextStyle: context.text.bodyMedium,
      columns: [for (final h in head) DataColumn(label: Text(h))],
      rows: [
        for (final r in rows) DataRow(cells: [for (final c in r) DataCell(Text(c))]),
      ],
    ),
  );

  Widget _planets(BuildContext context, Map<String, dynamic> part1, String lang) {
    final l = context.l;
    final planets = (part1['planets'] as List).cast<Map<String, dynamic>>();
    return Panel(
      title: l.planetTable,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              for (final p in planets)
                ActionChip(
                  label: Text(planetName(p['id'] as String, lang)),
                  onPressed: () => showPlanet(context, p['id'] as String, lang),
                ),
            ],
          ),
          _table(
            context,
            [l.colPlanet, l.colSign, l.colNakshatra, l.colHouse, l.colRules, l.colDignity, l.colStrength],
            [
              for (final p in planets)
                [
                  planetName(p['id'] as String, lang),
                  '${signName(p['sign'] as int, lang)} ${digits((p['degree'] as num).toStringAsFixed(2), lang)}°',
                  '${nakshatraName(p['nakshatra'] as int, lang)}-${digits(p['pada'] as int, lang)}',
                  digits(p['house'] as int, lang),
                  (p['lord_of'] as List).isEmpty ? '-' : digits((p['lord_of'] as List).join(', '), lang),
                  term('terms', p['dignity'] as String, lang),
                  p['strong'] == null
                      ? '-'
                      : p['strong'] == true
                      ? l.strong
                      : l.toNurture,
                ],
            ],
          ),
          if ('${part1['planet_note'] ?? ''}'.isNotEmpty) Text('${part1['planet_note']}'),
          ...FactorCardView.beneath(part1['planet_cards']),
        ],
      ),
    );
  }

  Widget _strengths(BuildContext context, Map<String, dynamic> part1, String lang) {
    final l = context.l;
    final t = context.tokens;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Panel(
          title: l.shadbalaTitle,
          child: Column(
            children: [
              // Shadbala changes with the hour of birth
              if ((part1['header'] as Map)['time_unknown'] == true) Text(l.strengthNeedsTime),
              for (final r in (part1['shadbala'] as List).cast<Map<String, dynamic>>())
                Bar(
                  label: planetName(r['id'] as String, lang),
                  fraction: (r['ratio'] as num) / 2,
                  value: digits((r['ratio'] as num).toStringAsFixed(2), lang),
                  color: (r['ratio'] as num) >= 1 ? t.strength : t.attention,
                ),
            ],
          ),
        ),
        Panel(
          title: l.houseScores,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Padding(
                padding: const EdgeInsets.only(bottom: 10),
                child: Text(
                  (part1['header'] as Map)['time_unknown'] == true ? l.houseScoreKeyNoTime : l.houseScoreKey,
                  style: context.text.bodySmall,
                ),
              ),
              for (final h in (part1['house_scores'] as List).cast<Map<String, dynamic>>())
                Padding(
                  padding: const EdgeInsets.only(bottom: 10),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        '${digits(h['house'] as int, lang)}. ${houseName(h['house'] as int, lang)}',
                        style: context.text.titleSmall,
                      ),
                      Text(
                        '${digits(h['sav'] as int, lang)} ${l.points} · ${digits(h['score'] as num, lang)}/${digits(10, lang)}',
                      ),
                      Text('${h['line']}'),
                      ...FactorCardView.beneath(h['cards']),
                    ],
                  ),
                ),
            ],
          ),
        ),
        if ((part1['yogas'] as List).isNotEmpty)
          Panel(
            title: l.yogasTitle,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                for (final y in (part1['yogas'] as List).cast<Map<String, dynamic>>()) ...[
                  Padding(
                    padding: const EdgeInsets.only(bottom: 10),
                    child: Text.rich(
                      TextSpan(
                        children: [
                          TextSpan(
                            text:
                                '${term('yogas', y['id'] as String, lang)}'
                                '${y['strength_label'] == null ? '' : ' (${y['strength_label']})'}: ',
                            style: context.text.titleSmall,
                          ),
                          TextSpan(text: '${y['line']} '),
                          TextSpan(text: '[${y['source']}]', style: context.text.bodySmall),
                        ],
                      ),
                    ),
                  ),
                  ...FactorCardView.beneath(y['cards']),
                ],
              ],
            ),
          ),
      ],
    );
  }

  Widget _periods(BuildContext context, List<dynamic> rows, String lang) {
    final l = context.l;
    return Column(
      children: [
        for (final r in rows.cast<Map<String, dynamic>>())
          Container(
            width: double.infinity,
            margin: const EdgeInsets.only(bottom: 6),
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(10),
              color: (r['current'] == true ? context.tokens.primary : context.tokens.textMuted).withValues(
                alpha: r['current'] == true ? .22 : .10,
              ),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  '${dashaLabel(r['lords'] as List, lang)}${r['current'] == true ? ' (${l.currentPeriod})' : ''}',
                  style: context.text.titleSmall,
                ),
                Text(
                  '${formatDate(r['start'] as String, lang)} - ${formatDate(r['end'] as String, lang)}'
                  '${r['continues'] == true ? ' (${l.periodContinues})' : ''}',
                ),
              ],
            ),
          ),
      ],
    );
  }

  String? _dashaNote(BuildContext context, Map<String, dynamic> h) =>
      h['time_unknown'] == true || ((h['time_sensitive'] as List?)?.contains('dasha') ?? false)
      ? timeNote(context, h)
      : null;

  Widget _dashas(BuildContext context, Map<String, dynamic> part1, String lang) => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      if (_dashaNote(context, part1['header'] as Map<String, dynamic>) case final note?) Panel(child: Text(note)),
      // without a birth time there is no dasha to show: the note above says so
      if ((part1['header'] as Map)['time_unknown'] != true) ...[
        Panel(title: context.l.dashaTimeline, child: _periods(context, part1['dashas'] as List, lang)),
        Panel(title: context.l.pratyantarList, child: _periods(context, part1['pratyantar'] as List, lang)),
      ],
    ],
  );

  Widget _transits(BuildContext context, Map<String, dynamic> part1, String lang) {
    final l = context.l;
    final status = part1['saturn_status'] as Map<String, dynamic>?;
    String hit(Map<String, dynamic> h) =>
        '${h['point'] == 'lagna' ? l.lagnaPoint : planetName(h['point'] as String, lang)} '
        '(${h['kind'] == 'conjunct' ? l.hitConjunct : l.hitAspect})';
    return Panel(
      title: l.transitsTitle,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _table(
            context,
            [
              l.colPlanet,
              l.colSign,
              l.colNakshatra,
              l.colMotion,
              if ((part1['header'] as Map)['time_unknown'] != true) l.fromLagna,
              l.fromMoon,
              l.colBindus,
              l.colHits,
            ],
            [
              for (final x in (part1['transits'] as List).cast<Map<String, dynamic>>())
                [
                  planetName(x['id'] as String, lang),
                  '${signName(x['sign'] as int, lang)} ${digits((x['degree'] as num).toStringAsFixed(2), lang)}°',
                  x['nakshatra'] == null
                      ? '-'
                      : '${nakshatraName(x['nakshatra'] as int, lang)}-${digits(x['pada'] as int, lang)}',
                  term('terms', x['retrograde'] == true ? 'retrograde' : 'direct', lang),
                  if ((part1['header'] as Map)['time_unknown'] != true) digits(x['house_from_lagna'] as int, lang),
                  digits(x['house_from_moon'] as int, lang),
                  x['bindus'] == null ? '-' : digits(x['bindus'] as int, lang),
                  ((x['hits'] as List?) ?? const []).isEmpty
                      ? '-'
                      : (x['hits'] as List).cast<Map<String, dynamic>>().map(hit).join(', '),
                ],
            ],
          ),
          if (((part1['focus'] as List?) ?? const []).any((f) => (f as Map)['why'] != null)) ...[
            Padding(
              padding: const EdgeInsets.only(top: 8),
              child: Text(l.focusScores, style: context.text.titleMedium),
            ),
            // reports stored before change order 10 carry no plain reason
            for (final f in (part1['focus'] as List).cast<Map<String, dynamic>>())
              if (f['why'] != null)
                Padding(
                  padding: const EdgeInsets.only(top: 6),
                  child: Text('${planetName(f['id'] as String, lang)}: ${f['why']}'),
                ),
          ],
          if (status != null)
            Text(
              '${status['kind'] == 'sade_sati' ? l.saturnNote_sade_sati : l.saturnNote_ashtama_shani} '
              '(${formatDate(status['start'] as String, lang)} - ${formatDate(status['end'] as String, lang)})',
            ),
          ...FactorCardView.beneath(part1['saturn_cards']),
        ],
      ),
    );
  }
}
