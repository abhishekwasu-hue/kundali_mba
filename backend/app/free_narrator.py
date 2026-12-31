"""The one place the free-feature API touches the text code (backend/narrator).

The narrator only writes words: every function returns `{title, sections: [{id, heading, items: [str]}]}`. It is
imported when first used, so that tests can put a stub in its place."""

import importlib

from fastapi import HTTPException


def _load(name: str):
    try:
        return importlib.import_module(f"backend.narrator.{name}")
    except ModuleNotFoundError as error:
        raise HTTPException(503, "somethingWrong") from error


def compose_horoscope(facts: dict, lang: str, seen: set[str], reader=None) -> tuple[dict, list[str]]:
    """`facts` holds the fields of `HoroscopeFacts`; `reader` (engine.audience.Audience) is a saved profile's person."""
    from backend.audience import Filter

    module = _load("horoscope")
    fit = Filter(reader, lang) if reader else None
    document, used = module.compose(module.HoroscopeFacts(**facts), lang, seen, fit)
    return document, sorted(used)


def text(kind: str, lang: str, *results) -> dict:
    """`kind` is matching, muhurta, festivals, varshaphal or alerts."""
    return getattr(_load("free_texts"), kind)(*results, lang)


def matching_sides(lang: str) -> dict:
    """{"groom": ..., "bride": ...} in the reader's language."""
    return _load("free_texts").texts(lang)["matching"]["person"]


def panchang_labels(lang: str):
    return _load("free_texts").panchang_labels(lang)
