import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../generated/strings.g.dart';
import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../free/entry.dart';
import '../money/common.dart';
import '../pages.dart';
import '../partners/common.dart';
import '../place_field.dart';

const lunarMonths = [
  'chaitra',
  'vaishakha',
  'jyeshtha',
  'ashadha',
  'shravana',
  'bhadrapada',
  'ashwina',
  'kartika',
  'margashirsha',
  'pausha',
  'magha',
  'phalguna',
];

/// The server's City object, from a place of the gazetteer.
Json? cityOf(Json? place) => place == null || place['latitude'] == null
    ? null
    : {
        'place_name': place['name'] ?? place['place_name'],
        'latitude': place['latitude'],
        'longitude': place['longitude'],
        'utc_offset_minutes': place['utc_offset_minutes'],
      };

Json? placeOf(Object? city) => city is Map ? {...city.cast<String, dynamic>(), 'name': city['place_name']} : null;

String tithiName(BuildContext context, int tithi, String paksha) => tithi == 15
    ? (paksha == 'krishna' ? context.l.p17Amavasya : context.l.p17Purnima)
    : lookup(context.l, 'p17Tithi_$tithi');

/// Family pages need an account and their module.
class _FamilyPage extends StatelessWidget {
  const _FamilyPage({required this.title, required this.flag, required this.builder});

  final String title, flag;
  final WidgetBuilder builder;

  @override
  Widget build(BuildContext context) => Shell(
    title: title,
    child: PageBody(
      maxWidth: 700,
      children: [
        FlagGate(
          flag: flag,
          builder: (context) => AccountGate(builder: builder),
        ),
      ],
    ),
  );
}

/// Deceased family members and the days of their shraddha.
class AncestorsScreen extends ConsumerStatefulWidget {
  const AncestorsScreen({super.key});

  @override
  ConsumerState<AncestorsScreen> createState() => _AncestorsState();
}

class _AncestorsState extends ConsumerState<AncestorsScreen> with Busy {
  int _version = 0;

  Future<void> _edit(Json? ancestor) async {
    await Navigator.push<void>(context, MaterialPageRoute(builder: (_) => AncestorForm(ancestor: ancestor)));
    if (mounted) setState(() => _version++);
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return _FamilyPage(
      title: l.p17Ancestors,
      flag: 'family_tithi',
      builder: (context) => Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        spacing: 12,
        children: [
          Text(l.p17AncestorsHelp),
          Loader<Json>(
            id: '$_version$lang',
            load: () => ref.read(apiProvider).read('/family/ancestors', query: {'lang': lang}, auth: true),
            builder: (context, reply) => Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [for (final a in jsonList(reply['items'])) _card(context, a, lang)],
            ),
          ),
          FilledButton.icon(
            key: const ValueKey('addAncestor'),
            onPressed: () => _edit(null),
            icon: const Icon(Icons.add),
            label: Text(l.p17AddAncestor),
          ),
        ],
      ),
    );
  }

  Widget _card(BuildContext context, Json a, String lang) {
    final l = context.l;
    final observed = a['observed'] as Map?;
    Widget occurrence(String label, Object? value) {
      final o = value as Map?;
      if (o == null) return const SizedBox.shrink();
      final candidates = textList(o['candidates']);
      return Padding(
        padding: const EdgeInsets.only(top: 6),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text('$label: ${formatDate('${o['date']}', lang)}', style: context.text.titleSmall),
            if (candidates.length > 1) Text(l.p17Candidates(candidates.map((d) => formatDate(d, lang)).join(', '))),
            for (final n in textList(o['notes'])) Text(n, style: context.text.bodySmall),
          ],
        ),
      );
    }

    final book = (a['book'] as Map?)?['rite_key'];
    return Panel(
      title: '${a['name']}',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text('${a['relation']}'),
          if (observed != null)
            Text(
              l.p17Observed(
                '${observed['month_name']}',
                tithiName(
                  context,
                  (observed['tithi'] as int) > 15 ? (observed['tithi'] as int) - 15 : observed['tithi'] as int,
                  '${observed['paksha']}',
                ),
                lookup(l, 'p17Paksha_${observed['paksha']}'),
              ),
            )
          else
            Text(l.p17TithiUnknown),
          occurrence(l.p17NextShraddha, a['next']),
          occurrence(l.p17PitruPaksha, a['pitru_paksha']),
          occurrence(l.p17SarvaPitru, a['sarva_pitru']),
          if (book != null && ref.watch(flagProvider('purohit_booking')))
            FilledButton.tonal(onPressed: () => context.push('/rites/$book/book'), child: Text(l.p17BookShraddha)),
          Wrap(
            alignment: WrapAlignment.end,
            children: [
              TextButton(onPressed: () => _edit(a), child: Text(l.p17Edit)),
              TextButton(
                onPressed: () async {
                  if (!await confirm(context, l.remove, l.p17RemoveAncestor, l.remove)) return;
                  await run(() async {
                    await ref.read(apiProvider).remove('/family/ancestors/${a['id']}');
                    if (mounted) setState(() => _version++);
                  });
                },
                child: Text(l.remove),
              ),
            ],
          ),
        ],
      ),
    );
  }
}

