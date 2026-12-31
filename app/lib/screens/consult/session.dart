import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../charts/charts.dart';
import '../../generated/strings.g.dart';
import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../free/entry.dart';
import '../result.dart';
import '../account.dart';
import '../money/common.dart';
import '../pages.dart';
import '../partners/common.dart' show AiChip;
import '../trust/trust.dart';
import 'appointments.dart' show when;
import 'call.dart';
import 'common.dart';
import 'link.dart';

/// One session from either side: waiting or incoming request, the live chat, and afterwards the record of it.
/// Ending, history, reports and disputes work with the module switched off.
class SessionScreen extends ConsumerStatefulWidget {
  const SessionScreen({super.key, required this.id});

  final String id;

  @override
  ConsumerState<SessionScreen> createState() => _SessionScreenState();
}

class _SessionScreenState extends ConsumerState<SessionScreen> with Busy {
  late final ChatLink _link = ChatLink(ref.read(apiProvider), widget.id, ref.read(chatSocketProvider));
  final _input = TextEditingController();
  String? _shown;

  @override
  void initState() {
    super.initState();
    _link.addListener(_changed);
    _link.start();
  }

  void _changed() {
    if (!mounted) return;
    final failure = _link.failure;
    if (failure != null && failure != _shown) toast(lookup(context.l, failure));
    _shown = failure;
    setState(() {});
  }

  @override
  void dispose() {
    _link.removeListener(_changed);
    _link.dispose();
    _input.dispose();
    super.dispose();
  }

  Future<void> _act(String action) => run(() async {
    await ref.read(apiProvider).write('/sessions/${widget.id}/$action', const {});
    await _link.refresh();
  });

  Future<void> _accept() async {
    if (await confirmAdult(context, ref.read(apiProvider))) await _act('accept');
  }

  Future<void> _end() async {
    final l = context.l;
    if (await confirm(context, l.endSession, l.endSessionAsk, l.endSession)) await _act('end');
  }

  /// Both sides may report or block while the chat runs; a block ends the session.
  Future<void> _report() async {
    final l = context.l;
    final reason = await askReason(context, l.reportSession);
    if (reason == null) return;
    await run(
      () => ref.read(apiProvider).write('/sessions/${widget.id}/report', {'reason': reason}),
      done: l.reportSent,
    );
  }

  Future<void> _block() async {
    final l = context.l;
    if (!await confirm(context, l.blockPerson, l.blockAsk, l.blockPerson)) return;
    await run(() async {
      await ref.read(apiProvider).write('/blocks', {'session_id': widget.id});
      await _link.refresh();
    }, done: l.blocked);
  }

  /// Going past what was prepaid needs the client's own yes.
  Future<void> _extend(Map<String, dynamic> view, String lang) async {
    final l = context.l;
    final ask = l.extendAsk(money((view['rate_paise'] as int) * 10, lang));
    if (!await confirm(context, l.extendSession, ask, l.extendSession)) return;
    await run(() async {
      await ref.read(apiProvider).write('/sessions/${widget.id}/extend', {'minutes': 10});
      await _link.toppedUp();
      await _link.refresh();
    });
  }

  void _send() {
    final text = _input.text.trim();
    if (text.isEmpty) return;
    _link.send(text);
    _input.clear();
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final view = _link.view;
    final Widget body;
    if (view == null) {
      body = _link.error == null
          ? const PageBody(children: [Skeleton()])
          : Notice(
              icon: Icons.cloud_off_outlined,
              message: context.message(_link.error!),
              action: l.retry,
              onAction: _link.start,
            );
    } else if (_link.state == 'requested') {
      body = _requested(view);
    } else if (_link.open) {
      body = _live(view);
    } else {
      body = SessionRecord(link: _link);
    }
    return Shell(
      title: view == null
          ? l.consultTitle
          : _link.side == 'astrologer'
          ? l.dashboard
          : '${view['astrologer_name']}',
      child: body,
    );
  }

