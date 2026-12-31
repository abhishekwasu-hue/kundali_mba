"""Checks for the defect classes A1-A10 of change order 10, and the per-report quality score of A10.

Each check reads what the reader gets (the composed sections, the chart section and the PDF's HTML) and compares it
with what the engine computed. Nothing here changes a report. `tools/report_audit.py` runs the checks over the
regression set; `audit_report` can be called on any one report, so CI can use the same functions.

Where a check is a text rule and not a comparison, it says "heuristic".
"""

import os
import re
from collections import Counter
from dataclasses import dataclass
from datetime import date, timedelta
from functools import cache

from backend import i18n
from backend.app.part1 import focus_breakdown
from backend.audience import NOT_READ
from backend.findings import Report
from backend.findings.windows import SUBJECT_HOUSES, sign_changes, subject_windows, tone_timeline
from backend.i18n.inflect import oblique_hi
from backend.narrator import guidance, qa
from backend.narrator import questions as topics_of
from backend.narrator.composer import SENTENCE_END, connectives, phrases
from backend.narrator.library import BANDS, library, sentence_tags
from backend.narrator.rules import MAJORITY, TIPS, VAGUE_DIGNITY, dasha_mentions, tips_in
from backend.narrator.schema import SITUATION, Person
from backend.narrator.sensitive import WITHHELD
from backend.narrator.validator import contains, word_list
from engine.audience import reader_of
from engine.depth import rules as classical
from engine.models import Chart, Transits
from engine.positions import dignity
from engine.transits import DAYS_AHEAD, DAYS_BACK

CLASSES = (*(f"A{n}" for n in range(1, 11)), "B")  # B: the Part B sections
# the lowest quality score CI accepts (A10)
QUALITY_MIN = float(os.environ.get("REPORT_QUALITY_MIN", "90"))
BODY_LIMIT = 5 + 2  # one opening, five body sentences, one practical step


@dataclass(frozen=True)
class Issue:
    cls: str
    code: str
    where: str
    text: str


@dataclass
class Doc:
    """One report in one language, with what it was made from."""

    lang: str
    chart: Chart
    transits: Transits
    report: Report
    person: Person
    part1: dict
    sections: list[dict]
    html: str = ""
    # question number (1-based) -> the A8 type that was asked, when known
    asked: dict[int, str] | None = None


def _short(text: str, n: int = 170) -> str:
    text = " ".join(text.split())
    return text if len(text) <= n else text[: n - 1] + "…"


def _paragraphs(doc: Doc):
    for s in doc.sections:
        for i, p in enumerate(s["paragraphs"]):
            yield s, i, p


def _sentences(text: str) -> list[str]:
    return [s for s in SENTENCE_END.split(text.strip()) if s]


# -- dates in text ----------------------------------------------------------------------------------------------
_ASCII = str.maketrans("०१२३४५६७८९", "0123456789")


@cache
def _months(lang: str) -> dict[str, int]:
    return {i18n.name("months", m, lang): m for m in range(1, 13)}


@cache
def _date_pattern(lang: str) -> re.Pattern:
    names = "|".join(sorted(_months(lang), key=len, reverse=True))
    return re.compile(rf"(?:(?<!\d)(\d{{1,2}}) )?({names}) (\d{{4}})")


_JOIN = re.compile(r"^\s*(?:-|–|ते|से|to)\s*$")


@dataclass(frozen=True)
class Span:
    """A date range as printed: (year, month) at both ends, and where it stands in the text."""

    start: tuple[int, int]
    end: tuple[int, int]
    at: int
    text: str
    dated: bool = False  # written with the day, as the transit dates are


def spans_in(text: str, lang: str) -> list[Span]:
    plain = text.translate(_ASCII)
    found = list(_date_pattern(lang).finditer(plain))
    out, k = [], 0
    while k < len(found) - 1:
        a, b = found[k], found[k + 1]
        if _JOIN.match(plain[a.end() : b.start()]):
            key = [(int(m[3]), _months(lang)[m[2]]) for m in (a, b)]
            out.append(Span(key[0], key[1], a.start(), plain[a.start() : b.end()], bool(a[1] or b[1])))
            k += 2
        else:
            k += 1
    return out


def full_dates(text: str, lang: str) -> list[date]:
    out = []
    for m in _date_pattern(lang).finditer(text.translate(_ASCII)):
        if m[1]:
            try:
                out.append(date(int(m[3]), _months(lang)[m[2]], int(m[1])))
            except ValueError:
                continue
    return out


def _ym(d: date) -> tuple[int, int]:
    return d.year, d.month


def _plus_months(ym: tuple[int, int], n: int) -> tuple[int, int]:
    k = ym[0] * 12 + ym[1] - 1 + n
    return k // 12, k % 12 + 1


def _between(a: tuple[int, int], b: tuple[int, int]) -> list[tuple[int, int]]:
    """The months of a printed range, the closing month left out: ranges print the day the next one starts."""
    out, m = [], a
    while m < b and len(out) < 1500:
        out.append(m)
        m = _plus_months(m, 1)
    return out or [a]