class AncestorForm extends ConsumerStatefulWidget {
  const AncestorForm({super.key, this.ancestor});

  final Json? ancestor;

  @override
  ConsumerState<AncestorForm> createState() => _AncestorFormState();
}

class _AncestorFormState extends ConsumerState<AncestorForm> with Busy {
  late final a = widget.ancestor ?? const <String, dynamic>{};
  late final _name = TextEditingController(text: '${a['name'] ?? ''}');
  late final _relation = TextEditingController(text: '${a['relation'] ?? ''}');
  late String _system = '${a['month_system'] ?? 'amanta'}';
  late Json? _city = placeOf(a['city']);
  late final death = a['death'] as Map?;
  late final tithi = a['tithi'] as Map?;
  late String _known = a.isEmpty
      ? 'death'
      : death != null
      ? 'death'
      : tithi != null
      ? 'tithi'
      : 'unknown';
  late String? _date = (death?['date'] ?? a['death_date']) as String?;
  late final _time = TextEditingController(text: '${death?['time'] ?? ''}');
  late Json? _place = placeOf(death?['place']);
  late String _paksha = '${tithi?['paksha'] ?? 'shukla'}';
  late int _tithi = tithi?['tithi'] as int? ?? 1;
  late String _month = '${tithi?['month'] ?? 'chaitra'}';
  late bool _remind = a['remind'] != false;
  // set by a first attempt to save: only then are empty fields marked
  bool _tried = false;

  @override
  void dispose() {
    _name.dispose();
    _relation.dispose();
    _time.dispose();
    super.dispose();
  }