  Widget _requested(Map<String, dynamic> view) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final astrologer = _link.side == 'astrologer';
    return PageBody(
      maxWidth: 700,
      children: [
        Panel(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              if (!astrologer) ...[
                const Center(child: Mandala(size: 96)),
                const SizedBox(height: 16),
                Text(l.waitingForAstrologer, textAlign: TextAlign.center),
              ] else
                Text(l.consultRequest, textAlign: TextAlign.center, style: context.text.titleMedium),
              Text(perMinute(context, view['rate_paise'], lang), textAlign: TextAlign.center),
              const SizedBox(height: 16),
              if (astrologer) ...[
                RequestPreview(sessionId: widget.id),
                const SizedBox(height: 16),
              ] else if (view['preview_shared'] == true) ...[
                Text(l.previewSharedNow, textAlign: TextAlign.center, style: context.text.bodySmall),
                TextButton(
                  onPressed: busy
                      ? null
                      : () => run(() async {
                          await ref.read(apiProvider).remove('/sessions/${widget.id}/preview-consent');
                          await _link.refresh();
                        }),
                  child: Text(l.stopPreview),
                ),
              ],
              if (astrologer)
                Wrap(
                  alignment: WrapAlignment.center,
                  spacing: 12,
                  runSpacing: 8,
                  children: [
                    FilledButton(onPressed: busy ? null : _accept, child: Text(l.acceptRequest)),
                    OutlinedButton(onPressed: busy ? null : () => _act('decline'), child: Text(l.declineRequest)),
                  ],
                )
              else
                OutlinedButton(onPressed: busy ? null : () => _act('end'), child: Text(l.cancelRequest)),
            ],
          ),
        ),
      ],
    );
  }

  /// A voice or video session has the call above the chat; it can be joined once the astrologer accepted.
  Widget _talk(Map<String, dynamic> view) {
    if (view['type'] != 'voice' && view['type'] != 'video') return _chat(view);
    return LayoutBuilder(
      builder: (context, box) => Column(
        children: [
          ConstrainedBox(
            constraints: BoxConstraints(maxHeight: box.maxHeight * 0.5),
            child: SingleChildScrollView(
              child: CallPanel(sessionId: widget.id, video: view['type'] == 'video'),
            ),
          ),
          Expanded(child: _chat(view)),
        ],
      ),
    );
  }

  Widget _live(Map<String, dynamic> view) {
    if (_link.side == 'user') {
      return Center(
        child: ConstrainedBox(constraints: const BoxConstraints(maxWidth: 700), child: _talk(view)),
      );
    }
    final l = context.l;
    Widget scroll(Widget child) => SingleChildScrollView(padding: const EdgeInsets.all(8), child: child);
    final chart = scroll(Workspace(sessionId: widget.id));
    final notes = scroll(PrivateNotes(sessionId: widget.id));
    if (MediaQuery.sizeOf(context).width >= 1000) {
      return Row(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Expanded(child: _talk(view)),
          SizedBox(
            width: 460,
            child: SingleChildScrollView(
              padding: const EdgeInsets.all(8),
              child: Column(
                children: [
                  PrivateNotes(sessionId: widget.id),
                  Workspace(sessionId: widget.id),
                ],
              ),
            ),
          ),
        ],
      );
    }
    return DefaultTabController(
      length: 3,
      child: Column(
        children: [
          TabBar(
            tabs: [
              Tab(text: l.chatTab),
              Tab(text: l.chartTab),
              Tab(text: l.notesTab),
            ],
          ),
          Expanded(child: TabBarView(children: [_talk(view), chart, notes])),
        ],
      ),
    );
  }

  /// Timer, running cost and, for the user, what is left; then the messages and the composer.
  Widget _chat(Map<String, dynamic> view) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final user = _link.side == 'user';
    final available = _link.availablePaise;
    final low = _link.lowFor;
    final attention = context.tokens.attention;
    Widget figure(String label, String value) => Semantics(
      label: '$label: $value',
      excludeSemantics: true,
      child: Column(
        children: [
          Text(label, style: context.text.bodySmall),
          Text(value, style: context.text.titleMedium),
        ],
      ),
    );
    final status = !_link.connected
        ? l.reconnecting
        : switch (_link.state) {
            'accepted' => l.waitingToStart,
            'paused' => l.sessionPaused,
            _ => null,
          };
    final rows = <Widget>[
      for (final e in _link.messages.entries) MessageBubble(message: e.value, mine: e.value['sender'] == _link.side),
      for (final text in _link.pending.values) MessageBubble(message: {'text': text, 'sending': true}, mine: true),
    ];
    return Column(
      children: [
        if (view['ai'] == true) const Center(child: AiChip()),
        if (user) const SafetyNote(),
        // the astrologer sees only the note to respond with care; the server decides which this is
        // the card shows itself only when the server says so (a matched message or session-request question)
        // with the keyboard open it scrolls, so that the message box stays in view
        ConstrainedBox(
          constraints: BoxConstraints(maxHeight: MediaQuery.sizeOf(context).height * 0.4),
          child: SingleChildScrollView(
            child: WellbeingCard(key: ValueKey('care${_link.care}'), sessionId: widget.id),
          ),
        ),
        Card(
          child: Padding(
            padding: const EdgeInsets.all(8),
            child: Wrap(
              alignment: WrapAlignment.spaceAround,
              crossAxisAlignment: WrapCrossAlignment.center,
              spacing: 24,
              runSpacing: 8,
              children: [
                figure(l.billedTime, clockText(_link.seconds, lang)),
                figure(l.runningCost, money(_link.costPaise, lang)),
                if (user && available != null) figure(l.balanceLeft, money(available, lang)),
                OutlinedButton(onPressed: busy ? null : _end, child: Text(l.endSession)),
                PopupMenuButton<VoidCallback>(
                  tooltip: '${l.reportSession} / ${l.blockPerson}',
                  onSelected: (action) => action(),
                  itemBuilder: (_) => [
                    PopupMenuItem(value: _report, child: Text(l.reportSession)),
                    PopupMenuItem(value: _block, child: Text(l.blockPerson)),
                  ],
                ),
              ],
            ),
          ),
        ),
        if (!user && (view['extension_minutes'] ?? 0) > 0)
          Card(
            child: Padding(
              padding: const EdgeInsets.all(8),
              child: Wrap(
                alignment: WrapAlignment.center,
                crossAxisAlignment: WrapCrossAlignment.center,
                spacing: 12,
                runSpacing: 4,
                children: [
                  Text(l.extendRequest(digits('${view['extension_minutes']}', lang))),
                  FilledButton(onPressed: busy ? null : () => _act('extend/accept'), child: Text(l.acceptRequest)),
                  OutlinedButton(onPressed: busy ? null : () => _act('extend/decline'), child: Text(l.declineRequest)),
                ],
              ),
            ),
          ),
        if (user && (view['extension_minutes'] ?? 0) > 0)
          Card(
            child: ListTile(
              leading: const Icon(Icons.hourglass_top),
              title: Text(l.extendWaiting(digits('${view['extension_minutes']}', lang))),
            ),
          )
        else if (user && view['ends_by'] != null)
          Card(
            child: ListTile(
              leading: Icon(Icons.schedule, color: low == null ? null : attention),
              title: Text(l.prepaidEndsAt(when(view['ends_by'], lang))),
              trailing: FilledButton(onPressed: busy ? null : () => _extend(view, lang), child: Text(l.extendSession)),
            ),
          )
        else if (user && low != null)
          Semantics(
            liveRegion: true,
            child: Card(
              child: ListTile(
                leading: Icon(Icons.warning_amber, color: attention),
                title: Text(l.lowBalance(clockText(low, lang))),
                trailing: FilledButton(
                  onPressed: () async {
                    await context.push('/wallet');
                    await _link.toppedUp();
                  },
                  child: Text(l.topUp),
                ),
              ),
            ),
          ),
        if (status != null)
          Semantics(
            liveRegion: true,
            child: Padding(
              padding: const EdgeInsets.all(8),
              child: Text(status, textAlign: TextAlign.center),
            ),
          ),
        if (user && view['shared_profile'] == true)
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 8),
            child: Wrap(
              alignment: WrapAlignment.center,
              crossAxisAlignment: WrapCrossAlignment.center,
              children: [
                Text(l.sharedNow, style: context.text.bodySmall),
                TextButton(
                  onPressed: () => run(() async {
                    await ref.read(apiProvider).remove('/sessions/${widget.id}/consent');
                    await _link.refresh();
                  }),
                  child: Text(l.stopSharing),
                ),
              ],
            ),
          ),
        Expanded(
          child: ListView(reverse: true, padding: const EdgeInsets.all(8), children: rows.reversed.toList()),
        ),
        if (_link.typing) Text(l.typingNow, style: context.text.bodySmall),
        Padding(
          padding: const EdgeInsets.all(8),
          child: Row(
            children: [
              Expanded(
                child: TextField(
                  controller: _input,
                  maxLength: 2000,
                  minLines: 1,
                  maxLines: 4,
                  textInputAction: TextInputAction.send,
                  decoration: InputDecoration(labelText: l.messageHint, counterText: ''),
                  onChanged: (_) => _link.typed(),
                  onSubmitted: (_) => _send(),
                ),
              ),
              const SizedBox(width: 8),
              IconButton.filled(
                tooltip: l.sendMessage,
                // only an active session takes messages: nothing is free
                onPressed: _link.state == 'active' ? _send : null,
                icon: const Icon(Icons.send),
              ),
            ],
          ),
        ),
      ],
    );
  }
}

