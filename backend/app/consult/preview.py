"""What the requested astrologer may see before accepting: the question and a kundli summary, under the client's
consent for that request. Never the name, phone number or birth date, time or place. Masking free text is best
effort, so when a question still looks as if it carries birth details, only its category is shown."""

import json
import re
from functools import cache
from pathlib import Path

from backend.app.consult.moderation import PATTERNS, plain_text

NOTICE_VERSION = "2"  # a new text of `previewConsent` (backend/i18n/strings.yaml, app) gets a new version
SUMMARY_FIELDS = ("lagna_sign", "moon_sign", "nakshatra", "pada", "dasha", "near_border", "time_unknown")

_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")  # one character for one: positions stay
HIDDEN = "•••"
# \b does not work for Devanagari: its vowel signs are not "word" characters. The danda ends a word.
_LETTER = r"[\w\u0900-\u0963\u0966-\u097F]"
_GLOSSARY = Path(__file__).resolve().parents[3] / "docs" / "language" / "glossary.json"


@cache
def _patterns() -> tuple[re.Pattern, ...]:
    months = json.loads(_GLOSSARY.read_text(encoding="utf-8"))["months"].values()
    names = {plain_text(m[lang]) for m in months for lang in ("mr", "hi", "en")}
    names |= {"ऑगस्ट", "ऑक्टोबर", "अगस्त", "अक्तूबर", "सितम्बर", "नवम्बर", "दिसम्बर"}
    names |= {"Jan", "Feb", "Mar", "Apr", "Jun", "Jul", "Aug", "Sep", "Sept", "Oct", "Nov", "Dec"}
    ambiguous = {"मे", "मई", "may", "mar"}  # also ordinary words or parts of them: a month only next to a day or year
    names = {n for n in names if n.lower() not in ambiguous}
    month = "(?:" + "|".join(sorted(map(re.escape, names), key=len, reverse=True)) + ")"
    short = "(?:" + "|".join(sorted(ambiguous, key=len, reverse=True)) + ")"
    day = r"(?:\d{1,2}(?:st|nd|rd|th)?[\s,.-]*(?:of\s+)?)"
    year = r"(?:[\s,.'-]*\d{2,4})"
    half = r"(?:[ap]\.?\s?m\.?(?![a-z]))"
    return (
        PATTERNS["email"], PATTERNS["link"], PATTERNS["phone"],
        re.compile(r"(?<![\w.])@[\w.]{2,}"),
        re.compile(rf"(?<!{_LETTER}){day}?{month}(?![A-Za-z]){year}?", re.I),
        re.compile(rf"(?<!{_LETTER}){day}{short}(?![A-Za-z]){year}?", re.I),
        re.compile(rf"(?<!{_LETTER}){short}(?!{_LETTER}){year}", re.I),
        re.compile(r"(?<!\d)\d{1,4}\s*[/.-]\s*\d{1,2}\s*[/.-]\s*\d{2,4}(?!\d)"),  # a date
        re.compile(rf"(?<!\d)\d{{1,2}}\s*[:.]\s*\d{{2}}(?!\d)(?:\s*{half})?", re.I),  # a time, dotted too
        re.compile(rf"(?<!\d)\d{{1,2}}\s*(?:{half}|o.?clock|वाज\w*|बज\w*)", re.I),
        re.compile(r"(?<!\d)(?:19|20)\d{2}(?!\d)"),  # a bare year
    )  # fmt: skip


# words around a birth time or date that masking cannot be sure about
_DOUBT = re.compile(
    r"जन्म|पैदा|वाज(?:ता|ले|ून)|बजे|साडे|साढ़े|सव्वा|सवा\s|पावणे|पौने|मध्यरात्र|आधी\s?रात|"
    r"\b(?:born|birth|dob|noon|midnight|o.?clock|half past|quarter (?:past|to)|in the (?:morning|evening))\b|"
    r"माझे\s+नाव|माझं\s+नाव|मेरा\s+नाम|\bmy name\b|\b(?:I am|I'm)\s+(?-i:[A-Z])[a-z]+|"  # an introduction
    r"\d{2,}", re.I)  # fmt: skip


def mask(text: str, words: tuple[str, ...] = ()) -> str:
    """Contact details, handles, dates, times, years and the given names and places are hidden."""
    plain = plain_text(text)
    digits = plain.translate(_DIGITS)
    patterns = list(_patterns())
    for word in {plain_text(w).strip(".,()") for w in words}:
        if len(word) >= 3:
            patterns.append(re.compile(re.escape(word), re.I))
        elif len(word) == 2:  # a short name only as a word of its own
            patterns.append(re.compile(rf"(?<!{_LETTER}){re.escape(word)}(?!{_LETTER})", re.I))
    hidden = bytearray(len(plain))
    for pattern in patterns:
        for found in pattern.finditer(digits):
            hidden[found.start() : found.end()] = b"\x01" * (found.end() - found.start())
    out = []
    for i, ch in enumerate(plain):
        if not hidden[i]:
            out.append(ch)
        elif i == 0 or not hidden[i - 1]:
            out.append(HIDDEN)
    return "".join(out)


def question(text: str, category: str, words: tuple[str, ...]) -> dict:
    """The masked text, or only the category when in doubt."""
    masked = mask(text, words)
    doubtful = _DOUBT.search(masked.translate(_DIGITS))
    return {"category": category, "text": None if doubtful else masked}


def summary(header: dict) -> dict:
    """An allow list from the chart header. Without a birth time there is no lagna to show."""
    out = {k: header[k] for k in SUMMARY_FIELDS}
    if out["time_unknown"]:
        out["lagna_sign"] = None
    return out
