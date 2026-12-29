import 'dart:typed_data';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';
import 'package:share_plus/share_plus.dart';

import '../../api.dart';
import '../../generated/strings.g.dart';
import '../../names.dart';
import '../../payments.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../free/entry.dart';
import '../money/common.dart';
import '../money/paged.dart';
import '../pages.dart';
import '../place_field.dart';
import '../trust/trust.dart' show quietProvider;
import '../store.dart' show when;
import 'common.dart';

/// India Standard Time: the muhurta dates and the typed times of a rite are read on this clock.
const _indiaOffset = Duration(hours: 5, minutes: 30);

/// Time zones a payer abroad may be in.
const payerZones = [
  'Asia/Kolkata',
  'Asia/Dubai',
  'Asia/Singapore',
  'Australia/Sydney',
  'Europe/London',
  'Europe/Berlin',
  'America/New_York',
  'America/Chicago',
  'America/Los_Angeles',
  'America/Toronto',
];

/// The UTC instant of a day and clock time in India; a time that already names its offset is kept.
String startInstant(String date, String time) {
  if (time.contains('T')) return DateTime.parse(time).toUtc().toIso8601String();
  final local = DateTime.parse('${date}T${time.length == 5 ? time : time.substring(0, 5)}:00Z');
  return local.subtract(_indiaOffset).toIso8601String();
}

/// The clock time of an ISO time, on the clock it names.
String _hhmm(Object? iso) => '$iso'.length >= 16 ? '$iso'.substring(11, 16) : '$iso';

/// A phone number as the server takes it: western digits, no spaces or dashes.
String plainPhone(String typed) => westernDigits(typed).replaceAll(RegExp(r'[\s()-]'), '');

/// 'gateway' for a visit or a rite: a physical service, never a store purchase.
PaymentProvider? _serviceProvider(WidgetRef ref, [String path = 'gateway']) => providerFor(
  ref.watch(paymentProvidersProvider),
  {'path': path, 'product': 'physical_service'},
  ref.watch(platformProvider),
);

class RitesScreen extends ConsumerStatefulWidget {
  const RitesScreen({super.key});

  @override
  ConsumerState<RitesScreen> createState() => _RitesScreenState();
}

class _RitesScreenState extends ConsumerState<RitesScreen> {
  String _search = '';

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.p17BookPuja,
      child: PageBody(
        maxWidth: 700,
        children: [
          FlagGate(
            flag: 'purohit_booking',
            builder: (context) => Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              spacing: 12,
              children: [
                OutlinedButton.icon(
                  key: const ValueKey('toBookings'),
                  onPressed: () => context.push('/bookings'),
                  icon: const Icon(Icons.event_note_outlined),
                  label: Text(l.p17MyBookings),
                ),
                TextField(
                  key: const ValueKey('searchRites'),
                  decoration: InputDecoration(labelText: l.uiSearchRites, prefixIcon: const Icon(Icons.search)),
                  onChanged: (v) => setState(() => _search = v.trim().toLowerCase()),
                ),
                Loader<Json>(
                  id: lang,
                  load: () => ref.read(apiProvider).read('/rites', query: {'lang': lang}),
                  builder: (context, reply) {
                    final rites = [
                      for (final r in jsonList(reply['items']))
                        if ('${r['name']} ${r['description']}'.toLowerCase().contains(_search)) r,
                    ];
                    if (rites.isEmpty && _search.isNotEmpty) {
                      return Notice(icon: Icons.search_off_outlined, message: l.uiNoRites);
                    }
                    return Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        for (final r in rites)
                          Card(
                            child: ListTile(
                              leading: const Icon(Icons.temple_hindu_outlined),
                              title: Text('${r['name']}'),
                              subtitle: Text('${r['description']}'),
                              trailing: const Icon(Icons.chevron_right),
                              onTap: () => context.push('/rites/${r['key']}/book'),
                            ),
                          ),
                      ],
                    );
                  },
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

/// The price as the server computed it: dakshina, samagri, travel, the platform fee and its GST, shown apart.
class PriceLines extends ConsumerWidget {
  const PriceLines(this.price, {super.key, this.inPerson = false});

  final Json price;
  final bool inPerson;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    bool some(String k) => (price[k] as int? ?? 0) > 0;
    return Column(
      children: [
        Amount(inPerson ? l.p17ConsultFee : l.p17Dakshina, price['dakshina_paise']),
        if (some('samagri_paise')) Amount(l.p17Samagri, price['samagri_paise']),
        if (some('travel_paise')) Amount(l.p17Travel, price['travel_paise']),
        if (some('fee_paise')) Amount(l.p17PlatformFee, price['fee_paise']),
        if (some('fee_tax_paise')) Amount(l.p17FeeTax, price['fee_tax_paise']),
        Amount(l.total, price['total_paise'], bold: true),
      ],
    );
  }
}

/// Hands a proof video to the device, which can play or keep it.
final saveVideoProvider = Provider<Future<void> Function(Uint8List)>(
  (ref) => (bytes) async {
    await SharePlus.instance.share(
      ShareParams(
        files: [XFile.fromData(bytes, mimeType: 'video/mp4')],
        fileNameOverrides: ['proof.mp4'],
      ),
    );
  },
);

/// The cancellation and acceptance rules, before anything is paid.
class TermsText extends ConsumerWidget {
  const TermsText(this.terms, {super.key, this.inPerson = false});

  final Json terms;
  final bool inPerson;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    String n(Object? v) => digits(v ?? 0, lang);
    final late = (terms['late_fee_bps'] as int? ?? 0) / 100;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Text(l.p17TermsTitle, style: context.text.titleSmall),
        Text(
          inPerson ? l.p17TermsAcceptAstrologer(n(terms['accept_hours'])) : l.p17TermsAccept(n(terms['accept_hours'])),
        ),
        Text(
          late == 0
              ? l.p17TermsFreeCancel
              : l.p17TermsCancel(n(terms['free_cancel_hours']), n(late == late.roundToDouble() ? late.toInt() : late)),
        ),
        Text(l.p17TermsProof(n(terms['proof_hours']))),
        Text(l.p17TermsRefund),
      ],
    );
  }
}

