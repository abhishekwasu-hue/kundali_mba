"""Checks a finished detailed patrika: sections, tables, rule ids and wording. An empty list means it may be sold."""

import importlib
import logging
import re
from collections.abc import Callable, Iterator
from functools import cache
from pathlib import Path

import yaml

from backend.narrator.validator import contains, word_list
from engine.career import rules as career_rules
from engine.depth import rules as depth_rules

from .contract import SECTION_IDS
from .sections.lalkitab import ready_rules

log = logging.getLogger(__name__)
PHRASES = Path(__file__).parent / "phrases"
SHARED = ("backend.app.detailed.rules", "engine.detailed.rules")  # the new rule library of this change
# the sign, as English writes it; the illness stays banned
_SIGN = re.compile(r"\bCancer\b(?!\s+(?:disease|risk|treatment|cure))")


def _record_ids(value) -> Iterator[str]:
    """Every "id" in a "rules" map, whether it is a list of records or records nested by key."""
    if isinstance(value, dict):
        if "id" in value:
            yield value["id"]
        for key, item in value.items():
            if "." in str(key):  # a map keyed by rule id
                yield str(key)
            yield from _record_ids(item)
    elif isinstance(value, list):
        for item in value:
            yield from _record_ids(item)


@cache
def _local_ids() -> frozenset[str]:
    """Ids of rules kept with the sections (a "rules" map in a phrases file) and of the yoga library."""
    found: set[str] = set()
    for path in PHRASES.glob("*.yaml"):
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        found |= set(_record_ids(data.get("rules") if isinstance(data, dict) else None))
    for path in (Path(__file__).resolve().parents[3] / "content" / "rules_personality").glob("*.yaml"):
        found |= set(_record_ids(yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)))
    root = Path(__file__).resolve().parents[3] / "engine"
    for path in [*root.glob("yogas/*.yaml"), *root.glob("partb/*.yaml")]:
        found |= set(re.findall(r"\bid:\s*([\w.\-]+)", path.read_text(encoding="utf-8")))
    return frozenset(found | {r["id"] for r in career_rules.load()})


def _shared() -> Callable | None:
    for name in SHARED:
        try:
            return importlib.import_module(name).by_id
        except ModuleNotFoundError as error:
            if error.name != name:
                raise
        except AttributeError:
            continue
    return None


def resolver() -> Callable[[str], bool]:
    shared = _shared()
    if shared is None:  # until it is merged only the existing libraries can answer
        log.warning("the detailed rule library is not there: unknown rule ids are let through")

    # Lal Kitab records live outside the repository, so their ids are read when the check runs
    private = {r["id"] for r in ready_rules()}

    def resolves(rule_id: str) -> bool:
        if rule_id in private or rule_id in _local_ids() or depth_rules.get(rule_id) is not None:
            return True
        if shared is None:
            return True
        try:
            return shared(rule_id) is not None
        except KeyError:
            return False

    return resolves


def without_own(text: str, private: tuple[str, ...]) -> str:
    """The text without the person's own words, the longest first: an occupation that is also a word of a question
    must not break the question up. A word of one or two letters goes only where it stands alone."""
    for own in sorted(filter(None, private), key=len, reverse=True):
        if len(own) > 2:
            text = text.replace(own, " ")
        else:
            text = re.sub(rf"(?<![\w\u0900-\u097f]){re.escape(own)}(?![\w\u0900-\u097f])", " ", text)
    return text


def _blocks(blocks: list[dict]) -> Iterator[dict]:
    for block in blocks:
        yield block
        yield from _blocks(block.get("blocks") or [])
        if block["type"] == "claim":
            yield from _blocks([*block["for"], *block["against"]])


def _strings(value) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, item in value.items():
            if key not in ("id", "rule_ids"):  # ids are not text the reader sees
                yield from _strings(item)
    elif isinstance(value, list | tuple):
        for item in value:
            yield from _strings(item)


def _empty(block: dict) -> bool:
    match block["type"]:
        case "table":
            return not block["head"] or not block["rows"] or any(not row for row in block["rows"])
        case "kv" | "bars":
            return not block["rows"]
        case "grid" | "legend":
            return not block["items"]
        case "collapse":
            return not block["blocks"]
    return False


def validate(document: dict, private: tuple[str, ...] = (), resolves: Callable[[str], bool] | None = None,
             section_ids: tuple[str, ...] = SECTION_IDS,
             optional: tuple[str, ...] = ("lalkitab",)) -> list[str]:  # fmt: skip
    """`document` is contract.dump(...). `private` holds the person's own words (name, place), which are not
    scanned."""
    resolves = resolves or resolver()
    lang, problems = document["lang"], []
    present = [s["id"] for s in document["sections"]]
    for section_id in section_ids:
        off = not document["modules"].get(section_id, True)
        if off and section_id in present:
            problems.append(f"switched-off section present: {section_id}")
        elif not off and section_id not in present and section_id not in optional:
            problems.append(f"missing section: {section_id}")
    if present != sorted(set(present), key=section_ids.index):
        problems.append("sections out of order or repeated")
    for section in document["sections"]:
        where = section["id"]
        if not section["blocks"]:
            problems.append(f"{where}: empty section")
        for block in _blocks(section["blocks"]):
            if _empty(block):
                problems.append(f"{where}: empty {block['type']}")
            if block["type"] == "rule":
                problems += [f"{where}: unknown rule id {i}" for i in block["rule_ids"] if not resolves(i)]
                if not block["rule_ids"]:
                    problems.append(f"{where}: rule without an id")
            if block["type"] == "factor":
                # condition ids of engine factors (c.*) are not rule records
                problems += [f"{where}: unknown factor rule id {i}" for i in block["rule_ids"]
                             if not (i.startswith(("c.", "saturn.")) or resolves(i))]  # fmt: skip
            if block["type"] == "claim" and not (block["for"] or block["against"]):
                problems.append(f"{where}: claim without a rule")
        banned = {p for x in {lang, "en"} for p in word_list("banned", x)}
        found = set()
        for text in _strings(section):
            text = _SIGN.sub("Karka", without_own(text, private))
            found |= {p for p in banned if contains(text, p)}
        problems += [f"{where}: banned wording: {p}" for p in sorted(found)]
    return problems
