import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../api.dart';
import '../complete_model.dart';
import '../form_model.dart';
import '../generated/strings.g.dart';
import '../names.dart';
import '../state.dart';
import '../widgets/common.dart';
import '../widgets/time_standard.dart';
import '../widgets/complete_form.dart';
import '../widgets/error_notice.dart';
import 'account.dart';
import 'free/entry.dart';
import 'pages.dart';
import 'place_field.dart';

const relations = ['self', 'spouse', 'child', 'parent', 'sibling', 'relative', 'friend', 'other'];

class ProfilesScreen extends ConsumerStatefulWidget {
  const ProfilesScreen({super.key});

  @override
  ConsumerState<ProfilesScreen> createState() => _ProfilesScreenState();
}

class _ProfilesScreenState extends ConsumerState<ProfilesScreen> with Busy {
  int _version = 0;

  Future<(List<Map<String, dynamic>>, String?)> _load() async {
    final api = ref.read(apiProvider);
    final profiles = await api.profiles();
    return (profiles, (await api.me())['horoscope_profile_id'] as String?);
  }

  Future<void> _open(String id) async {
    await context.push('/profiles/$id');
    if (mounted) setState(() => _version++);
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    return Shell(
      title: l.profiles,
      child: PageBody(
        maxWidth: 700,
        children: [
          Text(l.profilesHelp),
          Loader<(List<Map<String, dynamic>>, String?)>(
            id: '$_version',
            load: _load,
            builder: (context, data) {
              final (profiles, chosen) = data;
              if (profiles.isEmpty) return Notice(icon: Icons.people_outline, message: l.noProfiles);
              return Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  for (final p in profiles)
                    Card(
                      child: ListTile(
                        minTileHeight: 64,
                        title: Text('${p['name']}', style: context.text.titleSmall),
                        subtitle: Text(lookup(l, 'rel_${p['relation']}')),
                        trailing: const Icon(Icons.chevron_right),
                        onTap: () => _open('${p['id']}'),
                      ),
                    ),
                  Panel(
                    title: l.horoscopeFor,
                    child: DropdownButton<String>(
                      isExpanded: true,
                      value: profiles.any((p) => p['id'] == chosen) ? chosen : '',
                      items: [
                        DropdownMenuItem(value: '', child: Text(l.nobody)),
                        for (final p in profiles) DropdownMenuItem(value: '${p['id']}', child: Text('${p['name']}')),
                      ],
                      onChanged: (id) async {
                        final api = ref.read(apiProvider);
                        if (await run(() => api.patchMe({'horoscope_profile_id': id == '' ? null : id}))) {
                          setState(() => _version++);
                        }
                      },
                    ),
                  ),
                ],
              );
            },
          ),
          const SizedBox(height: 16),
          FilledButton.icon(
            onPressed: () => _open('new'),
            icon: const Icon(Icons.person_add_alt),
            label: Text(l.addProfile),
          ),
        ],
      ),
    );
  }
}

/// The copy of a person kept on this device (the saved list and an unfinished form): removed, or replaced by
/// [update]. [match] says which entries are that person.
Future<void> _onDevice(
  SharedPreferences prefs,
  bool Function(Map<String, dynamic>) match, {
  Map<String, dynamic>? update,
}) async {
  final people = (jsonDecode(prefs.getString('people') ?? '[]') as List).cast<Map<String, dynamic>>();
  if (people.any(match)) {
    if (update == null) {
      people.removeWhere(match);
    } else {
      for (final person in people.where(match)) {
        person.addAll(update);
      }
    }
    await prefs.setString('people', jsonEncode(people));
  }
  final stored = prefs.getString('draft');
  if (stored != null) {
    final draft = jsonDecode(stored) as Map<String, dynamic>;
    if (match({...emptyDraft('en'), ...draft})) {
      await (update == null ? prefs.remove('draft') : prefs.setString('draft', jsonEncode(draft..addAll(update))));
    }
  }
}

String _born(Object? birth) {
  final b = birth is Map ? birth : const {};
  final time = '${b['birth_time']}'.split(':').take(2).join(':');
  return '${b['birth_date']} $time ${b['latitude']} ${b['longitude']}';
}

