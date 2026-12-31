import 'dart:convert';
import 'dart:typed_data';

import 'package:file_selector/file_selector.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';
import 'package:url_launcher/url_launcher.dart';

import '../api.dart';
import '../charts/charts.dart';
import '../form_model.dart';
import '../generated/strings.g.dart';
import '../names.dart';
import '../state.dart';
import '../widgets/common.dart';
import '../widgets/time_standard.dart';
import 'place_field.dart';

const maxKundliFile = 5 * 1024 * 1024;
const uploadPoints = ['lagna', 'sun', 'moon', 'mars', 'mercury', 'jupiter', 'venus', 'saturn', 'rahu', 'ketu'];

/// The content type of a PNG, JPEG, WebP or PDF by its first bytes, or null.
String? kundliFileType(Uint8List b) {
  bool at(int from, List<int> sig) =>
      b.length >= from + sig.length && [for (var i = 0; i < sig.length; i++) b[from + i] == sig[i]].every((x) => x);
  if (at(0, const [0x89, 0x50, 0x4e, 0x47])) return 'image/png';
  if (at(0, const [0xff, 0xd8, 0xff])) return 'image/jpeg';
  if (at(0, const [0x52, 0x49, 0x46, 0x46]) && at(8, const [0x57, 0x45, 0x42, 0x50])) return 'image/webp';
  if (at(0, const [0x25, 0x50, 0x44, 0x46])) return 'application/pdf';
  return null;
}

final pickKundliFileProvider = Provider<Future<Uint8List?> Function()>(
  (ref) => () async {
    final file = await openFile(
      acceptedTypeGroups: const [
        XTypeGroup(
          label: 'kundli',
          extensions: ['png', 'jpg', 'jpeg', 'webp', 'pdf'],
          mimeTypes: ['image/png', 'image/jpeg', 'image/webp', 'application/pdf'],
        ),
      ],
    );
    return file == null ? null : await file.readAsBytes();
  },
);

/// The signs of the lagna and the nine planets, chosen from the person's own chart.
class SignGrid extends ConsumerWidget {
  const SignGrid({super.key, required this.signs, required this.onChanged});

  final Map<String, int?> signs;
  final void Function(String point, int? sign) onChanged;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final lang = ref.watch(settingsProvider).lang;
    return LayoutBuilder(
      builder: (context, box) {
        final columns = box.maxWidth >= 520 ? 3 : 2;
        final width = (box.maxWidth - 8 * (columns - 1)) / columns;
        return Wrap(
          spacing: 8,
          runSpacing: 12,
          children: [
            for (final point in uploadPoints)
              SizedBox(
                width: width,
                child: DropdownButtonFormField<int>(
                  key: ValueKey('sign-$point'),
                  initialValue: signs[point],
                  isExpanded: true,
                  decoration: InputDecoration(labelText: pointName(point, lang)),
                  items: [
                    for (var i = 0; i < 12; i++)
                      DropdownMenuItem(
                        value: i,
                        child: Text(signName(i, lang), overflow: TextOverflow.ellipsis),
                      ),
                  ],
                  onChanged: (v) => onChanged(point, v),
                ),
              ),
          ],
        );
      },
    );
  }
}

String pointName(String point, String lang) =>
    point == 'lagna' ? term('terms', 'lagna', lang) : planetName(point, lang);

/// The API's positions, or null while a sign is missing.
Map<String, dynamic>? positionsOf(Map<String, int?> signs) {
  if (uploadPoints.any((p) => signs[p] == null)) return null;
  return {
    'lagna': signs['lagna'],
    'planets': {for (final p in uploadPoints.skip(1)) p: signs[p]},
  };
}

class UploadScreen extends ConsumerStatefulWidget {
  const UploadScreen({super.key});

  @override
  ConsumerState<UploadScreen> createState() => _UploadScreenState();
}

class _UploadScreenState extends ConsumerState<UploadScreen> with Busy {
  final _signs = <String, int?>{};
  Map<String, dynamic>? _file, _place, _differences;
  final _pages = <int, Uint8List>{};
  List<Map<String, dynamic>> _saved = const [];
  int _page = 1, _version = 0;
  bool _filled = false,
      _age = false,
      _storage = false,
      _birth = true,
      _form = false,
      _alsoSigns = false,
      _unknownTime = false,
      _tried = false;
  final _nameKey = GlobalKey(), _dateKey = GlobalKey(), _timeKey = GlobalKey(), _placeKey = GlobalKey();
  String _name = '', _day = '', _month = '', _year = '', _hour = '', _minute = '';
  String? _placeQuery, _problem, _standard;

