import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../api.dart';
import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../free/entry.dart';
import '../pages.dart';
import '../place_field.dart';
import 'client.dart';
import 'common.dart';

typedef _PlaceKey = (String, double?, double?, String);

_PlaceKey _placeKey(Json p, String lang) =>
    ('${p['place_name'] ?? ''}', (p['latitude'] as num?)?.toDouble(), (p['longitude'] as num?)?.toDouble(), lang);

/// A property keeps the place name as it was chosen. For a name in Latin letters read in Marathi or Hindi, the
/// gazetteer is asked for the name of that very place; null when it has none.
final _localPlaceProvider = FutureProvider.family<String?, _PlaceKey>((ref, key) async {
  final (name, latitude, longitude, lang) = key;
  if (lang == 'en' || latitude == null || longitude == null || !RegExp(r'^[ -~]{2,60}$').hasMatch(name)) return null;
  try {
    for (final found in await ref.watch(apiProvider).searchPlaces(name, lang)) {
      if (((found['latitude'] as num) - latitude).abs() < .01 &&
          ((found['longitude'] as num) - longitude).abs() < .01) {
        return found['name'] as String?;
      }
    }
  } on ApiException {
    // the name as saved will do
  }
  return null;
});

class VastuListScreen extends ConsumerStatefulWidget {
  const VastuListScreen({super.key});

  @override
  ConsumerState<VastuListScreen> createState() => _ListState();
}

class _ListState extends ConsumerState<VastuListScreen> {
  int _version = 0;