  Future<void> _save() async {
    final l = context.l;
    final city = cityOf(_city);
    final place = cityOf(_place);
    setState(() => _tried = true);
    if (_name.text.trim().isEmpty || _relation.text.trim().isEmpty || city == null) return toast(l.p17FillRequired);
    if (_known == 'death' && (_date == null || place == null)) return toast(l.p17FillRequired);
    final time = westernDigits(_time.text.trim());
    if (time.isNotEmpty && !RegExp(r'^([01]\d|2[0-3]):[0-5]\d$').hasMatch(time)) return toast(l.p17BadTime);
    final body = {
      'name': _name.text.trim(),
      'relation': _relation.text.trim(),
      'month_system': _system,
      'city': city,
      if (_known == 'death') 'death': {'date': _date, if (time.isNotEmpty) 'time': time, 'place': place},
      if (_known == 'tithi') 'tithi': {'paksha': _paksha, 'tithi': _tithi, 'month': _month},
      if (_known != 'death' && _date != null) 'death_date': _date,
      'remind': _remind,
    };
    await run(() async {
      final api = ref.read(apiProvider);
      final saved = await withStorage(context, api, () async {
        if (widget.ancestor == null) {
          await api.write('/family/ancestors', body);
        } else {
          await api.put('/family/ancestors/${a['id']}', body);
        }
      });
      if (saved && mounted) Navigator.pop(context);
    });
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    Widget choice<T>(String label, T value, Map<T, String> options, ValueChanged<T> changed) =>
        DropdownButtonFormField<T>(
          initialValue: value,
          isExpanded: true,
          decoration: InputDecoration(labelText: label),
          items: [for (final e in options.entries) DropdownMenuItem(value: e.key, child: Text(e.value))],
          onChanged: (v) => setState(() => changed(v as T)),
        );
    String? missing(TextEditingController c) => _tried && c.text.trim().isEmpty ? l.uiRequired : null;
    return Shell(
      title: widget.ancestor == null ? l.p17AddAncestor : l.uiEditAncestor,
      child: PageBody(
        maxWidth: 700,
        children: [
          TextField(
            buildCounter: localCounter,
            controller: _name,
            maxLength: 80,
            decoration: InputDecoration(labelText: l.fullName, errorText: missing(_name)),
          ),
          TextField(
            buildCounter: localCounter,
            controller: _relation,
            maxLength: 40,
            decoration: InputDecoration(labelText: l.p17Relation, errorText: missing(_relation)),
          ),
          const SizedBox(height: 4),
          PlaceField(label: l.p17ObservingCity, initial: _city, onSelected: (p) => _city = p),
          const SizedBox(height: 12),
          choice(l.p17MonthSystem, _system, {'amanta': l.p17Amanta, 'purnimanta': l.p17Purnimanta}, (v) => _system = v),
          const SizedBox(height: 8),
          Choices<String>(
            options: {'death': l.p17KnowDeath, 'tithi': l.p17KnowTithi, 'unknown': l.p17KnowNothing},
            selected: _known,
            onSelected: (v) => setState(() => _known = v),
          ),
          const SizedBox(height: 12),
          OutlinedButton.icon(
            onPressed: () async {
              final day = await showDatePicker(
                context: context,
                initialDate: DateTime.tryParse(_date ?? '') ?? DateTime.now(),
                firstDate: DateTime(1900),
                lastDate: DateTime.now(),
              );
              if (day != null && mounted) setState(() => _date = isoDay(day));
            },
            icon: const Icon(Icons.event_outlined),
            label: Text('${l.p17DeathDate}: ${_date == null ? '' : formatDate(_date!, lang)}'),
          ),
          const SizedBox(height: 12),
          if (_known == 'death') ...[
            TextField(
              controller: _time,
              keyboardType: TextInputType.datetime,
              decoration: InputDecoration(
                labelText: l.p17DeathTime,
                hintText: '14:30',
                suffixIcon: clockButton(context, _time),
              ),
            ),
            const SizedBox(height: 12),
            PlaceField(label: l.p17DeathPlace, initial: _place, onSelected: (p) => _place = p),
          ],
          if (_known == 'tithi') ...[
            choice(l.p17PakshaLabel, _paksha, {
              'shukla': l.p17Paksha_shukla,
              'krishna': l.p17Paksha_krishna,
            }, (v) => _paksha = v),
            const SizedBox(height: 12),
            choice(l.p17TithiLabel, _tithi, {
              for (var i = 1; i <= 15; i++) i: tithiName(context, i, _paksha),
            }, (v) => _tithi = v),
            const SizedBox(height: 12),
            choice(l.p17MonthLabel, _month, {
              for (final m in lunarMonths) m: lookup(l, 'p17LunarMonth_$m'),
            }, (v) => _month = v),
          ],
          SwitchListTile(value: _remind, title: Text(l.p17Remind), onChanged: (v) => setState(() => _remind = v)),
          FilledButton(key: const ValueKey('save'), onPressed: busy ? null : _save, child: Text(l.p17Save)),
        ],
      ),
    );
  }
}

/// One card for each family member; no health or relationship detail is ever on it.
class FamilyBoardScreen extends ConsumerStatefulWidget {
  const FamilyBoardScreen({super.key});

