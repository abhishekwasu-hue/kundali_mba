import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../state.dart';
import '../../widgets/common.dart';
import '../pages.dart';
import 'client.dart';
import 'common.dart';

/// Site selection and soil tests: a checklist that stays ticked on this device.
class SiteGuideScreen extends ConsumerStatefulWidget {
  const SiteGuideScreen({super.key});

  @override
  ConsumerState<SiteGuideScreen> createState() => _GuideState();
}

class _GuideState extends ConsumerState<SiteGuideScreen> {
  static const _key = 'vastuGuideDone';
  late final Set<String> _done = {...?ref.read(prefsProvider).getStringList(_key)};

  void _tick(String id, bool on) {
    setState(() => on ? _done.add(id) : _done.remove(id));
    ref.read(prefsProvider).setStringList(_key, _done.toList());
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return VastuPage(
      title: l.vastuSiteGuide,
      builder: (context) => PageBody(
        maxWidth: 700,
        children: [
          Loader<Json>(
            id: lang,
            load: () => ref.read(vastuApiProvider).siteGuide(lang),
            builder: (context, guide) => Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                if (guide['title'] != null)
                  Semantics(header: true, child: Text('${guide['title']}', style: context.text.titleLarge)),
                if (guide['intro'] != null) Text('${guide['intro']}'),
                for (final step in jsonList(guide['steps']))
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(8),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          CheckboxListTile(
                            controlAffinity: ListTileControlAffinity.leading,
                            value: _done.contains(step['id']),
                            onChanged: (v) => _tick('${step['id']}', v ?? false),
                            title: Text('${step['title'] ?? step['id']}', style: context.text.titleMedium),
                          ),
                          for (final key in ['how', 'meaning'])
                            if (step[key] != null)
                              Padding(padding: const EdgeInsets.symmetric(horizontal: 16), child: Text('${step[key]}')),
                          for (final o in jsonList(step['options']))
                            Padding(
                              padding: const EdgeInsets.symmetric(horizontal: 16),
                              child: Text('• ${o['label'] ?? vk(context, 'vastuResult', o['value'])}'),
                            ),
                          for (final r in jsonList(step['rules']))
                            if (r['basis'] != null)
                              Padding(
                                padding: const EdgeInsets.symmetric(horizontal: 16),
                                child: Citation(
                                  basis: asJson(r['basis']),
                                  sourceType: r['source_type'] as String?,
                                  about: r['text'] as String?,
                                ),
                              ),
                        ],
                      ),
                    ),
                  ),
                for (final key in ['engineer_note', 'papers'])
                  if (guide[key] != null) Panel(child: Text('${guide[key]}')),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
