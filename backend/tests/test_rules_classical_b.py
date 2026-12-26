"""Change order 11: antardasha and pratyantar rule data (content/rules_classical/)."""

from functools import cache
from pathlib import Path

import pytest
import yaml

from engine.constants import PLANETS
from tools.lint_content import sentence_problems

DIR = Path(__file__).resolve().parents[2] / "content" / "rules_classical"
LANGS = ("mr", "hi", "en")
HOUSES = set(range(1, 13))
# docs/modules/depth.md, condition vocabulary for antardasha / pratyantar
PLANET_KEYS = {"md", "ad", "pd"}
BOOL_KEYS = {"ad_combust", "ad_with_benefic", "ad_with_malefic", "ad_with_lagna_lord", "ad_is_yogakaraka",
             "ad_with_yogakaraka", "moon_waxing", "transit_support"}
CHOICE_KEYS = {"ad_dignity": {"own", "exalted", "debilitated", "friend", "enemy"},
               "ad_house_from_lagna": HOUSES, "ad_house_from_md": HOUSES, "ad_rules_house": HOUSES,
               "ad_strength": {"strong", "moderate", "mild"}}
# no death, cure or disease-remedy wording beyond the narrator's banned lists
FEAR = {"en": ("heal", "remedy", "fear of death", "premature"), "mr": ("अकाली", "उपाय"), "hi": ("अकाल", "उपाय")}


@cache
def load(name):
    return yaml.safe_load((DIR / f"{name}.yaml").read_text(encoding="utf-8"))


@pytest.mark.parametrize("name,keys", [("antardasha", ("md", "ad")), ("pratyantar", ("ad", "pd"))])
def test_all_combinations_have_one_general_record(name, keys):
    general = [tuple(r["when"][k] for k in keys) for r in load(name) if set(r["when"]) == set(keys)
               and r["part"] is None]
    assert sorted(general) == sorted((a, b) for a in PLANETS for b in PLANETS)


@pytest.mark.parametrize("name", ["antardasha", "pratyantar"])
def test_records_follow_the_contract(name):
    records = load(name)
    ids = [r["id"] for r in records]
    assert len(ids) == len(set(ids))
    for r in records:
        for key, value in r["when"].items():
            values = value if isinstance(value, list) else [value]
            if key in PLANET_KEYS:
                assert set(values) <= set(PLANETS), r["id"]
            elif key in BOOL_KEYS:
                assert isinstance(value, bool), r["id"]
            else:
                assert key in CHOICE_KEYS and values and set(values) <= CHOICE_KEYS[key], (r["id"], key)
        assert r["polarity"] in ("good", "mixed", "care") and r["part"] in (None, "beginning", "middle", "end")
        assert r["themes"], r["id"]
        source = r["source"]
        assert source["work"] == "BPHS" and source["status"] in ("read", "unverified")
        assert (source["verses"] is None) == (source["status"] == "unverified"), r["id"]


@pytest.mark.parametrize("name", ["antardasha", "pratyantar"])
def test_wording(name):
    problems = []
    for r in load(name):
        for field in ("text", "action"):
            assert set(r[field]) == set(LANGS), r["id"]
            for lang, text in r[field].items():
                found = sentence_problems(text, lang) + [w for w in FEAR[lang] if w in text.lower().split()]
                problems += [f"{r['id']}.{field}.{lang}: {p}" for p in found]
    assert not problems, "\n".join(problems[:60])


def test_no_sentence_is_shared_between_combinations():
    """Inside one combination the same sentence may stand under alternative conditions (an OR in the source)."""
    seen: dict[str, tuple] = {}
    for name in ("antardasha", "pratyantar"):
        for r in load(name):
            combo = (name, *(r["when"].get(k) for k in ("md", "ad", "pd")))
            for field in ("text", "action"):
                for text in r[field].values():
                    assert seen.setdefault(text, combo) == combo, (r["id"], text)


def test_no_two_records_repeat_the_same_condition_with_the_same_part():
    keys = [(r["part"], str(sorted(r["when"].items()))) for r in load("antardasha")]
    assert len(keys) == len(set(keys))