/// The offline copies of this person's reports hold the birth data: those born when and where the person was (a
/// report made before a rename), and those under the name unless a [namesake] is saved too.
Future<void> _dropReports(SharedPreferences prefs, Map<String, dynamic> profile, {bool namesake = false}) async {
  for (final key in prefs.getKeys().where((k) => k.startsWith('doc_')).toList()) {
    final report = jsonDecode(prefs.getString(key)!) as Map<String, dynamic>;
    if ((!namesake && '${report['name']}'.trim() == '${profile['name']}'.trim()) ||
        _born(report['birth']) == _born(profile['birth'])) {
      await prefs.remove(key);
    }
  }
}

/// Which saved entries are [person], and whether another person of the same name is saved. Without a namesake every
/// entry of the name is that person, however out of date its details are.
(bool Function(Map<String, dynamic>), bool) _who(
  SharedPreferences prefs,
  Map<String, dynamic> person,
  List<Map<String, dynamic>> profiles,
) {
  final name = '${person['name']}'.trim();
  bool named(Map<String, dynamic> p) => '${p['name']}'.trim() == name;
  final keys = {personKey(person), for (final p in profiles.where(named)) profileKey(p)};
  // the device copies may be older than the account's: only the account can show that there are two
  final local = (jsonDecode(prefs.getString('people') ?? '[]') as List).cast<Map<String, dynamic>>();
  if (profiles.where(named).isEmpty) keys.addAll(local.where(named).map(personKey));
  final namesake = keys.length > 1;
  return ((p) => named(p) && (!namesake || samePerson(p, person)), namesake);
}

/// Removes a saved person: the account's profiles of them, the copy kept on this device and the offline copies of
/// their reports. Another person of the same name stays.
Future<void> deletePerson(Api api, Map<String, dynamic> person, {required bool use24h}) async {
  final profiles = api.signedIn ? await api.profiles() : <Map<String, dynamic>>[];
  // a person saved by an earlier version may lack a field of today's form
  final full = {...emptyDraft('en'), ...person};
  final (match, namesake) = _who(api.prefs, full, profiles);
  for (final p in profiles) {
    if (!match(draftFromProfile({'karma': full['karma'], 'questions': [], ...p}, 'en', use24h: true))) continue;
    await api.deleteProfile('${p['id']}');
    await _dropReports(api.prefs, p, namesake: namesake);
  }
  await _onDevice(api.prefs, match);
  final birth = birthOf(full, use24h: use24h);
  await _dropReports(api.prefs, {
    'name': person['name'],
    'birth': birth ?? {'birth_date': person['name']},
  }, namesake: namesake);
}

/// `id` is 'new' for a new profile.
class ProfileEditorScreen extends ConsumerStatefulWidget {
  const ProfileEditorScreen({super.key, required this.id});

  final String id;

  @override
  ConsumerState<ProfileEditorScreen> createState() => _ProfileEditorState();
}

class _ProfileEditorState extends ConsumerState<ProfileEditorScreen> {
  late Future<Map<String, dynamic>?> _profile = _load();

  Future<Map<String, dynamic>?> _load() async =>
      (await ref.read(apiProvider).profiles()).where((p) => p['id'] == widget.id).firstOrNull;

  @override
  Widget build(BuildContext context) {
    if (widget.id == 'new') return const _Editor();
    final l = context.l;
    return FutureBuilder<Map<String, dynamic>?>(
      future: _profile,
      builder: (context, snapshot) {
        final waiting = snapshot.connectionState != ConnectionState.done;
        if (!waiting && snapshot.data != null) return _Editor(profile: snapshot.data);
        return Shell(
          title: l.editProfile,
          back: '/profiles',
          child: PageBody(
            maxWidth: 700,
            children: [
              if (waiting)
                const Skeleton(rows: 3)
              else if (snapshot.hasError)
                ErrorNotice(error: snapshot.error!, onRetry: () => setState(() => _profile = _load()))
              else
                Notice(
                  icon: Icons.search_off_outlined,
                  message: l.web_notFound,
                  action: l.profiles,
                  onAction: () => context.go('/profiles'),
                ),
            ],
          ),
        );
      },
    );
  }
}

class _Editor extends ConsumerStatefulWidget {
  const _Editor({this.profile});

  final Map<String, dynamic>? profile;

  @override
  ConsumerState<_Editor> createState() => _EditorState();
}

