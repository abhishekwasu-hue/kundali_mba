"""The interpretation library: hand-written sentences for each kind of finding, kept as data in
content/interpretations/{mr,hi,en}/*.yaml. This module knows which entries must exist and loads them."""

from functools import cache
from pathlib import Path

import yaml

from engine.constants import PLANETS, SIGNS

ROOT = Path(__file__).resolve().parents[2] / "content" / "interpretations"
LANGS = ("en", "mr", "hi")
BANDS = ("strong", "medium", "weak")
VARIANTS = (3, 5)
HOUSES = range(1, 13)

DIGNITIES = ("exalted", "moolatrikona", "own", "friend", "neutral", "enemy", "debilitated", "neecha_bhanga")
YOGAS = (
    "raja_kendra_trikona", "dhana", "ruchaka", "bhadra", "hamsa", "malavya", "shasha", "gajakesari", "budha_aditya",
    "chandra_mangala", "neecha_bhanga", "vipareeta_raja", "parivartana", "parivartana_dainya", "kemadruma",
)  # fmt: skip
ACTIVITIES = (
    "job_government", "job_private", "business", "farming", "profession", "student", "homemaker", "retired",
    "looking", "other",
)  # fmt: skip
HABITS = ("none", "sometimes", "daily")
TOPICS = (
    "career", "money", "trading", "education", "marriage", "children", "home", "health", "travel", "spiritual",
    "timing",
)  # fmt: skip


def expected_keys() -> dict[str, list[str]]:
    """File name (without .yaml) -> the entry keys it must hold."""
    return {
        "planet_in_house": [f"{p}_house_{h}" for p in PLANETS for h in HOUSES],
        "planet_in_sign": [f"{p}_sign_{s}" for p in PLANETS for s in SIGNS],
        "house_lord": [f"lord_{n}_in_{h}" for n in HOUSES for h in HOUSES],
        "condition": [*(f"dignity_{d}" for d in DIGNITIES), "combust", "retrograde"],
        "yoga": [f"yoga_{y}" for y in YOGAS],
        "dasha": [f"{level}_{how}_{h}" for level in ("maha", "antar") for how in ("rules", "in") for h in HOUSES],
        "transit": [f"{p}_from_{ref}_{h}" for p in PLANETS for ref in ("lagna", "moon") for h in HOUSES],
        "sav": [f"sav_house_{h}" for h in HOUSES],
        "work": [
            *(f"work_{a}" for a in ACTIVITIES), "hours_long", "hours_normal",
            *(f"exercise_{h}" for h in HABITS), *(f"meditation_{h}" for h in HABITS),
        ],  # fmt: skip
        "topics": [f"topic_{t}" for t in TOPICS],
    }


@cache
def library(lang: str) -> dict[str, dict]:
    """Every entry of one language, by key."""
    out: dict[str, dict] = {}
    for name in expected_keys():
        out.update(yaml.safe_load((ROOT / lang / f"{name}.yaml").read_text(encoding="utf-8")))
    return out


@cache
def sentence_tags() -> dict[str, dict[str, list[list[str]]]]:
    """key -> band -> the tags of each sentence, the same for every language (tools/tag_library.py)."""
    return yaml.safe_load((ROOT / "sentence_tags.yaml").read_text(encoding="utf-8"))
