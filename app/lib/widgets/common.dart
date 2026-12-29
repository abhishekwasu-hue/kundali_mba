import 'dart:math';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../api.dart';
import '../generated/strings.g.dart';
import '../l10n/gen/app_localizations.dart';
import '../names.dart';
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

/// Where Back leads from a screen that has nothing below it (a link, a reload, `go`).
String parentOf(String location) {
  for (final (pattern, parent) in _parents) {
    if (pattern.hasMatch(location)) return parent;
  }
  return '/';
}

final _parents = [
  for (final (pattern, parent) in const [
    (r'^/reports/document/', '/reports/library'),
    (r'^/reports/', '/reports'),
    (r'^/invoices/', '/invoices'),
    (r'^/bookings/', '/bookings'),
    (r'^/nearby/', '/nearby'),
    (r'^/rites/', '/rites'),
    (r'^/family/calendar', '/family/board'),
    (r'^/help/tickets/', '/help/tickets'),
    (r'^/help/', '/help'),
    (r'^/learn/', '/learn'),
    (r'^/panchang/', '/panchang'),
    (r'^/matching/', '/matching'),
    (r'^/upload/', '/upload'),
    (r'^/profiles/', '/profiles'),
    (r'^/consult/session/', '/consult/history'),
    (r'^/consult/', '/consult'),
    (r'^/astrologer/', '/astrologer'),
    (r'^/updates/invite/', '/'),
    (r'^/updates/', '/updates'),
    (r'^/vastu/', '/vastu'),
  ])
    (RegExp(pattern), parent),
];

/// The address of the screen around [context]; null where there is no router (a widget on its own).
String? locationOf(BuildContext context) {
  if (GoRouter.maybeOf(context) == null) return null;
  try {
    return GoRouterState.of(context).uri.path;
  } on GoError {
    return null;
  }
}

/// Page frame: background gradient and stars, app bar with the language switcher, bottom or top navigation.
class Shell extends ConsumerWidget {
  const Shell({super.key, required this.child, this.tab, this.title, this.back, this.handlesBack = true});

  final Widget child;
  final int? tab;
  final String? title;

  /// Where Back leads when the screen was opened without one below it (`go`, a reload, a link). Without it, a screen
  /// that is not one of the tabs leads to its [parentOf].
  final String? back;

  /// False when the screen has a [PopScope] of its own, which then decides what Back does.
  final bool handlesBack;

  /// The widest a page and the app bar above it grow on a desktop.
  static const maxWidth = 1100.0;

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
    final location = locationOf(context);
    final below = ModalRoute.of(context)?.canPop ?? Navigator.canPop(context);
    final fallback = back ?? (tab == null && location != null && location != '/' ? parentOf(location) : null);
    Future<void> goBack() async {
      if (!await Navigator.maybePop(context) && fallback != null && context.mounted) context.go(fallback);
    }

    final width = MediaQuery.sizeOf(context).width;
    final scheme = Theme.of(context).colorScheme;
    Widget navButton(int i) {
      final style = i == tab
          ? TextButton.styleFrom(backgroundColor: scheme.primaryContainer, foregroundColor: scheme.onPrimaryContainer)
          : null;
      void open() => context.go(_paths[i]);
      final label = Text(items[i].$2);
      return Semantics(
        selected: i == tab,
        // the icons go first when the bar is short of room
        child: width < 1000
            ? TextButton(onPressed: open, style: style, child: label)
            : TextButton.icon(onPressed: open, style: style, icon: Icon(items[i].$1), label: label),
      );
    }

