import 'dart:math';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../state.dart';
import '../../widgets/common.dart';
import '../free/entry.dart';
import '../money/common.dart';
import '../pages.dart';
import '../../names.dart';
import 'hub.dart';

/// Each family member is asked for their own consent (a child: the parent's) before anything is sent about them.
class UpdateFamilyScreen extends ConsumerStatefulWidget {
  const UpdateFamilyScreen({super.key});

  @override
  ConsumerState<UpdateFamilyScreen> createState() => _FamilyState();
}

class _FamilyState extends ConsumerState<UpdateFamilyScreen> with Busy {
  int _version = 0;

  Future<(List<Map<String, dynamic>>, Map<String, Map>)> _load() async {
    final api = ref.read(apiProvider);
    final profiles = await api.profiles();
    final family = await api.read('/updates/family', auth: true);
    return (
      profiles.where((p) => p['relation'] != 'self').toList(),
      {for (final m in (family['items'] as List).cast<Map<String, dynamic>>()) '${m['profile_id']}': m},
    );
  }

  Future<void> _add(Map<String, dynamic> profile) async {
    final body = await showDialog<Map<String, dynamic>>(
      context: context,
      builder: (_) => _MemberDialog('${profile['name']}'),
    );
    if (body == null || !mounted) return;
    final done = body['is_minor'] == true ? null : context.l.upd_inviteSent;
    final sent = await run(() => ref.read(apiProvider).put('/updates/family/${profile['id']}', body), done: done);
    if (sent && mounted) setState(() => _version++);
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    String status(Object? s) => switch (s) {
      'active' => l.upd_memberActive,
      'declined' => l.upd_memberDeclined,
      'withdrawn' => l.upd_memberWithdrawn,
      _ => l.upd_memberInvited,
    };
    return Shell(
      title: l.upd_family,
      back: '/updates',
      child: PageBody(
        maxWidth: 700,
        children: [
          AccountGate(
            builder: (context) => Loader<(List<Map<String, dynamic>>, Map<String, Map>)>(
              id: '$_version',
              load: _load,
              builder: (context, data) {
                final (profiles, members) = data;
                if (profiles.isEmpty) {
                  return Notice(
                    icon: Icons.group_outlined,
                    message: l.upd_noMembers,
                    action: l.upd_addKundli,
                    onAction: () async {
                      await context.push('/profiles/new');
                      if (mounted) setState(() => _version++);
                    },
                  );
                }
                return Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    for (final p in profiles)
                      Panel(
                        title: '${p['name']}',
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: [
                            if (members['${p['id']}'] case final member?) Text(status(member['status'])),
                            if (!members.containsKey('${p['id']}') ||
                                const ['declined', 'withdrawn'].contains(members['${p['id']}']!['status']))
                              FilledButton(onPressed: busy ? null : () => _add(p), child: Text(l.upd_memberAdd)),
                            if (members.containsKey('${p['id']}'))
                              TextButton(
                                onPressed: busy
                                    ? null
                                    : () async {
                                        if (await run(
                                          () => ref.read(apiProvider).remove('/updates/family/${p['id']}'),
                                        )) {
                                          setState(() => _version++);
                                        }
                                      },
                                child: Text(l.remove),
                              ),
                          ],
                        ),
                      ),
                  ],
                );
              },
            ),
          ),
        ],
      ),
    );
  }
}

class _MemberDialog extends StatefulWidget {
  const _MemberDialog(this.name);

  final String name;

  @override
  State<_MemberDialog> createState() => _MemberDialogState();
}

class _MemberDialogState extends State<_MemberDialog> {
  final _contact = TextEditingController();
  final _parent = TextEditingController();
  final _relation = TextEditingController();
  bool _permission = false, _minor = false;

  @override
  void dispose() {
    _contact.dispose();
    _parent.dispose();
    _relation.dispose();
    super.dispose();
  }