/// Choose a place and a date, pick one of the matching purohits, give what the visit needs, and pay.
class BookRiteScreen extends ConsumerStatefulWidget {
  const BookRiteScreen({super.key, required this.rite, this.partner});

  final String rite;

  /// A purohit chosen from the marketplace: only that one is offered.
  final String? partner;

  @override
  ConsumerState<BookRiteScreen> createState() => _BookRiteState();
}

class _BookRiteState extends ConsumerState<BookRiteScreen> with Busy {
  String? _mode, _date, _start;
  Json? _place, _area;
  String _payerTz = 'Asia/Kolkata';
  bool _nri = false;
  // set by a first attempt: only then are empty fields marked
  bool _searched = false, _payTried = false;
  List<Json>? _dates, _matches;
  Json _terms = const {};
  Json? _chosen;
  String _time = '09:00';
  final _fields = {
    for (final f in ['name', 'phone', 'line1', 'line2', 'city', 'pincode', 'names', 'gotra'])
      f: TextEditingController(),
  };
  String _key = _newKey();

  static String _newKey() => 'booking-${DateTime.now().microsecondsSinceEpoch}';

  @override
  void dispose() {
    for (final c in _fields.values) {
      c.dispose();
    }
    super.dispose();
  }

  void _reset() {
    _matches = null;
    _chosen = null;
    _key = _newKey();
  }

  Future<void> _pickDate() async {
    final now = DateTime.now();
    final day = await showDatePicker(
      context: context,
      initialDate: now.add(const Duration(days: 3)),
      firstDate: now,
      lastDate: now.add(const Duration(days: 365)),
    );
    if (day != null && mounted) {
      setState(() {
        _date = isoDay(day);
        _start = null;
        _reset();
      });
    }
  }

  Future<void> _suggest() => run(() async {
    final reply = await ref
        .read(apiProvider)
        .read(
          '/bookings/dates',
          query: {
            'rite_key': widget.rite,
            'latitude': '${_place!['latitude']}',
            'longitude': '${_place!['longitude']}',
          },
          auth: true,
        );
    if (mounted) setState(() => _dates = jsonList(reply['items']));
  });

  Future<void> _find() {
    final l = context.l;
    setState(() => _searched = true);
    if (_mode == null || _area == null || _date == null) {
      toast(l.p17FillRequired);
      return Future.value();
    }
    return run(() async {
      final reply = await ref
          .read(apiProvider)
          .read(
            '/bookings/matches',
            query: {
              'rite_key': widget.rite,
              'state': '${_area!['state']}',
              'district': '${_area!['district']}',
              if ('${_area!['taluka'] ?? ''}'.isNotEmpty) 'taluka': '${_area!['taluka']}',
              'lang': ref.read(settingsProvider).lang,
              'start_at': startInstant(_date!, _start ?? _time),
              'mode': _mode!,
            },
            auth: true,
          );
      if (!mounted) return;
      setState(() {
        final all = jsonList(reply['items']);
        _matches = widget.partner == null
            ? all
            : all.where((m) => '${m['id'] ?? m['partner_id']}' == widget.partner).toList();
        _terms = (reply['terms'] as Json?) ?? const {};
        _chosen = null;
      });
    });
  }

