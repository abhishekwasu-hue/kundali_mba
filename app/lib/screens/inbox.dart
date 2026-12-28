import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../generated/strings.g.dart';
import '../names.dart';
import '../state.dart';
import '../widgets/common.dart';
import 'money/common.dart';
import 'account.dart';
import 'pages.dart';

/// The server stores a code with parameters; the words are written here.
class InboxScreen extends ConsumerStatefulWidget {
  const InboxScreen({super.key});

  @override
  ConsumerState<InboxScreen> createState() => _InboxScreenState();
}

class _InboxScreenState extends ConsumerState<InboxScreen> with Busy {
  final _items = <Map<String, dynamic>>[];
  String? _cursor;
  late Future<void> _first = _load();

  Future<void> _load() async {
    final page = await ref.read(apiProvider).notifications(_cursor);
    _items.addAll((page['items'] as List).cast<Map<String, dynamic>>());
    _cursor = page['next_cursor'] as String?;
  }

  String _words(Map<String, dynamic> n, String lang) {
    final l = context.l;
    final params = (n['params'] as Map?) ?? const {};
    if (n['code'] == 'deletionScheduled') return l.deletionScheduled(day(params['delete_after'], lang));
    // payment notices say the amount, the date and the plan (change order 16, S4.2)
    final plan = lookup(l, '${params['plan']}');
    final amount = params['amount_paise'];
    if (amount is int && n['code'] == 'preDebitNotice') {
      return l.upd_in_preDebit(money(amount, lang), plan, day(params['at'], lang));
    }
    if (amount is int && n['code'] == 'paymentReceipt') {
      return l.upd_in_receipt(money(amount, lang), '${params['invoice_number']}');
    }
    if (params['at'] != null && n['code'] == 'renewalReminder') {
      return l.upd_in_renewal(plan, day(params['at'], lang));
    }
    String on() => formatDate('${params['on']}', lang);
    switch (n['code']) {
      case 'shraddhaReminder':
        return l.p17NoteShraddha(on());
      case 'sarvaPitruReminder':
        return l.p17NoteSarvaPitru(on());
      case 'familyReminder':
        return l.p17NoteFamily(on());
      case 'predictionDue':
        return l.p17NotePrediction;
    }
    final text = lookup(l, '${n['code']}');
    return text == l.somethingWrong ? l.otherMessage : text;
  }

  Future<void> _open(Map<String, dynamic> n) async {
    final api = ref.read(apiProvider);
    if (n['read_at'] == null && await run(() => api.markRead('${n['id']}'))) {
      setState(() => n['read_at'] = DateTime.now().toUtc().toIso8601String());
    }
    if (!mounted) return;
    final messageId = (n['params'] as Map?)?['message_id'];
    if (n['code'] == 'updateMessage' && messageId != null) context.push('/updates/$messageId');
    if (n['code'] == 'questionAnswered') context.push('/updates/questions');
    if (n['code'] == 'paymentReceipt') context.push('/invoices');
    // the invitation link keeps its route after "#"
    final invite = Uri.tryParse('${(n['params'] as Map?)?['invite_url']}')?.fragment ?? '';
    if (n['code'] == 'memberInvite' && invite.startsWith('/updates/invite/')) context.push(invite);
    if (const [
      'preDebitNotice',
      'renewalReminder',
      'renewalSkipped',
      'sampleEnding',
      'sampleEnded',
      'dataDeletionNotice',
    ].contains(n['code'])) {
      context.push('/updates');
    }
    final sessionId = (n['params'] as Map?)?['session_id'];
    if (sessionId != null) context.push('/consult/session/$sessionId');
    if (n['code'] == 'astrologerStatus' || n['code'] == 'interviewScheduled') context.push('/astrologer');
    final exportId = (n['params'] as Map?)?['export_id'];
    if (n['code'] == 'exportReady' && exportId != null) await api.prefs.setString('exportId', '$exportId');
    if (!mounted) return;
    if (n['code'] == 'exportReady' || n['code'] == 'deletionScheduled') context.push('/privacy-centre');
    if (n['code'] == 'ticketAnswered') context.push('/help/tickets/${(n['params'] as Map?)?['ticket_id']}');
    if (n['code'] == 'deletionCancelledByStaff') context.push('/privacy-centre');
    if (n['code'] == 'storageWithdrawn') context.push('/consents');
    if (n['code'] == 'shraddhaReminder' || n['code'] == 'sarvaPitruReminder') context.push('/family/ancestors');
    if (n['code'] == 'familyReminder') context.push('/family/board');
    if (n['code'] == 'predictionDue') context.push('/diary');
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.inbox,
      child: PageBody(
        maxWidth: 700,
        children: [
          FutureBuilder<void>(
            future: _first,
            builder: (context, snapshot) {
              if (snapshot.connectionState != ConnectionState.done) return const Skeleton(rows: 3);
              if (snapshot.hasError) {
                return Notice(
                  icon: Icons.cloud_off_outlined,
                  message: context.message(snapshot.error!),
                  action: l.retry,
                  onAction: () => setState(() => _first = _load()),
                );
              }
              if (_items.isEmpty) return Notice(icon: Icons.inbox_outlined, message: l.emptyInbox);
              return Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  for (final n in _items)
                    Card(
                      child: ListTile(
                        minTileHeight: 64,
                        leading: n['read_at'] == null
                            ? Icon(Icons.mark_email_unread, color: context.tokens.primary, semanticLabel: l.unread)
                            : const Icon(Icons.drafts_outlined),
                        title: Text(
                          _words(n, lang),
                          style: n['read_at'] == null ? context.text.titleSmall : context.text.bodyMedium,
                        ),
                        subtitle: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(day(n['created_at'], lang)),
                            if (n['params'] case {'rite_key': final String rite}
                                when n['code'] == 'shraddhaReminder' || n['code'] == 'sarvaPitruReminder')
                              TextButton(
                                onPressed: () => context.push('/rites/$rite/book'),
                                child: Text(l.p17BookShraddha),
                              ),
                          ],
                        ),
                        onTap: () => _open(n),
                      ),
                    ),
                  if (_cursor != null) TextButton(onPressed: busy ? null : () => run(_load), child: Text(l.loadMore)),
                ],
              );
            },
          ),
        ],
      ),
    );
  }
}

