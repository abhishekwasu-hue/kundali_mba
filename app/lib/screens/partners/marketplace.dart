import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../generated/strings.g.dart';
import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../consult/appointments.dart' show typeName;
import '../consult/common.dart';
import '../consult/user.dart';
import '../free/entry.dart';
import '../money/common.dart';
import '../pages.dart';
import '../trust/trust.dart' show quietProvider;
import 'common.dart';
import 'join.dart' show partnerRoles;

/// "Astrologers and purohits in your area": approved partners only, ordered by rating, distance or price.
class MarketplaceScreen extends ConsumerStatefulWidget {
  const MarketplaceScreen({super.key});

  @override
  ConsumerState<MarketplaceScreen> createState() => _MarketplaceState();
}

class _MarketplaceState extends ConsumerState<MarketplaceScreen> {
  Json? _area;
  Json? _place;
  String _role = '', _rite = '', _language = '', _tradition = '', _sort = 'rating';
  int _maxPrice = 0, _minRating = 0, _weekday = -1;

  Map<String, String> _query(String lang) => {
    'state': ?_area?['state'] as String?,
    'district': ?_area?['district'] as String?,
    if ('${_area?['taluka'] ?? ''}'.isNotEmpty) 'taluka': '${_area!['taluka']}',
    if (_role.isNotEmpty) 'role': _role,
    if (_rite.isNotEmpty) 'rite': _rite,
    if (_language.isNotEmpty) 'language': _language,
    if (_tradition.isNotEmpty) 'tradition': _tradition,
    if (_maxPrice > 0) 'max_price': '$_maxPrice',
    if (_minRating > 0) 'min_rating': '$_minRating',
    if (_weekday >= 0) 'weekday': '$_weekday',
    if (_place?['latitude'] != null) 'lat': '${_place!['latitude']}',
    if (_place?['longitude'] != null) 'lon': '${_place!['longitude']}',
    'sort': _sort,
    'lang': lang,
  };

  int get _active => [
    _role.isNotEmpty,
    _rite.isNotEmpty,
    _language.isNotEmpty,
    _tradition.isNotEmpty,
    _maxPrice > 0,
    _minRating > 0,
    _weekday >= 0,
  ].where((on) => on).length;

  void _clear() {
    _role = _rite = _language = _tradition = '';
    _maxPrice = _minRating = 0;
    _weekday = -1;
    _sort = 'rating';
  }