# -- templates as recognisers -----------------------------------------------------------------------------------
def _template(text: str) -> re.Pattern:
    """A whole sentence made from a template, its slots as named groups."""
    parts = re.split(r"\{(\w+)\}", text.rstrip(".।"))
    out, seen = "", set()
    for i, part in enumerate(parts):
        if i % 2 == 0:
            out += re.escape(part)
        else:
            out += ".+?" if part in seen else f"(?P<{part}>.+?)"
            seen.add(part)
    return re.compile(out + r"[.।]?", re.DOTALL | re.IGNORECASE)


# the blocks of qa_phrases.yaml filed under a question type: their sentences serve that type only
TYPED = ("verdict", "step")
UNTYPED = ("time", "reason", "lean", "choose", "open", "fields", "back", "verdict_any", "weigh")


def _leaves(node, lang: str, path: tuple = ()):
    if isinstance(node, dict) and lang in node:
        yield path, node[lang]
    elif isinstance(node, dict):
        for k, v in node.items():
            yield from _leaves(v, lang, (*path, k))
    elif isinstance(node, list):
        for v in node:
            yield from _leaves(v, lang, path)


@cache
def templates(lang: str) -> tuple[tuple[str, str, str, re.Pattern], ...]:
    """(block, name, tag, pattern) of every answer sentence; the tag is the type it is filed under, or "any"."""
    out = []
    for block in (*TYPED, *UNTYPED):
        for path, text in _leaves(qa.phrases()[block], lang, (block,)):
            name = path[1] if len(path) > 1 else block
            if block == "fields" and name != "lead" or path[-1] == "needs":
                continue
            tag = name if block in TYPED else "career_direction" if block == "fields" else "any"
            out += [(block, name, tag, _template(one)) for one in _sentences(text)]
    return tuple(out)


def matched(sentence: str, lang: str) -> list[tuple[str, str, str, re.Match]]:
    """The answer templates a sentence is one of, with or without the reason in brackets added after it."""
    plain = sentence.strip()
    bare = _BRACKET.sub("", plain)
    for one in (plain, bare, plain.split(": ", 1)[-1], bare.split(": ", 1)[-1]):
        if found := [(b, n, t, m) for b, n, t, p in templates(lang) if (m := p.fullmatch(one))]:
            return found
    return [("step", "library", "any", None)] if _key(bare) in library_steps(lang) else []


@cache
def library_steps(lang: str) -> frozenset[str]:
    """The steps of the guidance library and of the classical rules, as keys."""
    steps = [a for r in guidance.records().values() for a in (r.get("actions") or {}).get(lang) or []]
    steps += [(r.get("action") or {}).get(lang, "") for name in classical.FILES for r in classical.load(name)]
    return frozenset(_key(x) for text in steps if text for x in _sentences(text))


@cache
def _matters(lang: str) -> dict[str, str]:
    names = {v[lang].casefold(): k for k, v in qa.phrases()["matter"].items()}
    return names | ({oblique_hi(name): k for name, k in names.items()} if lang == "hi" else {})


def window_statement(sentence: str, lang: str) -> tuple[str, str] | None:
    """(matter, tone) when the sentence states the dated windows of a matter."""
    for block, name, _, m in matched(sentence, lang):
        if block == "time" and name in ("good", "good_again", "care", "care_again"):
            matter = _matters(lang).get(m["matter"].casefold())
            if matter:
                return matter, "prepare" if name.startswith("care") else "support"
    return None


# -- A1 truncated periods ---------------------------------------------------------------------------------------
def window_edges(doc: Doc) -> dict[tuple[int, int], str]:
    """Months that are edges of the report's own windows, not of any period."""
    today, months = doc.report.as_of, doc.report.months
    edges: dict[tuple[int, int], str] = {}

    def add(day: date, name: str) -> None:
        edges.setdefault(_ym(day), name)

    add(today, "report_date")
    add(months[-1].end, "plan_end")
    add(today.replace(year=today.year + 5, day=1), "five_year_horizon")
    add(today.replace(year=today.year + 10, day=min(today.day, 28)), "ten_year_horizon")
    for k in range(1, 5):
        add(months[-1].end.replace(year=months[-1].end.year + k), "coming_year_bucket")
    for y in range(today.year, today.year + 7):
        add(date(y, 1, 1), "calendar_year")
    add(today + timedelta(days=365), "one_year_horizon")
    return edges


def real_boundaries(doc: Doc) -> set[tuple[int, int]]:
    """Months in which a computed period really starts or ends: Mahadasha, Antardasha and Saturn's stays. Pratyantar
    boundaries are left out: there is one almost every month, so they would excuse any date."""
    out: set[tuple[int, int]] = set()
    if not doc.chart.time_dependent:
        for m in doc.chart.timeline:
            out |= {_ym(m.start), _ym(m.end)}
            out |= {_ym(d) for a in m.children for d in (a.start, a.end)}
    else:  # without a birth time the periods are stretches of transit months, worked out again here
        saturn = sorted({(s.start, s.end) for e in doc.transits.saturn_episodes for s in e.stays}
                        | {(s.start, s.end) for s in doc.transits.saturn_periods})  # fmt: skip
        tones = tone_timeline(doc.chart, doc.report.as_of, saturn)
        for subject in SUBJECT_HOUSES:
            windows = subject_windows(doc.chart, tones, doc.report.as_of, subject)
            out |= {_ym(d) for t in windows for d in (t.start, t.end)}
    # a window may rightly stop where the month plan turns from one tone to the other (not at the plan's own edges)
    months = doc.report.months
    out |= {_ym(b.start) for a, b in zip(months, months[1:], strict=False) if a.tone != b.tone}
    horizon_start = doc.report.as_of - timedelta(days=DAYS_BACK)
    for e in doc.transits.saturn_episodes:
        out |= {_ym(d) for s in e.stays for d in (s.start, s.end) if d > horizon_start - timedelta(days=3000)}
    return out




