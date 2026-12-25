import 'dart:async';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../names.dart';
import '../state.dart';
import '../widgets/common.dart';

/// Place search with suggestions; accepts Marathi, Hindi and English names.
class PlaceField extends ConsumerStatefulWidget {
  const PlaceField({super.key, required this.onSelected, this.initial, this.errorText, this.label, this.query});

  final void Function(Map<String, dynamic>?) onSelected;
  final Map<String, dynamic>? initial;
  final String? errorText;

  /// A name read from elsewhere: searched at once, for the person to pick the place from.
  final String? query;

  /// The place of birth unless said otherwise.
  final String? label;

  @override
  ConsumerState<PlaceField> createState() => _PlaceFieldState();
}

class _PlaceFieldState extends ConsumerState<PlaceField> {
  late final _text = TextEditingController(text: widget.initial?['name'] as String? ?? widget.query ?? '');
  late Map<String, dynamic>? _chosen = widget.initial;
  List<Map<String, dynamic>>? _results;
  Timer? _wait;
  String? _error;

  @override
  void initState() {
    super.initState();
    final query = widget.query;
    if (widget.initial == null && query != null) _changed(query);
  }

  @override
  void dispose() {
    _wait?.cancel();
    _text.dispose();
    super.dispose();
  }

  void _changed(String value) {
    _wait?.cancel();
    if (_chosen != null) {
      setState(() => _chosen = null);
      widget.onSelected(null);
    }
    if (value.trim().length < 2) {
      setState(() => _results = null);
      return;
    }
    _wait = Timer(const Duration(milliseconds: 350), () async {
      try {
        final found = await ref.read(apiProvider).searchPlaces(value.trim(), ref.read(settingsProvider).lang);
        if (mounted && _text.text == value) {
          setState(() {
            _results = found;
            _error = null;
          });
          // a search we started ourselves must not scroll the page away from what the person is reading
          if (value != widget.query) _reveal();
        }
      } catch (error) {
        if (mounted) {
          setState(() => _error = context.message(error));
        }
      }
    });
  }

  /// Brings the field to the top, so that the suggestions under it are not behind the buttons or the keyboard.
  void _reveal() => WidgetsBinding.instance.addPostFrameCallback((_) {
    if (mounted) {
      Scrollable.ensureVisible(
        context,
        duration: context.reduceMotion ? Duration.zero : const Duration(milliseconds: 250),
      );
    }
  });

  String _where(Map<String, dynamic> p) =>
      [p['district'], p['state'], p['country']].where((v) => v != null && '$v'.isNotEmpty).join(', ');

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        TextField(
          controller: _text,
          onChanged: _changed,
          maxLength: 60,
          decoration: InputDecoration(
            labelText: widget.label ?? l.birthPlace,
            helperText: _chosen == null ? l.placeHint : null,
            counterText: '',
            errorText: _error ?? widget.errorText,
            prefixIcon: const Icon(Icons.place_outlined),
          ),
        ),
        if (_chosen != null)
          ListTile(
            leading: Icon(Icons.check_circle, color: context.tokens.strength),
            title: Text(['${_chosen!['name']}', _where(_chosen!)].where((v) => v.isNotEmpty).join(', ')),
            // a saved place may hold a name only
            subtitle: _chosen!['latitude'] == null || _chosen!['longitude'] == null
                ? null
                : Text(
                    '${digits((_chosen!['latitude'] as num).toStringAsFixed(3), ref.watch(settingsProvider).lang)}, '
                    '${digits((_chosen!['longitude'] as num).toStringAsFixed(3), ref.watch(settingsProvider).lang)}'
                    '${_chosen!['timezone'] == null ? '' : ' · ${l.timezone}: ${_chosen!['timezone']}'}',
                  ),
          )
        else if (_results != null && _results!.isEmpty)
          Padding(padding: const EdgeInsets.all(8), child: Text(l.placeNotFound))
        else
          for (final place in _results ?? const <Map<String, dynamic>>[])
            ListTile(
              title: Text('${place['name']}'),
              subtitle: Text(_where(place)),
              onTap: () {
                setState(() {
                  _chosen = place;
                  _results = null;
                  _text.text = '${place['name']}';
                });
                widget.onSelected(place);
              },
            ),
      ],
    );
  }
}
