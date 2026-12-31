import 'menu.dart' show isPartnerProvider;

import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';
import 'package:share_plus/share_plus.dart';

import '../api.dart';
import '../generated/strings.g.dart';
import '../names.dart';
import '../state.dart';
import '../widgets/common.dart';
import 'free/entry.dart';
import 'pages.dart';

/// Hands the export zip to the browser (download) or the phone (share sheet).
final saveFileProvider = Provider<Future<void> Function(Uint8List)>(
  (ref) => (bytes) async {
    await SharePlus.instance.share(
      ShareParams(
        files: [XFile.fromData(bytes, mimeType: 'application/zip')],
        fileNameOverrides: ['my-data.zip'],
        downloadFallbackEnabled: true,
      ),
    );
  },
);

/// A server time as day-month-year in the reader's digits.
String day(Object? iso, String lang) {
  final at = DateTime.tryParse('$iso')?.toLocal();
  return at == null ? '$iso' : digits('${at.day}/${at.month}/${at.year}', lang);
}

/// Email code, and phone code when the server has it switched on. Google and Apple need their SDKs and the
/// owner's client ids, so they have no button yet.
class SignInForm extends ConsumerStatefulWidget {
  const SignInForm({super.key, required this.onDone, this.askConsent = true});

  final VoidCallback onDone;

  /// False when an account only confirms itself again.
  final bool askConsent;

  @override
  ConsumerState<SignInForm> createState() => _SignInFormState();
}

class _SignInFormState extends ConsumerState<SignInForm> with Busy {
  final _who = TextEditingController();
  final _code = TextEditingController();
  bool _phone = false, _codeSent = false, _accepted = false, _missing = false;

  String _sentTo = '';
  Timer? _tick;
  int _wait = 0;

  @override
  void dispose() {
    _tick?.cancel();
    _who.dispose();
    _code.dispose();
    super.dispose();
  }

  /// A code can be asked for again after half a minute.
  void _startWait() {
    _tick?.cancel();
    _wait = 30;
    _tick = Timer.periodic(const Duration(seconds: 1), (timer) {
      if (--_wait <= 0) timer.cancel();
      setState(() {});
    });
  }

  Future<void> _resend() async {
    final api = ref.read(apiProvider);
    final sent = await run(() => _phone ? api.requestPhoneCode(_sentTo) : api.requestCode(_sentTo));
    if (sent && mounted) setState(_startWait);
  }

  void _change() => setState(() {
    _tick?.cancel();
    _codeSent = false;
    _code.clear();
  });

