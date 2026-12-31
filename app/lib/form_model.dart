import 'names.dart';

/// Pure functions behind the four-step form, so they can be unit tested.

/// True when a four-digit year is outside the years the engine can calculate.
bool yearOutOfRange(String year) {
  final y = int.tryParse(westernDigits(year.trim()));
  return year.trim().length == 4 && y != null && (y < 1850 || y > 2149);
}

/// Returns YYYY-MM-DD, or null when the typed day-month-year is not a real past date from 1850 on.
String? parseDate(String day, String month, String year, {DateTime? today}) {
  final d = int.tryParse(westernDigits(day.trim()));
  final m = int.tryParse(westernDigits(month.trim()));
  final y = int.tryParse(westernDigits(year.trim()));
  if (d == null || m == null || y == null || y < 1850) return null;
  final date = DateTime.utc(y, m, d);
  if (date.day != d || date.month != m || date.isAfter(today ?? DateTime.now())) return null;
  return '${y.toString().padLeft(4, '0')}-${m.toString().padLeft(2, '0')}-${d.toString().padLeft(2, '0')}';
}

/// Returns HH:MM (24 hour), or null. With [pm] set, the hour is read on a 12 hour clock: 12 AM is midnight.
String? parseTime(String hour, String minute, {bool? pm}) {
  var h = int.tryParse(westernDigits(hour.trim()));
  final m = int.tryParse(westernDigits(minute.trim()));
  if (h == null || m == null || m < 0 || m > 59) return null;
  if (pm == null) {
    if (h < 0 || h > 23) return null;
  } else {
    if (h < 1 || h > 12) return null;
    h = h % 12 + (pm ? 12 : 0);
  }
  return '${h.toString().padLeft(2, '0')}:${m.toString().padLeft(2, '0')}';
}

Map<String, dynamic> emptyDraft(String lang) => {
  'name': '',
  'gender': null,
  'day': '',
  'month': '',
  'year': '',
  'hour': '',
  'minute': '',
  'pm': null, // chosen by the person: a guessed AM makes a wrong chart
  'time_accuracy': 'exact',
  'place': null,
  'time_standard': null,
  'karma': {
    'activity': 'job_private',
    'job_title': '',
    'hours_per_day': 8,
    'days_per_week': 6,
    'experience_years': 0,
    'responsibilities': '',
    'other_activities': <String>[],
    'goals': <String>[],
    'goals_text': '',
    'wake_time': '',
    'exercise': 'none',
    'meditation': 'none',
  },
  'questions': <Map<String, dynamic>>[],
  'lang': lang,
  'report_date': null,
  'consent_age': false,
  'consent_storage': false,
  'consent_improve': false,
};

/// Whether the hour of this draft was typed on a 24 hour clock. A draft saved before this was noted tells it by the
/// hour itself, where it can.
bool _typedIn24h(Map<String, dynamic> draft, bool use24h) {
  if (draft['h24'] is bool) return draft['h24'] as bool;
  final hour = int.tryParse(westernDigits('${draft['hour']}'.trim()));
  if (hour == null) return use24h;
  return hour == 0 || hour > 12;
}

/// Brings the hour of a draft to the clock now chosen in the settings, keeping the time itself. True when what is
/// shown has changed.
bool adoptClock(Map<String, dynamic> draft, {required bool use24h}) {
  final was = _typedIn24h(draft, use24h);
  draft['h24'] = use24h;
  if (was == use24h) return false;
  final pm = draft['pm'] as bool?;
  if (!was && pm == null) return false; // nothing is known yet about the half of the day
  final hour = '${draft['hour']}'.trim();
  final time = parseTime(hour, '0', pm: was ? null : pm);
  if (time == null) return false;
  final h = int.parse(time.substring(0, 2));
  draft['hour'] = '${use24h ? h : (h % 12 == 0 ? 12 : h % 12)}';
  draft['pm'] = h >= 12;
  return true;
}

/// The birth time of a draft as HH:MM, or null while it is missing, wrong, or without its AM or PM.
String? timeOf(Map<String, dynamic> draft, {required bool use24h}) {
  final in24h = _typedIn24h(draft, use24h);
  final pm = draft['pm'] as bool?;
  if (!in24h && pm == null) return null;
  return parseTime('${draft['hour']}', '${draft['minute']}', pm: in24h ? null : pm);
}

