import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../form_model.dart';
import '../generated/strings.g.dart';
import '../names.dart';
import '../state.dart';
import '../widgets/common.dart';
import 'result.dart';
import 'place_field.dart';
import 'progress.dart';

const _activities = [
  'job_government',
  'job_private',
  'business',
  'farming',
  'profession',
  'student',
  'homemaker',
  'retired',
  'looking',
  'other',
];
const _others = [
  'side_business',
  'study',
  'farming',
  'social_work',
  'sports',
  'arts',
  'spiritual',
  'family_care',
  'other',
];
const _goals = [
  'goal_career',
  'goal_skill',
  'goal_business',
  'goal_finance',
  'goal_education',
  'goal_fitness',
  'goal_family',
  'goal_peace',
  'other',
];
const _habits = ['none', 'sometimes', 'daily'];
const _categories = ['career', 'money', 'education', 'family', 'marriage', 'health_lifestyle', 'business', 'other'];

/// Four guided steps. Every change is saved on the device, so nothing is lost on going back or closing.
class FormScreen extends ConsumerStatefulWidget {
  const FormScreen({super.key, this.initialStep = 0});

  final int initialStep;

  @override
  ConsumerState<FormScreen> createState() => _FormScreenState();
}

class _FormScreenState extends ConsumerState<FormScreen> {
  late Map<String, dynamic> d;
  late int step = widget.initialStep.clamp(0, 3);
  Map<String, dynamic>? _preview;
  bool _showErrors = false, _sending = false;
  String? _serverError;
  int _version = 0;
  final _scroll = ScrollController();
  final _nameKey = GlobalKey(), _dateKey = GlobalKey(), _timeKey = GlobalKey();
  final _placeKey = GlobalKey(), _questionKey = GlobalKey(), _consentKey = GlobalKey();
  final _nameFocus = FocusNode();

  @override
  void initState() {
    super.initState();
    final lang = ref.read(settingsProvider).lang;
    d = emptyDraft(lang);
    final saved = ref.read(prefsProvider).getString('draft');
    if (saved != null) {
      final old = jsonDecode(saved) as Map<String, dynamic>;
      for (final key in d.keys) {
        if (old.containsKey(key)) d[key] = old[key];
      }
    }
    WidgetsBinding.instance.addPostFrameCallback((_) {
      // a later step without a draft is one of a form already sent: the browser's Back reached it
      if (step > 0 && saved == null) {
        Router.neglect(context, () => context.go('/kundlis'));
      } else {
        _loadPreview();
      }
    });
  }

  /// Each step has its own address, so that the browser's Back goes one step back too.
  @override
  void didUpdateWidget(FormScreen old) {
    super.didUpdateWidget(old);
    if (old.initialStep == widget.initialStep) return;
    step = widget.initialStep.clamp(0, 3);
    _showErrors = false;
    if (_scroll.hasClients) _scroll.jumpTo(0);
  }

  void _toStep(int to) => context.go(to == 0 ? '/new' : '/new?step=$to');

  @override
  void dispose() {
    _scroll.dispose();
    _nameFocus.dispose();
    super.dispose();
  }

  Map<String, dynamic> get karma => d['karma'] as Map<String, dynamic>;
  List<dynamic> get questions => d['questions'] as List<dynamic>;
  bool get use24h => ref.read(settingsProvider).use24h;

  String _day() => '${d['day']}-${d['month']}-${d['year']}';

  void _set(VoidCallback change, {bool birth = false}) {
    setState(() {
      final day = _day();
      change();
      if (_day() != day) d['time_standard'] = null; // the clock that was in use belongs to the date
      _serverError = null;
    });
    ref.read(prefsProvider).setString('draft', jsonEncode(d));
    if (birth) _loadPreview();
  }

  String _wanted = '';

  Future<void> _loadPreview() async {
    final birth = birthOf(d, use24h: use24h);
    final key = jsonEncode(birth);
    if (key == _wanted) return;
    _wanted = key;
    setState(() => _preview = null);
    if (birth == null) return;
    try {
      final result = await ref.read(apiProvider).preview(birth);
      if (mounted && _wanted == key) setState(() => _preview = result);
    } catch (error) {
      if (mounted && _wanted == key) setState(() => _serverError = context.message(error));
    }
  }

  bool _valid(int s) => switch (s) {
    0 => '${d['name']}'.trim().isNotEmpty && birthOf(d, use24h: use24h) != null,
    2 => !questions.any((q) => _tooShort((q as Map)['text'])),
    3 => d['consent_age'] == true && d['consent_storage'] == true,
    _ => true,
  };

