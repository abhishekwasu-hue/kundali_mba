import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../widgets/common.dart';
import '../free/entry.dart';
import '../trust/trust.dart' show quietProvider;

/// Home page entry points of the services, family pages and trust pages; a module that is off has none.
class ServiceLinks extends ConsumerWidget {
  const ServiceLinks({super.key, this.title});

  final String? title;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    bool on(String flag) => ref.watch(flagProvider(flag));
    final quiet = ref.watch(quietProvider).value ?? false;
    final entries = [
      if (on('area_marketplace')) (Icons.near_me_outlined, l.p17Nearby, '/nearby'),
      if (on('purohit_booking') && !quiet) (Icons.temple_hindu_outlined, l.p17BookPuja, '/rites'),
      if (on('family_tithi')) (Icons.local_florist_outlined, l.p17Ancestors, '/family/ancestors'),
      if (on('family_board')) (Icons.group_outlined, l.p17Board, '/family/board'),
      if (on('baby_names')) (Icons.child_care_outlined, l.p17Names, '/family/names'),
      if (on('second_opinion')) (Icons.fact_check_outlined, l.p17SecondOpinion, '/second-opinion'),
      if (on('prediction_diary')) (Icons.book_outlined, l.p17Diary, '/diary'),
    ];
    if (entries.isEmpty) return const SizedBox.shrink();
    return Panel(
      title: title,
      child: Column(
        children: [
          for (final (icon, title, path) in entries)
            ListTile(
              leading: Icon(icon),
              title: Text(title),
              trailing: const Icon(Icons.chevron_right),
              onTap: () => context.push(path),
            ),
        ],
      ),
    );
  }
}