  Future<void> _book(PaymentProvider provider) async {
    final l = context.l;
    final needed = [
      'name',
      'phone',
      if (_mode == 'home') ...['line1', 'city', 'pincode'],
    ];
    setState(() => _payTried = true);
    if (needed.any((f) => _fields[f]!.text.trim().isEmpty)) return toast(l.p17FillRequired);
    String text(String f) => _fields[f]!.text.trim();
    await run(() async {
      final api = ref.read(apiProvider);
      if (!await confirmAdult(context, api)) return;
      final price = _chosen!['price'] as Json;
      final Json reply;
      try {
        reply = await api.order('/bookings', {
          'kind': 'rite',
          'partner_id': _chosen!['id'] ?? _chosen!['partner_id'],
          'rite_key': widget.rite,
          'mode': _mode,
          'start_at': startInstant(_date!, _start ?? _time),
          'platform': ref.read(platformProvider),
          'lang': ref.read(settingsProvider).lang,
          'state': _area!['state'],
          'district': _area!['district'],
          'taluka': _area!['taluka'] ?? '',
          'payer_tz': _payerTz,
          'family_tz': 'Asia/Kolkata',
          'nri': _nri,
          'expected_total_paise': price['total_paise'],
          'address': {
            'name': text('name'),
            'phone': plainPhone(text('phone')),
            if (_mode == 'home') ...{
              'line1': text('line1'),
              'line2': text('line2'),
              'city': text('city'),
              'state': _area!['state'],
              'pincode': text('pincode'),
            },
          },
          if (text('names').length >= 2) 'sankalp': {'names': text('names'), 'gotra': text('gotra')},
        }, _key);
      } on ApiException catch (e) {
        if (e.code != 'offline') _key = _newKey();
        if (e.code == 'priceChanged' && mounted) setState(() => _matches = null);
        rethrow;
      }
      if (mounted) await payBooking(context, provider, reply);
    });
  }

  Widget _field(
    String name,
    String label, {
    int max = 100,
    bool needed = false,
    TextInputType? keyboard,
    Iterable<String>? hints,
  }) => TextField(
    key: ValueKey('book_$name'),
    controller: _fields[name],
    maxLength: max,
    keyboardType: keyboard,
    autofillHints: hints,
    textInputAction: TextInputAction.next,
    onChanged: _payTried ? (_) => setState(() {}) : null,
    decoration: InputDecoration(
      labelText: label,
      counterText: '',
      errorText: needed && _payTried && _fields[name]!.text.trim().isEmpty ? context.l.uiRequired : null,
    ),
  );

  Widget _missing(String text) => Semantics(
    liveRegion: true,
    child: Text(text, style: context.text.bodySmall!.copyWith(color: Theme.of(context).colorScheme.error)),
  );

