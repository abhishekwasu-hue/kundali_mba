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
        self.month_years = {(d.month, d.year) for d in dates}
        self.years = {d.year for d in dates}
        self.signs = {chart.lagna.sign, *(p.sign for p in chart.planets.values()), *(p.sign for p in transits.planets)}
        self.tones = {}
        for t in report.months + report.phases + [t for f in report.findings for t in f.timing]:
            self.tones[((t.start.month, t.start.year), (t.end.month, t.end.year))] = t.tone
        # The user's own words may be repeated.
        self.own_text = " ".join([q.text for q in person.questions] + [person.job_title, person.responsibilities])


def _check_text(text: str, lang: str, facts: Facts) -> list[str]:
    problems = []
    for phrase in word_list("banned", lang):
        if contains(text, phrase):
            problems.append(f"banned phrase: {phrase}")
    for phrase in word_list("purity", lang):
        if contains(text, phrase):
            problems.append(f"wrong-language word: {phrase}")
    if lang == "en" and re.search(r"[\u0900-\u097F]", text):
        problems.append("Devanagari in English text")
    if lang != "en" and re.search(r"[0-9]", text):
        problems.append("use Devanagari digits")

    plain = text.translate(_ASCII_DIGITS)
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

    signs = {i18n.sign(i, lang): i for i in range(12)}
    # Sign names double as ordinary words (e.g. कन्या, सिंह), so only "<sign> sign / रास / राशि" is checked.
    for label, index in signs.items():
        if (
            re.search(rf"(?<!{_WORD}){label}\s+(?:sign|rashi|lagna|रास|राशी|राशि|लग्न)", text)
            and index not in facts.signs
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
            problems += _check_text(text, lang, facts)
            problems += [f"unknown finding id: {r}" for r in paragraph.basis_refs if r not in known]
        problems += _check_text(section.title if not section.id.startswith("question_") else "", lang, facts)
        if problems:
            out[section.id] = list(dict.fromkeys(problems))
    return out
