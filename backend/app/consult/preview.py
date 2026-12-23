"""What the requested astrologer may see before accepting: the question and a kundli summary, under the client's
consent for that request. Never the name, phone number or birth date, time or place."""

import re

from backend.app.consult.moderation import PATTERNS, plain_text

NOTICE_VERSION = "1"  # a new text of `previewConsent` (backend/i18n/strings.yaml, app) gets a new version
SUMMARY_FIELDS = ("lagna_sign", "moon_sign", "nakshatra", "pada", "dasha", "near_border", "time_unknown")

_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")  # one character for one: positions stay
_WHEN = (re.compile(r"(?<!\d)\d{1,4}\s*[/.-]\s*\d{1,2}\s*[/.-]\s*\d{2,4}(?!\d)"),  # a date
         re.compile(r"(?<!\d)\d{1,2}:\d{2}(?!\d)"))  # a time of day
HIDDEN = "•••"


def mask(text: str, words: tuple[str, ...] = ()) -> str:
    """Best effort on free text: contact details, dates, times and the given names and place are hidden."""
    plain = plain_text(text)
    digits = plain.translate(_DIGITS)
    patterns = [PATTERNS["email"], PATTERNS["link"], PATTERNS["phone"], *_WHEN]
    patterns += [re.compile(re.escape(plain_text(w)), re.I) for w in words if len(w) >= 3]
    hidden = bytearray(len(plain))
    for pattern in patterns:
        for found in pattern.finditer(digits):
            hidden[found.start():found.end()] = b"\x01" * (found.end() - found.start())
    out = []
    for i, ch in enumerate(plain):
        if not hidden[i]:
            out.append(ch)
        elif i == 0 or not hidden[i - 1]:
            out.append(HIDDEN)
    return "".join(out)


def summary(header: dict) -> dict:
    """An allow list from the chart header. Without a birth time there is no lagna to show."""
    out = {k: header[k] for k in SUMMARY_FIELDS}
    if out["time_unknown"]:
        out["lagna_sign"] = None
    return out
