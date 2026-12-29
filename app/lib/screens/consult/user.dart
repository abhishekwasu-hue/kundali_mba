import 'dart:async';
import 'dart:math';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../api.dart';
import '../../names.dart';
import '../../payments.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../free/entry.dart';
import '../money/common.dart';
import '../money/paged.dart';
import '../partners/common.dart' show AiChip;
import 'intro.dart';
import '../pages.dart';
import 'appointments.dart';
import 'common.dart';

/// Shown instead of a screen that sells, while every consultation module is switched off.
class ConsultGate extends ConsumerWidget {
  const ConsultGate({super.key, required this.builder});

  final WidgetBuilder builder;

  @override
  Widget build(BuildContext context, WidgetRef ref) =>
      consultOpen(ref) ? builder(context) : Notice(icon: Icons.forum_outlined, message: context.l.consultOff);
}

class AstrologersScreen extends ConsumerStatefulWidget {
  const AstrologersScreen({super.key});

  @override
  ConsumerState<AstrologersScreen> createState() => _AstrologersScreenState();
}

class _AstrologersScreenState extends ConsumerState<AstrologersScreen> with Busy {
  String _language = '', _skill = '', _sort = 'rating', _q = '';
  int _maxRate = 0, _minRating = 0;
  bool _online = false, _favourites = false;
  int _version = 0;

  /// Raised by "clear all", so that the fields show their empty values again.
  int _reset = 0;
  final _search = TextEditingController();
  Timer? _typing;

  @override
  void dispose() {
    _typing?.cancel();
    _search.dispose();
    super.dispose();
  }

  int get _active => [
    _q.isNotEmpty,
    _language.isNotEmpty,
    _skill.isNotEmpty,
    _maxRate > 0,
    _minRating > 0,
    _online,
    _favourites,
  ].where((on) => on).length;

  void _find(String value) {
    _typing?.cancel();
    if (mounted && value.trim() != _q) setState(() => _q = value.trim());
  }

  void _clear() {
    _typing?.cancel();
    _search.clear();
    setState(() {
      _q = _language = _skill = '';
      _maxRate = _minRating = 0;
      _online = _favourites = false;
      _reset++;
    });
  }

  Map<String, String> get _query => {
    if (_language.isNotEmpty) 'language': _language,
    if (_skill.isNotEmpty) 'skill': _skill,
    if (_maxRate > 0) 'max_rate': '$_maxRate',
    if (_minRating > 0) 'min_rating': '$_minRating',
    if (_online) 'online': 'true',
    if (_favourites) 'favourites': 'true',
    if (_q.isNotEmpty) 'q': _q,
    'sort': _sort,
  };

