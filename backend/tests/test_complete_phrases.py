"""Change order 18: the words of the complete patrika, the dasha phala, the question answers and the two new cards.
Every birth here is fictional."""

import re
from datetime import date, time
from functools import cache
from types import SimpleNamespace

import pytest

from backend.app.complete import phrases, questions
from backend.karma import library, textcheck
from backend.karma.contract import card
from engine.chart import compute_chart
from engine.complete import CompleteInputs, compute_complete
from engine.complete.config import load
from engine.complete.income import FACTOR_IDS
from engine.models import BirthInput

AS_OF = date(2026, 12, 27)
LANGS = textcheck.LANGS
FILES = sorted(p.stem for p in phrases.HERE.glob("*.yaml"))
FIELD = re.compile(r"\{(\w+)\}")


@cache
def chart(accuracy="exact"):
    return compute_chart(BirthInput(birth_date=date(1985, 3, 14), birth_time=time(7, 40), latitude=18.52,
                                    longitude=73.86, utc_offset_minutes=330, time_accuracy=accuracy))  # fmt: skip


def context(lang, accuracy="exact", **inputs):
    return SimpleNamespace(chart=chart(accuracy), lang=lang, as_of=AS_OF, cache={},
                           settings={"complete": CompleteInputs(**inputs), "gender": "female"})  # fmt: skip


@pytest.mark.parametrize("name", FILES)
def test_every_phrase_has_three_languages_and_follows_the_text_rules(name):
    bad = []
    for key, entry in phrases.phrases(name).items():
        assert set(entry) == set(LANGS), key
        assert len({frozenset(FIELD.findall(t)) for t in entry.values()}) == 1, key
        for lang, text in entry.items():
            filled = FIELD.sub("2", text)
            if key.startswith(("label_", "interest_", "talent_")):  # names put into a list
                bad += [(key, lang, p) for p in textcheck.scale_words(filled, lang)]
                continue
            # the names put into a sentence are words too; numbers stand in for them here
            found = [p for p in textcheck.problems(filled, lang) if p not in ("short", "jargon")]
            if len(textcheck.words(filled)) < 5:
                found.append("short")
            bad += [(key, lang, p) for p in found]
    assert not bad


def test_labels_cover_every_id_of_the_config():
    cfg, common = load(), phrases.phrases("common")
    wanted = [f"label_section_{s['id']}" for s in cfg["sections"]]
    wanted += [f"label_subject_{p}" for p in cfg["purposes"]] + [f"label_event_{e}" for e in cfg["events"]]
    assert not [k for k in wanted if k not in common]
    assert not [a for a in cfg["assets"] if f"label_asset_{a}" not in phrases.phrases("wealth")]


@pytest.mark.parametrize("accuracy", ["exact", "unknown"])
@pytest.mark.parametrize("lang", LANGS)
def test_every_reason_action_and_window_of_the_chapters_can_be_said(lang, accuracy):
    result = compute_complete(chart(accuracy), AS_OF,
                              CompleteInputs(family_business={"kind": "shop"}, trading="active"), "female")  # fmt: skip
    for chapter in result["chapters"].values():
        for reason in chapter["reasons"]:
            phrases.reason(reason, lang, chart(accuracy))
        for stream in chapter["data"].get("streams", []):
            assert all(phrases.reason(r, lang)["text"] for r in stream["reasons"])
        for asset in chapter["data"].get("assets", []):
            assert all(phrases.reason(r, lang)["text"] for r in asset["reasons"])
        for a in chapter["actions"]:
            assert "{" not in phrases.action(a, lang)
        for factor in chapter["data"].get("foreign", {}).get("factors", []):
            if factor["present"]:
                assert "{" not in phrases.foreign_text(factor["id"], factor["params"], lang)
    for row in result["timeline"]:
        assert "{" not in phrases.window_text(row, lang)


def test_dasha_phala_runs_from_twenty_years_back_to_the_last_age():
    found = compute_complete(chart(), AS_OF)["dasha_phala"]
    rows = found["rows"]
    assert found["from"] == date(2006, 12, 27) and found["to"] == date(2070, 3, 14)
    assert rows[0]["start"] <= found["from"] < rows[0]["end"] and rows[-1]["start"] < found["to"] <= rows[-1]["end"]
    assert all(a["end"] == b["start"] for a, b in zip(rows, rows[1:], strict=False))
    assert any(r["matched"] for r in rows) and {r["mark"] for r in rows} <= {"opportunity", "plan_ahead", "care"}


QUESTIONS = {
    "career": "When will I get a promotion at my job?", "travel": "Will I settle abroad?",
    "business": "Should I start my own business?", "trading": "How will trading go for me?",
    "marriage": "कधी होईल माझे लग्न?", "children": "When will we have children?",
    "home": "When can we buy a house?", "health": "How will my health be?", "education": "Will I pass my exam?",
    "general": "What should I know?",
}  # fmt: skip


@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("topic", QUESTIONS)
def test_a_question_gets_a_direct_answer(topic, lang):
    got = questions.answer(context(lang), QUESTIONS[topic])
    assert got["topic"] == topic and got["direct"] and got["actions"] and not got["private"]
    for text in [got["direct"], got["limit_note"] or "", *got["actions"], *(w["text"] for w in got["windows"])]:
        assert "{" not in text
        assert not [p for p in textcheck.problems(text, lang) if p not in ("short", "jargon")] or not text
    assert all(w["end"] > AS_OF and w["md"] for w in got["windows"])


def test_without_a_birth_time_no_dates_are_given():
    got = questions.answer(context("en", "unknown"), QUESTIONS["career"])
    assert not got["windows"] and "birth time" in got["limit_note"]


@pytest.mark.parametrize("text", ["Will my husband have an affair?", "विवाहबाह्य संबंध होतील का?"])
def test_a_question_outside_the_marriage_is_private_and_gives_no_count_or_date(text):
    got = questions.answer(context("en"), text)
    assert got["private"] and got["topic"] == "outside_marriage" and not got["windows"]
    assert "do not read a verdict" in got["limit_note"]


def test_law_questions_state_the_limit():
    got = questions.answer(context("en"), "Will my visa be approved?")
    assert got["topic"] == "travel" and "outside astrology" in got["limit_note"]


@pytest.mark.parametrize("factor_id", FACTOR_IDS)
def test_the_new_factors_have_cards(factor_id):
    assert library.find([factor_id])
    for lang in LANGS:
        assert not textcheck.card_problems(card([factor_id], lang), lang)