class MessageBubble extends ConsumerWidget {
  const MessageBubble({super.key, required this.message, required this.mine});

  final Map<String, dynamic> message;
  final bool mine;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final at = DateTime.tryParse('${message['at']}')?.toLocal();
    final (icon, receipt) = message['sending'] == true
        ? (Icons.schedule, l.msgSending)
        : message['read'] == true
        ? (Icons.done_all, l.msgRead)
        : message['delivered'] == true
        ? (Icons.done_all, l.msgDelivered)
        : (Icons.done, l.msgSent);
    return Align(
      alignment: mine ? Alignment.centerRight : Alignment.centerLeft,
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 420),
        child: Card(
          color: mine ? Theme.of(context).colorScheme.primaryContainer : null,
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.end,
              children: [
                Align(alignment: Alignment.centerLeft, widthFactor: 1, child: Text('${message['text']}')),
                if (message['held'] == true) Text(l.p17Held, style: context.text.bodySmall),
                Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    if (at != null)
                      Text(
                        digits('${at.hour}:${at.minute.toString().padLeft(2, '0')}', lang),
                        style: context.text.bodySmall,
                      ),
                    if (mine) ...[
                      const SizedBox(width: 4),
                      Icon(
                        icon,
                        size: 14,
                        color: message['read'] == true ? context.tokens.primary : null,
                        semanticLabel: receipt,
                      ),
                      if (message['read'] == true) ...[
                        const SizedBox(width: 4),
                        Text(receipt, style: context.text.bodySmall),
                      ],
                    ],
                  ],
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

/// "07:45:00" -> "07:45"; empty when the time is not known.
String _hourMinute(Object? time) => '${time ?? ''}'.split(':').take(2).join(':');

/// The question and kundli summary of a request that is still waiting, if the client agreed to show them.
class RequestPreview extends ConsumerWidget {
  const RequestPreview({super.key, required this.sessionId});

  final String sessionId;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Loader<Map<String, dynamic>>(
      id: sessionId,
      load: () => ref.read(apiProvider).read('/sessions/$sessionId/preview', auth: true),
      builder: (context, p) {
        if (p['shared'] != true) return Text(l.previewNotShared, textAlign: TextAlign.center);
        final h = p['summary'] as Map<String, dynamic>?;
        return Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(l.previewTitle, style: context.text.titleSmall),
            // a question that might carry birth details is shown by its category only
            for (final q in (p['questions'] as List).cast<Map<String, dynamic>>())
              Text('• ${q['text'] ?? lookup(l, 'cat_${q['category']}')}'),
            if (h != null) ...[
              if (h['lagna_sign'] != null)
                Text('${term('terms', 'lagna', lang)}: ${signName(h['lagna_sign'] as int, lang)}'),
              Text(
                '${term('terms', 'moon_sign', lang)}: ${signName(h['moon_sign'] as int, lang)} · '
                '${nakshatraName(h['nakshatra'] as int, lang)}',
              ),
              if (h['time_unknown'] != true) Text('${l.currentDasha}: ${dashaLabel(h['dasha'] as List, lang)}'),
            ],
          ],
        );
      },
    );
  }
}

