import 'dart:math';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../api.dart';
import '../generated/strings.g.dart';
import '../l10n/gen/app_localizations.dart';
import '../screens/free/entry.dart';
import '../state.dart';
import '../theme.dart';

extension Ui on BuildContext {
  AppLocalizations get l => AppLocalizations.of(this);
  Tokens get tokens => Tokens.of(this);
  TextTheme get text => Theme.of(this).textTheme;
  bool get reduceMotion => MediaQuery.maybeDisableAnimationsOf(this) ?? false;
  String message(Object error) => lookup(l, error is ApiException ? error.code : 'somethingWrong');
}

/// Runs a server action: one at a time, and a failure is shown as a translated message.
mixin Busy<T extends StatefulWidget> on State<T> {
  bool busy = false;

  Future<bool> run(Future<void> Function() action, {String? done}) async {
    if (busy) return false;
    setState(() => busy = true);
    try {
      await action();
      if (mounted && done != null) toast(done);
      return true;
    } catch (error) {
      if (mounted) onFailure(error);
      return false;
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  void onFailure(Object error) => toast(context.message(error));

  void toast(String text) => ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(text)));
}

Future<bool> confirm(BuildContext context, String title, String message, String yes) async =>
    await showDialog<bool>(
      context: context,
      builder: (dialog) => AlertDialog(
        title: Text(title),
        content: Text(message),
        actions: [
          TextButton(onPressed: () => Navigator.pop(dialog, false), child: Text(context.l.cancel)),
          FilledButton(onPressed: () => Navigator.pop(dialog, true), child: Text(yes)),
        ],
      ),
    ) ??
    false;

/// Runs a save; when the server wants storage consent, asks for it and saves only on a yes.
/// False when the person said no.
Future<bool> withStorage(BuildContext context, Api api, Future<void> Function() save) async {
  try {
    await save();
  } on ApiException catch (e) {
    if (e.code != 'needConsent' || !context.mounted) rethrow;
    final l = context.l;
    if (!await confirm(context, l.con_storage, l.storageAsk, l.agree)) return false;
    await api.giveConsent('storage');
    await save();
  }
  return true;
}

/// Page frame: background gradient and stars, app bar with the language switcher, bottom or top navigation.
class Shell extends ConsumerWidget {
  const Shell({super.key, required this.child, this.tab, this.title, this.back});

  final Widget child;
  final int? tab;
  final String? title;

  /// Where Back leads when the screen was opened without one below it (`go`, a reload, a link).
  final String? back;

  /// The fifth place is the marketplace; it is there only while that module is on.
  static const _paths = ['/', '/kundlis', '/panchang', '/settings', '/nearby'];

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final wide = MediaQuery.sizeOf(context).width >= 800;
    final items = [
      (Icons.home_outlined, l.home),
      (Icons.auto_stories_outlined, l.myKundlis),
      (Icons.calendar_today_outlined, l.panchang),
      (Icons.settings_outlined, l.settings),
      if (ref.watch(flagProvider('area_marketplace'))) (Icons.near_me_outlined, l.p17NearbyTab),
    ];
    final switcher = PopupMenuButton<String>(
      tooltip: l.language,
      onSelected: (v) => ref.read(settingsProvider.notifier).change(lang: v),
      itemBuilder: (_) => [
        for (final e in languages.entries)
          CheckedPopupMenuItem(value: e.key, checked: e.key == lang, child: Text(e.value)),
      ],
      child: Container(
        constraints: const BoxConstraints(minHeight: 48),
        padding: const EdgeInsets.symmetric(horizontal: 12),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [const Icon(Icons.translate, size: 20), const SizedBox(width: 6), Text(languages[lang]!)],
        ),
      ),
    );
    final canPop = Navigator.canPop(context);
    void goBack() => canPop ? Navigator.pop(context) : context.go(back!);
    final page = DecoratedBox(
      decoration: BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: context.tokens.background,
        ),
      ),
      child: Stack(
        children: [
          if (Theme.of(context).brightness == Brightness.dark) const Positioned.fill(child: Stars()),
          Scaffold(
            appBar: AppBar(
              leading: back == null ? null : BackButton(onPressed: goBack),
              // a long title is made smaller on a narrow phone rather than cut off
              title: FittedBox(
                fit: BoxFit.scaleDown,
                alignment: AlignmentDirectional.centerStart,
                child: Text(title ?? l.appName, style: context.text.titleLarge),
              ),
              actions: [
                if (wide)
                  for (var i = 0; i < items.length; i++)
                    TextButton.icon(
                      onPressed: () => context.go(_paths[i]),
                      icon: Icon(items[i].$1),
                      label: Text(
                        items[i].$2,
                        style: i == tab ? const TextStyle(decoration: TextDecoration.underline) : null,
                      ),
                    ),
                switcher,
              ],
            ),
            bottomNavigationBar: wide || tab == null || tab! >= items.length
                ? null
                : _BottomBar(
                    selected: tab!,
                    onSelected: (i) => context.go(_paths[i]),
                    destinations: [for (final i in items) NavigationDestination(icon: Icon(i.$1), label: i.$2)],
                  ),
            body: SafeArea(child: child),
          ),
        ],
      ),
    );
    return back == null
        ? page
        : PopScope(
            canPop: canPop,
            onPopInvokedWithResult: (popped, _) {
              if (!popped) context.go(back!);
            },
            child: page,
          );
  }
}

