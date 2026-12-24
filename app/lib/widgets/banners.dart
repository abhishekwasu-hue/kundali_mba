import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../state.dart';
import 'common.dart';

/// The banners running now in the reader's language, as plain text. A tap opens a page of the app, nothing outside
/// it. Nothing is shown when there is none or they cannot be read.
class Banners extends ConsumerStatefulWidget {
  const Banners({super.key});

  @override
  ConsumerState<Banners> createState() => _BannersState();
}

class _BannersState extends ConsumerState<Banners> {
  String? _lang;
  List<Map<String, dynamic>> _items = const [];

  Future<void> _load(String lang) async {
    try {
      final reply = await ref.read(apiProvider).read('/banners', query: {'lang': lang});
      if (mounted && lang == _lang) setState(() => _items = (reply['items'] as List).cast<Map<String, dynamic>>());
    } catch (_) {
      // a banner is never worth an error on the home page
    }
  }

  @override
  Widget build(BuildContext context) {
    final lang = ref.watch(settingsProvider).lang;
    if (lang != _lang) {
      _lang = lang;
      _items = const [];
      _load(lang);
    }
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        for (final b in _items)
          Card(
            child: ListTile(
              title: Text('${b['title']}', style: context.text.titleSmall),
              subtitle: '${b['body']}'.isEmpty ? null : Text('${b['body']}'),
              trailing: '${b['link']}'.startsWith('/') ? const Icon(Icons.chevron_right) : null,
              onTap: '${b['link']}'.startsWith('/') ? () => context.push('${b['link']}') : null,
            ),
          ),
      ],
    );
  }
}