class _EditorState extends ConsumerState<_Editor> with Busy {
  late final Map<String, dynamic> d;
  late String _relation = widget.profile?['relation'] as String? ?? 'self';
  late bool _permission = widget.profile?['permission_confirmed'] == true;
  late bool _horoscope = widget.profile?['daily_horoscope'] == true;
  bool _showErrors = false;
  int _version = 0;
  final _nameKey = GlobalKey(), _permissionKey = GlobalKey(), _dateKey = GlobalKey();
  final _timeKey = GlobalKey(), _placeKey = GlobalKey();
  final _nameFocus = FocusNode();

  /// What was opened, to know whether leaving would lose something.
  late String _initial;

  String _snapshot() => jsonEncode([d, _relation, _permission, _horoscope, '$_details']);

  @override
  void dispose() {
    _nameFocus.dispose();
    super.dispose();
  }

  /// Back asks before changes are thrown away.
  Future<void> _back() async {
    final l = context.l;
    if (_snapshot() != _initial && !await confirm(context, l.discardTitle, l.discardMessage, l.discard)) return;
    if (mounted) _leave();
  }

  /// The key of the first thing that stops a save; null when all is well.
  GlobalKey? _problem() {
    final use24h = ref.read(settingsProvider).use24h;
    if ('${d['name']}'.trim().isEmpty) return _nameKey;
    if (_relation != 'self' && !_permission) return _permissionKey;
    if (parseDate('${d['day']}', '${d['month']}', '${d['year']}') == null) return _dateKey;
    if (d['time_accuracy'] != 'unknown' && timeOf(d, use24h: use24h) == null) return _timeKey;
    return birthOf(d, use24h: use24h) == null ? _placeKey : null;
  }

  /// The optional details of the complete patrika.
  late final Map<String, dynamic> _details = completeForm(widget.profile?['complete']);

  /// Shown while that report is sold, and afterwards to whoever still has details saved, to change or clear them.
  bool get _withDetails => ref.read(flagProvider('report_complete')) || widget.profile?['complete'] != null;

  @override
  void initState() {
    super.initState();
    final s = ref.read(settingsProvider);
    d = widget.profile == null
        ? emptyDraft(s.lang)
        : draftFromProfile(
            {'karma': emptyDraft(s.lang)['karma'], 'questions': [], ...widget.profile!},
            s.lang,
            use24h: s.use24h,
          );
    adoptClock(d, use24h: s.use24h);
    _initial = _snapshot();
  }

  Future<void> _save() async {
    final use24h = ref.read(settingsProvider).use24h;
    final birth = birthOf(d, use24h: use24h);
    if (_withDetails && completeProblems(_details).isNotEmpty) {
      toast(context.l.cpFix);
      return;
    }
    final problem = _problem();
    if (problem != null || birth == null) {
      setState(() => _showErrors = true);
      if (problem == _nameKey) _nameFocus.requestFocus();
      if (problem != null) showProblem(problem);
      return;
    }
    final old = widget.profile;
    final oldBirth = old?['birth'] as Map<String, dynamic>?;
    final api = ref.read(apiProvider);
    final l = context.l;
    Map<String, dynamic> body() => {
      'name': '${d['name']}'.trim(),
      'gender': d['gender'],
      // an offset typed for the same place stays with it
      'birth': {
        if (oldBirth?['utc_offset_minutes'] != null && oldBirth?['longitude'] == birth['longitude'])
          'utc_offset_minutes': oldBirth!['utc_offset_minutes'],
        ...birth,
      },
      if (old != null) ...{'karma': old['karma'], 'questions': old['questions']},
      'relation': _relation,
      'permission_confirmed': _relation != 'self' && _permission,
      'daily_horoscope': _horoscope,
      // left out, the server keeps what is saved
      if (_withDetails) 'complete': completeOf(_details),
    };
    var saved = false;
    final prefs = ref.read(prefsProvider);
    final ok = await run(() async {
      saved = await withStorage(context, api, () => api.writeProfile(old?['id'] as String?, body()));
    });
    // the copy on the device must not keep the old name or birth details, where deleting would miss it
    if (saved && old != null) {
      final was = profileKey(old);
      await _onDevice(
        prefs,
        (p) => personKey(p) == was,
        update: {
          for (final k in [
            'name',
            'gender',
            'day',
            'month',
            'year',
            'hour',
            'minute',
            'pm',
            'h24',
            'time_accuracy',
            'place',
          ])
            k: d[k],
        },
      );
    }
    if (saved && mounted) toast(l.saved);
    if (ok && saved && mounted) _leave();
  }

