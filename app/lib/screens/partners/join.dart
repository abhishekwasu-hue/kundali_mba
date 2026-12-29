import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../menu.dart' show isPartnerProvider;
import '../../api.dart';
import '../../generated/strings.g.dart';
import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../consult/common.dart';
import '../money/common.dart';
import '../pages.dart';
import '../place_field.dart';
import 'booking.dart' show plainPhone;
import 'common.dart';

const partnerRoles = ['astrologer', 'purohit'];
const agreementVersionDefault = '1';

/// "Join as a service partner": roles first, then the shared identity steps once, then each role's own steps. Every
/// step saves to the server, with the step reached, so the applicant can stop and resume.
class JoinScreen extends ConsumerWidget {
  const JoinScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) => Shell(
    title: context.l.p17JoinTitle,
    child: PageBody(
      maxWidth: 700,
      children: [
        FlagGate(
          flag: 'partner_signup',
          builder: (context) => AccountGate(
            builder: (context) => Loader<(Json, Json)>(
              id: 'join',
              load: () async {
                final api = ref.read(apiProvider);
                return (await api.read('/partners/join-info'), await api.read('/partners/me', auth: true));
              },
              builder: (context, data) => _Wizard(info: data.$1, partner: data.$2),
            ),
          ),
        ),
      ],
    ),
  );
}

class _Wizard extends ConsumerStatefulWidget {
  const _Wizard({required this.info, required this.partner});

  final Json info, partner;

  @override
  ConsumerState<_Wizard> createState() => _WizardState();
}

class _WizardState extends ConsumerState<_Wizard> with Busy {
  late Json _partner = widget.partner;
  late final Set<String> _roles = {
    ...textList((widget.partner['progress'] as Map?)?['roles']),
    ...((widget.partner['roles'] as Map?) ?? const {}).keys.map((k) => '$k'),
  };
  late String _step = '${(widget.partner['progress'] as Map?)?['step'] ?? 'roles'}';

  List<String> get _steps => [
    'roles',
    'identity',
    'documents',
    if (_roles.contains('purohit')) ...['purohit', 'rites', 'references', 'temple'],
    'areas',
    if (_roles.contains('purohit')) 'hours', // the hours of rites; an astrologer sets theirs after applying
    if (_roles.contains('astrologer')) 'astrologer',
    'done',
  ];

  Json _progress(String step) => {
    'step': step,
    'roles': _roles.toList()..sort(),
    // the astrologer's areas wait here until the application that they belong to is in
    'areas': ?_pendingAreas,
  };

  late Object? _pendingAreas = (widget.partner['progress'] as Map?)?['areas'];

  /// Saves where the applicant is; the step's own data was saved by the step.
  Future<void> _go(String step, [Json? updated]) async {
    if (updated != null) {
      _partner = updated;
      if (updated.containsKey('pending_areas')) _pendingAreas = updated['pending_areas'];
    }
    final api = ref.read(apiProvider);
    await run(() async {
      if (!await confirmAdult(context, api)) return;
      final saved = await api.put('/partners/me', {'progress': _progress(step)});
      if (mounted) ref.invalidate(isPartnerProvider);
      if (mounted) {
        setState(() {
          _partner = saved;
          _step = step;
        });
      }
    });
  }

  void _next([Json? updated]) => _go(_steps[_steps.indexOf(_step) + 1], updated);

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final steps = _steps;
    final step = steps.contains(_step) ? _step : 'roles';
    final at = steps.indexOf(step);
    final props = _Step(info: widget.info, partner: _partner, roles: _roles, onSaved: _next);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        LinearProgressIndicator(value: (at + 1) / steps.length),
        Padding(
          padding: const EdgeInsets.symmetric(vertical: 8),
          child: Text(
            '${l.p17Step(digits(at + 1, lang), digits(steps.length, lang))} · ${lookup(l, 'p17Step_$step')}',
            style: context.text.titleMedium,
          ),
        ),
        switch (step) {
          'roles' => _RolesStep(props, onNext: busy ? null : _next, onChanged: () => setState(() {})),
          'identity' => _IdentityStep(props),
          'documents' => _DocumentsStep(props),
          'purohit' => _PurohitStep(props),
          'rites' => _RitesStep(props),
          'references' => _ReferencesStep(props),
          'temple' => _TempleStep(props),
          'areas' => _AreasStep(props),
          'hours' => _HoursStep(props),
          'astrologer' => _AstrologerStep(props),
          _ => _DoneStep(props),
        },
        if (at > 0) TextButton(onPressed: busy ? null : () => _go(steps[at - 1]), child: Text(l.p17Back)),
      ],
    );
  }
}