  /// The filters as a sheet of full-width fields, so that they never push the results off the screen.
  Future<void> _filters(List<Json> rites, String lang) => showModalBottomSheet<void>(
    context: context,
    isScrollControlled: true,
    useSafeArea: true,
    showDragHandle: true,
    constraints: const BoxConstraints(maxWidth: 600),
    builder: (sheet) => StatefulBuilder(
      builder: (context, redraw) {
        final l = context.l;
        void change(VoidCallback apply) {
          setState(apply);
          redraw(() {});
        }

        Widget choice<T>(String label, T value, Map<T, String> options, ValueChanged<T> changed) =>
            DropdownButtonFormField<T>(
              key: ValueKey('$label$value'),
              initialValue: value,
              isExpanded: true,
              decoration: InputDecoration(labelText: label),
              items: [
                for (final e in options.entries)
                  DropdownMenuItem(
                    value: e.key,
                    child: Text(e.value, overflow: TextOverflow.ellipsis),
                  ),
              ],
              onChanged: (v) => change(() => changed(v as T)),
            );
        return SingleChildScrollView(
          padding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            spacing: 12,
            children: [
              choice(l.p17RoleFilter, _role, {
                '': l.p17Any,
                for (final r in partnerRoles) r: lookup(l, 'p17Role_$r'),
                'both': l.p17Both,
              }, (v) => _role = v),
              choice(l.p17Rite, _rite, {
                '': l.p17Any,
                for (final r in rites) '${r['key']}': '${r['name']}',
              }, (v) => _rite = v),
              choice(l.language, _language, {'': l.anyLanguage, ...languages}, (v) => _language = v),
              choice(l.p17Traditions, _tradition, {
                '': l.p17Any,
                for (final t in const ['rigvedi', 'yajurvedi', 'samavedi', 'atharvavedi', 'other'])
                  t: lookup(l, 'p17Tradition_$t'),
              }, (v) => _tradition = v),
              choice(l.price, _maxPrice, {
                0: l.anyPrice,
                for (final p in const [50000, 100000, 500000, 1000000]) p: l.p17UpTo(money(p, lang)),
              }, (v) => _maxPrice = v),
              choice(l.reviews, _minRating, {
                0: l.anyRating,
                for (final s in const [3, 4]) s: l.ratingAtLeast(digits(s, lang)),
              }, (v) => _minRating = v),
              choice(l.p17Day, _weekday, {
                -1: l.p17Any,
                for (var d = 0; d < 7; d++) d: dayName(context, d),
              }, (v) => _weekday = v),
              choice(l.sortBy, _sort, {
                'rating': l.sortRating,
                'distance': l.p17SortDistance,
                'price': l.sortPriceLow,
              }, (v) => _sort = v),
              FilledButton(onPressed: () => Navigator.pop(context), child: Text(l.uiShowResults)),
              TextButton(
                key: const ValueKey('clearFilters'),
                onPressed: () => change(_clear),
                child: Text(l.uiClearAll),
              ),
            ],
          ),
        );
      },
    ),
  );

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final query = _query(lang);
    return Shell(
      tab: 4,
      title: l.p17Nearby,
      child: PageBody(
        maxWidth: 800,
        children: [
          FlagGate(
            flag: 'area_marketplace',
            builder: (context) => Loader<List<Json>>(
              id: lang,
              load: () async => jsonList((await ref.read(apiProvider).read('/rites', query: {'lang': lang}))['items']),
              builder: (context, rites) => Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Panel(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        AreaPicker(onChanged: (a) => setState(() => _area = a)),
                        const SizedBox(height: 8),
                        OutlinedButton.icon(
                          key: const ValueKey('filters'),
                          onPressed: () => _filters(rites, lang),
                          icon: const Icon(Icons.tune),
                          label: Text(_active == 0 ? l.filters : l.uiFiltersActive(digits(_active, lang))),
                        ),
                      ],
                    ),
                  ),
                  if (ref.watch(flagProvider('purohit_booking')))
                    if (!(ref.watch(quietProvider).value ?? false))
                      FilledButton.tonal(onPressed: () => context.push('/rites'), child: Text(l.p17BookPuja)),
                  _Results(key: ValueKey('$query'), query: query),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _Results extends ConsumerStatefulWidget {
  const _Results({super.key, required this.query});

  final Map<String, String> query;

  @override
  ConsumerState<_Results> createState() => _ResultsState();
}

class _ResultsState extends ConsumerState<_Results> with Busy {
  final _items = <Json>[];
  Object? _cursor;
  Object? _error;
  bool _loaded = false;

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
        .read('/marketplace', query: {...widget.query, 'cursor': ?_cursor?.toString()});
    if (!mounted) return;
    setState(() {
      _items.addAll(jsonList(reply['items']));
      _cursor = reply['next_cursor'];
      _loaded = true;
      _error = null;
    });
  });

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    if (_error != null) {
      return Notice(
        icon: Icons.cloud_off_outlined,
        message: context.message(_error!),
        action: l.retry,
        onAction: () {
          setState(() => _error = null);
          _more();
        },
      );
    }
    if (!_loaded) return const Skeleton(rows: 3);
    if (_items.isEmpty) {
      return Notice(
        icon: Icons.person_search_outlined,
        message: l.p17ComingSoon,
        action: ref.watch(flagProvider('partner_signup')) ? l.p17JoinTitle : null,
        onAction: () => context.push('/partner/join'),
      );
    }
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        for (final card in _items)
          Card(
            child: InkWell(
              onTap: () => context.push('/nearby/${card['id']}'),
              child: Padding(padding: const EdgeInsets.all(12), child: PartnerCard(card)),
            ),
          ),
        if (_cursor != null) TextButton(onPressed: busy ? null : _more, child: Text(l.loadMore)),
      ],
    );
  }
}

/// Verified badges are only the checks done; nothing is ever called "certified".
class PartnerCard extends ConsumerWidget {
  const PartnerCard(this.card, {super.key, this.full = false});

