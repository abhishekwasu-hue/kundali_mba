import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../api.dart';
import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../free/entry.dart';
import '../pages.dart';
import 'ayadi.dart';
import 'checks.dart';
import 'client.dart';
import 'common.dart';
import 'compass.dart';
import 'leave.dart';
import 'mandala.dart';
import 'muhurta.dart';
import 'plan.dart';
import 'plan_tab.dart';
import 'report.dart';
import 'unload.dart' if (dart.library.js_interop) 'unload_web.dart';

class PropertyScreen extends ConsumerWidget {
  const PropertyScreen({super.key, required this.id});

  final String id;

  @override
  Widget build(BuildContext context, WidgetRef ref) => VastuPage(
    title: context.l.vastu,
    builder: (context) => Loader<Json?>(
      id: id,
      load: () async {
        try {
          final reply = await ref.read(vastuApiProvider).property(id);
          return asJson(reply['property'] ?? reply);
        } on ApiException catch (e) {
          if (e.status == 404) return null;
          rethrow;
        }
      },
      builder: (context, property) => property == null
          ? Notice(
              icon: Icons.search_off_outlined,
              message: context.l.vastuPropertyGone,
              action: context.l.vastuAllProperties,
              onAction: () => context.go('/vastu'),
            )
          : _Tabs(id: id, property: property),
    ),
  );
}

class _Tabs extends ConsumerStatefulWidget {
  const _Tabs({required this.id, required this.property});

  final String id;
  final Json property;

  @override
  ConsumerState<_Tabs> createState() => _TabsState();
}

class _TabsState extends ConsumerState<_Tabs> with WidgetsBindingObserver {
  final _plans = <int, PlanController>{};
  int _floor = 0;
  late Json _property = widget.property;
  late final VastuLeave _leave;
  late final void Function() _stopWarning;

  @override
  void initState() {
    super.initState();
    _leave = ref.read(vastuLeaveProvider)..ask = _mayLeave;
    _stopWarning = warnOnUnload(() => _plans.values.any((p) => p.unsaved));
    WidgetsBinding.instance.addObserver(this);
  }