  void _leave() => context.canPop() ? context.pop() : context.go('/profiles');

  Future<void> _remove() async {
    final l = context.l;
    if (!await confirm(context, l.deleteProfile, l.deleteProfileAsk, l.remove)) return;
    final prefs = ref.read(prefsProvider);
    final deleted = await run(() async {
      final api = ref.read(apiProvider);
      final profile = widget.profile!;
      final person = draftFromProfile(
        {'karma': emptyDraft('en')['karma'], 'questions': [], ...profile},
        'en',
        use24h: ref.read(settingsProvider).use24h,
      );
      final (match, namesake) = _who(prefs, person, await api.profiles());
      await api.deleteProfile('${profile['id']}');
      await _onDevice(prefs, match);
      await _dropReports(prefs, profile, namesake: namesake);
    });
    if (deleted && mounted) _leave();
  }

  Widget _field(String key, String label, {double? width, int? maxLength, String? error}) => SizedBox(
    width: width == null ? null : MediaQuery.textScalerOf(context).scale(width),
    child: TextFormField(
      key: ValueKey('$key$_version'),
      focusNode: key == 'name' ? _nameFocus : null,
      initialValue: '${d[key] ?? ''}',
      maxLength: maxLength,
      keyboardType: key == 'name' ? TextInputType.name : TextInputType.number,
      decoration: InputDecoration(
        labelText: label,
        errorText: error,
        counterText: '',
        floatingLabelBehavior: width == null ? null : FloatingLabelBehavior.always,
      ),
      onChanged: (v) => setState(() => d[key] = v),
    ),
  );

  Widget _chips<T>(List<T> options, T selected, String Function(T) label, void Function(T) pick) => Wrap(
    spacing: 8,
    runSpacing: 8,
    children: [
      for (final o in options)
        ChoiceChip(label: Text(label(o)), selected: o == selected, onSelected: (_) => setState(() => pick(o))),
    ],
  );

  Widget _heading(String text) => Padding(
    padding: const EdgeInsets.only(top: 16, bottom: 8),
    child: Text(text, style: context.text.titleSmall),
  );