  Future<void> _submit() async {
    final l = context.l;
    final api = ref.read(apiProvider);
    if (widget.askConsent && !_accepted) {
      setState(() => _missing = true);
      return;
    }
    final who = _phone ? _who.text.replaceAll(RegExp(r'[\s-]'), '') : _who.text.trim();
    if (!RegExp(_phone ? r'^\+[1-9]\d{7,14}$' : r'^[^@\s]+@[^@\s]+\.[^@\s]{2,}$').hasMatch(who)) {
      toast(_phone ? l.badPhone : l.badEmail);
      return;
    }
    if (!_codeSent) {
      final sent = await run(() => _phone ? api.requestPhoneCode(who) : api.requestCode(who));
      if (sent && mounted) {
        setState(() {
          _codeSent = true;
          _sentTo = who;
          _startWait();
        });
      }
      return;
    }
    final code = westernDigits(_code.text.trim());
    if (!await run(() => _phone ? api.verifyPhone(who, code) : api.verifyCode(who, code))) return;
    if (mounted) ref.invalidate(isPartnerProvider);
    if (widget.askConsent) {
      // signed in already: if this record fails, the consent screen still shows it as not given
      await run(() async {
        await api.giveConsent('age');
        await api.giveConsent('privacy');
        await api.patchMe({'age_confirmed': true});
      });
    }
    if (mounted) widget.onDone();
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final features = (ref.watch(metaProvider).value?['features'] as List?) ?? const [];
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        TextField(
          key: ValueKey(_phone ? 'phone' : 'email'),
          controller: _who,
          enabled: !_codeSent,
          keyboardType: _phone ? TextInputType.phone : TextInputType.emailAddress,
          autofillHints: [_phone ? AutofillHints.telephoneNumber : AutofillHints.email],
          onSubmitted: (_) => _submit(),
          decoration: InputDecoration(labelText: _phone ? l.phoneNumber : l.email, errorMaxLines: 3),
        ),
        if (_codeSent) ...[
          const SizedBox(height: 8),
          Text(l.codeSentTo(_sentTo), style: context.text.bodySmall),
          const SizedBox(height: 8),
          TextField(
            controller: _code,
            autofocus: true,
            keyboardType: TextInputType.number,
            autofillHints: const [AutofillHints.oneTimeCode],
            onSubmitted: (_) => _submit(),
            decoration: InputDecoration(labelText: l.code),
          ),
          Wrap(
            alignment: WrapAlignment.spaceBetween,
            children: [
              TextButton(onPressed: busy ? null : _change, child: Text(_phone ? l.changeNumber : l.changeEmail)),
              TextButton(
                onPressed: busy || _wait > 0 ? null : _resend,
                child: Text(_wait > 0 ? l.resendCodeIn(digits(_wait, ref.watch(settingsProvider).lang)) : l.resendCode),
              ),
            ],
          ),
        ],
        if (widget.askConsent) ...[
          CheckboxListTile(
            contentPadding: EdgeInsets.zero,
            controlAffinity: ListTileControlAffinity.leading,
            value: _accepted,
            title: Text(l.acceptNotice),
            subtitle: _missing && !_accepted
                ? Text(l.needAccept, style: TextStyle(color: context.tokens.attention))
                : null,
            onChanged: (v) => setState(() => _accepted = v ?? false),
          ),
          Align(
            alignment: AlignmentDirectional.centerStart,
            child: TextButton(onPressed: () => context.push('/privacy'), child: Text(l.privacyNotice)),
          ),
        ],
        const SizedBox(height: 12),
        FilledButton(onPressed: busy ? null : _submit, child: Text(_codeSent ? l.verify : l.sendCode)),
        if (features.contains('signin_phone'))
          TextButton(
            onPressed: () => setState(() {
              _phone = !_phone;
              _tick?.cancel();
              _codeSent = false;
              _who.clear();
              _code.clear();
            }),
            child: Text(_phone ? l.signIn : l.signInWithPhone),
          ),
      ],
    );
  }
}

class SignInScreen extends ConsumerStatefulWidget {
  const SignInScreen({super.key});

  @override
  ConsumerState<SignInScreen> createState() => _SignInScreenState();
}

