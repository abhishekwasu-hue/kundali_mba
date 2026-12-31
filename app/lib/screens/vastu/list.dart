import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../free/entry.dart';
import '../pages.dart';
import '../place_field.dart';
import 'client.dart';
import 'common.dart';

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
                                if ('${p['place_name'] ?? ''}'.isNotEmpty)
                                  placeName(ref, {
                                    'name': p['place_name'],
                                    'latitude': p['latitude'],
                                    'longitude': p['longitude'],
                                  }, ref.watch(settingsProvider).lang),
                              ].where((v) => v.isNotEmpty).join(' · '),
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
  final _nameKey = GlobalKey(), _yearKey = GlobalKey(), _floorKey = GlobalKey();

  @override
  void dispose() {
    _name.dispose();
    _year.dispose();
    _floor.dispose();
    super.dispose();
  }

  /// Empty is fine; anything else must be a whole number the server takes.
  bool _fits(TextEditingController c, int min, int max) {
    final text = westernDigits(c.text.trim());
    final n = int.tryParse(text);
    return text.isEmpty || (n != null && n >= min && n <= max);
  }

  bool get _yearOk => _fits(_year, 1700, 2200);
  bool get _floorOk => _fits(_floor, -5, 100);

  Future<void> _save() async {
    setState(() => _tried = true);
    final wrong = _name.text.trim().isEmpty ? _nameKey : (!_yearOk ? _yearKey : (!_floorOk ? _floorKey : null));
    if (wrong != null) {
      await Scrollable.ensureVisible(wrong.currentContext!, alignment: .1);
      return;
    }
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
      context.canPop() ? context.pop() : context.go('/vastu'); // opened by its address: nothing to go back to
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
        KeyedSubtree(
          key: _nameKey,
          child: TextField(
            buildCounter: localCounter,
            key: const ValueKey('vastuName'),
            controller: _name,
            maxLength: 60,
            onChanged: (_) {
              if (_tried) setState(() {});
            },
            decoration: InputDecoration(
              labelText: l.vastuName,
              errorText: _tried && _name.text.trim().isEmpty ? l.required : null,
            ),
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
          key: _yearKey,
          controller: _year,
          keyboardType: TextInputType.number,
          onChanged: (_) {
            if (_tried) setState(() {});
          },
          decoration: InputDecoration(
            labelText: l.vastuYear,
            errorText: _tried && !_yearOk ? l.vastuBadYear : null,
            errorMaxLines: 2,
          ),
        ),
        const SizedBox(height: 12),
        TextField(
          key: _floorKey,
          controller: _floor,
          keyboardType: TextInputType.number,
          onChanged: (_) {
            if (_tried) setState(() {});
          },
          decoration: InputDecoration(
            labelText: l.vastuFloorOfHome,
            errorText: _tried && !_floorOk ? l.vastuBadFloor : null,
            errorMaxLines: 2,
          ),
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
