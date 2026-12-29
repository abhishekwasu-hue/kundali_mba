import 'dart:math';
import 'dart:typed_data';

import 'package:file_selector/file_selector.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import 'canvas.dart';
import 'client.dart';
import 'common.dart';
import 'plan.dart';

const maxPlanFile = 5 * 1024 * 1024;

/// The content type of a png, jpg or pdf by its first bytes, or null.
String? planFileType(Uint8List b) {
  bool starts(List<int> sig) =>
      b.length >= sig.length && [for (var i = 0; i < sig.length; i++) b[i] == sig[i]].every((x) => x);
  if (starts(const [0x89, 0x50, 0x4e, 0x47])) return 'image/png';
  if (starts(const [0xff, 0xd8, 0xff])) return 'image/jpeg';
  if (starts(const [0x25, 0x50, 0x44, 0x46])) return 'application/pdf';
  return null;
}

final pickPlanFileProvider = Provider<Future<Uint8List?> Function()>(
  (ref) => () async {
    final file = await openFile(
      acceptedTypeGroups: const [
        XTypeGroup(
          label: 'plan',
          extensions: ['png', 'jpg', 'jpeg', 'pdf'],
          mimeTypes: ['image/png', 'image/jpeg', 'application/pdf'],
        ),
      ],
    );
    return file == null ? null : await file.readAsBytes();
  },
);

/// Below this width the tools are a grid and the less used actions are behind "More".
const _narrow = 600.0;

class PlanTab extends ConsumerStatefulWidget {
  const PlanTab({super.key, required this.plan});

  final PlanController plan;

  @override
  ConsumerState<PlanTab> createState() => _PlanTabState();
}

class _PlanTabState extends ConsumerState<PlanTab> with Busy, AutomaticKeepAliveClientMixin {
  final _canvas = GlobalKey<PlanCanvasState>();
  PlanTool _tool = PlanTool.select;
  String _room = 'kitchen', _species = 'peepal';
  bool _snap = true;
  Picked? _picked;
  Uint8List? _image;
  bool _pdf = false;
  late double _imageWidth;

  PlanController get plan => widget.plan;
  String get _widthKey => 'vastuBackdrop_${plan.propertyId}_${plan.floor}';

  @override
  bool get wantKeepAlive => true;

  @override
  void initState() {
    super.initState();
    _imageWidth = ref.read(prefsProvider).getDouble(_widthKey) ?? 40;
    _loadImage();
  }

  Future<void> _loadImage() async {
    try {
      final bytes = await ref.read(vastuApiProvider).image(plan.propertyId, plan.floor);
      if (!mounted || bytes == null) return;
      final type = planFileType(bytes);
      setState(() {
        _pdf = type == 'application/pdf';
        _image = _pdf ? null : bytes;
      });
    } catch (_) {
      // drawing works without the picture
    }
  }

  Future<void> _upload() async {
    final l = context.l;
    final bytes = await ref.read(pickPlanFileProvider)();
    if (bytes == null || !mounted) return;
    final type = planFileType(bytes);
    if (type == null || bytes.length > maxPlanFile) return toast(l.vastuBadFile);
    await run(() async {
      final api = ref.read(vastuApiProvider);
      final kept = await withStorage(
        context,
        ref.read(apiProvider),
        () => api.uploadImage(plan.propertyId, plan.floor, bytes, type),
      );
      if (!kept || !mounted) return;
      setState(() {
        _pdf = type == 'application/pdf';
        _image = _pdf ? null : bytes;
      });
    }, done: l.saved);
  }

  Future<void> _removeImage() async {
    final l = context.l;
    if (!await confirm(context, l.vastuRemoveImage, l.deleteItemAsk, l.remove)) return;
    if (await run(() => ref.read(vastuApiProvider).deleteImage(plan.propertyId, plan.floor))) {
      setState(() {
        _image = null;
        _pdf = false;
      });
    }
  }

  /// The picture's width is kept in feet and shown in the plan's unit.
  void _resizeImage(double factor) {
    setState(() => _imageWidth = (_imageWidth * factor).clamp(5, 1000));
    ref.read(prefsProvider).setDouble(_widthKey, _imageWidth);
  }