/// True when the numbers of the time are right and only AM or PM is missing.
bool halfMissing(Map<String, dynamic> draft, {required bool use24h}) =>
    !_typedIn24h(draft, use24h) &&
    draft['pm'] == null &&
    parseTime('${draft['hour']}', '${draft['minute']}', pm: false) != null;

/// The API birth object, or null while a needed value is missing.
Map<String, dynamic>? birthOf(Map<String, dynamic> draft, {required bool use24h}) {
  final date = parseDate('${draft['day']}', '${draft['month']}', '${draft['year']}');
  final unknown = draft['time_accuracy'] == 'unknown';
  final time = unknown ? '12:00' : timeOf(draft, use24h: use24h);
  final place = draft['place'] as Map?;
  if (date == null || time == null || place == null) return null;
  return {
    'birth_date': date,
    'birth_time': time,
    'time_accuracy': draft['time_accuracy'],
    'place_name': place['name'],
    'latitude': place['latitude'],
    'longitude': place['longitude'],
    if ('${place['country'] ?? ''}'.length == 2) 'country': place['country'],
    if (draft['time_standard'] != null) 'time_standard': draft['time_standard'],
  };
}

Map<String, dynamic> requestOf(Map<String, dynamic> draft, {required bool use24h}) => {
  'name': '${draft['name']}'.trim(),
  'gender': draft['gender'],
  'birth': birthOf(draft, use24h: use24h),
  'karma': draft['karma'],
  'questions': [
    for (final q in draft['questions'] as List)
      if ('${(q as Map)['text']}'.trim().length >= 3) {'category': q['category'], 'text': '${q['text']}'.trim()},
  ],
  'lang': draft['lang'],
  if (draft['report_date'] != null) 'report_date': draft['report_date'],
  'consent_age': draft['consent_age'],
  'consent_storage': draft['consent_storage'],
  'consent_improve': draft['consent_improve'],
};

/// A profile saved in the account, turned back into form values.
Map<String, dynamic> draftFromProfile(Map<String, dynamic> profile, String lang, {required bool use24h}) {
  final birth = profile['birth'] as Map<String, dynamic>;
  final date = (birth['birth_date'] as String).split('-').map(int.parse).toList();
  final time = (birth['birth_time'] as String).split(':').map(int.parse).toList();
  return emptyDraft(lang)..addAll({
    'name': profile['name'],
    'gender': profile['gender'],
    'year': '${date[0]}',
    'month': '${date[1]}',
    'day': '${date[2]}',
    'hour': '${use24h ? time[0] : (time[0] % 12 == 0 ? 12 : time[0] % 12)}',
    'minute': time[1].toString().padLeft(2, '0'),
    'pm': time[0] >= 12,
    'h24': use24h,
    'time_accuracy': birth['time_accuracy'],
    'place': {
      'name': birth['place_name'],
      'latitude': birth['latitude'],
      'longitude': birth['longitude'],
      'country': birth['country'],
    },
    'time_standard': birth['time_standard'],
    'karma': profile['karma'],
    'questions': profile['questions'],
  });
}

/// Who a saved person is: two entries are one person only with the same name, birth date and place. The time is left
/// out, so that a corrected birth time does not make a second person.
String personKey(Map<String, dynamic> draft) {
  final place = draft['place'] as Map?;
  String at(Object? v) => v is num ? v.toStringAsFixed(3) : '';
  return '${'${draft['name']}'.trim()}|${parseDate('${draft['day']}', '${draft['month']}', '${draft['year']}')}|'
      '${at(place?['latitude'])},${at(place?['longitude'])}';
}

bool samePerson(Map<String, dynamic> a, Map<String, dynamic> b) => personKey(a) == personKey(b);

/// [personKey] of an account profile or of a request to save one.
String profileKey(Map<String, dynamic> profile) => personKey(
  draftFromProfile({'karma': <String, dynamic>{}, 'questions': <dynamic>[], ...profile}, 'en', use24h: true),
);