  @override
  void initState() {
    super.initState();
    _loadSaved();
  }

  Future<void> _loadSaved() async {
    final api = ref.read(apiProvider);
    if (api.token == null) return;
    try {
      final reply = await api.read('/uploads', auth: true);
      if (mounted) setState(() => _saved = (reply['items'] as List).cast<Map<String, dynamic>>());
    } catch (_) {
      // the list is a convenience; the upload works without it
    }
  }

  bool _consented() {
    if (_age && _storage) return true;
    setState(() => _problem = context.l.needConsent);
    return false;
  }

  Future<void> _choose() async {
    if (!_consented()) return;
    final l = context.l;
    final bytes = await ref.read(pickKundliFileProvider)();
    if (bytes == null || !mounted) return;
    final type = kundliFileType(bytes);
    if (type == null || bytes.length > maxKundliFile) return toast(l.uploadBadFile);
    await run(() async {
      final api = ref.read(apiProvider);
      await api.giveConsent('age');
      await api.giveConsent('storage');
      final reply = await api.sendFile('/uploads', bytes, type);
      final found = (reply['prefill'] as Map).cast<String, dynamic>();
      final date = (found['birth_date'] as String?)?.split('-');
      final time = (found['birth_time'] as String?)?.split(':');
      if (!mounted) return;
      setState(() {
        // what was read from, or typed for, an earlier file is not carried over to this one
        if (_file != null) {
          _name = '';
          _day = _month = _year = _hour = _minute = '';
          _signs.clear();
          _unknownTime = false;
          _alsoSigns = false;
        }
        _filled = date != null || time != null || found['place_name'] != null;
        _file = reply;
        _form = true;
        _page = 1;
        _pages.clear();
        _problem = null;
        _differences = null;
        if (date != null) {
          _year = date[0];
          _month = date[1];
          _day = date[2];
        }
        if (time != null) {
          _unknownTime = false;
          _hour = time[0];
          _minute = time[1];
        }
        _placeQuery = found['place_name'] as String?;
        _place = null;
        _version++;
      });
      await _loadPage(1);
      await _loadSaved();
    });
  }

  Future<void> _loadPage(int page) async {
    final id = _file?['id'];
    if (id == null) return;
    setState(() => _page = page);
    if (_pages.containsKey(page)) return;
    final bytes = await ref.read(apiProvider).download('/uploads/$id/page/$page');
    if (mounted && _file?['id'] == id) setState(() => _pages[page] = bytes);
  }

  Map<String, dynamic>? _birthData() {
    final draft = {
      'day': _day,
      'month': _month,
      'year': _year,
      'hour': _hour,
      'minute': _minute,
      'pm': false,
      'time_accuracy': _unknownTime ? 'unknown' : 'exact',
      'place': _place,
      'time_standard': _standard,
    };
    return birthOf(draft, use24h: true);
  }

  String? get _nameError => _tried && _name.trim().isEmpty ? context.l.enterName : null;
  String? get _dateError => _tried && parseDate(_day, _month, _year) == null ? context.l.badDate : null;
  String? get _timeError => _tried && !_unknownTime && parseTime(_hour, _minute) == null ? context.l.badTime : null;
  String? get _placeError => _tried && _place == null ? context.l.needLagna : null;

  /// Marks the fields that stop the reading and shows the first; false when there is nothing to mark.
  bool _missing({required bool birth}) {
    setState(() {
      _tried = true;
      _problem = null;
    });
    final first = [
      (_nameError, _nameKey),
      if (birth) ...[(_dateError, _dateKey), (_timeError, _timeKey), (_placeError, _placeKey)],
    ].where((p) => p.$1 != null).firstOrNull;
    if (first == null) return false;
    setState(() => _problem = first.$1);
    showProblem(first.$2);
    return true;
  }

  Future<void> _make({bool confirmed = false}) async {
    if (!_consented()) return;
    final l = context.l;
    if (_missing(birth: true)) return;
    final birth = _birthData()!;
    final positions = _alsoSigns ? positionsOf(_signs) : null;
    if (_alsoSigns && positions == null) {
      setState(() => _problem = l.uploadAllSigns);
      return;
    }
    setState(() => _problem = null);
    final lang = ref.read(settingsProvider).lang;
    await run(() async {
      final api = ref.read(apiProvider);
      if (positions != null && !confirmed) {
        final reply = await api.write('/uploads/compare', {'birth': birth, 'positions': positions});
        if (mounted) setState(() => _differences = reply);
        return;
      }
      final id = await api.createKundli({
        ...requestOf(
          emptyDraft(lang)
            ..['name'] = _name
            ..['consent_age'] = true
            ..['consent_storage'] = true,
          use24h: true,
        ),
        'birth': birth,
        'karma': {...emptyDraft(lang)['karma'] as Map, 'activity': 'other'},
      });
      if (mounted) context.go('/progress/$id');
    });
  }

