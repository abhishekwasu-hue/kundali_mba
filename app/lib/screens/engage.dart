import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';
import 'package:share_plus/share_plus.dart';

import '../generated/strings.g.dart';
import '../names.dart';
import '../state.dart';
import '../widgets/common.dart';
import '../widgets/error_notice.dart';
import '../widgets/factor_card.dart';
import 'consult/common.dart';
import 'money/common.dart' show AccountGate;
import 'pages.dart';
import 'share_text.dart';
import 'trust/trust.dart';

/// Hands a picture to the browser (download) or the phone (share sheet).
final shareImageProvider = Provider<Future<void> Function(Uint8List)>(
  (ref) => (bytes) async {
    await SharePlus.instance.share(
      ShareParams(
        files: [XFile.fromData(bytes, mimeType: 'image/png')],
        fileNameOverrides: ['kundli.png'],
        downloadFallbackEnabled: true,
      ),
    );
  },
);

/// The horoscope of a moon sign as a picture: it holds no personal detail.
class ShareHoroscope extends ConsumerStatefulWidget {
  const ShareHoroscope({super.key, required this.sign, required this.lang});

  final int sign;
  final String lang;

  @override
  ConsumerState<ShareHoroscope> createState() => _ShareHoroscopeState();
}

class _ShareHoroscopeState extends ConsumerState<ShareHoroscope> with Busy {
  @override
  Widget build(BuildContext context) => OutlinedButton.icon(
    onPressed: busy
        ? null
        : () => run(() async {
            final bytes = await ref
                .read(apiProvider)
                .download('/share/horoscope/${widget.sign}.png', query: {'lang': widget.lang}, auth: false);
            await ref.read(shareImageProvider)(bytes);
          }),
    icon: const Icon(Icons.share_outlined),
    label: Text(context.l.shareCard),
  );
}

/// The birth chart as a picture. A name or birth detail is put on it only when the user picks that.
class ShareChart extends ConsumerStatefulWidget {
  const ShareChart({super.key, required this.id});

  final String id;

  @override
  ConsumerState<ShareChart> createState() => _ShareChartState();
}

class _ShareChartState extends ConsumerState<ShareChart> with Busy {
  Future<void> _share() async {
    final l = context.l;
    final details = await showDialog<String>(
      context: context,
      builder: (dialog) => SimpleDialog(
        title: Text(l.shareWhat),
        children: [
          for (final (value, label) in [('none', l.shareChartOnly), ('name', l.shareName), ('birth', l.shareBirth)])
            SimpleDialogOption(onPressed: () => Navigator.pop(dialog, value), child: Text(label)),
        ],
      ),
    );
    if (details == null || !mounted) return;
    await run(() async {
      final bytes = await ref
          .read(apiProvider)
          .download(
            '/share/chart/${widget.id}.png',
            query: {'lang': ref.read(settingsProvider).lang, 'details': details},
          );
      await ref.read(shareImageProvider)(bytes);
    });
  }

  @override
  Widget build(BuildContext context) => OutlinedButton.icon(
    onPressed: busy ? null : _share,
    icon: const Icon(Icons.share_outlined),
    label: Text(context.l.shareCard),
  );
}

/// "Ask about my kundli": labelled as automated, with the next step to an astrologer when that is on.
class AskScreen extends ConsumerStatefulWidget {
  const AskScreen({super.key, required this.id});

  final String id;

  @override
  ConsumerState<AskScreen> createState() => _AskState();
}

class _AskState extends ConsumerState<AskScreen> with Busy {
  final _text = TextEditingController();
  List<String> _choices = const [];
  Map<String, dynamic>? _status;
  List<Map<String, dynamic>> _items = [];
  Object? _error;
  bool _short = false;

  String get _path => '/profiles/${widget.id}/ask';

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void dispose() {
    _text.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    setState(() => _error = null);
    try {
      final reply = await ref.read(apiProvider).read(_path, auth: true);
      if (!mounted) return;
      setState(() {
        _status = reply;
        _items = (reply['items'] as List).cast<Map<String, dynamic>>();
      });
    } catch (e) {
      if (mounted) setState(() => _error = e);
    }
  }

  Future<void> _ask([String? topic]) async {
    final text = _text.text.trim();
    if (text.length < 3) {
      setState(() => _short = true);
      return;
    }
    final api = ref.read(apiProvider);
    final lang = ref.read(settingsProvider).lang;
    await run(() async {
      final reply = await api.write(_path, {'text': text, 'lang': lang, 'topic': ?topic});
      if (!mounted) return;
      setState(() {
        _status = reply;
        _choices = (reply['choices'] as List).cast<String>();
        if (reply['answer'] != null) {
          _items = [reply, ..._items];
          _text.clear();
        }
      });
    });
  }

  Future<void> _consent(bool on) async {
    final api = ref.read(apiProvider);
    if (await run(() => on ? api.giveConsent('ai_assistant') : api.withdrawConsent('ai_assistant'))) {
      await _load();
    }
  }

