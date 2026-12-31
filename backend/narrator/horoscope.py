"""Horoscope text from hand-written pools (content/free). It picks sentences; it never calculates.

A sentence is identified by `sentence_hash`. The caller keeps the hashes used in the last `horoscope.no_repeat_days`
and passes them as `seen`; none of those is used again. When a pool has nothing unused, that section is left out.
"""

import hashlib
import re
from datetime import date
from typing import Literal

from pydantic import BaseModel

from backend.audience import Filter
from backend.narrator.free_texts import document, section, texts
from engine.models import TransitPlanet

Period = Literal["day", "week", "month", "year"]


class HoroscopeFacts(BaseModel):
    period: Period
    date: date
    moon_sign: int  # natal, 0 = Aries
    lagna: int | None = None  # None without a birth time
    transits: list[TransitPlanet] = []  # as of the period
    bav: dict[str, int] = {}  # planet -> bindus where it is transiting; else TransitPlanet.bav_bindus
    dasha: str | None = None  # running mahadasha lord, None without a birth time
    pratyantar: str | None = None


# words that only fit the day view ("आज" but not "आजार" or "आजी")
ONE_DAY = re.compile(
    r"\b(?:today|this morning|this evening|tonight)\b|(?<![\u0900-\u097f])(?:आज(?![\u0900-\u097f])|आजच|आजपासून)",
    re.IGNORECASE,
)


def sentence_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def _house(facts: HoroscopeFacts, planet: str, from_lagna: bool = False) -> int | None:
    found = next((p for p in facts.transits if p.id == planet), None)
    if found is None:
        return None
    return found.house_from_lagna if from_lagna and facts.lagna is not None else found.house_from_moon


def _support(facts: HoroscopeFacts, planet: str) -> str | None:
    found = next((p for p in facts.transits if p.id == planet), None)
    bindus = facts.bav.get(planet, found.bav_bindus if found else None)
    if bindus is None:
        return None
    return "high" if bindus >= 5 else "medium" if bindus == 4 else "low"


def compose(facts: HoroscopeFacts, lang: str, seen: set[str], fit: Filter | None = None) -> tuple[dict, set[str]]:
    """(document, hashes of the sentences used in it). `seen` is not changed. `fit`: whom a
    horoscope of a saved profile is for; the one of a sign alone is for everybody and is not filtered."""
    t = texts(lang)
    used: set[str] = set()

    def pick(key: str, *pools: list[str]) -> list[str]:
        """The first unused sentence of the first pool that has one; the start depends on the date and sign."""
        seed = f"{facts.date.isoformat()}|{facts.period}|{facts.moon_sign}|{key}"
        start = int(sentence_hash(seed), 16)
        for pool in pools:
            for i in range(len(pool)):
                text = pool[(start + i) % len(pool)]
                if facts.period == "week" and ONE_DAY.search(text):
                    continue
                if fit and not fit.fits(text):
                    continue
                digest = sentence_hash(text)
                if digest not in seen and digest not in used:
                    used.add(digest)
                    return [fit.terms(text) if fit else text]
        return []

    def by_house(group: str, planet: str, from_lagna: bool = False) -> list[str]:
        house = _house(facts, planet, from_lagna)
        if house is None:
            return []
        entry = t[group][house]
        return [entry] if isinstance(entry, str) else entry

    def support(planet: str) -> list[str]:
        band = _support(facts, planet)
        return pick("support", t["h_support"][band]) if band else []

    def timing(*levels: str) -> list[str]:
        items = []
        for level in levels:
            lord = getattr(facts, level)
            if lord:
                items += pick(level, [t[f"h_{level}"][lord]])
        return items

    head = t["horoscope"]["head"]
    period = facts.period
    day = period == "day"
    prefix = "h_day" if day else "h_long"
    parts: dict[str, list[str]] = {}
    if period in ("day", "week"):
        # the week view skips sentences about one day, and may then fall back to the slower planets
        slower = [by_house("h_sun_house", "sun", from_lagna=True), by_house("h_jupiter_house", "jupiter")]
        parts["overview"] = pick("overview", by_house("h_moon_house", "moon"), t["h_day_open"],
                                 *(slower if period == "week" else []))  # fmt: skip
    elif period == "month":
        parts["overview"] = pick("overview", by_house("h_sun_house", "sun", from_lagna=True), t["h_day_open"])
    else:
        parts["overview"] = pick("overview", by_house("h_jupiter_house", "jupiter"), t["h_day_open"])
    for name in ("work", "people", "care"):
        parts[name] = pick(name, t[f"{prefix}_{name}"])
    if period == "day":
        parts["period"] = support("moon")
        parts["timing"] = timing("pratyantar")
    elif period == "week":
        parts["period"] = support("sun")
        parts["timing"] = timing("pratyantar")
    elif period == "month":
        parts["period"] = pick("saturn", by_house("h_saturn_house", "saturn")) + support("sun")
        parts["timing"] = timing("dasha", "pratyantar")
    else:
        parts["period"] = pick("saturn", by_house("h_saturn_house", "saturn")) + support("jupiter")
        parts["timing"] = timing("dasha")
    if fit:  # a part whose every sentence is about another time of life
        parts |= {name: [fit.advice()] for name in ("work", "people", "care") if not parts[name]}
        head = head | {name: fit.terms(head[name]) for name in parts}
    sections = [section(name, head[name], items) for name, items in parts.items()]
    return document(t["horoscope"]["title"][period], sections), used
