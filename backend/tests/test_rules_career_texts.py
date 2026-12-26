"""Career rules from the texts other than BPHS (change order 13, C1): record schema and wording."""

import re
from collections import Counter
from pathlib import Path

import pytest
import yaml

from backend.narrator.validator import contains, word_list
from engine.constants import PLANETS, SIGNS

ROOT = Path(__file__).resolve().parents[2] / "content" / "rules_career"
FILES = ["brihat_jataka", "saravali", "phaladeepika", "jataka_parijata", "uttara_kalamrita", "hora_sara"]
LANGS = ["mr", "hi", "en"]
DOMAINS = {"job", "profession_field", "trade", "wealth_gain", "wealth_retention", "partnership", "timing"}
# The vocabulary of docs/modules/career.md, including the keys this data added there.
_KEYS = (
    "house lord_in lord_dignity lord_avastha lord_combust lord_with lord_aspects_own occupant aspected_by sav_below "
    "sav_at_least planet in_house in_sign dignity dignity_d9 combust avastha functional point from_house has "
    "tenth_sign livelihood_planet md ad from with_planet linked_planet not_aspected_by strength lord_strength "
    "livelihood_strength occupant_strength occupant_lord_of lord_aspected_by_lord_of lords_linked no_benefic_link "
    "benefics_only_in yoga md_lord_of md_lord_strength ad_from_md"
)
WHEN_KEYS = set(_KEYS.split())
PLANET_KEYS = ["planet", "with_planet", "linked_planet", "not_aspected_by", "livelihood_planet", "md", "ad"]


def load(name):
    return yaml.safe_load((ROOT / f"{name}.yaml").read_text(encoding="utf-8"))


ALL = [r for f in FILES for r in load(f)]


def test_ids_unique():
    assert [i for i, n in Counter(r["id"] for r in ALL).items() if n > 1] == []


def as_list(value):
    return value if isinstance(value, list) else [value]


@pytest.mark.parametrize("record", ALL, ids=lambda r: r["id"])
def test_record_shape(record):
    assert set(record) == {"id", "text", "source", "when", "domain", "polarity", "weight", "cancels", "fields"}
    assert re.fullmatch(r"cr\.[a-z]+\.\d\d\.\d\d", record["id"])
    assert record["domain"] in DOMAINS
    assert record["polarity"] in {"supporting", "weakening"}
    assert record["weight"] in {1, 2, 3}
    source = record["source"]
    assert source["status"] == "read" and source["verses"] and source["chapter"] and source["work"]
    assert source["url"].startswith("https://archive.org/")
    assert int(source["chapter"]) == int(record["id"].split(".")[2])
    when = record["when"]
    assert when and set(when) <= WHEN_KEYS
    for key in PLANET_KEYS:
        assert set(as_list(when.get(key, []))) <= set(PLANETS)
    for key in ["in_sign", "tenth_sign"]:
        assert set(as_list(when.get(key, []))) <= set(SIGNS)
    for key in ["house", "lord_in", "in_house"]:
        assert set(as_list(when.get(key, []))) <= set(range(1, 13))
    assert set(record["text"]) == set(LANGS)


@pytest.mark.parametrize("lang", LANGS)
def test_wording(lang):
    problems = []
    for r in ALL:
        text = r["text"][lang]
        bad = [p for folder in ["banned", "purity"] for p in word_list(folder, lang) if contains(text, p)]
        if lang == "en" and re.search(r"[\u0900-\u097F]", text):
            bad.append("Devanagari")
        if lang != "en" and re.search(r"[A-Za-z]", text):
            bad.append("Latin letters")
        if not text.endswith("।" if lang == "hi" else "."):
            bad.append("ending")
        problems += [f"{r['id']}: {p}" for p in bad]
    assert problems == []