/// What every step gets; [onSaved] moves on, with the partner as the server now holds it.
class _Step {
  const _Step({required this.info, required this.partner, required this.roles, required this.onSaved});

  final Json info, partner;
  final Set<String> roles;
  final void Function([Json? updated]) onSaved;
}

class _RolesStep extends StatelessWidget {
  const _RolesStep(this.step, {required this.onNext, required this.onChanged});

  final _Step step;
  final VoidCallback? onNext;
  final VoidCallback onChanged;

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final benefits = textList(step.info['benefits']);
    return Panel(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(l.p17JoinIntro),
          for (final b in benefits) ListTile(leading: const Icon(Icons.check), title: Text(lookup(l, b))),
          for (final role in partnerRoles)
            CheckboxListTile(
              key: ValueKey('role_$role'),
              value: step.roles.contains(role),
              title: Text(lookup(l, 'p17Role_$role')),
              onChanged: (on) {
                on == true ? step.roles.add(role) : step.roles.remove(role);
                onChanged();
              },
            ),
          FilledButton(onPressed: step.roles.isEmpty ? null : onNext, child: Text(l.p17Continue)),
        ],
      ),
    );
  }
}

/// The base of a step with a form: one save button, then on to the next step.
mixin _Saves<T extends StatefulWidget> on State<T>, Busy<T> {
  _Step get step;

  Widget saveButton(Future<Json?> Function() save, {Key? key}) => FilledButton(
    key: key ?? const ValueKey('save'),
    onPressed: busy
        ? null
        : () => run(() async {
            final updated = await save();
            if (updated != null) step.onSaved(updated);
          }),
    child: Text(context.l.p17SaveContinue),
  );

  Widget form(List<Widget> children) => Panel(
    child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, spacing: 8, children: children),
  );

  Widget field(TextEditingController c, String label, {int? max, int lines = 1, TextInputType? keyboard}) => Padding(
    padding: const EdgeInsets.symmetric(vertical: 4),
    child: TextField(
      buildCounter: localCounter,
      controller: c,
      maxLength: max,
      maxLines: lines,
      keyboardType: keyboard,
      decoration: InputDecoration(labelText: label),
    ),
  );
}

class _IdentityStep extends ConsumerStatefulWidget {
  const _IdentityStep(this.step);

  final _Step step;

  @override
  ConsumerState<_IdentityStep> createState() => _IdentityState();
}

class _IdentityState extends ConsumerState<_IdentityStep> with Busy, _Saves {
  @override
  _Step get step => widget.step;

  late final p = step.partner;
  late final _name = TextEditingController(text: '${p['display_name'] ?? ''}');
  late final _years = TextEditingController(text: p['experience_years'] == null ? '' : '${p['experience_years']}');
  late final _photo = TextEditingController(text: '${p['photo_url'] ?? ''}');
  late final _bio = {
    for (final lang in languages.keys) lang: TextEditingController(text: '${(p['bio'] as Map?)?[lang] ?? ''}'),
  };
  final _referrer = TextEditingController();
  late final Set<String> _languages = textList(p['languages']).toSet();
  late bool _listed = p['public_listing'] == true;

