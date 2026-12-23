import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../form_model.dart';
import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../pages.dart';
import '../place_field.dart';
import 'entry.dart';

/// One side of a matching: a saved profile, or details typed for this once.
class _Side {
  _Side(String lang) : draft = emptyDraft(lang);

  final Map<String, dynamic> draft;
  String? profile;
  bool permission = false;

  Map<String, dynamic>? body({required bool use24h}) {
    if (profile != null) return {'profile_id': profile};
    final name = '${draft['name']}'.trim();
    final birth = birthOf(draft, use24h: use24h);
    if (name.isEmpty || birth == null || !permission) return null;
    return {'name': name, 'birth': birth, 'permission_confirmed': true};
  }
}

class MatchingScreen extends ConsumerStatefulWidget {
  const MatchingScreen({super.key});

  @override
  ConsumerState<MatchingScreen> createState() => _MatchingState();
}

class _MatchingState extends ConsumerState<MatchingScreen> with Busy {
  late final _a = _Side(ref.read(settingsProvider).lang), _b = _Side(ref.read(settingsProvider).lang);
  List<Map<String, dynamic>> _profiles = const [], _saved = const [];
  bool _errors = false;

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
      final saved = ((await api.read('/matching', auth: true))['items'] as List).cast<Map<String, dynamic>>();
      if (mounted) {
        setState(() {
          _profiles = profiles;
          _saved = saved;
        });
      }
    } catch (_) {} // the form works without them
  }

  Future<void> _submit() async {
    final use24h = ref.read(settingsProvider).use24h;
    final lang = ref.read(settingsProvider).lang;
    final a = _a.body(use24h: use24h), b = _b.body(use24h: use24h);
    if (a == null || b == null) {
      setState(() => _errors = true);
      toast(context.l.needBothPeople);
      return;
    }
    final api = ref.read(apiProvider);
    String? id;
    await run(() async {
      await withStorage(context, api, () async {
        id = (await api.write('/matching', {'a': a, 'b': b}, query: {'lang': lang}))['id'] as String;
      });
    });
    if (id != null && mounted) {
      await context.push('/matching/$id');
      if (mounted) await _load();
    }
  }

  Future<void> _delete(String id) async {
    final l = context.l;
    if (!await confirm(context, l.savedMatches, l.deleteItemAsk, l.remove)) return;
    if (await run(() => ref.read(apiProvider).remove('/matching/$id'))) await _load();
  }

  Widget _person(String title, _Side side) {
    final l = context.l;
    final use24h = ref.watch(settingsProvider).use24h;
    final d = side.draft;
    Widget field(String key, String label, double width) => SizedBox(
      width: width,
      child: TextFormField(
        initialValue: '${d[key] ?? ''}',
        maxLength: key == 'name' ? 100 : 4,
        keyboardType: key == 'name' ? TextInputType.name : TextInputType.number,
        decoration: InputDecoration(labelText: label, counterText: ''),
        onChanged: (v) => d[key] = v,
      ),
    );
    return Panel(
      title: title,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          if (_profiles.isNotEmpty)
            DropdownButton<String>(
              isExpanded: true,
              value: side.profile ?? '',
              items: [
                DropdownMenuItem(value: '', child: Text(l.typeDetails)),
                for (final p in _profiles)
                  DropdownMenuItem(value: '${p['id']}', child: Text('${l.useProfile}: ${p['name']}')),
              ],
              onChanged: (v) => setState(() => side.profile = v == '' ? null : v),
            ),
          if (side.profile == null) ...[
            field('name', l.fullName, double.infinity),
            const SizedBox(height: 8),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: [field('day', l.day, 80), field('month', l.month, 100), field('year', l.year, 100)],
            ),
            CheckboxListTile(
              contentPadding: EdgeInsets.zero,
              controlAffinity: ListTileControlAffinity.leading,
              title: Text(l.accUnknown),
              value: d['time_accuracy'] == 'unknown',
              onChanged: (v) => setState(() => d['time_accuracy'] = v == true ? 'unknown' : 'exact'),
            ),
            if (d['time_accuracy'] != 'unknown')
              Wrap(
                spacing: 8,
                runSpacing: 8,
                crossAxisAlignment: WrapCrossAlignment.center,
                children: [
                  field('hour', l.hour, 90),
                  field('minute', l.minute, 90),
                  if (!use24h)
                    for (final pm in [false, true])
                      ChoiceChip(
                        label: Text(pm ? l.pm : l.am),
                        selected: d['pm'] == pm,
                        onSelected: (_) => setState(() => d['pm'] = pm),
                      ),
                ],
              ),
            const SizedBox(height: 8),
            PlaceField(
              initial: d['place'] as Map<String, dynamic>?,
              errorText: _errors && d['place'] == null ? l.placeNeeded : null,
              onSelected: (p) => setState(() => d['place'] = p),
            ),
            CheckboxListTile(
              contentPadding: EdgeInsets.zero,
              controlAffinity: ListTileControlAffinity.leading,
              title: Text(l.permission),
              subtitle: _errors && !side.permission ? Text(l.needPermission) : null,
              value: side.permission,
              onChanged: (v) => setState(() => side.permission = v ?? false),
            ),
          ],
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.matching,
      child: PageBody(
        maxWidth: 700,
        children: [
          _person(l.personGroom, _a),
          _person(l.personBride, _b),
          const SizedBox(height: 8),
          FilledButton(onPressed: busy ? null : _submit, child: Text(l.checkMatch)),
          if (_saved.isNotEmpty)
            Panel(
              title: l.savedMatches,
              child: Column(
                children: [
                  for (final m in _saved)
                    ListTile(
                      contentPadding: EdgeInsets.zero,
                      title: Text('${m['a']} · ${m['b']}'),
                      subtitle: Text(
                        '${digits((m['total'] as num).toString().replaceAll('.0', ''), lang)} / ${digits(36, lang)}',
                      ),
                      onTap: () => context.push('/matching/${m['id']}'),
                      trailing: IconButton(
                        tooltip: l.remove,
                        icon: const Icon(Icons.delete_outline),
                        onPressed: () => _delete('${m['id']}'),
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

class MatchingResultScreen extends ConsumerWidget {
  const MatchingResultScreen({super.key, required this.id});

  final String id;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final api = ref.read(apiProvider);
    Future<void> download() async {
      try {
        await launchUrl(await api.matchingPdfUri(id, lang), mode: LaunchMode.externalApplication);
      } catch (error) {
        if (context.mounted) {
          ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(context.message(error))));
        }
      }
    }

    return Shell(
      title: l.matching,
      child: PageBody(
        maxWidth: 700,
        children: [
          Loader<Map<String, dynamic>>(
            id: '$id$lang',
            load: () => api.read('/matching/$id', query: {'lang': lang}, auth: true),
            builder: (context, m) => Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text('${(m['a'] as Map)['name']} · ${(m['b'] as Map)['name']}', style: context.text.titleMedium),
                if ((m['time_unknown'] as List).contains(true)) Text(l.accUnknown),
                const SizedBox(height: 8),
                DocView(doc: m['text'] as Map<String, dynamic>),
                const SizedBox(height: 8),
                FilledButton.icon(
                  onPressed: download,
                  icon: const Icon(Icons.picture_as_pdf),
                  label: Text(l.downloadPdf),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
