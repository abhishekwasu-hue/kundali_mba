import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../generated/strings.g.dart';
import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../place_field.dart';
import 'entry.dart';

const _kinds = ['marriage', 'griha_pravesh', 'vehicle', 'business_start', 'naming', 'travel', 'property'];

class MuhurtaScreen extends ConsumerStatefulWidget {
  const MuhurtaScreen({super.key});

  @override
  ConsumerState<MuhurtaScreen> createState() => _MuhurtaState();
}

class _MuhurtaState extends ConsumerState<MuhurtaScreen> with Busy {
  String _kind = 'vehicle';
  DateTime _from = DateTime.now(), _to = DateTime.now().add(const Duration(days: 60));
  late Map<String, dynamic>? _place = panchangPlace(ref.read(prefsProvider).getString('panchangPlace'));
  int _placeVersion = 0;
  final _with = <String>{};
  List<Map<String, dynamic>> _profiles = const [], _saved = const [];
  Map<String, dynamic>? _result;
  final _resultAt = GlobalKey();
  bool _all = false;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final api = ref.read(apiProvider);
    if (api.token == null) return;
    try {
      final profiles = await api.profiles();
      final saved = ((await api.read('/muhurta', auth: true))['items'] as List).cast<Map<String, dynamic>>();
      if (mounted) {
        setState(() {
          _profiles = profiles;
          _saved = saved;
        });
      }
    } catch (_) {}
  }

  Map<String, dynamic> get _body => {
    'kind': _kind,
    'from': isoDay(_from),
    'to': isoDay(_to),
    'place': {'latitude': _place!['latitude'], 'longitude': _place!['longitude'], 'place_name': _place!['name']},
    'profile_ids': _with.toList(),
  };

  Future<void> _search() async {
    if (_place == null) return toast(context.l.placeNeeded);
    final api = ref.read(apiProvider);
    final lang = ref.read(settingsProvider).lang;
    setState(() {
      _result = null;
      _all = false;
    });
    await run(() async {
      final reply = await api.write('/muhurta', _body, query: {'lang': lang});
      if (mounted) setState(() => _result = reply);
    });
    if (mounted && _result != null) {
      WidgetsBinding.instance.addPostFrameCallback((_) {
        final target = _resultAt.currentContext;
        if (!mounted || target == null) return;
        Scrollable.ensureVisible(
          target,
          duration: context.reduceMotion ? Duration.zero : const Duration(milliseconds: 300),
        );
      });
    }
    if (mounted) await _load();
  }

  /// The server saves a search only with the storage consent; asking again after a yes saves it.
  Future<void> _save() async {
    final l = context.l;
    final api = ref.read(apiProvider);
    if (!await confirm(context, l.con_storage, l.storageAsk, l.agree) || !mounted) return;
    if (await run(() => api.giveConsent('storage'), done: l.saved)) await _search();
  }

  Future<void> _delete(String id) async {
    final l = context.l;
    if (!await confirm(context, l.savedSearches, l.deleteItemAsk, l.remove)) return;
    if (await run(() => ref.read(apiProvider).remove('/muhurta/$id'))) await _load();
  }

  /// Fills the form from a saved search and runs it again: the saved copy has no text in the current language.
  Future<void> _reuse(Map<String, dynamic> s) async {
    final place = s['place'] as Map<String, dynamic>;
    setState(() {
      _kind = '${s['kind']}';
      _from = DateTime.parse('${s['from']}');
      _to = DateTime.parse('${s['to']}');
      _place = {...place, 'name': place['place_name']};
      _placeVersion++;
      _with
        ..clear()
        ..addAll((s['profile_ids'] as List).cast<String>());
    });
    await _search();
    // the new run is saved as a new search: drop the old copy
    if (!mounted || _result?['id'] == null) return;
    if (await run(() => ref.read(apiProvider).remove('/muhurta/${s['id']}'))) await _load();
  }

  Future<void> _pick(bool from) async {
    final picked = await showDatePicker(
      context: context,
      initialDate: from ? _from : _to,
      firstDate: DateTime(1900),
      lastDate: DateTime(2100, 12, 31),
    );
    if (picked == null) return;
    setState(() {
      if (from) {
        _from = picked;
        if (_to.isBefore(picked)) _to = picked.add(const Duration(days: 60));
      } else {
        _to = picked;
        if (_to.isBefore(_from)) _from = picked;
      }
      // The API searches at most 90 days, both ends counted.
      if (_to.difference(_from).inDays > 89) {
        from ? _to = _from.add(const Duration(days: 89)) : _from = _to.subtract(const Duration(days: 89));
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final result = _result;
    return Shell(
      title: l.muhurta,
      child: PageBody(
        maxWidth: 700,
        children: [
          Panel(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(l.muhKind, style: context.text.titleSmall),
                const SizedBox(height: 8),
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: [
                    for (final k in _kinds)
                      ChoiceChip(
                        label: Text(lookup(l, 'muh_$k')),
                        selected: k == _kind,
                        onSelected: (_) => setState(() => _kind = k),
                      ),
                  ],
                ),
                const SizedBox(height: 12),
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: [
                    OutlinedButton.icon(
                      onPressed: () => _pick(true),
                      icon: const Icon(Icons.event),
                      label: Text(l.dateFrom(formatDate(isoDay(_from), lang))),
                    ),
                    OutlinedButton.icon(
                      onPressed: () => _pick(false),
                      icon: const Icon(Icons.event),
                      label: Text(l.dateTo(formatDate(isoDay(_to), lang))),
                    ),
                  ],
                ),
                const SizedBox(height: 12),
                PlaceField(
                  key: ValueKey(_placeVersion),
                  initial: _place == null ? null : {..._place!, 'name': placeName(ref, _place!, lang)},
                  label: l.placeLabel,
                  onSelected: (p) => setState(() => _place = p),
                ),
                if (_profiles.isNotEmpty) ...[
                  const SizedBox(height: 12),
                  Text(l.forProfiles, style: context.text.titleSmall),
                  const SizedBox(height: 8),
                  Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    children: [
                      for (final p in _profiles)
                        FilterChip(
                          label: Text('${p['name']}'),
                          selected: _with.contains(p['id']),
                          onSelected: (on) => setState(() {
                            if (!on) {
                              _with.remove(p['id']);
                            } else if (_with.length < 4) {
                              _with.add('${p['id']}');
                            }
                          }),
                        ),
                    ],
                  ),
                ],
              ],
            ),
          ),
          FilledButton.icon(
            onPressed: busy ? null : _search,
            icon: busy
                ? const SizedBox.square(dimension: 18, child: CircularProgressIndicator(strokeWidth: 2))
                : const Icon(Icons.search),
            label: Text(l.findTimes),
          ),
          if (result != null) ...[
            SizedBox(key: _resultAt, height: 12),
            _Times(
              doc: result['text'] as Map<String, dynamic>,
              lang: lang,
              all: _all,
              onAll: () => setState(() => _all = true),
            ),
            if (result['id'] == null) OutlinedButton(onPressed: busy ? null : _save, child: Text(l.saveSearch)),
          ],
          if (_saved.isNotEmpty)
            Panel(
              title: l.savedSearches,
              child: Column(
                children: [
                  for (final s in _saved)
                    ListTile(
                      contentPadding: EdgeInsets.zero,
                      title: Text('${lookup(l, 'muh_${s['kind']}')} · ${(s['place'] as Map)['place_name']}'),
                      subtitle: Text('${formatDate('${s['from']}', lang)} – ${formatDate('${s['to']}', lang)}'),
                      onTap: () => _reuse(s),
                      trailing: IconButton(
                        tooltip: l.remove,
                        icon: const Icon(Icons.delete_outline),
                        onPressed: () => _delete('${s['id']}'),
                      ),
                    ),
                ],
              ),
            ),
        ],
      ),
    );
  }
}

