import 'package:flutter_test/flutter_test.dart';
import 'package:kundli/charts/charts.dart';
import 'package:kundli/form_model.dart';
import 'package:kundli/names.dart';
import 'package:kundli/theme.dart';
import 'package:material_ui/material_ui.dart';

void main() {
  test('dates are day-month-year and impossible dates are refused', () {
    final today = DateTime(2026, 12, 22);
    expect(parseDate('29', '2', '1992', today: today), '1992-02-29');
    expect(parseDate('29', '2', '1990', today: today), isNull);
    expect(parseDate('31', '4', '1990', today: today), isNull);
    expect(parseDate('२३', '३', '१९८९', today: today), '1989-03-23');
    expect(parseDate('1', '1', '1849', today: today), isNull);
    expect(parseDate('1', '1', '2027', today: today), isNull);
  });

  test('midnight and noon on a 12 hour clock', () {
    expect(parseTime('12', '00', pm: false), '00:00');
    expect(parseTime('12', '00', pm: true), '12:00');
    expect(parseTime('7', '45', pm: true), '19:45');
    expect(parseTime('0', '00'), '00:00');
    expect(parseTime('13', '00', pm: false), isNull);
    expect(parseTime('24', '00'), isNull);
    expect(parseTime('०७', '४५'), '07:45');
  });

  test('the request needs a place and keeps only written questions', () {
    final draft = emptyDraft('mr')
      ..addAll({
        'name': ' स्नेहा ',
        'day': '23',
        'month': '3',
        'year': '1989',
        'hour': '7',
        'minute': '45',
        'pm': false,
      });
    expect(birthOf(draft, use24h: false), isNull);
    draft['place'] = {'name': 'Pune', 'latitude': 18.52, 'longitude': 73.86};
    (draft['questions'] as List).addAll(<Map<String, dynamic>>[
      {'category': 'career', 'text': '  '},
      {'category': 'money', 'text': 'बचत कशी वाढेल?'},
    ]);
    final request = requestOf(draft, use24h: false);
    expect(request['name'], 'स्नेहा');
    expect((request['birth'] as Map)['birth_time'], '07:45');
    expect(request['questions'], hasLength(1));
    draft['time_accuracy'] = 'unknown';
    expect(birthOf(draft, use24h: false)!['birth_time'], '12:00');
  });

  test('text colours meet WCAG AA', () {
    for (final t in [Tokens.dark, Tokens.light]) {
      for (final background in [...t.background, t.surface]) {
        for (final ink in [t.text, t.textMuted, t.primaryInk, t.teal, t.strength, t.attention]) {
          expect(contrast(ink, background), greaterThanOrEqualTo(4.5), reason: '$ink on $background');
        }
        // the saffron primary is used for fills, icons and chart lines, never for body text
        expect(contrast(t.primary, background), greaterThanOrEqualTo(2.8));
      }
      expect(contrast(onPrimary, t.primary), greaterThanOrEqualTo(4.5));
    }
  });

  test('text on every container of the scheme meets WCAG AA', () {
    for (final brightness in Brightness.values) {
      final s = buildScheme(brightness);
      for (final (ink, background) in [
        (s.onPrimaryContainer, s.primaryContainer),
        (s.onSecondaryContainer, s.secondaryContainer),
        (s.onTertiaryContainer, s.tertiaryContainer),
        (s.onErrorContainer, s.errorContainer),
        (s.onSurface, s.surfaceContainer),
        (s.onSurface, s.surfaceContainerHigh),
        (s.onSurface, s.surfaceContainerHighest),
        (s.onSurfaceVariant, s.surfaceContainer),
        (s.onSurfaceVariant, s.surfaceContainerHighest),
        (s.onInverseSurface, s.inverseSurface),
        (s.inversePrimary, s.inverseSurface),
        (s.onError, s.error),
        (s.onSecondary, s.secondary),
      ]) {
        expect(contrast(ink, background), greaterThanOrEqualTo(4.5), reason: '$brightness $ink on $background');
      }
    }
  });

  test('planet positions follow the North and South Indian layouts', () {
    final data = {
      'lagna_sign': 11,
      'planets_by_sign': [
        for (var sign = 0; sign < 12; sign++)
          sign == 11
              ? [
                  <String, dynamic>{'id': 'sun'},
                ]
              : <Map<String, dynamic>>[],
      ],
    };
    const size = Size(400, 400);
    final north = layoutPlanets(data, size, 'en', false, (p) => planetAbbr(p['id'] as String, 'en')).single;
    expect(north.centre.dy, lessThan(200)); // the lagna sign is in the top house
    expect(north.centre.dx, closeTo(200, 1));
    final south = layoutPlanets(data, size, 'en', true, (p) => 'Su').single;
    expect(south.centre.dx, closeTo(50, 1)); // Pisces is the top left cell
    expect(south.centre.dy, lessThan(100));
  });

  test('without a birth time a chart has no lagna and keeps the signs in fixed places', () {
    final data = <String, dynamic>{
      'lagna_sign': null,
      'planets_by_sign': [
        for (var sign = 0; sign < 12; sign++)
          sign == 11
              ? [
                  <String, dynamic>{'id': 'sun'},
                ]
              : <Map<String, dynamic>>[],
      ],
    };
    final mark = layoutPlanets(data, const Size(400, 400), 'en', false, (p) => 'Su').single;
    expect(mark.centre.dx, closeTo(50, 1)); // the South Indian cell of Pisces, whatever style is chosen
  });

  test('digits follow the language', () {
    expect(digits('12.5', 'mr'), '१२.५');
    expect(digits(12, 'en'), '12');
  });

  test('a saved account profile fills the form and gives back the same birth', () {
    final birth = {
      'birth_date': '1989-03-23',
      'birth_time': '19:05:00',
      'time_accuracy': 'exact',
      'place_name': 'Pune',
      'latitude': 18.52,
      'longitude': 73.86,
      'time_standard': null,
    };
    final profile = <String, dynamic>{'name': 'A', 'gender': null, 'birth': birth, 'karma': {}, 'questions': []};
    for (final use24h in [true, false]) {
      final back = birthOf(draftFromProfile(profile, 'mr', use24h: use24h), use24h: use24h)!;
      expect(back['birth_date'], '1989-03-23');
      expect(back['birth_time'], '19:05');
    }
  });

  test('years outside 1850-2149 get the range message', () {
    for (final year in ['1700', '1849', '2150', '१८४९']) {
      expect(yearOutOfRange(year), isTrue, reason: year);
    }
    for (final year in ['1850', '1912', '2026', '2149', '19', '']) {
      expect(yearOutOfRange(year), isFalse, reason: year);
    }
  });
}