  Future<void> _explain() async {
    if (!_consented()) return;
    final l = context.l;
    final positions = positionsOf(_signs);
    if (_missing(birth: false)) return;
    if (positions == null) {
      setState(() => _problem = l.uploadAllSigns);
      return;
    }
    setState(() => _problem = null);
    await run(() async {
      final reply = await ref.read(apiProvider).write('/uploads/reading', {
        'upload_id': _file?['id'],
        'name': _name.trim(),
        'positions': positions,
        'lang': ref.read(settingsProvider).lang,
        'consent_age': true,
        'consent_storage': true,
      });
      if (mounted) context.go('/upload/${reply['id']}');
    });
  }

  Future<void> _delete(String id) async {
    final l = context.l;
    if (!await confirm(context, l.remove, l.deleteItemAsk, l.remove)) return;
    if (await run(() => ref.read(apiProvider).remove('/uploads/$id'))) {
      if (mounted && _file?['id'] == id) {
        setState(() {
          _file = null;
          _pages.clear();
          _form = false;
        });
      }
      await _loadSaved();
    }
  }

  @override
  void onFailure(Object error) {
    setState(() => _problem = context.message(error));
    super.onFailure(error);
  }

  Widget _text(
    String id,
    String label,
    String value,
    void Function(String) set, {
    double? width,
    int max = 100,
    bool number = false,
    String? error,
  }) => SizedBox(
    width: width,
    child: TextFormField(
      key: ValueKey('$id$_version'),
      initialValue: value,
      maxLength: max,
      keyboardType: number ? TextInputType.number : null,
      decoration: InputDecoration(
        labelText: label,
        errorText: error,
        errorMaxLines: 3,
        counterText: '',
        floatingLabelBehavior: width == null ? null : FloatingLabelBehavior.always,
      ),
      onChanged: (v) => setState(() {
        set(v);
        _differences = null;
      }),
    ),
  );

