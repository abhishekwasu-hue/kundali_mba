"""PROMPT 14: the cover, basic, charts, vargas, jaimini and glossary sections. Made-up births only."""

from datetime import date, time

import pytest

from backend.app import pdf as _pdf  # noqa: F401 - the import order of the app
from backend.app.detailed import builder
from backend.app.detailed.contract import dump
from backend.app.detailed.sections.charts import star_and_sub
from backend.app.detailed.sections.vargas import changing_lagnas
from backend.app.detailed.validator import validate
from backend.app.schemas import BirthData
from backend.app.service import birth_input
from engine import compute_chart
from engine.constants import VIMSHOTTARI
from engine.vargas import VARGAS

MINE = ("cover", "basic", "charts", "vargas", "jaimini", "glossary")


def make(lang="mr", accuracy="exact", clock=time(6, 40)):
    birth = BirthData(birth_date=date(1991, 3, 14), birth_time=clock, time_accuracy=accuracy, place_name="Testgaon",
                      latitude=18.52, longitude=73.86)  # fmt: skip
    chart = compute_chart(birth_input(birth))
    return builder.Ctx(chart=chart, birth=birth, name="नमुना", lang=lang, as_of=date(2026, 12, 26))


def blocks(section, kind):
    return [b for b in section["blocks"] if b["type"] == kind]


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
@pytest.mark.parametrize("accuracy", ["exact", "approximate_15min", "unknown"])
def test_sections_build_and_pass_the_checks(lang, accuracy):
    document = dump(builder.build(make(lang, accuracy), only=MINE))
    assert [s["id"] for s in document["sections"]] == list(MINE)
    problems = validate(document, private=("नमुना", "Testgaon"))
    assert [p for p in problems if not p.startswith("missing section")] == []


def test_vargas_are_four_to_a_page_with_a_cited_line_each():
    section = dump(builder.build(make("en"), only=("vargas",)))["sections"][0]
    grids = blocks(section, "grid")
    assert [len(g["items"]) for g in grids] == [4, 4, 4, 4]
    assert [r["rule_ids"][0] for r in blocks(section, "rule")] == [f"bphs.varga.D{d}" for d in VARGAS]
    counts = blocks(section, "table")[-1]["rows"]
    assert len(counts) == 7 and all(0 <= int(row[1]) <= 16 for row in counts)


def test_changing_lagnas_are_marked():
    ctx = make("en")
    changed = changing_lagnas(ctx)
    assert 60 in changed  # a shashtiamsa lasts about two minutes
    section = dump(builder.build(ctx, only=("vargas",)))["sections"][0]
    marked = [i["title"] for g in blocks(section, "grid") for i in g["items"] if i["mark"]]
    assert len(marked) == len(changed)
    assert changing_lagnas(make("en", "unknown")) == []


def test_sub_lords_follow_the_vimshottari_proportions():
    assert star_and_sub(0) == ("ketu", "ketu")
    ketu = VIMSHOTTARI[0][1] / 120 * 360 / 27
    assert star_and_sub(ketu + 1e-6) == ("ketu", "venus")
    assert star_and_sub(360 / 27 - 1e-6) == ("ketu", "mercury")
    assert star_and_sub(360 / 27) == ("venus", "venus")


def test_without_a_birth_time_no_lagna_is_drawn():
    section = dump(builder.build(make("en", "unknown"), only=("charts",)))["sections"][0]
    assert [i["title"] for i in blocks(section, "grid")[0]["items"]] == ["Moon chart"]
    assert blocks(section, "table")[0]["rows"][0][0] != "Lagna"
