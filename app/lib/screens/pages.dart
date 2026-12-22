import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../api.dart';
import '../form_model.dart';
import '../generated/strings.g.dart';
import '../names.dart';
import '../state.dart';
import '../widgets/common.dart';
import 'place_field.dart';

const _defaultPlace = {'name': 'Pune', 'latitude': 18.5204, 'longitude': 73.8567};

/// Loads something once per language, with skeleton, error and retry states.
class Loader<T> extends StatefulWidget {
  const Loader({super.key, required this.load, required this.builder, required this.id});

  final Future<T> Function() load;
  final Widget Function(BuildContext, T) builder;

  /// Reloads when this changes.
  final String id;

  @override
  State<Loader<T>> createState() => _LoaderState<T>();
}

class _LoaderState<T> extends State<Loader<T>> {
  late Future<T> _future = widget.load();

  @override
  void didUpdateWidget(Loader<T> old) {
    super.didUpdateWidget(old);
    if (old.id != widget.id) _future = widget.load();
  }

  @override
  Widget build(BuildContext context) => FutureBuilder<T>(
    future: _future,
    builder: (context, snapshot) {
      if (snapshot.hasError) {
        return Notice(
          icon: Icons.cloud_off_outlined,
          message: context.message(snapshot.error!),
          action: context.l.retry,
          onAction: () => setState(() => _future = widget.load()),
        );
      }
      if (snapshot.connectionState != ConnectionState.done) return const Skeleton(rows: 3);
      return widget.builder(context, snapshot.data as T);
    },
  );
}

class PanchangCard extends ConsumerWidget {
  const PanchangCard({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final lang = ref.watch(settingsProvider).lang;
    final stored = ref.watch(prefsProvider).getString('panchangPlace');
    final place = stored == null ? _defaultPlace : jsonDecode(stored) as Map<String, dynamic>;
    final l = context.l;
    return Panel(
      title: l.todayPanchang,
      child: Loader<Map<String, dynamic>>(
        id: '$lang$stored',
        load: () => ref
            .read(apiProvider)
            .panchang((place['latitude'] as num).toDouble(), (place['longitude'] as num).toDouble(), lang),
        builder: (context, p) => Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('${p['date']} · ${p['vara']} · ${place['name']}', style: context.text.titleSmall),
            Text('${p['tithi']}, ${p['paksha']}'),
            Text('${p['nakshatra']} · ${p['yoga']} · ${p['karana']} · ${p['moon_sign']}'),
            Text('${l.sunrise} ${p['sunrise']} · ${l.sunset} ${p['sunset']}'),
          ],
        ),
      ),
    );
  }
}

class PanchangScreen extends ConsumerStatefulWidget {
  const PanchangScreen({super.key});

  @override
  ConsumerState<PanchangScreen> createState() => _PanchangScreenState();
}

class _PanchangScreenState extends ConsumerState<PanchangScreen> {
  @override
  Widget build(BuildContext context) => Shell(
    tab: 2,
    title: context.l.panchang,
    child: PageBody(
      maxWidth: 700,
      children: [
        const PanchangCard(),
        Panel(
          title: context.l.panchangPlace,
          child: PlaceField(
            onSelected: (place) =>
                setState(() => ref.read(prefsProvider).setString('panchangPlace', jsonEncode(place))),
          ),
        ),
      ],
    ),
  );
}

class KundlisScreen extends ConsumerWidget {
  const KundlisScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      tab: 1,
      title: l.myKundlis,
      child: PageBody(
        maxWidth: 700,
        children: [
          Loader<List<Map<String, dynamic>>>(
            id: lang,
            load: () => ref.read(apiProvider).kundlis(),
            builder: (context, items) => items.isEmpty
                ? Notice(
                    icon: Icons.auto_stories_outlined,
                    message: l.noKundlis,
                    action: l.createKundli,
                    onAction: () => context.go('/new'),
                  )
                : Column(
                    children: [
                      for (final k in items)
                        Card(
                          child: ListTile(
                            minTileHeight: 64,
                            title: Text('${k['name']}', style: context.text.titleSmall),
                            subtitle: Text(lookup(l, 'status_${k['status']}')),
                            trailing: const Icon(Icons.chevron_right),
                            onTap: () => context.go('/kundli/${k['id']}'),
                          ),
                        ),
                    ],
                  ),
          ),
          const SavedPeople(),
        ],
      ),
    );
  }
}

/// People kept on this device, plus the profiles of the signed-in account.
class SavedPeople extends ConsumerWidget {
  const SavedPeople({super.key});

  Future<List<Map<String, dynamic>>> _load(WidgetRef ref) async {
    final api = ref.read(apiProvider);
    final settings = ref.read(settingsProvider);
    final local = (jsonDecode(api.prefs.getString('people') ?? '[]') as List).cast<Map<String, dynamic>>();
    if (!api.signedIn) return local;
    try {
      final names = local.map((p) => p['name']).toSet();
      return [
        ...local,
        for (final p in await api.profiles())
          if (!names.contains(p['name'])) draftFromProfile(p, settings.lang, use24h: settings.use24h),
      ];
    } on ApiException {
      return local;
    }
  }

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    return Loader<List<Map<String, dynamic>>>(
      id: 'people',
      load: () => _load(ref),
      builder: (context, people) => people.isEmpty
          ? const SizedBox()
          : Panel(
              title: l.savedPeople,
              child: Column(
                children: [
                  for (final person in people)
                    ListTile(
                      contentPadding: EdgeInsets.zero,
                      title: Text('${person['name']}'),
                      subtitle: Text(l.newForPerson),
                      trailing: const Icon(Icons.add),
                      onTap: () {
                        ref.read(prefsProvider).setString('draft', jsonEncode(person));
                        context.go('/new');
                      },
                    ),
                ],
              ),
            ),
    );
  }
}

