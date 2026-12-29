import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../api.dart';
import '../../generated/strings.g.dart';
import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../account.dart';
import '../free/entry.dart';
import '../money/common.dart';
import '../pages.dart';

/// Plan tier as the server names it, to the plan's name.
const tierNames = {'seva': 'planSeva', 'seva_plus': 'planSevaPlus', 'family': 'planFamily'};

/// The subscription and the messages sent for it.
class UpdatesScreen extends ConsumerStatefulWidget {
  const UpdatesScreen({super.key});

  @override
  ConsumerState<UpdatesScreen> createState() => _UpdatesState();
}

class _UpdatesState extends ConsumerState<UpdatesScreen> {
  int _version = 0;

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    return Shell(
      title: l.upd_title,
      child: PageBody(
        maxWidth: 700,
        children: [
          AccountGate(
            builder: (context) => Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Loader<Map<String, dynamic>>(
                  id: '$_version',
                  load: () => ref.read(apiProvider).read('/updates/subscription', auth: true),
                  builder: (context, reply) => _PlanPanel(reply, onChanged: () => setState(() => _version++)),
                ),
                Panel(
                  child: Column(
                    children: [
                      for (final (icon, title, path) in [
                        (Icons.tune, l.upd_settings, '/updates/settings'),
                        (Icons.help_outline, l.upd_questions, '/updates/questions'),
                        (Icons.group_outlined, l.upd_family, '/updates/family'),
                        (Icons.policy_outlined, l.upd_notice, '/updates/notice'),
                      ])
                        ListTile(
                          leading: Icon(icon),
                          title: Text(title),
                          trailing: const Icon(Icons.chevron_right),
                          onTap: () => context.push(path),
                        ),
                    ],
                  ),
                ),
                const _Messages(),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _PlanPanel extends ConsumerStatefulWidget {
  const _PlanPanel(this.reply, {required this.onChanged});

  final Map<String, dynamic> reply;
  final VoidCallback onChanged;

  @override
  ConsumerState<_PlanPanel> createState() => _PlanPanelState();
}

class _PlanPanelState extends ConsumerState<_PlanPanel> with Busy {
  String? _deleteAfter;
  bool _deletionCancelled = false, _signInAgain = false;

  @override
  void onFailure(Object error) {
    if (error is ApiException && error.code == 'recentSignInNeeded') setState(() => _signInAgain = true);
    super.onFailure(error);
  }

  /// [ask] is shown first: nothing that changes a payment happens on one tap.
  Future<void> _post(String path, {String? title, String? ask, String? done}) async {
    if (ask != null && !await confirm(context, title!, ask, title)) return;
    if (await run(() => ref.read(apiProvider).write(path, const {}), done: done)) widget.onChanged();
  }

  Future<void> _delete() async {
    final l = context.l;
    if (!await confirm(context, l.upd_deleteData, l.upd_deleteAsk, l.remove)) return;
    await run(() async {
      final reply = await ref.read(apiProvider).write('/updates/delete-data', const {});
      if (!mounted) return;
      setState(() {
        _deleteAfter = '${reply['delete_after']}';
        _deletionCancelled = false;
      });
    });
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final r = widget.reply;
    final plan = r['plan_id'];
    final debit = r['next_debit'] as Map?;
    final sample = r['sample'] as Map? ?? const {};
    final questions = r['questions'] as Map? ?? const {};
    final sampleEnds = DateTime.tryParse('${sample['ends_at']}');
    final stopping = r['cancel_at_period_end'] == true;
    final running = plan != null && r['status'] == 'active';
    final deleteAfter = _deletionCancelled ? null : _deleteAfter ?? r['delete_after'] as String?;
    return Panel(
      title: l.upd_plan,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          if (plan == null)
            Text(l.upd_noPlan)
          else
            Text(lookup(l, tierNames[r['tier']] ?? '${r['tier']}'), style: context.text.titleSmall),
          if (running && r['period_end'] != null)
            Text(stopping ? l.endsOn(longDay(r['period_end'], lang)) : l.renewsOn(longDay(r['period_end'], lang))),
          if (sampleEnds != null && sampleEnds.isAfter(DateTime.now()))
            Text(l.upd_sampleRunning(longDay(sample['ends_at'], lang))),
          if (debit != null) ...[
            const SizedBox(height: 8),
            if (debit['skip_requested'] == true)
              Text(l.upd_skipDone)
            else ...[
              Text(l.upd_nextDebit(money(debit['amount_paise'], lang), longDay(debit['at'], lang))),
              OutlinedButton(
                onPressed: busy ? null : () => _post('/updates/renewal/skip', title: l.upd_skip, ask: l.upd_skipAsk),
                child: Text(l.upd_skip),
              ),
            ],
          ],
          if ((questions['quota'] as int? ?? 0) > 0)
            Text(l.upd_questionsLeft(digits(questions['used'] as int, lang), digits(questions['quota'] as int, lang))),
          if ((running || debit != null) && !stopping) ...[
            const SizedBox(height: 8),
            OutlinedButton(
              onPressed: busy
                  ? null
                  : () => _post('/me/subscription/cancel', title: l.cancelSubscription, ask: l.cancelSubscriptionAsk),
              child: Text(l.cancelSubscription),
            ),
          ],
          if (sample['available'] == true) ...[
            const SizedBox(height: 8),
            Text(l.upd_sampleNote),
            FilledButton(onPressed: busy ? null : () => _post('/updates/sample'), child: Text(l.upd_sampleStart)),
          ],
          if (ref.watch(flagProvider('subscriptions')))
            TextButton(onPressed: () => context.push('/plans'), child: Text(l.plans)),
          if (_signInAgain) SignInForm(askConsent: false, onDone: () => setState(() => _signInAgain = false)),
          if (deleteAfter != null) ...[
            Text(l.upd_deleteOn(longDay(deleteAfter, lang))),
            OutlinedButton(
              onPressed: busy
                  ? null
                  : () async {
                      if (await run(() => ref.read(apiProvider).remove('/updates/delete-data'))) {
                        if (mounted) setState(() => _deletionCancelled = true);
                      }
                    },
              child: Text(l.upd_keepMine),
            ),
          ] else if (!running || stopping) ...[
            // apart from the buttons above, so that it is not taken for one of them
            const Divider(height: 32),
            Align(
              alignment: AlignmentDirectional.centerStart,
              child: TextButton.icon(
                style: TextButton.styleFrom(foregroundColor: context.tokens.textMuted),
                onPressed: busy ? null : _delete,
                icon: const Icon(Icons.delete_outline),
                label: Text(l.upd_deleteData),
              ),
            ),
          ],
        ],
      ),
    );
  }
}

class _Messages extends ConsumerStatefulWidget {
  const _Messages();

  @override
  ConsumerState<_Messages> createState() => _MessagesState();
}

class _MessagesState extends ConsumerState<_Messages> with Busy {
  final _items = <Map<String, dynamic>>[];
  String? _cursor;
  late Future<void> _first = _load();

  Future<void> _load() async {
    final page = await ref
        .read(apiProvider)
        .read('/updates/messages', query: _cursor == null ? null : {'cursor': _cursor!}, auth: true);
    _items.addAll((page['items'] as List).cast<Map<String, dynamic>>());
    _cursor = page['next_cursor'] as String?;
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Panel(
      title: l.upd_messages,
      child: FutureBuilder<void>(
        future: _first,
        builder: (context, snapshot) {
          if (snapshot.connectionState != ConnectionState.done) return const Skeleton(rows: 2);
          if (snapshot.hasError) {
            return Notice(
              icon: Icons.cloud_off_outlined,
              message: context.message(snapshot.error!),
              action: l.retry,
              onAction: () => setState(() => _first = _load()),
            );
          }
          if (_items.isEmpty) return Text(l.upd_noMessages);
          return Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              for (final m in _items)
                ListTile(
                  contentPadding: EdgeInsets.zero,
                  leading: m['read_at'] == null
                      ? Icon(Icons.mark_email_unread, color: context.tokens.primary, semanticLabel: l.unread)
                      : const Icon(Icons.drafts_outlined),
                  title: Text('${m['title']}'),
                  subtitle: Text(longDay(m['send_on'], lang)),
                  onTap: () {
                    setState(() => m['read_at'] ??= DateTime.now().toUtc().toIso8601String());
                    context.push('/updates/${m['id']}');
                  },
                ),
              if (_cursor != null) TextButton(onPressed: busy ? null : () => run(_load), child: Text(l.loadMore)),
            ],
          );
        },
      ),
    );
  }
}

/// One message in full: the page its link opens. Health and relationship details appear only here and in email.
class UpdateMessageScreen extends ConsumerWidget {
  const UpdateMessageScreen({super.key, required this.id});