  /// A question that was started but is too short to be sent: it would be dropped without a word.
  bool _tooShort(Object? text) => '$text'.trim().isNotEmpty && '$text'.trim().length < 3;

  /// Scrolls to the first thing that stops this step.
  void _showFirstProblem() {
    if (step == 2) return showProblem(_questionKey);
    if (step == 3) return showProblem(_consentKey);
    if ('${d['name']}'.trim().isEmpty) {
      _nameFocus.requestFocus();
      return showProblem(_nameKey);
    }
    if (parseDate('${d['day']}', '${d['month']}', '${d['year']}') == null) return showProblem(_dateKey);
    if (d['time_accuracy'] != 'unknown' && timeOf(d, use24h: use24h) == null) {
      return showProblem(_timeKey);
    }
    showProblem(_placeKey);
  }

  Future<void> _forward() async {
    if (!_valid(step)) {
      setState(() => _showErrors = true);
      _showFirstProblem();
      return;
    }
    if (step < 3) {
      _toStep(step + 1);
      return;
    }
    setState(() => _sending = true);
    final api = ref.read(apiProvider), prefs = ref.read(prefsProvider);
    try {
      final id = await api.createKundli(requestOf(d, use24h: use24h));
      // keep the person for the next kundli; consents are asked again
      final people = (jsonDecode(prefs.getString('people') ?? '[]') as List).cast<Map<String, dynamic>>()
        // a namesake born on another day or elsewhere is another person
        ..removeWhere((p) => samePerson(p, d))
        ..add({...d, 'report_date': null, 'consent_age': false, 'consent_storage': false});
      await api.keep('people', jsonEncode(people)); // the kundli exists: a full device must not look like a failure
      if (api.signedIn) {
        final profile = requestOf(d, use24h: use24h)
          ..removeWhere((k, _) => k == 'lang' || k == 'report_date' || k.startsWith('consent'));
        // the kundli already exists: a failed profile save must not look like a failed kundli
        await api.saveProfile(profile).catchError((Object _) {});
      }
      await prefs.remove('draft');
      // the finished form is replaced in the history: Back from the kundli does not reopen it
      if (mounted) Router.neglect(context, () => context.go('/progress/$id'));
    } catch (error) {
      if (mounted) {
        setState(() {
          _sending = false;
          _serverError = context.message(error);
        });
      }
    }
  }

  Widget _field(
    String key,
    String label, {
    Map<String, dynamic>? target,
    int? maxLength,
    String? error,
    TextInputType? keyboard,
    double? width,
    bool raised = false,
    FocusNode? focus,
    String? hint,
    Widget? suffix,
  }) => SizedBox(
    width: width,
    child: TextFormField(
      key: ValueKey('$key$_version'),
      initialValue: '${(target ?? d)[key] ?? ''}',
      focusNode: focus,
      maxLength: maxLength,
      keyboardType: keyboard,
      decoration: InputDecoration(
        labelText: label,
        errorText: error,
        hintText: hint,
        suffixIcon: suffix,
        counterText: '',
        // the small label above the box fits a narrow field; the large one inside it was cut off
        floatingLabelBehavior: raised ? FloatingLabelBehavior.always : null,
      ),
      onChanged: (v) =>
          _set(() => (target ?? d)[key] = v, birth: const ['day', 'month', 'year', 'hour', 'minute'].contains(key)),
    ),
  );

  Widget _choice<T>(List<T> options, T? selected, String Function(T) label, void Function(T) pick) => Wrap(
    spacing: 8,
    runSpacing: 8,
    children: [
      for (final o in options)
        ChoiceChip(label: Text(label(o)), selected: o == selected, onSelected: (_) => _set(() => pick(o), birth: true)),
    ],
  );

  Widget _many(List<String> options, List<dynamic> selected) => Wrap(
    spacing: 8,
    runSpacing: 8,
    children: [
      for (final o in options)
        FilterChip(
          label: Text(lookup(context.l, o)),
          selected: selected.contains(o),
          onSelected: (on) => _set(() => on ? selected.add(o) : selected.remove(o)),
        ),
    ],
  );

  Widget _gap(String? heading) => Padding(
    padding: const EdgeInsets.only(top: 20, bottom: 8),
    child: heading == null ? const SizedBox() : Text(heading, style: context.text.titleSmall),
  );