/// The shared chart with the engine's findings, for the astrologer while the user's consent stands.
class Workspace extends ConsumerStatefulWidget {
  const Workspace({super.key, required this.sessionId});

  final String sessionId;

  @override
  ConsumerState<Workspace> createState() => _WorkspaceState();
}

class _WorkspaceState extends ConsumerState<Workspace> with AutomaticKeepAliveClientMixin {
  int _version = 0;

  @override
  bool get wantKeepAlive => true;

  @override
  Widget build(BuildContext context) {
    super.build(context);
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Loader<Map<String, dynamic>>(
      id: '$lang$_version',
      load: () =>
          ref.read(apiProvider).read('/sessions/${widget.sessionId}/workspace', query: {'lang': lang}, auth: true),
      builder: (context, w) {
        final questions = (w['questions'] as List? ?? const []).cast<Map<String, dynamic>>();
        final asked = questions.isEmpty
            ? null
            : Panel(
                title: l.questionsAsked,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [for (final q in questions) Text('• ${q['text']}')],
                ),
              );
        if (w['shared'] != true) {
          return Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              ?asked,
              Notice(
                icon: Icons.visibility_off_outlined,
                message: l.notShared,
                action: l.refresh,
                onAction: () => setState(() => _version++),
              ),
            ],
          );
        }
        final chart = w['chart'] as Map<String, dynamic>;
        final h = chart['header'] as Map<String, dynamic>;
        final charts = chart['charts'] as Map<String, dynamic>;
        final birth = w['birth'] as Map<String, dynamic>;
        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            ?asked,
            Panel(
              title: '${w['name']}',
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    '${formatDate('${birth['birth_date']}', lang)} ${digits(_hourMinute(birth['birth_time']), lang)} · '
                    '${birth['place_name'] ?? ''}',
                  ),
                  if (h['time_unknown'] != true)
                    Text(
                      l.yourLagna(
                        signName(h['lagna_sign'] as int, lang),
                        digits((h['lagna_degree'] as num).toStringAsFixed(2), lang),
                      ),
                    ),
                  if (timeNote(context, h) case final note?) Text(note),
                  Text(
                    '${term('terms', 'moon_sign', lang)}: ${signName(h['moon_sign'] as int, lang)} · '
                    '${nakshatraName(h['nakshatra'] as int, lang)}',
                  ),
                  if (h['time_unknown'] != true) Text('${l.currentDasha}: ${dashaLabel(h['dasha'] as List, lang)}'),
                  if (h['time_unknown'] == true)
                    KundliChart(data: charts['moon'] as Map<String, dynamic>, lang: lang, title: l.moonChart)
                  else ...[
                    KundliChart(data: charts['d1'] as Map<String, dynamic>, lang: lang, title: l.lagnaChart),
                    KundliChart(data: charts['d9'] as Map<String, dynamic>, lang: lang, title: l.d9Chart),
                  ],
                ],
              ),
            ),
            // the points behind the choice of planets: for the astrologer only, never in the customer's report
            if ((w['focus_scores'] as List? ?? const []).isNotEmpty)
              Panel(
                title: l.focusScoresAstrologer,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    for (final f in (w['focus_scores'] as List).cast<Map<String, dynamic>>())
                      Text(
                        '${planetName(f['id'] as String, lang)} · ${l.score}: ${digits((f['score'] as num).round(), lang)}\n'
                        '${l.scoreFrom}: ${(f['reasons'] as List).cast<Map<String, dynamic>>().map((r) => '${r['label']} ${digits((r['points'] as num).round(), lang)}').join(', ')}',
                      ),
                  ],
                ),
              ),
            // the strength weighting behind the report's verdicts: for the astrologer only
            if ((w['strength_factors'] as List? ?? const []).isNotEmpty)
              Panel(
                title: l.strengthFactorsAstrologer,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    for (final f in (w['strength_factors'] as List).cast<Map<String, dynamic>>())
                      Text(_strengthLine(f, lang)),
                  ],
                ),
              ),
            // Jaimini rules not verified in the source text: for the astrologer only
            if (((w['jaimini_unverified'] as Map?)?['lines'] as List? ?? const []).isNotEmpty)
              Panel(
                title: (w['jaimini_unverified'] as Map)['title'] as String,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    for (final line in ((w['jaimini_unverified'] as Map)['lines'] as List).cast<String>())
                      Text('• $line'),
                  ],
                ),
              ),
            Panel(
              title: l.findings,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  for (final y in (chart['yogas'] as List).cast<Map<String, dynamic>>()) Text('• ${y['line']}'),
                  Text(
                    h['time_unknown'] == true ? l.houseScoreKeyNoTime : l.houseScoreKey,
                    style: context.text.bodySmall,
                  ),
                  for (final x in (chart['house_scores'] as List).cast<Map<String, dynamic>>())
                    Text('${digits(x['house'] as int, lang)}. ${x['line']} (${digits(x['score'] as num, lang)})'),
                ],
              ),
            ),
          ],
        );
      },
    );
  }
}