class NotificationSettingsScreen extends ConsumerStatefulWidget {
  const NotificationSettingsScreen({super.key});

  @override
  ConsumerState<NotificationSettingsScreen> createState() => _NotificationSettingsState();
}

class _NotificationSettingsState extends ConsumerState<NotificationSettingsScreen> with Busy {
  Map<String, dynamic>? _chosen;

  /// Shows the change at once and takes it back if the server refuses it.
  Future<void> _save(Map<String, dynamic> next) async {
    final before = _chosen;
    setState(() => _chosen = next);
    final ok = await run(
      () => ref.read(apiProvider).saveNotificationSettings({
        ...next,
        'utc_offset_minutes': DateTime.now().timeZoneOffset.inMinutes,
      }),
    );
    if (!ok && mounted) setState(() => _chosen = before);
  }

  Future<void> _pick(Map<String, dynamic> settings, String end) async {
    final quiet = settings['quiet_hours'] as Map;
    final now = (quiet[end] as String).split(':').map(int.parse).toList();
    final picked = await showTimePicker(
      context: context,
      initialTime: TimeOfDay(hour: now[0], minute: now[1]),
    );
    if (picked == null) return;
    String two(int n) => n.toString().padLeft(2, '0');
    await _save({
      ...settings,
      'quiet_hours': {...quiet, end: '${two(picked.hour)}:${two(picked.minute)}'},
    });
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.notificationSettings,
      child: PageBody(
        maxWidth: 700,
        children: [
          Loader<Map<String, dynamic>>(
            id: 'notification-settings',
            load: () async => _chosen = await ref.read(apiProvider).notificationSettings(),
            builder: (context, _) {
              final s = _chosen!;
              final categories = (s['categories'] as Map).cast<String, dynamic>();
              final quiet = s['quiet_hours'] as Map?;
              return Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Panel(
                    child: Column(
                      children: [
                        for (final c in categories.keys)
                          SwitchListTile(
                            contentPadding: EdgeInsets.zero,
                            title: Text(lookup(l, 'nc_$c')),
                            value: categories[c] == true,
                            onChanged: c == 'account' || busy
                                ? null
                                : (on) => _save({
                                    ...s,
                                    'categories': {...categories, c: on},
                                  }),
                          ),
                      ],
                    ),
                  ),
                  Panel(
                    child: Column(
                      children: [
                        SwitchListTile(
                          contentPadding: EdgeInsets.zero,
                          title: Text(l.quietHours),
                          subtitle: Text(l.quietHelp),
                          value: quiet != null,
                          onChanged: busy
                              ? null
                              : (on) => _save({
                                  ...s,
                                  'quiet_hours': on ? {'from': '22:00', 'to': '07:00'} : null,
                                }),
                        ),
                        if (quiet != null)
                          Wrap(
                            spacing: 8,
                            children: [
                              OutlinedButton(
                                onPressed: () => _pick(s, 'from'),
                                child: Text(l.quietFrom(digits('${quiet['from']}', lang))),
                              ),
                              OutlinedButton(
                                onPressed: () => _pick(s, 'to'),
                                child: Text(l.quietTo(digits('${quiet['to']}', lang))),
                              ),
                            ],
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
    );
  }
}
