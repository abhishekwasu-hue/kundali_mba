"""The content check of catalogue and live-session text (magic remedies law, no fear selling, no contacts)."""

import re
from functools import cache

import yaml

from backend.app.consult import moderation

REFUSED = moderation.PROFILE_REFUSED | {"fear"}


def _fold(text: str) -> str:
    return moderation.plain_text(text).replace("\u093c", "").lower()


@cache
def _claims() -> tuple[re.Pattern, ...]:
    rows = yaml.safe_load((moderation.FOLDER / "remedy.yaml").read_text(encoding="utf-8"))
    return tuple(re.compile(moderation.plain_text(row).replace("\u093c", ""), re.I) for row in rows)


def problems(*texts: str) -> list[str]:
    """Why this text may not be published; empty when it may."""
    found: set[str] = set()
    for text in texts:
        found |= set(moderation.flags(text)) & REFUSED
        if any(pattern.search(_fold(text)) for pattern in _claims()):
            found.add("claim")
    return sorted(found)
