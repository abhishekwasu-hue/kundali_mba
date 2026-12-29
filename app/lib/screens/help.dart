import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../generated/identity.g.dart';
import '../generated/strings.g.dart';
import '../state.dart';
import '../widgets/common.dart';
import 'account.dart';
import 'free/entry.dart';
import 'pages.dart';

/// Server page names and the string key of each title.
const legalPages = {
  'terms': 'legal_terms',
  'privacy': 'legal_privacy',
  'refunds': 'legal_refunds',
  'astrologer-terms': 'legal_astrologerTerms',
  'disclaimer': 'legal_disclaimer',
  'grievance': 'legal_grievance',
  'contact': 'legal_contact',
};

const _categories = ['account', 'payment', 'consultation', 'report', 'privacy', 'grievance', 'other'];

Widget _link(BuildContext context, String title, String path) =>
    ListTile(title: Text(title), trailing: const Icon(Icons.chevron_right), onTap: () => context.push(path));

/// FAQ, the legal pages and, with support switched on, the person's tickets.
class HelpScreen extends ConsumerWidget {
  const HelpScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final support = ref.watch(flagProvider('support'));
    return Shell(
      title: l.helpTitle,
      child: PageBody(
        maxWidth: 700,
        children: [
          if (support)
            Panel(
              child: Column(
                children: [_link(context, l.newTicket, '/help/new'), _link(context, l.myTickets, '/help/tickets')],
              ),
            ),
          if (support)
            Panel(
              title: l.faqTitle,
              child: Loader<Map<String, dynamic>>(
                id: lang,
                load: () => ref.read(apiProvider).read('/help', query: {'lang': lang}),
                builder: (context, data) => Column(
                  children: [
                    for (final item in (data['items'] as List).cast<Map<String, dynamic>>())
                      ExpansionTile(
                        title: Text(item['q'] as String),
                        childrenPadding: const EdgeInsets.fromLTRB(16, 0, 16, 12),
                        expandedAlignment: Alignment.centerLeft,
                        children: [Text(item['a'] as String)],
                      ),
                  ],
                ),
              ),
            ),
          Panel(
            title: l.legalTitle,
            child: Column(
              children: [for (final e in legalPages.entries) _link(context, lookup(l, e.value), '/legal/${e.key}')],
            ),
          ),
          Text('© $companyName', style: context.text.bodySmall),
        ],
      ),
    );
  }
}

/// A draft text from the server, with the owner's details filled in where they are known.
class LegalScreen extends ConsumerWidget {
  const LegalScreen({super.key, required this.page});

