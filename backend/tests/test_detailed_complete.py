"""PROMPT 14 D4.2 and D4.3 (fast subset): every section is there, no table is empty, every interpretive sentence
has a rule id, and the printed report stays a book of the asked size. Made-up births only."""

import re
from datetime import date, time
from functools import cache

import pytest

from backend.app import pdf as _pdf  # noqa: F401 - the import order of the app
from backend.app.detailed import builder, render, rules
from backend.app.detailed.contract import SECTION_IDS, dump
from backend.app.detailed.validator import _blocks, resolver, validate
from backend.app.schemas import BirthData
from backend.app.service import birth_input
from engine import compute_chart
from engine.partb.yogas import rated_yogas
from tools import detailed_regression

LANGS = ("mr", "hi", "en")
ON = [s for s in SECTION_IDS if s != "lalkitab"]  # hidden while its source pages are pending


@cache
def built(lang: str, accuracy: str = "exact") -> dict:
    birth = BirthData(birth_date=date(1991, 3, 14), birth_time=time(6, 40), time_accuracy=accuracy,
                      place_name="Testgaon", latitude=18.52, longitude=73.86)  # fmt: skip
    ctx = builder.Ctx(chart=compute_chart(birth_input(birth)), birth=birth, name="Sample", lang=lang,
                      as_of=date(2026, 12, 26))  # fmt: skip
    return dump(builder.build(ctx))


def walk(document: dict, kind: str):
    return [(s["id"], b) for s in document["sections"] for b in _blocks(s["blocks"]) if b["type"] == kind]


@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("accuracy", ["exact", "unknown"])
def test_every_section_is_complete(lang, accuracy):
    document = built(lang, accuracy)
    assert [s["id"] for s in document["sections"]] == ON
    assert all(s["title"] and s["intro"] and s["blocks"] for s in document["sections"])
    for where, table in walk(document, "table"):
        assert table["head"] and table["rows"] and all(len(r) == len(table["head"]) for r in table["rows"]), where
    resolves = resolver()
    for where, rule in walk(document, "rule"):
        assert rule["rule_ids"] and all(resolves(i) for i in rule["rule_ids"]), (where, rule["text"])
        assert rule["source"], (where, rule["text"])
    for where, claim in walk(document, "claim"):
        assert claim["for"] or claim["against"] or claim["see"], (where, claim["title"])
    assert validate(document, private=("Sample", "Testgaon")) == []


def test_only_yogas_the_engine_finds_get_a_text():
    birth = BirthData(birth_date=date(1991, 3, 14), birth_time=time(6, 40), time_accuracy="exact",
                      place_name="Testgaon", latitude=18.52, longitude=73.86)  # fmt: skip
    present = {y.id for y in rated_yogas(compute_chart(birth_input(birth))) if y.status == "present"}
    section = next(s for s in built("en")["sections"] if s["id"] == "yogas")
    table = next(b for b in section["blocks"] if b["type"] == "table")
    formed = [r for r in table["rows"] if isinstance(r[1], dict)]  # an absent yoga carries no colour
    assert len(formed) == len(present)
    assert len([b for b in section["blocks"] if b["type"] == "claim"]) <= len(present)


def test_birth_condition_practices_are_listed(monkeypatch):
    from backend.app.detailed.sections import remedies

    monkeypatch.setattr(remedies, "birth_conditions", lambda chart: (["gandanta"], []))
    birth = BirthData(birth_date=date(1991, 3, 14), birth_time=time(6, 40), time_accuracy="exact",
                      place_name="Testgaon", latitude=18.52, longitude=73.86)  # fmt: skip
    ctx = builder.Ctx(chart=compute_chart(birth_input(birth)), birth=birth, name="Sample", lang="en",
                      as_of=date(2026, 12, 26))  # fmt: skip
    ids = [i for b in remedies.build(ctx).blocks if b.type == "rule" for i in b.rule_ids]
    assert {r["id"] for r in rules.match("remedies", {"birth": "gandanta"})} <= set(ids)


@pytest.mark.parametrize("lang", LANGS)
def test_printed_text_has_no_raw_ids_or_english_citations(lang):
    html = re.sub(r"<style>.*?</style>|<svg.*?</svg>|<[^>]+>", " ", render.render_html(built(lang)), flags=re.S)
    assert not re.search(r"\b(bphs|sav|bb|jg|ik|sb)\.\w+", html)
    assert not re.search(r"\*\s*(sun|moon|mars|mercury|jupiter|venus|saturn)\b", html)
    if lang != "en":
        assert not re.search(r"BPHS|Phaladeepika|Saravali|slokas|verses|paraphrased", html)


def test_printed_report_is_not_over_the_asked_size():
    pages, sections = detailed_regression.section_pages(render.render_pdf(built("en")))
    assert pages <= 80  # no minimum: the owner asked for a shorter report
    assert len(sections) == len(ON)


def test_regression_people_build_and_pass():
    chosen = detailed_regression.people(2)
    assert [c["group"] for c in chosen[:5]] == ["dummy"] * 5
    assert len(detailed_regression.people()) == 305
    for case, lang in zip((chosen[4], chosen[-1]), ("mr", "hi"), strict=True):
        data = detailed_regression.document(case, lang)
        assert validate(data, private=(case["name"], case["birth"]["place_name"])) == []


def test_the_moon_can_be_the_year_lord():
    """Found by the regression run: the transit themes have no Moon entry."""
    case = next(c for c in detailed_regression.people() if c["id"] == "r_uniform_13")
    data = detailed_regression.document(case, "en")
    assert any("Moon is the year lord" in b["text"] for _, b in walk(data, "rule"))
