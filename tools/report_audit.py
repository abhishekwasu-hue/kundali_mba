"""Change order 10: scan the regression set for the defect classes A1-A10 and write the audit report.

    python tools/report_audit.py --out docs/review/REPORT_AUDIT.md      # the whole set, all three languages
    python tools/report_audit.py --sample 24 --check                    # for CI: exit 1 on any instance or a low score

For every case and language it builds what a user gets: the full kundli report (the free report; a paid report is a
subset of its sections, filtered after the same composition), the chart section the PDF, web and app show, the PDF's
HTML, and an answer to each of the ten question types of A8. The checks are in backend/narrator/audit.py.
"""

import argparse
import os
import re
import sys
import traceback
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.app import pdf, service  # noqa: E402
from backend.app.part1 import build_part1  # noqa: E402
from backend.narrator import audit  # noqa: E402
from backend.narrator.composer import RulesNarrator, _Composer  # noqa: E402
from backend.narrator.schema import Person  # noqa: E402
from backend.narrator.trace import Trace  # noqa: E402
from backend.narrator.validator import unlinked  # noqa: E402
from engine.models import BirthInput  # noqa: E402
from tests.regression_set import QUESTION_TYPES, cases  # noqa: E402

LANGS = ("mr", "hi", "en")
KEEP = 2  # examples kept per (class, code, language) and case

# code -> where the cause is: (file, pattern on the line)
_C, _B, _P, _T = (
    "backend/narrator/composer.py", "backend/findings/builder.py", "backend/app/part1.py",
    "backend/report_templates/report.html",
)  # fmt: skip
CAUSES = {
    "table_end_clipped": (_P, r'"end": str\(min\(a\.end, horizon\)\)'),
    "text_start_is_report_date": (_C, r"Timing\(start=max\(a\.start, self\.today\)"),
    "text_end_is_report_date": (_C, r"def periods\("),
    "text_start_is_plan_end": (_C, r"Timing\(start=max\(a\.start, begin\)"),
    "text_end_is_ten_year_horizon": (_B, r"Timing\(start=max\(a\.start, today\), end=min\(a\.end, end\)"),
    "text_end_is_calendar_year": (_C, r'"end": min\(t\.end, after\)'),
    "text_start_is_calendar_year": (_C, r'"start": max\(t\.start, first\)'),
    "text_end_is_one_year_horizon": (_C, r'"end": min\(t\.end, end\)'),
    "text_start_is_coming_year_bucket": (_C, r"def year_tones"),
    "text_end_is_coming_year_bucket": (_C, r"def year_tones"),
    "text_end_is_plan_end": (_C, r'"end": min\(t\.end, end\)'),
    "text_end_is_five_year_horizon": (_C, r"end = self\.today\.replace\(year=self\.today\.year \+ 5"),
    "text_end_not_computed": (_C, r"def periods\("),
    "text_date_is_transit_horizon": ("engine/transits.py", r"stays\.append\(SignStay\(planet=planet, sign=sign, "
                                     r"start=entered, end=end\)\)"),  # fmt: skip
    "text_date_is_lookback": ("engine/transits.py", r"entered, sign = start,"),
    "text_no_level": ("content/interpretations/mr/connectives.yaml", r"^  dasha:"),
    "continues_mark_wrong": (_P, r'"continues":'),
    "table_no_level": ("backend/i18n/__init__.py", r"def dasha_label"),
    "label_two_ranges": (_C, r"def closers"),
    "window_against_plan": (_C, r"def best\("),
    "month_two_tones_in_plan": (_C, r"def year_tones"),
    "first_month_before_report_date": (_B, r"first = date\(year, month, 1\)\n?"),
    "first_month_not_running_period": (_B, r"_pratyantar_lords\(chart, first \+ timedelta\(days=14\)\)"),
    "change_inside_month_not_shown": (_B, r"_pratyantar_lords\(chart, first \+ timedelta\(days=14\)\)"),
    "score_table_printed": (_T, r'\{% if part1\.focus %\}'),
    "score_sent_to_app": (_P, r'"focus": \[\] if report\.transit is None'),
    "dasha_levels_same_label": ("backend/findings/transits.py", r'add\("dasha", cfg\["dasha"\]\[level\], level\)'),
    "dignity_points_name_no_sign": (_P, r'"targets": r\.detail\.split'),
    "engine_label_in_text": (_C, r'self\.why\("steps"\)'),
    "own_or_exalted_text": ("backend/narrator/transit_phrases.yaml", r"^  own_or_exalted:"),
    "own_or_exalted_table": ("backend/i18n/strings.yaml", r"^score_own_or_exalted"),
    "more_bindus_lower_score": (_T, r"for h in part1\.house_scores"),
    "no_direct_answer_first": (_C, r'intro = self\.words\["question"\]\["intro"\]'),
    "type_has_no_own_factor_set": (_C, r"^TOPIC_HOUSES"),
    "other_subject_sentence": (_C, r"accept=lambda text: topics_of\.on_subject"),
    "no_timing": (_C, r"def windows\(self, houses"),
    "no_practical_step": (_C, r"def topic_steps"),
    "divisional_chart_not_used": (_C, r"def area_items"),
    "same_windows_for_other_topic": (_C, r"windows = self\.agreed\(self\.windows\(houses\)\)"),
    "off_topic_sentence": (_C, r"def area_items"),
    "partnership_without_heading": (_C, r'"family": lambda'),
    "repeated_sentence": (_C, r"def once_only"),
    "lifestyle_tip_outside_health_or_twice": (_C, r"def work_items"),
    "connectors": (_C, r"def paragraphs"),
    "section_too_long": (_C, r"^TARGET_WORDS"),
    "factor_used_again": (_C, r"def area_items"),
    "factor_in_brackets_after_sentence": (_C, r'return f"\{text\[:-1\]\.rstrip\(\)\} \(\{item\.reason\}\)'),
}  # fmt: skip