  @override
  void dispose() {
    for (final c in [_name, _years, _photo, _referrer, ..._bio.values]) {
      c.dispose();
    }
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    return form([
      field(_name, l.p17DisplayName, max: 80),
      ChipPicker(
        label: l.p17Languages,
        options: languages.keys.toList(),
        selected: _languages,
        name: (c) => languages[c]!,
        onChanged: () => setState(() {}),
      ),
      field(_years, l.p17Experience, keyboard: TextInputType.number),
      field(_photo, l.p17PhotoLink, max: 300),
      for (final lang in languages.keys) field(_bio[lang]!, l.p17Bio(languages[lang]!), max: 1000, lines: 3),
      SwitchListTile(
        value: _listed,
        title: Text(l.p17PublicListing),
        subtitle: Text(l.p17PublicListingHelp),
        onChanged: (v) => setState(() => _listed = v),
      ),
      if (step.partner['exists'] != true) field(_referrer, l.p17ReferredBy, max: 12),
      saveButton(() async {
        if (_name.text.trim().length < 2 || _languages.isEmpty) {
          toast(l.p17FillRequired);
          return null;
        }
        return ref.read(apiProvider).put('/partners/me', {
          'display_name': _name.text.trim(),
          'languages': _languages.toList()..sort(),
          'experience_years': int.tryParse(westernDigits(_years.text.trim())) ?? 0,
          if (_photo.text.trim().isNotEmpty) 'photo_url': _photo.text.trim(),
          'bio': {for (final e in _bio.entries) e.key: e.value.text.trim()},
          'public_listing': _listed,
          if (_referrer.text.trim().isNotEmpty) 'referred_by_code': _referrer.text.trim(),
        });
      }),
    ]);
  }
}

class _DocumentsStep extends ConsumerStatefulWidget {
  const _DocumentsStep(this.step);

  final _Step step;

  @override
  ConsumerState<_DocumentsStep> createState() => _DocumentsState();
}

class _DocumentsState extends ConsumerState<_DocumentsStep> with Busy, _Saves {
  @override
  _Step get step => widget.step;

  final _bank = {
    for (final f in ['account_name', 'account_number', 'ifsc', 'upi', 'pan']) f: TextEditingController(),
  };
  bool _agree = false;

  String get _version => '${step.info['agreement_version'] ?? agreementVersionDefault}';
  bool get _agreed => step.partner['agreement_version'] == _version;

  @override
  void dispose() {
    for (final c in _bank.values) {
      c.dispose();
    }
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final labels = {
      'account_name': l.p17AccountName,
      'account_number': l.p17AccountNumber,
      'ifsc': l.p17Ifsc,
      'upi': l.p17Upi,
      'pan': l.p17Pan,
    };
    return form([
      Text(l.p17DocumentsHelp),
      if (step.partner['has_bank'] == true) Text(l.p17BankSaved),
      if (step.partner['has_pan'] == true) Text(l.p17PanSaved),
      for (final e in _bank.entries) field(e.value, labels[e.key]!, max: 40),
      Padding(padding: const EdgeInsets.symmetric(vertical: 8), child: Text(l.p17AgreementSummary)),
      if (_agreed)
        Text(l.p17Agreed)
      else
        CheckboxListTile(
          key: const ValueKey('agree'),
          value: _agree,
          title: Text(l.p17Agree),
          onChanged: (v) => setState(() => _agree = v == true),
        ),
      saveButton(() async {
        final entered = {
          for (final e in _bank.entries)
            if (e.value.text.trim().isNotEmpty) e.key: e.value.text.trim(),
        };
        if (!_agreed && !_agree) {
          toast(l.p17AgreeNeeded);
          return null;
        }
        final body = {
          if (entered.isNotEmpty) 'bank': entered,
          if (!_agreed) 'agreement': {'version': _version, 'accept': true},
        };
        return body.isEmpty ? step.partner : ref.read(apiProvider).put('/partners/me', body);
      }),
    ]);
  }
}

class _PurohitStep extends ConsumerStatefulWidget {
  const _PurohitStep(this.step);

  final _Step step;

  @override
  ConsumerState<_PurohitStep> createState() => _PurohitState();
}

