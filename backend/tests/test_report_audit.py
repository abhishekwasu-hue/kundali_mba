"""The A1-A10 checks of change order 10: each must see its defect and stay quiet without it; the regression set
must be the same every time and cover what the scope rule lists."""

from collections import Counter
from datetime import date

import pytest
from pydantic import ValidationError

from backend.findings.transits import Reason
from backend.findings.windows import monthly_plan, subject_windows
from backend.narrator import audit, qa
from backend.narrator.composer import RulesNarrator
from backend.narrator.validator import validate
from engine.models import BirthInput
from tests.regression_set import QUESTION_TYPES, QUOTAS, REJECTED, cases
from tools.report_audit import LANGS, build_docs, run, static_checks


@pytest.fixture(scope="module")
def built():
    case = cases()[0]  # Rohan, the first dummy profile
    return {lang: build_docs(case, lang, 0) for lang in LANGS}


def doc(built, sections=(), lang="en", **changes):
    full = built[lang][0]
    fields = {**full.__dict__, "sections": list(sections), "html": "", **changes}
    return audit.Doc(**fields)


def section(sid, *texts, **extra):
    return {"id": sid, "title": sid, "paragraphs": [{"text": t, "basis_refs": []} for t in texts], **extra}


def codes(issues):
    return Counter(i.code for i in issues)


def test_regression_set_is_fixed_and_covers_the_scope():
    everything = cases()
    assert everything == cases()
    groups = Counter(c["group"] for c in everything)
    assert sum(groups[g] for g in QUOTAS) >= 300 and set(QUOTAS) | {"golden", "dummy"} <= set(groups)
    assert all(1900 <= c["birth"]["birth_date"].year <= 2050 for c in everything if c["group"] in QUOTAS)
    assert all(abs(c["birth"]["latitude"]) >= 55 for c in everything if c["group"] == "high_latitude")
    assert all(c["as_of"] > c["birth"]["birth_date"] for c in everything)
    assert any(c["birth"]["time_accuracy"] == "unknown" for c in everything)
    assert len({c["group"] for c in cases(20)}) >= 8
    assert len(QUESTION_TYPES) == 10


@pytest.mark.parametrize("bad", REJECTED, ids=lambda b: b["id"])
def test_edge_inputs_are_rejected(bad):
    with pytest.raises(ValidationError):
        BirthInput(**{k: v for k, v in bad.items() if k != "id"})


@pytest.mark.parametrize("lang", LANGS)
def test_dates_are_read_back_in_every_language(lang):
    from backend import i18n

    a, b = date(2027, 3, 5), date(2028, 11, 30)
    text = f"x {i18n.month_year(a, lang)} - {i18n.month_year(b, lang)}, {i18n.fmt_date(b, lang)}."
    assert [(s.start, s.end) for s in audit.spans_in(text, lang)] == [((2027, 3), (2028, 11))]
    assert audit.full_dates(text, lang) == [b]


def test_a1_clipped_row_and_window_edge(built):
    full = built["en"][0]
    row = dict(full.part1["dashas"][-1], end="2027-01-01", continues=False)
    clipped = doc(built, part1={**full.part1, "dashas": [row], "pratyantar": []})
    assert codes(audit.check_a1(clipped)) == {"table_end_clipped": 1}
    edge = doc(built, [section("money", "Good periods to move ahead: December 2026 - January 2027.")],
               part1={**full.part1, "dashas": [], "pratyantar": []})  # fmt: skip
    assert "text_start_is_report_date" in codes(audit.check_a1(edge))


def test_a2_level_names():
    assert audit.dasha_mentions("सध्या गुरू-शुक्र दशा चालू आहे", "mr") == ["गुरू-शुक्र दशा"]
    assert audit.dasha_mentions("(गुरू दशा)", "mr") == ["गुरू दशा"]
    assert not audit.dasha_mentions("गुरू महादशा – शुक्र अंतर्दशा (शुक्र प्रत्यंतर दशा)", "mr")
    assert not audit.dasha_mentions("Jupiter Mahadasha - Venus Antardasha", "en")
    assert audit.dasha_mentions("the Jupiter-Venus dasha", "en")