# what each class's check can and cannot see
LIMITS = {
    "A1": "Table rows are compared exactly. Text is printed by month, so a clipped end that falls in the same month as "
          "a real boundary passes, and pratyantar boundaries are not accepted as real (too dense to tell apart). "
          "Ranges include the report's favourable and patient windows, not only astrological periods; "
          "'text_end_not_computed' is an end that is neither a period boundary nor a known window edge, so read "
          "those before fixing.",
    "A2": "Every 'X dasha' / 'X-Y dasha' in text and every bare lord pair in the PDF tables. A level named by other "
          "words than महादशा/अंतर्दशा/प्रत्यंतर would be reported. The Flutter app's own rows are not rendered here.",
    "A3": "Windows are recognised from the current templates (phrases.yaml, qa_phrases.yaml). Windows of different "
          "topics may differ by design; only the same label twice and clashes with the plan's tone are counted.",
    "A4": "Header, current flags and month plan are structural. 'Current' claims made in free prose are not parsed.",
    "A5": "Score table, app data, the astrologer breakdown's labels and the two engine labels in brackets. Other "
          "internal wording is not sought.",
    "A6": "The vague phrase is searched as text; the planet table's dignity is compared with engine.positions.",
    "A7": "Structural. A house is counted when another with fewer bindus scores higher and no key line is printed.",
    "A8": "Each answer's factor set is read from its qtype, and every sentence must match a template filed under "
          "that type or serving every type (qa_phrases.yaml). Whether a condition of QUESTION_MAP.md is the right "
          "astrology is not checkable.",
    "A9": "Every library sentence has topic tags (sentence_tags.yaml); a keyword rule reads the text as a second "
          "check. The tags themselves come from that rule over the three languages, not from a person.",
    "A10": "Repetition, connectors, factor reuse (basis lines), length, brackets, basis lines and lifestyle words "
           "are counted. Not detectable: whether a sentence follows from its factor and whether it reads as one "
           "voice. A person has to read the samples.",
    "B": "Banned words, lifestyle tips, vague wording, unlevelled dasha names, a sentence printed twice, dasha table "
         "dates, D9/D10 readings and blocks that need a birth time. Whether the astrology is right is not checkable.",
}  # fmt: skip
TITLES = {
    "A1": "Truncated periods", "A2": "Dasha level names", "A3": "One source of truth for windows",
    "A4": "Report-date correctness", "A5": "Internal scoring stays internal", "A6": "Dignity wording",
    "A7": "Explainable scores", "A8": "Question-specific answers", "A9": "Section discipline",
    "A10": "Narrator quality", "B": "Part B sections (B1-B10)",
}  # fmt: skip