def ingress_months(doc: Doc) -> frozenset:
    """Months in which Jupiter or Saturn changes sign: a question's window is cut there (QUESTION_MAP 0.2)."""
    return _ingresses(doc.report.as_of)


@cache
def _ingresses(today: date) -> frozenset:
    # a window running into the five years ahead may end with its Antardasha, several years further on
    start, end = today.replace(day=1, year=today.year - 6), today.replace(day=1, year=today.year + 12)
    return frozenset(_ym(d) for planet in ("jupiter", "saturn") for d in sign_changes(planet, start, end))


def check_a1(doc: Doc) -> list[Issue]:
    out: list[Issue] = []
    today = doc.report.as_of
    # the chart section: every row against the computed period
    if not doc.chart.time_dependent:
        real = {(m.lord, a.lord, str(a.start)): str(a.end) for m in doc.chart.timeline for a in m.children}
        real |= {
            (m.lord, a.lord, p.lord, str(p.start)): str(p.end)
            for m in doc.chart.timeline for a in m.children for p in a.children
        }  # fmt: skip
        for key in ("dashas", "pratyantar"):
            for row in doc.part1[key]:
                if "continues" in row:
                    past = today + timedelta(days=int(10 * 365.25) if key == "dashas" else 365)
                    if row["continues"] != (row["end"] > str(past)):
                        out.append(Issue("A1", "continues_mark_wrong", key, f"{row['lords']} {row['end']}"))
                end = real.get((*row["lords"], row["start"]))
                if end is None:
                    out.append(Issue("A1", "table_start_wrong", key, f"{row['lords']} from {row['start']}"))
                elif end != row["end"]:
                    what = f"{'-'.join(row['lords'])} shows end {row['end']}, computed {end}"
                    out.append(Issue("A1", "table_end_clipped", key, what))
    # the text: printed ranges against computed boundaries
    edges, real_months = window_edges(doc), real_boundaries(doc)
    for s, _, p in _paragraphs(doc):
        text = p["text"]
        windowed = [x for sentence in _sentences(text) if window_statement(sentence, doc.lang)
                    for x in spans_in(sentence, doc.lang)]  # fmt: skip
        stated = {x.text for x in windowed}
        for span in spans_in(text, doc.lang):
            # ranges with days are transit stays (checked by date below); the year blocks of "coming years"
            # without a birth time are not astrological periods
            if span.dated or (s["id"] == "coming_years" and doc.chart.time_dependent):
                continue
            for side, month in (("start", span.start), ("end", span.end)):
                if month in real_months or (span.text in stated and month in ingress_months(doc)):
                    continue
                if month in edges:
                    out.append(Issue("A1", f"text_{side}_is_{edges[month]}", s["id"], _short(f"{span.text} | {text}")))
                elif side == "end" and not doc.chart.time_dependent:
                    out.append(Issue("A1", "text_end_not_computed", s["id"], _short(f"{span.text} | {text}")))
        cut = {today + timedelta(days=DAYS_AHEAD): "transit_horizon", today - timedelta(days=DAYS_BACK): "lookback"}
        stays = {d for x in doc.transits.stays for d in (x.start, x.end)}
        for d in full_dates(text, doc.lang):
            if d in cut and d not in stays:
                out.append(Issue("A1", f"text_date_is_{cut[d]}", s["id"], _short(f"{d} | {text}")))
    return out


# -- A2 dasha level names ---------------------------------------------------------------------------------------
_PLANETS = ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu")


@cache
def _bare_pair(lang: str) -> re.Pattern:
    planets = "|".join(sorted((i18n.planet(p, lang) for p in _PLANETS), key=len, reverse=True))
    return re.compile(rf"<td>((?:{planets})(?:-(?:{planets})){{1,2}})(?=[< ])|दशा: ((?:{planets})-(?:{planets}))"
                      rf"|dasha: ((?:{planets})-(?:{planets}))")  # fmt: skip


def check_a2(doc: Doc) -> list[Issue]:
    out = []
    for s, _, p in _paragraphs(doc):
        out += [Issue("A2", "text_no_level", s["id"], _short(f"{m} | {p['text']}")) for m in
                dasha_mentions(p["text"], doc.lang)]  # fmt: skip
    for m in _bare_pair(doc.lang).finditer(doc.html):
        out.append(Issue("A2", "table_no_level", "pdf", next(g for g in m.groups() if g)))
    return out


