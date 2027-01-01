"""The classical rule data of change order 11 (bhava lords, nakshatra, Jaimini, avastha)."""

import re
from collections import Counter
from pathlib import Path

import pytest
import yaml

from backend.narrator.validator import contains, word_list
from engine.constants import PLANETS

ROOT = Path(__file__).resolve().parents[2] / "content" / "rules_classical"
FILES = ["bhava_lords", "nakshatra", "jaimini", "avastha"]
LANGS = ["mr", "hi", "en"]
AVASTHAS = ["bala", "kumara", "yuva", "vriddha", "mrita"]


def load(name):
    return yaml.safe_load((ROOT / f"{name}.yaml").read_text(encoding="utf-8"))


ALL = [r for f in FILES for r in load(f)]


def test_bhava_lords_complete():
    got = sorted((r["when"]["lord_of"], r["when"]["in_house"]) for r in load("bhava_lords"))
    assert got == [(x, y) for x in range(1, 13) for y in range(1, 13)]


def test_nakshatra_and_avastha_complete():
    assert sorted(r["when"]["nakshatra"] for r in load("nakshatra")) == list(range(1, 28))
    assert all(set(r["deity"]) == set(LANGS) for r in load("nakshatra"))
    assert [r["when"]["avastha"] for r in load("avastha")] == AVASTHAS


def test_jaimini_complete():
    got = Counter(r["when"]["point"] for r in load("jaimini"))
    points = ["karakamsha_sign", "arudha_house", "upapada_house", "a10_house"]
    assert got["a7_house"] == 0  # BPHS 29.30-37 reads A7 from the Arudha Lagna (B261): see c.career.arudha.a7_from_al
    assert {p: got[p] for p in points} == dict.fromkeys(points, 12)
    for point in ["amatyakaraka", "darakaraka"]:
        values = [r["when"]["value"] for r in load("jaimini") if r["when"]["point"] == point]
        assert values == PLANETS[:8]  # the eight-karaka scheme takes Rahu, never Ketu


def test_ids_unique():
    assert [i for i, n in Counter(r["id"] for r in ALL).items() if n > 1] == []


@pytest.mark.parametrize("record", ALL, ids=lambda r: r["id"])
def test_record_shape(record):
    assert record["polarity"] in {"good", "mixed", "care"}
    assert record["themes"]
    source = record["source"]
    assert source["status"] in {"read", "unverified"}
    assert (source["verses"] is not None) == (source["status"] == "read")
    for field in ["text", "action"]:
        assert set(record[field]) == set(LANGS)


@pytest.mark.parametrize("lang", LANGS)
def test_wording(lang):
    problems = []
    for r in ALL:
        for field in ["text", "action"]:
            text = r[field][lang]
            bad = [p for folder in ["banned", "purity"] for p in word_list(folder, lang) if contains(text, p)]
            if lang == "en" and re.search(r"[\u0900-\u097F]", text):
                bad.append("Devanagari")
            if lang != "en" and re.search(r"[A-Za-z]", text):
                bad.append("Latin letters")
            end = "।" if lang == "hi" else "."
            if not text.endswith(end):
                bad.append("ending")
            if len(re.findall(r"[.।!?](?=\s|$)", text)) > 2:
                bad.append("more than two sentences")
            problems += [f"{r['id']}.{field}: {p}" for p in bad]
    assert problems == []


@pytest.mark.parametrize("lang", LANGS)
def test_no_sentence_twice(lang):
    sentences = Counter(
        s.strip() for r in ALL for field in ["text", "action"] for s in re.split(r"(?<=[.।!?])\s+", r[field][lang])
    )
    assert [s for s, n in sentences.items() if n > 1] == []