  Widget _section(int number, String title, List<Widget> children) => Panel(
    title: '${digits(number, ref.read(settingsProvider).lang)}. $title',
    child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, spacing: 12, children: children),
  );

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.p17BookPuja,
      child: PageBody(
        maxWidth: 700,
        children: [
          FlagGate(
            flag: 'purohit_booking',
            builder: (context) => AccountGate(
              builder: (context) => Loader<Json>(
                id: lang,
                load: () async =>
                    jsonList((await ref.read(apiProvider).read('/rites', query: {'lang': lang}))['items'])
                        .firstWhere((r) => r['key'] == widget.rite, orElse: () => throw ApiException('badRite')),
                builder: (context, rite) => _body(context, rite, lang),
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _body(BuildContext context, Json rite, String lang) {
    final l = context.l;
    final provider = _serviceProvider(ref);
    final places = textList(rite['places']).map((p) => p == 'online-sankalp' ? 'online' : p).toList();
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Panel(
          title: '${rite['name']}',
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            spacing: 8,
            children: [
              Text('${rite['description']}'),
              if (textList(rite['family_samagri']).isNotEmpty)
                Text('${l.p17FamilyBrings}: ${textList(rite['family_samagri']).join(', ')}'),
              if (textList(rite['purohit_samagri']).isNotEmpty)
                Text('${l.p17PurohitBrings}: ${textList(rite['purohit_samagri']).join(', ')}'),
            ],
          ),
        ),
        _section(1, l.uiStepPlace, [
          Choices<String>(
            options: {for (final p in places) p: lookup(l, 'p17Mode_$p')},
            selected: _mode ?? '',
            onSelected: (v) => setState(() {
              _mode = v;
              _reset();
            }),
          ),
          if (_searched && _mode == null) _missing(l.uiChooseOne),
          AreaPicker(
            onChanged: (a) => setState(() {
              _area = a;
              _reset();
            }),
          ),
          if (_searched && _area == null) _missing(l.uiRequired),
        ]),
        _section(2, l.uiStepWhen, [
          if (rite['needs_muhurta'] == true) ...[
            PlaceField(
              label: l.p17MuhurtaPlace,
              onSelected: (p) => setState(() {
                _place = p;
                _dates = null;
              }),
            ),
            OutlinedButton(onPressed: _place == null || busy ? null : _suggest, child: Text(l.p17SuggestDates)),
            if (_dates != null)
              Wrap(
                spacing: 8,
                runSpacing: 4,
                children: [
                  for (final d in _dates!)
                    ChoiceChip(
                      label: Text('${formatDate('${d['date']}', lang)} ${digits(_hhmm(d['start']), lang)}'),
                      selected: _date == d['date'] && _start == d['start'],
                      onSelected: (_) => setState(() {
                        _date = '${d['date']}';
                        _start = '${d['start']}';
                        _reset();
                      }),
                    ),
                ],
              ),
          ],
          OutlinedButton.icon(
            onPressed: _pickDate,
            icon: const Icon(Icons.event_outlined),
            label: Text(_date == null ? l.p17ChooseDate : formatDate(_date!, lang)),
          ),
          if (_searched && _date == null) _missing(l.uiRequired),
          DropdownButtonFormField<String>(
            initialValue: _time,
            isExpanded: true,
            decoration: InputDecoration(labelText: l.p17TimeIndia),
            items: [
              for (var h = 5; h <= 20; h++)
                DropdownMenuItem(
                  value: '${'$h'.padLeft(2, '0')}:00',
                  child: Text(digits('${'$h'.padLeft(2, '0')}:00', lang)),
                ),
            ],
            onChanged: (v) => setState(() {
              _time = v!;
              _start = null;
              _reset();
            }),
          ),
          SwitchListTile(
            value: _nri,
            title: Text(l.p17Nri),
            onChanged: (v) => setState(() {
              _nri = v;
              if (!v) _payerTz = 'Asia/Kolkata';
              _reset();
            }),
          ),
          if (_nri)
            DropdownButtonFormField<String>(
              initialValue: _payerTz,
              isExpanded: true,
              decoration: InputDecoration(labelText: l.p17PayerZone),
              items: [for (final z in payerZones) DropdownMenuItem(value: z, child: Text(z))],
              onChanged: (v) => setState(() => _payerTz = v!),
            ),
          FilledButton(
            key: const ValueKey('findPurohit'),
            onPressed: busy ? null : _find,
            child: Text(l.p17FindPurohit),
          ),
        ]),
        if (_matches != null && _matches!.isEmpty) Notice(icon: Icons.person_search_outlined, message: l.p17NoPurohit),
        for (final m in _matches ?? const <Json>[])
          Card(
            child: ListTile(
              key: ValueKey('match_${m['id'] ?? m['partner_id']}'),
              selected: identical(m, _chosen),
              title: Text('${m['name']}'),
              subtitle: Text(
                [
                  if (m['rating'] != null) '★ ${digits(m['rating'] as num, lang)}',
                  if (m['distance_km'] != null) l.p17Km(digits((m['distance_km'] as num).round(), lang)),
                  money((m['price'] as Map)['total_paise'], lang),
                ].join(' · '),
              ),
              trailing: identical(m, _chosen) ? const Icon(Icons.check_circle) : null,
              onTap: () => setState(() {
                _chosen = m;
                _key = _newKey();
              }),
            ),
          ),
        if (_chosen != null)
          Panel(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              spacing: 8,
              children: [
                PriceLines((_chosen!['price'] as Json)),
                TermsText(_terms),
                Semantics(header: true, child: Text(l.uiStepDetails, style: context.text.titleSmall)),
                Text(l.p17ContactAfterBooking, style: context.text.bodySmall),
                _field('name', l.fullName, needed: true, hints: const [AutofillHints.name]),
                _field(
                  'phone',
                  l.p17Phone,
                  max: 20,
                  needed: true,
                  keyboard: TextInputType.phone,
                  hints: const [AutofillHints.telephoneNumber],
                ),
                if (_mode == 'home') ...[
                  _field('line1', l.p17AddressLine, needed: true, hints: const [AutofillHints.streetAddressLine1]),
                  _field('line2', l.p17AddressLine2, hints: const [AutofillHints.streetAddressLine2]),
                  _field('city', l.p17City, needed: true, hints: const [AutofillHints.addressCity]),
                  _field(
                    'pincode',
                    l.p17Pincode,
                    max: 10,
                    needed: true,
                    keyboard: TextInputType.number,
                    hints: const [AutofillHints.postalCode],
                  ),
                ],
                _field('names', l.p17SankalpNames, max: 200),
                _field('gotra', l.p17Gotra),
                if (provider == null)
                  Text(l.paymentsNotYet)
                else
                  FilledButton(
                    key: const ValueKey('payBooking'),
                    onPressed: busy ? null : () => _book(provider),
                    child: Text(l.payAmount(money((_chosen!['price'] as Map)['total_paise'], lang))),
                  ),
              ],
            ),
          ),
      ],
    );
  }
}

