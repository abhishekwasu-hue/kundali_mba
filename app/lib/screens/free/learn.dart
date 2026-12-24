import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../state.dart';
import '../../widgets/common.dart';
import '../pages.dart';
import '../vastu/common.dart';

class LearnScreen extends ConsumerWidget {
  const LearnScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final lang = ref.watch(settingsProvider).lang;
    return Shell(
      title: context.l.learn,
      child: PageBody(
        maxWidth: 700,
        children: [
          Loader<Map<String, dynamic>>(
            id: lang,
            load: () => ref.read(apiProvider).read('/learn', query: {'lang': lang}),
            builder: (context, reply) => Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                for (final a in (reply['items'] as List).cast<Map<String, dynamic>>())
                  Card(
                    child: ListTile(
                      minTileHeight: 64,
                      title: Text('${a['title']}', style: context.text.titleSmall),
                      trailing: const Icon(Icons.chevron_right),
                      onTap: () => context.push('/learn/${a['slug']}'),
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

/// The articles use headings, paragraphs and lists only.
class ArticleScreen extends ConsumerWidget {
  const ArticleScreen({super.key, required this.slug});

  final String slug;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final lang = ref.watch(settingsProvider).lang;
    Widget line(String text) {
      if (text.startsWith('# ')) {
        return Semantics(header: true, child: Text(text.substring(2), style: context.text.titleLarge));
      }
      if (text.startsWith('## ')) {
        return Semantics(header: true, child: Text(text.substring(3), style: context.text.titleMedium));
      }
      return Text(text.startsWith('- ') ? '•  ${text.substring(2)}' : text);
    }

    return Shell(
      title: context.l.learn,
      child: PageBody(
        maxWidth: 700,
        children: [
          Loader<Map<String, dynamic>>(
            id: '$slug$lang',
            load: () => ref.read(apiProvider).read('/learn/${Uri.encodeComponent(slug)}', query: {'lang': lang}),
            builder: (context, a) => Panel(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  for (final text in '${a['body']}'.split('\n'))
                    if (text.trim().isNotEmpty)
                      Padding(padding: const EdgeInsets.only(bottom: 8), child: line(text.trim())),
                ],
              ),
            ),
          ),
          // every article of the Vastu module carries its disclaimer, as its screens do
          if (slug.startsWith('vastu-')) const VastuDisclaimer(),
        ],
      ),
    );
  }
}
