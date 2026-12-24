import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../free/entry.dart';
import 'client.dart';
import 'common.dart';

const vastuMuhurtaKinds = ['bhoomi_puja', 'door_fixing', 'griha_pravesh', 'griha_pravesh_renovation'];

class MuhurtaTab extends ConsumerStatefulWidget {
  const MuhurtaTab({super.key, required this.propertyId});

  final String propertyId;

  @override
  ConsumerState<MuhurtaTab> createState() => _MuhurtaState();
}

class _MuhurtaState extends ConsumerState<MuhurtaTab> with Busy, AutomaticKeepAliveClientMixin {
  // the search results survive a visit to another tab
  @override
  bool get wantKeepAlive => true;

  String _kind = 'bhoomi_puja';
  DateTime _from = DateTime.now(), _to = DateTime.now().add(const Duration(days: 60));
  Json? _result;

  Future<void> _pick(bool from) async {
    final picked = await showDatePicker(
      context: context,
      initialDate: from ? _from : _to,
      firstDate: DateTime(1900),
      lastDate: DateTime(2100, 12, 31),
    );
    if (picked == null) return;
    setState(() {
      from ? _from = picked : _to = picked;
      // the service searches at most 90 days, both ends counted
      if (_to.isBefore(_from) || _to.difference(_from).inDays > 89) {
        from ? _to = picked.add(const Duration(days: 60)) : _from = picked.subtract(const Duration(days: 60));
      }
    });
  }

  Future<void> _search() async {
    setState(() => _result = null);
    await run(() async {
      final reply = await ref.read(vastuApiProvider).muhurta(widget.propertyId, {
        'kind': _kind,
        'from': isoDay(_from),
        'to': isoDay(_to),
      }, ref.read(settingsProvider).lang);
      if (mounted) setState(() => _result = reply);
    });
  }

  @override
  Widget build(BuildContext context) {
    super.build(context);
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final text = _result?['text'];
    return PageBody(
      maxWidth: 700,
      children: [
        Text(l.vastuMuhurtaIntro),
        const SizedBox(height: 12),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: [
            for (final k in vastuMuhurtaKinds)
              ChoiceChip(
                label: Text(vk(context, 'vastuMuhurta', k)),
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
        FilledButton(key: const ValueKey('muhFind'), onPressed: busy ? null : _search, child: Text(l.findTimes)),
        if (busy) const Skeleton(rows: 3),
        if (text is Map) DocView(doc: asJson(text)),
        if (text is String) Panel(child: Text(text)),
      ],
    );
  }
}
