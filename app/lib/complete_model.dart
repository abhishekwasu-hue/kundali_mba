/// The optional details of the complete patrika (change order 18, C1 and C4.7): the values of the form and the
/// `complete` object of a saved profile. Numbers are kept as typed until the object is made.
library;

import 'names.dart';

const completeEventKinds = [
  'first_job',
  'job_change',
  'marriage',
  'move_abroad',
  'child_birth',
  'business_start',
  'property',
];
const completeMaxRows = 5;

const _texts = ['education', 'profession', 'current_role', 'country', 'spouse_profession'];
const _numbers = {'experience_years': (0, 60), 'children_count': (0, 15), 'trading_years': (0, 60)};
const _choices = ['employer_type', 'abroad', 'marital_status', 'trading'];
const _compareNumbers = {
  'lagna_degree': (0, 29),
  'balance_years': (0, 20),
  'balance_months': (0, 11),
  'balance_days': (0, 31),
};

String _typed(Object? v) => v == null ? '' : '$v';

/// Form values from a saved `complete` object (or an empty form).
Map<String, dynamic> completeForm(Object? saved) {
  final s = (saved as Map?) ?? const {};
  final business = (s['family_business'] as Map?) ?? const {};
  final compare = (s['compare'] as Map?) ?? const {};
  return {
    for (final k in _texts) k: _typed(s[k]),
    for (final k in _numbers.keys) k: _typed(s[k]),
    for (final k in _choices) k: s[k],
    'business_kind': _typed(business['kind']),
    'business_run_by': _typed(business['run_by']),
    'business_wish': business['wish'],
    'children_birth_years': (s['children_birth_years'] as List? ?? const []).join(', '),
    'events': [
      for (final e in (s['events'] as List? ?? const []).cast<Map>())
        {'kind': e['kind'], 'month': '${e['month']}', 'year': '${e['year']}'},
    ],
    'questions': [...(s['questions'] as List? ?? const [])],
    'lagna_sign': compare['lagna_sign'],
    'moon_nakshatra': compare['moon_nakshatra'],
    'balance_lord': compare['balance_lord'],
    // the server fills the three balance numbers with zero: shown empty, as they were typed
    for (final k in _compareNumbers.keys) k: k != 'lagna_degree' && compare[k] == 0 ? '' : _typed(compare[k]),
  };
}

String _clean(Object? v) => westernDigits('${v ?? ''}'.trim());

int? _whole(Object? v, int min, int max) {
  final n = int.tryParse(_clean(v));
  return n != null && n >= min && n <= max ? n : null;
}

double? _degree(Object? v) {
  final n = double.tryParse(_clean(v));
  return n != null && n >= 0 && n < 30 ? n : null;
}

/// The years of the children, or null when one of them is not a year.
List<int>? _years(Object? v) {
  final parts = _clean(v).split(RegExp(r'[\s,;]+')).where((p) => p.isNotEmpty).toList();
  final years = [for (final p in parts) _whole(p, 1850, 2149)];
  return years.length > 15 || years.contains(null) ? null : years.cast<int>();
}

/// The names of the form values that are filled in but cannot be used; 'events' stands for any row of the past events
/// and 'balance_lord' for a balance without its planet.
Set<String> completeProblems(Map<String, dynamic> f) => {
  for (final MapEntry(:key, value: (min, max)) in _numbers.entries)
    if (_clean(f[key]).isNotEmpty && _whole(f[key], min, max) == null) key,
  for (final MapEntry(:key, value: (min, max)) in _compareNumbers.entries)
    if (_clean(f[key]).isNotEmpty && (key == 'lagna_degree' ? _degree(f[key]) : _whole(f[key], min, max)) == null) key,
  if (_years(f['children_birth_years']) == null) 'children_birth_years',
  if ((f['events'] as List).cast<Map>().any(
    (e) => _whole(e['month'], 1, 12) == null || _whole(e['year'], 1850, 2149) == null,
  ))
    'events',
  if (f['balance_lord'] == null &&
      const ['balance_years', 'balance_months', 'balance_days'].any((k) => _clean(f[k]).isNotEmpty))
    'balance_lord',
};

/// The `complete` object of the profile, with only what was filled in; null when nothing was.
/// Call it on a form without [completeProblems].
Map<String, dynamic>? completeOf(Map<String, dynamic> f) {
  String text(String k) => '${f[k] ?? ''}'.trim();
  final business = {
    if (text('business_kind').isNotEmpty) 'kind': text('business_kind'),
    if (text('business_run_by').isNotEmpty) 'run_by': text('business_run_by'),
    'wish': ?f['business_wish'],
  };
  final compare = {
    'lagna_sign': ?f['lagna_sign'],
    'lagna_degree': ?_degree(f['lagna_degree']),
    'moon_nakshatra': ?f['moon_nakshatra'],
    if (f['balance_lord'] != null) ...{
      'balance_lord': f['balance_lord'],
      for (final k in const ['balance_years', 'balance_months', 'balance_days'])
        k: _whole(f[k], 0, _compareNumbers[k]!.$2) ?? 0,
    },
  };
  final years = _years(f['children_birth_years']) ?? const <int>[];
  final events = [
    for (final e in (f['events'] as List).cast<Map>())
      {'kind': e['kind'], 'year': _whole(e['year'], 1850, 2149), 'month': _whole(e['month'], 1, 12)},
  ];
  final questions = [
    for (final q in f['questions'] as List)
      if ('$q'.trim().isNotEmpty) '$q'.trim(),
  ];
  final out = <String, dynamic>{
    for (final k in _texts)
      if (text(k).isNotEmpty) k: text(k),
    for (final MapEntry(:key, value: (min, max)) in _numbers.entries) key: ?_whole(f[key], min, max),
    for (final k in _choices) k: ?f[k],
    if (business.isNotEmpty) 'family_business': business,
    if (years.isNotEmpty) 'children_birth_years': years,
    if (events.isNotEmpty) 'events': events,
    if (questions.isNotEmpty) 'questions': questions,
    if (compare.isNotEmpty) 'compare': compare,
  };
  return out.isEmpty ? null : out;
}

/// What a profile PUT accepts, taken from a profile as the server lists it.
Map<String, dynamic> profileBody(Map<String, dynamic> profile) => {
  for (final k in const [
    'name',
    'gender',
    'birth',
    'karma',
    'questions',
    'relation',
    'permission_confirmed',
    'daily_horoscope',
    'complete',
  ])
    if (profile.containsKey(k)) k: profile[k],
};