  final String page;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: lookup(l, legalPages[page] ?? ''),
      child: PageBody(
        maxWidth: 700,
        children: [
          Loader<Map<String, dynamic>>(
            id: '$page$lang',
            load: () => ref.read(apiProvider).read('/legal/$page', query: {'lang': lang}),
            builder: (context, data) => Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Card(
                  color: Theme.of(context).colorScheme.errorContainer,
                  child: Padding(padding: const EdgeInsets.all(12), child: Text(data['notice'] as String)),
                ),
                for (final s in (data['sections'] as List).cast<Map<String, dynamic>>())
                  Panel(title: s['heading'] as String, child: SelectableText(s['text'] as String)),
                Text('© ${data['company']}', style: context.text.bodySmall),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class TicketsScreen extends ConsumerWidget {
  const TicketsScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.myTickets,
      child: PageBody(
        maxWidth: 700,
        children: [
          Loader<Map<String, dynamic>>(
            id: lang,
            load: () => ref.read(apiProvider).read('/tickets', auth: true),
            builder: (context, data) {
              final items = (data['items'] as List).cast<Map<String, dynamic>>();
              if (items.isEmpty) {
                return Notice(
                  icon: Icons.support_agent_outlined,
                  message: l.noTickets,
                  action: l.newTicket,
                  onAction: () => context.push('/help/new'),
                );
              }
              return Panel(
                child: Column(
                  children: [
                    for (final t in items)
                      ListTile(
                        title: Text(t['subject'] as String),
                        subtitle: Text(
                          '${lookup(l, 'ticketCat_${t['category']}')} · ${lookup(l, 'ticketStatus_${t['status']}')} · '
                          '${day(t['updated_at'], lang)}',
                        ),
                        onTap: () => context.push('/help/tickets/${t['id']}'),
                      ),
                  ],
                ),
              );
            },
          ),
        ],
      ),
    );
  }
}

class NewTicketScreen extends ConsumerStatefulWidget {
  const NewTicketScreen({super.key});

  @override
  ConsumerState<NewTicketScreen> createState() => _NewTicketScreenState();
}

class _NewTicketScreenState extends ConsumerState<NewTicketScreen> with Busy {
  final _subject = TextEditingController();
  final _body = TextEditingController();
  String _category = 'other';
  bool _tried = false;

  @override
  void dispose() {
    _subject.dispose();
    _body.dispose();
    super.dispose();
  }

  Future<void> _send() async {
    final subject = _subject.text.trim(), body = _body.text.trim();
    if (subject.length < 3 || body.length < 3) {
      setState(() => _tried = true);
      return;
    }
    String? id;
    final sent = await run(() async {
      final reply = await ref.read(apiProvider).write('/tickets', {
        'category': _category,
        'subject': subject,
        'body': body,
      });
      id = reply['id'] as String;
    });
    if (sent && mounted) context.pushReplacement('/help/tickets/$id');
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    return Shell(
      title: l.newTicket,
      child: PageBody(
        maxWidth: 700,
        children: [
          Panel(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                DropdownButtonFormField<String>(
                  initialValue: _category,
                  decoration: InputDecoration(labelText: l.ticketCategory),
                  items: [
                    for (final c in _categories) DropdownMenuItem(value: c, child: Text(lookup(l, 'ticketCat_$c'))),
                  ],
                  onChanged: (v) => setState(() => _category = v!),
                ),
                const SizedBox(height: 12),
                TextField(
                  buildCounter: localCounter,
                  controller: _subject,
                  maxLength: 120,
                  textInputAction: TextInputAction.next,
                  onChanged: (_) {
                    if (_tried) setState(() {});
                  },
                  decoration: InputDecoration(
                    labelText: l.ticketSubject,
                    errorText: _tried && _subject.text.trim().length < 3 ? l.tooShort : null,
                  ),
                ),
                const SizedBox(height: 12),
                TextField(
                  buildCounter: localCounter,
                  controller: _body,
                  maxLength: 2000,
                  minLines: 4,
                  maxLines: 10,
                  onChanged: (_) {
                    if (_tried) setState(() {});
                  },
                  decoration: InputDecoration(
                    labelText: l.ticketMessage,
                    alignLabelWithHint: true,
                    errorText: _tried && _body.text.trim().length < 3 ? l.tooShort : null,
                  ),
                ),
                const SizedBox(height: 12),
                FilledButton(onPressed: busy ? null : _send, child: Text(l.ticketSend)),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class TicketScreen extends ConsumerStatefulWidget {
  const TicketScreen({super.key, required this.id});

  final String id;

  @override
  ConsumerState<TicketScreen> createState() => _TicketScreenState();
}

class _TicketScreenState extends ConsumerState<TicketScreen> with Busy {
  final _body = TextEditingController();
  int _round = 0;

  @override
  void dispose() {
    _body.dispose();
    super.dispose();
  }

  Future<void> _send() async {
    final body = _body.text.trim();
    if (body.isEmpty) return;
    if (await run(() => ref.read(apiProvider).write('/tickets/${widget.id}/messages', {'body': body}))) {
      _body.clear();
      setState(() => _round++);
    }
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.myTickets,
      child: PageBody(
        maxWidth: 700,
        children: [
          Loader<Map<String, dynamic>>(
            id: '${widget.id}$lang$_round',
            load: () => ref.read(apiProvider).read('/tickets/${widget.id}', auth: true),
            builder: (context, t) => Panel(
              title: t['subject'] as String,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Text('${lookup(l, 'ticketCat_${t['category']}')} · ${lookup(l, 'ticketStatus_${t['status']}')}'),
                  for (final m in (t['messages'] as List).cast<Map<String, dynamic>>())
                    ListTile(
                      contentPadding: EdgeInsets.zero,
                      title: Text(m['body'] as String),
                      subtitle: Text(
                        '${m['from_staff'] == true ? l.ticketFromUs : l.ticketFromYou} · ${day(m['at'], lang)}',
                      ),
                    ),
                ],
              ),
            ),
          ),
          Panel(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                TextField(
                  buildCounter: localCounter,
                  controller: _body,
                  maxLength: 2000,
                  minLines: 2,
                  maxLines: 6,
                  decoration: InputDecoration(labelText: l.ticketMessage, alignLabelWithHint: true),
                ),
                const SizedBox(height: 12),
                FilledButton(onPressed: busy ? null : _send, child: Text(l.ticketSend)),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
