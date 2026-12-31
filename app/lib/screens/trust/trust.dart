import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../generated/strings.g.dart';
import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../free/entry.dart';
import '../money/common.dart';
import '../pages.dart';
import '../partners/common.dart';

/// Opens the phone's dialler.
final dialProvider = Provider<Future<void> Function(String number)>(
  (ref) => (number) async {
    await launchUrl(Uri(scheme: 'tel', path: number));
  },
);

/// Whether no puja or paid remedy may be suggested now (words of distress within the last days).
final quietProvider = FutureProvider.autoDispose<bool>((ref) async {
  final api = ref.watch(apiProvider);
  if (!ref.watch(flagProvider('wellbeing_referral')) || api.token == null) return false;
  try {
    return (await api.read('/trust/wellbeing-card', auth: true))['show'] == true;
  } catch (_) {
    return false;
  }
});

/// A calm card with the help numbers, shown after words of acute distress. It diagnoses nothing.
class WellbeingCard extends ConsumerStatefulWidget {
  const WellbeingCard({super.key, this.sessionId});

  final String? sessionId;

  @override
  ConsumerState<WellbeingCard> createState() => _WellbeingCardState();
}

class _WellbeingCardState extends ConsumerState<WellbeingCard> {
  Future<Json>? _card;
  String? _lang;

  @override
  Widget build(BuildContext context) {
    if (!ref.watch(flagProvider('wellbeing_referral'))) return const SizedBox.shrink();
    final l = context.l;
    // the language of the page around it: a kundli may be in another one than the app
    final lang = Localizations.localeOf(context).languageCode;
    if (_card == null || _lang != lang) {
      _lang = lang;
      _card = ref
          .read(apiProvider)
          .read('/trust/wellbeing-card', query: {'lang': lang, 'session_id': ?widget.sessionId}, auth: true);
    }
    return FutureBuilder<Json>(
      future: _card,
      builder: (context, snapshot) {
        final card = snapshot.data;
        if (card == null) return const SizedBox.shrink();
        if (card['astrologer_note'] != null) {
          return Card(
            child: ListTile(leading: const Icon(Icons.favorite_outline), title: Text('${card['astrologer_note']}')),
          );
        }
        if (card['show'] != true) return const SizedBox.shrink();
        final helpline = '${card['helpline']}', emergency = '${card['emergency']}';
        return Semantics(
          liveRegion: true,
          child: Panel(
            title: '${card['title']}',
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text('${card['text']}'),
                const SizedBox(height: 8),
                FilledButton.icon(
                  onPressed: () => ref.read(dialProvider)(helpline),
                  icon: const Icon(Icons.call_outlined),
                  label: Text(l.p17TeleManas(helpline)),
                ),
                OutlinedButton.icon(
                  onPressed: () => ref.read(dialProvider)(emergency),
                  icon: const Icon(Icons.emergency_outlined),
                  label: Text(l.p17Emergency(emergency)),
                ),
                if (card['counsellor'] case {'partner_id': final String partner})
                  OutlinedButton.icon(
                    key: const ValueKey('counsellor'),
                    onPressed: () => context.push('/nearby/$partner'),
                    icon: const Icon(Icons.support_agent_outlined),
                    label: Text(l.p17Counsellor),
                  ),
              ],
            ),
          ),
        );
      },
    );
  }
}

/// The first-session note: never pay outside the app.
class SafetyNote extends ConsumerStatefulWidget {
  const SafetyNote({super.key});

  @override
  ConsumerState<SafetyNote> createState() => _SafetyNoteState();
}

class _SafetyNoteState extends ConsumerState<SafetyNote> {
  late final Future<Json> _note = ref
      .read(apiProvider)
      .read('/trust/safety-note', query: {'lang': ref.read(settingsProvider).lang}, auth: true)
      .catchError((Object _) => <String, dynamic>{});

  @override
  Widget build(BuildContext context) => FutureBuilder<Json>(
    future: _note,
    builder: (context, snapshot) => snapshot.data?['show'] != true
        ? const SizedBox.shrink()
        : Card(
            child: ListTile(leading: const Icon(Icons.shield_outlined), title: Text('${snapshot.data!['text']}')),
          ),
  );
}

