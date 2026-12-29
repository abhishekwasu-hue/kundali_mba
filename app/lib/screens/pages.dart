import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../api.dart';
import '../form_model.dart';
import '../names.dart';
import '../generated/identity.g.dart';
import '../generated/strings.g.dart';
import '../server.dart';
import '../state.dart';
import '../widgets/common.dart';
import '../widgets/error_notice.dart';
import 'free/entry.dart';
import 'free/panchang.dart';
import 'place_field.dart';
import 'profiles.dart';
import 'money/common.dart';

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
        return ErrorNotice(error: snapshot.error!, onRetry: () => setState(() => _future = widget.load()));
      }
      if (snapshot.connectionState != ConnectionState.done) return const Skeleton(rows: 3);
      return widget.builder(context, snapshot.data as T);
    },
  );
}

class PanchangCard extends ConsumerWidget {
  const PanchangCard({super.key, this.chosen});

  /// The stored place, passed by a screen that can change it while the card is shown.
  final String? chosen;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final lang = ref.watch(settingsProvider).lang;
    final stored = chosen ?? ref.watch(prefsProvider).getString('panchangPlace');
    final place = panchangPlace(stored);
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
  Widget build(BuildContext context) {
    // handed down, so that the day or card above the field is built again when the place changes
    final chosen = ref.watch(prefsProvider).getString('panchangPlace');
    return Shell(
      tab: 2,
      title: context.l.panchang,
      child: PageBody(
        maxWidth: 700,
        children: [
          if (ref.watch(flagProvider('panchang'))) PanchangDay(chosen: chosen) else PanchangCard(chosen: chosen),
          const PanchangLinks(),
          Panel(
            title: context.l.panchangPlace,
            child: PlaceField(
              label: context.l.placeLabel,
              onSelected: (place) {
                // typing again withdraws the choice; the last chosen place stays until another is picked
                if (place == null) return;
                ref.read(prefsProvider).setString('panchangPlace', jsonEncode(place));
                setState(() {});
              },
            ),
          ),
        ],
      ),
    );
  }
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
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      FilledButton.icon(
                        onPressed: () => context.go('/new'),
                        icon: const Icon(Icons.add),
                        label: Text(l.createKundli),
                      ),
                      const SizedBox(height: 8),
                      for (final k in items)
                        Card(
                          child: ListTile(
                            minTileHeight: 64,
                            title: Text('${k['name']}', style: context.text.titleSmall),
                            subtitle: Text(
                              [
                                lookup(l, 'status_${k['status']}'),
                                if (k['created'] != null) '${l.generatedOn}: ${formatDate('${k['created']}', lang)}',
                              ].join(' · '),
                            ),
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
class SavedPeople extends ConsumerStatefulWidget {
  const SavedPeople({super.key});

  @override
  ConsumerState<SavedPeople> createState() => _SavedPeopleState();
}

class _SavedPeopleState extends ConsumerState<SavedPeople> with Busy {
  int _version = 0;

  Future<void> _delete(Map<String, dynamic> person) async {
    final l = context.l;
    if (!await confirm(context, l.deletePerson, l.deletePersonAsk, l.remove)) return;
    final api = ref.read(apiProvider), use24h = ref.read(settingsProvider).use24h;
    await run(() => deletePerson(api, person, use24h: use24h));
    if (mounted) setState(() => _version++);
  }

  Future<List<Map<String, dynamic>>> _load(WidgetRef ref) async {
    final api = ref.read(apiProvider);
    final settings = ref.read(settingsProvider);
    final local = (jsonDecode(api.prefs.getString('people') ?? '[]') as List).cast<Map<String, dynamic>>();
    if (!api.signedIn) return local;
    try {
      final known = local.map(personKey).toSet();
      return [
        ...local,
        for (final p in await api.profiles())
          if (!known.contains(profileKey(p))) draftFromProfile(p, settings.lang, use24h: settings.use24h),
      ];
    } on ApiException {
      return local;
    }
  }

  /// The date and place of birth, so that one saved person is told from another.
  String _born(Map<String, dynamic> person) {
    final date = parseDate('${person['day']}', '${person['month']}', '${person['year']}');
    return [
      if (date != null) formatDate(date, ref.read(settingsProvider).lang),
      if ((person['place'] as Map?)?['name'] case final String place) place,
    ].join(' · ');
  }

  /// Namesakes are told apart by the date of birth.
  String _label(Map<String, dynamic> person, List<Map<String, dynamic>> people) {
    final name = '${person['name']}';
    final date = parseDate('${person['day']}', '${person['month']}', '${person['year']}');
    if (date == null || people.where((p) => '${p['name']}'.trim() == name.trim()).length < 2) return name;
    return '$name · ${formatDate(date, ref.read(settingsProvider).lang)}';
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    return Loader<List<Map<String, dynamic>>>(
      id: 'people$_version',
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
                      title: Text(_label(person, people)),
                      subtitle: Text([_born(person), l.newForPerson].where((v) => v.isNotEmpty).join('\n')),
                      leading: const Icon(Icons.add),
                      trailing: IconButton(
                        tooltip: '${l.deletePerson}: ${_label(person, people)}',
                        icon: const Icon(Icons.delete_outline),
                        onPressed: busy ? null : () => _delete(person),
                      ),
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
class SettingsScreen extends ConsumerWidget {
  const SettingsScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final settings = ref.watch(settingsProvider);
    final change = ref.read(settingsProvider.notifier).change;
    Widget link(IconData icon, String title, String path) => ListTile(
      leading: Icon(icon),
      title: Text(title),
      trailing: const Icon(Icons.chevron_right),
      onTap: () => context.push(path),
    );
    return Shell(
      tab: 3,
      title: l.settings,
      child: PageBody(
        maxWidth: 700,
        children: [
          Panel(
            child: Column(
              children: [
                link(
                  Icons.account_circle_outlined,
                  ref.read(apiProvider).signedIn ? l.myAccount : l.signInTitle,
                  '/signin',
                ),
                link(Icons.people_outline, l.profiles, '/profiles'),
                link(Icons.inbox_outlined, l.inbox, '/inbox'),
                link(Icons.notifications_outlined, l.notificationSettings, '/notification-settings'),
                link(Icons.support_agent_outlined, l.forAstrologers, '/astrologer'),
                if (ref.watch(flagProvider('partner_signup'))) ...[
                  link(Icons.handshake_outlined, l.p17JoinTitle, '/partner/join'),
                  link(Icons.dashboard_outlined, l.p17Dashboard, '/partner'),
                ],
                if (ref.watch(flagProvider('referrals'))) link(Icons.card_giftcard, l.referTitle, '/referral'),
              ],
            ),
          ),
          const MoneyLinks(),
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
            child: Column(
              children: [
                link(Icons.shield_outlined, l.privacyCentre, '/privacy-centre'),
                link(Icons.fact_check_outlined, l.consents, '/consents'),
                link(Icons.description_outlined, l.privacyNotice, '/privacy'),
                link(Icons.help_outline, l.helpTitle, '/help'),
                if (ref.watch(serverSetupProvider)) link(Icons.dns_outlined, l.serverTitle, '/server'),
              ],
            ),
          ),
          Text(l.dataCredits, style: context.text.bodySmall),
          Text('© $companyName', style: context.text.bodySmall),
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