/// The times as one card per day, the best three days first. Falls back to the plain text when the server sends no
/// structured windows.
class _Times extends StatelessWidget {
  const _Times({required this.doc, required this.lang, required this.all, required this.onAll});

  final Map<String, dynamic> doc;
  final String lang;
  final bool all;
  final VoidCallback onAll;

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final windows = (doc['windows'] as List?)?.cast<Map<String, dynamic>>();
    if (windows == null || windows.isEmpty) return DocView(doc: doc);
    // in the server's order, which is best first
    final days = <String, List<Map<String, dynamic>>>{};
    for (final w in windows) {
      (days['${w['date']}'] ??= []).add(w);
    }
    final shown = all ? days.keys.toList() : days.keys.take(3).toList();
    Widget reason(Object? text, {bool caution = false}) => Chip(
      avatar: Icon(
        caution ? Icons.error_outline : Icons.check_circle_outline,
        size: 18,
        color: caution ? context.tokens.attention : context.tokens.strength,
      ),
      // long reasons wrap instead of running off a narrow phone
      label: Text('$text', softWrap: true, maxLines: 4),
    );
    final rest = (doc['sections'] as List).cast<Map<String, dynamic>>().where((s) => s['id'] != 'windows').toList();
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Semantics(header: true, child: Text('${doc['title']}', style: context.text.titleMedium)),
        const SizedBox(height: 8),
        for (final date in shown)
          Panel(
            title: formatDate(date, lang),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                for (final w in days[date]!) ...[
                  Text('${w['time']}', style: context.text.titleMedium),
                  const SizedBox(height: 4),
                  Wrap(
                    spacing: 6,
                    runSpacing: 4,
                    children: [
                      for (final g in w['good'] as List? ?? const []) reason(g),
                      for (final b in w['bad'] as List? ?? const []) reason(b, caution: true),
                    ],
                  ),
                  const SizedBox(height: 12),
                ],
              ],
            ),
          ),
        if (!all && days.length > shown.length)
          OutlinedButton(onPressed: onAll, child: Text(l.showAllDays(digits(days.length, lang)))),
        DocView(doc: {'title': '', 'sections': rest}),
      ],
    );
  }
}