# -- A3 one source of truth for windows -------------------------------------------------------------------------
def statements(doc: Doc) -> list[tuple[str, str, str, tuple[tuple, ...]]]:
    """(subject, tone, section, ranges) of every dated window statement. Subject "general" is the plan itself."""
    out = []
    tones = {tone: phrases()["tone"][tone][doc.lang] for tone in ("support", "prepare")}
    for s, _, p in _paragraphs(doc):
        for sentence in _sentences(p["text"]):
            spans = tuple((x.start, x.end) for x in spans_in(sentence, doc.lang))
            if s["id"] == "plan_12m" or s["id"] == "coming_years":
                tone = next((t for t, w in tones.items() if w in sentence), None)
                if not tone:
                    continue
                if not spans:  # a month of the plan
                    found = _date_pattern(doc.lang).search(sentence.translate(_ASCII))
                    if not found:
                        continue
                    month = int(found[3]), _months(doc.lang)[found[2]]
                    spans = ((month, _plus_months(month, 1)),)
                # a change inside a month, told with its date, is a second tone of that month and no contradiction
                told_with_date = full_dates(_BRACKET.sub("", sentence), doc.lang)
                subject = "change" if told_with_date and s["id"] == "plan_12m" else "general"
                out.append((subject, tone, s["id"], spans))
            elif spans and (stated := window_statement(sentence, doc.lang)):
                out.append((stated[0], stated[1], s["id"], spans))
    return out


def check_a3(doc: Doc) -> list[Issue]:
    out = []
    told = statements(doc)
    by_label: dict[tuple[str, str], dict[tuple, str]] = {}
    for subject, tone, section, spans in told:
        if subject not in ("general", "change"):
            by_label.setdefault((subject, tone), {}).setdefault(spans, section)
    for (subject, tone), versions in by_label.items():
        if len(versions) > 1:
            text = " / ".join(f"{sec}: " + ", ".join(f"{a}..{b}" for a, b in sp) for sp, sec in versions.items())
            out.append(Issue("A3", "label_two_ranges", f"{subject}:{tone}", _short(text)))
    general: dict[tuple[int, int], dict[str, str]] = {}
    changing: dict[tuple[int, int], set[str]] = {}
    for subject, tone, section, spans in told:
        if subject in ("general", "change"):
            for a, b in spans:
                for month in _between(a, b):
                    if subject == "change":
                        changing.setdefault(month, set()).add(tone)
                    else:
                        general.setdefault(month, {})[tone] = section
    for month, seen in sorted(general.items()):
        if len(seen) > 1 and month not in changing:
            out.append(Issue("A3", "month_two_tones_in_plan", str(month), f"{seen}"))
            break
    for subject, tone, section, spans in told:
        if subject in ("general", "change"):
            continue
        other = "prepare" if tone == "support" else "support"
        clash = [
            m for a, b in spans for m in _between(a, b)
            if other in general.get(m, {}) and tone not in general.get(m, {}) and tone not in changing.get(m, ())
        ]  # fmt: skip
        if clash:
            text = f"{section} calls {clash[0]} {tone} for {subject}; {general[clash[0]][other]} calls it {other}"
            out.append(Issue("A3", "window_against_plan", section, text))
    return out


# -- A4 report date ---------------------------------------------------------------------------------------------
def check_a4(doc: Doc) -> list[Issue]:
    out, chart, today = [], doc.chart, doc.report.as_of
    running = [] if chart.time_dependent else [p.lord for p in chart.running_dasha(today)]
    if doc.part1["header"]["dasha"] != running[:2]:
        out.append(Issue("A4", "header_dasha_stale", "header", f"{doc.part1['header']['dasha']} != {running[:2]}"))
    for key in ("dashas", "pratyantar"):
        for row in doc.part1[key]:
            is_now = row["start"] <= str(today) < row["end"]
            if row["current"] != is_now:
                out.append(Issue("A4", "current_flag_wrong", key, f"{row['lords']} {row['start']}"))
    first = doc.report.months[0]
    plan = next((s for s in doc.sections if s["id"] == "plan_12m"), None)
    if not plan:
        return out
    if first.start != today:
        out.append(Issue("A4", "first_month_before_report_date", "plan_12m",
                         f"report date {today}, plan starts {first.start}"))  # fmt: skip
    if not chart.time_dependent and first.dasha and first.dasha[-1] != running[-1]:
        what = f"on {today} pratyantar {running[-1]}, the plan tells {first.dasha[-1]} (of the 15th)"
        out.append(Issue("A4", "first_month_not_running_period", "plan_12m", what))
    for month, p in zip(doc.report.months, plan["paragraphs"], strict=False):
        if MAJORITY.search(p["text"]):
            out.append(Issue("A4", "majority_of_month", "plan_12m", _short(p["text"])))
        if chart.time_dependent:
            continue
        changes = [
            x.start for m in chart.timeline for a in m.children for x in a.children
            if max(month.start, today) < x.start < month.end
        ]  # fmt: skip
        missing = [d for d in changes if d not in full_dates(p["text"], doc.lang)]
        if missing:
            out.append(Issue("A4", "change_inside_month_not_shown", "plan_12m",
                             _short(f"changes on {missing[0]} | {p['text']}")))  # fmt: skip
    return out


# -- A5 internal scoring ----------------------------------------------------------------------------------------
def _focus_scores(report: Report) -> list:
    if report.transit is None:
        return []
    return [s for planet in report.transit.focus for s in report.transit.scores if s.planet == planet]


ENGINE_LABELS = ("steps", "work")


