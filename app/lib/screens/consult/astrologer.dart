import 'dart:async';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../api.dart';
import '../../generated/strings.g.dart';
import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../free/entry.dart';
import '../money/common.dart';
import 'common.dart';

/// Astrologer mode. Onboarding, profile and earnings stay reachable with consultation switched off.
class AstrologerDeskScreen extends ConsumerStatefulWidget {
  const AstrologerDeskScreen({super.key});

  @override
  ConsumerState<AstrologerDeskScreen> createState() => _AstrologerDeskScreenState();
}

class _AstrologerDeskScreenState extends ConsumerState<AstrologerDeskScreen> {
  @override
  Widget build(BuildContext context) => Shell(
    title: context.l.dashboard,
    child: PageBody(maxWidth: 700, children: [AccountGate(builder: (context) => const _Desk())]),
  );
}

class _Desk extends ConsumerStatefulWidget {
  const _Desk();

  @override
  ConsumerState<_Desk> createState() => _DeskState();
}

class _DeskState extends ConsumerState<_Desk> with Busy {
  Map<String, dynamic>? _status;
  Object? _error;
  bool _loaded = false;

  Api get _api => ref.read(apiProvider);

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      // asked as a question, so that "not an astrologer yet" is an answer and not an error in the browser's console
      final status = await _api.read('/astrologer/status', query: {'probe': '1'}, auth: true);
      _status = status['applied'] == false ? null : status;
      _error = null;
    } on ApiException catch (e) {
      if (e.code == 'notAstrologer') {
        _status = null;
        _error = null;
      } else {
        _error = e;
      }
    }
    if (mounted) setState(() => _loaded = true);
  }

  Future<bool> _send(Future<void> Function() action) => run(() async {
    if (!await confirmAdult(context, _api)) return;
    await action();
    await _load();
  }, done: context.l.saved);

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    if (_error != null) {
      return Notice(
        icon: Icons.cloud_off_outlined,
        message: context.message(_error!),
        action: l.retry,
        onAction: _load,
      );
    }
    if (!_loaded) return const Skeleton();
    final s = _status;
    if (s == null) return ApplicationForm(send: _send);
    final state = '${s['status']}';
    final open = consultOpen(ref);
    final agreed = s['agreement_version'] == s['agreement_needed'];
    final lang = ref.watch(settingsProvider).lang;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Panel(
          title: '${s['display_name']}',
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(lookup(l, 'appStatus_$state')),
              if (s['interview_at'] != null && state != 'approved')
                Text(l.interviewAt(longDay(s['interview_at'], lang))),
              if (!open) Text(l.consultOff),
              TextButton.icon(onPressed: _load, icon: const Icon(Icons.refresh), label: Text(l.refresh)),
            ],
          ),
        ),
        if (state == 'rejected') ApplicationForm(send: _send),
        if (state == 'applied' && s['test_done'] != true) SkillsTest(send: _send),
        if (state != 'rejected' && !agreed)
          Panel(
            title: l.agreementTitle,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(l.agreementText),
                const SizedBox(height: 8),
                FilledButton(
                  onPressed: busy
                      ? null
                      : () => _send(
                          () => _api.write('/astrologer/agreement', {'version': s['agreement_needed'], 'accept': true}),
                        ),
                  child: Text(l.acceptAgreement),
                ),
              ],
            ),
          ),
        if (state == 'approved') ...[
          if (s['kyc_status'] != 'verified' && s['has_bank'] == true)
            Panel(title: l.payoutSetup, child: Text(lookup(l, 'kyc_${s['kyc_status']}')))
          else if (s['kyc_status'] != 'verified')
            PayoutSetup(send: _send, kyc: '${s['kyc_status']}')
          else if (open) ...[
            Panel(
              child: SwitchListTile(
                title: Text(l.goOnline),
                subtitle: Text(s['online'] == true ? l.statusOnline : l.statusOffline),
                value: s['online'] == true,
                onChanged: busy ? null : (v) => _send(() => _api.put('/astrologer/status', {'online': v})),
              ),
            ),
            const IncomingList(),
          ],
          if (s['bank_payouts'] == true)
            BankForm(send: _send, saved: s['has_bank'] == true, hasPan: s['has_pan'] == true),
          RateForm(send: _send, rates: (s['rates'] as Map).cast<String, dynamic>()),
          ProfileForm(send: _send, status: s),
          HoursForm(send: _send, id: '${s['id']}'),
          Panel(
            child: SwitchListTile(
              title: Text(l.publicListing),
              subtitle: Text(l.publicListingHelp),
              value: s['public_listing'] == true,
              onChanged: busy ? null : (v) => _send(() => _api.put('/astrologer/public-listing', {'listed': v})),
            ),
          ),
        ],
        Panel(
          child: Column(
            children: [
              for (final (icon, title, path) in [
                (Icons.event_outlined, l.calendarTitle, '/astrologer/calendar'),
                (Icons.currency_rupee, l.earningsTitle, '/astrologer/earnings'),
                (Icons.history, l.consultHistory, '/consult/history'),
              ])
                ListTile(
                  leading: Icon(icon),
                  title: Text(title),
                  trailing: const Icon(Icons.chevron_right),
                  onTap: () => context.push(path),
                ),
            ],
          ),
        ),
      ],
    );
  }
}

