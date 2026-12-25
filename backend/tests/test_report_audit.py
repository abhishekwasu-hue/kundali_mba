"""The A1-A10 checks of change order 10: each must see its defect and stay quiet without it; the regression set
must be the same every time and cover what the scope rule lists."""

from collections import Counter
from datetime import date

import pytest
from pydantic import ValidationError

from backend.narrator import audit
from engine.models import BirthInput
from tests.regression_set import QUESTION_TYPES, QUOTAS, REJECTED, cases
from tools.report_audit import LANGS, build_docs, static_checks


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
    row = dict(full.part1["dashas"][-1], end="2027-01-01")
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
    text = "Periods that favour this are January 2028 - March 2028."
    other = "Periods that favour this are January 2029 - March 2029."
    two = doc(built, [section("question_1", text, topic="money"), section("question_2", other, topic="money")])
    assert codes(audit.check_a3(two)) == {"label_two_ranges": 1}
    one = doc(built, [section("question_1", text, topic="money"), section("question_2", text, topic="money")])
    assert not audit.check_a3(one)


def test_a4_first_month_and_header(built):
    full = built["en"][0]
    plan = doc(built, [s for s in full.sections if s["id"] == "plan_12m"])
    assert {"first_month_before_report_date", "change_inside_month_not_shown"} <= set(codes(audit.check_a4(plan)))
    header = {**full.part1["header"], "dasha": ["sun", "sun"]}
    assert "header_dasha_stale" in codes(audit.check_a4(doc(built, part1={**full.part1, "header": header})))


def test_a5_a6_scores_and_vague_dignity(built):
    full = built["en"][0]
    clean = {**full.part1, "focus": []}
    assert not audit.check_a5(doc(built, part1=clean)) and not audit.check_a6(doc(built, part1=clean))
    reasons = [{"code": c, "points": 3, "targets": []} for c in ("dasha", "dasha", "own_or_exalted")]
    focus = [{"id": "jupiter", "score": 8, "reasons": reasons}]
    found = codes(audit.check_a5(doc(built, part1={**full.part1, "focus": focus})))
    assert set(found) == {"score_sent_to_app", "dasha_levels_same_label", "dignity_points_name_no_sign"}
    vague = doc(built, [section("planets_now", "Its own or exalted sign helps.")], part1=clean)
    assert codes(audit.check_a6(vague)) == {"own_or_exalted_text": 1}


def test_a7_inversion_needs_a_key(built):
    rows = [{"house": 1, "sav": 30, "score": 4.0}, {"house": 2, "sav": 20, "score": 6.0}]
    part1 = {**built["en"][0].part1, "house_scores": rows}
    assert codes(audit.check_a7(doc(built, part1=part1))) == {"more_bindus_lower_score": 1}
    keyed = "<h2>House scores</h2><p>The score also weighs the lord.</p><table></table></div>"
    assert not audit.check_a7(doc(built, part1=part1, html=keyed))


def test_a8_a9_a10_on_a_real_report(built):
    for lang, (full, answers) in built.items():
        found = codes(audit.check_a8(answers))
        assert found["no_direct_answer_first"] == len(QUESTION_TYPES), lang
        assert found["type_has_no_own_factor_set"], lang
        assert "partnership_without_heading" in codes(audit.check_a9(full)), lang
        score, issues = audit.quality(full)
        assert 0 <= score["score"] < audit.QUALITY_MIN and issues, lang


def test_a10_a_plain_section_scores_full_marks(built):
    plain = doc(built, [section("career", "Your work has room to grow. Plan one step this week.")])
    score, issues = audit.quality(plain)
    assert score["score"] == 100 and not issues


def test_static_texts_are_scanned():
    assert {c for c, *_ in static_checks()} >= {"A5", "A6", "A8"}