def check_a5(doc: Doc) -> list[Issue]:
    out = []
    # the score table had these two column titles; the plain "why" list under the same heading does not
    if f"<th>{i18n.t('score', doc.lang)}</th>" in doc.html or f"<th>{i18n.t('scoreFrom', doc.lang)}</th>" in doc.html:
        out.append(Issue("A5", "score_table_printed", "pdf", i18n.t("score", doc.lang)))
    for row in doc.part1["focus"]:
        if {"score", "reasons", "points"} & set(row):
            out.append(Issue("A5", "score_sent_to_app", "part1.focus", f"{row['id']}: score {row.get('score')}"))
    # the astrologer's breakdown: every label once, and a dignity point names its sign
    signs = [i18n.sign(i, doc.lang) for i in range(12)]
    for row, scored in zip(focus_breakdown(doc.report, doc.lang), _focus_scores(doc.report), strict=False):
        labels = [r["label"] for r in row["reasons"]]
        for label, n in Counter(labels).items():
            if n > 1:
                what = f"{row['id']}: '{label}' listed {n} times"
                out.append(Issue("A5", "dasha_levels_same_label", "part1.focus", what))
        for reason, shown in zip(scored.reasons, labels, strict=True):
            if reason.code == "dignity" and not any(x in shown for x in signs):
                out.append(Issue("A5", "dignity_points_name_no_sign", "part1.focus", f"{row['id']}: '{shown}'"))
    labels = [connectives(doc.lang)["reason"][k] for k in ENGINE_LABELS]
    for s, _, p in _paragraphs(doc):
        for label in labels:
            for _ in range(p["text"].count(f"({label})")):
                out.append(Issue("A5", "engine_label_in_text", s["id"], _short(p["text"])))
    return out


# -- A6 dignity wording -----------------------------------------------------------------------------------------
def check_a6(doc: Doc) -> list[Issue]:
    out = []
    for s, _, p in _paragraphs(doc):
        out += [Issue("A6", "own_or_exalted_text", s["id"], _short(p["text"])) for _ in
                VAGUE_DIGNITY.finditer(p["text"])]  # fmt: skip
    if VAGUE_DIGNITY.search(doc.html):
        out.append(Issue("A6", "own_or_exalted_table", "pdf", VAGUE_DIGNITY.search(doc.html)[0]))
    for row in doc.part1["planets"]:
        p = doc.chart.planets[row["id"]]
        real = dignity(row["id"], p.sign, p.degree)
        if row["dignity"] != i18n.DIGNITY_TERMS.get(real, real):
            out.append(Issue("A6", "dignity_wrong", "part1.planets", f"{row['id']}: {row['dignity']} != {real}"))
    for scored in _focus_scores(doc.report):
        now = next(x for x in doc.report.transit.planets if x.id == scored.planet)
        for reason in scored.reasons:
            if reason.code == "dignity":
                sign, state = reason.detail.split(":")
                real = dignity(scored.planet, int(sign), now.degree if int(sign) == now.sign else None)
                if state != real:
                    what = f"{scored.planet}: told {state}, is {real} in sign {sign}"
                    out.append(Issue("A6", "dignity_wrong", "planets_now", what))
    return out


# -- A7 explainable scores --------------------------------------------------------------------------------------
def inversions(rows: list[dict]) -> list[tuple[dict, dict]]:
    """For each house that scores below a house with fewer bindus, the worst such pair (higher bindus first)."""
    out = []
    for a in rows:
        worse = [b for b in rows if b["sav"] < a["sav"] and b["score"] > a["score"]]
        if worse:
            out.append((a, max(worse, key=lambda b: b["score"] - a["score"])))
    return out


def score_key_shown(html: str, lang: str) -> bool:
    """A line under the house-score heading that says what the /10 is made of."""
    start = html.find(i18n.t("houseScores", lang))
    block = html[start : html.find("</div>", start)] if start >= 0 else ""
    return "<p" in block


def check_a7(doc: Doc) -> list[Issue]:
    if score_key_shown(doc.html, doc.lang):
        return []
    return [
        Issue("A7", "more_bindus_lower_score", f"house {a['house']}",
              f"house {a['house']}: {a['sav']} points {a['score']}/10; house {b['house']}: {b['sav']} points "
              f"{b['score']}/10; no key printed")  # fmt: skip
        for a, b in inversions(doc.part1["house_scores"])
    ]


# -- sentences and the library ----------------------------------------------------------------------------------
def _key(text: str) -> str:
    return re.sub(r"[\W_]+", "", text, flags=re.UNICODE).casefold()


@cache
def reverse_library(lang: str) -> dict[str, str]:
    """Normalised library sentence -> entry key."""
    return {_key(v): key for key, entry in library(lang).items() for band in BANDS for v in entry[band]}


@cache
def _tag_index(lang: str) -> dict[str, list[str]]:
    tags = sentence_tags()
    return {_key(v): tags[key][band][i] for key, entry in library(lang).items() for band in BANDS
            for i, v in enumerate(entry[band])}  # fmt: skip


def library_tags(lang: str, key: str) -> list[str]:
    return _tag_index(lang)[key]


_BRACKET = re.compile(r"\s*\(([^()]*(?:\([^()]*\))?[^()]*)\)(?=\s*[.।!?]?$)")


