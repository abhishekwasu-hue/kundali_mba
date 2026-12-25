"""Glossary names and language-aware number / date formatting, shared by narrator and PDF."""

import json
from datetime import date
from functools import lru_cache
from pathlib import Path

from engine.constants import NAKSHATRAS, SIGNS

LANGS = ("mr", "hi", "en")
ROOT = Path(__file__).resolve().parents[2]
_DIGITS = str.maketrans("0123456789", "०१२३४५६७८९")


@lru_cache(maxsize=1)
def glossary() -> dict:
    return json.loads((ROOT / "docs/language/glossary.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def strings() -> dict[str, dict[str, str]]:
    return {lang: json.loads((Path(__file__).parent / f"{lang}.json").read_text(encoding="utf-8")) for lang in LANGS}


def t(key: str, lang: str) -> str:
    return strings()[lang][key]


def name(group: str, key, lang: str) -> str:
    return glossary()[group][str(key)][lang]


def planet(p: str, lang: str) -> str:
    return name("planets", p, lang)


def sign(index: int, lang: str) -> str:
    return name("signs", SIGNS[index], lang)


def nakshatra(index: int, lang: str) -> str:
    return name("nakshatras", NAKSHATRAS[index], lang)


def house(n: int, lang: str) -> str:
    return name("houses", n, lang)


def num(value, lang: str) -> str:
    return str(value) if lang == "en" else str(value).translate(_DIGITS)


def fmt_date(d: date, lang: str) -> str:
    return f"{num(d.day, lang)} {name('months', d.month, lang)} {num(d.year, lang)}"


def month_year(d: date, lang: str) -> str:
    return f"{name('months', d.month, lang)} {num(d.year, lang)}"


# the three levels of a Vimshottari period, in the order the lords are listed
DASHA_LEVELS = ("mahadasha", "antardasha", "pratyantar")
_LEVEL_NAMES = {
    "mahadasha": {"mr": "महादशा", "hi": "महादशा", "en": "Mahadasha"},
    "antardasha": {"mr": "अंतर्दशा", "hi": "अंतर्दशा", "en": "Antardasha"},
    "pratyantar": {"mr": "प्रत्यंतर दशा", "hi": "प्रत्यंतर दशा", "en": "Pratyantar dasha"},
}


def period_name(lord: str, level: str, lang: str) -> str:
    """One dasha period with its level, the only way the reports name it (change order 10, A2)."""
    return f"{planet(lord, lang)} {_LEVEL_NAMES[level][lang]}"


def dasha_label(lords: list[str], lang: str) -> str:
    """A period by its full chain, "Saturn Mahadasha – Mercury Antardasha": `lords` starts at the Mahadasha."""
    return " – ".join(period_name(p, level, lang) for level, p in zip(DASHA_LEVELS, lords, strict=False))


# engine dignity value -> glossary term: the one dignity table of every report (A6)
DIGNITY_TERMS = {
    "exalted": "exalted", "moolatrikona": "moolatrikona", "own": "own_sign", "friend": "friend_sign",
    "neutral": "neutral_sign", "enemy": "enemy_sign", "debilitated": "debilitated",
}  # fmt: skip


def dignity_name(dignity: str, lang: str) -> str:
    return name("terms", DIGNITY_TERMS[dignity], lang)