    const barHeight = 64.0;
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
            appBar: PreferredSize(
              preferredSize: const Size.fromHeight(barHeight),
              child: Padding(
                // in line with the page below, not at the edges of a wide window
                padding: EdgeInsets.symmetric(horizontal: max(0, (width - maxWidth) / 2)),
                child: AppBar(
                  toolbarHeight: barHeight,
                  automaticallyImplyLeading: false,
                  leading: below || fallback != null ? BackButton(onPressed: goBack) : null,
                  // a long title takes a second line rather than shrinking until it cannot be read
                  title: Text(
                    title ?? l.appName,
                    key: const ValueKey('appTitle'),
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: context.text.titleLarge!.copyWith(fontSize: 19, height: 1.25),
                  ),
                  actions: [
                    if (wide)
                      for (var i = 0; i < items.length; i++) navButton(i),
                    switcher,
                  ],
                ),
              ),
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
    // always there, so that the page keeps its state when what lies below it changes
    final intercept = handlesBack && !below && fallback != null;
    return PopScope(
      canPop: !intercept,
      onPopInvokedWithResult: (popped, _) {
        if (!popped && intercept) context.go(fallback);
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
      labelTextStyle: WidgetStatePropertyAll(
        context.text.labelSmall!.copyWith(
          height: 1.3,
          // five labels on a very narrow phone: smaller, so that no word is broken
          fontSize: MediaQuery.sizeOf(context).width < 360 ? 11 : null,
        ),
      ),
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
  const PageBody({super.key, required this.children, this.maxWidth = Shell.maxWidth, this.controller});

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

/// A titled card that opens and closes: the parts of a long page. It stays as it was left while the page lives.
class Fold extends StatelessWidget {
  const Fold({super.key, required this.title, required this.child, this.initiallyExpanded = false});

  final String title;
  final Widget child;
  final bool initiallyExpanded;

  @override
  Widget build(BuildContext context) => Card(
    clipBehavior: Clip.antiAlias,
    child: ExpansionTile(
      key: PageStorageKey('fold-$title'),
      shape: const Border(),
      collapsedShape: const Border(),
      initiallyExpanded: initiallyExpanded,
      title: Text(title, style: context.text.titleMedium),
      childrenPadding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
      expandedCrossAxisAlignment: CrossAxisAlignment.stretch,
      children: [child],
    ),
  );
}

/// Brings the field under [key] to the middle of the screen: the first one that stopped a save.
void showProblem(GlobalKey key) => WidgetsBinding.instance.addPostFrameCallback((_) {
  final target = key.currentContext;
  if (target == null || !target.mounted) return;
  Scrollable.ensureVisible(
    target,
    alignment: .2,
    duration: target.reduceMotion ? Duration.zero : const Duration(milliseconds: 300),
  );
});

/// Designed empty / error / offline state.
class Notice extends StatelessWidget {
  const Notice({super.key, required this.icon, required this.message, this.action, this.onAction});

  final IconData icon;
  final String message;
  final String? action;
  final VoidCallback? onAction;

  @override
  // across the whole width, also where it is the only thing on the page
  Widget build(BuildContext context) => Align(alignment: Alignment.topCenter, heightFactor: 1, child: _body(context));

  Widget _body(BuildContext context) => Padding(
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

/// Scrolls [child] into view when it appears: a price and its Pay button that are added below what was just tapped.
/// Give it a key for its content, so that new content is shown again.
class Reveal extends StatefulWidget {
  const Reveal({super.key, required this.child});

  final Widget child;

  @override
  State<Reveal> createState() => _RevealState();
}

class _RevealState extends State<Reveal> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted) return;
      // the end of the child (the button) comes on screen; nothing moves when it is there already
      Scrollable.ensureVisible(
        context,
        duration: context.reduceMotion ? Duration.zero : const Duration(milliseconds: 300),
        curve: Curves.easeOut,
        alignmentPolicy: ScrollPositionAlignmentPolicy.keepVisibleAtEnd,
      );
    });
  }

  @override
  Widget build(BuildContext context) => widget.child;
}

/// Loading placeholder in the shape of the coming content.
class Skeleton extends StatelessWidget {
  const Skeleton({super.key, this.rows = 4});

  final int rows;

  @override
  Widget build(BuildContext context) => Semantics(
    label: context.l.loading,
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

/// A row that scrolls sideways (tabs), with a chevron beside it on the side where more is out of sight. The chevrons
/// have places of their own, so that they cover no label.
class MoreAside extends StatefulWidget {
  const MoreAside({super.key, required this.child});

  final Widget child;

  @override
  State<MoreAside> createState() => _MoreAsideState();
}

class _MoreAsideState extends State<MoreAside> {
  static const _place = 24.0;
  bool _scrolls = false, _before = false, _after = false;

  bool _look(ScrollMetrics m) {
    // judged by the width without the chevrons, or their places alone could keep them there
    final scrolls = m.extentBefore + m.extentAfter - (_scrolls ? 2 * _place : 0) > 1;
    final before = m.extentBefore > 1, after = m.extentAfter > 1;
    if (scrolls != _scrolls || before != _before || after != _after) {
      // the first report comes while the row is being laid out
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (mounted) {
          setState(() {
            _scrolls = scrolls;
            _before = before;
            _after = after;
          });
        }
      });
    }
    return false;
  }

  Widget _edge(IconData icon, bool shown) =>
      SizedBox(width: _scrolls ? _place : 0, child: _scrolls && shown ? Icon(icon, size: 20) : null);

  @override
  Widget build(BuildContext context) => Row(
    children: [
      _edge(Icons.chevron_left, _before),
      Expanded(
        child: NotificationListener<ScrollMetricsNotification>(
          onNotification: (n) => _look(n.metrics),
          child: NotificationListener<ScrollUpdateNotification>(
            onNotification: (n) => _look(n.metrics),
            child: widget.child,
          ),
        ),
      ),
      _edge(Icons.chevron_right, _after),
    ],
  );
}

/// `buildCounter` of a text field: the length typed and the most allowed, in the reader's digits.
Widget? localCounter(
  BuildContext context, {
  required int currentLength,
  required bool isFocused,
  required int? maxLength,
}) => maxLength == null
    ? null
    : Text(
        digits('$currentLength/$maxLength', Localizations.localeOf(context).languageCode),
        style: Theme.of(context).textTheme.bodySmall,
      );
