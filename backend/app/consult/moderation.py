"""Automatic flags on messages, summaries, reviews and profile text: contact details by pattern, and the phrase lists
of content/moderation/{mr,hi,en}.yaml. All languages are checked, because people mix them. Nothing is logged."""

import re
import unicodedata
from functools import cache
from pathlib import Path

import yaml

from backend.narrator.validator import contains

FOLDER = Path(__file__).resolve().parents[3] / "content" / "moderation"
_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
_PHONE = re.compile(r"(?<!\d)(?:\+?\d[\s().-]{0,2}){9,}\d(?!\d)")
_EMAIL = re.compile(r"[\w.+-]+\s*(?:@|\(at\)|\[at\])\s*[\w-]+\s*(?:\.|\(dot\)|\[dot\])\s*[a-z]{2,}", re.I)
_HANDLE = re.compile(r"(?<![\w.])[\w.-]{2,}@(?:ok\w+|ybl|ibl|axl|upi|paytm|apl|sbi|icici|hdfcbank)\b"
                     r"|\b(?:upi|gpay|phonepe|paytm|google pay)\b", re.I)  # fmt: skip
_LINK = re.compile(r"https?://|www\.|\b[\w-]+\.(?:com|in|org|net|me|io|co|app|link|ly)\b(?:/\S*)?", re.I)
PATTERNS = {"phone": _PHONE, "email": _EMAIL, "payment": _HANDLE, "link": _LINK}
# a claim of cure, prevention or treatment, contact details or a guarantee may not stand on a public profile
PROFILE_REFUSED = {"phone", "email", "payment", "link", "guarantee", "medical", "contact"}


def plain_text(text: str) -> str:
    """Compatibility forms folded and invisible format characters (category Cf) removed, so neither hides a match."""
    folded = unicodedata.normalize("NFKC", text)
    return unicodedata.normalize("NFKC", "".join(ch for ch in folded if unicodedata.category(ch) != "Cf"))


@cache
def phrases() -> dict[str, tuple[str, ...]]:
    found: dict[str, list[str]] = {}
    for lang in ("mr", "hi", "en"):
        for category, values in yaml.safe_load((FOLDER / f"{lang}.yaml").read_text(encoding="utf-8")).items():
            found.setdefault(category, []).extend(plain_text(str(v)) for v in values)
    return {k: tuple(v) for k, v in found.items()}


def flags(text: str) -> list[str]:
    plain = plain_text(text)
    digits = plain.translate(_DIGITS)
    found = {name for name, pattern in PATTERNS.items() if pattern.search(digits)}
    found |= {name for name, listed in phrases().items() if any(contains(plain, p) for p in listed)}
    return sorted(found)