  Widget _choice<T>(String label, T value, Map<T, String> options, ValueChanged<T> changed, double width) => SizedBox(
    width: width,
    child: DropdownButtonFormField<T>(
      key: ValueKey('$label$_reset'),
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
      onChanged: (v) => setState(() => changed(v as T)),
    ),
  );

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    Widget filters(double width, double full) => Wrap(
      spacing: 12,
      runSpacing: 12,
      children: [
        SizedBox(
          width: full,
          child: TextField(
            controller: _search,
            textInputAction: TextInputAction.search,
            decoration: InputDecoration(labelText: l.searchName, prefixIcon: const Icon(Icons.search)),
            onSubmitted: _find,
            onChanged: (v) {
              _typing?.cancel();
              _typing = Timer(const Duration(milliseconds: 600), () => _find(v));
            },
          ),
        ),
        _choice(l.language, _language, {'': l.anyLanguage, ...languages}, (v) => _language = v, width),
        _choice(
          l.skillsLabel,
          _skill,
          {'': l.anySkill, for (final s in consultSkills) s: skillName(context, s)},
          (v) => _skill = v,
          width,
        ),
        _choice(
          l.price,
          _maxRate,
          {
            0: l.anyPrice,
            for (final p in const [1000, 2000, 5000]) p: l.upToRate(money(p, lang)),
          },
          (v) => _maxRate = v,
          width,
        ),
        _choice(
          l.reviews,
          _minRating,
          {
            0: l.anyRating,
            for (final s in const [3, 4]) s: l.ratingAtLeast('$s'),
          },
          (v) => _minRating = v,
          width,
        ),
        _choice(
          l.sortBy,
          _sort,
          {
            'rating': l.sortRating,
            'price_low': l.sortPriceLow,
            'price_high': l.sortPriceHigh,
            'experience': l.sortExperience,
          },
          (v) => _sort = v,
          width,
        ),
        FilterChip(label: Text(l.onlineOnly), selected: _online, onSelected: (v) => setState(() => _online = v)),
        FilterChip(
          label: Text(l.favouritesOnly),
          selected: _favourites,
          onSelected: (v) => setState(() => _favourites = v),
        ),
        if (_active > 0) TextButton(onPressed: _clear, child: Text(l.clearFilters)),
      ],
    );
    final query = _query;
    return Shell(
      title: l.consultTitle,
      child: PageBody(
        maxWidth: 800,
        children: [
          ConsultGate(
            builder: (context) => Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Panel(
                  child: ExpansionTile(
                    title: Text(_active == 0 ? l.filters : '${l.filters} (${digits(_active, lang)})'),
                    // no lines of its own inside the card
                    shape: const Border(),
                    collapsedShape: const Border(),
                    initiallyExpanded: MediaQuery.sizeOf(context).width >= 800,
                    maintainState: true,
                    childrenPadding: const EdgeInsets.only(top: 8),
                    children: [
                      LayoutBuilder(
                        builder: (context, box) =>
                            filters(box.maxWidth >= 500 ? (box.maxWidth - 12) / 2 : box.maxWidth, box.maxWidth),
                      ),
                    ],
                  ),
                ),
                _AstrologerList(
                  key: ValueKey('$query$_version'),
                  query: query,
                  onReturn: () => setState(() => _version++),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _AstrologerList extends ConsumerStatefulWidget {
  const _AstrologerList({super.key, required this.query, required this.onReturn});

  final VoidCallback onReturn;

  final Map<String, String> query;

  @override
  ConsumerState<_AstrologerList> createState() => _AstrologerListState();
}

class _AstrologerListState extends ConsumerState<_AstrologerList> with Busy {
  final _items = <Map<String, dynamic>>[];
  int? _cursor;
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
        .read('/astrologers', query: {...widget.query, if (_cursor != null) 'cursor': '$_cursor'}, auth: true);
    if (!mounted) return;
    setState(() {
      _items.addAll((reply['items'] as List).cast<Map<String, dynamic>>());
      _cursor = reply['next_cursor'] as int?;
      _loaded = true;
      _error = null;
    });
  });

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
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
    if (_items.isEmpty) return Notice(icon: Icons.person_search_outlined, message: l.noAstrologers);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        for (final a in _items)
          Card(
            child: ListTile(
              isThreeLine: true,
              leading: Avatar(a),
              title: Wrap(
                spacing: 8,
                crossAxisAlignment: WrapCrossAlignment.center,
                children: [Text('${a['name']}'), if (a['ai'] == true) const AiChip()],
              ),
              subtitle: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text((a['skills'] as List).map((s) => skillName(context, '$s')).join(', ')),
                  Text('${perMinute(context, (a['rates'] as Map)['chat'], lang)} · ${ratingText(context, a, lang)}'),
                  StatusChip('${a['status']}'),
                  if (a['intro'] != null) IntroLine(a['intro'] as Map),
                ],
              ),
              trailing: Row(
                mainAxisSize: MainAxisSize.min,
                children: [if (a['favourite'] == true) const Icon(Icons.favorite), const Icon(Icons.chevron_right)],
              ),
              onTap: () async {
                await context.push('/consult/astrologer/${a['id']}');
                widget.onReturn();
              },
            ),
          ),
        if (_cursor != null) TextButton(onPressed: busy ? null : _more, child: Text(l.loadMore)),
      ],
    );
  }
}

class Avatar extends StatelessWidget {
  const Avatar(this.astrologer, {super.key});

  final Map<String, dynamic> astrologer;

  @override
  Widget build(BuildContext context) {
    final url = '${astrologer['photo_url'] ?? ''}';
    final name = '${astrologer['name']}';
    return CircleAvatar(
      foregroundImage: url.startsWith('https://') ? NetworkImage(url) : null,
      child: Text(name.isEmpty ? '' : name.characters.first),
    );
  }
}

class AstrologerScreen extends ConsumerStatefulWidget {
  const AstrologerScreen({super.key, required this.id});