  final String id;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.upd_title,
      back: '/updates',
      child: PageBody(
        maxWidth: 700,
        children: [
          AccountGate(
            builder: (context) => Loader<Map<String, dynamic>>(
              id: id,
              load: () => ref.read(apiProvider).read('/updates/messages/${Uri.encodeComponent(id)}', auth: true),
              builder: (context, m) => Panel(
                title: '${m['title']}',
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Text(longDay(m['send_on'], lang), style: context.text.bodySmall),
                    for (final b in (m['blocks'] as List).cast<Map<String, dynamic>>()) ...[
                      const SizedBox(height: 12),
                      if ('${b['heading'] ?? ''}'.isNotEmpty)
                        Semantics(header: true, child: Text('${b['heading']}', style: context.text.titleSmall)),
                      Text('${b['text']}', style: b['part'] == 'disclaimer' ? context.text.bodySmall : null),
                      if ('${b['source'] ?? ''}'.isNotEmpty)
                        Text(l.upd_source('${b['source']}'), style: context.text.bodySmall),
                    ],
                  ],
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}

/// The DPDP notice of the subscription service: what is kept, why, how long, whom to write to, and the rights.
class NoticeSections extends StatelessWidget {
  const NoticeSections(this.notice, {super.key});

  final Map<String, dynamic> notice;

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      for (final s in (notice['sections'] as List).cast<Map<String, dynamic>>()) ...[
        const SizedBox(height: 12),
        Semantics(header: true, child: Text('${s['heading']}', style: context.text.titleSmall)),
        Text('${s['text']}'),
      ],
    ],
  );
}

class UpdatesNoticeScreen extends ConsumerWidget {
  const UpdatesNoticeScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.upd_notice,
      back: '/updates',
      child: PageBody(
        maxWidth: 700,
        children: [
          Loader<Map<String, dynamic>>(
            id: lang,
            load: () => ref.read(apiProvider).read('/updates/notice', query: {'lang': lang}, auth: true),
            builder: (context, notice) => Panel(child: NoticeSections(notice)),
          ),
        ],
      ),
    );
  }
}
