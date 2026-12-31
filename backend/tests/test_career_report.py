"""Change order 13: what the report and the answers say about work, trade and money."""

import re
from functools import cache

import pytest

from backend.app.part1 import build_part1
from backend.app.pdf import render_html
from backend.app.service import person_of
from backend.narrator import career_section
from backend.narrator.composer import RulesNarrator
from backend.narrator.schema import Person
from backend.narrator.trace import Trace
from backend.narrator.validator import unlinked, validate
from engine.career import rules, settings
from tools import export_career_samples as samples
from tools import interchangeability as ic

LANGS = ("mr", "hi", "en")
CHARTS = 6


@cache
def built(n: int, lang: str):
    # of working age: someone past it is not read for a career (backend/audience.py, test_audience.py)
    birth = [b for b in ic.births(40, 13) if b["birth_date"].year >= 1970][n]
    data, chart, transits, report = samples.computed(birth, lang)
    trace = Trace()
    part1 = build_part1(chart, transits, report, lang, person=person_of(data), trace=trace)
    analysis = RulesNarrator().narrate(chart, report, person_of(data), lang)
    return data, chart, transits, report, part1, analysis, trace


def answers(analysis):
    return [s for s in analysis.sections if s.id.startswith("question_")]


def words(part1, analysis) -> str:
    text = [p.text for s in answers(analysis) for p in s.paragraphs]
    text += [c for s in answers(analysis) for t in s.tables for row in t.rows for c in row]
    for b in part1["partb"]["blocks"]:
        if b["id"].startswith("career_"):
            text += b["lines"] + [x for g in b["groups"] for x in g["lines"]]
            text += [c for t in b["tables"] for row in t["rows"] for c in row]
    return "\n".join(text)


@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("n", range(CHARTS))
def test_passes_the_checks_and_every_sentence_is_linked(n, lang):
    data, chart, transits, report, part1, analysis, trace = built(n, lang)
    assert validate(analysis, lang, chart, transits, report, person_of(data)) == {}
    assert unlinked(analysis, part1, trace) == []
    routes = [s.qtype for s in answers(analysis)]
    assert routes == ["compare", "trade", "business"]
    for section in answers(analysis):
        assert section.tables, section.id
    assert len(answers(analysis)[0].tables[0].rows) == 4  # job, business, farming and trade


@pytest.mark.parametrize("lang", LANGS)
def test_market_questions_are_trade_never_speculation_and_hedging_is_given(lang):
    for n in range(CHARTS):
        *_, part1, analysis, _ = built(n, lang)
        assert not career_section.SPECULATION.search(words(part1, analysis))
        trade = answers(analysis)[1]
        text = " ".join(p.text for p in trade.paragraphs)
        assert re.search(r"हेजिंग|Hedging", text)
        assert not re.search(r"keep a hedge|हेज ठेवा|हेज रखें", text)


def test_weighty_weakening_rules_are_named_and_unverified_rules_never():
    unread = [r for r in rules.load() if not rules.verified(r)]
    named = 0
    for n in range(CHARTS):
        data, chart, _, report, part1, analysis, _ = built(n, "en")
        reader = career_section.Reader(chart, report.as_of, "en", "seed")
        said = words(part1, analysis).casefold()
        for domain in reader.r["domains"].values():
            for h in domain["weakening"]:
                if h["rule_id"] and h["weight"] >= 3 and (text := reader.rule_text(h["rule_id"])):
                    named += 1
                    assert text.casefold() in said, h["rule_id"]
        assert not [r["id"] for r in unread if r["text"]["en"].rstrip(".").casefold() in said]
    assert named


def test_experience_shortens_the_preparation():
    birth = ic.births(1, 13)[0]
    data, chart, _, report = samples.computed(birth, "en")
    new = career_section.Reader(chart, report.as_of, "en", "s").phase_table()
    old = career_section.Reader(chart, report.as_of, "en", "s", 12).phase_table()
    assert "shortens" in old["caption"] and "shortens" not in new["caption"]
    assert Person(first_name="A").experience_years == 0


def test_unknown_time_prints_no_career_blocks_and_says_why():
    birth = {**ic.births(1, 13)[0], "time_accuracy": "unknown"}
    data, chart, transits, report = samples.computed(birth, "en")
    part1 = build_part1(chart, transits, report, "en", person=person_of(data))
    assert not [b for b in part1["partb"]["blocks"] if b["id"].startswith("career_")]
    analysis = RulesNarrator().narrate(chart, report, person_of(data), "en")
    assert validate(analysis, "en", chart, transits, report, person_of(data)) == {}
    assert "birth time" in answers(analysis)[0].paragraphs[0].text


def test_reports_stored_without_career_blocks_still_print():
    data, _, _, _, part1, analysis, _ = built(0, "mr")
    old = {**part1, "partb": {"version": 1, "blocks": [b for b in part1["partb"]["blocks"] if b["place"] != "career"]}}
    document = {
        "name": data.name, "lang": "mr", "status": "ready", "part1": old, "sections": analysis.model_dump()["sections"],
        "birth": data.birth.model_dump(mode="json"),
    }  # fmt: skip
    for section in document["sections"]:
        section.pop("tables")
    assert "career_weighing" not in render_html(document, "mr")


@pytest.mark.parametrize("n", range(CHARTS))
def test_the_first_option_and_the_money_readings_show_both_sides(n):
    """C3.3, C3.4: the comparison names what weakens the option it puts first, and a trade answer states gains and
    keeping them as two readings."""
    data, chart, _, report, _, analysis, _ = built(n, "en")
    reader = career_section.Reader(chart, report.as_of, "en", "s")
    compare, trade = answers(analysis)[:2]
    said = " ".join(p.text for p in compare.paragraphs).casefold()
    first = reader.r["comparison"]["ranked"][0]["option"]
    for domain in settings()["options"][first]["domains"]:
        for h in reader.r["domains"][domain]["weakening"]:
            if h["weight"] >= 3 and (text := reader.rule_text(h["rule_id"])):
                assert text.casefold() in said, h["rule_id"]
    text = " ".join(p.text for p in trade.paragraphs)
    gain, keep = (reader.say("verdict", reader.r["domains"][d]["verdict"])
                  for d in ("wealth_gain", "wealth_retention"))  # fmt: skip
    assert f"gains read as {gain} and keeping what is earned as {keep}" in text
