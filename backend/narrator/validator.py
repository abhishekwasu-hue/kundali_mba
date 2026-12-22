"""Mandatory checks on narrator output (docs/KUNDLI_RULES.md section 11). Returns problems per section id."""

import re
from datetime import date, timedelta
from functools import cache
from pathlib import Path

from backend import i18n
from backend.findings import Report
from backend.narrator.schema import Analysis, Person, section_ids
from engine.models import Chart, Transits

HERE = Path(__file__).parent
# Devanagari without the danda (U+0964, U+0965), which ends a sentence.
_WORD = r"[\w\u0900-\u0963\u0966-\u097F]"
_ASCII_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
DEGREE_PATTERN = r"(?<![\d.])(\d{1,2}(?:\.\d+)?)\s*(?:°|degrees?|अंश)"
# Words that call a period favourable or demanding.
FAVOURABLE = {"mr": ["अनुकूल", "पुढाकारासाठी"], "hi": ["अनुकूल", "पहल के लिए"], "en": ["favourable", "move ahead"]}
DEMANDING = {
    "mr": ["आव्हानात्मक", "कठीण", "तयारी"],
    "hi": ["चुनौतीपूर्ण", "कठिन", "तैयारी"],
    "en": ["difficult", "challenging", "prepare", "preparation"],
}


@cache
def word_list(folder: str, lang: str) -> tuple[str, ...]:
    lines = (HERE / folder / f"{lang}.txt").read_text(encoding="utf-8").splitlines()
    return tuple(x.strip() for x in lines if x.strip() and not x.startswith("#"))


def contains(text: str, phrase: str) -> bool:
    """Whole-word match; combining vowel signs count as part of a word."""
    return re.search(rf"(?<!{_WORD}){re.escape(phrase)}(?!{_WORD})", text, re.I) is not None


class Facts:
    """Everything the text is allowed to mention."""

    def __init__(self, chart: Chart, transits: Transits, report: Report, person: Person) -> None:
        dates: list[date] = [chart.birth.birth_date, report.as_of]
        self.dasha_pairs: set[tuple[str, str]] = set()

        # very old birth dates run into the second 120-year cycle: allow it only as far as a report looks ahead
        horizon = report.as_of + timedelta(days=round(10 * 365.25))

        def walk(periods, parent=None):
            for p in periods:
                if p.start > horizon and p.start >= chart.dashas[-1].end:
                    continue
                dates.extend((p.start, p.end))
                if parent:
                    self.dasha_pairs.add((parent, p.lord))
                walk(p.children, p.lord)

        walk(chart.timeline)
        for f in report.findings:
            dates += [d for t in f.timing for d in (t.start, t.end)]
        dates += [d for t in report.months + report.phases for d in (t.start, t.end)]
        dates += [d for s in transits.saturn_periods for d in (s.start, s.end)]
        dates += [e.date for e in transits.events]
        dates += [d for s in transits.stays for d in (s.start, s.end)]
        self.days = set(dates)
        self.month_years = {(d.month, d.year) for d in dates}
        self.years = {d.year for d in dates}
        natal_signs = {chart.lagna.sign, *(p.sign for p in chart.planets.values())}
        self.signs = {*natal_signs, *(p.sign for p in transits.planets)}
        self.all_signs = {*self.signs, *(s.sign for s in transits.stays), *(e.sign for e in transits.events)}
        # where each planet is, was or will be, together with every natal sign it may be compared with
        self.planet_signs = {
            p.id: {p.sign, *natal_signs, *(s.sign for s in transits.stays if s.planet == p.id),
                   *(e.sign for e in transits.events if e.planet == p.id)}
            for p in transits.planets
        }  # fmt: skip
        self.degrees = [
            chart.lagna.degree, *(p.degree for p in chart.planets.values()), *(p.degree for p in transits.planets),
            *(e.degree for e in transits.events),
        ]  # fmt: skip
        self.focus = report.transit.focus if report.transit else []
        # per planet: the only dates and degrees its own paragraphs may mention
        comparables = report.transit.comparables if report.transit else {}
        natal_degrees = [chart.lagna.degree, *(p.degree for p in chart.planets.values())]
        self.planet_days, self.planet_degrees = {}, {}
        for p in transits.planets:
            own = [e for e in transits.events if e.planet == p.id]
            days = {report.as_of, chart.birth.birth_date, *(e.date for e in own)}
            days.update(d for s in transits.stays if s.planet == p.id for d in (s.start, s.end))
            if c := comparables.get(p.id):
                days.update(d for w in (c.past, c.ahead) if w for d in (w.start, w.end))
            self.planet_days[p.id] = days
            self.planet_degrees[p.id] = [p.degree, *natal_degrees, *(e.degree for e in own)]
        self.tones = {}
        for t in report.months + report.phases + [t for f in report.findings for t in f.timing]:
            self.tones[((t.start.month, t.start.year), (t.end.month, t.end.year))] = t.tone
        # The user's own words may be repeated.
        self.own_text = " ".join([q.text for q in person.questions] + [person.job_title, person.responsibilities])


