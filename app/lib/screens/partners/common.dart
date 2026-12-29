import 'package:file_selector/file_selector.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../names.dart';
import '../../state.dart';
import '../../widgets/common.dart';
import '../free/entry.dart';
import '../money/common.dart';
import '../place_field.dart';

typedef Json = Map<String, dynamic>;

List<Json> jsonList(Object? value) => (value as List? ?? const []).cast<Json>();
List<String> textList(Object? value) => (value as List? ?? const []).map((v) => '$v').toList();

/// The text of a `{mr, hi, en}` map in the reader's language.
String localised(Object? names, String lang) {
  final map = names is Map ? names : const {};
  return '${map[lang] ?? map['en'] ?? (map.values.isEmpty ? '' : map.values.first)}';
}

/// Rupees typed in either digit system; null when it is not a whole number of paise.
int? paiseOf(String typed) {
  final rupees = double.tryParse(westernDigits(typed.trim()).replaceAll(',', ''));
  return rupees == null || rupees < 0 ? null : (rupees * 100).round();
}

String rupeesOf(Object? paise) {
  final value = paise as int?;
  if (value == null) return '';
  return value % 100 == 0 ? '${value ~/ 100}' : (value / 100).toStringAsFixed(2);
}

/// The clock as a picker, writing 24-hour `HH:MM` into a field that may also be typed.
Widget clockButton(BuildContext context, TextEditingController c) => IconButton(
  tooltip: context.l.uiPickTime,
  icon: const Icon(Icons.schedule),
  onPressed: () async {
    final parts = westernDigits(c.text.trim()).split(':');
    final hour = int.tryParse(parts.first), minute = parts.length > 1 ? int.tryParse(parts[1]) : null;
    final picked = await showTimePicker(
      context: context,
      initialTime: TimeOfDay(hour: (hour ?? 9).clamp(0, 23), minute: (minute ?? 0).clamp(0, 59)),
      builder: (context, child) =>
          MediaQuery(data: MediaQuery.of(context).copyWith(alwaysUse24HourFormat: true), child: child!),
    );
    if (picked == null) return;
    c.text = '${'${picked.hour}'.padLeft(2, '0')}:${'${picked.minute}'.padLeft(2, '0')}';
  },
);

/// Shown instead of a screen whose module is switched off.
class FlagGate extends ConsumerWidget {
  const FlagGate({super.key, required this.flag, required this.builder});

  final String flag;
  final WidgetBuilder builder;

  @override
  Widget build(BuildContext context, WidgetRef ref) => ref.watch(flagProvider(flag))
      ? builder(context)
      : Notice(icon: Icons.hourglass_empty, message: context.l.p17NotOpen);
}

/// A date and time on one time zone's clock, given as the server's UTC instant and the zone's offset in minutes.
String zonedText(Object? iso, int offsetMinutes, String lang) {
  final at = DateTime.tryParse('$iso')?.toUtc().add(Duration(minutes: offsetMinutes));
  if (at == null) return '';
  String two(int n) => n.toString().padLeft(2, '0');
  return digits('${two(at.day)}-${two(at.month)}-${at.year} ${two(at.hour)}:${two(at.minute)}', lang);
}

class AiChip extends StatelessWidget {
  const AiChip({super.key});

  @override
  Widget build(BuildContext context) => Chip(
    visualDensity: VisualDensity.compact,
    avatar: const Icon(Icons.smart_toy_outlined, size: 16),
    label: Text(context.l.p17Ai),
  );
}

/// A picked file with the content type the server accepts.
typedef Picked = ({Uint8List bytes, String type});

String? mediaType(Uint8List b) {
  bool starts(List<int> magic, [int at = 0]) =>
      b.length >= at + magic.length && List.generate(magic.length, (i) => b[at + i] == magic[i]).every((x) => x);
  if (starts(const [0x89, 0x50, 0x4e, 0x47])) return 'image/png';
  if (starts(const [0xff, 0xd8, 0xff])) return 'image/jpeg';
  if (starts(const [0x52, 0x49, 0x46, 0x46]) && starts(const [0x57, 0x45, 0x42, 0x50], 8)) return 'image/webp';
  if (starts(const [0x25, 0x50, 0x44, 0x46])) return 'application/pdf';
  if (starts(const [0x66, 0x74, 0x79, 0x70], 4)) return 'video/mp4';
  return null;
}

/// Picks a photo, PDF or video from the device.
final pickProofProvider = Provider<Future<Picked?> Function()>(
  (ref) => () async {
    final file = await openFile(
      acceptedTypeGroups: const [
        XTypeGroup(
          label: 'file',
          extensions: ['png', 'jpg', 'jpeg', 'webp', 'pdf', 'mp4'],
          mimeTypes: ['image/png', 'image/jpeg', 'image/webp', 'application/pdf', 'video/mp4'],
        ),
      ],
    );
    if (file == null) return null;
    final bytes = await file.readAsBytes();
    return (bytes: bytes, type: mediaType(bytes) ?? 'application/octet-stream');
  },
);

/// A district and taluka. The district is read from a place search; the taluka is typed when wanted.
class AreaPicker extends ConsumerStatefulWidget {
  const AreaPicker({super.key, required this.onChanged, this.initial});

  final void Function(Json? area) onChanged;
  final Json? initial;

  @override
  ConsumerState<AreaPicker> createState() => _AreaPickerState();
}

class _AreaPickerState extends ConsumerState<AreaPicker> {
  late Json? _area = widget.initial;
  late final _taluka = TextEditingController(text: '${widget.initial?['taluka'] ?? ''}');

  @override
  void dispose() {
    _taluka.dispose();
    super.dispose();
  }

  void _emit() => widget.onChanged(_area == null ? null : {..._area!, 'taluka': _taluka.text.trim()});

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final area = _area;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        PlaceField(
          label: l.p17AreaSearch,
          onSelected: (p) {
            setState(() {
              _area = p == null
                  ? null
                  : {'state': '${p['state'] ?? ''}', 'district': '${p['district'] ?? p['name'] ?? ''}'};
            });
            _emit();
          },
        ),
        if (area != null) ...[
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 4),
            child: Text(l.p17AreaChosen('${area['district']}', '${area['state']}')),
          ),
          TextField(
            controller: _taluka,
            maxLength: 100,
            decoration: InputDecoration(labelText: l.p17Taluka, counterText: ''),
            onChanged: (_) => _emit(),
          ),
        ],
      ],
    );
  }
}

/// A labelled money amount.
class Amount extends ConsumerWidget {
  const Amount(this.label, this.paise, {super.key, this.bold = false});

  final String label;
  final Object? paise;
  final bool bold;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final style = bold ? context.text.titleMedium : null;
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 2),
      child: Row(
        children: [
          Expanded(child: Text(label, style: style)),
          const SizedBox(width: 12),
          Text(money(paise, ref.watch(settingsProvider).lang), style: style),
        ],
      ),
    );
  }
}
