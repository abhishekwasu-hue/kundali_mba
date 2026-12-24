import 'dart:async';
import 'dart:convert';
import 'dart:math';
import 'dart:ui';

import 'package:flutter/foundation.dart';

import '../../api.dart';
import 'client.dart';

const roomTypes = [
  'entrance',
  'kitchen',
  'puja',
  'master_bedroom',
  'bedroom',
  'toilet',
  'bathroom',
  'living',
  'dining',
  'store',
  'staircase',
  'overhead_tank',
  'underground_tank',
  'septic_tank',
  'balcony',
  'open_space',
  'parking',
  'study',
  'guest_room',
  'utensil_store',
  'treasury',
];
const obstructionKinds = ['tree', 'road', 'corner', 'well', 'pillar', 'temple', 'water_drain', 'mud', 'crossroad'];
const doorFaultKinds = [
  'self_opening',
  'self_closing',
  'too_large',
  'too_low',
  'door_over_door',
  'narrow',
  'not_closing',
  'crooked',
  'bent_in',
  'bent_out',
  'centre',
];
const treeSpecies = ['peepal', 'banyan', 'udumbara', 'plaksha', 'thorny', 'milky', 'fruit'];
const siteTestOptions = {
  'pit_refill': ['surplus', 'equal', 'deficit'],
  'pit_water': ['full', 'partial', 'dry'],
  'flower': ['fresh', 'faded'],
  'soil_colour': ['white', 'red', 'yellow', 'black', 'mixed'],
  'soil_smell': ['pleasant', 'unpleasant'],
};

const feetInMetres = 0.3048;

List<double> pt(Offset p) => [_round(p.dx), _round(p.dy)];
double _round(double v) => (v * 100).roundToDouble() / 100;
Offset off(Object? p) {
  final l = p as List;
  return Offset((l[0] as num).toDouble(), (l[1] as num).toDouble());
}

List<Offset> polygonOf(Object? points) => [for (final p in points as List? ?? const []) off(p)];

bool inPolygon(Offset p, List<Offset> poly) {
  if (poly.length < 3) return false;
  return (Path()..addPolygon(poly, true)).contains(p);
}

/// The nearest point of a closed polygon's edges.
Offset nearestOnOutline(Offset p, List<Offset> poly) {
  var best = p;
  var distance = double.infinity;
  for (var i = 0; i < poly.length; i++) {
    final a = poly[i], b = poly[(i + 1) % poly.length];
    final ab = b - a;
    final length = ab.dx * ab.dx + ab.dy * ab.dy;
    final t = length == 0 ? 0.0 : (((p - a).dx * ab.dx + (p - a).dy * ab.dy) / length).clamp(0.0, 1.0);
    final q = a + ab * t;
    if ((q - p).distance < distance) {
      distance = (q - p).distance;
      best = q;
    }
  }
  return best;
}

/// The bearing of [to] from [from], clockwise from the plan's "up" (the -y axis).
double bearing(Offset from, Offset to) {
  final d = to - from;
  return (atan2(d.dx, -d.dy) * 180 / pi + 360) % 360;
}

enum SaveState { loading, saved, dirty, saving, failed, conflict }

/// One floor's plan: the JSON of docs/modules/vastu.md, undo and redo, and autosave with an optimistic version.
class PlanController extends ChangeNotifier {
  PlanController(this.api, this.propertyId, this.floor, {this.delay = const Duration(milliseconds: 1500)});

  final VastuApi api;
  final String propertyId;
  final int floor;
  final Duration delay;

  Json data = emptyPlan();
  int version = 0;
  SaveState state = SaveState.loading;
  Object? error;
  final _undo = <String>[], _redo = <String>[];
  String? _before;
  Timer? _timer;
  Future<void>? _saving;
  bool _disposed = false, _discarded = false;
  int _failures = 0;

  /// Corners of an outline being drawn. Kept here so that leaving the tool, the floor or the screen can save it.
  List<Offset> draft = const [];

  static Json emptyPlan() => {
    'units': 'ft',
    'north_deg': 0,
    'outline': <dynamic>[],
    'rooms': <dynamic>[],
    'entrance': null,
    'obstructions': <dynamic>[],
    'door_faults': <dynamic>[],
    'water': <dynamic>[],
    'trees': <dynamic>[],
    'slope_down': null,
    'site_tests': <String, dynamic>{},
  };

  List<Offset> get outline => polygonOf(data['outline']);
  List<dynamic> get rooms => data['rooms'] as List;
  List<dynamic> get water => data['water'] as List;
  List<dynamic> get trees => data['trees'] as List;
  Offset? get entrance => data['entrance'] == null ? null : off((data['entrance'] as Map)['point']);
  double get north => (data['north_deg'] as num? ?? 0).toDouble();
  bool get canUndo => _undo.isNotEmpty;
  bool get canRedo => _redo.isNotEmpty;
  bool get ready => state != SaveState.loading && !(state == SaveState.failed && !_loaded);
  bool _loaded = false;