/// Opens the payment sheet for a made booking. The server confirms from its own events; a sheet that is closed leaves
/// the booking to be paid from its page.
Future<void> payBooking(BuildContext context, PaymentProvider provider, Json reply) async {
  final id = (reply['booking'] as Json)['id'];
  final messenger = ScaffoldMessenger.of(context);
  final router = GoRouter.of(context);
  final paid = context.l.paymentConfirming;
  try {
    await provider.pay(reply['payment'] as Json);
  } on ApiException catch (error) {
    final text = context.mounted ? context.message(error) : paid;
    router.go('/bookings/$id');
    messenger.showSnackBar(SnackBar(content: Text(text)));
    return;
  }
  router.go('/bookings/$id');
  messenger.showSnackBar(SnackBar(content: Text(paid)));
}

/// A visit at the astrologer's place, paid as a physical service; the address is shown after payment.
class InPersonScreen extends ConsumerStatefulWidget {
  const InPersonScreen({super.key, required this.partner});

  final String partner;

  @override
  ConsumerState<InPersonScreen> createState() => _InPersonState();
}

class _InPersonState extends ConsumerState<InPersonScreen> with Busy {
  String? _date;
  String _time = '10:00';
  bool _payTried = false;
  final _name = TextEditingController();
  final _phone = TextEditingController();
  final _key = 'inperson-${DateTime.now().microsecondsSinceEpoch}';

  @override
  void dispose() {
    _name.dispose();
    _phone.dispose();
    super.dispose();
  }