class _PurohitState extends ConsumerState<_PurohitStep> with Busy, _Saves {
  @override
  _Step get step => widget.step;

  late final Json p = (step.partner['purohit'] as Json?) ?? const {};
  late final Set<String> _traditions = textList(p['traditions']).toSet();
  late final _radius = TextEditingController(text: '${p['home_radius_km'] ?? ''}');
  late bool _online = p['online_sankalp'] == true;
  late bool _accepting = p['accepting'] != false;
  Json? _place;

  @override
  void dispose() {
    _radius.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    return form([
      ChipPicker(
        label: l.p17Traditions,
        options: textList(step.info['traditions']),
        selected: _traditions,
        name: (t) => lookup(l, 'p17Tradition_$t'),
        onChanged: () => setState(() {}),
      ),
      PlaceField(label: l.p17BasePlace, onSelected: (v) => _place = v),
      field(_radius, l.p17Radius, keyboard: TextInputType.number),
      SwitchListTile(value: _online, title: Text(l.p17OnlineSankalp), onChanged: (v) => setState(() => _online = v)),
      SwitchListTile(value: _accepting, title: Text(l.p17Accepting), onChanged: (v) => setState(() => _accepting = v)),
      saveButton(() async {
        if (_traditions.isEmpty) {
          toast(l.p17FillRequired);
          return null;
        }
        return ref.read(apiProvider).write('/partners/me/roles/purohit', {
          'traditions': _traditions.toList()..sort(),
          'home_radius_km': int.tryParse(westernDigits(_radius.text.trim())) ?? 0,
          'latitude': _place?['latitude'] ?? p['latitude'],
          'longitude': _place?['longitude'] ?? p['longitude'],
          'online_sankalp': _online,
          'accepting': _accepting,
        });
      }),
    ]);
  }
}

/// One rite the purohit offers, as typed.
class _Offer {
  _Offer(Json? saved)
    : on = saved != null && saved['active'] != false,
      dakshina = TextEditingController(text: rupeesOf(saved?['dakshina_paise'])),
      samagri = TextEditingController(text: rupeesOf(saved?['samagri_paise'])),
      travel = TextEditingController(text: rupeesOf(saved?['travel_paise'])),
      included = saved?['samagri_included'] == true,
      temple = saved?['temple_id'] as String?;

  bool on, included;
  final TextEditingController dakshina, samagri, travel;
  String? temple;
}

class _RitesStep extends ConsumerStatefulWidget {
  const _RitesStep(this.step);

  final _Step step;

  @override
  ConsumerState<_RitesStep> createState() => _RitesState();
}

class _RitesState extends ConsumerState<_RitesStep> with Busy, _Saves {
  @override
  _Step get step => widget.step;

  final _offers = <String, _Offer>{};

  @override
  void dispose() {
    for (final o in _offers.values) {
      o.dakshina.dispose();
      o.samagri.dispose();
      o.travel.dispose();
    }
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final temples = jsonList(step.partner['temples']).where((t) => t['status'] == 'verified').toList();
    final saved = {for (final r in jsonList(step.partner['rites'])) '${r['rite_key']}': r};
    return Loader<Json>(
      id: lang,
      load: () => ref.read(apiProvider).read('/rites', query: {'lang': lang}),
      builder: (context, reply) {
        final rites = jsonList(reply['items']);
        return form([
          Text(l.p17RitesHelp),
          for (final rite in rites) ..._rite(context, rite, saved, temples, lang),
          saveButton(() async {
            final items = <Json>[];
            for (final rite in rites) {
              final o = _offers['${rite['key']}'];
              if (o == null || !o.on) continue;
              final dakshina = paiseOf(o.dakshina.text);
              if (dakshina == null) {
                toast(l.p17FillRequired);
                return null;
              }
              items.add({
                'rite_key': rite['key'],
                'dakshina_paise': dakshina,
                'samagri_included': o.included,
                'samagri_paise': o.included ? 0 : paiseOf(o.samagri.text) ?? 0,
                'travel_paise': paiseOf(o.travel.text) ?? 0,
                'temple_id': ?o.temple,
                'active': true,
              });
            }
            if (items.isEmpty) {
              toast(l.p17ChooseRite);
              return null;
            }
            return ref.read(apiProvider).put('/partners/me/rites', {'items': items});
          }),
        ]);
      },
    );
  }

