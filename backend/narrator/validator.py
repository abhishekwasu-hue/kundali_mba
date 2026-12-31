"""Mandatory checks on narrator output (docs/KUNDLI_RULES.md section 11). Returns problems per section id."""

import re
import unicodedata
from datetime import date, timedelta
from functools import cache
from pathlib import Path

from backend import i18n
from backend.findings import Report
from backend.findings.windows import sign_changes
from backend.narrator import promises
from backend.narrator.facts import FactReader
from backend.narrator.rules import MAJORITY, VAGUE_DIGNITY, dasha_mentions, tips_in
from backend.narrator.schema import Analysis, Person, section_ids
from backend.narrator.sensitive import WITHHELD
from backend.narrator.trace import sentences
from engine.audience import edges
from engine.models import Chart, Transits
from engine.transits import DAYS_AHEAD, DAYS_BACK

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


def vastu_problems(text: str, lang: str) -> list[str]:
    """Wording no Vastu output may carry (death, disease, accident, poverty, cure, guarantee, destruction).
    The list of `lang` and the English one are checked, because people mix them."""
    # invisible characters inside a word must not hide it
    plain = "".join(c for c in unicodedata.normalize("NFC", text) if unicodedata.category(c) != "Cf")
    found = [p for p in word_list("banned_vastu", "en") if contains(plain, p)]
    if text.strip() == "रोग":  # the deity's name on its own, as the mandala lists it
        return []
    if lang != "en":
        # one of the 45 deities of the mandala is named Roga; in brackets it is that name, not an illness
        plain = plain.replace("(रोग)", "")
        for stem in word_list("banned_vastu", lang):
            stem = "".join(c for c in unicodedata.normalize("NFC", stem) if unicodedata.category(c) != "Cf")
            # a virama after the stem makes it another word (नाश्ता)
            if re.search(rf"(?<!{_WORD}){re.escape(stem)}(?!\u094d)", plain):
                found.append(stem)
    return [f"banned Vastu wording: {p}" for p in dict.fromkeys(found)]