  List<Widget> _birthStep() {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    final use24 = ref.watch(settingsProvider).use24h;
    final date = parseDate('${d['day']}', '${d['month']}', '${d['year']}');
    if (adoptClock(d, use24h: use24)) _version++; // the setting was changed since the hour was typed
    final time = timeOf(d, use24h: use24);
    final half = halfMissing(d, use24h: use24);
    final dateTyped = '${d['year']}'.length >= 4;
    final options = (_preview?['options'] as List?)?.cast<Map<String, dynamic>>() ?? const [];
    return [
      KeyedSubtree(
        key: _nameKey,
        child: _field(
          'name',
          l.fullName,
          maxLength: 100,
          focus: _nameFocus,
          error: _showErrors && '${d['name']}'.trim().isEmpty ? l.required : null,
        ),
      ),
      _gap(l.gender),
      _choice<String?>(
        ['male', 'female', null],
        d['gender'] as String?,
        (g) => g == 'male'
            ? l.male
            : g == 'female'
            ? l.female
            : l.preferNot,
        (g) => d['gender'] = g,
      ),
      KeyedSubtree(key: _dateKey, child: _gap(l.birthDate)),
      Wrap(
        spacing: 8,
        runSpacing: 8,
        crossAxisAlignment: WrapCrossAlignment.center,
        children: [
          _field(
            'day',
            l.day,
            width: MediaQuery.textScalerOf(context).scale(80),
            maxLength: 2,
            keyboard: TextInputType.number,
            raised: true,
          ),
          _field(
            'month',
            l.month,
            width: MediaQuery.textScalerOf(context).scale(80),
            maxLength: 2,
            keyboard: TextInputType.number,
            raised: true,
          ),
          Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Flexible(
                child: _field(
                  'year',
                  l.year,
                  width: MediaQuery.textScalerOf(context).scale(100),
                  maxLength: 4,
                  keyboard: TextInputType.number,
                  raised: true,
                ),
              ),
              IconButton(
                tooltip: l.pickDate,
                icon: const Icon(Icons.calendar_month),
                onPressed: () async {
                  final picked = await showDatePicker(
                    context: context,
                    initialDate: date == null ? DateTime(1990) : DateTime.parse(date),
                    firstDate: DateTime(1850),
                    lastDate: DateTime.now(),
                    initialDatePickerMode: DatePickerMode.year,
                  );
                  if (picked != null) {
                    _set(() {
                      d['day'] = digits(picked.day, lang);
                      d['month'] = digits(picked.month, lang);
                      d['year'] = digits(picked.year, lang);
                      _version++;
                    }, birth: true);
                  }
                },
              ),
            ],
          ),
        ],
      ),
      if (date == null && (dateTyped || _showErrors))
        _warning(yearOutOfRange('${d['year']}') ? l.date_out_of_range : l.badDate),
      _gap(l.timeAccuracy),
      _choice<String>(
        ['exact', 'approximate_15min', 'unknown'],
        d['time_accuracy'] as String,
        (v) => v == 'exact'
            ? l.accExact
            : v == 'unknown'
            ? l.accUnknown
            : l.accApprox,
        (v) => d['time_accuracy'] = v,
      ),
      if (d['time_accuracy'] != 'unknown') ...[
        KeyedSubtree(key: _timeKey, child: _gap(l.birthTime)),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          crossAxisAlignment: WrapCrossAlignment.center,
          children: [
            _field('hour', l.hour, width: 90, maxLength: 2, keyboard: TextInputType.number),
            _field('minute', l.minute, width: 90, maxLength: 2, keyboard: TextInputType.number),
            if (!use24) _choice<bool>([false, true], d['pm'] as bool?, (v) => v ? l.pm : l.am, (v) => d['pm'] = v),
          ],
        ),
        if (time == null && ('${d['minute']}'.length >= 2 || _showErrors)) _warning(half ? l.chooseAmPm : l.badTime),
      ],
      _gap(null),
      PlaceField(
        key: _placeKey,
        initial: d['place'] as Map<String, dynamic>?,
        errorText: _showErrors && d['place'] == null ? l.needLagna : null,
        onSelected: (p) => _set(() {
          d['place'] = p;
          d['time_standard'] = null;
        }, birth: true),
      ),
      if (_preview != null) ...[
        if (options.length > 1) ...[
          _gap(l.timeStandardAsk),
          _choice<String>(
            [for (final o in options) o['id'] as String],
            _preview!['time_standard'] as String,
            (id) => lookup(l, 'std_$id'),
            (id) => d['time_standard'] = id,
          ),
        ],
        Card(
          child: ListTile(
            leading: Icon(Icons.brightness_high, color: context.tokens.primary),
            title: Text(
              _preview!['time_unknown'] == true
                  ? '${term('terms', 'moon_sign', lang)}: ${signName(_preview!['moon_sign'] as int, lang)}'
                  : l.yourLagna(
                      signName(_preview!['lagna_sign'] as int, lang),
                      digits((_preview!['lagna_degree'] as num).toStringAsFixed(2), lang),
                    ),
              style: context.text.titleMedium,
            ),
            subtitle: switch (timeNote(context, _preview!) ?? (_preview!['near_border'] == true ? l.checkTime : null)) {
              final note? => Text(note),
              null => null,
            },
          ),
        ),
      ],
    ];
  }

  Widget _warning(String message) => Padding(
    padding: const EdgeInsets.only(top: 6),
    child: Semantics(
      liveRegion: true,
      child: Row(
        children: [
          Icon(Icons.info_outline, size: 20, color: context.tokens.attention),
          const SizedBox(width: 8),
          Expanded(
            child: Text(message, style: TextStyle(color: context.tokens.attention)),
          ),
        ],
      ),
    ),
  );

  List<Widget> _workStep() {
    final l = context.l;
    final lang = ref.watch(settingsProvider).lang;
    Widget slider(String key, int min, int max, String Function(String) label) => Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(label(digits(karma[key] as int? ?? min, lang))),
        Slider(
          value: (karma[key] as int? ?? min).toDouble(),
          min: min.toDouble(),
          max: max.toDouble(),
          divisions: max - min,
          label: digits(karma[key] as int? ?? min, lang),
          onChanged: (v) => _set(() => karma[key] = v.round()),
        ),
      ],
    );
    return [
      Text(l.whyWork),
      _gap(l.mainActivity),
      _choice<String>(_activities, karma['activity'] as String, (a) => lookup(l, a), (a) => karma['activity'] = a),
      _gap(null),
      _field('job_title', l.jobTitle, target: karma, maxLength: 100),
      _gap(null),
      slider('hours_per_day', 0, 16, l.hoursPerDay),
      slider('days_per_week', 1, 7, l.daysPerWeek),
      slider('experience_years', 0, 40, l.workExperience),
      _field('responsibilities', l.responsibilities, target: karma, maxLength: 300),
      _gap(l.otherActivities),
      _many(_others, karma['other_activities'] as List),
      _gap(l.goals),
      _many(_goals, karma['goals'] as List),
      _gap(null),
      _field('goals_text', l.goalsText, target: karma, maxLength: 300),
      _gap(null),
      _field(
        'wake_time',
        l.wakeTime,
        target: karma,
        maxLength: 5,
        hint: digits('06:30', lang),
        keyboard: TextInputType.datetime,
        suffix: IconButton(tooltip: l.pickTime, icon: const Icon(Icons.schedule), onPressed: _pickWakeTime),
      ),
      _gap(l.exercise),
      _choice<String>(_habits, karma['exercise'] as String, (h) => lookup(l, 'habit_$h'), (h) => karma['exercise'] = h),
      _gap(l.meditation),
      _choice<String>(
        _habits,
        karma['meditation'] as String,
        (h) => lookup(l, 'habit_$h'),
        (h) => karma['meditation'] = h,
      ),
      ..._trackFields(),
    ];
  }

  Future<void> _pickWakeTime() async {
    final typed = parseTime(
      '${karma['wake_time']}'.split(':').first,
      '${karma['wake_time']}'.split(':').last,
    )?.split(':').map(int.parse).toList();
    final picked = await showTimePicker(
      context: context,
      initialTime: typed == null ? const TimeOfDay(hour: 6, minute: 0) : TimeOfDay(hour: typed[0], minute: typed[1]),
    );
    if (picked == null || !mounted) return;
    _set(() {
      karma['wake_time'] = '${'${picked.hour}'.padLeft(2, '0')}:${'${picked.minute}'.padLeft(2, '0')}';
      _version++;
    });
  }

  /// The person's track record, all optional: it changes how a demanding period is worded, never the calculation.
  List<Widget> _trackFields() {
    final l = context.l;
    final track = karma['track'] as Map? ?? const {};
    void put(String key, Object? value) =>
        karma['track'] = <String, dynamic>{...track.cast<String, dynamic>(), key: value};
    Widget one(String key, Map<String, String> options) => _choice<String>(
      options.keys.toList(),
      track[key] as String?,
      (o) => options[o]!,
      (o) => put(key, track[key] == o ? null : o),
    );
    final systems = (track['systems'] as List? ?? const []).cast<String>();
    final systemNames = {
      'savings': l.karmaTrackSavings,
      'written_records': l.karmaTrackRecords,
      'fixed_routine': l.karmaTrackRoutine,
      'risk_limit': l.karmaTrackRiskLimit,
      'mentor': l.karmaTrackMentor,
    };
    final fields = <Widget>[
      TextFormField(
        key: ValueKey('track_years$_version'),
        initialValue: '${track['years_in_field'] ?? ''}',
        maxLength: 2,
        keyboardType: TextInputType.number,
        decoration: InputDecoration(labelText: l.karmaTrackYears, counterText: ''),
        onChanged: (v) {
          final years = int.tryParse(westernDigits(v.trim()));
          _set(() => put('years_in_field', years != null && years >= 0 && years <= 60 ? years : null));
        },
      ),
      _gap(l.karmaTrackResults),
      one('past_results', {'good': l.karmaTrackGood, 'mixed': l.karmaTrackMixed, 'poor': l.karmaTrackPoor}),
      _gap(l.karmaTrackSystems),
      Wrap(
        spacing: 8,
        runSpacing: 8,
        children: [
          for (final MapEntry(:key, :value) in systemNames.entries)
            FilterChip(
              label: Text(value),
              selected: systems.contains(key),
              onSelected: (on) =>
                  _set(() => put('systems', on ? [...systems, key] : systems.where((s) => s != key).toList())),
            ),
        ],
      ),
      _gap(l.karmaTrackHardTimes),
      one('hard_times', {
        'recovered_stronger': l.karmaTrackStronger,
        'recovered': l.karmaTrackRecovered,
        'still_recovering': l.karmaTrackRecovering,
        'none_yet': l.karmaTrackNoneYet,
      }),
      _gap(null),
      TextFormField(
        key: ValueKey('track_note$_version'),
        initialValue: '${track['hard_times_note'] ?? ''}',
        maxLength: 300,
        decoration: InputDecoration(labelText: l.karmaTrackNote, counterText: ''),
        onChanged: (v) => _set(() => put('hard_times_note', v)),
      ),
    ];
    return [
      _gap(null),
      Fold(
        title: l.karmaTrackTitle,
        initiallyExpanded: track.isNotEmpty,
        child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: fields),
      ),
    ];
  }

  List<Widget> _questionStep() {
    final l = context.l;
    void add(String text, String category) => _set(() {
      questions.add({'category': category, 'text': text});
      _version++;
    });
    final examples = [
      (l.ex1, 'career'),
      (l.ex2, 'money'),
      (l.ex3, 'education'),
      (l.ex4, 'family'),
      (l.ex5, 'marriage'),
      (l.ex6, 'business'),
    ];
    return [
      Text(l.questionsHelp),
      for (var i = 0; i < questions.length; i++)
        Card(
          key: ValueKey('q$i-$_version'),
          child: Padding(
            key: _showErrors && i == questions.indexWhere((q) => _tooShort((q as Map)['text'])) ? _questionKey : null,
            padding: const EdgeInsets.all(12),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                _choice<String>(
                  _categories,
                  (questions[i] as Map)['category'] as String,
                  (c) => lookup(l, 'cat_$c'),
                  (c) => (questions[i] as Map)['category'] = c,
                ),
                const SizedBox(height: 12),
                TextFormField(
                  buildCounter: localCounter,
                  initialValue: (questions[i] as Map)['text'] as String,
                  maxLength: 300,
                  minLines: 2,
                  maxLines: 4,
                  decoration: InputDecoration(
                    labelText: l.yourQuestion,
                    errorText: _showErrors && _tooShort((questions[i] as Map)['text']) ? l.questionTooShort : null,
                  ),
                  onChanged: (v) => _set(() => (questions[i] as Map)['text'] = v),
                ),
                Align(
                  alignment: AlignmentDirectional.centerEnd,
                  child: TextButton.icon(
                    onPressed: () => _set(() {
                      questions.removeAt(i);
                      _version++;
                    }),
                    icon: const Icon(Icons.delete_outline),
                    label: Text(l.remove),
                  ),
                ),
              ],
            ),
          ),
        ),
      if (questions.length < (ref.watch(metaProvider).value?['max_questions'] as int? ?? 5)) ...[
        const SizedBox(height: 8),
        OutlinedButton.icon(onPressed: () => add('', 'other'), icon: const Icon(Icons.add), label: Text(l.addQuestion)),
        _gap(l.examples),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: [
            for (final (text, category) in examples)
              OutlinedButton(onPressed: () => add(text, category), child: Text(text)),
          ],
        ),
      ],
    ];
  }

  List<Widget> _consentStep() {
    final l = context.l;
    Widget box(String key, String label) => CheckboxListTile(
      contentPadding: EdgeInsets.zero,
      controlAffinity: ListTileControlAffinity.leading,
      value: d[key] as bool,
      title: Text(label),
      onChanged: (v) => _set(() => d[key] = v ?? false),
    );
    return [
      _gap(l.reportLanguage),
      _choice<String>(languages.keys.toList(), d['lang'] as String, (x) => languages[x]!, (x) => d['lang'] = x),
      _gap(l.reportDate),
      Wrap(
        spacing: 8,
        crossAxisAlignment: WrapCrossAlignment.center,
        children: [
          OutlinedButton.icon(
            icon: const Icon(Icons.event),
            label: Text(
              d['report_date'] == null ? l.today : formatDate(d['report_date'] as String, d['lang'] as String),
            ),
            onPressed: () async {
              final now = DateTime.now();
              final picked = await showDatePicker(
                context: context,
                initialDate: DateTime.tryParse('${d['report_date']}') ?? now,
                firstDate: DateTime(1900),
                lastDate: DateTime(2100, 12, 31),
              );
              if (picked != null) _set(() => d['report_date'] = picked.toIso8601String().substring(0, 10));
            },
          ),
          if (d['report_date'] != null)
            TextButton(onPressed: () => _set(() => d['report_date'] = null), child: Text(l.today)),
        ],
      ),
      _gap(null),
      KeyedSubtree(key: _consentKey, child: box('consent_age', l.consentAge)),
      box('consent_storage', l.consentStore),
      Align(
        alignment: AlignmentDirectional.centerStart,
        child: TextButton(onPressed: () => context.push('/privacy'), child: Text(l.privacyNotice)),
      ),
      box('consent_improve', l.consentImprove),
      _gap(null),
      Text(l.disclaimer, style: context.text.bodySmall),
      if (_showErrors && !_valid(3)) _warning(l.needBoxes),
    ];
  }

  @override
  Widget build(BuildContext context) {
    final l = context.l;
    if (_sending) return Shell(child: PageBody(children: [const Stages(done: 1)]));
    final titles = [l.stepBirth, l.stepWork, l.stepQuestions, l.stepGenerate];
    final canPop = step == 0 && Navigator.canPop(context);
    // system Back goes one step back, like the button below
    void back() => step > 0
        ? _toStep(step - 1)
        : Navigator.canPop(context)
        ? Navigator.pop(context)
        : context.go('/');
    final page = Shell(
      handlesBack: false,
      title: titles[step],
      child: Column(
        children: [
          Semantics(
            label: '${step + 1} / 4',
            child: LinearProgressIndicator(value: (step + 1) / 4, minHeight: 6),
          ),
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 8, 16, 0),
            child: ExcludeSemantics(
              child: Text(
                (step == 1 || step == 2 ? l.stepOptional : l.stepOf)(
                  digits(step + 1, ref.watch(settingsProvider).lang),
                  digits(4, ref.watch(settingsProvider).lang),
                ),
                style: context.text.bodySmall,
                textAlign: TextAlign.center,
              ),
            ),
          ),
          Expanded(
            child: PageBody(
              controller: _scroll,
              maxWidth: 700,
              children: [
                ...switch (step) {
                  0 => _birthStep(),
                  1 => _workStep(),
                  2 => _questionStep(),
                  _ => _consentStep(),
                },
                if (_serverError != null) _warning(_serverError!),
              ],
            ),
          ),
          if (_showErrors && !_valid(step) && step != 3)
            Padding(padding: const EdgeInsets.symmetric(horizontal: 16), child: _warning(l.fixHighlighted)),
          Padding(
            padding: const EdgeInsets.all(12),
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 700),
              child: Row(
                children: [
                  OutlinedButton(onPressed: back, child: Text(l.back)),
                  const SizedBox(width: 12),
                  Expanded(
                    child: FilledButton(onPressed: _forward, child: Text(step == 3 ? l.generate : l.next)),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
    return PopScope(
      canPop: canPop,
      onPopInvokedWithResult: (popped, _) {
        if (!popped) back();
      },
      child: page,
    );
  }
}
