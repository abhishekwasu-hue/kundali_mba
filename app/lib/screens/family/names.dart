import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../api.dart';
import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../free/entry.dart';
import '../money/common.dart';
import '../pages.dart';
import '../partners/common.dart';

/// The address another person opens to see a shortlist (the app's own page, without a sign-in).
String shareLink(Api api, String token) {
  final base = kIsWeb ? Uri.base : Uri.parse(api.base);
  return '${base.origin}/#/names/shared/$token';
}

/// Baby names by the birth star's starting syllables, with a shortlist that can be shared by link.
class NamesScreen extends ConsumerStatefulWidget {
  const NamesScreen({super.key});

  @override
  ConsumerState<NamesScreen> createState() => _NamesState();
}

class _NamesState extends ConsumerState<NamesScreen> with Busy {
  String _profile = '', _gender = '', _q = '', _syllable = '';
  final _chosen = <String>{};
  String? _link;
  int _version = 0;
  final _syllableText = TextEditingController(), _searchText = TextEditingController();
  Timer? _typing;

  @override
  void dispose() {
    _typing?.cancel();
    _syllableText.dispose();
    _searchText.dispose();
    super.dispose();
  }

  /// Searching follows the typing after a short pause; the keyboard's own key still works at once.
  void _apply({bool now = false}) {
    _typing?.cancel();
    void apply() => setState(() {
      _syllable = _syllableText.text.trim();
      _q = _searchText.text.trim();
    });
    if (now) return apply();
    setState(() {}); // the clear button
    _typing = Timer(const Duration(milliseconds: 500), apply);
  }

  Widget _search(TextEditingController c, String label, IconData icon) => TextField(
    controller: c,
    textInputAction: TextInputAction.search,
    onChanged: (_) => _apply(),
    onSubmitted: (_) => _apply(now: true),
    decoration: InputDecoration(
      labelText: label,
      prefixIcon: Icon(icon),
      suffixIcon: c.text.isEmpty
          ? null
          : IconButton(
              tooltip: context.l.uiClear,
              icon: const Icon(Icons.clear),
              onPressed: () {
                c.clear();
                _apply(now: true);
              },
            ),
    ),
  );