def split_sentence(sentence: str, lang: str) -> tuple[str, str, str]:
    """(connector, body, factor in brackets). The running period named at the head of a sentence is no part of the
    body."""
    link = next((x for x in connectives(lang)["links"] if sentence.startswith(x)), "")
    rest = sentence[len(link) :]
    if found := _lead(lang).match(rest):
        rest = rest[found.end() :]
    found = _BRACKET.search(rest)
    factor = found[1] if found else ""
    body = rest[: found.start()] + rest[found.end() :] if found else rest
    known = reverse_library(lang)
    if ": " in body and _key(body) not in known and _key(body.split(": ", 1)[1]) in known:  # placement in front
        body = body.split(": ", 1)[1]
    return link, body, factor


@cache
def _lead(lang: str) -> re.Pattern:
    before, after = qa.phrases()["dasha_lead"][lang].split("{dasha}")
    return re.compile(f"{re.escape(before)}[^,]+?{re.escape(after)}")


# -- A8 question answers ----------------------------------------------------------------------------------------
SUBJECTS = ("career", "money", "education", "marriage", "children", "home", "health", "travel")
ALLIED = {
    "money": {"money", "trading"}, "trading": {"money", "trading"}, "home": {"home"}, "spiritual": {"spiritual"},
    "timing": set(SUBJECTS),
}  # fmt: skip
# A8 type as asked in the regression set -> the factor set of the question map that must answer it
ASKED_TYPE = {"career": "career_direction"}
TYPE_VARGA = {kind: varga for kind, (_, _, varga) in qa.TYPES.items() if varga}


def other_subjects(sentence: str, topic: str, lang: str) -> list[str]:
    """Subjects a sentence speaks of that the question did not ask about (heuristic: subjects.yaml words)."""
    allowed = ALLIED.get(topic, {topic})
    if topic in ("spiritual", "timing"):
        return []
    return [s for s in SUBJECTS if s not in allowed and topics_of.on_subject(sentence, s, lang)]


def question_sections(doc: Doc) -> list[tuple[int, dict]]:
    """The answered questions; one that gets a fixed text (narrator/sensitive.py) is no reading to check."""
    return [(int(s["id"].split("_")[1]), s) for s in doc.sections
            if s["id"].startswith("question_") and s.get("qtype") not in (WITHHELD, NOT_READ)]  # fmt: skip


def _reading(section: dict) -> list[str]:
    """The sentences of a section, without its basis line and the reading of the person's own plan (S9)."""
    told = [p for p in section["paragraphs"] if p.get("kind") not in ("basis", SITUATION)]
    return [x for p in told for x in _sentences(p["text"])]


def check_a8(doc: Doc) -> list[Issue]:
    out, lang = [], doc.lang
    reverse = reverse_library(lang)
    windows: dict[tuple, tuple[str, str]] = {}
    said_same: set[str] = set()
    for number, s in question_sections(doc):
        sid, topic, kind = s["id"], s.get("topic") or "timing", s.get("qtype") or ""
        asked = (doc.asked or {}).get(number, "")
        want = ASKED_TYPE.get(asked, asked)
        if want and want != kind:
            out.append(Issue("A8", "type_has_no_own_factor_set", sid, f"asked {asked}, answered as {kind or topic}"))
        sentences = _reading(s)
        unknown = phrases()["text"]["unknown_dates"][lang]
        sentences = [x for x in sentences if x not in unknown]
        first = matched(sentences[0], lang) if sentences else []
        direct = [("verdict", kind), *(("verdict_any", x) for x in ("supported", "conditions", "prepare"))]
        if kind == "career_direction":
            direct = [("fields", "lead")]
        if not kind:
            direct = [("open", "open")]
        needs = {qa.phrases()["need"][n][lang] for x in sentences for b, n, *_ in matched(x, lang)
                 if b == "reason" and n in qa.phrases()["need"]}  # fmt: skip
        if sentences and any(b.startswith("verdict") for b, *_ in first) and any(x in sentences[0] for x in needs):
            out.append(Issue("A8", "advice_given_twice", sid, _short(sentences[0])))
        if not any((b, n) in direct for b, n, *_ in first):
            out.append(Issue("A8", "no_direct_answer_first", sid, _short(sentences[0] if sentences else "")))
        ranges, practical, dated = [], False, False
        step = "money_trading" if topic == "trading" and kind not in ("trade", "compare") else kind or topic
        for sentence in sentences:
            dated = dated or bool(_date_pattern(lang).search(sentence.translate(_ASCII)))
            found = matched(sentence, lang)
            if window_statement(sentence, lang):
                ranges += [(x.start, x.end) for x in spans_in(sentence, lang)]
            if any(b == "time" and n == "same" for b, n, *_ in found):
                said_same.add(sid)
            practical = practical or any(b == "step" and n in (step, "library") for b, n, *_ in found)
            # every sentence of an answer carries the type's tag, or one that serves every type
            tags = {kind if b == "verdict_any" else t for b, _, t, _ in found}
            if not found:
                key = reverse.get(_key(split_sentence(sentence, lang)[1]))
                out.append(Issue("A8", "untagged_sentence", f"{sid}:{kind or topic}", _short(f"[{key}] {sentence}")))
            elif not tags & {"any", kind, step, topic}:
                out.append(Issue("A8", "other_subject_sentence", f"{sid}:{kind or topic}",
                                 _short(f"[{','.join(tags)}] {sentence}")))  # fmt: skip
        if not dated and not any(n.startswith(("none", "good_shared")) for x in sentences
                                 for b, n, *_ in matched(x, lang) if b == "time"):  # fmt: skip
            out.append(Issue("A8", "no_timing", sid, f"{asked or topic}: no date in the answer"))
        if not practical:
            out.append(Issue("A8", "no_practical_step", sid, asked or topic))
        if not doc.chart.time_dependent and kind != "career_direction" and (varga := TYPE_VARGA.get(kind)):
            name = qa.phrases()["varga"][varga][lang]
            if name.casefold() not in " ".join(p["text"] for p in s["paragraphs"]).casefold():
                out.append(Issue("A8", "divisional_chart_not_used", sid, f"{kind}: no {varga}"))
        if ranges:
            found_first = windows.setdefault(tuple(sorted(ranges)), (sid, kind or topic))
            if found_first[1] != (kind or topic) and sid not in said_same:
                what = f"{sid}:{kind or topic} has the windows of {found_first[0]}:{found_first[1]}, no reason given"
                out.append(Issue("A8", "same_windows_for_other_topic", sid, what))
    return out


