"""Change order 12: meaning first with the reason in brackets, and the deterministic choice of phrasings.

The same chart always reads the same (the seed is the chart); different charts read differently.
"""

import hashlib
from functools import cache
from pathlib import Path

import yaml

from backend.i18n.inflect import fill

STOPS = ".।"


def because(text: str, reason: str, lang: str) -> str:
    """`text` first, what it rests on after it in brackets (the plain-language rule)."""
    if not text or not reason:
        return text
    body = text.rstrip()
    stop = body[-1] if body[-1] in STOPS else ("।" if lang == "hi" else ".")
    body, reason = body.rstrip(STOPS).rstrip(), reason.strip().rstrip(STOPS)
    if body.endswith(")"):  # one bracket holds both: never "(...) (...)"
        return f"{body[:-1]}; {reason}){stop}"
    return f"{body} ({reason}){stop}"


def rank(seed: str, *parts) -> int:
    return int(hashlib.sha256("|".join([seed, *map(str, parts)]).encode()).hexdigest()[:8], 16)


@cache
def variants() -> dict:
    return yaml.safe_load((Path(__file__).parent / "variants.yaml").read_text(encoding="utf-8"))


def variant(key: str, seed: str, lang: str, *salt, turn: int = 0, **values) -> str:
    """One of the phrasings of `key`; `turn` moves on through them, so that a report does not repeat one."""
    choices = variants()[key][lang]
    text = choices[(rank(seed, key, *salt) + turn) % len(choices)]
    return fill(text, lang, **values) if values else text