  bool get _ready =>
      _permission &&
      (_minor ? _parent.text.trim().isNotEmpty && _relation.text.trim().isNotEmpty : _contact.text.trim().isNotEmpty);

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    TextField field(TextEditingController c, String label, String key) => TextField(
      key: ValueKey(key),
      controller: c,
      decoration: InputDecoration(labelText: label),
      onChanged: (_) => setState(() {}),
    );
    return AlertDialog(
      title: Text(widget.name),
      content: SingleChildScrollView(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            CheckboxListTile(
              contentPadding: EdgeInsets.zero,
              title: Text(l.upd_memberMinor),
              value: _minor,
              onChanged: (v) => setState(() => _minor = v ?? false),
            ),
            if (_minor) ...[
              field(_parent, l.upd_parentName, 'parent'),
              const SizedBox(height: 8),
              field(_relation, l.upd_parentRelation, 'parentRelation'),
              const SizedBox(height: 8),
              Text(l.upd_parentNote),
            ] else
              field(_contact, l.upd_memberContact, 'contact'),
            CheckboxListTile(
              key: const ValueKey('permission'),
              contentPadding: EdgeInsets.zero,
              title: Text(l.upd_memberPermission),
              value: _permission,
              onChanged: (v) => setState(() => _permission = v ?? false),
            ),
          ],
        ),
      ),
      actions: [
        TextButton(onPressed: () => Navigator.pop(context), child: Text(l.cancel)),
        FilledButton(
          onPressed: !_ready
              ? null
              : () => Navigator.pop(context, <String, dynamic>{
                  'permission': true,
                  'is_minor': _minor,
                  if (!_minor) 'contact': _contact.text.trim(),
                  if (_minor) 'parent_name': _parent.text.trim(),
                  if (_minor) 'parent_relation': _relation.text.trim(),
                }),
          child: Text(l.save),
        ),
      ],
    );
  }
}

/// The member's own page, opened from the invitation link: the notice, then an unticked box.
class InviteScreen extends ConsumerStatefulWidget {
  const InviteScreen({super.key, required this.token});

  final String token;

  @override
  ConsumerState<InviteScreen> createState() => _InviteState();
}

class _InviteState extends ConsumerState<InviteScreen> with Busy {
  bool _agreed = false, _done = false, _withdrawn = false, _codeSent = false;
  final _code = TextEditingController();

  String get _path => '/updates/invites/${Uri.encodeComponent(widget.token)}';

  Future<(Map<String, dynamic>, Map<String, dynamic>)> _load(String lang) async {
    final api = ref.read(apiProvider);
    return (await api.read('/updates/notice', query: {'lang': lang}, auth: true), await api.read(_path, auth: true));
  }

  @override
  void dispose() {
    _code.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.upd_inviteTitle,
      back: '/',
      child: PageBody(
        maxWidth: 700,
        children: [
          if (_withdrawn)
            Notice(icon: Icons.check_circle_outline, message: l.upd_inviteWithdrawn)
          else if (_done)
            Column(
              children: [
                Notice(icon: Icons.check_circle_outline, message: l.upd_inviteDone),
                Text(l.upd_inviteKeep, textAlign: TextAlign.center),
              ],
            )
          else
            Loader<(Map<String, dynamic>, Map<String, dynamic>)>(
              id: lang,
              load: () => _load(lang),
              builder: (context, data) {
                final (notice, invite) = data;
                return Panel(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Text(l.upd_inviteBy('${invite['invited_by']}', '${invite['about']}')),
                      NoticeSections(notice),
                      CheckboxListTile(
                        contentPadding: EdgeInsets.zero,
                        controlAffinity: ListTileControlAffinity.leading,
                        title: Text(l.upd_inviteAgree('${invite['invited_by']}')),
                        value: _agreed,
                        onChanged: (v) => setState(() => _agreed = v ?? false),
                      ),
                      OutlinedButton(
                        onPressed: busy
                            ? null
                            : () async {
                                final sent = await run(
                                  () => ref.read(apiProvider).write('$_path/code', const {}),
                                  done: l.upd_codeSent,
                                );
                                if (sent && mounted) setState(() => _codeSent = true);
                              },
                        child: Text(l.upd_sendCode),
                      ),
                      if (_codeSent)
                        TextField(
                          buildCounter: localCounter,
                          key: const ValueKey('code'),
                          controller: _code,
                          keyboardType: TextInputType.number,
                          maxLength: 6,
                          decoration: InputDecoration(labelText: l.upd_inviteCode),
                          onChanged: (_) => setState(() {}),
                        ),
                      FilledButton(
                        onPressed: !_agreed || _code.text.trim().length != 6 || busy
                            ? null
                            : () async {
                                final sent = await run(
                                  () => ref.read(apiProvider).write(_path, {
                                    'consent': true,
                                    'version': notice['version'],
                                    'code': _code.text.trim(),
                                  }),
                                );
                                if (sent && mounted) setState(() => _done = true);
                              },
                        child: Text(l.agree),
                      ),
                    ],
                  ),
                );
              },
            ),
          if (!_withdrawn)
            TextButton(
              onPressed: busy
                  ? null
                  : () async {
                      final sent = await run(() => ref.read(apiProvider).write(_path, const {'consent': false}));
                      if (sent && mounted) setState(() => _withdrawn = true);
                    },
              child: Text(l.upd_inviteWithdraw),
            ),
        ],
      ),
    );
  }
}