# -- A9 section discipline --------------------------------------------------------------------------------------
SECTION_SUBJECTS = {
    "personality": set(), "career": {"career"}, "money": {"money"}, "learning": {"education"},
    "family": {"home", "children"}, "partnership": {"marriage"}, "health_mind": {"health", "spiritual"},
}  # fmt: skip


def check_a9(doc: Doc) -> list[Issue]:
    """Every library sentence in a section carries the section's tag or none ("general"); a second, keyword check
    reads the text itself."""
    out, lang, reverse = [], doc.lang, reverse_library(doc.lang)
    for s, _, p in _paragraphs(doc):
        allowed = SECTION_SUBJECTS.get(s["id"])
        if allowed is None or p.get("kind") == "basis":
            continue
        for sentence in _sentences(p["text"]):
            _, body, _ = split_sentence(sentence, lang)
            key = reverse.get(_key(body))
            if not key or key.startswith(("work_", "hours_", "exercise_", "meditation_")):
                continue
            own = set(library_tags(lang, _key(body)))
            if "removed" in own or (own != {"general"} and not own & allowed):
                out.append(Issue("A9", "off_topic_sentence", s["id"], _short(f"[{key}: {sorted(own)}] {sentence}")))
                continue
            spoken = [t for t in SUBJECTS if topics_of.on_subject(body, t, lang)]
            if spoken and not (allowed | own) & set(spoken):
                out.append(Issue("A9", "off_topic_sentence", s["id"],
                                 _short(f"[{key} -> {','.join(spoken)}] {sentence}")))  # fmt: skip
    family = next((s for s in doc.sections if s["id"] == "family"), None)
    if family and not any(x["id"] == "partnership" for x in doc.sections):
        partner = [p for p in family["paragraphs"] if "relationships_overall" in (p.get("basis_refs") or [])]
        if partner:
            out.append(Issue("A9", "partnership_without_heading", "family", _short(partner[0]["text"])))
    return out


# -- A10 narrator quality ---------------------------------------------------------------------------------------
# told as dated lists, not as readings: the sentence limit does not apply to them
LISTED = ("plan_12m", "coming_years", "planets_now")


def quality(doc: Doc) -> tuple[dict, list[Issue]]:
    """The score of one report (0..100) with its parts, and the A10 instances."""
    lang, out = doc.lang, []
    factors: dict[str, list[tuple[str, str]]] = {}
    seen: Counter = Counter()
    tips: Counter = Counter()
    total = linked_bad = long_sections = repeated = tip_bad = 0
    label = qa.phrases()["basis"]["label"][lang]
    timing = [_template(qa.phrases()["basis"][k][lang]) for k in ("dasha", "transit", "provisional", "back", "confirm")]
    for s in doc.sections:
        if s.get("qtype") in (WITHHELD, NOT_READ):
            continue
        sentences = _reading(s)
        total += len(sentences)
        links: Counter = Counter()
        basis = [p["text"] for p in s["paragraphs"] if p.get("kind") == "basis"]
        if (s["id"] in SECTION_SUBJECTS or s["id"].startswith("question_")) and len(basis) != 1:
            out.append(Issue("A10", "basis_line_missing_or_twice", s["id"], f"{len(basis)} basis lines"))
        if s["id"] != "planets_now":  # that section lists each planet's place, which other sections read
            for line in basis:
                for factor in line.removeprefix(f"{label}: ").rstrip(".।").split("; "):
                    if not any(t.fullmatch(factor) for t in timing):
                        factors.setdefault(factor, []).append((s["id"], line))
        for sentence in sentences:
            link, body, factor = split_sentence(sentence, lang)
            if link:
                links[link] += 1
            seen[_key(body)] += 1
            if seen[_key(body)] > 1:
                repeated += 1
                out.append(Issue("A10", "repeated_sentence", s["id"], _short(sentence)))
            for tip, pattern in TIPS[lang].items():
                if re.search(pattern, body, re.I):
                    tips[tip] += 1
                    if s["id"] != "health_mind" or tips[tip] > 1:
                        tip_bad += 1
                        out.append(Issue("A10", "lifestyle_tip_outside_health_or_twice", s["id"],
                                         _short(f"{tip}: {sentence}")))  # fmt: skip
        dense = sum(links.values()) > len(sentences) / 2
        twice = [x for x, n in links.items() if n > 1]
        # the month plan and the planets are dated lists: a connector there is one per entry at most
        if s["id"] not in LISTED and (dense or twice):
            linked_bad += 1
            out.append(Issue("A10", "connectors", s["id"],
                             f"{sum(links.values())} in {len(sentences)} sentences; repeated: {twice}"))  # fmt: skip
        elif s["id"] in LISTED and sum(links.values()) > len(sentences) / 2:
            linked_bad += 1
            out.append(Issue("A10", "connectors", s["id"], f"{sum(links.values())} in {len(sentences)} sentences"))
        if s["id"] not in LISTED and len(sentences) > BODY_LIMIT:
            long_sections += 1
            out.append(Issue("A10", "section_too_long", s["id"], f"{len(sentences)} sentences (limit {BODY_LIMIT})"))
    reused = 0
    for factor, uses in factors.items():
        for section, sentence in uses[1:]:
            reused += 1
            out.append(Issue("A10", "factor_used_again", section, _short(f"({factor}) x{len(uses)}: {sentence}")))
    off = sum(1 for i in (*check_a8(doc), *check_a9(doc))
              if i.code in ("other_subject_sentence", "off_topic_sentence", "untagged_sentence"))  # fmt: skip
    n, k = max(total, 1), max(len(doc.sections), 1)
    parts = {
        "repetition": (repeated + tip_bad) / n,
        "factor_reuse": reused / n,
        "off_topic": off / n,
        "connectors": linked_bad / k,
        "long_sections": long_sections / k,
    }
    penalty = (100 * (parts["repetition"] + parts["factor_reuse"] + parts["off_topic"])
               + 20 * parts["connectors"] + 20 * parts["long_sections"])  # fmt: skip
    score = round(max(0.0, 100 - penalty), 1)
    return {"score": score, "sentences": total, **{k: round(v, 3) for k, v in parts.items()}}, out


