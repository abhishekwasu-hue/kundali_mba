import 'dart:async';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../names.dart';
import '../state.dart';
import '../widgets/common.dart';

const _estimateSeconds = 90;

/// The four stages; [done] counts the finished ones.
class Stages extends ConsumerWidget {
  const Stages({super.key, required this.done});

  final int done;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final names = [l.stage1, l.stage2, l.stage3, l.stage4];
    return Column(
      children: [
        const SizedBox(height: 24),
        const Mandala(),
        const SizedBox(height: 24),
        for (var i = 0; i < names.length; i++)
          ListTile(
            leading: Icon(
              i < done
                  ? Icons.check_circle
                  : i == done
                  ? Icons.hourglass_top
                  : Icons.circle_outlined,
              color: i < done ? context.tokens.strength : context.tokens.primary,
            ),
            title: Text(names[i]),
          ),
        Text(l.eta(digits(_estimateSeconds, lang)), style: context.text.bodySmall),
      ],
    );
  }
}

class ProgressScreen extends ConsumerStatefulWidget {
  const ProgressScreen({super.key, required this.id});

  final String id;

  @override
  ConsumerState<ProgressScreen> createState() => _ProgressScreenState();
}

class _ProgressScreenState extends ConsumerState<ProgressScreen> {
  Timer? _timer;

  @override
  void initState() {
    super.initState();
    _poll();
  }

  Future<void> _poll() async {
    try {
      final document = await ref.read(apiProvider).kundli(widget.id);
      if (!mounted) return;
      if (document['status'] != 'queued') return _open();
    } catch (_) {
      if (!mounted) return;
    }
    _timer = Timer(const Duration(seconds: 3), _poll);
  }

  /// Takes this page's place in the browser history: Back must not come here only to be sent forward again.
  void _open() => Router.neglect(context, () => context.go('/kundli/${widget.id}'));

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Shell(
    tab: 1,
    back: '/kundlis',
    child: PageBody(
      maxWidth: 600,
      children: [
        const Stages(done: 2),
        const SizedBox(height: 16),
        OutlinedButton(onPressed: _open, child: Text(context.l.openKundli)),
      ],
    ),
  );
}
