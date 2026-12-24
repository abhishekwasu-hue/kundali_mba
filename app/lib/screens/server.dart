import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../server.dart';
import '../state.dart';
import '../widgets/common.dart';

/// Test builds only: where the server is.
class ServerScreen extends ConsumerStatefulWidget {
  const ServerScreen({super.key});

  @override
  ConsumerState<ServerScreen> createState() => _ServerScreenState();
}

class _ServerScreenState extends ConsumerState<ServerScreen> {
  late final _field = TextEditingController(text: ref.read(serverUrlProvider) ?? '');
  String? _error;
  bool _busy = false;

  @override
  void dispose() {
    _field.dispose();
    super.dispose();
  }

  Future<void> _save() async {
    final l = context.l;
    final address = serverAddress(_field.text);
    if (address == null) return setState(() => _error = l.serverBadAddress);
    setState(() {
      _busy = true;
      _error = null;
    });
    final ok = await serverAnswers(ref.read(serverClientProvider), Uri.parse('$address/api/health'));
    if (!mounted) return;
    if (!ok) {
      return setState(() {
        _busy = false;
        _error = l.serverUnreachable;
      });
    }
    await ref.read(serverUrlProvider.notifier).set(address);
    if (mounted) context.go('/');
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    return Shell(
      title: l.serverTitle,
      child: PageBody(
        maxWidth: 700,
        children: [
          Panel(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(l.serverHint),
                const SizedBox(height: 12),
                TextField(
                  key: const ValueKey('serverAddress'),
                  controller: _field,
                  keyboardType: TextInputType.url,
                  autocorrect: false,
                  decoration: InputDecoration(labelText: l.serverTitle, errorText: _error, errorMaxLines: 3),
                ),
                const SizedBox(height: 12),
                FilledButton(onPressed: _busy ? null : _save, child: Text(l.serverSave)),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
