import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../engage.dart';
import '../pages.dart';
import 'entry.dart';

/// Today, week, month and year, for a saved profile or a moon sign.
class HoroscopeScreen extends ConsumerStatefulWidget {
  const HoroscopeScreen({super.key});

  @override
  ConsumerState<HoroscopeScreen> createState() => _HoroscopeState();
}

class _HoroscopeState extends ConsumerState<HoroscopeScreen> {
  String _period = 'day';

  /// A profile id, or 's0'..'s11' for a moon sign.
  late String _who = ref.read(prefsProvider).getString('horoscopeFor') ?? 's0';
  late final Future<List<Map<String, dynamic>>> _profiles = _load();

  Future<List<Map<String, dynamic>>> _load() async {
    final api = ref.read(apiProvider);
    // no guest account is made just to read a sign's horoscope
    if (api.token == null) return const [];
    try {
      return await api.profiles();
    } catch (_) {
      return const [];
    }
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: l.horoscope,
      child: PageBody(
        maxWidth: 700,
        children: [
          FutureBuilder<List<Map<String, dynamic>>>(
            future: _profiles,
            builder: (context, snapshot) {
              if (snapshot.connectionState != ConnectionState.done) return const Skeleton(rows: 3);
              final profiles = snapshot.data ?? const [];
              final known = _who.startsWith('s') || profiles.any((p) => p['id'] == _who);
              final who = known ? _who : 's0';
              return Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  InputDecorator(
                    decoration: InputDecoration(labelText: l.horoscopeOf),
                    child: DropdownButton<String>(
                      isExpanded: true,
                      underline: const SizedBox.shrink(),
                      value: who,
                      items: [
                        for (final p in profiles) DropdownMenuItem(value: '${p['id']}', child: Text('${p['name']}')),
                        for (var i = 0; i < 12; i++)
                          DropdownMenuItem(value: 's$i', child: Text('${l.moonSign}: ${signName(i, lang)}')),
                      ],
                      onChanged: (v) {
                        ref.read(prefsProvider).setString('horoscopeFor', v!);
                        setState(() => _who = v);
                      },
                    ),
                  ),
                  const SizedBox(height: 12),
                  SegmentedButton<String>(
                    showSelectedIcon: false,
                    segments: [
                      ButtonSegment(value: 'day', label: Text(l.periodDay)),
                      ButtonSegment(value: 'week', label: Text(l.periodWeek)),
                      ButtonSegment(value: 'month', label: Text(l.periodMonth)),
                      ButtonSegment(value: 'year', label: Text(l.periodYear)),
                    ],
                    selected: {_period},
                    onSelectionChanged: (v) => setState(() => _period = v.first),
                  ),
                  const SizedBox(height: 16),
                  Loader<Map<String, dynamic>>(
                    id: '$who$_period$lang',
                    load: () {
                      final sign = who.startsWith('s') ? who.substring(1) : null;
                      return ref
                          .read(apiProvider)
                          .read(
                            '/horoscope',
                            query: {
                              'period': _period,
                              'lang': lang,
                              if (sign != null) 'moon_sign': sign else 'profile': who,
                            },
                            auth: sign == null,
                          );
                    },
                    builder: (context, h) => Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        Text(
                          h['date'] == h['end']
                              ? formatDate('${h['date']}', lang)
                              : '${formatDate('${h['date']}', lang)} – ${formatDate('${h['end']}', lang)}',
                          style: context.text.titleSmall,
                        ),
                        Text('${l.moonSign}: ${signName(h['moon_sign'] as int, lang)}'),
                        const SizedBox(height: 8),
                        DocView(doc: h['text'] as Map<String, dynamic>),
                        if (ref.watch(flagProvider('share_cards')))
                          ShareHoroscope(sign: h['moon_sign'] as int, lang: lang),
                        Text(l.disclaimer, style: context.text.bodySmall, textAlign: TextAlign.center),
                      ],
                    ),
                  ),
                ],
              );
            },
          ),
        ],
      ),
    );
  }
}
