"""PROMPT 14: the five report sections of this part render in all three languages, with a rule id on every reading."""

from datetime import date

import pytest
import yaml

from backend.app.detailed.builder import Ctx, build_section
from backend.app.detailed.sections import lalkitab, saturn
from backend.narrator.validator import contains, word_list

from .test_detailed_time import GOLDEN, chart

SECTIONS = ("saturn", "transits", "varshaphal", "kp")


def context(lang: str, accuracy: str = "exact", name: str = "rohan") -> Ctx:
    c = chart(*GOLDEN[name]["input"], accuracy)
    return Ctx(chart=c, birth=c.birth, name="Test", lang=lang, as_of=date(2026, 12, 26))


def walk(block):
    yield block
    for child in getattr(block, "blocks", []):
        yield from walk(child)


@pytest.mark.parametrize("accuracy", ["exact", "unknown"])
@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_sections_render(lang, accuracy):
    for section_id in SECTIONS:
        section = build_section(section_id, context(lang, accuracy))
        assert section.id == section_id and 2 <= len(section.intro) <= 3
        blocks = [b for top in section.blocks for b in walk(top)]
        assert all(b.rows for b in blocks if b.type == "table")
        assert all(b.rule_ids and b.source for b in blocks if b.type == "rule")
    assert build_section("kp", context(lang)).system == "kp"


def test_lalkitab_is_hidden_without_the_owners_pages(monkeypatch, tmp_path):
    monkeypatch.delenv(lalkitab.ENV, raising=False)
    assert build_section("lalkitab", context("en")) is None
    monkeypatch.setenv(lalkitab.ENV, str(lalkitab.REPO / "content/lalkitab"))  # never read from the repository
    assert lalkitab.ready_rules() == []
    record = {"id": "lk.test", "status": "pending source"}
    (tmp_path / "rules.yaml").write_text(yaml.safe_dump([record]))
    monkeypatch.setenv(lalkitab.ENV, str(tmp_path))
    assert build_section("lalkitab", context("en")) is None


def test_lalkitab_prints_ready_records(monkeypatch, tmp_path):
    ctx = context("en")
    house = ctx.chart.planets["sun"].house
    record = {
        "id": "lk.test.sun", "status": "ready", "edition": "test edition", "page": 1,
        "condition": {"planet": "sun", "house": house},
        "result": {lang: "made up test text" for lang in ("mr", "hi", "en")},
    }  # fmt: skip
    (tmp_path / "rules.yaml").write_text(yaml.safe_dump([record]))
    monkeypatch.setenv(lalkitab.ENV, str(tmp_path))
    section = build_section("lalkitab", ctx)
    assert section.system == "lalkitab"
    assert section.blocks[1].rule_ids == ["lk.test.sun"] and "p. 1" in section.blocks[1].source


def strings(node, lang):
    if isinstance(node, dict):
        if lang in node:
            yield node[lang]
        else:
            for value in node.values():
                yield from strings(value, lang)
    elif isinstance(node, list):
        for value in node:
            yield from strings(value, lang)


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_no_banned_words(lang):
    banned = word_list("banned", lang)
    for name in (*SECTIONS, "lalkitab"):
        texts = list(strings(saturn.phrases(name), lang))
        assert texts
        assert [(t, w) for t in texts for w in banned if contains(t, w)] == []