typedef Send = Future<bool> Function(Future<void> Function());

InputDecoration _label(String text) => InputDecoration(labelText: text);

class ApplicationForm extends ConsumerStatefulWidget {
  const ApplicationForm({super.key, required this.send});

  final Send send;

  @override
  ConsumerState<ApplicationForm> createState() => _ApplicationFormState();
}

class _ApplicationFormState extends ConsumerState<ApplicationForm> {
  final _name = TextEditingController(), _years = TextEditingController(), _sample = TextEditingController();
  final _systems = <String>{}, _languages = <String>{}, _skills = <String>{};

  @override
  void dispose() {
    for (final c in [_name, _years, _sample]) {
      c.dispose();
    }
    super.dispose();
  }

  void _submit() {
    final years = int.tryParse(_years.text.trim());
    final name = _name.text.trim(), sample = _sample.text.trim();
    if (name.length < 2 ||
        years == null ||
        years > 80 ||
        years < 0 ||
        sample.length < 20 ||
        _systems.isEmpty ||
        _languages.isEmpty ||
        _skills.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(context.l.checkFields)));
      return;
    }
    widget.send(
      () => ref.read(apiProvider).write('/astrologer/application', {
        'display_name': name,
        'experience_years': years,
        'systems': _systems.toList(),
        'languages': _languages.toList(),
        'skills': _skills.toList(),
        'sample_work': sample,
      }),
    );
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    void redraw() => setState(() {});
    return Panel(
      title: l.applyTitle,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          TextField(buildCounter: localCounter, controller: _name, maxLength: 80, decoration: _label(l.displayName)),
          TextField(controller: _years, keyboardType: TextInputType.number, decoration: _label(l.experienceYears)),
          const SizedBox(height: 12),
          ChipPicker(
            label: l.systemsLabel,
            options: systems,
            selected: _systems,
            name: (s) => skillName(context, s),
            onChanged: redraw,
          ),
          ChipPicker(
            label: l.languagesLabel,
            options: languages.keys.toList(),
            selected: _languages,
            name: (s) => languages[s]!,
            onChanged: redraw,
          ),
          ChipPicker(
            label: l.skillsLabel,
            options: consultSkills,
            selected: _skills,
            name: (s) => skillName(context, s),
            onChanged: redraw,
          ),
          TextField(
            buildCounter: localCounter,
            controller: _sample,
            minLines: 3,
            maxLines: 8,
            maxLength: 4000,
            decoration: _label(l.sampleWork),
          ),
          FilledButton(onPressed: _submit, child: Text(l.submitApplication)),
        ],
      ),
    );
  }
}

class SkillsTest extends ConsumerStatefulWidget {
  const SkillsTest({super.key, required this.send});

  final Send send;