/// Four labels share the width of a phone, so their text grows less than the page's and may take two lines,
/// broken only between words.
class _BottomBar extends StatelessWidget {
  const _BottomBar({required this.selected, required this.onSelected, required this.destinations});

  static const _maxScale = 1.15;

  final int selected;
  final ValueChanged<int> onSelected;
  final List<Widget> destinations;

  @override
  Widget build(BuildContext context) => MediaQuery.withClampedTextScaling(
    maxScaleFactor: _maxScale,
    child: NavigationBar(
      height: 96,
      labelTextStyle: WidgetStatePropertyAll(context.text.labelSmall!.copyWith(height: 1.3)),
      selectedIndex: selected,
      onDestinationSelected: onSelected,
      destinations: destinations,
    ),
  );
}

/// One of a few, as chips that move to the next line. Segments of equal width cut words on a narrow phone.
class Choices<T> extends StatelessWidget {
  const Choices({super.key, required this.options, required this.selected, required this.onSelected});

  final Map<T, String> options;
  final T selected;
  final ValueChanged<T> onSelected;

  @override
  Widget build(BuildContext context) => Wrap(
    alignment: WrapAlignment.center,
    spacing: 8,
    runSpacing: 8,
    children: [
      for (final e in options.entries)
        ChoiceChip(label: Text(e.value), selected: e.key == selected, onSelected: (_) => onSelected(e.key)),
    ],
  );
}

/// Centred column of at most 1100 px that scrolls.
class PageBody extends StatelessWidget {
  const PageBody({super.key, required this.children, this.maxWidth = 1100, this.controller});

  final List<Widget> children;
  final double maxWidth;
  final ScrollController? controller;

  @override
  Widget build(BuildContext context) => SingleChildScrollView(
    controller: controller,
    padding: const EdgeInsets.all(16),
    child: Center(
      child: ConstrainedBox(
        constraints: BoxConstraints(maxWidth: maxWidth),
        child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: children),
      ),
    ),
  );
}

class Panel extends StatelessWidget {
  const Panel({super.key, required this.child, this.title});

  final Widget child;
  final String? title;

  @override
  Widget build(BuildContext context) => Card(
    child: Padding(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          if (title != null) ...[
            Semantics(header: true, child: Text(title!, style: context.text.titleLarge)),
            const SizedBox(height: 8),
          ],
          child,
        ],
      ),
    ),
  );
}

/// Designed empty / error / offline state.
class Notice extends StatelessWidget {
  const Notice({super.key, required this.icon, required this.message, this.action, this.onAction});

  final IconData icon;
  final String message;
  final String? action;
  final VoidCallback? onAction;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.all(32),
    child: Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(icon, size: 56, color: context.tokens.primary),
        const SizedBox(height: 16),
        Text(message, textAlign: TextAlign.center),
        if (action != null) ...[const SizedBox(height: 16), FilledButton(onPressed: onAction, child: Text(action!))],
      ],
    ),
  );
}

