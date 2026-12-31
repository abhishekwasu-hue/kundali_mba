"""Which of the reviewer's edits are used. The model proposes; these checks decide."""

import json
import re
from collections import Counter
from copy import deepcopy
from functools import cache
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict

from backend.app.ai_review.digest import SKIP, Digest
from backend.app.once import sentences
from backend.narrator.redact import plain
from backend.narrator.validator import word_list

KINDS = ("contradiction", "unsuitable", "fear", "guarantee", "repetition", "grammar", "unnatural")
REWRITES = ("grammar", "unnatural", "fear", "guarantee")
_GLOSSARY = Path(__file__).resolve().parents[3] / "docs" / "language" / "glossary.json"
_NEGATION = {
    "mr": r"नाही|नाहीत|नको|नका|नये|नव्हे|नसते|नसतो|नसतात|न|शिवाय|टाळा|टाळावे",
    "hi": r"नहीं|मत|न|ना|बिना|बचें",
    "en": r"not|no|never|without|avoid|cannot|\w+n't",
}  # fmt: skip

_ORDINALS = {
    "mr": "पहिल|दुसर|तिसर|चौथ|पाचव|सहाव|सातव|आठव|नवव|दहाव|अकराव|बाराव",
    "hi": "पहल|दूसर|तीसर|चौथ|पाँचव|पांचव|छठ|सातव|आठव|नौव|दसव|ग्यारहव|बारहव",
    "en": "first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth",
}


class Edit(BaseModel):
    model_config = ConfigDict(extra="forbid")
    line: int
    kind: Literal["contradiction", "unsuitable", "fear", "guarantee", "repetition", "grammar", "unnatural"]
    severity: Literal["high", "low"]
    text: str
    reason: str


class Scores(BaseModel):
    model_config = ConfigDict(extra="forbid")
    language: Literal[1, 2, 3, 4, 5]
    clarity: Literal[1, 2, 3, 4, 5]
    consistency: Literal[1, 2, 3, 4, 5]


class Answer(BaseModel):
    model_config = ConfigDict(extra="forbid")
    edits: list[Edit]
    scores: Scores


def answer_schema() -> dict:
    """The answer as a JSON schema for structured outputs: no references, no titles."""
    score = {"type": "integer", "enum": [1, 2, 3, 4, 5]}
    edit = {
        "line": {"type": "integer"},
        "kind": {"type": "string", "enum": list(KINDS)},
        "severity": {"type": "string", "enum": ["high", "low"]},
        "text": {"type": "string"},
        "reason": {"type": "string"},
    }
    scores = {k: score for k in ("language", "clarity", "consistency")}

    def obj(properties: dict) -> dict:
        return {"type": "object", "properties": properties, "required": list(properties),
                "additionalProperties": False}  # fmt: skip

    return obj({"edits": {"type": "array", "items": obj(edit)}, "scores": obj(scores)})


@cache
def _terms(lang: str) -> tuple[re.Pattern, ...]:
    """Names of planets, signs, nakshatras, months and days, and ordinals: an edit may neither add nor lose one."""
    found: set[str] = set()

    def walk(node) -> None:
        if isinstance(node, dict):
            if isinstance(node.get(lang), str):
                found.update(w for w in re.split(r"[/,(]", node[lang]) if len(w.strip()) > 1)
            for key, value in node.items():
                if key != "abbr":
                    walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    table = json.loads(_GLOSSARY.read_text(encoding="utf-8"))
    for name in ("planets", "signs", "nakshatras", "months", "weekdays"):
        walk(table.get(name, {}))
    found.update(_ORDINALS[lang].split("|"))  # house numbers written as words
    # the first letters are enough: an inflected Marathi name (शनीच्या, शनि) keeps them
    return tuple(re.compile(_stem(w.strip()), re.I) for w in sorted(found))


def _stem(word: str) -> str:
    bare = plain(word)
    return r"(?<![\w\u0900-\u097f])" + re.escape(re.sub(r"[\u093e-\u094d]+$", "", bare))


def _count(text: str, pattern: str) -> int:
    return len(re.findall(rf"(?<![\w\u0900-\u097f])(?:{pattern})(?![\w\u0900-\u097f])", plain(text), re.I))


def refusal(before: str, after: str, lang: str) -> str:
    """Why this rewording may not be used; empty when it may."""
    old, new = plain(before), plain(after)
    if not after.strip() or new == old:
        return "no change"
    if not 0.5 * len(before) <= len(after) <= 1.3 * len(before) + 10:
        return "length"
    if re.search(r"[<>{}|\n]|https?:|\[\[|removed\]", after):
        return "marks"
    if Counter(re.findall(r"\d+", old)) != Counter(re.findall(r"\d+", new)):
        return "numbers"
    if [len(t.findall(old)) for t in _terms(lang)] != [len(t.findall(new)) for t in _terms(lang)]:
        return "chart facts"
    if _count(before, _NEGATION[lang]) != _count(after, _NEGATION[lang]):
        return "negation"
    latin = len(re.findall("[A-Za-z]", new)) > len(re.findall("[A-Za-z]", old))
    if lang != "en" and latin:
        return "script"
    if any(plain(w) in new and plain(w) not in old for w in word_list("banned", lang)):
        return "banned word"
    return ""


def _pairs(before: str, after: str) -> list[tuple[str, str]]:
    """The changed sentences: what was read may be only part of the stored text, which holds the repeats too."""
    old, new = sentences(before), sentences(after)
    if len(old) != len(new):
        return [(before, after)]
    return [(a, b) for a, b in zip(old, new, strict=True) if a != b]


def replace(node, before: str, after: str) -> int:
    """Changes the text wherever the document says it, in place. How many texts were changed."""
    changed = 0
    for key, value in list(node.items() if isinstance(node, dict) else enumerate(node)):
        if isinstance(node, dict) and key in SKIP:
            continue
        if isinstance(value, dict | list):
            changed += replace(value, before, after)
        elif isinstance(value, str):
            new = value
            for old, better in _pairs(before, after):
                new = new.replace(old, better)
            if new != value:
                node[key] = new
                changed += 1
    return changed


def apply(document: dict, given: Digest, answers: list[Answer], lang: str) -> tuple[dict, list[dict]]:
    """The document with the usable edits, and every item with what became of it."""
    result, by_number, items = deepcopy(document), {x.number: x for x in given.lines}, []
    done: set[int] = set()
    for edit in (e for a in answers for e in a.edits):
        line = by_number.get(edit.line)
        if line is None:
            continue
        item = {"kind": edit.kind, "severity": edit.severity, "reason": edit.reason[:200], "before": line.text,
                "after": "", "outcome": "noted"}  # fmt: skip
        items.append(item)
        if not edit.text.strip() or edit.kind not in REWRITES:
            continue
        item["after"] = edit.text.strip()
        why = ("private words" if not line.editable else "twice" if line.number in done
               else refusal(line.text, item["after"], lang))  # fmt: skip
        if why:
            item["outcome"] = f"refused: {why}"
            continue
        if not replace(result, line.text, item["after"]):
            item["outcome"] = "refused: not found"
            continue
        done.add(line.number)
        item["outcome"] = "used"
    return result, items