_ENGLISH_MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"


def _plain(text: str, lang: str) -> str:
    """ASCII digits, and every way of writing a full date turned into "D Month YYYY"."""
    plain = text.translate(_ASCII_DIGITS)
    plain = re.sub(rf"\b({_ENGLISH_MONTHS}) (\d{{1,2}})(?:st|nd|rd|th)?,? (\d{{4}})", r"\2 \1 \3", plain)
    plain = re.sub(rf"(\d{{1,2}})(?:st|nd|rd|th) (?:of )?({_ENGLISH_MONTHS}),?", r"\1 \2", plain)

    def iso(m: re.Match) -> str:
        month = int(m[2])
        return f"{int(m[3])} {i18n.name('months', month, lang)} {m[1]}" if 1 <= month <= 12 else m[0]

    return re.sub(r"(?<!\d)((?:18|19|20|21)\d\d)-(\d\d)-(\d\d)(?!\d)", iso, plain)


def _check_text(text: str, lang: str, facts: Facts, signs_allowed: set[int] | None = None) -> list[str]:
    problems = []
    # Cancer the sign is not cancer the illness.
    checked = re.sub(r"\bCancer(?=\s+(?:sign|rashi|lagna)\b)", "Karka", text)
    checked = re.sub(r"\b(into|enters|entering|leaves|leaving) Cancer\b", r"\1 Karka", checked)
    for phrase in word_list("banned", lang):
        if contains(checked, phrase):
            problems.append(f"banned phrase: {phrase}")
    for phrase in word_list("purity", lang):
        if contains(text, phrase):
            problems.append(f"wrong-language word: {phrase}")
    if lang == "en" and re.search(r"[\u0900-\u097F]", text):
        problems.append("Devanagari in English text")
    if lang != "en" and re.search(r"[0-9]", text):
        problems.append("use Devanagari digits")

    plain = _plain(text, lang)
    months = {i18n.name("months", m, lang): m for m in range(1, 13)}
    month_pattern = "|".join(months)
    for month, year in re.findall(rf"(?<!{_WORD})({month_pattern})\s+((?:18|19|20|21)\d\d)", plain):
        if (months[month], int(year)) not in facts.month_years:
            problems.append(f"date not in data: {month} {year}")
    for year in re.findall(r"(?<!\d)(?:19|20|21)\d\d(?!\d)", plain):
        if int(year) not in facts.years:
            problems.append(f"year not in data: {year}")
    for n in re.findall(r"(\d+)(?:st|nd|rd|th|व्या|वें|वे)\s*(?:house|स्थान|भाव)", plain):
        if not 1 <= int(n) <= 12:
            problems.append(f"no such house: {n}")

    for day, month, year in re.findall(rf"(?<!\d)(\d{{1,2}})\s+({month_pattern})\s+(\d{{4}})", plain):
        try:
            known = date(int(year), months[month], int(day)) in facts.days
        except ValueError:
            known = False
        if not known:
            problems.append(f"date not in data: {day} {month} {year}")
    for value in re.findall(DEGREE_PATTERN, plain):
        if not _known_degree(value, facts.degrees):
            problems.append(f"degree not in data: {value}")

    signs = {i18n.sign(i, lang): i for i in range(12)}
    # Sign names double as ordinary words (e.g. कन्या, सिंह), so only "<sign> sign / रास / राशि" is checked.
    for label, index in signs.items():
        if (
            re.search(rf"(?<!{_WORD}){label}\s+(?:sign|rashi|lagna|रास|राशी|राशि|लग्न)", text)
            and index not in (facts.signs if signs_allowed is None else signs_allowed)
        ):
            problems.append(f"sign not in data: {label}")
    planets = {
        i18n.planet(p, lang): p
        for p in ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu")
    }
    names = "|".join(planets)
    for a, b in re.findall(rf"({names})\s*-\s*({names})\s+(?:dasha|period|दशा|महादशा|अंतर्दशा)", text):
        if (planets[a], planets[b]) not in facts.dasha_pairs:
            problems.append(f"no such dasha: {a}-{b}")

    # One period, one tone.
    for sentence in re.split(r"(?<=[.।;])\s+|,\s+", plain):
        spans = re.findall(rf"({month_pattern})\s+(\d{{4}})\s*(?:-|to|ते|से)\s*({month_pattern})\s+(\d{{4}})", sentence)
        for m1, y1, m2, y2 in spans:
            tone = facts.tones.get(((months[m1], int(y1)), (months[m2], int(y2))))
            wrong = DEMANDING if tone == "support" else FAVOURABLE if tone == "prepare" else None
            if wrong and any(w in sentence.lower() for w in wrong[lang]):
                problems.append(f"contradicts the period {m1} {y1} - {m2} {y2}")
    return problems