  /// Saves before the app goes to the background (where it may be ended), and again when it comes back.
  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    for (final p in _plans.values) {
      p.flush();
    }
  }

  /// Saves what it can; asks before anything would be lost.
  Future<bool> _mayLeave() async {
    for (final p in _plans.values) {
      p.closeDraft();
      await p.flush();
    }
    if (!mounted || !_plans.values.any((p) => p.unsaved)) return true;
    final l = context.l;
    if (!await confirm(context, l.vastuLeaveTitle, l.vastuLeaveAsk, l.vastuLeaveYes)) return false;
    for (final p in _plans.values) {
      p.discard();
    }
    return true;
  }

  Future<void> _editProperty() async {
    await context.push('/vastu/property/${widget.id}/edit');
    if (!mounted) return;
    try {
      final reply = await ref.read(vastuApiProvider).property(widget.id);
      if (mounted) setState(() => _property = asJson(reply['property'] ?? reply));
    } catch (_) {
      // the old name stays until the screen is opened again
    }
  }

  Future<void> _reload(PlanController plan) async {
    final l = context.l;
    if (!await confirm(context, l.vastuReload, l.vastuReloadAsk, l.vastuReload)) return;
    await plan.load();
  }

  /// What did not reach the server, for any floor, above every tab.
  Widget _unsavedBanner(BuildContext context, PlanController plan, String lang) {
    final l = context.l;
    final error = plan.error;
    final conflict = plan.state == SaveState.conflict;
    final refused = error is ApiException && error.status == 422 && error.code == 'somethingWrong';
    final part = switch (error is ApiException ? error.field : null) {
      'outline' => l.vastuToolOutline,
      'rooms' => l.vastuRoomList,
      'water' => l.vastuToolWater,
      'trees' => l.vastuToolTree,
      'entrance' => l.vastuDoor,
      'north_deg' => l.vastuToolNorth,
      'building_height' => l.vastuBuildingHeight,
      'entrance_obstruction_distance' => l.vastuObstructionDistance,
      _ => l.vastuPartOther,
    };
    final reason = conflict
        ? l.vastuConflictHelp
        : refused
        ? l.vastuNotAccepted(part)
        : context.message(error ?? l.vastuSaveFailed);
    return Semantics(
      liveRegion: true,
      child: Padding(
        padding: const EdgeInsets.fromLTRB(12, 4, 12, 4),
        child: Row(
          children: [
            Icon(conflict ? Icons.sync_problem_outlined : Icons.cloud_off_outlined, color: context.tokens.attention),
            const SizedBox(width: 8),
            Expanded(
              child: Text(
                l.vastuFloorNotSaved(_floorName(context, plan.floor, lang), reason),
                style: context.text.bodySmall,
              ),
            ),
            // a refused plan is not sent again as it is: it is saved when it has been changed
            if (conflict)
              FilledButton(onPressed: () => _reload(plan), child: Text(l.vastuReload))
            else if (!refused)
              TextButton(onPressed: plan.flush, child: Text(l.retry)),
          ],
        ),
      ),
    );
  }

  PlanController get _plan => _plans.putIfAbsent(_floor, () {
    final plan = PlanController(ref.read(vastuApiProvider), widget.id, _floor);
    plan.load();
    return plan;
  });

  @override
  void dispose() {
    if (_leave.ask == _mayLeave) _leave.ask = null;
    _stopWarning();
    WidgetsBinding.instance.removeObserver(this);
    for (final p in _plans.values) {
      p.dispose();
    }
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final report = ref.watch(flagProvider('vastu_report')), experts = ref.watch(flagProvider('vastu_experts'));
    final plan = _plan;
    final owner = _property['owner_profile_id'] as String?;
    final tabs = <(String, IconData, String, Widget)>[
      ('plan', Icons.architecture, l.vastuTabPlan, PlanTab(key: ValueKey('plan$_floor'), plan: plan)),
      ('compass', Icons.explore_outlined, l.vastuTabCompass, CompassTab(plan: plan)),
      ('mandala', Icons.grid_on, l.vastuTabMandala, MandalaTab(key: ValueKey('mandala$_floor'), plan: plan)),
      ('checks', Icons.checklist, l.vastuTabChecks, ChecksTab(plan: plan)),
      ('ayadi', Icons.straighten, l.vastuTabAyadi, AyadiTab(ownerProfileId: owner)),
      ('muhurta', Icons.event_available_outlined, l.muhurta, MuhurtaTab(propertyId: widget.id)),
      if (report || experts) ('report', Icons.description_outlined, l.vastuReport, ReportTab(plan: plan)),
    ];
    return DefaultTabController(
      key: ValueKey(tabs.length),
      length: tabs.length,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 12),
            child: Row(
              children: [
                Expanded(
                  child: Text(
                    '${_property['name']}',
                    style: context.text.titleMedium,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                  ),
                ),
                Flexible(
                  child: PopupMenuButton<int>(
                    key: const ValueKey('floor'),
                    tooltip: l.vastuFloor,
                    onSelected: (f) {
                      plan
                        ..closeDraft()
                        ..flush();
                      setState(() => _floor = f);
                    },
                    itemBuilder: (_) => [
                      for (var f = 0; f < 6; f++)
                        CheckedPopupMenuItem(value: f, checked: f == _floor, child: Text(_floorName(context, f, lang))),
                    ],
                    child: ConstrainedBox(
                      constraints: const BoxConstraints(minHeight: 48, minWidth: 48),
                      child: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          const Icon(Icons.layers_outlined, size: 20),
                          const SizedBox(width: 4),
                          Flexible(
                            child: Text(
                              _floorName(context, _floor, lang),
                              maxLines: 2,
                              overflow: TextOverflow.ellipsis,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                ),
                IconButton(
                  tooltip: l.vastuEditProperty,
                  onPressed: _editProperty,
                  icon: const Icon(Icons.edit_outlined),
                ),
              ],
            ),
          ),
          ListenableBuilder(
            listenable: Listenable.merge(_plans.values.toList()),
            // no more than a third of the screen, however many floors wait
            builder: (context, _) => ConstrainedBox(
              constraints: BoxConstraints(maxHeight: MediaQuery.sizeOf(context).height / 3),
              child: SingleChildScrollView(
                child: Column(
                  children: [
                    for (final p in _plans.values)
                      if (p.state == SaveState.conflict || (p.state == SaveState.failed && p.ready))
                        _unsavedBanner(context, p, lang),
                  ],
                ),
              ),
            ),
          ),
          _MoreAside(
            child: TabBar(
              // an outline left half drawn is closed before another tab reads the plan
              onTap: (i) {
                if (i != 0) plan.closeDraft();
              },
              isScrollable: true,
              tabAlignment: TabAlignment.start,
              tabs: [
                for (final t in tabs)
                  Tab(
                    key: ValueKey('tab_${t.$1}'),
                    child: Row(children: [Icon(t.$2, size: 18), const SizedBox(width: 6), Text(t.$3)]),
                  ),
              ],
            ),
          ),
          // swiping is off: a finger moving on the plan draws, it does not change the tab
          Expanded(
            child: TabBarView(physics: const NeverScrollableScrollPhysics(), children: [for (final t in tabs) t.$4]),
          ),
        ],
      ),
    );
  }

  String _floorName(BuildContext context, int f, String lang) =>
      f == 0 ? context.l.vastuGroundFloor : context.l.vastuFloorN(digits(f, lang));
}

/// A chevron over the edge of a row that scrolls sideways, on the side where more is out of sight.
class _MoreAside extends StatefulWidget {
  const _MoreAside({required this.child});

  final Widget child;

  @override
  State<_MoreAside> createState() => _MoreAsideState();
}

class _MoreAsideState extends State<_MoreAside> {
  bool _before = false, _after = false;

  bool _look(ScrollMetrics m) {
    final before = m.extentBefore > 1, after = m.extentAfter > 1;
    if (before != _before || after != _after) {
      // the first report comes while the row is being laid out
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (mounted) {
          setState(() {
            _before = before;
            _after = after;
          });
        }
      });
    }
    return false;
  }

  Widget _edge(IconData icon, AlignmentDirectional side) => Positioned.directional(
    textDirection: Directionality.of(context),
    start: side == AlignmentDirectional.centerStart ? 0 : null,
    end: side == AlignmentDirectional.centerEnd ? 0 : null,
    top: 0,
    bottom: 0,
    child: IgnorePointer(
      child: ColoredBox(
        color: Theme.of(context).colorScheme.surface.withValues(alpha: .85),
        child: Icon(icon, size: 20),
      ),
    ),
  );

  @override
  Widget build(BuildContext context) => Stack(
    children: [
      NotificationListener<ScrollMetricsNotification>(
        onNotification: (n) => _look(n.metrics),
        child: NotificationListener<ScrollUpdateNotification>(
          onNotification: (n) => _look(n.metrics),
          child: widget.child,
        ),
      ),
      if (_before) _edge(Icons.chevron_left, AlignmentDirectional.centerStart),
      if (_after) _edge(Icons.chevron_right, AlignmentDirectional.centerEnd),
    ],
  );
}