  Widget _preview() {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final pages = _file!['pages'] as int;
    final image = _pages[_page];
    return Panel(
      title: l.uploadYourFile,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          SizedBox(
            height: 360,
            child: image == null
                ? const Center(child: CircularProgressIndicator())
                : InteractiveViewer(
                    maxScale: 6,
                    child: Image.memory(
                      image,
                      fit: BoxFit.contain,
                      semanticLabel: l.uploadYourFile,
                      errorBuilder: (_, _, _) => const Icon(Icons.broken_image_outlined, size: 48),
                    ),
                  ),
          ),
          if (pages > 1)
            Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                IconButton(
                  icon: const Icon(Icons.chevron_left),
                  tooltip: l.uploadPage,
                  onPressed: _page > 1 ? () => run(() => _loadPage(_page - 1)) : null,
                ),
                Text('${l.uploadPage} ${digits(_page, lang)}/${digits(pages, lang)}'),
                IconButton(
                  icon: const Icon(Icons.chevron_right),
                  tooltip: l.uploadPage,
                  onPressed: _page < pages ? () => run(() => _loadPage(_page + 1)) : null,
                ),
              ],
            ),
        ],
      ),
    );
  }

  Widget _differenceCard() {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final rows = (_differences!['differences'] as List).cast<Map<String, dynamic>>();
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text(rows.isEmpty ? l.uploadDiffNone : l.uploadDiffTitle, style: context.text.titleMedium),
            for (final row in rows)
              Padding(
                padding: const EdgeInsets.only(top: 6),
                child: Text(
                  l.uploadDiffRow(
                    pointName(row['point'] as String, lang),
                    signName(row['yours'] as int, lang),
                    signName(row['ours'] as int, lang),
                  ),
                ),
              ),
            if (rows.isNotEmpty) ...[
              const SizedBox(height: 12),
              Text(l.uploadDiffWhy),
              for (final reason in _differences!['reasons'] as List)
                Text('• ${lookup(l, 'uploadWhy${'$reason'[0].toUpperCase()}${'$reason'.substring(1)}')}'),
            ],
            const SizedBox(height: 12),
            FilledButton(onPressed: busy ? null : () => _make(confirmed: true), child: Text(l.uploadContinue)),
          ],
        ),
      ),
    );
  }

  List<Widget> _formFields() {
    final l = context.l;
    final grid = SignGrid(
      signs: _signs,
      onChanged: (p, v) => setState(() {
        _signs[p] = v;
        _differences = null;
      }),
    );
    return [
      SegmentedButton<bool>(
        segments: [
          ButtonSegment(value: true, label: Text(l.uploadKnowBirth, textAlign: TextAlign.center)),
          ButtonSegment(value: false, label: Text(l.uploadOnlyChart, textAlign: TextAlign.center)),
        ],
        selected: {_birth},
        onSelectionChanged: (s) => setState(() {
          _birth = s.first;
          _problem = null;
        }),
      ),
      const SizedBox(height: 12),
      KeyedSubtree(
        key: _nameKey,
        child: _text('name', l.fullName, _name, (v) => _name = v, error: _nameError),
      ),
      const SizedBox(height: 12),
      if (_birth) ...[
        Text(_filled ? l.uploadPrefilled : (_file == null ? l.uploadBirthIntro : l.uploadNoPrefill)),
        const SizedBox(height: 16),
        Wrap(
          key: _dateKey,
          spacing: 8,
          runSpacing: 12,
          children: [
            _text('day', l.day, _day, (v) => _day = v, width: 80, max: 2, number: true),
            _text('month', l.month, _month, (v) => _month = v, width: 80, max: 2, number: true),
            _text('year', l.year, _year, (v) => _year = v, width: 100, max: 4, number: true),
          ],
        ),
        if (_dateError case final error?) Text(error, style: TextStyle(color: context.tokens.attention)),
        CheckboxListTile(
          contentPadding: EdgeInsets.zero,
          controlAffinity: ListTileControlAffinity.leading,
          value: _unknownTime,
          title: Text(l.accUnknown),
          onChanged: (v) => setState(() {
            _unknownTime = v!;
            _differences = null;
          }),
        ),
        if (!_unknownTime) ...[
          const SizedBox(height: 8),
          Wrap(
            key: _timeKey,
            spacing: 8,
            runSpacing: 12,
            children: [
              _text('hour', l.uploadHour24, _hour, (v) => _hour = v, width: 120, max: 2, number: true),
              _text('minute', l.minute, _minute, (v) => _minute = v, width: 100, max: 2, number: true),
            ],
          ),
          if (_timeError case final error?) Text(error, style: TextStyle(color: context.tokens.attention)),
        ],
        const SizedBox(height: 12),
        KeyedSubtree(
          key: _placeKey,
          child: PlaceField(
            key: ValueKey('place$_version'),
            initial: _place,
            query: _placeQuery,
            errorText: _placeError,
            onSelected: (p) => setState(() {
              _place = p;
              _differences = null;
            }),
          ),
        ),
        TimeStandardAsk(
          birth: _birthData(),
          selected: _standard,
          onChanged: (id) => setState(() {
            _standard = id;
            _differences = null;
          }),
        ),
        CheckboxListTile(
          contentPadding: EdgeInsets.zero,
          controlAffinity: ListTileControlAffinity.leading,
          value: _alsoSigns,
          title: Text(l.uploadAlsoSigns),
          onChanged: (v) => setState(() {
            _alsoSigns = v!;
            _differences = null;
          }),
        ),
        if (_alsoSigns) ...[const SizedBox(height: 8), grid],
      ] else ...[
        Text(l.uploadSignsIntro),
        const SizedBox(height: 4),
        Text(l.uploadSignsOnlyNote, style: context.text.bodySmall),
        const SizedBox(height: 16),
        grid,
      ],
      const SizedBox(height: 16),
      if (_problem != null)
        Padding(
          padding: const EdgeInsets.only(bottom: 8),
          child: Semantics(
            liveRegion: true,
            child: Text(_problem!, style: TextStyle(color: context.tokens.attention)),
          ),
        ),
      if (_birth && _differences != null)
        _differenceCard()
      else
        FilledButton(
          onPressed: busy ? null : (_birth ? _make : _explain),
          child: Text(_birth ? l.uploadMake : l.uploadExplain),
        ),
    ];
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    Widget consent(bool value, String label, void Function(bool) set) => CheckboxListTile(
      contentPadding: EdgeInsets.zero,
      controlAffinity: ListTileControlAffinity.leading,
      value: value,
      title: Text(label),
      onChanged: (v) => setState(() {
        set(v!);
        _problem = null;
      }),
    );
    final form = Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: _form ? _formFields() : const []);
    return Shell(
      tab: 0,
      back: '/',
      child: PageBody(
        maxWidth: 900,
        children: [
          Semantics(header: true, child: Text(l.uploadTitle, style: context.text.headlineSmall)),
          const SizedBox(height: 8),
          Text(l.uploadIntro),
          consent(_age, l.consentAge, (v) => _age = v),
          consent(_storage, l.consentStore, (v) => _storage = v),
          if (busy) const LinearProgressIndicator(),
          FilledButton.icon(
            onPressed: busy ? null : _choose,
            icon: const Icon(Icons.upload_file),
            label: Text(l.uploadChoose),
          ),
          if (_file == null && !_form)
            TextButton(
              onPressed: () => setState(() {
                _form = true;
                _birth = false;
              }),
              child: Text(l.uploadWithoutFile),
            ),
          if (!_form && _problem != null) Text(_problem!, style: TextStyle(color: context.tokens.attention)),
          const SizedBox(height: 12),
          if (_file == null)
            form
          else
            LayoutBuilder(
              builder: (context, box) => box.maxWidth >= 800
                  ? Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Expanded(child: _preview()),
                        const SizedBox(width: 16),
                        Expanded(child: form),
                      ],
                    )
                  : Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [_preview(), const SizedBox(height: 12), form],
                    ),
            ),
          if (_saved.isNotEmpty) ...[
            const SizedBox(height: 24),
            Text(l.uploadSaved, style: context.text.titleMedium),
            for (final item in _saved)
              ListTile(
                contentPadding: EdgeInsets.zero,
                title: Text('${item['name'] ?? l.uploadFileOnly}'),
                subtitle: Text(digits('${item['created']}', lang)),
                onTap: item['has_reading'] == true ? () => context.go('/upload/${item['id']}') : null,
                trailing: IconButton(
                  icon: const Icon(Icons.delete_outline),
                  tooltip: l.remove,
                  onPressed: () => _delete(item['id'] as String),
                ),
              ),
          ],
          const SizedBox(height: 16),
          Text(l.disclaimer, style: context.text.bodySmall, textAlign: TextAlign.center),
        ],
      ),
    );
  }
}

