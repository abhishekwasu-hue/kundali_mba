import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../money/common.dart';
import '../pages.dart';

/// The intro price and minutes of an astrologer who offers first sessions.
class IntroLine extends ConsumerWidget {
  const IntroLine(this.intro, {super.key});

  final Map intro;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final lang = ref.watch(settingsProvider).lang;
    return Text(context.l.p17IntroOffer(money(intro['price_paise'], lang), digits('${intro['minutes']}', lang)));
  }
}

/// How many intro sessions are left (across the platform), and the way to start one.
class IntroButton extends ConsumerWidget {
  const IntroButton({super.key, required this.astrologerId, required this.intro});

  final String astrologerId;
  final Map intro;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    return Loader<Map<String, dynamic>>(
      id: astrologerId,
      load: () => ref.read(apiProvider).read('/intro', auth: true),
      builder: (context, reply) {
        final left = reply['left'] as int? ?? 0;
        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            const SizedBox(height: 8),
            IntroLine(intro),
            Text(l.p17IntroLeft(digits(left, lang)), style: context.text.bodySmall),
            if (left > 0)
              FilledButton.tonal(
                onPressed: () => context.push('/consult/request/$astrologerId?type=chat&intro=true'),
                child: Text(l.p17StartIntro),
              ),
          ],
        );
      },
    );
  }
}