  Future<void> _save(bool share) async {
    final api = ref.read(apiProvider);
    await run(() async {
      late Json saved;
      final done = await withStorage(context, api, () async {
        saved = await api.write('/family/names/shortlists', {
          if (_profile.isNotEmpty) 'profile_id': _profile,
          'names': _chosen.toList(),
          'share': share,
        });
      });
      if (!done || !mounted) return;
      setState(() {
        _chosen.clear();
        _link = saved['share_token'] == null ? null : shareLink(api, '${saved['share_token']}');
        _version++;
      });
    });
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final api = ref.read(apiProvider);
    final list = PageBody(
      maxWidth: 700,
      children: [
        FlagGate(
          flag: 'baby_names',
          builder: (context) => AccountGate(
            builder: (context) => Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              spacing: 12,
              children: [
                Loader<List<Json>>(
                  id: 'profiles',
                  load: () => api.profiles(),
                  builder: (context, profiles) => DropdownButtonFormField<String>(
                    initialValue: _profile,
                    isExpanded: true,
                    decoration: InputDecoration(labelText: l.p17BabyProfile),
                    items: [
                      DropdownMenuItem(value: '', child: Text(l.p17AllNames)),
                      for (final p in profiles) DropdownMenuItem(value: '${p['id']}', child: Text('${p['name']}')),
                    ],
                    onChanged: (v) => setState(() {
                      _profile = v ?? '';
                      _syllable = '';
                      _syllableText.clear();
                    }),
                  ),
                ),
                Choices<String>(
                  options: {'': l.p17Any, 'boy': l.p17Boy, 'girl': l.p17Girl, 'unisex': l.p17Unisex},
                  selected: _gender,
                  onSelected: (v) => setState(() => _gender = v),
                ),
                _search(_syllableText, l.p17Syllable, Icons.abc),
                _search(_searchText, l.p17SearchMeaning, Icons.search),
                Loader<Json>(
                  id: '$_profile|$_gender|$_q|$_syllable|$lang',
                  load: () => api.read(
                    '/family/names',
                    query: {
                      'lang': lang,
                      if (_profile.isNotEmpty) 'profile_id': _profile,
                      if (_syllable.isNotEmpty) 'syllable': _syllable,
                      if (_gender.isNotEmpty) 'gender': _gender,
                      if (_q.isNotEmpty) 'q': _q,
                    },
                    auth: true,
                  ),
                  builder: (context, reply) => Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      if (reply['nakshatra_name'] != null)
                        Text(
                          l.p17NakshatraLine('${reply['nakshatra_name']}', digits(reply['pada'] as int? ?? 0, lang)),
                          style: context.text.titleMedium,
                        ),
                      if (textList(reply['syllables']).isNotEmpty)
                        Text('${l.p17Syllables}: ${textList(reply['syllables']).join(', ')}'),
                      for (final n in textList(reply['notes'])) Text(n),
                      for (final item in jsonList(reply['items']))
                        CheckboxListTile(
                          value: _chosen.contains('${item['id']}'),
                          title: Text('${item['name']}'),
                          // the list's source notes are written in English only
                          subtitle: Text(
                            lang == 'en'
                                ? '${item['meaning']}\n${l.p17Source}: ${item['source']}'
                                : '${item['meaning']}',
                          ),
                          isThreeLine: lang == 'en',
                          onChanged: (v) => setState(
                            () => v == true ? _chosen.add('${item['id']}') : _chosen.remove('${item['id']}'),
                          ),
                        ),
                      if (jsonList(reply['items']).isEmpty) Text(l.p17None),
                      if (ref.watch(flagProvider('purohit_booking')) && (reply['book'] as Map?)?['rite_key'] != null)
                        OutlinedButton(
                          onPressed: () => context.push('/rites/${(reply['book'] as Map)['rite_key']}/book'),
                          child: Text(l.p17BookNaming),
                        ),
                    ],
                  ),
                ),
                if (_link != null) ...[
                  SelectableText(_link!),
                  TextButton.icon(
                    onPressed: () => Clipboard.setData(ClipboardData(text: _link!)),
                    icon: const Icon(Icons.copy),
                    label: Text(l.p17CopyLink),
                  ),
                ],
                Loader<Json>(
                  id: '$_version$lang',
                  load: () => api.read('/family/names/shortlists', query: {'lang': lang}, auth: true),
                  builder: (context, reply) => Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      for (final s in jsonList(reply['items']))
                        Card(
                          child: ListTile(
                            title: Text(jsonList(s['names']).map((n) => n['name']).join(', ')),
                            subtitle: s['shared'] == true ? Text(l.p17Shared) : null,
                            trailing: IconButton(
                              tooltip: l.remove,
                              icon: const Icon(Icons.delete_outline),
                              onPressed: () async {
                                if (!await confirm(context, l.remove, l.uiRemoveShortlist, l.remove)) return;
                                await run(() async {
                                  await api.remove('/family/names/shortlists/${s['id']}');
                                  if (mounted) setState(() => _version++);
                                });
                              },
                            ),
                          ),
                        ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ),
      ],
    );
    return Shell(
      title: l.p17Names,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Expanded(child: list),
          // what can be done with the ticked names stays on screen, wherever the list is scrolled to
          if (_chosen.isNotEmpty)
            Material(
              elevation: 3,
              color: Theme.of(context).colorScheme.surfaceContainerHigh,
              child: Padding(
                padding: const EdgeInsets.fromLTRB(16, 8, 16, 8),
                child: Wrap(
                  alignment: WrapAlignment.center,
                  crossAxisAlignment: WrapCrossAlignment.center,
                  spacing: 8,
                  runSpacing: 4,
                  children: [
                    Text(l.uiSelected(digits(_chosen.length, lang))),
                    FilledButton(onPressed: busy ? null : () => _save(false), child: Text(l.p17SaveShortlist)),
                    OutlinedButton(onPressed: busy ? null : () => _save(true), child: Text(l.p17ShareShortlist)),
                  ],
                ),
              ),
            ),
        ],
      ),
    );
  }
}

class SharedNamesScreen extends ConsumerWidget {
  const SharedNamesScreen({super.key, required this.token});

  final String token;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.p17Names,
      child: PageBody(
        maxWidth: 700,
        children: [
          Loader<Json>(
            id: '$token$lang',
            load: () => ref.read(apiProvider).read('/family/names/shared/$token', query: {'lang': lang}),
            builder: (context, reply) => Column(
              children: [
                for (final n in jsonList(reply['items']))
                  Card(
                    child: ListTile(title: Text('${n['name']}'), subtitle: Text('${n['meaning']}')),
                  ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