  @override
  ConsumerState<FamilyBoardScreen> createState() => _BoardState();
}

class _BoardState extends ConsumerState<FamilyBoardScreen> {
  int _version = 0;

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return _FamilyPage(
      title: l.p17Board,
      flag: 'family_board',
      builder: (context) => Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          OutlinedButton.icon(
            onPressed: () => context.push('/family/calendar'),
            icon: const Icon(Icons.calendar_month_outlined),
            label: Text(l.p17Calendar),
          ),
          Loader<Json>(
            id: '$_version$lang',
            load: () => ref.read(apiProvider).read('/family/board', query: {'lang': lang}, auth: true),
            builder: (context, reply) {
              final choices = (reply['choices'] as Map?) ?? const {};
              final items = jsonList(reply['items']);
              if (items.isEmpty) {
                return Notice(
                  icon: Icons.group_outlined,
                  message: l.p17NoMembers,
                  action: l.profiles,
                  onAction: () => context.push('/profiles'),
                );
              }
              return Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [for (final card in items) _member(context, card, choices, lang)],
              );
            },
          ),
        ],
      ),
    );
  }

  Widget _member(BuildContext context, Json c, Map choices, String lang) {
    final l = context.l;
    Widget line(String label, String value) =>
        Padding(padding: const EdgeInsets.symmetric(vertical: 2), child: Text('$label: $value'));
    final dasha = c['dasha'] as Map?;
    final saturn = c['saturn'] as Map?;
    String dated(Object? o) {
      final m = o as Map;
      return '${m['label']} (${formatDate('${m['date']}', lang)})';
    }

    return Panel(
      title: '${c['name']}',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          if (c['consent'] == 'needed') ...[
            Text(l.p17ConsentNeeded),
            TextButton(onPressed: () => context.push('/profiles/${c['profile_id']}'), child: Text(l.open)),
          ] else ...[
            if (dasha != null)
              for (final level in ['maha', 'antar', 'pratyantar'])
                if (dasha[level] != null)
                  Text(
                    '${switch (level) {
                      'maha' => l.p17Dasha_maha('${dasha[level]['name']}'),
                      'antar' => l.p17Dasha_antar('${dasha[level]['name']}'),
                      _ => l.p17Dasha_pratyantar('${dasha[level]['name']}'),
                    }} (${formatDate('${dasha[level]['start']}', lang)} - '
                    '${formatDate('${dasha[level]['end']}', lang)})',
                  ),
            if (saturn != null && saturn['kind'] != null)
              line(
                l.p17Saturn,
                '${saturn['label']} (${formatDate('${saturn['start']}', lang)} - ${formatDate('${saturn['end']}', lang)})',
              ),
            if (c['next_change'] != null) line(l.p17NextChange, dated(c['next_change'])),
            if (c['next_vrat'] != null) line(l.p17NextVrat, dated(c['next_vrat'])),
            if (c['next_birthday'] != null) line(l.p17NextBirthday, dated(c['next_birthday'])),
            Wrap(
              alignment: WrapAlignment.end,
              children: [
                if (c['report'] != null)
                  TextButton(
                    onPressed: () => context.push('/profiles/${(c['report'] as Map)['profile_id']}'),
                    child: Text(l.p17FullReport),
                  ),
                TextButton(
                  onPressed: () async {
                    final saved = await showDialog<bool>(
                      context: context,
                      builder: (_) => _MemberSettings(card: c, choices: choices),
                    );
                    if (saved == true && mounted) setState(() => _version++);
                  },
                  child: Text(l.p17MemberSettings),
                ),
              ],
            ),
          ],
        ],
      ),
    );
  }
}

class _MemberSettings extends ConsumerStatefulWidget {
  const _MemberSettings({required this.card, required this.choices});

  final Json card;
  final Map choices;

  @override
  ConsumerState<_MemberSettings> createState() => _MemberSettingsState();
}

