"""The rule-library sections of the detailed patrika, built for dummy charts in the three languages."""

from datetime import date

import pytest

from backend.app.detailed import builder, rules
from backend.narrator.validator import contains, word_list
from engine.chart import compute_chart
from engine.models import BirthInput

SECTIONS = ("yogas", "dashas", "houses", "planets", "remedies")


def _ctx(lang, day="1990-04-14", clock="06:40", **kw):
    birth = BirthInput(birth_date=day, birth_time=clock, latitude=18.52, longitude=73.86, **kw)
    return builder.Ctx(compute_chart(birth), birth, "Dummy", lang, date(2026, 6, 1))


def _texts(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for key, value in node.items():
            if key not in ("id", "type", "rule_ids", "source", "tone", "status", "polarity", "system"):
                yield from _texts(value)
    elif isinstance(node, (list, tuple)):
        for value in node:
            yield from _texts(value)


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_sections_build_with_cited_and_clean_text(lang):
    ctx = _ctx(lang)
    for section_id in SECTIONS:
        section = builder.build_section(section_id, ctx)
        assert section.id == section_id and section.blocks
        for raw in _texts(section.model_dump(mode="json", by_alias=True)):
            text = raw.replace("Cancer", "")  # the sign, not the illness the word list means
            assert not [p for p in word_list("banned", lang) if contains(text, p)], text
            assert not [p for p in word_list("purity", lang) if contains(text, p)], text
        for block in section.blocks:
            if block.type == "claim":
                assert all(r.rule_ids and r.source for r in [*block.for_, *block.against])
            if block.type == "table":
                assert block.rows, block.caption


def test_unknown_birth_time_still_builds():
    ctx = _ctx("en", clock="12:00", time_accuracy="unknown")
    for section_id in SECTIONS:
        assert builder.build_section(section_id, ctx).blocks


def test_every_engine_yoga_has_a_text():
    from engine.partb.yogas import rule_ids

    assert {r["when"]["yoga"] for r in rules.load("yogas")} >= set(rule_ids())
