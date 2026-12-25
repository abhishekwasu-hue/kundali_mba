import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../state.dart';
import '../../widgets/common.dart';
import '../free/entry.dart';
import '../pages.dart';
import 'checks.dart';
import 'client.dart';
import 'common.dart';

/// What was shared for one consultation: the snapshot of plan and results, and the expert's notes.
class SharedScreen extends ConsumerStatefulWidget {
  const SharedScreen({super.key, required this.sessionId});

  final String sessionId;

  @override
  ConsumerState<SharedScreen> createState() => _SharedState();
}

class _SharedState extends ConsumerState<SharedScreen> with Busy {
  final _note = TextEditingController();
  int _version = 0;

  @override
  void dispose() {
    _note.dispose();
    super.dispose();
  }

  Future<void> _add() async {
    final text = _note.text.trim();
    if (text.isEmpty) return;
    if (await run(() => ref.read(vastuApiProvider).expertNote(widget.sessionId, text), done: context.l.saved) &&
        mounted) {
      _note.clear();
      setState(() => _version++);
    }
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final experts = ref.watch(flagProvider('vastu_experts'));
    return VastuPage(
      title: l.vastuSharedTitle,
      back: '/consult/session/${widget.sessionId}',
      builder: (context) => !experts
          ? Notice(icon: Icons.home_work_outlined, message: l.featureOff)
          : PageBody(
              maxWidth: 700,
              children: [
                Loader<Json>(
                  id: '$lang$_version',
                  load: () => ref.read(vastuApiProvider).shared(widget.sessionId, lang),
                  builder: (context, data) {
                    final property = asJson(data['property']);
                    final rooms = jsonList(asJson(data['plan'])['rooms']);
                    final notes = data['notes'] as List? ?? const [];
                    return Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        if (property.isNotEmpty)
                          Panel(
                            title: '${property['name']}',
                            child: Text(
                              [
                                vk(context, 'vastuType', property['type']),
                                rooms.map((r) => vk(context, 'vastuRoom', r['type'])).join(', '),
                              ].where((v) => v.isNotEmpty).join('\n'),
                            ),
                          ),
                        if (data['results'] != null || data['checks'] != null)
                          ChecksView(data: asJson(data['checks'] ?? data), rooms: rooms),
                        if (notes.isNotEmpty)
                          Panel(
                            title: l.vastuExpertNotes,
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.stretch,
                              children: [for (final n in notes) Text('${n is Map ? n['text'] : n}')],
                            ),
                          ),
                        if (data['as'] == 'astrologer') ...[
                          TextField(
                            controller: _note,
                            minLines: 2,
                            maxLines: 6,
                            maxLength: 2000,
                            decoration: InputDecoration(labelText: l.vastuExpertNotes),
                          ),
                          FilledButton(onPressed: busy ? null : _add, child: Text(l.save)),
                        ],
                      ],
                    );
                  },
                ),
              ],
            ),
    );
  }
}