def report_type(where: str) -> str:
    if where.startswith("partb"):
        return "chart data (PDF, web, app)"
    if where.startswith("question_"):
        return "questions"
    if where == "pdf" or where.startswith("house "):
        return "PDF tables"
    if where in ("header", "dashas", "pratyantar", "part1.focus", "part1.planets"):
        return "chart data (PDF, web, app)"
    return "report text (free, paid)"


TYPES = ("report text (free, paid)", "questions", "chart data (PDF, web, app)", "PDF tables")


def _strip(html: str) -> str:
    return re.sub(r"<style>.*?</style>|<svg.*?</svg>", "", html, flags=re.DOTALL)


def computed(case: dict) -> tuple:
    """(birth, chart, transits, findings): the same for every language, so it is worked out once."""
    birth = BirthInput(**case["birth"])
    return birth, *service.compute(birth, case["as_of"])


def build_docs(case: dict, lang: str, index: int, made: tuple | None = None) -> tuple[audit.Doc, audit.Doc]:
    """(the whole report, the answers to all ten question types)."""
    birth, chart, transits, report = made or computed(case)
    own = case["own_questions"].get(lang)
    if own:
        asked_in_report = [("", category, text) for category, text in own]
    else:  # three of the ten types, in turn over the set
        asked_in_report = [(t, c, q[lang]) for t, c, q in (QUESTION_TYPES[(index * 3 + k) % 10] for k in range(3))]
    person = Person(first_name=case["name"], questions=[{"category": c, "text": q} for _, c, q in asked_in_report])
    trace = Trace()
    part1 = build_part1(chart, transits, report, lang, person=person, trace=trace)
    analysis = RulesNarrator().narrate(chart, report, person, lang)
    if loose := unlinked(analysis, part1, trace):  # S10
        raise ValueError(f"{len(loose)} reading sentences without a chart condition, first: {loose[0][:80]}")
    sections = analysis.model_dump()["sections"]
    document = {
        "name": case["name"], "lang": lang, "status": "ready", "part1": part1, "sections": sections,
        "birth": birth.model_dump(mode="json"),
    }  # fmt: skip
    html = _strip(pdf.render_html(document, lang))
    full = audit.Doc(lang, chart, transits, report, person, part1, sections, html,
                     {n: t for n, (t, _, _) in enumerate(asked_in_report, 1) if t})  # fmt: skip
    # all ten in one composer, as ten questions of one report would be written
    ten = [{"category": c, "text": t[lang]} for _, c, t in QUESTION_TYPES]
    writer = _Composer(chart, report, Person(first_name=case["name"], questions=ten), lang)
    answers = [writer.section(f"question_{n}").model_dump() for n in range(1, len(QUESTION_TYPES) + 1)]
    if chart.time_dependent:
        for s in answers[:1]:
            s["paragraphs"][0]["text"] = f'{writer.phrase("text", "unknown_dates")} {s["paragraphs"][0]["text"]}'
    general = [s for s in sections if s["id"] in ("plan_12m", "coming_years")]
    asked = {n: t for n, (t, _, _) in enumerate(QUESTION_TYPES, 1)}
    part = {**part1, "dashas": [], "pratyantar": [], "focus": [], "planets": []}
    return full, audit.Doc(lang, chart, transits, report, person, part, answers + general, "", asked)