class Facts:
    """Everything the text is allowed to mention."""

    def window_days(self, days: set[date]) -> set[tuple[int, int]]:
        return {(d.day, d.month) for d in days if self.window[0] <= d <= self.window[1]}

    def without_name(self, text: str) -> str:
        """A person's name may hold a word that is also a sign (सिंह, कन्या)."""
        for name in self.names:
            text = re.sub(rf"(?<!{_WORD}){re.escape(name)}(?!{_WORD})", "", text)
        return text

    def written(self, text: str, person: Person) -> str:
        """The text without the person's name and own words, which are repeated and not checked."""
        text = self.without_name(text)
        for own in (*(q.text for q in person.questions), person.job_title, person.goals_text):
            text = text.replace(own, "") if own.strip() else text
        return text

    def __init__(self, chart: Chart, transits: Transits, report: Report, person: Person) -> None:
        self.window = (report.as_of - timedelta(days=DAYS_BACK), report.as_of + timedelta(days=DAYS_AHEAD))
        self.names = [person.first_name]
        dates: list[date] = [chart.birth.birth_date, report.as_of, *edges(chart.birth.birth_date)]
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
        if chart.time_dependent:  # the transit months and years of a reading without a birth time
            first = report.as_of.replace(day=1)
            dates += [date(first.year + (first.month - 1 + i) // 12, (first.month - 1 + i) % 12 + 1, 1)
                      for i in range(72)]  # fmt: skip
        for f in report.findings:
            dates += [d for t in f.timing for d in (t.start, t.end)]
        dates += [d for t in report.months + report.phases + report.tones for d in (t.start, t.end)]
        dates += [c.start for t in report.months for c in t.changes]
        dates += [d for s in transits.saturn_periods for d in (s.start, s.end)]
        dates += [d for e in transits.saturn_episodes for s in e.stays for d in (s.start, s.end)]
        dates += [e.date for e in transits.events]
        # a question's or an area's window is cut where Jupiter or Saturn changes sign, and is dated up to its real end
        dates += [d for planet in ("jupiter", "saturn")
                  for d in sign_changes(planet, date(report.as_of.year - 6, 1, 1), date(report.as_of.year + 9, 1, 1))]
        dates += [d for s in transits.stays for d in (s.start, s.end)]
        if report.transit:
            dates += [d for c in report.transit.comparables.values() for w in (c.past, c.ahead) if w
                      for d in (w.start, w.end)]  # fmt: skip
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
        self.own_text = " ".join([q.text for q in person.questions] + [person.job_title, person.responsibilities,
                                                                     person.goals_text])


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


# Marathi joins its case endings to the sign's name (मीनेत, मेषात, कर्केच्या); Hindi writes them apart.
_ENDINGS = r"(?:ेत|ेतून|ेतील|ेच्या|ेचा|ेची|ेचे|ेला|ेतच|ात|ातून|ातील|ेमध्ये|ामध्ये|च्या|चा|ची|चे|ला|त|तून|तील|मध्ये)"
_STEMS = {"mr": {"कन्या": ("कन्य",), "तूळ": ("तूळ", "तुळ"), "धनू": ("धनू", "धनु"), "सिंह": ("सिंह",)}}


@cache
def _sign_patterns(lang: str) -> tuple[tuple[str, int, re.Pattern], ...]:
    out = []
    for index in range(12):
        label = i18n.sign(index, lang)
        if lang == "en":
            pattern = rf"\b{label}\b"
        else:
            forms = [re.escape(label)]
            if lang == "mr":
                forms += [f"{re.escape(stem)}{_ENDINGS}" for stem in _STEMS["mr"].get(label, (label,))]
            pattern = rf"(?<!{_WORD})(?:{'|'.join(forms)})(?!{_WORD})"
        out.append((label, index, re.compile(pattern)))
    return tuple(out)


def signs_in(text: str, lang: str) -> list[tuple[str, int]]:
    """Every sign named in the text, in any of its forms."""
    return [(label, index) for label, index, pattern in _sign_patterns(lang) if pattern.search(text)]


def _yearless_dates(plain: str, lang: str) -> list[tuple[int, int, str]]:
    """Dates written as a day and a month only: (day, month, as written)."""
    months = {i18n.name("months", m, lang): m for m in range(1, 13)}
    names = "|".join(months)
    tail = rf"(?:ला|पर्यंत|पासून|च्या|चा|ची|चे|त|मध्ये)?(?!{_WORD})"
    # full dates have been checked already
    rest = re.sub(rf"(?<!\d)\d{{1,2}}\s+(?:{names})\s+\d{{4}}", " ", plain)
    found = []
    joiner = r"(?:-|–|to|and|ते|से|आणि|और)"
    for first, day, month in re.findall(
        rf"(?<![\d.])(?:(\d{{1,2}})\s*{joiner}\s*)?(\d{{1,2}})(?![\d.])\s+({names}){tail}", rest
    ):
        found += [(int(d), months[month], f"{d} {month}") for d in (first, day) if d]
    if lang == "en":
        for month, day in re.findall(rf"\b({names})\s+(\d{{1,2}})(?:st|nd|rd|th)?(?!\.?\d|\w)", rest):
            found.append((int(day), months[month], f"{day} {month}"))
    return found


def _check_text(text: str, lang: str, facts: Facts, signs_allowed: set[int] | None = None) -> list[str]:
    problems = []
    # Cancer the sign is not cancer the illness.
    checked = re.sub(r"\bCancer(?=\s+(?:sign|rashi|lagna)\b)", "Karka", text)
    checked = re.sub(r"\b(into|enters|entering|leaves|leaving) Cancer\b", r"\1 Karka", checked)
    checked = re.sub(r"\bCancer(?=(?:\s+\d+(?:\.\d+)?)?, house of\b)", "Karka", checked)  # a table cell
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

    # a date without a year must be a date of something inside the report window
    for day, month, written in _yearless_dates(plain, lang):
        if (day, month) not in facts.window_days(facts.days):
            problems.append(f"date not in data: {written}")

    for label, index in signs_in(text, lang):
        if index not in (facts.signs if signs_allowed is None else signs_allowed):
            problems.append(f"sign not in data: {label}")
    planets = {
        i18n.planet(p, lang): p
        for p in ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu")
    }
    names = "|".join(planets)
    problems += [f"dasha without its level: {m}" for m in dasha_mentions(text, lang)]
    if found := VAGUE_DIGNITY.search(text):
        problems.append(f"vague dignity: {found[0]}")
    if found := MAJORITY.search(text):
        problems.append(f"month told by its larger part: {found[0]}")
    chain = rf"({names})\s+(?:महादशा|Mahadasha)\s+–\s+({names})\s+(?:अंतर्दशा|Antardasha)"
    pairs = re.findall(chain, text)
    pairs += re.findall(rf"({names})\s*-\s*({names})\s+(?:dasha|period|दशा|महादशा|अंतर्दशा)", text)
    for a, b in pairs:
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


FOCUS_WORDS, OTHER_WORDS = 20, 20
FOCUS_PARAGRAPHS, OTHER_SENTENCES = (1, 5), 2
SENTENCES = {"moon": 1}  # the Moon gets one sentence only


def _own_facts(planet, texts, lang, facts: Facts, allowed: set[int]) -> list[str]:
    """Signs, dates and degrees in a planet's own paragraphs must be that planet's."""
    problems = []
    months = {i18n.name("months", m, lang): m for m in range(1, 13)}
    for text in texts:
        plain = _plain(text, lang)
        for label, index in signs_in(text, lang):
            if index not in allowed:
                problems.append(f"{planet} is never in {label} in the data")
        for day, month, written in _yearless_dates(plain, lang):
            if (day, month) not in facts.window_days(facts.planet_days[planet]):
                problems.append(f"{written} is not a date of {planet}")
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
    for paragraph in (p for p in section.paragraphs if p.kind != "basis"):
        groups.setdefault(paragraph.planet, []).append(paragraph.text)
    tabled = {p: row for t in section.tables for p, row in zip(t.planets, t.rows, strict=False)}
    for planet, allowed in facts.planet_signs.items():
        texts = groups.get(planet, [])
        if not texts and planet in tabled and planet not in facts.focus:
            continue
        if not texts:
            problems.append(f"planet is missing: {planet}")
            continue
        words = sum(len(t.split()) for t in texts)
        if planet in facts.focus:
            if words < FOCUS_WORDS:
                problems.append(f"focus planet {planet}: {words} words, at least {FOCUS_WORDS} needed")
            if not FOCUS_PARAGRAPHS[0] <= len(texts) <= FOCUS_PARAGRAPHS[1]:
                problems.append(f"focus planet {planet}: needs 1 to 5 paragraphs")
        else:
            if words < OTHER_WORDS:
                problems.append(f"planet {planet}: {words} words, at least {OTHER_WORDS} needed")
            limit = SENTENCES.get(planet, OTHER_SENTENCES)
            if sum(len(re.findall(r"[.।!?](?=\s|$)", t)) for t in texts) > limit:
                problems.append(f"planet {planet}: at most {limit} sentence(s)")
        problems += _own_facts(planet, [facts.without_name(t) for t in texts], lang, facts, allowed)
    if "key_dates" not in groups and not any(t.id == "key_dates" for t in section.tables):
        problems.append("the list of key dates is missing")
    unknown = set(groups) - set(facts.planet_signs) - {"key_dates"}
    problems += [f"unknown planet: {p or '(none)'}" for p in sorted(unknown)]
    return problems


BODY_SECTIONS = ("personality", "career", "money", "learning", "family", "partnership", "health_mind")
SECTION_SENTENCES = 7  # one opening, at most five, one step (A10); the basis line is not counted
_END = re.compile(r"(?<=[.।!?])(?:\s+|$)")


def karma_texts(cards: list[dict], notes: list[str] = ()) -> list[str]:
    """Every sentence of the factor cards and notes (change order 15)."""
    out = list(notes)
    for c in cards:
        out += [c["what"], c["why"], c["daily"], c["reduces"], *c["actions"], c["improves"], c["closing"]]
        out += [c["practice"]["text"]] if c["practice"] else []
    return [x for x in out if x]  # a layer said before is left out


def _words_only(texts: list[str], lang: str) -> list[str]:
    """Banned and wrong-language words: the cards are the library's fixed text, so no date or sign check applies."""
    return [p for t in texts for p in _check_text(t, lang, SignFacts(set(range(12))))
            if p.startswith(("banned phrase", "wrong-language"))]


def _discipline(analysis: Analysis, lang: str) -> dict[str, list[str]]:
    """A10, for any narrator: section length, no sentence twice, no bracket, lifestyle tips in health only."""
    out: dict[str, list[str]] = {}
    seen: set[str] = set()
    tips: set[str] = set()
    for section in analysis.sections:
        if section.id == "planets_now" or section.qtype == WITHHELD:  # a fixed text, which may name a helpline
            continue
        sentences = [x for p in section.paragraphs if p.kind != "basis" for x in _END.split(p.text.strip()) if x]
        problems = []
        if section.id in BODY_SECTIONS and len(sentences) > SECTION_SENTENCES:
            problems.append(f"section too long: {len(sentences)} sentences (at most {SECTION_SENTENCES})")
        for sentence in sentences:
            if section.id in BODY_SECTIONS:
                if sentence in seen:
                    problems.append(f"sentence used twice: {sentence[:60]}")
                seen.add(sentence)
            for tip in tips_in(sentence, lang):
                if section.id != "health_mind" or tip in tips:
                    problems.append(f"lifestyle tip outside health or twice: {tip}")
                tips.add(tip)
        if problems:
            out[section.id] = problems
    return out


def validate(
    analysis: Analysis, lang: str, chart: Chart, transits: Transits, report: Report, person: Person,
    expected: list[str] | None = None,
) -> dict[str, list[str]]:  # fmt: skip
    facts = Facts(chart, transits, report, person)
    known, reader = set(report.by_id()), FactReader(chart, transits, lang, report.as_of)
    out: dict[str, list[str]] = {}
    present = {s.id for s in analysis.sections}
    for sid in expected or section_ids(person):
        if sid not in present:
            out[sid] = ["section is missing"]
    for section in analysis.sections:
        problems = [] if section.paragraphs else ["section is empty"]
        for paragraph in section.paragraphs:
            text = facts.written(paragraph.text, person)
            problems += reader.problems(text, sky=section.id == "planets_now")
            # the planets section speaks of signs still to come; each planet's own signs are checked separately
            signs_allowed = facts.all_signs if section.id == "planets_now" else None
            problems += _check_text(text, lang, facts, signs_allowed)
            problems += [f"unknown finding id: {r}" for r in paragraph.basis_refs if r not in known]
            problems += _check_text(paragraph.heading, lang, facts)
            problems += _words_only(karma_texts(paragraph.cards, paragraph.notes), lang)
        for table in section.tables:
            for cell in (c for row in table.rows for c in row):
                problems += _check_text(facts.without_name(cell), lang, facts, facts.all_signs)
        if section.id == "planets_now":
            problems += _planet_section(section, lang, facts)
        problems += _check_text(section.title if not section.id.startswith("question_") else "", lang, facts)
        if problems:
            out[section.id] = list(dict.fromkeys(problems))
    for sid, problems in _discipline(analysis, lang).items():
        out[sid] = list(dict.fromkeys(out.get(sid, []) + problems))
    for issue in _window_conflicts(analysis, lang):
        sid = issue.where if issue.where in present else next(iter(sorted(present)), "")
        out.setdefault(sid, []).append(f"{issue.code}: {issue.text}")
    return out


def drop_wrong_statements(
    analysis: Analysis, part1: dict | None, lang: str, chart: Chart, transits: Transits, report: Report, person: Person,
) -> list[str]:  # fmt: skip
    """The last gate before a report is stored, whoever wrote it: a sentence that states what the chart does not hold,
    promises an outcome or tells the reader to give up the income is taken out, in place. What stands around it stays,
    so a report is never held back by one line. Returns what was found."""
    facts, reader, out = Facts(chart, transits, report, person), FactReader(chart, transits, lang, report.as_of), []

    def clean(text: str, sid: str) -> str:
        sky = sid == "planets_now"
        if not (found := reader.problems(facts.written(text, person), sky=sky)):
            return text
        out.extend(f"{sid}: {p}" for p in found)
        kept = [x for x in sentences(text) if not reader.problems(facts.written(x, person), sky=sky)]
        kept = " ".join(kept)
        return "" if reader.problems(facts.written(kept, person), sky=sky) else kept

    for section in analysis.sections:
        for p in section.paragraphs:
            p.text = clean(p.text, section.id)
            p.links = [x for x in p.links if x[0] in p.text]
        section.paragraphs = [p for p in section.paragraphs if p.text.strip()]
    analysis.sections = [s for s in analysis.sections if s.paragraphs]
    for block in ((part1 or {}).get("partb") or {}).get("blocks", []):
        for part in (block, *block["groups"]):
            part["lines"] = [x for x in (clean(line, block["id"]) for line in part["lines"]) if x]
    return out


def unlinked(analysis: Analysis, part1: dict, trace) -> list[str]:
    """S10: reading sentences that name no computed chart condition - in the narrator's sections, and in the report
    blocks built from the depth data."""
    from backend.narrator.depth_section import PLACES, fixed_notes  # here: it reads this module's word lists

    out = [s for section in analysis.sections for p in section.paragraphs for s, conditions, _ in p.links
           if not conditions]  # fmt: skip
    for block in (part1.get("partb") or {}).get("blocks", []):
        if block["id"] in PLACES or block["id"].startswith("career_"):
            lines = [*block["lines"], *(x for g in block["groups"] for x in g["lines"])]
            out += [s for line in lines for s in sentences(line) if not trace.find(s) and s not in fixed_notes()]
    return out


def _window_conflicts(analysis: Analysis, lang: str) -> list:
    """A3: one label, one set of dates, and no window against the month plan."""
    from types import SimpleNamespace

    from backend.narrator import audit  # here: the audit reads the composer, which this module must not need

    sections = [s.model_dump() for s in analysis.sections]
    return audit.check_a3(SimpleNamespace(lang=lang, sections=sections))


class SignFacts:
    """What a reading of signs alone may mention: the signs given, and no date, period or degree at all."""

    def __init__(self, signs: set[int]) -> None:
        self.signs = signs
        self.days: set = set()
        self.month_years: set = set()
        self.years: set = set()
        self.degrees: list = []
        self.dasha_pairs: set = set()
        self.tones: dict = {}

    def window_days(self, days: set) -> set:
        return set()


def validate_signs(analysis: Analysis, lang: str, signs: set[int], name: str) -> dict[str, list[str]]:
    """The same wording and data checks as for a full report, for a reading made from signs."""
    facts, out = SignFacts(signs), {}
    for section in analysis.sections:
        problems = [] if section.paragraphs else ["section is empty"]
        for text in [section.title, *(x for p in section.paragraphs for x in (p.heading, p.text))]:
            if name:
                text = re.sub(rf"(?<!{_WORD}){re.escape(name)}(?!{_WORD})", "", text)
            problems += _check_text(text, lang, facts) + promises.problems(text)
        if problems:
            out[section.id] = list(dict.fromkeys(problems))
    return out