  Future<void> _go(String path) async {
    await context.push(path);
    if (mounted) setState(() => _version++);
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    return VastuPage(
      title: l.vastu,
      back: '/',
      builder: (context) => PageBody(
        maxWidth: 700,
        children: [
          Text(l.vastuIntro),
          const SizedBox(height: 12),
          FilledButton.icon(
            key: const ValueKey('vastuAdd'),
            onPressed: () => _go('/vastu/new'),
            icon: const Icon(Icons.add_home_work_outlined),
            label: Text(l.vastuAddProperty),
          ),
          const SizedBox(height: 8),
          OutlinedButton.icon(
            onPressed: () => _go('/vastu/guide'),
            icon: const Icon(Icons.checklist),
            label: Text(l.vastuSiteGuide),
          ),
          if (ref.watch(flagProvider('learn')))
            TextButton.icon(
              onPressed: () => _go('/learn'),
              icon: const Icon(Icons.menu_book_outlined),
              label: Text(l.learn),
            ),
          const SizedBox(height: 8),
          Loader<List<Json>>(
            id: '$_version',
            load: () => ref.read(vastuApiProvider).properties(),
            builder: (context, items) => items.isEmpty
                ? Notice(icon: Icons.home_work_outlined, message: l.vastuNoProperties)
                : Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      for (final p in items)
                        Card(
                          child: ListTile(
                            leading: const Icon(Icons.home_work_outlined),
                            title: Text('${p['name']}'),
                            subtitle: Text(
                              [
                                vk(context, 'vastuType', p['type']),
                                ref.watch(_localPlaceProvider(_placeKey(p, ref.watch(settingsProvider).lang))).value ??
                                    p['place_name'],
                              ].where((v) => v != null && '$v'.isNotEmpty).join(' · '),
                            ),
                            trailing: const Icon(Icons.chevron_right),
                            onTap: () => _go('/vastu/property/${p['id']}'),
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

/// A new property, or [id] to change one.
class PropertyFormScreen extends ConsumerWidget {
  const PropertyFormScreen({super.key, this.id});

  final String? id;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    return VastuPage(
      title: id == null ? l.vastuAddProperty : l.vastuEditProperty,
      back: id == null ? '/vastu' : '/vastu/property/$id',
      builder: (context) => Loader<(Json, List<Json>, List<Json>)>(
        id: '$id',
        load: () async {
          final api = ref.read(vastuApiProvider);
          final profiles = await ref.read(apiProvider).profiles().catchError((_) => <Json>[]);
          if (id == null) return (<String, dynamic>{}, profiles, <Json>[]);
          final reply = await api.property(id!);
          final history = await api.history(id!).catchError((_) => <Json>[]);
          return (asJson(reply['property'] ?? reply), profiles, history);
        },
        builder: (context, data) => _Form(id: id, property: data.$1, profiles: data.$2, history: data.$3),
      ),
    );
  }
}

class _Form extends ConsumerStatefulWidget {
  const _Form({required this.id, required this.property, required this.profiles, required this.history});

  final String? id;
  final Json property;
  final List<Json> profiles, history;

  @override
  ConsumerState<_Form> createState() => _FormState();
}

class _FormState extends ConsumerState<_Form> with Busy {
  late final _name = TextEditingController(text: widget.property['name'] as String? ?? '');
  late final _year = TextEditingController(text: '${widget.property['year'] ?? ''}');
  late final _floor = TextEditingController(text: '${widget.property['floor'] ?? ''}');
  late String _type = widget.property['type'] as String? ?? 'house';
  late String? _facing = widget.property['entrance_facing'] as String?;
  late String? _owner = widget.property['owner_profile_id'] as String?;
  late String? _spouse = widget.property['spouse_profile_id'] as String?;
  late Json? _place = (widget.property['place_name'] as String? ?? '').isEmpty
      ? null
      : {
          'name': widget.property['place_name'],
          'latitude': widget.property['latitude'],
          'longitude': widget.property['longitude'],
        };
  bool _tried = false;

  @override
  void dispose() {
    _name.dispose();
    _year.dispose();
    _floor.dispose();
    super.dispose();
  }

  Future<void> _save() async {
    setState(() => _tried = true);
    if (_name.text.trim().isEmpty) return;
    final api = ref.read(vastuApiProvider);
    final body = <String, dynamic>{
      'type': _type,
      'name': _name.text.trim(),
      'place_name': _place?['name'] ?? '',
      'latitude': _place?['latitude'],
      'longitude': _place?['longitude'],
      'owner_profile_id': _owner,
      'spouse_profile_id': _spouse,
      'year': int.tryParse(westernDigits(_year.text.trim())),
      'floor': int.tryParse(westernDigits(_floor.text.trim())),
      'entrance_facing': _facing,
    };
    String? saved = widget.id;
    await run(() async {
      final kept = await withStorage(context, ref.read(apiProvider), () async {
        saved == null ? saved = await api.createProperty(body) : await api.updateProperty(saved!, body);
      });
      if (!kept) saved = null;
    });
    if (!mounted || saved == null) return;
    if (widget.id == null) {
      context.pushReplacement('/vastu/property/$saved');
    } else {
      context.pop();
    }
  }

  Future<void> _delete() async {
    final l = context.l;
    if (!await confirm(context, l.vastuDeleteProperty, l.deleteItemAsk, l.remove)) return;
    if (await run(() => ref.read(vastuApiProvider).deleteProperty(widget.id!)) && mounted) context.go('/vastu');
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final people = {'': l.vastuNobody, for (final p in widget.profiles) '${p['id']}': '${p['name']}'};
    return PageBody(
      maxWidth: 700,
      children: [
        Text(l.vastuType, style: context.text.titleSmall),
        const SizedBox(height: 8),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: [
            for (final t in propertyTypes)
              ChoiceChip(
                label: Text(vk(context, 'vastuType', t)),
                selected: t == _type,
                onSelected: (_) => setState(() => _type = t),
              ),
          ],
        ),
        const SizedBox(height: 16),
        TextField(
          key: const ValueKey('vastuName'),
          controller: _name,
          maxLength: 60,
          decoration: InputDecoration(
            labelText: l.vastuName,
            errorText: _tried && _name.text.trim().isEmpty ? l.required : null,
          ),
        ),
        const SizedBox(height: 8),
        PlaceField(initial: _place, label: l.vastuPlace, onSelected: (p) => setState(() => _place = p)),
        const SizedBox(height: 12),
        Pick<String>(
          label: l.vastuOwner,
          options: people,
          value: _owner ?? '',
          onChanged: (v) => setState(() => _owner = v == '' ? null : v),
        ),
        const SizedBox(height: 12),
        Pick<String>(
          label: l.vastuSpouse,
          options: people,
          value: _spouse ?? '',
          onChanged: (v) => setState(() => _spouse = v == '' ? null : v),
        ),
        const SizedBox(height: 12),
        TextField(
          controller: _year,
          keyboardType: TextInputType.number,
          decoration: InputDecoration(labelText: l.vastuYear),
        ),
        const SizedBox(height: 12),
        TextField(
          controller: _floor,
          keyboardType: TextInputType.number,
          decoration: InputDecoration(labelText: l.vastuFloorOfHome),
        ),
        const SizedBox(height: 12),
        Pick<String>(
          label: l.vastuFacing,
          options: {'': l.vastuNotKnown, for (final z in zones8) z: zoneName(context, z)},
          value: _facing ?? '',
          onChanged: (v) => setState(() => _facing = v == '' ? null : v),
        ),
        const SizedBox(height: 16),
        FilledButton(key: const ValueKey('vastuSave'), onPressed: busy ? null : _save, child: Text(l.save)),
        if (widget.id != null) ...[
          TextButton.icon(
            onPressed: busy ? null : _delete,
            icon: const Icon(Icons.delete_outline),
            label: Text(l.vastuDeleteProperty),
          ),
          if (widget.history.isNotEmpty)
            ExpansionTile(
              title: Text(l.vastuHistory),
              children: [
                for (final h in widget.history)
                  ListTile(
                    title: Text(
                      [for (final f in h['fields'] as List? ?? const []) vk(context, 'vastuField', f)].join(', '),
                    ),
                    subtitle: h['at'] == null ? null : Text(formatDate('${h['at']}'.substring(0, 10), lang)),
                  ),
              ],
            ),
        ],
      ],
    );
  }
}