def audit_case(job: tuple[int, dict, tuple[str, ...]]) -> dict:
    index, case, langs = job
    result = {"id": case["id"], "group": case["group"], "counts": Counter(), "examples": [], "scores": {},
              "hit": set(), "errors": []}  # fmt: skip
    made = None
    for lang in langs:
        try:
            made = made or computed(case)
            full, answers = build_docs(case, lang, index, made)
            issues, score = audit.audit_report(full)
            # A8 and the questions' windows are judged on the ten-type set
            issues = [i for i in issues if i.cls != "A8" and not (i.cls != "A10" and i.where.startswith("question_"))]
            for check in (audit.check_a1, audit.check_a2, audit.check_a3, audit.check_a6, audit.check_a8):
                issues += [i for i in check(answers)
                           if i.cls == "A8" or "question_" in i.where or "question_" in i.text]  # fmt: skip
            # the answers keep the section limits too; repetition across ten questions at once is no report
            issues += [i for i in audit.quality(answers)[1] if i.where.startswith("question_") and i.code in
                       ("section_too_long", "factor_in_brackets_after_sentence", "connectors",
                        "basis_line_missing_or_twice", "lifestyle_tip_outside_health_or_twice")]  # fmt: skip
            result["scores"][lang] = score
        except Exception as error:  # a chart that cannot be reported on is itself a finding
            where = traceback.extract_tb(error.__traceback__)[-1]
            said = f" ({error})" if isinstance(error, ValueError) else ""
            at = f"{Path(where.filename).name}:{where.lineno}"
            result["errors"].append(f"{lang}: {type(error).__name__}{said} at {at}")
            continue
        kept: Counter = Counter()
        for issue in issues:
            kind = report_type(issue.where)
            result["counts"][(issue.cls, issue.code, lang, kind)] += 1
            result["hit"].add((issue.cls, lang))
            kept[issue.code] += 1
            if kept[issue.code] <= KEEP:
                result["examples"].append((issue.cls, issue.code, lang, issue.where, issue.text))
    return result


def static_checks() -> list[tuple[str, str, str, int, str]]:
    """Fixed texts of the free features and screens with a defect on any chart: (class, lang, file, line, text)."""
    out = []
    files = sorted((ROOT / "content" / "free").glob("*_*.yaml")) + [ROOT / "backend/narrator/transit_phrases.yaml"]
    for path in files:
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for lang in LANGS:
                if audit.dasha_mentions(line, lang):
                    out.append(("A2", lang, str(path.relative_to(ROOT)), n, line.strip()[:120]))
            if audit.VAGUE_DIGNITY.search(line):
                out.append(("A6", "-", str(path.relative_to(ROOT)), n, line.strip()[:120]))
    app = ROOT / "app/lib/screens/result.dart"
    for n, line in enumerate(app.read_text(encoding="utf-8").splitlines(), 1):
        if "l.scoreFrom" in line or "f['score']" in line:
            out.append(("A5", "-", "app/lib/screens/result.dart", n, "the app shows the focus-planet score table"))
    if not (ROOT / "docs/narrator/QUESTION_MAP.md").exists():
        out.append(("A8", "-", "docs/narrator/QUESTION_MAP.md", 0, "missing: no factor set per question type"))
    return out


def cause(code: str) -> str:
    if code not in CAUSES:
        return "-"
    file, pattern = CAUSES[code]
    pattern = pattern.removesuffix(r"\n?")
    for n, line in enumerate((ROOT / file).read_text(encoding="utf-8").splitlines(), 1):
        if re.search(pattern, line):
            return f"{file}:{n}"
    return file


