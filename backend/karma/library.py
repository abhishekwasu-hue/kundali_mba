"""Minimal loader of the guidance library (content/karma/guidance/*.yaml) and of the rule records a card quotes."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field

CONTENT = Path(__file__).resolve().parents[2] / "content"
GUIDANCE = CONTENT / "karma" / "guidance"
RULE_FOLDERS = ("rules_classical", "rules_detailed", "rules_career", "rules_personality")
Domain = Literal["mind", "money", "work", "health", "relationship", "learning", "effort"]


class Text(BaseModel):
    model_config = ConfigDict(extra="forbid")
    mr: str = Field(min_length=1)
    hi: str = Field(min_length=1)
    en: str = Field(min_length=1)


class AppliesTo(BaseModel):
    model_config = ConfigDict(extra="forbid")
    rule_ids: list[str] = []  # explicit ids, no wildcards
    conditions: list[str] = []


class Source(BaseModel):
    model_config = ConfigDict(extra="forbid")
    work: str
    chapter: str | int
    verses: str | int | None = None
    status: Literal["read", "unverified"]


class Entry(BaseModel):
    """One guidance entry. `term` is the factor itself, translated, as a full sentence."""

    model_config = ConfigDict(extra="forbid")
    id: str
    domain: Domain
    applies_to: AppliesTo
    term: Text
    daily: Text
    reduces: Text
    actions: list[Text] = Field(min_length=1, max_length=3)
    improves: Text
    closing: Text
    practice_ref: str | None = None  # an id of content/rules_detailed/remedies.yaml
    rationale: str
    source: Source | None = None


def _read(path: Path) -> list:
    return yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader) or []


@lru_cache
def entries(folder: Path = GUIDANCE) -> tuple[Entry, ...]:
    out = [Entry.model_validate(r) for path in sorted(folder.glob("*.yaml")) for r in _read(path)]
    ids = [e.id for e in out]
    if len(ids) != len(set(ids)):
        raise ValueError("guidance library: duplicate entry id")
    return tuple(out)


@lru_cache
def _index(folder: Path = GUIDANCE) -> tuple[dict[str, Entry], dict[str, Entry]]:
    rules, conditions = {}, {}
    for e in entries(folder):
        for i in e.applies_to.rule_ids:
            rules.setdefault(i, e)
        for i in e.applies_to.conditions:
            conditions.setdefault(i, e)
    return rules, conditions


def find(ids: list[str], folder: Path = GUIDANCE) -> Entry | None:
    """The entry of the first id that has one; a rule id wins over a condition id."""
    for table in _index(folder):
        for i in ids:
            if i in table:
                return table[i]
    return None


@lru_cache
def _records() -> dict[str, dict]:
    return {
        r["id"]: r
        for folder in RULE_FOLDERS
        for path in sorted((CONTENT / folder).glob("*.yaml"))
        for r in _read(path)
        if isinstance(r, dict) and "id" in r
    }


def record(rule_id: str) -> dict | None:
    return _records().get(rule_id)


def clear() -> None:
    for f in (entries, _index, _records):
        f.cache_clear()