class _SignInScreenState extends ConsumerState<SignInScreen> with Busy {
  int _version = 0;

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final api = ref.read(apiProvider);
    return Shell(
      title: api.signedIn ? l.myAccount : l.signInTitle,
      child: PageBody(
        maxWidth: 700,
        children: [
          if (!api.signedIn)
            Panel(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Text(l.guestNote, style: context.text.bodySmall),
                  const SizedBox(height: 12),
                  SignInForm(onDone: () => setState(() => _version++)),
                ],
              ),
            )
          else
            Loader<Map<String, dynamic>>(
              id: '$_version',
              load: api.me,
              builder: (context, me) {
                // the old sign-in was refused and the app carried on as a guest
                if (!api.signedIn) return Panel(child: SignInForm(onDone: () => setState(() => _version++)));
                final who = me['email'] ?? me['phone'];
                final features = (ref.watch(metaProvider).value?['features'] as List?) ?? const [];
                return Panel(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Text(who == null ? l.signedIn : l.signedInAs('$who')),
                      if (me['phone'] == null && features.contains('signin_phone'))
                        _AddPhone(onDone: () => setState(() => _version++)),
                      const SizedBox(height: 16),
                      OutlinedButton(
                        onPressed: busy
                            ? null
                            : () async {
                                await run(api.signOut);
                                if (mounted) setState(() {});
                              },
                        child: Text(l.signOut),
                      ),
                      const SizedBox(height: 8),
                      for (final (icon, title, path) in [
                        if (features.contains('accounts')) (Icons.people_outline, l.profiles, '/profiles'),
                        (Icons.shield_outlined, l.privacyCentre, '/privacy-centre'),
                        (Icons.fact_check_outlined, l.consents, '/consents'),
                      ])
                        ListTile(
                          contentPadding: EdgeInsets.zero,
                          leading: Icon(icon),
                          title: Text(title),
                          trailing: const Icon(Icons.chevron_right),
                          onTap: () => context.push(path),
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

class _AddPhone extends ConsumerStatefulWidget {
  const _AddPhone({required this.onDone});

  final VoidCallback onDone;

  @override
  ConsumerState<_AddPhone> createState() => _AddPhoneState();
}

class _AddPhoneState extends ConsumerState<_AddPhone> with Busy {
  final _phone = TextEditingController();
  final _code = TextEditingController();
  bool _codeSent = false;

  @override
  void dispose() {
    _phone.dispose();
    _code.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final api = ref.read(apiProvider);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        const SizedBox(height: 16),
        Text(l.addPhone, style: context.text.titleSmall),
        const SizedBox(height: 8),
        TextField(
          controller: _phone,
          enabled: !_codeSent,
          keyboardType: TextInputType.phone,
          decoration: InputDecoration(labelText: l.phoneNumber),
        ),
        if (_codeSent) ...[
          const SizedBox(height: 12),
          TextField(
            controller: _code,
            keyboardType: TextInputType.number,
            decoration: InputDecoration(labelText: l.code),
          ),
        ],
        const SizedBox(height: 12),
        FilledButton(
          onPressed: busy
              ? null
              : () async {
                  final phone = _phone.text.replaceAll(RegExp(r'[\s-]'), '');
                  if (!_codeSent) {
                    if (await run(() => api.requestPhoneCode(phone))) setState(() => _codeSent = true);
                  } else if (await run(() => api.verifyPhone(phone, westernDigits(_code.text.trim()), link: true))) {
                    widget.onDone();
                  }
                },
          child: Text(_codeSent ? l.verify : l.sendCode),
        ),
      ],
    );
  }
}

/// Export and deletion.
class PrivacyCentreScreen extends ConsumerStatefulWidget {
  const PrivacyCentreScreen({super.key});

  @override
  ConsumerState<PrivacyCentreScreen> createState() => _PrivacyCentreScreenState();
}

class _PrivacyCentreScreenState extends ConsumerState<PrivacyCentreScreen> with Busy {
  String? _exportStatus;
  bool _signInAgain = false;
  int _version = 0;

  @override
  void onFailure(Object error) {
    if (error is ApiException && error.code == 'recentSignInNeeded') setState(() => _signInAgain = true);
    super.onFailure(error);
  }

  Future<void> _download() => run(() async {
    final api = ref.read(apiProvider);
    final found = await api.export(api.exportId!);
    if (found.zip != null) await ref.read(saveFileProvider)(found.zip!);
    if (mounted) setState(() => _exportStatus = found.status);
  });

  Future<void> _delete() async {
    final l = context.l;
    final api = ref.read(apiProvider);
    final signedIn = api.signedIn;
    if (!await confirm(context, l.deleteData, signedIn ? l.deleteAccountAsk : l.deleteConfirm, l.remove)) return;
    if (signedIn) {
      if (await run(api.requestDeletion)) setState(() => _version++);
    } else {
      await run(api.deleteGuestData, done: l.deleted);
    }
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final api = ref.read(apiProvider);
    Widget deletion(String? on) => Panel(
      title: api.signedIn ? l.deleteAccount : l.deleteData,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: on != null
            ? [
                Text(l.deletionScheduled(day(on, lang))),
                const SizedBox(height: 12),
                FilledButton(
                  onPressed: busy
                      ? null
                      : () async {
                          if (await run(api.cancelDeletion, done: l.deletionCancelled)) setState(() => _version++);
                        },
                  child: Text(l.cancelDeletion),
                ),
              ]
            : [
                Text(api.signedIn ? l.deleteAccountHelp : l.guestNote),
                const SizedBox(height: 12),
                OutlinedButton.icon(
                  onPressed: busy ? null : _delete,
                  icon: const Icon(Icons.delete_outline),
                  label: Text(api.signedIn ? l.deleteAccount : l.deleteData),
                ),
              ],
      ),
    );
    return Shell(
      title: l.privacyCentre,
      child: PageBody(
        maxWidth: 700,
        children: [
          if (_signInAgain)
            Panel(
              title: l.recentSignInNeeded,
              child: SignInForm(askConsent: false, onDone: () => setState(() => _signInAgain = false)),
            ),
          Panel(
            title: l.exportData,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(l.exportHelp),
                if (_exportStatus != null && _exportStatus != 'ready')
                  Text(_exportStatus == 'failed' ? l.exportFailed : l.exportPreparing),
                const SizedBox(height: 12),
                FilledButton.icon(
                  onPressed: busy
                      ? null
                      : () async {
                          if (await run(api.requestExport)) setState(() => _exportStatus = 'queued');
                        },
                  icon: const Icon(Icons.inventory_2_outlined),
                  label: Text(l.exportAsk),
                ),
                if (api.exportId != null)
                  TextButton.icon(
                    onPressed: busy ? null : _download,
                    icon: const Icon(Icons.download),
                    label: Text(l.exportDownload),
                  ),
              ],
            ),
          ),
          if (api.signedIn)
            Loader<Map<String, dynamic>>(
              id: '$_version',
              load: api.me,
              builder: (context, me) => deletion(me['delete_after'] as String?),
            )
          else
            deletion(null),
          TextButton(onPressed: () => context.push('/consents'), child: Text(l.consents)),
          TextButton(onPressed: () => context.push('/privacy'), child: Text(l.privacyNotice)),
        ],
      ),
    );
  }
}

/// What the person has agreed to; each can be given or withdrawn here.
class ConsentsScreen extends ConsumerStatefulWidget {
  const ConsentsScreen({super.key});