/// Loading placeholder in the shape of the coming content.
class Skeleton extends StatelessWidget {
  const Skeleton({super.key, this.rows = 4});

  final int rows;

  @override
  Widget build(BuildContext context) => Semantics(
    label: context.l.appName,
    child: Column(
      children: [
        for (var i = 0; i < rows; i++)
          Container(
            height: 56,
            margin: const EdgeInsets.symmetric(vertical: 8),
            decoration: BoxDecoration(
              color: context.tokens.surface.withValues(alpha: 0.7),
              borderRadius: BorderRadius.circular(16),
            ),
          ),
      ],
    ),
  );
}

/// For the later paid phase: marks a section that is not in FREE_SECTIONS. Payments are not built.
class PremiumBadge extends StatelessWidget {
  const PremiumBadge({super.key});

  @override
  Widget build(BuildContext context) =>
      Chip(avatar: const Icon(Icons.star_outline, size: 18), label: Text(context.l.premium));
}

/// At most 60 slowly twinkling stars; still when the system asks for reduced motion.
class Stars extends StatefulWidget {
  const Stars({super.key});

  @override
  State<Stars> createState() => _StarsState();
}

class _StarsState extends State<Stars> with SingleTickerProviderStateMixin {
  late final AnimationController _clock = AnimationController(vsync: this, duration: const Duration(seconds: 8));

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    context.reduceMotion ? _clock.stop() : _clock.repeat();
  }

  @override
  void dispose() {
    _clock.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => IgnorePointer(
    child: RepaintBoundary(child: CustomPaint(painter: _StarPainter(_clock))),
  );
}

class _StarPainter extends CustomPainter {
  _StarPainter(this.clock) : super(repaint: clock);

  final Animation<double> clock;

  @override
  void paint(Canvas canvas, Size size) {
    final random = Random(7);
    for (var i = 0; i < 60; i++) {
      final at = Offset(random.nextDouble() * size.width, random.nextDouble() * size.height);
      final glow = 0.25 + 0.35 * (0.5 + 0.5 * sin(2 * pi * (clock.value + random.nextDouble())));
      canvas.drawCircle(at, 0.6 + random.nextDouble(), Paint()..color = Colors.white.withValues(alpha: glow));
    }
  }

  @override
  bool shouldRepaint(_StarPainter old) => false;
}

/// Turning mandala shown while the report is prepared.
class Mandala extends StatefulWidget {
  const Mandala({super.key, this.size = 140});

  final double size;

  @override
  State<Mandala> createState() => _MandalaState();
}

class _MandalaState extends State<Mandala> with SingleTickerProviderStateMixin {
  late final AnimationController _turn = AnimationController(vsync: this, duration: const Duration(seconds: 12));

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    context.reduceMotion ? _turn.stop() : _turn.repeat();
  }

  @override
  void dispose() {
    _turn.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => ExcludeSemantics(
    child: RotationTransition(
      turns: _turn,
      child: CustomPaint(size: Size.square(widget.size), painter: MandalaPainter(context.tokens.primary)),
    ),
  );
}

class MandalaPainter extends CustomPainter {
  MandalaPainter(this.color);

  final Color color;

  @override
  void paint(Canvas canvas, Size size) {
    final centre = size.center(Offset.zero);
    final r = size.shortestSide / 2;
    final line = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.5
      ..color = color;
    for (final f in [1.0, 0.72, 0.3]) {
      canvas.drawCircle(centre, r * f, line);
    }
    for (var i = 0; i < 12; i++) {
      final a = i * pi / 6;
      canvas.drawCircle(centre + Offset(cos(a), sin(a)) * r * 0.5, r * 0.22, line);
      canvas.drawCircle(centre + Offset(cos(a), sin(a)) * r * 0.86, r * 0.04, Paint()..color = color);
    }
  }

  @override
  bool shouldRepaint(MandalaPainter old) => old.color != color;
}