  void _deletePicked() {
    final picked = _picked;
    if (picked == null) return;
    plan.edit((d) {
      switch (picked.kind) {
        case 'door':
          d['entrance'] = null;
        case 'room':
          (d['rooms'] as List).removeAt(picked.index);
        case 'tree':
          (d['trees'] as List).removeAt(picked.index);
        case 'water':
          (d['water'] as List).removeAt(picked.index);
      }
    });
    setState(() => _picked = null);
  }

  /// Leaving the outline tool saves what can be saved.
  void _choose(PlanTool tool) {
    if (_tool == PlanTool.outline && tool != _tool) {
      if (plan.closeDraft()) {
        toast(context.l.vastuOutlineSaved);
      } else if (plan.draft.length >= 3) {
        toast(context.l.vastuOutlineCrosses);
      }
    }
    setState(() => _tool = tool);
  }

  /// A plain rectangle from two measured sides: the quickest start.
  Future<void> _rectangle() async {
    final metres = plan.data['units'] == 'm';
    final size = await showDialog<(double, double)>(
      context: context,
      builder: (_) => _SizeDialog(metres: metres),
    );
    if (size == null) return;
    final (w, d) = size;
    plan.draft = const [];
    plan.edit(
      (data) => data['outline'] = [
        [0, 0],
        [w, 0],
        [w, d],
        [0, d],
      ],
    );
    WidgetsBinding.instance.addPostFrameCallback(
      (_) => _canvas.currentState?.setState(() => _canvas.currentState!.fit()),
    );
  }

  void _sheet(Widget Function() child) => showModalBottomSheet<void>(
    context: context,
    isScrollControlled: true,
    showDragHandle: true,
    useSafeArea: true,
    // built anew on every change, so that the lists and choices inside are never stale
    builder: (_) => ListenableBuilder(listenable: plan, builder: (_, _) => child()),
  );