  List<Widget> _rite(BuildContext context, Json rite, Map<String, Json> saved, List<Json> temples, String lang) {
    final l = context.l;
    final key = '${rite['key']}';
    final o = _offers.putIfAbsent(key, () => _Offer(saved[key]));
    return [
      CheckboxListTile(
        key: ValueKey('rite_$key'),
        value: o.on,
        title: Text('${rite['name']}'),
        subtitle: Text(l.p17DakshinaRange(money(rite['min_paise'], lang), money(rite['max_paise'], lang))),
        onChanged: (v) => setState(() => o.on = v == true),
      ),
      if (o.on) ...[
        field(o.dakshina, l.p17Dakshina, keyboard: TextInputType.number),
        CheckboxListTile(
          value: o.included,
          title: Text(l.p17SamagriIncluded),
          onChanged: (v) => setState(() => o.included = v == true),
        ),
        if (!o.included) field(o.samagri, l.p17Samagri, keyboard: TextInputType.number),
        field(o.travel, l.p17Travel, keyboard: TextInputType.number),
        if (temples.isNotEmpty)
          DropdownButtonFormField<String>(
            initialValue: o.temple ?? '',
            isExpanded: true,
            decoration: InputDecoration(labelText: l.p17Temple),
            items: [
              DropdownMenuItem(value: '', child: Text(l.p17NoTemple)),
              for (final t in temples) DropdownMenuItem(value: '${t['id']}', child: Text('${t['temple_name']}')),
            ],
            onChanged: (v) => o.temple = v == '' ? null : v,
          ),
      ],
    ];
  }
}

class _ReferencesStep extends ConsumerStatefulWidget {
  const _ReferencesStep(this.step);

  final _Step step;

  @override
  ConsumerState<_ReferencesStep> createState() => _ReferencesState();
}

class _ReferencesState extends ConsumerState<_ReferencesStep> with Busy, _Saves {
  @override
  _Step get step => widget.step;

  late final _saved = jsonList(step.partner['references']);
  late final _count = (step.info['references_required'] as int? ?? 2).clamp(1, 4);
  late final _rows = [
    for (var i = 0; i < _count; i++)
      {
        for (final f in ['name', 'phone', 'relation'])
          f: TextEditingController(text: i < _saved.length ? '${_saved[i][f] ?? ''}' : ''),
      },
  ];

  @override
  void dispose() {
    for (final r in _rows) {
      for (final c in r.values) {
        c.dispose();
      }
    }
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return form([
      Text(l.p17ReferencesHelp),
      for (final (i, r) in _rows.indexed) ...[
        Text(l.p17Reference(digits(i + 1, lang)), style: context.text.titleSmall),
        field(r['name']!, l.fullName, max: 80),
        field(r['phone']!, l.p17Phone, max: 20, keyboard: TextInputType.phone),
        field(r['relation']!, l.p17ReferenceRelation, max: 80),
      ],
      saveButton(() async {
        final items = [
          for (final r in _rows)
            if (r.values.every((c) => c.text.trim().isNotEmpty))
              {for (final e in r.entries) e.key: e.key == 'phone' ? plainPhone(e.value.text) : e.value.text.trim()},
        ];
        if (items.length < _count) {
          toast(l.p17FillRequired);
          return null;
        }
        return ref.read(apiProvider).put('/partners/me/references', {'items': items});
      }),
    ]);
  }
}

class _TempleStep extends ConsumerStatefulWidget {
  const _TempleStep(this.step);

  final _Step step;

  @override
  ConsumerState<_TempleStep> createState() => _TempleState();
}

class _TempleState extends ConsumerState<_TempleStep> with Busy, _Saves {
  @override
  _Step get step => widget.step;

