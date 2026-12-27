"""Checks a finished complete patrika: the detailed checks over its own section list. The C4 rules (cards, dates,
page count, private words) are added on top of this."""

from collections.abc import Callable

from backend.app.detailed.validator import validate as validate_blocks
from engine.complete.config import load

SECTION_IDS = tuple(s["id"] for s in load()["sections"])
OPTIONAL = ("lalkitab",)


def validate(document: dict, private: tuple[str, ...] = (), resolves: Callable[[str], bool] | None = None) -> list[str]:
    return validate_blocks(document, private, resolves, section_ids=SECTION_IDS, optional=OPTIONAL)
