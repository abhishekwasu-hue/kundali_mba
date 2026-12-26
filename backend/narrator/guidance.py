"""The condition guidance library (change order 12, docs/modules/guidance.md): loader and per-chart selection.

A condition with no record gives None; the caller then prints its earlier text.
"""

import os
from functools import lru_cache
from pathlib import Path

import yaml

from backend.findings.scoring import lord_of
from backend.narrator.rules import tips_in
from backend.narrator.wording import rank

ROOT = Path(__file__).resolve().parents[2] / "content" / "guidance"


def root() -> Path:
    return Path(os.environ.get("GUIDANCE_DIR") or ROOT)


@lru_cache(maxsize=4)
def _index(folder: str) -> tuple[dict, dict]:
    """(records by key, records by rule id)."""
    keys: dict = {}
    by_rule: dict = {}
    for path in sorted(Path(folder).glob("*.yaml")):
        for record in yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader) or []:
            keys[record["key"]] = record
            for rule in record.get("rule_ids") or []:
                by_rule.setdefault(rule, record)
    return keys, by_rule


def records() -> dict:
    return _index(str(root()))[0]


def record(key: str) -> dict | None:
    """By condition key, or by the id of a rule the record rests on."""
    keys, by_rule = _index(str(root()))
    return keys.get(key) or by_rule.get(key)


def choose(found: dict, field: str, lang: str, seed: str, turn: int = 0) -> str:
    # a sleep, exercise, phone or meditation tip belongs to health and lifestyle only, which has its own words
    choices = [x for x in (found.get(field) or {}).get(lang) or [] if not tips_in(str(x), lang)]
    if not choices:
        return ""
    return str(choices[(rank(seed, found["key"], field) + turn) % len(choices)]).strip()


# the areas the summary block gives steps for, and their houses
ACTION_HOUSES = {"career": 10, "money": 2, "learning": 5, "family": 4, "partnership": 7, "health_mind": 6}


def weakest_areas(scores: list[float]) -> list[str]:
    return sorted(ACTION_HOUSES, key=lambda a: (scores[ACTION_HOUSES[a] - 1], list(ACTION_HOUSES).index(a)))


def house_step(chart, house: int, lang: str, seed: str) -> tuple[str, int, dict | None, str]:
    """(lord of the house, where it stands, the library record, the record's step)."""
    lord = lord_of(chart, house)
    placed = (chart.planets[lord].sign - chart.houses[0].sign) % 12 + 1
    found = None if chart.time_dependent else record(f"bl.{house:02d}.{placed:02d}")
    return lord, placed, found, choose(found, "actions", lang, seed) if found else ""


def summary_steps(chart, report, lang: str, seed: str) -> set[str]:
    """The library steps the summary block prints, so the report's later sections give others."""
    areas = weakest_areas(report.house_scores)[:3]
    return {text for a in areas if (text := house_step(chart, ACTION_HOUSES[a], lang, seed)[3])}


def clear() -> None:
    _index.cache_clear()