  final _name = TextEditingController();
  late final _temples = [...jsonList(step.partner['temples'])];

  @override
  void dispose() {
    _name.dispose();
    super.dispose();
  }

  Future<void> _upload() async {
    final l = context.l;
    final name = _name.text.trim();
    if (name.length < 3) return toast(l.p17FillRequired);
    final file = await ref.read(pickProofProvider)();
    if (file == null) return;
    await run(() async {
      final added = await ref
          .read(apiProvider)
          .sendFile(
            '/partners/me/temple-authorisations?temple_name=${Uri.encodeQueryComponent(name)}',
            file.bytes,
            file.type,
          );
      if (mounted) {
        setState(() {
          _temples.add(added);
          _name.clear();
        });
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    return form([
      Text(l.p17TempleHelp),
      for (final t in _temples)
        ListTile(title: Text('${t['temple_name']}'), subtitle: Text(lookup(l, 'p17Temple_${t['status']}'))),
      field(_name, l.p17TempleName, max: 160),
      OutlinedButton.icon(
        onPressed: busy ? null : _upload,
        icon: const Icon(Icons.upload_file),
        label: Text(l.p17UploadLetter),
      ),
      FilledButton(
        key: const ValueKey('save'),
        onPressed: busy ? null : () => step.onSaved({...step.partner, 'temples': _temples}),
        child: Text(l.p17Continue),
      ),
    ]);
  }
}

class _AreasStep extends ConsumerStatefulWidget {
  const _AreasStep(this.step);

  final _Step step;

  @override
  ConsumerState<_AreasStep> createState() => _AreasState();
}

class _AreasState extends ConsumerState<_AreasStep> with Busy, _Saves {
  @override
  _Step get step => widget.step;

  /// The same areas serve every role chosen.
  late final List<Json> _areas = [
    for (final role in partnerRoles)
      if (step.roles.contains(role)) ...jsonList((step.partner['areas'] as Map?)?[role]),
    ...jsonList((step.partner['progress'] as Map?)?['areas']),
  ];
  Json? _adding;
  int _version = 0;

  String _key(Json a) => '${a['state']}|${a['district']}|${a['taluka'] ?? ''}';

  void _add() {
    final a = _adding;
    if (a == null) return;
    setState(() {
      if (!_areas.any((x) => _key(x) == _key(a))) _areas.add(a);
      _adding = null;
      _version++;
    });
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final unique = {for (final a in _areas) _key(a): a};
    return form([
      Text(l.p17AreasHelp),
      for (final a in unique.values)
        InputChip(
          label: Text(
            ['${a['taluka'] ?? ''}', '${a['district']}', '${a['state']}'].where((v) => v.isNotEmpty).join(', '),
          ),
          onDeleted: () => setState(() => _areas.removeWhere((x) => _key(x) == _key(a))),
        ),
      AreaPicker(key: ValueKey(_version), onChanged: (a) => _adding = a),
      OutlinedButton(key: const ValueKey('addArea'), onPressed: _add, child: Text(l.p17AddArea)),
      saveButton(() async {
        _add();
        final items = {for (final a in _areas) _key(a): a}.values.toList();
        if (items.isEmpty) {
          toast(l.p17FillRequired);
          return null;
        }
        final api = ref.read(apiProvider);
        var saved = step.partner;
        var waiting = false;
        for (final role in partnerRoles) {
          // the astrologer role exists only once the application is in: its areas are saved on the astrologer step
          if (!step.roles.contains(role)) continue;
          if (((step.partner['roles'] as Map?) ?? const {})[role] == null && role == 'astrologer') {
            waiting = true;
            continue;
          }
          saved = await api.put('/partners/me/areas/$role', {'items': items});
        }
        return {
          ...saved,
          'areas': {for (final role in step.roles) role: items},
          'pending_areas': waiting ? items : null,
        };
      }),
    ]);
  }
}

class _HoursStep extends ConsumerStatefulWidget {
  const _HoursStep(this.step);

  final _Step step;

  @override
  ConsumerState<_HoursStep> createState() => _HoursState();
}

class _HoursState extends ConsumerState<_HoursStep> with Busy, _Saves {
  @override
  _Step get step => widget.step;

  late final _saved = {for (final h in jsonList(step.partner['hours'])) h['weekday'] as int: h};
  late final _days = [
    for (var d = 0; d < 7; d++)
      (
        start: TextEditingController(text: '${_saved[d]?['start'] ?? ''}'),
        end: TextEditingController(text: '${_saved[d]?['end'] ?? ''}'),
      ),
  ];
  late final Set<String> _blocked = textList(step.partner['blocked_dates']).toSet();

  @override
  void dispose() {
    for (final d in _days) {
      d.start.dispose();
      d.end.dispose();
    }
    super.dispose();
  }

  Future<void> _block() async {
    final now = DateTime.now();
    final day = await showDatePicker(
      context: context,
      initialDate: now,
      firstDate: now,
      lastDate: now.add(const Duration(days: 730)),
    );
    if (day != null && mounted) setState(() => _blocked.add(day.toIso8601String().substring(0, 10)));
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return form([
      Text(l.p17HoursHelp),
      for (final (d, c) in _days.indexed) ...[
        Text(dayName(context, d), style: context.text.titleSmall),
        Row(
          spacing: 8,
          children: [
            for (final (key, label, hint, field) in [
              ('start$d', l.p17From, '09:00', c.start),
              ('end$d', l.p17To, '18:00', c.end),
            ])
              Expanded(
                child: TextField(
                  key: ValueKey(key),
                  controller: field,
                  keyboardType: TextInputType.datetime,
                  decoration: InputDecoration(
                    labelText: label,
                    hintText: hint,
                    suffixIcon: clockButton(context, field),
                  ),
                ),
              ),
          ],
        ),
      ],
      TextButton.icon(
        key: const ValueKey('copyHours'),
        onPressed: () {
          final filled = _days.where((d) => d.start.text.trim().isNotEmpty && d.end.text.trim().isNotEmpty);
          if (filled.isEmpty) return toast(l.p17BadTime);
          final from = filled.first;
          for (final d in _days) {
            d.start.text = from.start.text;
            d.end.text = from.end.text;
          }
        },
        icon: const Icon(Icons.copy_all_outlined),
        label: Text(l.uiCopyToAll),
      ),
      const SizedBox(height: 8),
      Text(l.p17BlockedDates, style: context.text.titleSmall),
      Wrap(
        spacing: 8,
        children: [
          for (final day in _blocked.toList()..sort())
            InputChip(label: Text(digits(day, lang)), onDeleted: () => setState(() => _blocked.remove(day))),
          ActionChip(label: Text(l.p17AddDate), onPressed: _block),
        ],
      ),
      saveButton(() async {
        final time = RegExp(r'^([01]\d|2[0-3]):[0-5]\d$');
        final hours = <Json>[];
        for (final (d, c) in _days.indexed) {
          final start = westernDigits(c.start.text.trim()), end = westernDigits(c.end.text.trim());
          if (start.isEmpty && end.isEmpty) continue;
          if (!time.hasMatch(start) || !time.hasMatch(end) || start.compareTo(end) >= 0) {
            toast(l.p17BadTime);
            return null;
          }
          hours.add({'weekday': d, 'start': start, 'end': end});
        }
        return ref.read(apiProvider).put('/partners/me/hours', {
          'hours': hours,
          'blocked_dates': _blocked.toList()..sort(),
        });
      }),
    ]);
  }
}

class _AstrologerStep extends ConsumerStatefulWidget {
  const _AstrologerStep(this.step);

  final _Step step;

  @override
  ConsumerState<_AstrologerStep> createState() => _AstrologerState();
}

class _AstrologerState extends ConsumerState<_AstrologerStep> with Busy, _Saves {
  @override
  _Step get step => widget.step;

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final added = ((step.partner['roles'] as Map?) ?? const {})['astrologer'] != null;
    return form([
      Text(l.p17AstrologerHelp),
      OutlinedButton(onPressed: () => context.push('/astrologer'), child: Text(l.p17AstrologerApply)),
      if (added) IntroSettings(astrologer: (step.partner['astrologer'] as Json?) ?? const {}),
      saveButton(() async {
        final api = ref.read(apiProvider);
        var saved = step.partner;
        if (!added) saved = await api.write('/partners/me/roles/astrologer', const {});
        final waiting = jsonList((step.partner['progress'] as Map?)?['areas']);
        final areas = waiting.isNotEmpty ? waiting : jsonList((step.partner['areas'] as Map?)?['astrologer']);
        if (areas.isNotEmpty) saved = await api.put('/partners/me/areas/astrologer', {'items': areas});
        return {...saved, 'pending_areas': null}; // they are saved on the role now
      }),
    ]);
  }
}

/// The astrologer's choice of first sessions at the intro price, and visits at their place.
class IntroSettings extends ConsumerStatefulWidget {
  const IntroSettings({super.key, required this.astrologer});

  final Json astrologer;

  @override
  ConsumerState<IntroSettings> createState() => _IntroSettingsState();
}

class _IntroSettingsState extends ConsumerState<IntroSettings> with Busy {
  late bool _intro = widget.astrologer['intro_opt_in'] == true;
  late final _fee = TextEditingController(text: rupeesOf(widget.astrologer['inperson_paise']));
  late final _address = TextEditingController(text: '${widget.astrologer['office_address'] ?? ''}');

  @override
  void dispose() {
    _fee.dispose();
    _address.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        SwitchListTile(
          key: const ValueKey('introOptIn'),
          value: _intro,
          title: Text(l.p17IntroOptIn),
          subtitle: Text(l.p17IntroOptInHelp),
          onChanged: busy
              ? null
              : (v) => run(() async {
                  await ref.read(apiProvider).put('/astrologer/intro', {'opt_in': v});
                  if (mounted) setState(() => _intro = v);
                }),
        ),
        TextField(
          controller: _fee,
          keyboardType: TextInputType.number,
          decoration: InputDecoration(labelText: l.p17InPersonFee, helperText: l.p17InPersonFeeHelp),
        ),
        TextField(
          buildCounter: localCounter,
          controller: _address,
          maxLines: 3,
          maxLength: 300,
          decoration: InputDecoration(labelText: l.p17OfficeAddress, helperText: l.p17OfficeAddressHelp),
        ),
        OutlinedButton(
          key: const ValueKey('saveInPerson'),
          onPressed: busy
              ? null
              : () => run(() async {
                  final fee = paiseOf(_fee.text);
                  if (fee != null && _address.text.trim().isEmpty) throw ApiException('somethingWrong');
                  await ref.read(apiProvider).put('/astrologer/in-person', {
                    'inperson_paise': fee,
                    'office_address': _address.text.trim(),
                  });
                }, done: l.p17Saved),
          child: Text(l.p17SaveInPerson),
        ),
      ],
    );
  }
}

class _DoneStep extends ConsumerWidget {
  const _DoneStep(this.step);

  final _Step step;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final roles = (step.partner['roles'] as Map?) ?? const {};
    final code = '${step.partner['referral_code'] ?? ''}';
    return Panel(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(l.p17ApplicationSent),
          for (final e in roles.entries)
            ListTile(
              title: Text(lookup(l, 'p17Role_${e.key}')),
              subtitle: Text(lookup(l, 'p17RoleStatus_${(e.value as Map)['status']}')),
            ),
          if (code.isNotEmpty)
            ListTile(
              title: Text(l.p17ReferralCode(code)),
              trailing: IconButton(
                tooltip: MaterialLocalizations.of(context).copyButtonLabel,
                icon: const Icon(Icons.copy),
                onPressed: () => Clipboard.setData(ClipboardData(text: code)),
              ),
            ),
          FilledButton(onPressed: () => context.push('/partner'), child: Text(l.p17Dashboard)),
        ],
      ),
    );
  }
}