  @override
  ConsumerState<SkillsTest> createState() => _SkillsTestState();
}

class _SkillsTestState extends ConsumerState<SkillsTest> {
  Map<String, dynamic>? _test;
  Object? _error;
  final _answers = <String, TextEditingController>{};

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() => _error = null);
    try {
      final t = await ref.read(apiProvider).read('/astrologer/test', auth: true);
      if (!mounted) return;
      setState(() {
        _test = t;
        for (final c in (t['charts'] as List).cast<Map<String, dynamic>>()) {
          _answers['${c['id']}'] = TextEditingController();
        }
      });
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e);
    }
  }

  @override
  void dispose() {
    for (final c in _answers.values) {
      c.dispose();
    }
    super.dispose();
  }

  void _submit() {
    if (_answers.values.any((c) => c.text.trim().length < 20)) {
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(context.l.checkFields)));
      return;
    }
    widget.send(
      () => ref.read(apiProvider).write('/astrologer/test', {
        'answers': [
          for (final e in _answers.entries) {'chart_id': e.key, 'text': e.value.text.trim()},
        ],
      }),
    );
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    if (_error != null) {
      return Notice(
        icon: Icons.cloud_off_outlined,
        message: context.message(_error!),
        action: l.retry,
        onAction: _load,
      );
    }
    if (_test == null) return const Skeleton(rows: 2);
    String chart(Map<String, dynamic> c) =>
        '${formatDate('${c['birth_date']}', lang)} ${digits('${c['birth_time']}', lang)} · '
        '${digits('${c['latitude']}, ${c['longitude']}', lang)}';
    return Panel(
      title: l.skillsTest,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(l.testHelp),
          for (final c in (_test!['charts'] as List).cast<Map<String, dynamic>>()) ...[
            const SizedBox(height: 12),
            Text(chart(c), style: context.text.titleSmall),
            Semantics(
              label: '${l.skillsTest}: ${chart(c)}',
              child: TextField(
                buildCounter: localCounter,
                controller: _answers['${c['id']}'],
                minLines: 3,
                maxLines: 10,
                maxLength: 2500,
              ),
            ),
          ],
          FilledButton(onPressed: _submit, child: Text(l.submitTest)),
        ],
      ),
    );
  }
}

class PayoutSetup extends ConsumerStatefulWidget {
  const PayoutSetup({super.key, required this.send, required this.kyc});

  final Send send;
  final String kyc;

  @override
  ConsumerState<PayoutSetup> createState() => _PayoutSetupState();
}

class _PayoutSetupState extends ConsumerState<PayoutSetup> {
  final _email = TextEditingController(), _phone = TextEditingController();

  @override
  void dispose() {
    _email.dispose();
    _phone.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    return Panel(
      title: l.payoutSetup,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(lookup(l, 'kyc_${widget.kyc}')),
          Text(l.payoutHelp),
          TextField(controller: _email, keyboardType: TextInputType.emailAddress, decoration: _label(l.emailAddress)),
          TextField(controller: _phone, keyboardType: TextInputType.phone, decoration: _label(l.phoneLabel)),
          const SizedBox(height: 12),
          FilledButton(
            onPressed: () => widget.send(
              () => ref.read(apiProvider).write('/astrologer/payout-account', {
                'email': _email.text.trim(),
                'phone': _phone.text.trim(),
              }),
            ),
            child: Text(l.save),
          ),
        ],
      ),
    );
  }
}

/// Where payouts by bank transfer go. The numbers are not shown again once saved.
class BankForm extends ConsumerStatefulWidget {
  const BankForm({super.key, required this.send, required this.saved, required this.hasPan});

  final Send send;
  final bool saved, hasPan;

  @override
  ConsumerState<BankForm> createState() => _BankFormState();
}

class _BankFormState extends ConsumerState<BankForm> {
  final _holder = TextEditingController(),
      _account = TextEditingController(),
      _ifsc = TextEditingController(),
      _upi = TextEditingController(),
      _pan = TextEditingController();

  List<TextEditingController> get _fields => [_holder, _account, _ifsc, _upi, _pan];