SIGN_WORDS = r"(?:sign|rashi|lagna|रास|राशी|राशि|लग्न)"
FOCUS_WORDS, OTHER_WORDS = 120, 20
FOCUS_PARAGRAPHS, OTHER_SENTENCES = (3, 5), 2
SENTENCES = {"moon": 1}  # the Moon gets one sentence only


def _own_facts(planet, texts, lang, facts: Facts, signs: dict[str, int], allowed: set[int]) -> list[str]:
    """Signs, full dates and degrees in a planet's own paragraphs must be that planet's."""
    problems = []
    months = {i18n.name("months", m, lang): m for m in range(1, 13)}
    for text in texts:
        plain = _plain(text, lang)
        for label, index in signs.items():
            # English sign names are unambiguous; in Marathi and Hindi some are ordinary words as well
            pattern = rf"\b{label}\b" if lang == "en" else rf"(?<!{_WORD}){label}\s+{SIGN_WORDS}"
            if re.search(pattern, text) and index not in allowed:
                problems.append(f"{planet} is never in {label} in the data")
        for day, month, year in re.findall(rf"(?<!\d)(\d{{1,2}})\s+({'|'.join(months)})\s+(\d{{4}})", plain):
            stated = (int(day), months[month], int(year))
            if not any((d.day, d.month, d.year) == stated for d in facts.planet_days[planet]):
                problems.append(f"{day} {month} {year} is not a date of {planet}")
        for value in re.findall(DEGREE_PATTERN, plain):
            if not _known_degree(value, facts.planet_degrees[planet]):
                problems.append(f"{value} is not a degree of {planet}")
    return problems


def _known_degree(value: str, degrees: list[float]) -> bool:
    number, whole = float(value), "." not in value
    return any(abs(number - d) <= 0.05 or (whole and number == int(d)) for d in degrees)


def _planet_section(section, lang: str, facts: Facts) -> list[str]:
    """Length and coverage of the planets section, and no sign that the planet is not in."""
    problems = []
    groups: dict[str, list[str]] = {}
    for paragraph in section.paragraphs:
        groups.setdefault(paragraph.planet, []).append(paragraph.text)
    signs = {i18n.sign(i, lang): i for i in range(12)}
    for planet, allowed in facts.planet_signs.items():
        texts = groups.get(planet, [])
        if not texts:
            problems.append(f"planet is missing: {planet}")
            continue
        words = sum(len(t.split()) for t in texts)
        if planet in facts.focus:
            if words < FOCUS_WORDS:
                problems.append(f"focus planet {planet}: {words} words, at least {FOCUS_WORDS} needed")
            if not FOCUS_PARAGRAPHS[0] <= len(texts) <= FOCUS_PARAGRAPHS[1]:
                problems.append(f"focus planet {planet}: needs 3 to 5 paragraphs")
        else:
            if words < OTHER_WORDS:
                problems.append(f"planet {planet}: {words} words, at least {OTHER_WORDS} needed")
            limit = SENTENCES.get(planet, OTHER_SENTENCES)
            if sum(len(re.findall(r"[.।!?](?=\s|$)", t)) for t in texts) > limit:
                problems.append(f"planet {planet}: at most {limit} sentence(s)")
        problems += _own_facts(planet, texts, lang, facts, signs, allowed)
    if "key_dates" not in groups:
        problems.append("the list of key dates is missing")
    unknown = set(groups) - set(facts.planet_signs) - {"key_dates"}
    problems += [f"unknown planet: {p or '(none)'}" for p in sorted(unknown)]
    return problems


def validate(
    analysis: Analysis, lang: str, chart: Chart, transits: Transits, report: Report, person: Person,
    expected: list[str] | None = None,
) -> dict[str, list[str]]:  # fmt: skip
    facts = Facts(chart, transits, report, person)
    known = set(report.by_id())
    out: dict[str, list[str]] = {}
    present = {s.id for s in analysis.sections}
    for sid in expected or section_ids(person):
        if sid not in present:
            out[sid] = ["section is missing"]
    for section in analysis.sections:
        problems = [] if section.paragraphs else ["section is empty"]
        for paragraph in section.paragraphs:
            text = paragraph.text
            if facts.own_text.strip():
                for own in (q.text for q in person.questions):
                    text = text.replace(own, "")
            # the planets section speaks of signs still to come; each planet's own signs are checked separately
            signs_allowed = facts.all_signs if section.id == "planets_now" else None
            problems += _check_text(text, lang, facts, signs_allowed)
            problems += [f"unknown finding id: {r}" for r in paragraph.basis_refs if r not in known]
            problems += _check_text(paragraph.heading, lang, facts)
        if section.id == "planets_now":
            problems += _planet_section(section, lang, facts)
        problems += _check_text(section.title if not section.id.startswith("question_") else "", lang, facts)
        if problems:
            out[section.id] = list(dict.fromkeys(problems))
    return out