  @override
  Widget build(BuildContext context) {
    super.build(context);
    final l = context.l;
    return ListenableBuilder(
      listenable: plan,
      builder: (context, _) {
        if (plan.state == SaveState.loading) {
          _picked = null;
          return const SingleChildScrollView(child: Skeleton(rows: 4));
        }
        if (!plan.ready) {
          return Notice(
            icon: Icons.cloud_off_outlined,
            message: context.message(plan.error!),
            action: l.retry,
            onAction: plan.load,
          );
        }
        final picked = _picked != null && _exists(_picked!) ? _picked : null;
        final tools = {
          PlanTool.select: (Icons.pan_tool_alt_outlined, l.vastuToolSelect),
          PlanTool.outline: (Icons.polyline_outlined, l.vastuToolOutline),
          PlanTool.room: (Icons.crop_square, l.vastuToolRoom),
          PlanTool.door: (Icons.door_front_door_outlined, l.vastuDoor),
          PlanTool.water: (Icons.water_drop_outlined, l.vastuToolWater),
          PlanTool.tree: (Icons.park_outlined, l.vastuToolTree),
          PlanTool.north: (Icons.navigation_outlined, l.vastuToolNorth),
        };
        Widget toolStrip() => _Strip(
          children: [
            for (final e in tools.entries)
              ChoiceChip(
                key: ValueKey('tool_${e.key.name}'),
                avatar: Icon(e.value.$1, size: 18),
                label: Text(e.value.$2),
                selected: _tool == e.key,
                showCheckmark: false, // it would lie over the picture of the tool
                onSelected: (_) => _choose(e.key),
              ),
          ],
        );
        // on a phone every tool is on the screen at once, as a grid of picture and name
        Widget toolGrid(double width) {
          final each = (width - 16 - 3 * 4) / 4;
          return Padding(
            padding: const EdgeInsets.fromLTRB(8, 4, 8, 4),
            child: Wrap(
              spacing: 4,
              runSpacing: 4,
              children: [
                for (final e in tools.entries)
                  SizedBox(
                    width: each,
                    child: _ToolButton(
                      key: ValueKey('tool_${e.key.name}'),
                      icon: e.value.$1,
                      label: e.value.$2,
                      selected: _tool == e.key,
                      onTap: () => _choose(e.key),
                    ),
                  ),
                SizedBox(
                  width: each,
                  child: _ToolButton(
                    key: const ValueKey('vastuMore'),
                    icon: Icons.more_horiz,
                    label: context.l.vastuMore,
                    selected: false,
                    onTap: _more,
                  ),
                ),
              ],
            ),
          );
        }

        Widget column(double width) => Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            if (width < _narrow)
              toolGrid(width)
            else
              Padding(padding: const EdgeInsets.only(top: 8), child: toolStrip()),
            // one fixed height for every tool, so that the drawing below does not move
            SizedBox(
              height: 56 * max(1.0, MediaQuery.textScalerOf(context).scale(14) / 14),
              child: _Strip(
                children: [
                  // first, so that they are on the screen of a narrow phone
                  if (_tool == PlanTool.outline) ...[
                    if (plan.draft.length >= 3)
                      FilledButton(
                        onPressed: () {
                          if (!plan.closeDraft()) toast(l.vastuOutlineCrosses);
                        },
                        child: Text(l.vastuFinishOutline),
                      ),
                    if (plan.draft.isNotEmpty)
                      IconButton(
                        tooltip: l.cancel,
                        onPressed: () => plan.setDraft(const []),
                        icon: const Icon(Icons.close),
                      ),
                    OutlinedButton(onPressed: _rectangle, child: Text(l.vastuRectangle)),
                  ],
                  if (picked != null)
                    OutlinedButton.icon(
                      onPressed: _deletePicked,
                      icon: const Icon(Icons.delete_outline),
                      label: Text(l.remove),
                    ),
                  if (_tool == PlanTool.room || picked?.kind == 'room')
                    DropdownButton<String>(
                      key: const ValueKey('roomType'),
                      value: picked?.kind == 'room' ? '${(plan.rooms[picked!.index] as Map)['type']}' : _room,
                      itemHeight: null,
                      items: [
                        for (final r in {
                          ...roomTypes,
                          if (picked?.kind == 'room') '${(plan.rooms[picked!.index] as Map)['type']}',
                        })
                          DropdownMenuItem(value: r, child: Text(vk(context, 'vastuRoom', r))),
                      ],
                      onChanged: (v) {
                        if (v == null) return;
                        if (picked?.kind == 'room') {
                          plan.edit((d) => ((d['rooms'] as List)[picked!.index] as Map)['type'] = v);
                        }
                        setState(() => _room = v);
                      },
                    ),
                  if (_tool == PlanTool.tree)
                    DropdownButton<String>(
                      value: _species,
                      itemHeight: null,
                      items: [
                        for (final s in treeSpecies)
                          DropdownMenuItem(value: s, child: Text(vk(context, 'vastuTree', s))),
                      ],
                      onChanged: (v) => setState(() => _species = v ?? _species),
                    ),
                  _SaveStatus(plan),
                ],
              ),
            ),
            Padding(
              padding: const EdgeInsets.fromLTRB(12, 0, 12, 4),
              // always two lines high, for the same reason
              child: Stack(
                children: [
                  ExcludeSemantics(
                    child: Opacity(opacity: 0, child: Text(' \n ', style: context.text.bodySmall)),
                  ),
                  Text(_hint(context), style: context.text.bodySmall, maxLines: 2, overflow: TextOverflow.ellipsis),
                ],
              ),
            ),
            Expanded(
              child: Stack(
                children: [
                  Positioned.fill(
                    child: PlanCanvas(
                      key: _canvas,
                      plan: plan,
                      tool: _tool,
                      roomType: _room,
                      species: _species,
                      snap: _snap,
                      draft: plan.draft,
                      picked: picked,
                      onPicked: (p) => setState(() => _picked = p),
                      onDraft: plan.setDraft,
                      onRefused: toast,
                      backdrop: _image,
                      backdropWidth: _imageWidth * (plan.data['units'] == 'm' ? feetInMetres : 1),
                    ),
                  ),
                  if (width < _narrow) _floatingBar(context),
                ],
              ),
            ),
            if (width >= _narrow) _Strip(children: _allActions(context)),
          ],
        );
        // with a keyboard or a warning above there may be too little room for the rows and a drawing: then it scrolls
        final scale = max(1.0, MediaQuery.textScalerOf(context).scale(14) / 14);
        return LayoutBuilder(
          builder: (context, box) => SingleChildScrollView(
            physics: const ClampingScrollPhysics(),
            child: SizedBox(
              // the grid of tools is taller than the single row of a wide screen
              height: max(box.maxHeight, (box.maxWidth < _narrow ? 360.0 : 380.0) * scale),
              child: column(box.maxWidth),
            ),
          ),
        );
      },
    );
  }

  List<Widget> _historyAndView(BuildContext context) {
    final l = context.l;
    return [
      IconButton(
        key: const ValueKey('undo'),
        tooltip: l.vastuUndo,
        onPressed: plan.canUndo ? () => _history(plan.undo) : null,
        icon: const Icon(Icons.undo),
      ),
      IconButton(
        key: const ValueKey('redo'),
        tooltip: l.vastuRedo,
        onPressed: plan.canRedo ? () => _history(plan.redo) : null,
        icon: const Icon(Icons.redo),
      ),
      IconButton(
        tooltip: l.vastuZoomIn,
        onPressed: () => _canvas.currentState?.zoom(1.25),
        icon: const Icon(Icons.zoom_in),
      ),
      IconButton(
        tooltip: l.vastuZoomOut,
        onPressed: () => _canvas.currentState?.zoom(.8),
        icon: const Icon(Icons.zoom_out),
      ),
      IconButton(
        tooltip: l.vastuFit,
        onPressed: () => _canvas.currentState?.setState(() => _canvas.currentState!.fit()),
        icon: const Icon(Icons.fit_screen_outlined),
      ),
    ];
  }

  void _openDetails() => _sheet(() => _Details(plan: plan));

  void _openRooms() => _sheet(() => _Rooms(plan: plan, onRemoved: () => setState(() => _picked = null)));

  List<Widget> _allActions(BuildContext context) {
    final l = context.l;
    return [
      ..._historyAndView(context),
      FilterChip(label: Text(l.vastuSnap), selected: _snap, onSelected: (v) => setState(() => _snap = v)),
      OutlinedButton.icon(
        key: const ValueKey('siteDetails'),
        onPressed: _openDetails,
        icon: const Icon(Icons.tune),
        label: Text(l.vastuDetails),
      ),
      OutlinedButton.icon(onPressed: _openRooms, icon: const Icon(Icons.list), label: Text(l.vastuRoomList)),
      OutlinedButton.icon(
        key: const ValueKey('upload'),
        onPressed: busy ? null : _upload,
        icon: const Icon(Icons.upload_file),
        label: Text(l.vastuUpload),
      ),
      if (_image != null) ...[
        IconButton(
          tooltip: l.vastuImageSmaller,
          onPressed: () => _resizeImage(.9),
          icon: const Icon(Icons.photo_size_select_small),
        ),
        IconButton(
          tooltip: l.vastuImageLarger,
          onPressed: () => _resizeImage(1.1),
          icon: const Icon(Icons.photo_size_select_large),
        ),
      ],
      if (_image != null || _pdf) TextButton(onPressed: _removeImage, child: Text(l.vastuRemoveImage)),
      if (_pdf) Text(l.vastuPdfStored, style: context.text.bodySmall),
    ];
  }

  /// Undo and zoom float over the lower edge of the drawing, which keeps the height for itself on a phone.
  Widget _floatingBar(BuildContext context) => Positioned(
    left: 0,
    right: 0,
    bottom: 4,
    child: Center(
      child: Material(
        elevation: 3,
        borderRadius: BorderRadius.circular(24),
        color: Theme.of(context).colorScheme.surfaceContainerHigh,
        child: Row(mainAxisSize: MainAxisSize.min, children: _historyAndView(context)),
      ),
    ),
  );

  Future<void> _more() async {
    await showModalBottomSheet<void>(
      context: context,
      showDragHandle: true,
      isScrollControlled: true,
      useSafeArea: true,
      builder: (sheet) {
        final l = context.l;
        Widget item(IconData icon, String title, VoidCallback? run, {String? key}) => ListTile(
          key: key == null ? null : ValueKey(key),
          leading: Icon(icon),
          title: Text(title),
          enabled: run != null,
          onTap: () {
            Navigator.pop(sheet);
            run!();
          },
        );
        return SafeArea(
          child: SingleChildScrollView(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                StatefulBuilder(
                  builder: (context, redraw) => SwitchListTile(
                    secondary: const Icon(Icons.grid_4x4),
                    title: Text(l.vastuSnap),
                    value: _snap,
                    onChanged: (v) {
                      setState(() => _snap = v);
                      redraw(() {});
                    },
                  ),
                ),
                item(Icons.tune, l.vastuDetails, _openDetails, key: 'siteDetails'),
                item(Icons.list, l.vastuRoomList, _openRooms),
                item(Icons.upload_file, l.vastuUpload, busy ? null : _upload, key: 'upload'),
                if (_image != null) ...[
                  item(Icons.photo_size_select_small, l.vastuImageSmaller, () => _resizeImage(.9)),
                  item(Icons.photo_size_select_large, l.vastuImageLarger, () => _resizeImage(1.1)),
                ],
                if (_image != null || _pdf) item(Icons.delete_outline, l.vastuRemoveImage, _removeImage),
                if (_pdf)
                  Padding(
                    padding: const EdgeInsets.all(16),
                    child: Text(l.vastuPdfStored, style: context.text.bodySmall),
                  ),
              ],
            ),
          ),
        );
      },
    );
  }

  /// Undo and redo may remove or reorder what was selected.
  void _history(void Function() step) {
    step();
    setState(() => _picked = null);
  }

  bool _exists(Picked p) => switch (p.kind) {
    'room' => p.index < plan.rooms.length,
    'tree' => p.index < plan.trees.length,
    'water' => p.index < plan.water.length,
    _ => plan.entrance != null,
  };

  String _hint(BuildContext context) {
    final l = context.l;
    return switch (_tool) {
      PlanTool.select => l.vastuHintSelect,
      PlanTool.outline => l.vastuHintOutline,
      PlanTool.room => l.vastuHintRoom,
      PlanTool.north => l.vastuHintNorth(digits(plan.north.round(), ref.read(settingsProvider).lang)),
      _ => l.vastuHintPoint,
    };
  }
}