  Future<void> _clear() async {
    final l = context.l;
    if (!await confirm(context, l.askClear, l.askClear, l.remove)) return;
    if (await run(() => ref.read(apiProvider).remove(_path))) await _load();
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final status = _status;
    return Shell(
      title: l.askTitle,
      back: '/profiles/${widget.id}',
      child: PageBody(
        maxWidth: 700,
        children: [
          Text(l.askAutomated),
          const SizedBox(height: 12),
          if (_error != null)
            ErrorNotice(error: _error!, onRetry: _load)
          else if (status == null)
            const Skeleton(rows: 3)
          else ...[
            if (status['ai_available'] == true)
              SwitchListTile(
                contentPadding: EdgeInsets.zero,
                title: Text(l.askAiConsent),
                subtitle: Text(l.askAiConsentHelp),
                value: status['ai_consent'] == true,
                onChanged: busy ? null : _consent,
              ),
            TextField(
              buildCounter: localCounter,
              controller: _text,
              maxLength: 300,
              minLines: 2,
              maxLines: 4,
              decoration: InputDecoration(labelText: l.askHint, errorText: _short ? l.questionTooShort : null),
              onChanged: (_) {
                if (_choices.isNotEmpty || _short) {
                  setState(() {
                    _choices = const [];
                    _short = false;
                  });
                }
              },
            ),
            Text(
              l.askRemaining(digits('${status['remaining']}', ref.watch(settingsProvider).lang)),
              style: context.text.bodySmall,
            ),
            const SizedBox(height: 8),
            FilledButton(onPressed: busy ? null : _ask, child: Text(l.askSend)),
            if (_choices.isNotEmpty) ...[
              const SizedBox(height: 12),
              Text(l.askChoose),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: [
                  for (final topic in _choices)
                    ActionChip(label: Text(lookup(l, 'topic_$topic')), onPressed: busy ? null : () => _ask(topic)),
                ],
              ),
            ],
            const SizedBox(height: 16),
            if (_items.firstOrNull?['source'] == 'care') const WellbeingCard(),
            for (final item in _items)
              Panel(
                title: '${item['question']}',
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    for (final p in (item['answer'] as List).cast<String>())
                      Padding(padding: const EdgeInsets.only(bottom: 8), child: Text(p)),
                    // the guidance is in the language of the answer, and so are its headings
                    Localizations.override(
                      context: context,
                      locale: Locale('${item['lang'] ?? Localizations.localeOf(context).languageCode}'),
                      child: Builder(
                        builder: (context) => Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: FactorCardView.beneath(item['cards'], item['notes']),
                        ),
                      ),
                    ),
                    if (!const {'care', 'withheld'}.contains(item['source']))
                      Text(item['source'] == 'ai' ? l.askByAi : l.askByRules, style: context.text.bodySmall),
                  ],
                ),
              ),
            if (consultOpen(ref))
              OutlinedButton.icon(
                onPressed: () => context.push('/consult'),
                icon: const Icon(Icons.support_agent_outlined),
                label: Text(l.askAstrologer),
              ),
            if (_items.isNotEmpty) TextButton(onPressed: busy ? null : _clear, child: Text(l.askClear)),
            Text(l.disclaimer, style: context.text.bodySmall, textAlign: TextAlign.center),
          ],
        ],
      ),
    );
  }
}

/// The user's own code, how many joined with it, and a place to enter a friend's code.
class ReferralScreen extends ConsumerStatefulWidget {
  const ReferralScreen({super.key});

  @override
  ConsumerState<ReferralScreen> createState() => _ReferralState();
}

class _ReferralState extends ConsumerState<ReferralScreen> with Busy {
  final _code = TextEditingController();
  int _version = 0;

  @override
  void dispose() {
    _code.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final api = ref.read(apiProvider);
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.referTitle,
      child: PageBody(
        maxWidth: 700,
        children: [
          Text(l.referHelp),
          AccountGate(
            builder: (context) => Loader<Map<String, dynamic>>(
              id: '$_version',
              load: () => api.read('/me/referral', auth: true),
              builder: (context, data) => Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Card(
                    child: ListTile(
                      title: SelectableText('${data['code']}', style: context.text.headlineMedium),
                      subtitle: Text(l.referJoined(digits('${data['joined']}', lang))),
                      trailing: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          IconButton(
                            tooltip: MaterialLocalizations.of(context).copyButtonLabel,
                            icon: const Icon(Icons.copy),
                            onPressed: () async {
                              await Clipboard.setData(ClipboardData(text: '${data['code']}'));
                              if (mounted) toast(l.copied);
                            },
                          ),
                          IconButton(
                            tooltip: l.shareCode,
                            icon: const Icon(Icons.share_outlined),
                            onPressed: () => ref.read(shareTextProvider)(l.shareCodeText('${data['code']}')),
                          ),
                        ],
                      ),
                    ),
                  ),
                  if (data['used_a_code'] != true) ...[
                    TextField(
                      buildCounter: localCounter,
                      controller: _code,
                      maxLength: 12,
                      textCapitalization: TextCapitalization.characters,
                      decoration: InputDecoration(labelText: l.referEnter),
                    ),
                    FilledButton(
                      onPressed: busy
                          ? null
                          : () async {
                              final ok = await run(
                                () async => api.write('/me/referral/claim', {'code': _code.text.trim()}),
                                done: l.referDone,
                              );
                              if (ok) setState(() => _version++);
                            },
                      child: Text(l.referApply),
                    ),
                  ],
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}