/// Written questions of the plan year, and a new one.
class UpdateQuestionsScreen extends ConsumerStatefulWidget {
  const UpdateQuestionsScreen({super.key});

  @override
  ConsumerState<UpdateQuestionsScreen> createState() => _QuestionsState();
}

class _QuestionsState extends ConsumerState<UpdateQuestionsScreen> with Busy {
  final _text = TextEditingController();

  /// One key for one question: sending it again after a lost reply counts it once.
  (String, String)? _sending;
  int _version = 0;

  @override
  void dispose() {
    _text.dispose();
    super.dispose();
  }

  Future<void> _ask() async {
    final text = _text.text.trim();
    if (text.isEmpty) return;
    if (_sending?.$1 != text) {
      _sending = (text, 'q-${DateTime.now().microsecondsSinceEpoch}-${Random().nextInt(1000000000)}');
    }
    if (!await run(() => ref.read(apiProvider).order('/updates/questions', {'text': text}, _sending!.$2))) return;
    if (!mounted) return;
    _text.clear();
    setState(() {
      _sending = null;
      _version++;
    });
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.upd_questions,
      back: '/updates',
      child: PageBody(
        maxWidth: 700,
        children: [
          AccountGate(
            builder: (context) => Loader<Map<String, dynamic>>(
              id: '$_version',
              load: () => ref.read(apiProvider).read('/updates/questions', auth: true),
              builder: (context, reply) {
                final quota = reply['quota'] as int? ?? 0, used = reply['used'] as int? ?? 0;
                return Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Panel(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          Text(l.upd_questionsLeft(digits(used, lang), digits(quota, lang))),
                          if (quota == 0) ...[
                            const SizedBox(height: 8),
                            Text(l.upd_noQuestions),
                            if (ref.watch(flagProvider('subscriptions')))
                              TextButton(onPressed: () => context.push('/plans'), child: Text(l.seePlans)),
                          ],
                          if (used < quota) ...[
                            const SizedBox(height: 8),
                            TextField(
                              buildCounter: localCounter,
                              controller: _text,
                              maxLength: 500,
                              minLines: 2,
                              maxLines: 6,
                              decoration: InputDecoration(labelText: l.upd_askHint),
                            ),
                            FilledButton(onPressed: busy ? null : _ask, child: Text(l.upd_ask)),
                          ],
                        ],
                      ),
                    ),
                    for (final q in (reply['items'] as List).cast<Map<String, dynamic>>())
                      Panel(
                        title: '${q['question']}',
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: [
                            if (q['status'] == 'queued_review')
                              Text(l.upd_answerWaiting)
                            else if (q['status'] == 'failed')
                              Text(l.upd_answerFailed)
                            else ...[
                              Text('${q['answer']}'),
                              const SizedBox(height: 8),
                              Text(
                                q['answered_by'] == 'astrologer' ? l.upd_answerAstrologer : l.upd_answerEngine,
                                style: context.text.bodySmall,
                              ),
                            ],
                            Text(longDay(q['created_at'], lang), style: context.text.bodySmall),
                          ],
                        ),
                      ),
                  ],
                );
              },
            ),
          ),
        ],
      ),
    );
  }
}