# -- Part B sections --------------------------------------------------------------------------------------------
def partb_texts(doc: Doc):
    """(block id, sentence) of every running line of the Part B blocks and of the yoga rows."""
    for block in (doc.part1.get("partb") or {}).get("blocks", []):
        for line in [*block["lines"], *(x for g in block["groups"] for x in g["lines"])]:
            yield from ((block["id"], sentence) for sentence in _sentences(line))
    for row in doc.part1.get("yogas", []):
        yield from (("yogas", sentence) for sentence in _sentences(row["line"]))


def check_partb(doc: Doc) -> list[Issue]:
    """The text rules of the report body on the Part B text, and its tables against the computed periods."""
    out, lang = [], doc.lang
    said = {_key(x) for s, _, p in _paragraphs(doc) if p.get("kind") != "basis" for x in _sentences(p["text"])}
    for where, sentence in partb_texts(doc):
        found = []
        plain = sentence.casefold()
        for sign in range(12):
            plain = plain.replace(i18n.sign(sign, lang).casefold(), " ")
        if any(contains(plain, phrase) for phrase in word_list("banned", lang)):
            found.append("banned_wording")
        if tips_in(sentence, lang):
            found.append("lifestyle_tip")
        if VAGUE_DIGNITY.search(sentence) or MAJORITY.search(sentence):
            found.append("vague_wording")
        if dasha_mentions(sentence, lang):
            found.append("dasha_without_level")
        if _key(sentence) in said:
            found.append("sentence_twice")
        said.add(_key(sentence))
        out += [Issue("B", code, f"partb:{where}", _short(sentence)) for code in found]
    blocks = {b["id"]: b for b in (doc.part1.get("partb") or {}).get("blocks", [])}
    if not blocks:
        return out
    drawn = {k.upper() for k in doc.part1["charts"] if k in ("d9", "d10")}
    reader = reader_of(doc.chart.birth.birth_date, doc.report.as_of, doc.person.life, doc.person.activity)
    if not reader.works:  # the chart of a career is not read for a child or after a working life
        drawn -= {"D10"}
    read = " ".join(g["heading"] for g in blocks.get("vargas", {}).get("groups", []))
    out += [Issue("B", "chart_without_reading", "partb:vargas", d) for d in sorted(drawn) if d not in read]
    periods = {(i18n.fmt_date(p.start, lang), i18n.fmt_date(p.end, lang))
               for m in doc.chart.timeline for p in (m, *m.children)}  # fmt: skip
    for table in blocks.get("dasha_life", {}).get("tables", []):
        out += [Issue("B", "date_not_computed", "partb:dasha_life", _short(" | ".join(row)))
                for row in table["rows"] if (row[1], row[2]) not in periods]  # fmt: skip
    if doc.chart.time_dependent and {"vargas", "dasha_life"} & set(blocks):
        out.append(Issue("B", "needs_birth_time", "partb", "a block that needs a birth time is printed"))
    return out


def audit_report(doc: Doc) -> tuple[list[Issue], dict]:
    """Every instance of A1-A10 in one report, and its quality score."""
    issues: list[Issue] = []
    for check in (check_a1, check_a2, check_a3, check_a4, check_a5, check_a6, check_a7, check_a8, check_a9,
                  check_partb):  # fmt: skip
        issues += check(doc)
    score, more = quality(doc)
    return issues + more, score


__all__ = ["CLASSES", "QUALITY_MIN", "Doc", "Issue", "audit_report", "quality"]
