import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../generated/strings.g.dart';
import '../state.dart';
import 'common.dart';

/// Asks which clock a birth time was read from, where more than one was in use: Bombay, Calcutta or war time in old
/// births, or an hour that came twice when clocks were moved. Shows nothing for any other birth.
class TimeStandardAsk extends ConsumerStatefulWidget {
  const TimeStandardAsk({super.key, required this.birth, required this.selected, required this.onChanged});

  /// The API birth object, or null while a needed value is missing.
  final Map<String, dynamic>? birth;
  final String? selected;

  /// Called with null when the chosen clock no longer applies, for example after the date was corrected.
  final void Function(String?) onChanged;

  @override
  ConsumerState<TimeStandardAsk> createState() => _TimeStandardAskState();
}

class _TimeStandardAskState extends ConsumerState<TimeStandardAsk> {
  String _wanted = '';
  String? _usual;
  List<String> _options = const [];

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void didUpdateWidget(TimeStandardAsk old) {
    super.didUpdateWidget(old);
    _load();
  }

  static bool _mayBeOpen(Map<String, dynamic> birth) {
    final longitude = (birth['longitude'] as num).toDouble();
    return '${birth['birth_date']}'.compareTo('1956') < 0 || longitude < 68 || longitude > 98;
  }

  Future<void> _load() async {
    final birth = widget.birth == null ? null : ({...widget.birth!}..remove('time_standard'));
    final key = jsonEncode(birth);
    if (key == _wanted) return;
    _wanted = key;
    if (_options.isNotEmpty) WidgetsBinding.instance.addPostFrameCallback((_) => _show(key, const [], null));
    if (birth == null) return;
    var options = const <String>[];
    String? usual;
    if (_mayBeOpen(birth)) {
      try {
        final reply = await ref.read(apiProvider).preview(birth);
        options = [for (final o in reply['options'] as List? ?? const []) '${(o as Map)['id']}'];
        usual = reply['time_standard'] as String?;
      } catch (_) {
        return; // a wrong birth is reported when the form is sent
      }
    } else {
      await null; // not while the parent is being built
    }
    if (!mounted || _wanted != key) return;
    _show(key, options, usual);
    if (widget.selected != null && !options.contains(widget.selected)) widget.onChanged(null);
  }

  void _show(String key, List<String> options, String? usual) {
    if (!mounted || _wanted != key || (options.isEmpty && _options.isEmpty)) return;
    setState(() {
      _options = options;
      _usual = usual;
    });
  }

  @override
  Widget build(BuildContext context) {
    if (_options.length < 2) return const SizedBox();
    final l = context.l;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Padding(
          padding: const EdgeInsets.only(top: 16, bottom: 8),
          child: Text(l.timeStandardAsk, style: context.text.titleSmall),
        ),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: [
            for (final id in _options)
              ChoiceChip(
                label: Text(lookup(l, 'std_$id')),
                selected: id == (widget.selected ?? _usual),
                onSelected: (_) => widget.onChanged(id),
              ),
          ],
        ),
      ],
    );
  }
}