  @override
  void dispose() {
    for (final field in _fields) {
      field.dispose();
    }
    super.dispose();
  }

  Future<void> _save() async {
    final holder = _holder.text.trim(), account = _account.text.trim(), upi = _upi.text.trim();
    final ifsc = _ifsc.text.trim().toUpperCase(), pan = _pan.text.trim().toUpperCase();
    final byUpi = upi.isNotEmpty && account.isEmpty && ifsc.isEmpty;
    final byAccount = upi.isEmpty && account.isNotEmpty && ifsc.isNotEmpty;
    final ascii = RegExp(r'^[ -~]*[A-Za-z][ -~]*$');
    if (holder.length < 2 || !ascii.hasMatch(holder) || !(byUpi || byAccount)) {
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(context.l.checkFields)));
      return;
    }
    final saved = await widget.send(
      () => ref.read(apiProvider).put('/astrologer/bank', {
        'account_name': holder,
        'account_number': account,
        'ifsc': ifsc,
        'upi': upi,
        'pan': pan,
      }),
    );
    if (saved && mounted) {
      for (final field in _fields) {
        field.clear();
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    return Panel(
      title: l.bankTitle,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(l.bankHelp),
          Text(l.bankChangeNote),
          if (widget.saved) Text(l.bankSavedAlready),
          TextField(
            buildCounter: localCounter,
            controller: _holder,
            maxLength: 120,
            decoration: _label(l.accountHolder),
          ),
          TextField(controller: _account, keyboardType: TextInputType.number, decoration: _label(l.accountNumber)),
          TextField(controller: _ifsc, decoration: _label(l.ifscCode)),
          TextField(controller: _upi, decoration: _label(l.upiId)),
          TextField(controller: _pan, decoration: _label(l.panNumber)),
          if (widget.hasPan) Text(l.panKept),
          const SizedBox(height: 12),
          FilledButton(onPressed: _save, child: Text(l.save)),
        ],
      ),
    );
  }
}

class RateForm extends ConsumerStatefulWidget {
  const RateForm({super.key, required this.send, required this.rates});

  final Send send;
  final Map<String, dynamic> rates;

  @override
  ConsumerState<RateForm> createState() => _RateFormState();
}

class _RateFormState extends ConsumerState<RateForm> {
  late final _fields = {
    for (final type in consultTypes.keys)
      type: TextEditingController(text: widget.rates[type] == null ? '' : '${(widget.rates[type] as int) / 100}'),
  };

  @override
  void dispose() {
    for (final field in _fields.values) {
      field.dispose();
    }
    super.dispose();
  }

  void _save() {
    final body = <String, int>{};
    for (final entry in _fields.entries) {
      final rupees = double.tryParse(entry.value.text.trim());
      if (rupees != null && rupees > 0) body[entry.key] = (rupees * 100).round();
    }
    if (body.isEmpty) return;
    widget.send(() => ref.read(apiProvider).put('/astrologer/rates', body));
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    return Panel(
      title: l.ratesTitle,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          for (final entry in _fields.entries)
            if (entry.key == 'chat' || ref.watch(flagProvider(consultTypes[entry.key]!)))
              Padding(
                padding: const EdgeInsets.only(bottom: 8),
                child: TextField(
                  controller: entry.value,
                  keyboardType: const TextInputType.numberWithOptions(decimal: true),
                  decoration: _label(switch (entry.key) {
                    'voice' => l.voiceRateRupees,
                    'video' => l.videoRateRupees,
                    _ => l.rateRupees,
                  }),
                ),
              ),
          const SizedBox(height: 4),
          FilledButton(onPressed: _save, child: Text(l.save)),
        ],
      ),
    );
  }
}

class ProfileForm extends ConsumerStatefulWidget {
  const ProfileForm({super.key, required this.send, required this.status});

  final Send send;
  final Map<String, dynamic> status;

  @override
  ConsumerState<ProfileForm> createState() => _ProfileFormState();
}