/// One row of controls that scrolls sideways, so that the drawing keeps its height. The bar below shows that more
/// is out of sight.
class _Strip extends StatefulWidget {
  const _Strip({required this.children});

  final List<Widget> children;

  @override
  State<_Strip> createState() => _StripState();
}

class _StripState extends State<_Strip> {
  final _scroll = ScrollController();

  @override
  void dispose() {
    _scroll.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Scrollbar(
    controller: _scroll,
    thumbVisibility: true,
    child: SingleChildScrollView(
      controller: _scroll,
      scrollDirection: Axis.horizontal,
      padding: const EdgeInsets.fromLTRB(8, 0, 8, 6),
      child: Row(
        children: [
          for (final c in widget.children) Padding(padding: const EdgeInsets.symmetric(horizontal: 4), child: c),
        ],
      ),
    ),
  );
}

class _ToolButton extends StatelessWidget {
  const _ToolButton({super.key, required this.icon, required this.label, required this.selected, required this.onTap});

  final IconData icon;
  final String label;
  final bool selected;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final colour = selected ? scheme.onPrimaryContainer : scheme.onSurface;
    return Semantics(
      button: true,
      selected: selected,
      child: Material(
        color: selected ? scheme.primaryContainer : scheme.surface.withValues(alpha: .6),
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(12),
          side: BorderSide(color: selected ? scheme.primary : scheme.outlineVariant, width: selected ? 2 : 1),
        ),
        child: InkWell(
          onTap: onTap,
          borderRadius: BorderRadius.circular(12),
          child: ConstrainedBox(
            constraints: const BoxConstraints(minHeight: 52),
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 2, vertical: 4),
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Icon(icon, size: 20, color: colour),
                  Text(
                    label,
                    textAlign: TextAlign.center,
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: context.text.labelSmall!.copyWith(color: colour, height: 1.2),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

class _SaveStatus extends StatelessWidget {
  const _SaveStatus(this.plan);

  final PlanController plan;

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final (icon, text) = switch (plan.state) {
      // a half-drawn outline is not saved yet, whatever the rest is
      SaveState.saved when plan.draft.isNotEmpty => (Icons.edit_outlined, l.vastuUnsaved),
      SaveState.saved => (Icons.cloud_done_outlined, l.saved),
      SaveState.saving || SaveState.loading => (Icons.cloud_sync_outlined, l.vastuSaving),
      SaveState.dirty => (Icons.edit_outlined, l.vastuUnsaved),
      SaveState.failed => (Icons.cloud_off_outlined, l.vastuSaveFailed),
      SaveState.conflict => (Icons.sync_problem_outlined, l.vastuConflict),
    };
    return Semantics(
      liveRegion: true,
      child: Row(
        children: [
          Icon(icon, size: 18),
          const SizedBox(width: 4),
          Text(text, style: context.text.bodySmall),
        ],
      ),
    );
  }
}

class _SizeDialog extends StatefulWidget {
  const _SizeDialog({required this.metres});

  final bool metres;

  @override
  State<_SizeDialog> createState() => _SizeDialogState();
}

class _SizeDialogState extends State<_SizeDialog> {
  late final _width = TextEditingController(text: widget.metres ? '9' : '30'),
      _depth = TextEditingController(text: widget.metres ? '12' : '40');

  @override
  void dispose() {
    _width.dispose();
    _depth.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    return AlertDialog(
      scrollable: true,
      title: Text(l.vastuRectangle),
      content: Column(
        children: [
          TextField(
            key: const ValueKey('rectWidth'),
            controller: _width,
            keyboardType: const TextInputType.numberWithOptions(decimal: true),
            decoration: InputDecoration(labelText: l.vastuWidth),
          ),
          const SizedBox(height: 8),
          TextField(
            key: const ValueKey('rectDepth'),
            controller: _depth,
            keyboardType: const TextInputType.numberWithOptions(decimal: true),
            decoration: InputDecoration(labelText: l.vastuDepth),
          ),
        ],
      ),
      actions: [
        TextButton(onPressed: () => Navigator.pop(context), child: Text(l.cancel)),
        FilledButton(
          onPressed: () {
            final w = number(_width.text), d = number(_depth.text);
            if (w != null && d != null && w > 0 && d > 0) Navigator.pop(context, (min(w, 10000.0), min(d, 10000.0)));
          },
          child: Text(l.save),
        ),
      ],
    );
  }
}

/// The rooms as a list, for screen readers and for exact changes.
class _Rooms extends StatelessWidget {
  const _Rooms({required this.plan, required this.onRemoved});

  final PlanController plan;
  final VoidCallback onRemoved;

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    return ListView(
      shrinkWrap: true,
      padding: const EdgeInsets.all(16),
      children: [
        if (plan.rooms.isEmpty) Text(l.vastuNoRooms),
        for (var i = 0; i < plan.rooms.length; i++)
          ListTile(
            key: ObjectKey(plan.rooms[i]),
            title: Text(vk(context, 'vastuRoom', (plan.rooms[i] as Map)['type'])),
            trailing: IconButton(
              tooltip: '${l.remove}: ${vk(context, 'vastuRoom', (plan.rooms[i] as Map)['type'])}',
              icon: const Icon(Icons.delete_outline),
              onPressed: () {
                onRemoved();
                plan.edit((d) => (d['rooms'] as List).removeAt(i));
              },
            ),
          ),
      ],
    );
  }
}

/// Facts that are not drawn: units, north, slope, the site tests and what is seen at the door.
class _Details extends ConsumerWidget {
  const _Details({required this.plan});

  final PlanController plan;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = context.l;
    final tests = asJson(plan.data['site_tests']);
    final slope = plan.data['slope_down'] as String?;
    Widget chips(String key, List<String> kinds, String group) {
      final chosen = [...plan.data[key] as List? ?? const []];
      return Wrap(
        spacing: 8,
        runSpacing: 4,
        children: [
          for (final k in kinds)
            FilterChip(
              label: Text(vk(context, group, k)),
              selected: chosen.contains(k),
              onSelected: (on) => plan.edit((d) => d[key] = on ? [...chosen, k] : [...chosen.where((c) => c != k)]),
            ),
        ],
      );
    }

    Widget heading(String text) => Padding(
      padding: const EdgeInsets.only(top: 16, bottom: 8),
      child: Semantics(header: true, child: Text(text, style: context.text.titleSmall)),
    );

    final keyboard = MediaQuery.viewInsetsOf(context).bottom;
    return ConstrainedBox(
      constraints: BoxConstraints(maxHeight: MediaQuery.sizeOf(context).height * .75),
      child: SingleChildScrollView(
        padding: EdgeInsets.fromLTRB(16, 16, 16, 16 + keyboard),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Pick<String>(
              label: l.vastuUnits,
              options: {'ft': l.vastuUnit_ft, 'm': l.vastuUnit_m},
              value: plan.data['units'] as String?,
              onChanged: (v) {
                if (v != null) plan.setUnits(v);
              },
            ),
            heading(l.vastuToolNorth),
            TextFormField(
              key: const ValueKey('northDegrees'),
              initialValue: '${plan.north.round()}',
              keyboardType: TextInputType.number,
              decoration: InputDecoration(labelText: l.vastuNorthDegrees),
              // saved as it is typed: closing the sheet or moving on keeps it
              onChanged: (v) {
                final n = number(v);
                if (n != null && n >= 0 && n <= 360) plan.edit((d) => d['north_deg'] = n % 360);
              },
            ),
            heading(l.vastuSlope),
            Pick<String>(
              label: l.vastuSlope,
              options: {'': l.vastuNotKnown, 'level': l.vastuLevel, for (final z in zones8) z: zoneName(context, z)},
              value: slope ?? '',
              onChanged: (v) => plan.edit((d) => d['slope_down'] = v == '' ? null : v),
            ),
            heading(l.vastuSiteTests),
            for (final e in siteTestOptions.entries)
              Padding(
                padding: const EdgeInsets.only(bottom: 8),
                child: Pick<String>(
                  label: vk(context, 'vastuTest', e.key),
                  options: {'': l.vastuNotKnown, for (final v in e.value) v: vk(context, 'vastuResult', v)},
                  value: tests[e.key] as String? ?? '',
                  onChanged: (v) => plan.edit((d) {
                    final all = asJson(d['site_tests']);
                    v == '' || v == null ? all.remove(e.key) : all[e.key] = v;
                    d['site_tests'] = all;
                  }),
                ),
              ),
            heading(l.vastuObstructions),
            chips('obstructions', obstructionKinds, 'vastuObstruction'),
            heading(l.vastuDoorFaults),
            chips('door_faults', doorFaultKinds, 'vastuDoorFault'),
            for (final (key, label, wrong, fits) in <(String, String, String, bool Function(double))>[
              (
                'entrance_obstruction_distance',
                l.vastuObstructionDistance,
                l.vastuDistanceRange,
                (n) => n >= 0 && n <= maxDistance,
              ),
              ('building_height', l.vastuBuildingHeight, l.vastuHeightRange, (n) => n > 0 && n <= maxHeight),
            ])
              Padding(
                padding: const EdgeInsets.only(top: 12),
                child: _NumberField(
                  key: ValueKey('$key${plan.data['units']}'),
                  plan: plan,
                  name: key,
                  label: label,
                  wrong: wrong,
                  fits: fits,
                ),
              ),
          ],
        ),
      ),
    );
  }
}

