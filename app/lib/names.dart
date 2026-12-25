import 'generated/glossary.g.dart';

const signIds = [
  'aries',
  'taurus',
  'gemini',
  'cancer',
  'leo',
  'virgo',
  'libra',
  'scorpio',
  'sagittarius',
  'capricorn',
  'aquarius',
  'pisces',
];

const _devanagari = '०१२३४५६७८९';

/// Report and UI digits: Devanagari for Marathi and Hindi.
String digits(Object value, String lang) =>
    lang == 'en' ? '$value' : '$value'.replaceAllMapped(RegExp('[0-9]'), (m) => _devanagari[int.parse(m[0]!)]);

/// Accept either digit system in typed input.
String westernDigits(String value) => value.replaceAllMapped(RegExp('[०-९]'), (m) => '${_devanagari.indexOf(m[0]!)}');

String term(String group, Object key, String lang) => kGlossary[group]!['$key']![lang]!;
String planetName(String id, String lang) => term('planets', id, lang);
String planetAbbr(String id, String lang) => kGlossary['planets']![id]!['abbr_$lang']!;
String signName(int index, String lang) => term('signs', signIds[index], lang);
String nakshatraName(int index, String lang) => kGlossary['nakshatras']!.values.elementAt(index)[lang]!;
String houseName(int house, String lang) => term('houses', house, lang);

String formatDate(String iso, String lang) {
  final d = DateTime.parse(iso);
  return '${digits(d.day, lang)} ${term('months', d.month, lang)} ${digits(d.year, lang)}';
}

const _dashaLevels = [
  {'mr': 'महादशा', 'hi': 'महादशा', 'en': 'Mahadasha'},
  {'mr': 'अंतर्दशा', 'hi': 'अंतर्दशा', 'en': 'Antardasha'},
  {'mr': 'प्रत्यंतर दशा', 'hi': 'प्रत्यंतर दशा', 'en': 'Pratyantar dasha'},
];

/// One period with its level: 0 Mahadasha, 1 Antardasha, 2 Pratyantar. The same words as the reports use.
String periodName(String lord, int level, String lang) => '$lord ${_dashaLevels[level][lang]}';

/// A period by its full chain, starting at the Mahadasha: "Saturn Mahadasha – Mercury Antardasha".
String dashaLabel(List<dynamic> lords, String lang) =>
    [for (final (i, l) in lords.indexed) periodName(planetName(l as String, lang), i, lang)].join(' – ');
