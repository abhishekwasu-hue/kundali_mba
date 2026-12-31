"""Stands in for backend.narrator.horoscope and free_texts: same signatures, no real words."""

import hashlib
import sys
from dataclasses import dataclass
from types import ModuleType

CALLS: list[tuple] = []


@dataclass
class HoroscopeFacts:
    period: str
    date: object
    moon_sign: int
    lagna: int | None
    transits: list
    bav: dict
    dasha: str | None
    pratyantar: str | None


def _document(title: str, items: list[str]) -> dict:
    return {"title": title, "sections": [{"id": "s", "heading": title, "items": items}]}


def compose(facts, lang, seen, fit=None):
    CALLS.append(("horoscope", facts, set(seen)))
    line = f"{facts.period} {facts.date} {lang}"
    return _document("horoscope", [line]), {hashlib.sha256(line.encode()).hexdigest()}


def _text(kind):
    def make(*args):
        CALLS.append((kind, *args))
        return _document(kind, [f"<{kind}>"])

    return make


def install(monkeypatch) -> None:
    CALLS.clear()
    horoscope = ModuleType("backend.narrator.horoscope")
    horoscope.HoroscopeFacts, horoscope.compose = HoroscopeFacts, compose
    texts = ModuleType("backend.narrator.free_texts")
    for kind in ("matching", "muhurta", "festivals", "varshaphal", "alerts"):
        setattr(texts, kind, _text(kind))
    texts.panchang_labels = lambda lang: {"lang": lang}
    texts.texts = lambda lang: {"matching": {"person": {"groom": "<groom>", "bride": "<bride>"}}}
    for module in (horoscope, texts):
        monkeypatch.setitem(sys.modules, module.__name__, module)