/// A planet's verdict with the factors behind it and their weights.
String _strengthLine(Map<String, dynamic> f, String lang) {
  final reasons = (f['reasons'] as List).cast<Map<String, dynamic>>();
  final factors = reasons.map((r) => '${r['label']} ${digits(r['points'] as num, lang)}').join(', ');
  return '${planetName(f['id'] as String, lang)} · ${f['verdict']}: $factors';
}

/// Notes only the astrologer reads.
class PrivateNotes extends ConsumerStatefulWidget {
  const PrivateNotes({super.key, required this.sessionId});

  final String sessionId;

  @override
  ConsumerState<PrivateNotes> createState() => _PrivateNotesState();
}

class _PrivateNotesState extends ConsumerState<PrivateNotes> with Busy, AutomaticKeepAliveClientMixin {
  final _text = TextEditingController();

  @override
  bool get wantKeepAlive => true;

  @override
  void initState() {
    super.initState();
    run(() async {
      final reply = await ref.read(apiProvider).read('/sessions/${widget.sessionId}/notes', auth: true);
      _text.text = '${reply['text']}';
    });
  }

  @override
  void dispose() {
    _text.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    super.build(context);
    final l = context.l;
    return Panel(
      title: l.privateNotes,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Semantics(
            label: l.privateNotes,
            child: TextField(buildCounter: localCounter, controller: _text, minLines: 4, maxLines: 12, maxLength: 4000),
          ),
          FilledButton(
            onPressed: busy
                ? null
                : () => run(() async {
                    final text = _text.text.trim();
                    if (text.isEmpty) return;
                    await ref.read(apiProvider).put('/sessions/${widget.sessionId}/notes', {'text': text});
                    toast(l.saved);
                  }),
            child: Text(l.save),
          ),
        ],
      ),
    );
  }
}