  final Json card;
  final bool full;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final rites = jsonList(card['rites']);
    final km = card['distance_km'] as num?;
    final intro = card['intro'] as Map?;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Row(
          children: [
            Avatar(card),
            const SizedBox(width: 12),
            Expanded(child: Text('${card['name']}', style: context.text.titleMedium)),
            if (card['ai'] == true) const AiChip(),
          ],
        ),
        const SizedBox(height: 6),
        Text(
          [
            textList(card['roles']).map((r) => lookup(l, 'p17Role_$r')).join(', '),
            textList(card['languages']).map((c) => languages[c] ?? c).join(', '),
            l.yearsExperience(digits(card['experience_years'] as int? ?? 0, lang)),
            textList(card['traditions']).map((t) => lookup(l, 'p17Tradition_$t')).join(', '),
          ].where((v) => v.isNotEmpty).join(' · '),
        ),
        Text(
          [
            ratingText(context, card, lang),
            if (km != null) l.p17Km(digits(km.round(), lang)),
            if (card['price_from_paise'] != null) l.p17PriceFrom(money(card['price_from_paise'], lang)),
          ].join(' · '),
        ),
        if (jsonList(card['areas']).isNotEmpty)
          Text(
            jsonList(card['areas'])
                .take(full ? 100 : 3)
                .map((a) => ['${a['taluka'] ?? ''}', '${a['district']}'].where((v) => v.isNotEmpty).join(', '))
                .join(' · '),
            style: context.text.bodySmall,
          ),
        Wrap(
          spacing: 6,
          children: [
            for (final b in textList(card['badges']))
              Chip(
                visualDensity: VisualDensity.compact,
                avatar: const Icon(Icons.verified_outlined, size: 16),
                label: Text(lookup(l, 'p17Badge_$b')),
              ),
            if (intro != null)
              Chip(
                visualDensity: VisualDensity.compact,
                label: Text(l.p17IntroOffer(money(intro['price_paise'], lang), digits('${intro['minutes']}', lang))),
              ),
          ],
        ),
        for (final r in full ? rites : rites.take(3))
          Text(
            '${r['name']}: ${money(r['dakshina_paise'], lang)}'
            '${r['samagri_included'] == true
                ? ' (${l.p17SamagriIncluded})'
                : (r['samagri_paise'] as int? ?? 0) > 0
                ? ' + ${l.p17Samagri} ${money(r['samagri_paise'], lang)}'
                : ''}'
            '${(r['travel_paise'] as int? ?? 0) > 0 ? ' + ${l.p17Travel} ${money(r['travel_paise'], lang)}' : ''}',
          ),
      ],
    );
  }
}

class PartnerProfileScreen extends ConsumerWidget {
  const PartnerProfileScreen({super.key, required this.id});

  final String id;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.p17Nearby,
      child: PageBody(
        maxWidth: 700,
        children: [
          FlagGate(
            flag: 'area_marketplace',
            builder: (context) => Loader<Json>(
              id: '$id$lang',
              load: () => ref.read(apiProvider).read('/marketplace/$id', query: {'lang': lang}),
              builder: (context, card) {
                final astrologer = card['astrologer_id'] as String?;
                final rates = (card['rates'] as Map?) ?? const {};
                final about = localised(card['bio'], lang);
                return Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Panel(child: PartnerCard(card, full: true)),
                    if (about.isNotEmpty) Panel(child: Text(about)),
                    for (final t in textList(card['temples'])) Text(l.p17AtTemple(t)),
                    Panel(
                      title: l.p17Connect,
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          Text(l.p17ContactAfterBooking, style: context.text.bodySmall),
                          const SizedBox(height: 8),
                          if (astrologer != null) ...[
                            for (final type in consultTypes.entries)
                              if (rates[type.key] != null && ref.watch(flagProvider(type.value)))
                                TextButton.icon(
                                  onPressed: () => context.push('/consult/astrologer/$astrologer'),
                                  icon: const Icon(Icons.chat_outlined),
                                  label: Text(
                                    '${typeName(context, type.key)}: ${perMinute(context, rates[type.key], lang)}',
                                  ),
                                ),
                            if (ref.watch(flagProvider('appointments')))
                              OutlinedButton(
                                onPressed: () => context.push('/consult/book/$astrologer?type=chat'),
                                child: Text(l.bookAppointment),
                              ),
                          ],
                          if (card['inperson_paise'] != null && ref.watch(flagProvider('purohit_booking')))
                            OutlinedButton(
                              onPressed: () => context.push('/bookings/inperson/$id'),
                              child: Text(l.p17InPerson(money(card['inperson_paise'], lang))),
                            ),
                          if (ref.watch(flagProvider('purohit_booking')))
                            for (final r in jsonList(card['rites']))
                              FilledButton.tonal(
                                onPressed: () => context.push('/rites/${r['rite_key']}/book?partner=$id'),
                                child: Text(l.p17BookRite('${r['name']}')),
                              ),
                        ],
                      ),
                    ),
                    if (jsonList(card['hours']).isNotEmpty)
                      Panel(
                        title: l.availability,
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            for (final h in jsonList(card['hours']))
                              Text('${dayName(context, h['weekday'] as int)}: ${h['start']} - ${h['end']}'),
                          ],
                        ),
                      ),
                    Panel(
                      title: l.reviews,
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          if (jsonList(card['reviews']).isEmpty) Text(l.noReviews),
                          for (final r in jsonList(card['reviews']))
                            ListTile(
                              contentPadding: EdgeInsets.zero,
                              title: Text('${'★' * (r['stars'] as int)} · ${lookup(l, 'p17Role_${r['role']}')}'),
                              subtitle: Text('${r['text'] ?? ''}'),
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