  Future<void> _pay(PaymentProvider provider, Json price) async {
    final l = context.l;
    setState(() => _payTried = true);
    if (_date == null || _name.text.trim().isEmpty || _phone.text.trim().isEmpty) return toast(l.p17FillRequired);
    await run(() async {
      final api = ref.read(apiProvider);
      if (!await confirmAdult(context, api)) return;
      final reply = await api.order('/bookings', {
        'kind': 'in_person',
        'partner_id': widget.partner,
        'mode': 'home',
        'start_at': startInstant(_date!, _time),
        'platform': ref.read(platformProvider),
        'lang': ref.read(settingsProvider).lang,
        'expected_total_paise': price['total_paise'],
        'address': {'name': _name.text.trim(), 'phone': plainPhone(_phone.text)},
      }, _key);
      if (mounted) await payBooking(context, provider, reply);
    });
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.p17InPersonTitle,
      child: PageBody(
        maxWidth: 700,
        children: [
          FlagGate(
            flag: 'purohit_booking',
            builder: (context) => AccountGate(
              builder: (context) => Loader<Json>(
                id: widget.partner,
                load: () => ref
                    .read(apiProvider)
                    .read(
                      '/bookings/price',
                      query: {'kind': 'in_person', 'partner_id': widget.partner, 'mode': 'home'},
                      auth: true,
                    ),
                builder: (context, reply) {
                  final price = reply['price'] as Json;
                  final provider = _serviceProvider(ref);
                  return Panel(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      spacing: 12,
                      children: [
                        PriceLines(price, inPerson: true),
                        TermsText((reply['terms'] as Json?) ?? const {}, inPerson: true),
                        Text(l.p17AddressAfterPay, style: context.text.bodySmall),
                        OutlinedButton.icon(
                          onPressed: () async {
                            final now = DateTime.now();
                            final day = await showDatePicker(
                              context: context,
                              initialDate: now.add(const Duration(days: 1)),
                              firstDate: now,
                              lastDate: now.add(const Duration(days: 90)),
                            );
                            if (day != null && mounted) setState(() => _date = isoDay(day));
                          },
                          icon: const Icon(Icons.event_outlined),
                          label: Text(_date == null ? l.p17ChooseDate : formatDate(_date!, lang)),
                        ),
                        DropdownButtonFormField<String>(
                          initialValue: _time,
                          isExpanded: true,
                          decoration: InputDecoration(labelText: l.p17TimeIndia),
                          items: [
                            for (var h = 8; h <= 20; h++)
                              DropdownMenuItem(
                                value: '${'$h'.padLeft(2, '0')}:00',
                                child: Text(digits('${'$h'.padLeft(2, '0')}:00', lang)),
                              ),
                          ],
                          onChanged: (v) => _time = v!,
                        ),
                        if (_payTried && _date == null)
                          Text(
                            '${l.p17ChooseDate}: ${l.uiRequired}',
                            style: TextStyle(color: Theme.of(context).colorScheme.error),
                          ),
                        TextField(
                          controller: _name,
                          autofillHints: const [AutofillHints.name],
                          decoration: InputDecoration(
                            labelText: l.fullName,
                            errorText: _payTried && _name.text.trim().isEmpty ? l.uiRequired : null,
                          ),
                        ),
                        TextField(
                          controller: _phone,
                          keyboardType: TextInputType.phone,
                          autofillHints: const [AutofillHints.telephoneNumber],
                          decoration: InputDecoration(
                            labelText: l.p17Phone,
                            errorText: _payTried && _phone.text.trim().isEmpty ? l.uiRequired : null,
                          ),
                        ),
                        if (provider == null)
                          Text(l.paymentsNotYet)
                        else
                          FilledButton(
                            onPressed: busy ? null : () => _pay(provider, price),
                            child: Text(l.payAmount(money(price['total_paise'], lang))),
                          ),
                      ],
                    ),
                  );
                },
              ),
            ),
          ),
        ],
      ),
    );
  }
}

/// Rite names by key, in one language.
final riteNamesProvider = FutureProvider.family<Map<String, String>, String>((ref, lang) async {
  final reply = await ref.watch(apiProvider).read('/rites', query: {'lang': lang});
  return {for (final r in jsonList(reply['items'])) '${r['key']}': '${r['name']}'};
});

String bookingTitle(BuildContext context, WidgetRef ref, Json b) {
  if (b['kind'] == 'in_person') return context.l.p17InPersonTitle;
  final names = ref.watch(riteNamesProvider(ref.watch(settingsProvider).lang)).value;
  return names?['${b['rite_key']}'] ?? '${b['rite_key']}'.replaceAll('_', ' ');
}

