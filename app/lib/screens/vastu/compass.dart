import 'dart:async';
import 'dart:math';

import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';
import 'package:sensors_plus/sensors_plus.dart';

import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import 'client.dart';
import 'common.dart';
import 'plan.dart';

/// A heading in degrees from magnetic north, and the field strength in microtesla.
typedef Heading = ({double heading, double field});

/// Tilt-compensated heading of the phone's top edge, as Android's `getRotationMatrix` does it. Null when the phone
/// is in free fall or the field points along gravity.
double? headingOf((double, double, double) acc, (double, double, double) mag) {
  final (ax, ay, az) = acc;
  final (mx, my, mz) = mag;
  // east = magnetic x gravity-up, north = up x east
  final hx = my * az - mz * ay, hy = mz * ax - mx * az, hz = mx * ay - my * ax;
  final a = sqrt(ax * ax + ay * ay + az * az), h = sqrt(hx * hx + hy * hy + hz * hz);
  if (a < 1 || h < 1) return null;
  final ny = (az * hx - ax * hz) / a;
  return (atan2(hy, ny) * 180 / pi + 360) % 360;
}

/// Circular mean and the largest deviation from it, in degrees.
({double mean, double spread}) circular(List<double> headings) {
  var x = 0.0, y = 0.0;
  for (final h in headings) {
    x += cos(h * pi / 180);
    y += sin(h * pi / 180);
  }
  final mean = (atan2(y, x) * 180 / pi + 360) % 360;
  var spread = 0.0;
  for (final h in headings) {
    final d = ((h - mean + 540) % 360 - 180).abs();
    spread = max(spread, d);
  }
  return (mean: mean, spread: spread);
}

/// The Earth's field is about 25 to 65 µT; outside that something nearby adds to it.
bool nearMetal(double field) => field < 25 || field > 65;

Stream<Heading> _sensorHeadings() {
  late final StreamController<Heading> out;
  StreamSubscription<AccelerometerEvent>? acc;
  StreamSubscription<MagnetometerEvent>? mag;
  (double, double, double)? gravity;
  out = StreamController<Heading>(
    onListen: () {
      acc = accelerometerEventStream(samplingPeriod: SensorInterval.uiInterval)
          .listen((e) => gravity = (e.x, e.y, e.z), onError: out.addError);
      mag = magnetometerEventStream(samplingPeriod: SensorInterval.uiInterval).listen((e) {
        final g = gravity;
        if (g == null) return;
        final h = headingOf(g, (e.x, e.y, e.z));
        if (h != null) out.add((heading: h, field: sqrt(e.x * e.x + e.y * e.y + e.z * e.z)));
      }, onError: out.addError);
    },
    onCancel: () async {
      await acc?.cancel();
      await mag?.cancel();
    },
  );
  return out.stream;
}

/// The phone's compass; null where there is none (web, iOS for now), and degrees are typed in.
final headingStreamProvider = Provider<Stream<Heading> Function()?>(
  (ref) => !kIsWeb && defaultTargetPlatform == TargetPlatform.android ? _sensorHeadings : null,
);

class CompassTab extends ConsumerStatefulWidget {
  const CompassTab({super.key, required this.plan});

  final PlanController plan;

  @override
  ConsumerState<CompassTab> createState() => _CompassState();
}

class _CompassState extends ConsumerState<CompassTab> with Busy, AutomaticKeepAliveClientMixin {
  // readings survive a visit to another tab
  @override
  bool get wantKeepAlive => true;

  StreamSubscription<Heading>? _sub;
  final _recent = <double>[];
  Heading? _now;
  bool _failed = false;
  final _readings = <Json>[];
  final _typed = TextEditingController();
  Json? _result;

  @override
  void initState() {
    super.initState();
    final source = ref.read(headingStreamProvider);
    if (source == null) return;
    _sub = source().listen(
      (h) => setState(() {
        _now = h;
        _recent.add(h.heading);
        if (_recent.length > 20) _recent.removeAt(0);
      }),
      onError: (_) => setState(() => _failed = true),
    );
  }

  @override
  void dispose() {
    _sub?.cancel();
    _typed.dispose();
    super.dispose();
  }

  bool get _sensor => _sub != null && !_failed;

  /// How steady the last readings were, never better than 5 degrees; a disturbed field counts as 30.
  double _accuracy() {
    final steady = max(5.0, circular(_recent).spread);
    return nearMetal(_now!.field) ? max(30, steady) : steady;
  }

  void _take() {
    final double heading, accuracy;
    if (_sensor) {
      heading = circular(_recent).mean;
      accuracy = _accuracy();
      _add(heading, accuracy);
    } else {
      final typed = number(_typed.text);
      if (typed == null || typed < 0 || typed > 360) return toast(context.l.vastuBadDegrees);
      _add(typed % 360, null);
      _typed.clear();
    }
  }

