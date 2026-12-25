"""Text rules of change order 10 that any report must pass, whoever wrote it: used by the validator on every
narration and by the audit (narrator/audit.py) over the regression set."""

import re
from functools import cache

from backend import i18n
from engine.constants import PLANETS


@cache
def _dasha_pattern(lang: str) -> re.Pattern:
    planets = "|".join(sorted((i18n.planet(p, lang) for p in PLANETS), key=len, reverse=True))
    word = r"(?:दशा|dasha\b|Dasha\b)"
    # "X दशा" or "X-Y दशा": the words महादशा / अंतर्दशा / प्रत्यंतर दशा do not match. A single planet with
    # "प्रत्यंतर दशा" carries its level.
    return re.compile(rf"(?:(?:{planets})-)+(?:{planets})(?:\s+प्रत्यंतर|\s+pratyantar)?\s+{word}"
                      rf"|(?<!-)(?:{planets})\s+{word}")  # fmt: skip


def dasha_mentions(text: str, lang: str) -> list[str]:
    """Dasha mentions in running text that do not name their level (A2)."""
    return [m[0] for m in _dasha_pattern(lang).finditer(text)]


# A6: a dignity is stated as what it is, never as one of two
VAGUE_DIGNITY = re.compile(
    r"own or exalted|own/exalted|स्व(?:राशी|राशि)\s*(?:/|किंवा|या)\s*(?:उच्च)|अपनी या उच्च|स्वतःची किंवा उच्च", re.I
)
# A4: a month is told by its dates of change, not by what holds for most of it
MAJORITY = re.compile(r"बहुतांश महिना|महिन्याचा मोठा भाग|महीने का (?:अधिकांश|बड़ा) हिस्सा|most of the month", re.I)

# A10: generic lifestyle tips belong to the health section, once each
TIPS = {
    "en": {"sleep": r"\bsleep|\bbedtime", "exercise": r"\bexercise|\bworkout|\bwalk\b|\bstretching\b",
           "phone": r"\bphone|\bscreen|\bdigital break|\boffline", "meditation": r"\bmeditat|\bbreathing"},
    "mr": {"sleep": r"झोप", "exercise": r"व्यायाम|फेरफटका|चालायला", "phone": r"फोन|मोबाइल|मोबाईल|स्क्रीन",
           "meditation": r"ध्यान(?!ात)|प्राणायाम"},
    "hi": {"sleep": r"नींद", "exercise": r"व्यायाम|कसरत|सैर|टहल", "phone": r"फ़ोन|फोन|मोबाइल|स्क्रीन",
           "meditation": r"ध्यान (?:करें|लगाएँ|का अभ्यास)|मिनट ध्यान|प्राणायाम"},
}  # fmt: skip


def tips_in(text: str, lang: str) -> list[str]:
    return [tip for tip, pattern in TIPS[lang].items() if re.search(pattern, text, re.I)]