class BookingsScreen extends ConsumerWidget {
  const BookingsScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.p17MyBookings,
      child: PageBody(
        maxWidth: 700,
        children: [
          AccountGate(
            builder: (context) => PagedList(
              path: '/bookings',
              query: const {'as': 'user'},
              empty: l.p17NoBookings,
              emptyAction: ref.watch(flagProvider('purohit_booking')) && !(ref.watch(quietProvider).value ?? false)
                  ? l.uiChooseRite
                  : null,
              onEmptyAction: () => context.push('/rites'),
              itemBuilder: (context, b) => Card(
                child: ListTile(
                  title: Text(bookingTitle(context, ref, b)),
                  subtitle: Text(
                    '${b['partner_name'] ?? ''} · ${when(b['start_at'], lang)} · ${lookup(l, 'p17Status_${b['status']}')}',
                  ),
                  trailing: const Icon(Icons.chevron_right),
                  onTap: () => context.push('/bookings/${b['id']}'),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}

/// One booking from either side: what happens next, the contact once it may be shown, proof, confirmation, rating.
class BookingScreen extends ConsumerStatefulWidget {
  const BookingScreen({super.key, required this.id});

  final String id;

  @override
  ConsumerState<BookingScreen> createState() => _BookingState();
}

class _BookingState extends ConsumerState<BookingScreen> with Busy {
  int _version = 0;
  int _stars = 5;
  final _review = TextEditingController();

  @override
  void dispose() {
    _review.dispose();
    super.dispose();
  }

  Future<void> _post(String action, [Object body = const {}]) => run(() async {
    final reply = await ref.read(apiProvider).write('/bookings/${widget.id}/$action', body);
    if (!mounted) return;
    // a declined or cancelled booking is no longer the partner's to open
    if (reply['id'] == null && reply['ok'] == true) return context.go('/partner');
    setState(() => _version++);
  });

  Future<void> _cancel(Json b) async {
    final l = context.l;
    final lang = ref.read(settingsProvider).lang;
    final refund = b['cancel_refund_paise'];
    final ask = refund == null ? l.p17CancelAsk : '${l.p17CancelAsk} ${l.p17CancelRefund(money(refund, lang))}';
    if (await confirm(context, l.p17CancelBooking, ask, l.p17CancelBooking)) await _post('cancel');
  }

  Future<void> _proof() async {
    final file = await ref.read(pickProofProvider)();
    if (file == null) return;
    await run(() async {
      await ref.read(apiProvider).sendFile('/bookings/${widget.id}/proof', file.bytes, file.type);
      if (mounted) setState(() => _version++);
    });
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    return Shell(
      title: l.p17Booking,
      child: PageBody(
        maxWidth: 700,
        children: [
          AccountGate(
            builder: (context) => Loader<Json>(
              id: '$_version',
              load: () => ref.read(apiProvider).read('/bookings/${widget.id}', auth: true),
              builder: _view,
            ),
          ),
        ],
      ),
    );
  }

  Widget _view(BuildContext context, Json b) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final partner = b['as'] == 'partner';
    final status = '${b['status']}';
    final price = (b['price'] as Json?) ?? const {};
    final contact = (b['contact'] as Map?) ?? const {};
    final address = contact['address'];
    final sankalp = contact['sankalp'] as Map?;
    final proofs = jsonList(b['proofs']);
    final rating = b['rating'] as Map?;
    final provider = _serviceProvider(ref);
    final started = DateTime.tryParse('${b['start_at']}')?.isBefore(DateTime.now()) ?? false;
    Widget line(String label, String value) =>
        Padding(padding: const EdgeInsets.symmetric(vertical: 2), child: Text('$label: $value'));
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      spacing: 8,
      children: [
        Panel(
          title: bookingTitle(context, ref, b),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Semantics(liveRegion: true, child: Text(lookup(l, 'p17Status_$status'), style: context.text.titleMedium)),
              if ('${b['partner_name'] ?? ''}'.isNotEmpty && !partner)
                line(b['kind'] == 'in_person' ? l.p17Role_astrologer : l.p17Role_purohit, '${b['partner_name']}'),
              if (b['mode'] != null && b['kind'] != 'in_person') line(l.p17Place, lookup(l, 'p17Mode_${b['mode']}')),
              // both clocks when the payer and the family are apart
              if (b['start_family'] != null && b['payer_tz'] != b['family_tz']) ...[
                line(l.p17FamilyTime, '${_clock(b['start_family'], lang)} (${b['family_tz']})'),
                line(l.p17PayerTime, '${_clock(b['start_payer'], lang)} (${b['payer_tz']})'),
              ] else
                line(l.p17When, when(b['start_at'], lang)),
              if (partner) ...[
                line(l.p17Commission, '${digits(((b['commission_bps'] as int? ?? 0) / 100).round(), lang)}%'),
                line(l.p17YourShare, money(b['partner_payout_paise'], lang)),
                if (status == 'offered' && b['accept_by'] != null) line(l.p17AcceptBy, when(b['accept_by'], lang)),
              ] else if (price.isNotEmpty)
                PriceLines(price, inPerson: b['kind'] == 'in_person'),
            ],
          ),
        ),
        if (contact.isNotEmpty)
          Panel(
            title: l.p17Contact,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                if (contact['phone'] != null) SelectableText('${l.p17Phone}: ${contact['phone']}'),
                if (address != null)
                  SelectableText(
                    address is Map
                        ? [
                            for (final k in ['name', 'line1', 'line2', 'city', 'state', 'pincode'])
                              '${address[k] ?? ''}',
                          ].where((v) => v.isNotEmpty).join(', ')
                        : '$address',
                  ),
                if (sankalp != null)
                  Text('${l.p17SankalpNames}: ${sankalp['names'] ?? ''} · ${l.p17Gotra}: ${sankalp['gotra'] ?? ''}'),
              ],
            ),
          ),
        if (b['proof_needed'] == true || proofs.isNotEmpty)
          Panel(
            title: l.p17Proof,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                if (b['proof_due_at'] != null && proofs.isEmpty) Text(l.p17ProofDue(when(b['proof_due_at'], lang))),
                for (final p in proofs)
                  TextButton.icon(
                    onPressed: () => run(() async {
                      final bytes = await ref.read(apiProvider).download('/bookings/${widget.id}/proof/${p['id']}');
                      if (!context.mounted) return;
                      await showDialog<void>(
                        context: context,
                        builder: (_) => Dialog(
                          child: p['kind'] == 'video'
                              ? Padding(
                                  padding: const EdgeInsets.all(16),
                                  child: Column(
                                    mainAxisSize: MainAxisSize.min,
                                    children: [
                                      Text(l.p17Video),
                                      FilledButton.icon(
                                        onPressed: () => ref.read(saveVideoProvider)(bytes),
                                        icon: const Icon(Icons.download_outlined),
                                        label: Text(l.p17SaveVideo),
                                      ),
                                    ],
                                  ),
                                )
                              : Image.memory(bytes),
                        ),
                      );
                    }),
                    icon: Icon(p['kind'] == 'video' ? Icons.videocam_outlined : Icons.photo_outlined),
                    label: Text(l.p17ViewProof),
                  ),
                if (partner && const {'accepted', 'done'}.contains(status))
                  OutlinedButton.icon(
                    onPressed: busy ? null : _proof,
                    icon: const Icon(Icons.upload_file),
                    label: Text(l.p17UploadProof),
                  ),
              ],
            ),
          ),
        if (partner && status == 'offered') ...[
          FilledButton(onPressed: busy ? null : () => _post('accept'), child: Text(l.acceptRequest)),
          OutlinedButton(onPressed: busy ? null : () => _post('decline'), child: Text(l.declineRequest)),
        ],
        if (partner && status == 'accepted')
          FilledButton(onPressed: busy ? null : () => _post('done'), child: Text(l.p17MarkDone)),
        if (!partner && status == 'done') ...[
          Text(l.p17ConfirmAsk),
          FilledButton(onPressed: busy ? null : () => _post('confirm', {'ok': true}), child: Text(l.p17ConfirmYes)),
          OutlinedButton(onPressed: busy ? null : () => _post('confirm', {'ok': false}), child: Text(l.p17ConfirmNo)),
        ],
        if (!partner && status == 'awaiting_payment' && provider != null)
          FilledButton(
            onPressed: busy
                ? null
                : () => run(() async {
                    final reply = await ref.read(apiProvider).write('/bookings/${widget.id}/pay', const {});
                    await provider.pay(reply['payment'] as Json);
                    if (mounted) setState(() => _version++);
                  }, done: l.paymentConfirming),
            child: Text(l.payAmount(money(price['total_paise'], lang))),
          ),
        // once it has started, the customer reports a problem instead of cancelling
        if (!partner && started && status == 'accepted')
          OutlinedButton(onPressed: busy ? null : () => _post('confirm', {'ok': false}), child: Text(l.p17ConfirmNo)),
        if (const {'awaiting_payment', 'offered', 'accepted'}.contains(status) && (partner || !started))
          TextButton(onPressed: busy ? null : () => _cancel(b), child: Text(l.p17CancelBooking)),
        if (!partner && status == 'completed')
          Panel(
            title: l.p17Rate,
            child: rating != null
                ? Text('${'★' * (rating['stars'] as int)} ${rating['text'] ?? ''}')
                : Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Row(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          for (var i = 1; i <= 5; i++)
                            IconButton(
                              tooltip: digits(i, lang),
                              icon: Icon(i <= _stars ? Icons.star : Icons.star_border),
                              onPressed: () => setState(() => _stars = i),
                            ),
                        ],
                      ),
                      TextField(buildCounter: localCounter, controller: _review, maxLength: 500, maxLines: 3),
                      FilledButton(
                        onPressed: busy ? null : () => _post('rating', {'stars': _stars, 'text': _review.text.trim()}),
                        child: Text(l.p17SendRating),
                      ),
                    ],
                  ),
          ),
      ],
    );
  }
}

/// A local ISO time with its offset, shown on its own clock.
String _clock(Object? iso, String lang) {
  final text = '${iso ?? ''}';
  return text.length < 16
      ? text
      : digits(
          '${text.substring(8, 10)}-${text.substring(5, 7)}-${text.substring(0, 4)} ${text.substring(11, 16)}',
          lang,
        );
}