def test_a3_same_label_two_ranges(built):
    said = qa.phrases()["time"]["good"]["en"]
    matter = qa.phrases()["matter"]["money"]["en"]
    text = said.format(matter=matter, periods="January 2028 - March 2028")
    other = said.format(matter=matter, periods="January 2029 - March 2029")
    two = doc(built, [section("question_1", text, topic="money"), section("question_2", other, topic="money")])
    assert codes(audit.check_a3(two)) == {"label_two_ranges": 1}
    one = doc(built, [section("question_1", text, topic="money"), section("question_2", text, topic="money")])
    assert not audit.check_a3(one)


def test_a4_first_month_and_header(built):
    full = built["en"][0]
    plan = [s for s in full.sections if s["id"] == "plan_12m"]
    assert not audit.check_a4(doc(built, plan))
    first = full.report.months[0]
    early = full.report.model_copy(update={"months": [first.model_copy(update={"start": first.start.replace(day=1)}),
                                                       *full.report.months[1:]]})  # fmt: skip
    silent = [section("plan_12m", *("No date here." for _ in full.report.months))]
    found = set(codes(audit.check_a4(doc(built, silent, report=early))))
    assert {"first_month_before_report_date", "change_inside_month_not_shown"} <= found
    header = {**full.part1["header"], "dasha": ["sun", "sun"]}
    assert "header_dasha_stale" in codes(audit.check_a4(doc(built, part1={**full.part1, "header": header})))


def test_a5_a6_scores_and_vague_dignity(built):
    full = built["en"][0]
    assert not audit.check_a5(doc(built)) and not audit.check_a6(doc(built))
    focus = [{"id": "jupiter", "score": 8, "reasons": []}]
    assert set(codes(audit.check_a5(doc(built, part1={**full.part1, "focus": focus})))) == {"score_sent_to_app"}
    assert "score_table_printed" in codes(audit.check_a5(doc(built, html="<th>Score</th>")))
    # two dasha levels under one label, and a dignity point that names no sign
    scored = next(s for s in full.report.transit.scores if s.planet == full.report.transit.focus[0])
    reasons = [Reason(code="dasha", detail="mahadasha", points=3)] * 2
    scores = [scored.model_copy(update={"reasons": reasons}) if s is scored else s for s in full.report.transit.scores]
    twice = full.report.model_copy(update={"transit": full.report.transit.model_copy(update={"scores": scores})})
    assert "dasha_levels_same_label" in codes(audit.check_a5(doc(built, report=twice)))
    vague = doc(built, [section("planets_now", "Its own or exalted sign helps.")])
    assert codes(audit.check_a6(vague)) == {"own_or_exalted_text": 1}


def test_a7_inversion_needs_a_key(built):
    rows = [{"house": 1, "sav": 30, "score": 4.0}, {"house": 2, "sav": 20, "score": 6.0}]
    part1 = {**built["en"][0].part1, "house_scores": rows}
    assert codes(audit.check_a7(doc(built, part1=part1))) == {"more_bindus_lower_score": 1}
    keyed = "<h2>House scores</h2><p>The score also weighs the lord.</p><table></table></div>"
    assert not audit.check_a7(doc(built, part1=part1, html=keyed))


def test_a8_a9_a10_on_a_real_report(built):
    for lang, (full, answers) in built.items():
        assert not audit.check_a8(answers), lang
        assert not audit.check_a8(full) and not audit.check_a9(full), lang
        score, issues = audit.quality(full)
        assert score["score"] >= audit.QUALITY_MIN and not issues, (lang, issues)


