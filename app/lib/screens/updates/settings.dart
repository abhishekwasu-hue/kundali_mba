import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../generated/strings.g.dart';
import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../account.dart';
import '../free/entry.dart';
import '../money/common.dart';
import '../pages.dart';

const updateTopics = ['career', 'business', 'money', 'family', 'health_routine', 'education', 'property'];

/// Which consent a channel needs, and the module that must be on for the channel to be offered.
const _channels = {
  'app': (null, null),
  'email': ('email_updates', 'email_notices'),
  'whatsapp': ('whatsapp_updates', 'whatsapp'),
};

class UpdateSettingsScreen extends ConsumerStatefulWidget {
  const UpdateSettingsScreen({super.key});

  @override
  ConsumerState<UpdateSettingsScreen> createState() => _UpdateSettingsState();
}

class _UpdateSettingsState extends ConsumerState<UpdateSettingsScreen> with Busy {
  Map<String, dynamic>? _chosen;

  /// Shows the change at once and takes it back if the server refuses it.
  Future<void> _save(Map<String, dynamic> next) async {
    final before = _chosen;
    setState(() => _chosen = next);
    final ok = await run(() => ref.read(apiProvider).put('/updates/settings', next));
    if (!ok && mounted) setState(() => _chosen = before);
  }

  /// A channel that sends outside the app is added only on its own recorded consent.
  Future<void> _channel(String channel, bool on) async {
    final s = _chosen!;
    final chosen = [...(s['channels'] as List).cast<String>()];
    final purpose = _channels[channel]!.$1;
    if (on && purpose != null) {
      final l = context.l;
      final api = ref.read(apiProvider);
      var agreed = false;
      final ok = await run(() async {
        final given = (await api.consents()).any((c) => c['purpose'] == purpose && c['withdrawn_at'] == null);
        if (given) {
          agreed = true;
          return;
        }
        if (!mounted) return;
        agreed = await confirm(context, lookup(l, 'con_$purpose'), lookup(l, 'con_${purpose}_help'), l.agree);
        if (agreed) await api.giveConsent(purpose);
      });
      if (!ok || !agreed || !mounted) return;
    }
    on ? chosen.add(channel) : chosen.remove(channel);
    await _save({...s, 'channels': chosen});
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.upd_settings,
      back: '/updates',
      child: PageBody(
        maxWidth: 700,
        children: [
          AccountGate(
            builder: (context) => Loader<Map<String, dynamic>>(
              id: 'update-settings',
              load: () async => _chosen = await ref.read(apiProvider).read('/updates/settings', auth: true),
              builder: (context, _) {
                final s = _chosen!;
                final topics = (s['topics'] as List).cast<String>();
                final channels = (s['channels'] as List).cast<String>();
                final until = DateTime.tryParse('${s['paused_until']}');
                final paused = until != null && until.isAfter(DateTime.now());
                return Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Panel(
                      title: l.upd_topics,
                      child: Wrap(
                        spacing: 8,
                        runSpacing: 4,
                        children: [
                          for (final t in updateTopics)
                            FilterChip(
                              label: Text(lookup(l, 'upd_t_$t')),
                              selected: topics.contains(t),
                              onSelected: busy
                                  ? null
                                  : (on) => _save({
                                      ...s,
                                      'topics': on ? [...topics, t] : topics.where((x) => x != t).toList(),
                                    }),
                            ),
                        ],
                      ),
                    ),
                    Panel(
                      title: l.upd_channels,
                      child: Column(
                        children: [
                          for (final c in _channels.keys)
                            if (channels.contains(c) ||
                                _channels[c]!.$2 == null ||
                                ref.watch(flagProvider(_channels[c]!.$2!)))
                              SwitchListTile(
                                key: ValueKey('channel_$c'),
                                contentPadding: EdgeInsets.zero,
                                title: Text(lookup(l, 'upd_ch_$c')),
                                value: channels.contains(c),
                                onChanged: busy ? null : (on) => _channel(c, on),
                              ),
                          TextButton(onPressed: () => context.push('/consents'), child: Text(l.consents)),
                        ],
                      ),
                    ),
                    Panel(
                      title: l.language,
                      child: Choices<String>(
                        options: languages,
                        selected: '${s['lang']}',
                        onSelected: (v) => _save({...s, 'lang': v}),
                      ),
                    ),
                    Panel(
                      title: l.upd_maxPerMonth,
                      child: Choices<int>(
                        options: {for (var i = 1; i <= 4; i++) i: digits(i, lang)},
                        selected: s['max_per_month'] as int,
                        onSelected: (v) => _save({...s, 'max_per_month': v}),
                      ),
                    ),
                    Panel(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          SwitchListTile(
                            contentPadding: EdgeInsets.zero,
                            title: Text(l.upd_mercury),
                            value: s['mercury_station'] == true,
                            onChanged: busy ? null : (on) => _save({...s, 'mercury_station': on}),
                          ),
                          TextButton(
                            onPressed: () => context.push('/notification-settings'),
                            child: Text(l.quietHours),
                          ),
                          if (paused) ...[
                            Text(l.upd_pausedUntil(day(s['paused_until'], lang))),
                            OutlinedButton(
                              onPressed: busy ? null : () => _save({...s, 'paused_until': null}),
                              child: Text(l.upd_resume),
                            ),
                          ] else
                            OutlinedButton(
                              onPressed: busy
                                  ? null
                                  : () => run(() async {
                                      final api = ref.read(apiProvider);
                                      await api.write('/updates/pause', const {'days': 30});
                                      final next = await api.read('/updates/settings', auth: true);
                                      if (mounted) setState(() => _chosen = next);
                                    }),
                              child: Text(l.upd_pause),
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