/// A measurement of the site. A value the server would refuse is said at the field and not put in the plan.
class _NumberField extends StatefulWidget {
  const _NumberField({
    super.key,
    required this.plan,
    required this.name,
    required this.label,
    required this.wrong,
    required this.fits,
  });

  final PlanController plan;
  final String name, label, wrong;
  final bool Function(double) fits;

  @override
  State<_NumberField> createState() => _NumberFieldState();
}

class _NumberFieldState extends State<_NumberField> {
  bool _bad = false;

  String get _initial {
    final v = widget.plan.data[widget.name];
    if (v is! num) return '';
    // two decimals are enough to read; the plan keeps the exact number
    final short = (v * 100).round() / 100;
    return short == short.roundToDouble() && short != 0 ? '${short.round()}' : '${short == 0 ? v : short}';
  }

  @override
  Widget build(BuildContext context) => TextFormField(
    key: ValueKey('field_${widget.name}'),
    initialValue: _initial,
    keyboardType: const TextInputType.numberWithOptions(decimal: true),
    decoration: InputDecoration(labelText: widget.label, errorText: _bad ? widget.wrong : null, errorMaxLines: 3),
    onChanged: (v) {
      final n = number(v);
      final ok = n != null && widget.fits(n);
      setState(() => _bad = v.trim().isNotEmpty && !ok);
      widget.plan.edit((d) => ok ? d[widget.name] = n : d.remove(widget.name));
    },
  );
}