def merge(results: list[dict]) -> dict:
    total: Counter = Counter()
    reports: dict = defaultdict(set)
    examples: dict = defaultdict(list)
    for r in results:
        total.update(r["counts"])
        for cls, lang in r["hit"]:
            reports[(cls, lang)].add(r["id"])
        for cls, code, lang, where, text in r["examples"]:
            examples[(cls, code)].append((r["id"], r["group"], lang, where, text))
    return {"total": total, "reports": reports, "examples": examples}


def pick_examples(found: dict, cls: str, codes: list[str], n: int = 5) -> list[tuple]:
    """Up to n, every code first, then other languages and groups."""
    out, turn = [], 0
    while len(out) < n and turn < n:
        for code in codes:
            rows = found["examples"][(cls, code)]
            wanted = LANGS[(len(out) + turn) % 3]
            row = next((r for r in rows if r[2] == wanted and r[0] not in {x[1][0] for x in out}), None)
            if row and len(out) < n:
                out.append((code, row))
        turn += 1
    return out


def _cell(text: str) -> str:
    return text.replace("|", "\\|").replace("<", "&lt;")


def write_report(results: list[dict], langs: tuple[str, ...], static: list, out_name: str = "") -> str:
    found = merge(results)
    total = found["total"]
    n = len(results)
    groups = Counter(r["group"] for r in results)
    out = [
        f"# Report audit (change order 10, {'after' if 'AFTER' in out_name else 'before'} the fixes)", "",
        f"Written by `python tools/report_audit.py --out docs/review/{out_name}`; do not edit by hand. "
        "Checks: `backend/narrator/audit.py`. Regression set: `tests/regression_set.py`.", "",
        f"Scanned: {n} births x {len(langs)} languages = {n * len(langs)} kundli reports, plus the ten A8 question "
        f"types for each ({n * len(langs) * len(QUESTION_TYPES)} answers). Groups: "
        + ", ".join(f"{k} {v}" for k, v in sorted(groups.items())) + ".",
        "A paid report is a subset of the kundli report's sections (same composition), so it has the same instances. "
        "Matching, panchang, muhurta, festivals and varshaphal were not composed per chart; their fixed texts are in "
        "the last section.",
        "Instances are occurrences, so one cause repeats across reports. 'questions' counts come from the ten-type "
        "answers, each composed on its own.", "",
        "## Summary", "",
        "| Class | " + " | ".join(f"{x} instances" for x in langs) + " | births affected | "
        + " | ".join(TYPES) + " |",
        "|" + "---|" * (len(langs) + len(TYPES) + 2),
    ]  # fmt: skip
    for cls in audit.CLASSES:
        by_lang = [sum(v for k, v in total.items() if k[0] == cls and k[2] == lang) for lang in langs]
        by_type = [sum(v for k, v in total.items() if k[0] == cls and k[3] == t) for t in TYPES]
        hit = set().union(*(found["reports"][(cls, lang)] for lang in langs))
        out.append(f"| {cls} {TITLES[cls]} | " + " | ".join(map(str, by_lang)) + f" | {len(hit)} of {n} | "
                   + " | ".join(map(str, by_type)) + " |")  # fmt: skip
    out += ["", "## Quality score (A10)", "",
            f"Threshold: {audit.QUALITY_MIN:g} of 100 (`REPORT_QUALITY_MIN`). Score = 100 - 100 x (repetition + factor "
            "reuse + off-topic share of sentences) - 20 x (bracket share + share of sections with bad connectors + "
            "share of over-long sections).", "",
            "| Language | min | 10% | median | 90% | max | below threshold | mean parts |",
            "|---|---|---|---|---|---|---|---|"]  # fmt: skip
    for lang in langs:
        rows = [r["scores"][lang] for r in results if lang in r["scores"]]
        if not rows:
            continue
        s = sorted(x["score"] for x in rows)
        parts = ", ".join(f"{k} {sum(x[k] for x in rows) / len(rows):.2f}" for k in rows[0]
                          if k not in ("score", "sentences"))  # fmt: skip
        out.append(f"| {lang} | {s[0]} | {s[len(s) // 10]} | {s[len(s) // 2]} | {s[len(s) * 9 // 10]} | {s[-1]} | "
                   f"{sum(x < audit.QUALITY_MIN for x in s)} of {len(s)} | {parts} |")  # fmt: skip
    for cls in audit.CLASSES:
        codes = sorted({k[1] for k in total if k[0] == cls}, key=lambda c: -sum(
            v for k, v in total.items() if k[1] == c and k[0] == cls))  # fmt: skip
        out += ["", f"## {cls} {TITLES[cls]}", "", f"Detection: {LIMITS[cls]}", ""]
        if not codes:
            out.append("No instance found.")
            continue
        out += ["| Defect | " + " | ".join(langs) + " | cause |", "|" + "---|" * (len(langs) + 2)]
        for code in codes:
            counts = [sum(v for k, v in total.items() if k[:3] == (cls, code, lang)) for lang in langs]
            out.append(f"| {code} | " + " | ".join(map(str, counts)) + f" | `{cause(code)}` |")
        out += ["", "Examples:", ""]
        for code, (case, _, lang, where, text) in pick_examples(found, cls, codes):
            out.append(f"- `{code}` - `{case}` ({lang}, {where}), cause `{cause(code)}`: {_cell(text)}")
    errors = [(r["id"], e) for r in results for e in r["errors"]]
    out += ["", "## Charts that could not be reported on", ""]
    if any(e for _, e in errors if "EphemerisRange" in e):
        out += ["A birth at the last day of the supported range has no report date inside the ephemeris, so it "
                "cannot be scanned (outside the 1900-2050 scope).", ""]
    out += [f"- `{case}` {error}" for case, error in errors[:40]] or ["None."]
    if len(errors) > 40:
        out.append(f"- ... {len(errors)} in all")
    out += ["", "## Fixed texts (all charts)", "", "| Class | lang | file:line | text |", "|---|---|---|---|"]
    out += [f"| {cls} | {lang} | `{file}:{line}` | {_cell(text)} |" for cls, lang, file, line, text in static]
    return "\n".join(out) + "\n"


