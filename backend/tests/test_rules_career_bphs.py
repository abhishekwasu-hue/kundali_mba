"""The BPHS career and trade rules of change order 13 (content/rules_career)."""

import re
from collections import Counter
from pathlib import Path

import pytest
import yaml

from backend.narrator.validator import contains, word_list

ROOT = Path(__file__).resolve().parents[2]
RULES = yaml.safe_load((ROOT / "content/rules_career/bphs.yaml").read_text(encoding="utf-8"))
DEFS = yaml.safe_load((ROOT / "content/rules_career/definitions.yaml").read_text(encoding="utf-8"))
LANGS = ["mr", "hi", "en"]
DOMAINS = {"job", "profession_field", "trade", "wealth_gain", "wealth_retention", "partnership", "timing"}
KEYS = {"id", "text", "source", "when", "domain", "polarity", "weight", "cancels", "fields"}


def test_ids_unique_and_match_chapter():
    assert [i for i, n in Counter(r["id"] for r in RULES).items() if n > 1] == []
    assert [r["id"] for r in RULES if not re.fullmatch(rf"cr\.bphs\.{r['source']['chapter']}\.\d+", r["id"])] == []


@pytest.mark.parametrize("record", RULES, ids=lambda r: r["id"])
def test_record_shape(record):
    assert KEYS <= set(record) <= KEYS | {"part"}
    assert record["domain"] in DOMAINS
    assert record["polarity"] in {"supporting", "weakening"}
    assert record["weight"] in {1, 2, 3}
    assert record["when"]
    assert set(record["cancels"]) <= {r["id"] for r in RULES}
    assert set(record["fields"]) <= set(DEFS["fields"])
    assert record.get("part", "start") in {"start", "middle", "end"}
    source = record["source"]
    assert source["work"] == "BPHS" and source["status"] == "read" and source["url"].startswith("https://")
    assert re.fullmatch(r"\d+(\.5)?([-,]\d+(\.5)?)*", source["verses"])
    assert set(record["text"]) == set(LANGS)


@pytest.mark.parametrize("lang", LANGS)
def test_wording(lang):
    problems = []
    for r in RULES:
        text = r["text"][lang]
        bad = [p for folder in ["banned", "purity"] for p in word_list(folder, lang) if contains(text, p)]
        if lang == "en" and re.search(r"[\u0900-\u097F]", text):
            bad.append("Devanagari")
        if lang != "en" and re.search(r"[A-Za-z]", re.sub("ए७", "", text)):
            bad.append("Latin letters")
        if not text.endswith("।" if lang == "hi" else "."):
            bad.append("ending")
        problems += [f"{r['id']}: {p}" for p in bad]
    assert problems == []


def test_definitions():
    assert {k: v["house"] for k, v in DEFS["houses"].items()} == {
        "wealth": 2, "trade": 7, "profession": 10, "gains": 11, "retention": 2, "service": 6}
    assert len(DEFS["functional_by_lagna"]["signs"]) == 12
    assert all(set(LANGS) <= set(f) and f["source"]["verses"] for f in DEFS["fields"].values())


def _values(node, key):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == key:
                yield v
            yield from _values(v, key)
    elif isinstance(node, list):
        for v in node:
            yield from _values(v, key)


def test_named_patterns_are_defined():
    whens = [r["when"] for r in RULES]
    assert set(_values(whens, "nabhasa")) == set(DEFS["nabhasa"]["patterns"])
    assert set(_values(whens, "dhana_pattern")) <= set(DEFS["dhana_patterns"])