/// Report counts, generation time and LLM cost. The server allows only the addresses in ADMIN_EMAILS.
class AdminScreen extends ConsumerWidget {
  const AdminScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.admin,
      child: PageBody(
        maxWidth: 700,
        children: [
          Loader<Map<String, dynamic>>(
            id: lang,
            load: () => ref.read(apiProvider).adminStats(),
            builder: (context, stats) {
              final reports = (stats['reports'] as Map).cast<String, int>();
              final average = stats['average_generation_seconds'];
              return Panel(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      l.adminReports(digits(reports.values.fold<int>(0, (a, b) => a + b), lang)),
                      style: context.text.titleMedium,
                    ),
                    for (final e in reports.entries) Text('${lookup(l, 'status_${e.key}')}: ${digits(e.value, lang)}'),
                    if (average != null) Text(l.adminAverage(digits(average as num, lang))),
                    Text(l.adminCost(digits(stats['total_cost_inr'] as num, lang)), style: context.text.titleMedium),
                    for (final m in (stats['llm'] as List).cast<Map<String, dynamic>>())
                      Text(
                        '${m['model']}: ${m['input_tokens']} / ${m['output_tokens']} / ${m['cached_tokens']} · '
                        '₹${m['cost_inr']}',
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

class SettingsScreen extends ConsumerStatefulWidget {
  const SettingsScreen({super.key});

  @override
  ConsumerState<SettingsScreen> createState() => _SettingsScreenState();
}

class _SettingsScreenState extends ConsumerState<SettingsScreen> {
  final _email = TextEditingController();
  final _code = TextEditingController();
  bool _codeSent = false, _busy = false;

  @override
  void dispose() {
    _email.dispose();
    _code.dispose();
    super.dispose();
  }

  Future<void> _run(Future<void> Function() action) async {
    setState(() => _busy = true);
    try {
      await action();
    } catch (error) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(context.message(error))));
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _delete() async {
    final l = context.l;
    final sure = await showDialog<bool>(
      context: context,
      builder: (dialog) => AlertDialog(
        title: Text(l.deleteData),
        content: Text(l.deleteConfirm),
        actions: [
          TextButton(onPressed: () => Navigator.pop(dialog, false), child: Text(l.cancel)),
          FilledButton(onPressed: () => Navigator.pop(dialog, true), child: Text(l.remove)),
        ],
      ),
    );
    if (sure != true) return;
    await _run(() async {
      await ref.read(apiProvider).deleteMyData();
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(l.deleted)));
    });
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final settings = ref.watch(settingsProvider);
    final change = ref.read(settingsProvider.notifier).change;
    final api = ref.read(apiProvider);
    return Shell(
      tab: 3,
      title: l.settings,
      child: PageBody(
        maxWidth: 700,
        children: [
          Panel(
            title: l.theme,
            child: Column(
              children: [
                SegmentedButton<ThemeMode>(
                  segments: [
                    ButtonSegment(value: ThemeMode.dark, label: Text(l.darkTheme), icon: const Icon(Icons.dark_mode)),
                    ButtonSegment(
                      value: ThemeMode.light,
                      label: Text(l.lightTheme),
                      icon: const Icon(Icons.light_mode),
                    ),
                  ],
                  selected: {settings.theme},
                  onSelectionChanged: (v) => change(theme: v.first),
                ),
                SwitchListTile(
                  title: Text(l.largerText),
                  value: settings.largerText,
                  onChanged: (v) => change(largerText: v),
                ),
                SwitchListTile(
                  title: Text(l.use24h),
                  value: settings.use24h,
                  onChanged: (v) => change(use24h: v),
                ),
              ],
            ),
          ),
          Panel(
            title: l.signIn,
            child: api.signedIn
                ? Text(l.signedIn)
                : Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Text(l.guestNote, style: context.text.bodySmall),
                      const SizedBox(height: 12),
                      TextField(
                        controller: _email,
                        keyboardType: TextInputType.emailAddress,
                        decoration: InputDecoration(labelText: l.email),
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
                        onPressed: _busy
                            ? null
                            : () => _run(() async {
                                if (_codeSent) {
                                  await api.verifyCode(_email.text.trim(), _code.text.trim());
                                } else {
                                  await api.requestCode(_email.text.trim());
                                  _codeSent = true;
                                }
                              }),
                        child: Text(_codeSent ? l.verify : l.sendCode),
                      ),
                    ],
                  ),
          ),
          Panel(
            child: Column(
              children: [
                ListTile(
                  title: Text(l.privacyNotice),
                  trailing: const Icon(Icons.chevron_right),
                  onTap: () => context.push('/privacy'),
                ),
                ListTile(
                  title: Text(l.deleteData),
                  trailing: const Icon(Icons.delete_outline),
                  onTap: _busy ? null : _delete,
                ),
              ],
            ),
          ),
          Text(l.dataCredits, style: context.text.bodySmall),
        ],
      ),
    );
  }
}

class PrivacyScreen extends ConsumerWidget {
  const PrivacyScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: context.l.privacyNotice,
      child: PageBody(
        maxWidth: 700,
        children: [
          Loader<String>(
            id: lang,
            load: () => ref.read(apiProvider).privacyText(lang),
            builder: (context, body) => Panel(child: Text(body)),
          ),
        ],
      ),
    );
  }
}