  final String id;

  @override
  ConsumerState<AstrologerScreen> createState() => _AstrologerScreenState();
}

class _AstrologerScreenState extends ConsumerState<AstrologerScreen> with Busy {
  int _version = 0;

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final api = ref.read(apiProvider);
    return Shell(
      title: l.consultTitle,
      child: PageBody(
        maxWidth: 700,
        children: [
          ConsultGate(
            builder: (context) => Loader<Map<String, dynamic>>(
              id: '$_version',
              load: () => api.read('/astrologers/${widget.id}', auth: true),
              builder: (context, a) {
                final bio = (a['bio'] as Map?) ?? const {};
                final about = '${bio[lang] ?? bio.values.firstOrNull ?? ''}';
                final favourite = a['favourite'] == true;
                return Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Panel(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          Row(
                            children: [
                              Avatar(a),
                              const SizedBox(width: 12),
                              Expanded(child: Text('${a['name']}', style: context.text.titleLarge)),
                              if (a['ai'] == true) const AiChip(),
                              IconButton(
                                tooltip: favourite ? l.removeFavourite : l.addFavourite,
                                icon: Icon(favourite ? Icons.favorite : Icons.favorite_border),
                                onPressed: () => run(() async {
                                  final path = '/favourites/${widget.id}';
                                  favourite ? await api.remove(path) : await api.put(path, const {});
                                  setState(() => _version++);
                                }),
                              ),
                            ],
                          ),
                          const SizedBox(height: 8),
                          Wrap(
                            spacing: 12,
                            runSpacing: 4,
                            crossAxisAlignment: WrapCrossAlignment.center,
                            children: [
                              StatusChip('${a['status']}'),
                              if (a['verified'] == true)
                                Row(
                                  mainAxisSize: MainAxisSize.min,
                                  children: [
                                    const Icon(Icons.verified_outlined, size: 16),
                                    const SizedBox(width: 4),
                                    Text(l.verified),
                                  ],
                                ),
                              Text(ratingText(context, a, lang)),
                              Text(l.yearsExperience(digits('${a['experience_years']}', lang))),
                            ],
                          ),
                          Text((a['skills'] as List).map((s) => skillName(context, '$s')).join(', ')),
                          Text((a['languages'] as List).map((s) => languages[s] ?? '$s').join(', ')),
                          if (about.isNotEmpty) ...[const SizedBox(height: 8), Text(about)],
                          const SizedBox(height: 12),
                          if (a['status'] != 'online') Text(l.notOnlineNow, key: const ValueKey('offlineHint')),
                          if (a['intro'] != null) IntroButton(astrologerId: widget.id, intro: a['intro'] as Map),
                          for (final entry in consultTypes.entries)
                            if ((a['rates'] as Map)[entry.key] != null && ref.watch(flagProvider(entry.value))) ...[
                              const SizedBox(height: 8),
                              Text(
                                '${typeName(context, entry.key)}: '
                                '${perMinute(context, (a['rates'] as Map)[entry.key], lang)}',
                                style: context.text.titleMedium,
                              ),
                              const SizedBox(height: 4),
                              FilledButton.icon(
                                onPressed: a['status'] == 'online'
                                    ? () => context.push('/consult/request/${widget.id}?type=${entry.key}')
                                    : null,
                                icon: Icon(switch (entry.key) {
                                  'voice' => Icons.call_outlined,
                                  'video' => Icons.videocam_outlined,
                                  _ => Icons.chat_outlined,
                                }),
                                label: Text(switch (entry.key) {
                                  'voice' => l.requestVoice,
                                  'video' => l.requestVideo,
                                  _ => l.requestChat,
                                }),
                              ),
                              if (ref.watch(flagProvider('appointments')))
                                TextButton.icon(
                                  // no weekly hours: there is no time to book
                                  onPressed: (a['availability'] as List).isEmpty
                                      ? null
                                      : () => context.push('/consult/book/${widget.id}?type=${entry.key}'),
                                  icon: const Icon(Icons.event_outlined),
                                  label: Text(l.bookAppointment),
                                ),
                            ],
                        ],
                      ),
                    ),
                    if ((a['availability'] as List).isNotEmpty)
                      Panel(
                        title: l.availability,
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            for (final s in (a['availability'] as List).cast<Map<String, dynamic>>())
                              Text('${dayName(context, s['weekday'] as int)}: ${s['start']} - ${s['end']}'),
                          ],
                        ),
                      ),
                    Panel(
                      title: l.reviews,
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          if ((a['reviews'] as List).isEmpty) Text(l.noReviews),
                          for (final r in (a['reviews'] as List).cast<Map<String, dynamic>>())
                            ListTile(
                              contentPadding: EdgeInsets.zero,
                              title: Text('${'★' * (r['stars'] as int)} · ${longDay(r['at'], lang)}'),
                              subtitle: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  if ('${r['text']}'.isNotEmpty) Text('${r['text']}'),
                                  if (r['reply'] != null) Text('${l.replyFromAstrologer}: ${r['reply']}'),
                                ],
                              ),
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

/// Wallet check, optional chart sharing with consent, and the request.
class RequestScreen extends ConsumerStatefulWidget {
  const RequestScreen({super.key, required this.astrologerId, this.type = 'chat', this.intro = false});

  final String astrologerId, type;

  /// A first session at the intro price, within the sessions the person has left.
  final bool intro;

  @override
  ConsumerState<RequestScreen> createState() => _RequestScreenState();
}

class _RequestScreenState extends ConsumerState<RequestScreen> with Busy {
  /// The server's `min_minutes` setting is not published to the app; this is its default.
  static const minMinutes = 5;
  String _profile = '';
  bool _consent = false, _preview = false;

  /// The version of the `previewConsent` text built into this app (the server refuses an old one).
  static const previewNotice = '2';
  final _question = TextEditingController();
  int _version = 0;
  String _key = _newKey();

  static String _newKey() => 'consult-${DateTime.now().microsecondsSinceEpoch}-${Random().nextInt(1 << 30)}';

  @override
  void dispose() {
    _question.dispose();
    super.dispose();
  }

  Future<(Map<String, dynamic>, int, List<Map<String, dynamic>>)> _load() async {
    final api = ref.read(apiProvider);
    final astrologer = await api.read('/astrologers/${widget.astrologerId}', auth: true);
    final wallet = await api.read('/me/wallet', auth: true);
    return (astrologer, wallet['balance_paise'] as int? ?? 0, await api.profiles());
  }

  /// [rate] is the price per minute on the screen: the server refuses the request when it is no longer that.
  Future<void> _request(int rate) => run(() async {
    final api = ref.read(apiProvider);
    if (!await confirmAdult(context, api)) return;
    final question = _question.text.trim();
    final Map<String, dynamic> session;
    try {
      session = await api.order('/sessions', {
        'astrologer_id': widget.astrologerId,
        'type': widget.type,
        'platform': ref.read(platformProvider),
        'rate_paise': rate,
        if (widget.intro) 'intro': true,
        if (_profile.isNotEmpty) 'profile_id': _profile,
        'share_consent': _profile.isNotEmpty && _consent,
        if (_preview && (question.isNotEmpty || _profile.isNotEmpty)) 'preview_consent': previewNotice,
        if (question.isNotEmpty)
          'questions': [
            {'text': question},
          ],
      }, _key);
    } on ApiException catch (e) {
      // a refused request may be changed and sent again; only a lost reply keeps the key
      if (e.code != 'offline') _key = _newKey();
      // the new price is fetched and shown before anything is asked again
      if (e.code == 'priceChanged' && mounted) setState(() => _version++);
      rethrow;
    }
    if (mounted) context.pushReplacement('/consult/session/${session['id']}');
  });

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: switch (widget.type) {
        'voice' => l.requestVoice,
        'video' => l.requestVideo,
        _ => l.requestChat,
      },
      child: PageBody(
        maxWidth: 700,
        children: [
          ConsultGate(
            builder: (context) => AccountGate(
              builder: (context) => Loader<(Map<String, dynamic>, int, List<Map<String, dynamic>>)>(
                id: '$_version',
                load: _load,
                builder: (context, data) {
                  final (a, balance, profiles) = data;
                  final rate = (a['rates'] as Map)[widget.type] as int? ?? 0;
                  final offer = widget.intro ? a['intro'] as Map? : null;
                  final enough = balance >= (offer == null ? rate * minMinutes : offer['price_paise'] as int);
                  return Panel(
                    title: '${a['name']}',
                    child: StatefulBuilder(
                      builder: (context, redraw) => Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          Text(perMinute(context, rate, lang), style: context.text.titleMedium),
                          if (offer == null) Text(l.walletDeducts(money(rate, lang, whole: true))),
                          if (offer != null) IntroLine(offer),
                          Text('${l.walletBalanceTitle}: ${money(balance, lang)}'),
                          if (offer == null)
                            Text(l.minimumNeeded(digits('$minMinutes', lang), money(rate * minMinutes, lang))),
                          const SizedBox(height: 12),
                          DropdownButtonFormField<String>(
                            initialValue: _profile,
                            isExpanded: true,
                            decoration: InputDecoration(labelText: l.shareChart),
                            items: [
                              DropdownMenuItem(value: '', child: Text(l.shareNone)),
                              for (final p in profiles)
                                DropdownMenuItem(value: '${p['id']}', child: Text('${p['name']}')),
                            ],
                            onChanged: (v) => redraw(() {
                              _profile = v ?? '';
                              _consent = false;
                              _preview = false;
                            }),
                          ),
                          if (_profile.isNotEmpty)
                            CheckboxListTile(
                              contentPadding: EdgeInsets.zero,
                              controlAffinity: ListTileControlAffinity.leading,
                              value: _consent,
                              title: Text(l.shareConsent),
                              onChanged: (v) => redraw(() => _consent = v ?? false),
                            ),
                          const SizedBox(height: 8),
                          TextField(
                            buildCounter: localCounter,
                            controller: _question,
                            maxLength: 500,
                            maxLines: 3,
                            minLines: 1,
                            decoration: InputDecoration(labelText: l.consultQuestion),
                            onChanged: (_) => redraw(() {}),
                          ),
                          if (_profile.isNotEmpty || _question.text.trim().isNotEmpty)
                            CheckboxListTile(
                              contentPadding: EdgeInsets.zero,
                              controlAffinity: ListTileControlAffinity.leading,
                              value: _preview,
                              title: Text(l.previewConsent),
                              onChanged: (v) => redraw(() => _preview = v ?? false),
                            ),
                          if (!enough)
                            FilledButton.icon(
                              onPressed: () async {
                                final needed = offer == null ? rate * minMinutes : offer['price_paise'] as int;
                                await context.push('/wallet?need=${needed - balance}');
                                if (mounted) setState(() => _version++);
                              },
                              icon: const Icon(Icons.account_balance_wallet_outlined),
                              label: Text(l.topUpContinue),
                            )
                          else ...[
                            if (_profile.isNotEmpty && !_consent)
                              Padding(padding: const EdgeInsets.only(bottom: 8), child: Text(l.consentNeededHint)),
                            FilledButton(
                              onPressed: rate > 0 && (_profile.isEmpty || _consent) && !busy
                                  ? () => _request(rate)
                                  : null,
                              child: Text(switch (widget.type) {
                                'voice' => l.requestVoice,
                                'video' => l.requestVideo,
                                _ => l.requestChat,
                              }),
                            ),
                          ],
                        ],
                      ),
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

/// Past and running sessions, both as user and as astrologer. Stays reachable with the module off.
class ConsultHistoryScreen extends ConsumerWidget {
  const ConsultHistoryScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.consultHistory,
      child: PageBody(
        maxWidth: 700,
        children: [
          Card(
            child: ListTile(
              leading: const Icon(Icons.event_outlined),
              title: Text(l.myAppointments),
              trailing: const Icon(Icons.chevron_right),
              onTap: () => context.push('/consult/appointments'),
            ),
          ),
          AccountGate(
            builder: (context) => PagedList(
              path: '/sessions',
              empty: l.noConsults,
              emptyAction: consultOpen(ref) ? l.findAstrologer : null,
              onEmptyAction: () => context.push('/consult'),
              itemBuilder: (context, s) => Card(
                child: ListTile(
                  leading: Icon(s['as'] == 'astrologer' ? Icons.support_agent : Icons.forum_outlined),
                  title: Text('${s['astrologer_name']} · ${longDay(s['created_at'], lang)}'),
                  subtitle: Text('${clockText(s['billed_seconds'] as int, lang)} · ${money(s['cost_paise'], lang)}'),
                  trailing: const Icon(Icons.chevron_right),
                  onTap: () => context.push('/consult/session/${s['id']}'),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
