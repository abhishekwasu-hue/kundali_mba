"""The condition guidance library (change order 12, docs/modules/guidance.md): loader and per-chart selection.

A condition with no record gives None; the caller then prints its earlier text.
"""

import os
from functools import lru_cache
from pathlib import Path

import yaml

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
    choices = (found.get(field) or {}).get(lang) or []
    if not choices:
        return ""
    return str(choices[(rank(seed, found["key"], field) + turn) % len(choices)]).strip()


def clear() -> None:
    _index.cache_clear()