/// A claim another astrologer made, checked against the chart factor by factor.
class SecondOpinionScreen extends ConsumerStatefulWidget {
  const SecondOpinionScreen({super.key});

  @override
  ConsumerState<SecondOpinionScreen> createState() => _SecondOpinionState();
}

class _SecondOpinionState extends ConsumerState<SecondOpinionScreen> with Busy {
  String? _profile;
  final _claim = TextEditingController();
  int _version = 0;
  bool _tried = false;

  @override
  void dispose() {
    _claim.dispose();
    super.dispose();
  }

  Future<void> _ask() async {
    final l = context.l;
    setState(() => _tried = true);
    if (_profile == null || _claim.text.trim().length < 3) return toast(l.p17FillRequired);
    final api = ref.read(apiProvider);
    await run(() async {
      final done = await withStorage(context, api, () async {
        await api.write('/trust/second-opinions', {
          'profile_id': _profile,
          'claim': _claim.text.trim(),
          'lang': ref.read(settingsProvider).lang,
        });
      });
      if (done && mounted) {
        setState(() {
          _claim.clear();
          _tried = false;
          _version++;
        });
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final api = ref.read(apiProvider);
    return Shell(
      title: l.p17SecondOpinion,
      child: PageBody(
        maxWidth: 700,
        children: [
          FlagGate(
            flag: 'second_opinion',
            builder: (context) => AccountGate(
              builder: (context) => Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                spacing: 12,
                children: [
                  Text(l.p17SecondOpinionHelp),
                  const WellbeingCard(),
                  Loader<List<Json>>(
                    id: 'profiles',
                    load: () => api.profiles(),
                    builder: (context, profiles) => profiles.isEmpty
                        ? OutlinedButton.icon(
                            onPressed: () => context.push('/profiles'),
                            icon: const Icon(Icons.person_add_outlined),
                            label: Text(l.uiAddProfile),
                          )
                        : DropdownButtonFormField<String>(
                            initialValue: _profile,
                            isExpanded: true,
                            decoration: InputDecoration(
                              labelText: l.profiles,
                              errorText: _tried && _profile == null ? l.uiChooseOne : null,
                            ),
                            items: [
                              for (final p in profiles)
                                DropdownMenuItem(value: '${p['id']}', child: Text('${p['name']}')),
                            ],
                            onChanged: (v) => setState(() => _profile = v),
                          ),
                  ),
                  TextField(
                    buildCounter: localCounter,
                    key: const ValueKey('claim'),
                    controller: _claim,
                    maxLength: 600,
                    minLines: 2,
                    maxLines: 6,
                    onChanged: _tried ? (_) => setState(() {}) : null,
                    decoration: InputDecoration(
                      labelText: l.p17Claim,
                      errorText: _tried && _claim.text.trim().length < 3 ? l.uiRequired : null,
                    ),
                  ),
                  FilledButton(key: const ValueKey('check'), onPressed: busy ? null : _ask, child: Text(l.p17Check)),
                  Loader<Json>(
                    id: '$_version',
                    load: () => api.read('/trust/second-opinions', auth: true),
                    builder: (context, reply) {
                      final review = (reply['review'] as Map?) ?? const {};
                      return Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [for (final o in jsonList(reply['items'])) _opinion(context, o, review)],
                      );
                    },
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _opinion(BuildContext context, Json o, Map review) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Panel(
      title: '${o['claim']}',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          for (final r in jsonList(o['results'])) ...[
            Text(
              [
                '${r['label']}',
                lookup(l, 'p17Claim_${r['status']}'),
                if (r['strength'] != null) lookup(l, 'p17Strength_${r['strength']}'),
              ].join(' · '),
              style: context.text.titleSmall,
            ),
            Text('${r['explanation']}'),
            if (r['citation'] != null) Text('${l.p17Source}: ${r['citation']}', style: context.text.bodySmall),
            for (final p in textList(r['practices'])) Text('• $p'),
            const SizedBox(height: 12),
          ],
          for (final n in textList(o['notes'])) Text(n),
          if (o['review'] == 'asked') Text(l.p17ReviewAsked),
          if (o['review'] == 'done') Text(l.p17ReviewDone),
          if (o['review'] == 'none' && review['available'] == true && ref.watch(flagProvider('consult_chat')))
            OutlinedButton(
              onPressed: busy
                  ? null
                  : () => run(() async {
                      await ref.read(apiProvider).write('/trust/second-opinions/${o['id']}/review', const {});
                      if (mounted) setState(() => _version++);
                    }),
              child: Text(l.p17AskReview(money(review['price_paise'], lang))),
            ),
        ],
      ),
    );
  }
}

const predictionTopics = ['career', 'business', 'money', 'family', 'health_routine', 'education', 'property', 'other'];
const predictionSources = ['app', 'other', 'self'];

/// A private diary of predictions, and what happened.
class DiaryScreen extends ConsumerStatefulWidget {
  const DiaryScreen({super.key});

  @override
  ConsumerState<DiaryScreen> createState() => _DiaryState();
}

class _DiaryState extends ConsumerState<DiaryScreen> with Busy {
  int _version = 0;
  final _notes = <String, TextEditingController>{};

  @override
  void dispose() {
    for (final c in _notes.values) {
      c.dispose();
    }
    super.dispose();
  }

  Future<void> _add() async {
    final api = ref.read(apiProvider);
    final body = await showDialog<Json>(context: context, builder: (_) => const _PredictionForm());
    if (body == null || !mounted) return;
    await run(() async {
      final done = await withStorage(context, api, () async => api.write('/trust/predictions', body));
      if (done && mounted) setState(() => _version++);
    });
  }

  Future<void> _answer(Json p, String outcome) => run(() async {
    final note = _notes['${p['id']}']?.text.trim() ?? '';
    await ref.read(apiProvider).put('/trust/predictions/${p['id']}', {
      'outcome': outcome,
      if (note.isNotEmpty) 'note': note,
    });
    if (mounted) setState(() => _version++);
  });

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.p17Diary,
      child: PageBody(
        maxWidth: 700,
        children: [
          FlagGate(
            flag: 'prediction_diary',
            builder: (context) => AccountGate(
              builder: (context) => Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                spacing: 12,
                children: [
                  Text(l.p17DiaryHelp),
                  FilledButton.icon(
                    key: const ValueKey('addPrediction'),
                    onPressed: busy ? null : _add,
                    icon: const Icon(Icons.add),
                    label: Text(l.p17AddPrediction),
                  ),
                  Loader<Json>(
                    id: '$_version$lang',
                    load: () => ref.read(apiProvider).read('/trust/predictions', query: {'lang': lang}, auth: true),
                    builder: (context, reply) {
                      final record = (reply['app_record'] as Map?) ?? const {};
                      String n(String k) => digits(record[k] as int? ?? 0, lang);
                      return Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          // a record of nothing tells nothing
                          if (['yes', 'partly', 'no', 'open'].any((k) => (record[k] as int? ?? 0) > 0))
                            Card(
                              child: ListTile(
                                title: Text(l.p17AppRecord),
                                subtitle: Text(l.p17AppRecordLine(n('yes'), n('partly'), n('no'), n('open'))),
                              ),
                            ),
                          for (final p in jsonList(reply['items']))
                            Panel(
                              title: '${p['text']}',
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.stretch,
                                children: [
                                  Text(
                                    '${lookup(l, 'p17Source_${p['source']}')} · ${lookup(l, 'p17Topic_${p['topic']}')}',
                                  ),
                                  Text(
                                    '${formatDate('${p['window_from']}', lang)} - ${formatDate('${p['window_to']}', lang)}',
                                  ),
                                  if (p['outcome'] != null) ...[
                                    Text('${l.p17DidItHappen} ${lookup(l, 'p17Outcome_${p['outcome']}')}'),
                                    if ('${p['note'] ?? ''}'.isNotEmpty) Text('${p['note']}'),
                                  ] else if (p['due'] == true) ...[
                                    Text(l.p17DidItHappen),
                                    TextField(
                                      buildCounter: localCounter,
                                      key: ValueKey('note_${p['id']}'),
                                      controller: _notes.putIfAbsent('${p['id']}', TextEditingController.new),
                                      maxLength: 500,
                                      decoration: InputDecoration(labelText: l.p17AnswerNote),
                                    ),
                                    Wrap(
                                      spacing: 8,
                                      children: [
                                        for (final o in const ['yes', 'partly', 'no'])
                                          OutlinedButton(
                                            onPressed: busy ? null : () => _answer(p, o),
                                            child: Text(lookup(l, 'p17Outcome_$o')),
                                          ),
                                      ],
                                    ),
                                  ],
                                  Align(
                                    alignment: Alignment.centerRight,
                                    child: TextButton(
                                      onPressed: () async {
                                        if (!await confirm(context, l.remove, l.uiRemovePrediction, l.remove)) return;
                                        await run(() async {
                                          await ref.read(apiProvider).remove('/trust/predictions/${p['id']}');
                                          if (mounted) setState(() => _version++);
                                        });
                                      },
                                      child: Text(l.remove),
                                    ),
                                  ),
                                ],
                              ),
                            ),
                        ],
                      );
                    },
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _PredictionForm extends StatefulWidget {
  const _PredictionForm();

  @override
  State<_PredictionForm> createState() => _PredictionFormState();
}

class _PredictionFormState extends State<_PredictionForm> {
  String _source = 'other', _topic = 'career';
  final _text = TextEditingController();
  DateTimeRange? _window;
  bool _aggregate = false;
  bool _tried = false;

  @override
  void dispose() {
    _text.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    return AlertDialog(
      title: Text(l.p17AddPrediction),
      content: SizedBox(
        width: 480,
        child: SingleChildScrollView(
          padding: const EdgeInsets.only(top: 8),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            spacing: 12,
            children: [
              DropdownButtonFormField<String>(
                initialValue: _source,
                isExpanded: true,
                decoration: InputDecoration(labelText: l.p17SourceLabel),
                items: [
                  for (final s in predictionSources) DropdownMenuItem(value: s, child: Text(lookup(l, 'p17Source_$s'))),
                ],
                onChanged: (v) => _source = v!,
              ),
              DropdownButtonFormField<String>(
                initialValue: _topic,
                isExpanded: true,
                decoration: InputDecoration(labelText: l.p17TopicLabel),
                items: [
                  for (final t in predictionTopics) DropdownMenuItem(value: t, child: Text(lookup(l, 'p17Topic_$t'))),
                ],
                onChanged: (v) => _topic = v!,
              ),
              TextField(
                buildCounter: localCounter,
                key: const ValueKey('predictionText'),
                controller: _text,
                maxLength: 500,
                maxLines: 4,
                onChanged: _tried ? (_) => setState(() {}) : null,
                decoration: InputDecoration(
                  labelText: l.p17PredictionText,
                  errorText: _tried && _text.text.trim().isEmpty ? l.uiRequired : null,
                ),
              ),
              OutlinedButton.icon(
                key: const ValueKey('window'),
                onPressed: () async {
                  final now = DateTime.now();
                  final range = await showDateRangePicker(
                    context: context,
                    firstDate: now.subtract(const Duration(days: 365 * 10)),
                    lastDate: now.add(const Duration(days: 365 * 30)),
                  );
                  if (range != null && mounted) setState(() => _window = range);
                },
                icon: const Icon(Icons.date_range_outlined),
                label: Text(_window == null ? l.p17Window : '${isoDay(_window!.start)} - ${isoDay(_window!.end)}'),
              ),
              if (_tried && _window == null)
                Text('${l.p17Window}: ${l.uiRequired}', style: TextStyle(color: Theme.of(context).colorScheme.error)),
              CheckboxListTile(
                value: _aggregate,
                title: Text(l.p17AggregateOptIn),
                onChanged: (v) => setState(() => _aggregate = v == true),
              ),
            ],
          ),
        ),
      ),
      actions: [
        TextButton(onPressed: () => Navigator.pop(context), child: Text(l.cancel)),
        FilledButton(
          onPressed: () {
            if (_text.text.trim().isEmpty || _window == null) return setState(() => _tried = true);
            Navigator.pop<Json>(context, {
              'source': _source,
              'topic': _topic,
              'text': _text.text.trim(),
              'window_from': isoDay(_window!.start),
              'window_to': isoDay(_window!.end),
              'aggregate_opt_in': _aggregate,
            });
          },
          child: Text(l.p17Save),
        ),
      ],
    );
  }
}