class _ProfileFormState extends ConsumerState<ProfileForm> {
  late final _name = TextEditingController(text: '${widget.status['display_name']}');
  late final _photo = TextEditingController(text: '${widget.status['photo_url'] ?? ''}');
  late final _bio = {
    for (final lang in languages.keys)
      lang: TextEditingController(text: '${(widget.status['bio'] as Map?)?[lang] ?? ''}'),
  };
  late final _languages = {...(widget.status['languages'] as List).cast<String>()};
  late final _skills = {...(widget.status['skills'] as List).cast<String>()};

  @override
  void dispose() {
    for (final c in [_name, _photo, ..._bio.values]) {
      c.dispose();
    }
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    void redraw() => setState(() {});
    return Card(
      child: ExpansionTile(
        title: Text(l.profileTitle),
        childrenPadding: const EdgeInsets.all(16),
        expandedCrossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          TextField(buildCounter: localCounter, controller: _name, maxLength: 80, decoration: _label(l.displayName)),
          for (final e in _bio.entries)
            TextField(
              buildCounter: localCounter,
              controller: e.value,
              minLines: 2,
              maxLines: 6,
              maxLength: 1000,
              decoration: _label(l.bioIn(languages[e.key]!)),
            ),
          TextField(controller: _photo, keyboardType: TextInputType.url, decoration: _label(l.photoLink)),
          const SizedBox(height: 12),
          ChipPicker(
            label: l.languagesLabel,
            options: languages.keys.toList(),
            selected: _languages,
            name: (s) => languages[s]!,
            onChanged: redraw,
          ),
          ChipPicker(
            label: l.skillsLabel,
            options: {...consultSkills, ..._skills}.toList(),
            selected: _skills,
            name: (s) => skillName(context, s),
            onChanged: redraw,
          ),
          FilledButton(
            onPressed: () => widget.send(
              () => ref.read(apiProvider).put('/astrologer/profile', {
                'display_name': _name.text.trim(),
                'bio': {for (final e in _bio.entries) e.key: e.value.text.trim()},
                'photo_url': _photo.text.trim(),
                if (_languages.isNotEmpty) 'languages': _languages.toList(),
                if (_skills.isNotEmpty) 'skills': _skills.toList(),
              }),
            ),
            child: Text(l.save),
          ),
        ],
      ),
    );
  }
}

/// The weekly calendar, replaced as a whole. The server's status does not carry it, so it is read from the public
/// profile.
class HoursForm extends ConsumerStatefulWidget {
  const HoursForm({super.key, required this.send, required this.id});

  final Send send;
  final String id;

  @override
  ConsumerState<HoursForm> createState() => _HoursFormState();
}

class _HoursFormState extends ConsumerState<HoursForm> {
  final _slots = <Map<String, dynamic>>[];
  int _day = 0;
  final _from = TextEditingController(text: '10:00'), _to = TextEditingController(text: '13:00');
  static final _time = RegExp(r'^([01]\d|2[0-3]):[0-5]\d$');

  @override
  void initState() {
    super.initState();
    ref.read(apiProvider).read('/astrologers/${widget.id}', auth: true).then((a) {
      if (mounted) setState(() => _slots.addAll((a['availability'] as List).cast<Map<String, dynamic>>()));
    }, onError: (_) {});
  }

  @override
  void dispose() {
    _from.dispose();
    _to.dispose();
    super.dispose();
  }