  @override
  ConsumerState<ConsentsScreen> createState() => _ConsentsScreenState();
}

class _ConsentsScreenState extends ConsumerState<ConsentsScreen> with Busy {
  // 'terms' is left out until there are terms to show
  static const _purposes = ['privacy', 'storage', 'improve', 'marketing'];
  int _version = 0;

  Future<void> _change(String purpose, bool on) async {
    final l = context.l;
    final api = ref.read(apiProvider);
    var erase = false;
    if (!on && purpose == 'storage') {
      final choice = await showDialog<bool>(
        context: context,
        builder: (dialog) => AlertDialog(
          title: Text(l.con_storage),
          content: Text(l.withdrawStorageAsk),
          actions: [
            TextButton(onPressed: () => Navigator.pop(dialog), child: Text(l.cancel)),
            TextButton(onPressed: () => Navigator.pop(dialog, true), child: Text(l.eraseStored)),
            FilledButton(onPressed: () => Navigator.pop(dialog, false), child: Text(l.keepData)),
          ],
        ),
      );
      if (choice == null) return;
      erase = choice;
    }
    if (await run(() => on ? api.giveConsent(purpose) : api.withdrawConsent(purpose, erase: erase))) {
      setState(() => _version++);
    }
  }

  Future<void> _erase() async {
    final l = context.l;
    if (!await confirm(context, l.eraseStored, l.eraseStoredAsk, l.remove)) return;
    await run(() => ref.read(apiProvider).withdrawConsent('storage', erase: true), done: l.deleted);
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final api = ref.read(apiProvider);
    return Shell(
      title: l.consents,
      child: PageBody(
        maxWidth: 700,
        children: [
          Text(l.consentsHelp),
          Loader<List<Map<String, dynamic>>>(
            id: '$_version',
            load: api.consents,
            builder: (context, items) {
              final given = {
                for (final c in items)
                  if (c['withdrawn_at'] == null) c['purpose'],
              };
              final withdrewStorage = !given.contains('storage') && items.any((c) => c['purpose'] == 'storage');
              return Panel(
                child: Column(
                  children: [
                    for (final p in [
                      ..._purposes,
                      // offered while the module is on; one already given can always be withdrawn
                      if (ref.watch(flagProvider('email_notices')) || given.contains('email_updates')) 'email_updates',
                      if (ref.watch(flagProvider('whatsapp')) || given.contains('whatsapp_updates')) 'whatsapp_updates',
                      if (ref.watch(flagProvider('assistant'))) 'ai_assistant',
                      if (ref.watch(flagProvider('whatsapp'))) 'whatsapp',
                    ])
                      SwitchListTile(
                        contentPadding: EdgeInsets.zero,
                        title: Text(lookup(l, 'con_$p')),
                        subtitle: Text(lookup(l, 'con_${p}_help')),
                        value: given.contains(p),
                        onChanged: busy ? null : (on) => _change(p, on),
                      ),
                    if (withdrewStorage)
                      OutlinedButton.icon(
                        onPressed: busy ? null : _erase,
                        icon: const Icon(Icons.delete_outline),
                        label: Text(l.eraseStored),
                      ),
                  ],
                ),
              );
            },
          ),
          TextButton(onPressed: () => context.push('/privacy'), child: Text(l.privacyNotice)),
        ],
      ),
    );
  }
}
