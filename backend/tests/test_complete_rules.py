"""PROMPT 18, C6: the answer keys of tests/fixtures/complete (fictional births) and the C4 validators. The page count
of all six is checked in CI by tools/export_complete_samples.py --check."""

import copy
from datetime import date, timedelta

import pytest

from backend.app import service
from backend.app.complete import builder, validator
from backend.app.detailed.contract import dump
from backend.app.schemas import ProfileData
from engine import compute_chart
from engine.complete import compute_complete
from tools.export_complete_samples import context, fixtures

DIRECTION = {"strong": "favourable", "good": "favourable", "moderate": "mixed", "weak": "care"}
CASES = fixtures()
NAMES = ("active_trader", "family_business", "job_in_homeland", "lives_abroad", "married_with_children",
         "near_varga_cusp")  # fmt: skip


def test_the_six_answer_keys_are_there():
    assert tuple(CASES) == NAMES


@pytest.mark.parametrize("name", NAMES)
def test_verdicts_and_windows_match_the_answer_key(name):
    case = CASES[name]
    person = ProfileData(**case["input"])
    got = compute_complete(compute_chart(service.birth_input(person.birth)), date.fromisoformat(case["as_of"]),
                           person.complete, person.gender)  # fmt: skip
    expect = case["expect"]
    for chapter, found in got["chapters"].items():
        assert {n: DIRECTION[v["level"]] for n, v in found["verdicts"].items()} == expect[chapter], chapter
    for want in expect["windows"]:
        near = timedelta(days=want["tolerance_days"])  # one pratyantar
        assert any(
            abs(w["start"] - date.fromisoformat(want["start"])) <= near
            and abs(w["end"] - date.fromisoformat(want["end"])) <= near
            for w in got["chapters"][want["chapter"]]["windows"][want["purpose"]]
        ), want
    for chapter, purpose in expect.get("no_windows", ()):
        assert got["chapters"][chapter]["windows"][purpose] == [], purpose
    if "low_vargas" in expect:
        assert got["sensitivity"]["low"] == expect["low_vargas"]


@pytest.fixture(scope="module")
def built():
    """The married fixture: it asks about an affair, so the private rules have something to guard."""
    ctx = context(CASES["married_with_children"], "mr")
    document = dump(builder.compose(ctx))
    return document, (ctx.name, *ctx.settings["complete"].questions)


def problems(built, change=None) -> list[str]:
    document, private = built
    document = copy.deepcopy(document)
    if change:
        change(document)
    return validator.validate(document, private=private)


def section(document: dict, sid: str) -> dict:
    return next(s for s in document["sections"] if s["id"] == sid)


def note(text: str, **more) -> dict:
    return {"type": "note", "id": None, "keep": False, "page_break": False, "dense": 0, "text": text,
            "rule_ids": []} | more  # fmt: skip


def test_a_composed_patrika_passes(built):
    assert problems(built) == []


def test_c41_scale_words_and_short_intros(built):
    def scale(d):
        section(d, "income")["blocks"].append(note("लहान रक्कम गुंतवून व्यापार सुरू करा आणि नोंद ठेवा."))

    def short(d):
        section(d, "income")["intro"] = ["उत्पन्न पाहा."]

    assert any("scale word" in p for p in problems(built, scale))
    assert any("full sentence" in p for p in problems(built, short))


def test_c41_a_weakening_rule_needs_its_card(built):
    def strip(d):
        for s in d["sections"]:
            for k, block in enumerate(s["blocks"]):
                if block["type"] == "claim" and (card := next((b for b in block["against"] if b["type"] == "factor"),
                                                              None)):  # fmt: skip
                    s["blocks"][k]["against"] = [
                        {"type": "rule", "id": None, "keep": False, "page_break": False, "dense": 0,
                         "text": card["what"], "rule_ids": card["rule_ids"], "source": card["source"] or "-",
                         "polarity": "care", "detail": None}
                    ]  # fmt: skip
                    return
        raise AssertionError("no carded claim")

    assert any("without its card" in p for p in problems(built, strip))


def test_c41_personality_comes_before_verdicts(built):
    def move(d):
        d["sections"].insert(1, d["sections"].pop([s["id"] for s in d["sections"]].index("career")))

    assert any("before the personality chapter" in p for p in problems(built, move))


def test_c43_the_sensitivity_note_is_said_once(built):
    said = [b for b in section(built[0], "vargas")["blocks"] if b["type"] == "note"][-1]["text"]

    def again(d):
        section(d, "career")["blocks"].append(note(said))

    assert any("sensitivity said 2 times" in p for p in problems(built, again))


def test_c45_dated_rows_carry_date_and_period(built):
    def table(d):
        return next(b for b in section(d, "timeline")["blocks"] if b["type"] == "table")

    def undated(d):
        table(d)["rows"][0][0] = "लवकरच"

    def spelled(d):
        section(d, "career")["blocks"].append(note("हा काळ १ जानेवारी २०३० पासून सुरू होतो असे दिसते."))

    assert any("without its dates" in p for p in problems(built, undated))
    assert any("not in DD-MM-YYYY" in p for p in problems(built, spelled))


def test_c46_the_page_count_has_limits():
    assert not validator.page_problems(100) and not validator.page_problems(80, timed=False)
    assert validator.page_problems(94) and validator.page_problems(106) and validator.page_problems(94, timed=True)


def test_c63_the_extramarital_answer_stays_in_the_questions(built):
    document, _ = built
    private = [b for b in section(document, "questions")["blocks"] if b["id"] == "private"]
    assert private
    for s in document["sections"]:
        if s["id"] != "questions":
            assert not validator.PRIVATE_WORDS.search(str(s)), s["id"]
            assert all(b["id"] != "private" for b in s["blocks"])

    def leak(d):
        section(d, "glance")["blocks"].append(note("विवाहबाह्य संबंधाची शक्यता येथे लिहू नये."))

    def moved(d):
        section(d, "timeline")["blocks"].append(copy.deepcopy(private[0]))

    assert any("glance: private subject" in p for p in problems(built, leak))
    assert any("timeline: private block" in p for p in problems(built, moved))


@pytest.mark.parametrize("lang", ["hi", "en"])
def test_other_languages_pass_the_validators(lang):
    ctx = context(CASES["married_with_children"], lang)
    document = dump(builder.compose(ctx))
    assert validator.validate(document, private=(ctx.name, *ctx.settings["complete"].questions)) == []


def test_c47_the_compare_table_is_printed_when_values_are_given():
    ctx = context(CASES["near_varga_cusp"], "mr")
    basic = section(dump(builder.compose(ctx)), "basic")
    assert any(b.get("caption") == "दुसऱ्या गणनेशी तुलना" for b in basic["blocks"])