  void _add() {
    final from = _from.text.trim(), to = _to.text.trim();
    if (!_time.hasMatch(from) || !_time.hasMatch(to) || from.compareTo(to) >= 0) {
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(context.l.badSlot)));
      return;
    }
    setState(() => _slots.add({'weekday': _day, 'start': from, 'end': to}));
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    return Card(
      child: ExpansionTile(
        title: Text(l.availability),
        childrenPadding: const EdgeInsets.all(16),
        expandedCrossAxisAlignment: CrossAxisAlignment.stretch,
        maintainState: true,
        children: [
          for (final s in _slots)
            ListTile(
              contentPadding: EdgeInsets.zero,
              title: Text('${dayName(context, s['weekday'] as int)}: ${s['start']} - ${s['end']}'),
              trailing: IconButton(
                tooltip: l.remove,
                icon: const Icon(Icons.delete_outline),
                onPressed: () => setState(() => _slots.remove(s)),
              ),
            ),
          DropdownButtonFormField<int>(
            initialValue: _day,
            items: [for (var i = 0; i < 7; i++) DropdownMenuItem(value: i, child: Text(dayName(context, i)))],
            onChanged: (v) => _day = v ?? 0,
          ),
          Row(
            children: [
              Expanded(
                child: TextField(controller: _from, decoration: _label(l.slotFrom)),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: TextField(controller: _to, decoration: _label(l.slotTo)),
              ),
            ],
          ),
          const SizedBox(height: 12),
          OutlinedButton.icon(onPressed: _add, icon: const Icon(Icons.add), label: Text(l.addSlot)),
          const SizedBox(height: 8),
          FilledButton(
            onPressed: () =>
                widget.send(() => ref.read(apiProvider).write('/astrologer/availability', {'slots': _slots})),
            child: Text(l.save),
          ),
        ],
      ),
    );
  }
}

/// Requests and running sessions, asked again every few seconds while the screen is open.
class IncomingList extends ConsumerStatefulWidget {
  const IncomingList({super.key});

  @override
  ConsumerState<IncomingList> createState() => _IncomingListState();
}

class _IncomingListState extends ConsumerState<IncomingList> {
  List<Map<String, dynamic>> _items = const [];
  Timer? _poll;

  @override
  void initState() {
    super.initState();
    _load();
    _poll = Timer.periodic(const Duration(seconds: 5), (_) => _load());
  }

  @override
  void dispose() {
    _poll?.cancel();
    super.dispose();
  }

  Future<void> _load() async {
    try {
      final reply = await ref.read(apiProvider).read('/astrologer/sessions', auth: true);
      if (mounted) setState(() => _items = (reply['items'] as List).cast<Map<String, dynamic>>());
    } on ApiException {
      // the next round tries again
    }
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Panel(
      title: l.incoming,
      child: Semantics(
        liveRegion: true,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            if (_items.isEmpty) Text(l.noIncoming),
            for (final s in _items)
              ListTile(
                contentPadding: EdgeInsets.zero,
                leading: Icon(s['state'] == 'requested' ? Icons.notifications_active_outlined : Icons.forum_outlined),
                title: Text(s['state'] == 'requested' ? l.consultRequest : l.chatTab),
                subtitle: Text(perMinute(context, s['rate_paise'], lang)),
                trailing: FilledButton(
                  onPressed: () async {
                    await context.push('/consult/session/${s['id']}');
                    _load();
                  },
                  child: Text(l.open),
                ),
              ),
          ],
        ),
      ),
    );
  }
}

class EarningsScreen extends ConsumerStatefulWidget {
  const EarningsScreen({super.key});

  @override
  ConsumerState<EarningsScreen> createState() => _EarningsScreenState();
}

class _EarningsScreenState extends ConsumerState<EarningsScreen> with Busy {
  final _items = <Map<String, dynamic>>[];
  Map<String, dynamic>? _first, _statement;
  String? _cursor, _month;
  Object? _error;

  @override
  void initState() {
    super.initState();
    _more();
  }

  @override
  void onFailure(Object error) => setState(() => _error = error);

  Future<void> _more() => run(() async {
    final reply = await ref
        .read(apiProvider)
        .read('/astrologer/earnings', query: _cursor == null ? null : {'cursor': _cursor!}, auth: true);
    if (!mounted) return;
    setState(() {
      _first ??= reply;
      _items.addAll((reply['items'] as List).cast<Map<String, dynamic>>());
      _cursor = reply['next_cursor'] as String?;
      _error = null;
    });
  });

  Widget _amount(String label, Object? paise, String lang, {bool bold = false}) => Padding(
    padding: const EdgeInsets.symmetric(vertical: 2),
    child: Row(
      children: [
        Expanded(child: Text(label, style: bold ? context.text.titleSmall : null)),
        const SizedBox(width: 12),
        Text(money(paise, lang), style: bold ? context.text.titleSmall : null),
      ],
    ),
  );