/// A finished (or refused) session: charges, transcript, summary, and what each side may still do.
class SessionRecord extends ConsumerStatefulWidget {
  const SessionRecord({super.key, required this.link});

  final ChatLink link;

  @override
  ConsumerState<SessionRecord> createState() => _SessionRecordState();
}

class _SessionRecordState extends ConsumerState<SessionRecord> with Busy {
  int _stars = 0;
  final _review = TextEditingController();
  final _summary = TextEditingController();

  String get _id => widget.link.id;

  @override
  void dispose() {
    _review.dispose();
    _summary.dispose();
    super.dispose();
  }

  Future<void> _post(String path, Object body, String done) => run(() async {
    await ref.read(apiProvider).write(path, body);
    await widget.link.refresh();
  }, done: done);

  Future<void> _withReason(String action, String title, String done) async {
    final reason = await askReason(context, title);
    if (reason != null) await _post('/sessions/$_id/$action', {'reason': reason}, done);
  }

  Future<void> _block() async {
    final l = context.l;
    if (await confirm(context, l.blockPerson, l.blockAsk, l.blockPerson)) {
      await _post('/blocks', {'session_id': _id}, l.blocked);
    }
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final view = widget.link.view!;
    final user = widget.link.side == 'user';
    final paid = (view['cost_paise'] as int? ?? 0) > 0;
    final dispute = view['dispute'] as Map<String, dynamic>?;
    final review = view['review'] as Map<String, dynamic>?;
    final reason = '${view['end_reason'] ?? (view['state'] == 'declined' ? 'declined' : 'other')}';
    var ending = lookup(l, 'endedBy_$reason');
    if (ending == l.somethingWrong) ending = l.endedBy_other;
    final ran = view['started_at'] != null;
    return PageBody(
      maxWidth: 700,
      children: [
        Panel(
          title: '${view['astrologer_name']} · ${day(view['created_at'], lang)}',
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(ending),
              Text('${l.billedTime}: ${clockText(view['billed_seconds'] as int? ?? 0, lang)}'),
              Text(
                '${l.runningCost}: ${money(view['cost_paise'], lang)} · ${perMinute(context, view['rate_paise'], lang)}',
              ),
              if (dispute != null) Text(disputeText(l, dispute, lang)),
            ],
          ),
        ),
        if (ran)
          Panel(
            title: l.summaryTitle,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text('${view['summary'] ?? l.noSummary}'),
                if (!user) ...[
                  const SizedBox(height: 8),
                  TextField(
                    buildCounter: localCounter,
                    controller: _summary,
                    minLines: 3,
                    maxLines: 10,
                    maxLength: 4000,
                    decoration: InputDecoration(labelText: l.writeSummary),
                  ),
                  for (final key in const ['summaryTemplateGuidance', 'summaryTemplateFollowUp'])
                    TextButton.icon(
                      icon: const Icon(Icons.notes, size: 18),
                      label: Text('${l.useTemplate}: ${lookup(l, key)}'),
                      onPressed: () => _summary.text = lookup(l, key),
                    ),
                  FilledButton(
                    onPressed: busy
                        ? null
                        : () {
                            final text = _summary.text.trim();
                            if (text.isNotEmpty) _post('/sessions/$_id/summary', {'text': text}, l.saved);
                          },
                    child: Text(l.sendSummary),
                  ),
                ],
              ],
            ),
          ),
        if (ran)
          Panel(
            title: l.transcript,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                if (widget.link.messages.isEmpty) Text(l.noMessages),
                for (final m in widget.link.messages.values)
                  MessageBubble(message: m, mine: m['sender'] == widget.link.side),
              ],
            ),
          ),
        if (user && paid)
          Panel(
            title: l.rateSession,
            child: review != null
                ? Text('${'★' * (review['stars'] as int)} · ${l.reviewSent}')
                : Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Wrap(
                        children: [
                          for (var i = 1; i <= 5; i++)
                            IconButton(
                              tooltip: l.starsN('$i'),
                              isSelected: _stars == i,
                              icon: Icon(i <= _stars ? Icons.star : Icons.star_border),
                              onPressed: () => setState(() => _stars = i),
                            ),
                        ],
                      ),
                      TextField(
                        buildCounter: localCounter,
                        controller: _review,
                        maxLength: 1000,
                        maxLines: 3,
                        minLines: 1,
                        decoration: InputDecoration(labelText: l.reviewText),
                      ),
                      FilledButton(
                        onPressed: _stars == 0 || busy
                            ? null
                            : () => _post('/sessions/$_id/review', {
                                'stars': _stars,
                                'text': _review.text.trim(),
                              }, l.reviewSent),
                        child: Text(l.sendReview),
                      ),
                    ],
                  ),
          ),
        if (!user && review != null && review['status'] == 'published')
          OutlinedButton(
            onPressed: () async {
              final text = await askReason(context, l.replyToReview, min: 1);
              if (text != null) await _post('/reviews/${review['id']}/reply', {'text': text}, l.saved);
            },
            child: Text(l.replyToReview),
          ),
        if (ref.watch(flagProvider('vastu')) && ref.watch(flagProvider('vastu_experts')))
          OutlinedButton.icon(
            onPressed: () => context.push('/vastu/shared/$_id'),
            icon: const Icon(Icons.home_work_outlined),
            label: Text(l.vastuSharedTitle),
          ),
        if (!user) PrivateNotes(sessionId: _id),
        // the astrologer keeps the chart for the summary window; the server decides
        if (!user && ran)
          ExpansionTile(
            title: Text(l.chartTab),
            children: [Workspace(sessionId: _id)],
          ),
        Panel(
          child: Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              OutlinedButton.icon(
                onPressed: () => _withReason('report', l.reportSession, l.reportSent),
                icon: const Icon(Icons.flag_outlined),
                label: Text(l.reportSession),
              ),
              if (user && paid && dispute == null)
                OutlinedButton.icon(
                  onPressed: () => _withReason('dispute', l.disputeSession, l.disputeSent),
                  icon: const Icon(Icons.currency_rupee),
                  label: Text(l.disputeSession),
                ),
              OutlinedButton.icon(onPressed: _block, icon: const Icon(Icons.block), label: Text(l.blockPerson)),
            ],
          ),
        ),
      ],
    );
  }
}
