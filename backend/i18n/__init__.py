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


def dasha_label(lords: list[str], lang: str) -> str:
    return "-".join(planet(p, lang) for p in lords)