  Widget _earning(Map<String, dynamic> e, String lang) {
    final l = context.l;
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 8),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(longDay(e['at'], lang), style: context.text.titleSmall),
          _amount(l.grossAmount, e['gross_paise'], lang),
          _amount(l.commissionAmount, e['commission_paise'], lang),
          if ((e['reversed_paise'] as int) > 0) _amount(l.reversedAmount, e['reversed_paise'], lang),
          _amount(l.netAmount, e['net_paise'], lang, bold: true),
        ],
      ),
    );
  }

  Widget _payout(Map<String, dynamic> p, String lang) {
    final l = context.l;
    final utr = '${p['utr'] ?? ''}';
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 8),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          _amount(longDay(p['at'], lang), p['amount_paise'], lang, bold: true),
          Text(lookup(l, 'payoutStatus_${p['status']}')),
          Text(l.tdsTcs(money(p['tds_paise'], lang), money(p['tcs_paise'], lang))),
          if (utr.isNotEmpty) Text(l.utrLabel(utr)),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final now = DateTime.now();
    final months = [
      for (var i = 0; i < 6; i++)
        () {
          final m = DateTime(now.year, now.month - i);
          return '${m.year}-${m.month.toString().padLeft(2, '0')}';
        }(),
    ];
    final totals = _statement?['totals'] as Map<String, dynamic>?;
    return Shell(
      title: l.earningsTitle,
      child: PageBody(
        maxWidth: 700,
        children: [
          if (_error != null)
            Notice(icon: Icons.cloud_off_outlined, message: context.message(_error!), action: l.retry, onAction: _more)
          else if (_first == null)
            const Skeleton()
          else ...[
            Panel(
              title: l.outstanding,
              child: Text(money(_first!['outstanding_paise'], lang), style: context.text.headlineMedium),
            ),
            Panel(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  if (_items.isEmpty) Text(l.noEarnings),
                  for (final e in _items) _earning(e, lang),
                  if (_cursor != null) TextButton(onPressed: busy ? null : _more, child: Text(l.loadMore)),
                ],
              ),
            ),
            if ((_first!['payouts'] as List).isNotEmpty)
              Panel(
                title: l.payoutsTitle,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    for (final p in (_first!['payouts'] as List).cast<Map<String, dynamic>>()) _payout(p, lang),
                  ],
                ),
              ),
            Panel(
              title: l.statementMonth,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  DropdownButtonFormField<String>(
                    decoration: InputDecoration(labelText: l.chooseMonth),
                    initialValue: _month,
                    isExpanded: true,
                    items: [
                      for (final m in months)
                        DropdownMenuItem(
                          value: m,
                          child: Text(
                            '${term('months', int.parse(m.substring(5)), lang)} ${digits(m.substring(0, 4), lang)}',
                          ),
                        ),
                    ],
                    onChanged: (m) => run(() async {
                      final reply = await ref
                          .read(apiProvider)
                          .read('/astrologer/statements', query: {'month': m!}, auth: true);
                      setState(() {
                        _month = m;
                        _statement = reply;
                      });
                    }),
                  ),
                  if (totals != null) ...[
                    _amount(l.grossAmount, totals['gross_paise'], lang),
                    _amount(l.commissionAmount, totals['commission_paise'], lang),
                    _amount(l.reversedAmount, totals['reversed_paise'], lang),
                    _amount(l.netAmount, totals['net_paise'], lang, bold: true),
                    for (final e in (_statement!['items'] as List).cast<Map<String, dynamic>>()) _earning(e, lang),
                    if ((_statement!['payouts'] as List).isNotEmpty)
                      Text(l.payoutsTitle, style: context.text.titleSmall),
                    for (final p in (_statement!['payouts'] as List).cast<Map<String, dynamic>>()) _payout(p, lang),
                  ],
                ],
              ),
            ),
          ],
        ],
      ),
    );
  }
}