def run(sample: int | None = None, langs: tuple[str, ...] = LANGS, jobs: int | None = None) -> list[dict]:
    todo = [(i, case, langs) for i, case in enumerate(cases(sample))]
    jobs = jobs or os.cpu_count() or 1
    if jobs == 1:
        return [audit_case(j) for j in todo]
    with ProcessPoolExecutor(jobs) as pool:
        return list(pool.map(audit_case, todo, chunksize=2))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", type=int, help="only this many cases, spread over the groups (CI)")
    parser.add_argument("--langs", default=",".join(LANGS))
    parser.add_argument("--jobs", type=int)
    parser.add_argument("--out", type=Path, help="write the Markdown report here")
    parser.add_argument("--check", action="store_true", help="exit 1 on any instance or a score below the threshold")
    args = parser.parse_args(argv)
    langs = tuple(args.langs.split(","))
    results = run(args.sample, langs, args.jobs)
    found, static = merge(results), static_checks()
    for cls in audit.CLASSES:
        counts = {lang: sum(v for k, v in found["total"].items() if k[0] == cls and k[2] == lang) for lang in langs}
        print(cls, TITLES[cls], counts)
    errors = sum(len(r["errors"]) for r in results)
    low = sum(s["score"] < audit.QUALITY_MIN for r in results for s in r["scores"].values())
    print(f"cases {len(results)}, errors {errors}, reports below quality threshold {low}, static {len(static)}")
    if args.out:
        args.out.write_text(write_report(results, langs, static, args.out.name), encoding="utf-8")
    return 1 if args.check and (found["total"] or errors or low or static) else 0


if __name__ == "__main__":
    raise SystemExit(main())