  void _add(double heading, double? accuracy) => setState(() {
    _readings.add({'heading': (heading * 10).round() / 10, 'accuracy': accuracy?.roundToDouble()});
    _result = null;
  });

  Future<void> _calculate() => run(() async {
    final reply = await ref.read(vastuApiProvider).compass(widget.plan.propertyId, _readings);
    if (mounted) setState(() => _result = reply);
  });

  Future<void> _useNorth(double trueHeading) async {
    final done = context.l.vastuNorthSet;
    if (widget.plan.state == SaveState.loading) await widget.plan.load();
    // the plan's top pointed this way, so true north is that far the other way round
    if (!mounted) return;
    if (!widget.plan.ready) return toast(context.message(widget.plan.error!));
    widget.plan.edit((d) => d['north_deg'] = ((360 - trueHeading) % 360 * 10).round() / 10);
    await widget.plan.flush();
    if (!mounted) return;
    toast(switch (widget.plan.state) {
      SaveState.saved => done,
      SaveState.conflict => context.l.vastuConflictHelp,
      _ => context.l.vastuSaveFailed,
    });
  }

  @override
  Widget build(BuildContext context) {
    super.build(context);
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final now = _now;
    final result = _result;
    String deg(Object? v) => v is num ? '${num1(v, lang)}°' : '–';
    return PageBody(
      maxWidth: 600,
      children: [
        Text(l.vastuCompassHow),
        if (_sensor) ...[
          Panel(
            child: Column(
              children: [
                const Icon(Icons.all_inclusive, size: 32),
                Text(l.vastuFigure8, textAlign: TextAlign.center),
                const SizedBox(height: 12),
                if (now == null)
                  Text(l.vastuWaiting)
                else ...[
                  ExcludeSemantics(
                    child: Transform.rotate(
                      angle: -now.heading * pi / 180,
                      child: const Icon(Icons.navigation, size: 72),
                    ),
                  ),
                  Text(
                    '${deg(now.heading.round() % 360)} ${zoneName(context, zones8[((now.heading + 22.5) % 360) ~/ 45])}',
                    style: context.text.headlineMedium,
                    textAlign: TextAlign.center,
                  ),
                  Text(l.vastuAccuracy(digits(_accuracy().round(), lang)), textAlign: TextAlign.center),
                  if (nearMetal(now.field)) BandTag('needs_attention', text: l.vastuMetalWarning),
                ],
              ],
            ),
          ),
        ] else
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 8),
            child: TextField(
              key: const ValueKey('degrees'),
              controller: _typed,
              keyboardType: const TextInputType.numberWithOptions(decimal: true),
              decoration: InputDecoration(labelText: l.vastuDegrees, helperText: l.vastuDegreesHelp, helperMaxLines: 4),
            ),
          ),
        Text(l.vastuMetalHint, style: context.text.bodySmall),
        const SizedBox(height: 8),
        FilledButton.icon(
          key: const ValueKey('takeReading'),
          onPressed: _readings.length >= 3 || (_sensor && now == null) ? null : _take,
          icon: const Icon(Icons.add_location_alt_outlined),
          label: Text(l.vastuTakeReading),
        ),
        for (var i = 0; i < _readings.length; i++)
          ListTile(
            leading: const Icon(Icons.explore_outlined),
            title: Text(l.vastuReadingN(digits(i + 1, lang), deg(_readings[i]['heading']))),
            trailing: IconButton(
              tooltip: l.remove,
              icon: const Icon(Icons.delete_outline),
              onPressed: () => setState(() {
                _readings.removeAt(i);
                _result = null;
              }),
            ),
          ),
        if (_readings.isNotEmpty) ...[
          if (_readings.length < 2) Text(l.vastuMoreReadings),
          OutlinedButton(
            key: const ValueKey('calculate'),
            onPressed: busy ? null : _calculate,
            child: Text(l.vastuCalculate),
          ),
        ],
        if (result != null)
          Panel(
            title: l.vastuDirection,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(l.vastuMagnetic(deg(result['magnetic']))),
                Text(l.vastuDeclination(deg(result['declination']))),
                Text(l.vastuTrue(deg(result['true'])), style: context.text.titleMedium),
                Text(l.vastuSpread(deg(result['spread']))),
                Text(l.vastuZone8(zoneName(context, result['zone8']))),
                Text(l.vastuZone16(zoneName(context, result['zone16']))),
                const SizedBox(height: 8),
                Text(l.vastuUseNorthHelp, style: context.text.bodySmall),
                if (result['true'] is num)
                  FilledButton(
                    key: const ValueKey('useNorth'),
                    onPressed: () => _useNorth((result['true'] as num).toDouble()),
                    child: Text(l.vastuUseNorth),
                  ),
              ],
            ),
          ),
      ],
    );
  }
}
