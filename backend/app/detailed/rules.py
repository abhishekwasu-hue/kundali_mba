"""Loads content/rules_detailed/*.yaml. Records have the shape of content/rules_classical plus `source`.

match(file, facts) returns the records whose every `when` key holds in the facts (engine.depth.conditions.matches):
a list in a rule means any of; a fact that is not known never matches.
"""

from functools import lru_cache
from pathlib import Path

import yaml

from backend.app.part1 import _source
from backend.i18n.inflect import fill
from engine.depth.conditions import matches

from .contract import Claim, Rule

ROOT = Path(__file__).resolve().parents[3] / "content" / "rules_detailed"
FILES = ("planets_sign", "planets_house", "houses", "dashas", "yogas", "remedies")


@lru_cache(maxsize=len(FILES))
def load(name: str) -> tuple[dict, ...]:
    path = ROOT / f"{name}.yaml"
    if not path.is_file():
        return ()
    return tuple(yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader) or [])


@lru_cache(maxsize=1)
def _ids() -> dict[str, dict]:
    return {r["id"]: r for name in FILES for r in load(name)}


def match(name: str, facts: dict) -> list[dict]:
    return [r for r in load(name) if matches(r["when"], facts)]


def by_id(rule_id: str) -> dict | None:
    return _ids().get(rule_id)


# ---- helpers of the report sections ----

PHRASES = Path(__file__).resolve().parent / "phrases"


@lru_cache(maxsize=8)
def phrases(section: str) -> dict:
    return yaml.load((PHRASES / f"{section}.yaml").read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)


def say(section: str, key: str, lang: str, **values) -> str:
    return fill(phrases(section)[key][lang], lang, **values)


def localise_source(text: str, lang: str) -> str:
    """A citation with its books and words in the reader's language."""
    if lang == "en":
        return text
    for entry in phrases("common")["source_words"]:
        text = text.replace(entry["en"], entry[lang])
    return _source(text, lang)


def source_line(record: dict) -> str:
    s = record["source"]
    return f"{s['work']} {str(s['chapter']).split(' (')[0]}, {s['verses']}"


def block(record: dict, lang: str) -> Rule:
    return Rule(
        text=record["text"][lang], detail=(record.get("action") or {}).get(lang), rule_ids=[record["id"]],
        source=source_line(record), polarity=record["polarity"],
    )  # fmt: skip


def claim(title: str, records: list[dict], lang: str) -> Claim:
    """Supporting and weakening records side by side; one sentence appears once."""
    unique = list({r["text"][lang]: r for r in records}.values())
    good = [block(r, lang) for r in unique if r["polarity"] == "good"]
    other = [block(r, lang) for r in unique if r["polarity"] != "good"]
    status = (
        "met" if good and not other else "partly" if good or any(r.polarity == "mixed" for r in other) else "not_met"
    )
    net = "both" if good and other else "good" if good else "care" if other else "none"
    return Claim(title=title, status=status, for_=good, against=other, net=say("common", f"net_{net}", lang))
