import 'dart:math';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../state.dart';
import '../widgets/banners.dart';
import '../widgets/common.dart';
import 'consult/common.dart';
import 'free/entry.dart';
import 'money/common.dart';
import 'partners/links.dart';
import 'pages.dart';

class HomeScreen extends ConsumerWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final wide = MediaQuery.sizeOf(context).width >= 800;
    final art = ExcludeSemantics(
      child: SizedBox.square(
        // on a short phone the art gives way to what can be done
        dimension: wide ? 300 : max(120, min(200, MediaQuery.sizeOf(context).height * .22)),
        child: DecoratedBox(
          decoration: BoxDecoration(
            shape: BoxShape.circle,
            boxShadow: [BoxShadow(color: context.tokens.primary.withValues(alpha: .28), blurRadius: 70)],
          ),
          child: CustomPaint(painter: _LagnaArt(context.tokens.primary)),
        ),
      ),
    );
    final words = Column(
      crossAxisAlignment: wide ? CrossAxisAlignment.start : CrossAxisAlignment.center,
      children: [
        Semantics(
          header: true,
          child: Text(
            l.promise,
            style: context.text.headlineMedium,
            textAlign: wide ? TextAlign.start : TextAlign.center,
          ),
        ),
        const SizedBox(height: 24),
        FilledButton.icon(
          onPressed: () => context.go('/new'),
          icon: const Icon(Icons.auto_awesome),
          label: Text(l.createKundli),
        ),
        const SizedBox(height: 8),
        TextButton(onPressed: () => context.go('/kundlis'), child: Text(l.myKundlis)),
      ],
    );
    return Shell(
      tab: 0,
      child: PageBody(
        children: [
          const SizedBox(height: 16),
          if (wide)
            Row(
              children: [
                Expanded(child: words),
                const SizedBox(width: 48),
                art,
              ],
            )
          else ...[
            Center(child: art),
            const SizedBox(height: 24),
            words,
          ],
          const SizedBox(height: 32),
          if (ref.watch(flagProvider('banners'))) const Banners(),
          if (ref.watch(flagProvider('panchang'))) const PanchangCard(),
          const FreeTools(),
          ServiceLinks(title: l.homeFamily),
          if (ref.watch(flagProvider('paid_reports')) ||
              ref.watch(flagProvider('subscriptions')) ||
              consultOpen(ref) ||
              ['store', 'puja', 'live_sessions'].any((f) => ref.watch(flagProvider(f))))
            MoneyLinks(title: l.homeBuy),
          const SizedBox(height: 8),
          Text(l.disclaimer, style: context.text.bodySmall, textAlign: TextAlign.center),
          if (ref.watch(settingsProvider).largerText) const SizedBox(height: 24),
        ],
      ),
    );
  }
}

class _LagnaArt extends CustomPainter {
  _LagnaArt(this.color);

  final Color color;

  @override
  void paint(Canvas canvas, Size size) {
    MandalaPainter(color.withValues(alpha: .45)).paint(canvas, size);
    final r = size.shortestSide * .34;
    final c = size.center(Offset.zero);
    final box = Rect.fromCircle(center: c, radius: r);
    final line = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2.5
      ..color = color;
    canvas.drawRect(box, line);
    canvas.drawLine(box.topLeft, box.bottomRight, line);
    canvas.drawLine(box.topRight, box.bottomLeft, line);
    canvas.drawPath(
      Path()
        ..moveTo(box.center.dx, box.top)
        ..lineTo(box.right, box.center.dy)
        ..lineTo(box.center.dx, box.bottom)
        ..lineTo(box.left, box.center.dy)
        ..close(),
      line,
    );
  }

  @override
  bool shouldRepaint(_LagnaArt old) => old.color != color;
}