/// The explanation made from signs, with its chart and PDF.
class ReadingScreen extends ConsumerStatefulWidget {
  const ReadingScreen({super.key, required this.id});

  final String id;

  @override
  ConsumerState<ReadingScreen> createState() => _ReadingScreenState();
}

class _ReadingScreenState extends ConsumerState<ReadingScreen> with Busy {
  Map<String, dynamic>? _reading;
  String? _error;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final reply = await ref.read(apiProvider).read('/uploads/${widget.id}', auth: true);
      final reading = reply['reading'];
      if (reading == null) throw ApiException('somethingWrong', 404);
      if (mounted) setState(() => _reading = jsonDecode(jsonEncode(reading)) as Map<String, dynamic>);
    } catch (error) {
      if (mounted) setState(() => _error = context.message(error));
    }
  }

  Future<void> _download(String theme) => run(() async {
    final api = ref.read(apiProvider);
    final reply = await api.read('/uploads/${widget.id}/pdf-key', auth: true);
    await launchUrl(
      api.uri('/uploads/${widget.id}/pdf', {
        'theme': theme,
        'lang': _reading!['lang'] as String,
        'key': reply['key'] as String,
      }),
      mode: LaunchMode.externalApplication,
    );
  });

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    final reading = _reading;
    return Shell(
      tab: 0,
      child: PageBody(
        maxWidth: 760,
        children: [
          if (reading == null) ...[
            if (_error == null) const Skeleton() else Notice(icon: Icons.info_outline, message: _error!),
          ] else ...[
            Semantics(header: true, child: Text(l.uploadReadingTitle, style: context.text.headlineSmall)),
            Text('${reading['name']}', style: context.text.titleMedium),
            const SizedBox(height: 12),
            Center(
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 420),
                child: KundliChart(data: reading['chart'] as Map<String, dynamic>, lang: reading['lang'] as String),
              ),
            ),
            const SizedBox(height: 12),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              alignment: WrapAlignment.center,
              children: [
                FilledButton.icon(
                  onPressed: busy ? null : () => _download('light'),
                  icon: const Icon(Icons.download),
                  label: Text(l.downloadPdf),
                ),
                OutlinedButton(onPressed: busy ? null : () => _download('dark'), child: Text(l.darkPdf)),
              ],
            ),
            const SizedBox(height: 12),
            for (final section in (reading['sections'] as List).cast<Map<String, dynamic>>())
              Panel(
                title: section['title'] as String,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    for (final p in section['paragraphs'] as List)
                      Padding(padding: const EdgeInsets.only(bottom: 8), child: Text('${(p as Map)['text']}')),
                  ],
                ),
              ),
            Text(l.disclaimer, style: context.text.bodySmall, textAlign: TextAlign.center),
          ],
        ],
      ),
    );
  }
}