  Widget _warning(String text) => Padding(
    padding: const EdgeInsets.only(top: 8),
    child: Row(
      children: [
        Icon(Icons.warning_amber, color: context.tokens.attention),
        const SizedBox(width: 8),
        Expanded(child: Text(text)),
      ],
    ),
  );

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final use24h = ref.watch(settingsProvider).use24h;
    final date = parseDate('${d['day']}', '${d['month']}', '${d['year']}');
    if (adoptClock(d, use24h: use24h)) _version++;
    final time = timeOf(d, use24h: use24h);
    final content = <Widget>[
      // the pages about this person come first: they are what is opened again and again
      if (widget.profile != null) ProfileTools(id: '${widget.profile!['id']}'),
      Panel(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            KeyedSubtree(
              key: _nameKey,
              child: _field(
                'name',
                l.fullName,
                maxLength: 100,
                error: _showErrors && '${d['name']}'.trim().isEmpty ? l.required : null,
              ),
            ),
            _heading(l.relation),
            _chips<String>(relations, _relation, (r) => lookup(l, 'rel_$r'), (r) => _relation = r),
            if (_relation != 'self') ...[
              CheckboxListTile(
                key: _permissionKey,
                contentPadding: EdgeInsets.zero,
                controlAffinity: ListTileControlAffinity.leading,
                title: Text(l.permission),
                value: _permission,
                onChanged: (v) => setState(() => _permission = v ?? false),
              ),
              if (_showErrors && !_permission) _warning(l.needPermission),
            ],
            _heading(l.gender),
            _chips<String?>(
              ['male', 'female', null],
              d['gender'] as String?,
              (g) => g == 'male'
                  ? l.male
                  : g == 'female'
                  ? l.female
                  : l.preferNot,
              (g) => d['gender'] = g,
            ),
            KeyedSubtree(key: _dateKey, child: _heading(l.birthDate)),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: [
                _field('day', l.day, width: 80, maxLength: 2),
                _field('month', l.month, width: 100, maxLength: 2),
                Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Flexible(child: _field('year', l.year, width: 100, maxLength: 4)),
                    IconButton(
                      tooltip: l.pickDate,
                      icon: const Icon(Icons.calendar_month),
                      onPressed: () async {
                        final picked = await showDatePicker(
                          context: context,
                          initialDate: date == null ? DateTime(1990) : DateTime.parse(date),
                          firstDate: DateTime(1850),
                          lastDate: DateTime.now(),
                          initialDatePickerMode: DatePickerMode.year,
                        );
                        if (picked == null || !mounted) return;
                        setState(() {
                          d['day'] = digits(picked.day, lang);
                          d['month'] = digits(picked.month, lang);
                          d['year'] = digits(picked.year, lang);
                          _version++;
                        });
                      },
                    ),
                  ],
                ),
              ],
            ),
            if (date == null && _showErrors) _warning(l.badDate),
            _heading(l.timeAccuracy),
            _chips<String>(
              ['exact', 'approximate_15min', 'unknown'],
              d['time_accuracy'] as String,
              (v) => v == 'exact'
                  ? l.accExact
                  : v == 'unknown'
                  ? l.accUnknown
                  : l.accApprox,
              (v) => d['time_accuracy'] = v,
            ),
            if (d['time_accuracy'] != 'unknown') ...[
              KeyedSubtree(key: _timeKey, child: _heading(l.birthTime)),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                crossAxisAlignment: WrapCrossAlignment.center,
                children: [
                  _field('hour', l.hour, width: 90, maxLength: 2),
                  _field('minute', l.minute, width: 90, maxLength: 2),
                  if (!use24h)
                    _chips<bool?>([false, true], d['pm'] as bool?, (v) => v! ? l.pm : l.am, (v) => d['pm'] = v),
                ],
              ),
              if (time == null && _showErrors) _warning(halfMissing(d, use24h: use24h) ? l.chooseAmPm : l.badTime),
            ],
            const SizedBox(height: 16),
            PlaceField(
              key: _placeKey,
              initial: d['place'] as Map<String, dynamic>?,
              errorText: _showErrors && d['place'] == null ? l.needLagna : null,
              onSelected: (p) => setState(() {
                d['place'] = p;
                d['time_standard'] = null;
              }),
            ),
            TimeStandardAsk(
              birth: birthOf(d, use24h: use24h),
              selected: d['time_standard'] as String?,
              onChanged: (id) => setState(() => d['time_standard'] = id),
            ),
            SwitchListTile(
              contentPadding: EdgeInsets.zero,
              title: Text(l.dailyHoroscope),
              value: _horoscope,
              onChanged: (v) => setState(() => _horoscope = v),
            ),
            if (ref.watch(flagProvider('report_complete')) || widget.profile?['complete'] != null)
              CompleteDetails(form: _details, lang: lang),
          ],
        ),
      ),
      if (widget.profile != null) ...[
        Panel(
          title: l.history,
          child: Loader<List<Map<String, dynamic>>>(
            id: 'history',
            load: () => ref.read(apiProvider).profileHistory('${widget.profile!['id']}'),
            builder: (context, items) => Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                if (items.isEmpty) Text(l.noHistory),
                for (final h in items)
                  ListTile(
                    contentPadding: EdgeInsets.zero,
                    title: Text(
                      '${day((h['birth'] as Map)['birth_date'], lang)} · '
                      '${'${(h['birth'] as Map)['birth_time']}'.substring(0, 5)} · '
                      '${(h['birth'] as Map)['place_name']}',
                    ),
                    subtitle: Text(l.changedOn(day(h['changed_at'], lang))),
                  ),
              ],
            ),
          ),
        ),
        TextButton.icon(
          onPressed: busy ? null : _remove,
          icon: const Icon(Icons.delete_outline),
          label: Text(l.deleteProfile),
        ),
      ],
    ];
    // Back is asked here, so that nothing typed is lost without a word
    return PopScope(
      canPop: false,
      onPopInvokedWithResult: (popped, _) {
        if (!popped) _back();
      },
      child: Shell(
        handlesBack: false,
        back: '/profiles',
        title: widget.profile == null ? l.addProfile : l.editProfile,
        child: Column(
          children: [
            Expanded(child: PageBody(maxWidth: 700, children: content)),
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 8, 16, 12),
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 700),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    if (_showErrors && _problem() != null) _warning(l.fixHighlighted),
                    const SizedBox(height: 4),
                    FilledButton(onPressed: busy ? null : _save, child: Text(l.save)),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