def test_a8_sees_a_sentence_of_another_type_and_a_missing_direct_answer(built):
    answers = built["en"][1]
    first = dict(answers.sections[0])
    stray = {"text": "This sentence belongs to no answer template.", "basis_refs": []}
    wrong = {**first, "paragraphs": [stray, *first["paragraphs"]]}
    found = codes(audit.check_a8(doc(built, [wrong], asked=answers.asked)))
    assert found["untagged_sentence"] and found["no_direct_answer_first"]


def test_a9_sees_a_library_sentence_under_the_wrong_heading(built):
    from backend.narrator.library import library, sentence_tags

    key, band, i = next(
        (k, b, n) for k, bands in sentence_tags().items() for b, rows in bands.items()
        for n, tags in enumerate(rows) if tags == ["marriage"]
    )  # fmt: skip
    misplaced = section("money", library("en")[key][band][i])
    assert codes(audit.check_a9(doc(built, [misplaced]))) == {"off_topic_sentence": 1}


def test_a10_sees_length_brackets_tips_and_a_missing_basis_line(built):
    long = section("career", *(f"Step number {n} is ready." for n in range(9)))
    tip = section("money", "Take a walk every evening (house of wealth).")
    score, issues = audit.quality(doc(built, [long, tip]))
    found = set(codes(issues))
    assert {"section_too_long", "factor_in_brackets_after_sentence", "lifestyle_tip_outside_health_or_twice",
            "basis_line_missing_or_twice"} <= found  # fmt: skip
    assert score["score"] < audit.QUALITY_MIN


def test_a10_a_plain_section_scores_full_marks(built):
    plain = section("career", "Your work has room to grow. Plan one step this week.")
    plain["paragraphs"].append({"text": "Based on: Saturn: house of work.", "basis_refs": [], "kind": "basis"})
    score, issues = audit.quality(doc(built, [plain]))
    assert score["score"] == 100 and not issues


def test_sentence_tags_match_the_library():
    from tools import tag_library

    assert tag_library.main(["--check"]) == 0


def test_static_texts_are_scanned():
    assert not {c for c, *_ in static_checks()} & {f"A{n}" for n in range(1, 8)}


def test_no_instance_and_quality_over_a_sample_of_every_group():
    """The gate of change order 10, Part A: every group of the regression set, all three languages. CI fails when a
    report has any A1-A10 instance or scores below the quality threshold setting."""
    results = run(24, LANGS)
    found = {(cls, code) for r in results for cls, code, _, _ in r["counts"]}
    assert not found and not any(r["errors"] for r in results)
    low = {(r["id"], lang) for r in results for lang, x in r["scores"].items() if x["score"] < audit.QUALITY_MIN}
    assert not low


def test_one_timeline_feeds_every_window(built):
    """A3: the month plan and every subject's windows are read from the report's one tone timeline."""
    full = built["en"][0]
    report, chart = full.report, full.chart
    assert report.months == monthly_plan(chart, report.as_of, report.tones)
    edges = {d for t in report.tones for d in (t.start, t.end)}
    for subject in ("money", "career", "education"):
        for window in subject_windows(chart, report.tones, report.as_of, subject):
            assert {window.start, window.end} <= edges


@pytest.mark.parametrize(
    "text, problem",
    [
        ("Your Venus dasha helps.", "dasha without its level"),
        ("Its own or exalted sign helps.", "vague dignity"),
        ("Most of the month is calm.", "month told by its larger part"),
    ],
)
def test_the_validator_rejects_what_the_reports_must_not_say(built, text, problem):
    full = built["en"][0]
    analysis = RulesNarrator().narrate(full.chart, full.report, full.person, "en")
    assert not validate(analysis, "en", full.chart, full.transits, full.report, full.person)
    analysis.sections[0].paragraphs[0].text = text
    problems = validate(analysis, "en", full.chart, full.transits, full.report, full.person)
    assert any(p.startswith(problem) for p in problems[analysis.sections[0].id])