class _MemberSettingsState extends ConsumerState<_MemberSettings> with Busy {
  late final s = (widget.card['settings'] as Map?) ?? const {};
  late Json? _city = placeOf(s['city']);
  late final Set<String> _vrats = textList(s['vrats']).toSet();
  late final Set<String> _festivals = textList(s['festivals']).toSet();
  late bool _birthday = s['tithi_birthday'] != false;
  late bool _remind = s['remind'] == true;

  Widget _chips(String title, List<Json> options, Set<String> chosen) => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    spacing: 4,
    children: [
      Text(title, style: context.text.titleSmall),
      Wrap(
        spacing: 6,
        runSpacing: 6,
        children: [
          for (final o in options)
            FilterChip(
              label: Text('${o['label']}'),
              selected: chosen.contains(o['id']),
              onSelected: (on) => setState(() => on ? chosen.add('${o['id']}') : chosen.remove(o['id'])),
            ),
        ],
      ),
    ],
  );

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    return AlertDialog(
      title: Text('${widget.card['name']}'),
      content: SizedBox(
        width: 480,
        child: SingleChildScrollView(
          padding: const EdgeInsets.only(top: 8),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            spacing: 12,
            children: [
              PlaceField(label: l.p17ObservingCity, initial: _city, onSelected: (p) => _city = p),
              _chips(l.p17Vrats, jsonList(widget.choices['vrats']), _vrats),
              _chips(l.festivals, jsonList(widget.choices['festivals']), _festivals),
              SwitchListTile(
                value: _birthday,
                title: Text(l.p17ShowTithiBirthday),
                onChanged: (v) => setState(() => _birthday = v),
              ),
              SwitchListTile(value: _remind, title: Text(l.p17Remind), onChanged: (v) => setState(() => _remind = v)),
            ],
          ),
        ),
      ),
      actions: [
        TextButton(onPressed: () => Navigator.pop(context), child: Text(l.cancel)),
        FilledButton(
          onPressed: busy
              ? null
              : () => run(() async {
                  await ref.read(apiProvider).put('/family/members/${widget.card['profile_id']}', {
                    'city': cityOf(_city),
                    'vrats': _vrats.toList(),
                    'festivals': _festivals.toList(),
                    'tithi_birthday': _birthday,
                    'remind': _remind,
                  });
                  if (context.mounted) Navigator.pop(context, true);
                }),
          child: Text(l.p17Save),
        ),
      ],
    );
  }
}

/// A month of everyone's vrats, tithi birthdays, dasha changes and shraddhas together.
class FamilyCalendarScreen extends ConsumerStatefulWidget {
  const FamilyCalendarScreen({super.key});

  @override
  ConsumerState<FamilyCalendarScreen> createState() => _FamilyCalendarState();
}

class _FamilyCalendarState extends ConsumerState<FamilyCalendarScreen> {
  late DateTime _month = DateTime(DateTime.now().year, DateTime.now().month);

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return _FamilyPage(
      title: l.p17Calendar,
      flag: 'family_board',
      builder: (context) => Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Pager(
            label: '${term('months', _month.month, lang)} ${digits(_month.year, lang)}',
            step: (by) => setState(() => _month = DateTime(_month.year, _month.month + by)),
          ),
          Loader<Json>(
            id: '$_month$lang',
            load: () => ref
                .read(apiProvider)
                .read(
                  '/family/calendar',
                  query: {'year': '${_month.year}', 'month': '${_month.month}', 'lang': lang},
                  auth: true,
                ),
            builder: (context, reply) {
              final items = jsonList(reply['items']);
              if (items.isEmpty) {
                return Notice(
                  icon: Icons.event_busy_outlined,
                  message: l.p17None,
                  action: l.uiAddMember,
                  onAction: () => context.push('/profiles'),
                );
              }
              return Column(
                children: [
                  for (final e in items)
                    ListTile(
                      title: Text('${formatDate('${e['date']}', lang)} · ${e['label']}'),
                      subtitle: Text('${e['name']}'),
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
