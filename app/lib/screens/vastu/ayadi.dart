import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import 'client.dart';
import 'common.dart';

const ayadiValues = ['aya', 'vyaya', 'riksha', 'yoni', 'vara', 'tithi', 'amsha'];

class AyadiTab extends ConsumerStatefulWidget {
  const AyadiTab({super.key, this.ownerProfileId});

  final String? ownerProfileId;

  @override
  ConsumerState<AyadiTab> createState() => _AyadiState();
}

class _AyadiState extends ConsumerState<AyadiTab> with Busy, AutomaticKeepAliveClientMixin {
  // what was typed and calculated survives a visit to another tab
  @override
  bool get wantKeepAlive => true;

  final _length = TextEditingController(), _breadth = TextEditingController();
  String _unit = 'hasta';
  int _star = 0; // 0 = from the owner's kundli
  Json? _result;
  List<Json>? _found;

  @override
  void dispose() {
    _length.dispose();
    _breadth.dispose();
    super.dispose();
  }

  Json? _body() {
    final length = number(_length.text), breadth = number(_breadth.text);
    if (length == null || breadth == null || length <= 0 || breadth <= 0) {
      toast(context.l.vastuSizeNeeded);
      return null;
    }
    return {
      'length': length,
      'breadth': breadth,
      'unit': _unit,
      if (_star > 0) 'nakshatra': _star else if (widget.ownerProfileId != null) 'profile_id': widget.ownerProfileId,
    };
  }

  Future<void> _calculate({Json? use}) async {
    if (use != null) {
      _length.text = '${use['length']}';
      _breadth.text = '${use['breadth']}';
    }
    final body = _body();
    if (body == null) return;
    await run(() async {
      final reply = await ref.read(vastuApiProvider).ayadi(body, ref.read(settingsProvider).lang);
      if (mounted) setState(() => _result = reply);
    });
  }

  Future<void> _find() async {
    final body = _body();
    if (body == null) return;
    await run(() async {
      final reply = await ref.read(vastuApiProvider).findDimensions(body, ref.read(settingsProvider).lang);
      if (mounted) setState(() => _found = jsonList(reply['results'] ?? reply['items']));
    });
  }

  String _name(Object? name, String lang) => name is Map ? '${name[lang] ?? name['en']}' : '${name ?? ''}';

  Widget _verdict(BuildContext context, Object? favourable) => BandTag(
    favourable == true ? 'favourable' : (favourable == false ? 'needs_attention' : 'neutral'),
    text: favourable == null ? context.l.vastuNoVerdict : null,
  );

  @override
  Widget build(BuildContext context) {
    super.build(context);
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final result = _result;
    final values = asJson(result?['values']);
    final relation = result?['nakshatra_relation'];
    return PageBody(
      maxWidth: 700,
      children: [
        Text(l.vastuAyadiIntro),
        const SizedBox(height: 12),
        for (final (key, label, controller) in [
          ('ayLength', l.vastuLength, _length),
          ('ayBreadth', l.vastuBreadth, _breadth),
        ]) ...[
          TextField(
            key: ValueKey(key),
            controller: controller,
            keyboardType: const TextInputType.numberWithOptions(decimal: true),
            decoration: InputDecoration(labelText: label),
          ),
          const SizedBox(height: 8),
        ],
        Pick<String>(
          label: l.vastuUnits,
          options: {'hasta': l.vastuUnit_hasta, 'ft': l.vastuUnit_ft, 'm': l.vastuUnit_m},
          value: _unit,
          onChanged: (v) => setState(() => _unit = v ?? _unit),
        ),
        const SizedBox(height: 8),
        Pick<int>(
          label: l.vastuStar,
          options: {
            0: widget.ownerProfileId == null ? l.vastuNotKnown : l.vastuStarFromKundli,
            for (var i = 0; i < 27; i++) i + 1: nakshatraName(i, lang),
          },
          value: _star,
          onChanged: (v) => setState(() => _star = v ?? 0),
        ),
        const SizedBox(height: 12),
        FilledButton(
          key: const ValueKey('ayCalculate'),
          onPressed: busy ? null : _calculate,
          child: Text(l.vastuCalculate),
        ),
        OutlinedButton(key: const ValueKey('ayFind'), onPressed: busy ? null : _find, child: Text(l.vastuFindSizes)),
        if (result != null)
          Panel(
            title: l.vastuResult,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                for (final id in ayadiValues)
                  if (values[id] != null)
                    Padding(
                      padding: const EdgeInsets.symmetric(vertical: 4),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          Text(
                            [
                              '${vk(context, 'vastuAyadi', id)}: ${digits(asJson(values[id])['value'] ?? '', lang)}',
                              // the star, weekday, tithi and so on by name, not only by number
                              if (id != 'aya' && id != 'vyaya') _name(asJson(values[id])['name'], lang),
                            ].where((t) => t.isNotEmpty).join(' · '),
                            style: context.text.titleSmall,
                          ),
                          if (_name(asJson(values[id])['text'], lang).isNotEmpty)
                            Text(_name(asJson(values[id])['text'], lang)),
                          _verdict(context, asJson(values[id])['favourable']),
                        ],
                      ),
                    ),
                if (result['length_shorter'] == true)
                  BandTag('needs_attention', text: '${result['length_text'] ?? l.vastuLengthShorter}'),
                Text(l.vastuAyadiNote, style: context.text.bodySmall),
                const Divider(),
                BandTag(
                  result['aya_gt_vyaya'] == true ? 'favourable' : 'needs_attention',
                  text: result['aya_gt_vyaya'] == true ? l.vastuAyaMore : l.vastuAyaNotMore,
                ),
                if (relation is Map) ...[
                  Text(l.vastuStarRelation('${relation['text'] ?? _name(relation['name'], lang)}')),
                  _verdict(context, relation['favourable']),
                ] else if (relation != null)
                  Text(l.vastuStarRelation('$relation')),
                if (result['all_favourable'] == true) BandTag('favourable', text: l.vastuAllFavourable),
              ],
            ),
          ),
        if (_found != null)
          Panel(
            title: l.vastuFindSizes,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                if (_found!.isEmpty) Text(l.vastuNoSizes),
                for (final f in _found!)
                  ListTile(
                    contentPadding: EdgeInsets.zero,
                    leading: const Icon(Icons.straighten),
                    title: Text(l.vastuSize(num1(f['length'] as num, lang), num1(f['breadth'] as num, lang))),
                    onTap: () => _calculate(use: f),
                  ),
              ],
            ),
          ),
      ],
    );
  }
}
