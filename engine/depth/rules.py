"""Loads content/rules_classical/*.yaml. A file that is absent simply gives no rules.

The id names the combination a rule belongs to (bl.<lord of>.<placed in>, ad.<md>.<ad>.<n>, pd.<md>.<ad>, nk.<n>,
jm.<point>.<key>, av.<name>), so those keys are part of its condition even where `when` leaves them out.
"""

from functools import lru_cache
from pathlib import Path

import yaml

from engine.depth.conditions import matches

ROOT = Path(__file__).resolve().parents[2] / "content" / "rules_classical"
FILES = ("bhava_lords", "nakshatra", "jaimini", "avastha", "antardasha", "pratyantar")


def _implied(rule_id: str, when: dict) -> dict:
    parts = rule_id.split(".")
    kind, rest = parts[0], parts[1:]
    if kind == "bl":
        keys = dict(zip(("lord_of", "in_house"), (int(x) for x in rest[:2]), strict=False))
    elif kind == "ad":
        keys = dict(zip(("md", "ad"), rest[:2], strict=False))
    elif kind == "pd" and "pd" not in when:
        # two levels only: (major period, sub period) of the pratyantar table, see periods.pratyantars (B241)
        keys = dict(zip(("md", "ad"), rest[:2], strict=False))
    elif kind == "nk":
        keys = {"nakshatra": int(rest[0])}
    elif kind == "jm":
        keys = {"point": rest[0]}
    elif kind == "av":
        keys = {"avastha": rest[0]}
    else:
        keys = {}
    return {**keys, **when}


@lru_cache(maxsize=32)
def load(name: str, root: Path = ROOT) -> tuple[dict, ...]:
    path = root / f"{name}.yaml"
    if not path.is_file():
        return ()
    records = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader) or []
    return tuple({**r, "when": _implied(r["id"], r.get("when") or {})} for r in records)


@lru_cache(maxsize=4096)
def _index(name: str, root: Path, key: str) -> dict:
    out: dict = {}
    for rule in load(name, root):
        value = rule["when"].get(key)
        for v in value if isinstance(value, list) else [value]:
            out.setdefault(v, []).append(rule)
    return out


# the key that narrows each file most
_KEY = {"bhava_lords": "lord_of", "antardasha": "ad", "pratyantar": "ad", "nakshatra": "nakshatra",
        "jaimini": "point", "avastha": "avastha"}  # fmt: skip


def matching(name: str, facts: dict, root: Path | None = None) -> list[dict]:
    root = root or ROOT
    key = _KEY[name]
    index = _index(name, root, key)
    have = facts.get(key)
    values = have if isinstance(have, list) else [have]
    found = [r for v in [*values, None] for r in index.get(v, ())]
    return [r for r in found if matches(r["when"], facts)]


def get(rule_id: str, root: Path | None = None) -> dict | None:
    """The full record (text, action, source) of a rule id, for the narrator."""
    for name in FILES:
        for rule in load(name, root or ROOT):
            if rule["id"] == rule_id:
                return rule
    return None


def clear() -> None:
    load.cache_clear()
    _index.cache_clear()