  /// True while the screen holds something that the server does not.
  bool get unsaved =>
      draft.isNotEmpty ||
      state == SaveState.dirty ||
      state == SaveState.saving ||
      state == SaveState.conflict ||
      (state == SaveState.failed && _loaded);

  void setDraft(List<Offset> points) {
    draft = points;
    _notify();
  }

  /// Makes the outline from the corners tapped so far; fewer than three are no outline and stay as they are.
  bool closeDraft() {
    if (draft.length < 3) return false;
    final points = draft;
    draft = const [];
    edit((d) => d['outline'] = [for (final c in points) pt(c)]);
    return true;
  }

  /// Nothing more is saved: the person chose to leave without the latest changes.
  void discard() {
    _discarded = true;
    draft = const [];
    _timer?.cancel();
  }

  /// Changes the unit and the numbers with it, so that the drawing keeps its real size.
  void setUnits(String units) {
    final from = data['units'] ?? 'ft';
    if (units == from) return;
    final factor = units == 'm' ? feetInMetres : 1 / feetInMetres;
    edit((d) {
      List<double> scaled(Object? p) => pt(off(p) * factor);
      d['units'] = units;
      d['outline'] = [for (final p in d['outline'] as List) scaled(p)];
      for (final r in d['rooms'] as List) {
        (r as Map)['polygon'] = [for (final p in r['polygon'] as List) scaled(p)];
      }
      for (final m in [d['entrance'], ...d['water'] as List, ...d['trees'] as List]) {
        if (m is Map) m['point'] = scaled(m['point']);
      }
      for (final key in ['entrance_obstruction_distance', 'building_height']) {
        final v = d[key];
        if (v is num) d[key] = _round(v * factor);
      }
    });
  }

  void _notify() {
    if (!_disposed) notifyListeners();
  }

  Future<void> load() async {
    _timer?.cancel();
    draft = const [];
    state = SaveState.loading;
    error = null;
    _notify();
    try {
      final reply = await api.plan(propertyId, floor);
      data = {...emptyPlan(), ...asJson(reply?['plan'])};
      for (final key in ['rooms', 'water', 'trees', 'obstructions', 'door_faults', 'outline']) {
        data[key] = [...data[key] as List? ?? const []];
      }
      data['site_tests'] = {...asJson(data['site_tests'])};
      version = reply?['version'] as int? ?? 0;
      _undo.clear();
      _redo.clear();
      _loaded = true;
      state = SaveState.saved;
    } catch (e) {
      error = e;
      state = SaveState.failed;
    }
    _notify();
  }

  /// Marks the start of a drag, so that the whole gesture is one undo step.
  void begin() => _before = jsonEncode(data);

  /// A change while dragging: shown at once, recorded by [commit].
  void update(void Function(Json) change) {
    change(data);
    _notify();
  }

  void commit() {
    final before = _before;
    _before = null;
    if (before == null || before == jsonEncode(data)) return;
    _push(before);
  }

  void edit(void Function(Json) change) {
    begin();
    change(data);
    commit();
  }

  void _push(String before) {
    _undo.add(before);
    if (_undo.length > 60) _undo.removeAt(0);
    _redo.clear();
    _changed();
  }

  void undo() => _step(_undo, _redo);
  void redo() => _step(_redo, _undo);

  void _step(List<String> from, List<String> to) {
    if (from.isEmpty) return;
    to.add(jsonEncode(data));
    data = asJson(jsonDecode(from.removeLast()));
    _changed();
  }

  void _changed() {
    if (state != SaveState.conflict) state = SaveState.dirty;
    _timer?.cancel();
    _timer = Timer(delay, flush);
    _notify();
  }

  /// Saves now if anything changed; safe to call at any time.
  Future<void> flush() async {
    _timer?.cancel();
    while (_saving != null) {
      await _saving;
    }
    if (_discarded || (state != SaveState.dirty && !(state == SaveState.failed && _loaded))) return;
    _saving = _save();
    await _saving;
    _saving = null;
  }

  Future<void> _save() async {
    state = SaveState.saving;
    _notify();
    final sent = jsonEncode(data);
    try {
      version = await api.savePlan(propertyId, floor, version, asJson(jsonDecode(sent)));
      // something may have changed while the request was on the way
      state = jsonEncode(data) == sent ? SaveState.saved : SaveState.dirty;
      error = null;
      _failures = 0;
      if (state == SaveState.dirty && !_disposed) _timer = Timer(delay, flush);
    } catch (e) {
      error = e;
      final status = e is ApiException ? e.status : 0;
      state = status == 409 ? SaveState.conflict : SaveState.failed;
      // offline or a busy server: try again by itself, waiting longer each time (at most half a minute)
      if (!_disposed && (status == 0 || status == 429 || status >= 500)) {
        _timer?.cancel();
        _timer = Timer(Duration(seconds: min(30, 2 << min(_failures++, 4))), flush);
      }
    }
    _notify();
  }

  @override
  void dispose() {
    _disposed = true;
    if (!_discarded) {
      closeDraft();
      flush();
    }
    _timer?.cancel();
    super.dispose();
  }
}
