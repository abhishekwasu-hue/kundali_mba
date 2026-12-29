import 'dart:async';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../api.dart';
import '../names.dart';
import '../state.dart';
import '../widgets/common.dart';
import '../widgets/error_notice.dart';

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
  /// About three minutes of asking every three seconds, then the person is told and decides.
  static const _maxPolls = 60, _maxFailures = 5;

  Timer? _timer;
  int _polls = 0, _failures = 0;
  bool _slow = false;
  Object? _error;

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
      _failures = 0;
    } catch (error) {
      if (!mounted) return;
      // what is not there, or not this person's, will not appear by asking again
      final gone = error is ApiException && const {401, 403, 404, 410}.contains(error.status);
      if (gone || ++_failures >= _maxFailures) return setState(() => _error = error);
    }
    if (++_polls >= _maxPolls) return setState(() => _slow = true);
    _timer = Timer(const Duration(seconds: 3), _poll);
  }

  void _again() {
    setState(() {
      _polls = 0;
      _failures = 0;
      _slow = false;
      _error = null;
    });
    _poll();
  }

  /// Takes this page's place in the browser history: Back must not come here only to be sent forward again.
  void _open() => Router.neglect(context, () => context.go('/kundli/${widget.id}'));

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    return Shell(
      tab: 1,
      back: '/kundlis',
      child: PageBody(
        maxWidth: 600,
        children: [
          if (_error != null)
            ErrorNotice(error: _error!, onRetry: _again)
          else ...[
            if (_slow)
              Notice(icon: Icons.hourglass_bottom, message: l.progressSlow, action: l.retry, onAction: _again)
            else
              const Stages(done: 2),
            const SizedBox(height: 12),
            Text(l.progressSafeToLeave, textAlign: TextAlign.center, style: context.text.bodySmall),
            const SizedBox(height: 16),
            OutlinedButton(onPressed: _open, child: Text(l.openKundli)),
          ],
          TextButton(onPressed: () => context.go('/kundlis'), child: Text(l.myKundlis)),
        ],
      ),
    );
  }
}
