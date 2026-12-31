"""Text rules of change order 15: full sentences (K1.4), universal wording (K2.4), safe wording on factor cards.

The short-text rule is for interpretive fields only; names, labels and source tags are not passed here.
"""

import re
import unicodedata
from functools import lru_cache

from backend.karma import library
from backend.narrator.validator import contains, word_list

LANGS = ("mr", "hi", "en")
MIN_WORDS = 6
MIN_PLAIN_WORDS = 2  # a text made of technical terms and numbers says nothing to a lay reader
CARD_FIELDS = ("what", "why", "daily", "reduces", "improves", "closing")
JARGON = {
    "en": "sun moon mars mercury jupiter venus saturn rahu ketu dasha antardasha mahadasha bhava lagna navamsha d9 d10 "
    "sav bav avastha combust debilitated exalted mrita vriddha karaka atmakaraka yoga nakshatra house lord sign weak "
    "strong retention",
    "mr": "रवि चंद्र मंगळ बुध गुरू शुक्र शनी राहू केतू दशा अंतर्दशा महादशा भाव लग्न नवमांश अष्टकवर्ग अवस्था अस्त दुर्बल "
    "उच्च मृत वृद्ध कारक आत्मकारक योग नक्षत्र स्थान स्वामी राशी कमकुवत बलवान",
    "hi": "सूर्य चंद्र चंद्रमा मंगल बुध गुरु शुक्र शनि राहु केतु दशा अंतर्दशा महादशा भाव लग्न नवांश अष्टकवर्ग अवस्था अस्त "
    "नीच उच्च मृत वृद्ध कारक आत्मकारक योग नक्षत्र स्वामी राशि कमज़ोर बलवान",
}
PRACTICE_BANNED = re.compile(
    r"\b(gemstones?|gold|silver|buy|purchase|guarantee\w*|will (remove|cure|solve))\b|रत्न|सोने|सोनं|चांदी|खरेदी|खरीद", re.I
)
FEAR = {
    "en": ("will destroy", "doomed", "no hope", "will fail", "will lose"),
    "mr": ("नष्ट होईल", "अपयशच", "नुकसान होईलच"),
    "hi": ("नष्ट होगा", "नष्ट हो जाएगा", "असफलता ही", "नुकसान होगा ही"),
}


def _plain(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFC", text) if unicodedata.category(c) != "Cf")


# a rule text that carries on from the sentence before it ("It also asks ..."): on a card it stands alone
_CONTINUES = {"mr": ("तसेच ", "या स्थितीत "), "hi": ("साथ ही ", "इस स्थिति में "),
              "en": ("It also asks ", "This placement asks ")}  # fmt: skip
# digit ordinals that are not written with the general suffix (१व्या -> १ल्या, 1वें -> 1ले)
_ORDINALS = {
    "mr": ("व्या", {1: "ल्या", 2: "ऱ्या", 3: "ऱ्या", 4: "थ्या"}),
    "hi": ("वें", {1: "ले", 2: "रे", 3: "रे", 4: "थे", 6: "ठे"}),
}


def standalone(text: str, lang: str) -> str:
    start, instead = _CONTINUES[lang]
    return instead + text[len(start) :] if text.startswith(start) else text


def ordinals(text: str, lang: str) -> str:
    if lang not in _ORDINALS:
        return text
    suffix, special = _ORDINALS[lang]
    return re.sub(rf"(?<!\d)(\d){suffix}", lambda m: m[1] + special.get(int(m[1]), suffix), text)


def words(text: str) -> list[str]:
    return [w for w in (t.strip(".,;:!?।()[]{}\"'“”‘’-–—") for t in text.split()) if w]


@lru_cache
def scale_list(lang: str) -> tuple[str, ...]:
    path = library.CONTENT / "karma" / "scale_words" / f"{lang}.txt"
    lines = path.read_text(encoding="utf-8").splitlines()
    return tuple(_plain(x.strip()) for x in lines if x.strip() and not x.startswith("#"))


def scale_words(text: str, lang: str) -> list[str]:
    plain = _plain(text)
    return [p for p in scale_list(lang) if contains(plain, p)]


def too_short(text: str, lang: str) -> str | None:
    """Why the text is not a full explanation: "short", "jargon" or None."""
    found = words(text)
    if len(found) < MIN_WORDS:
        return "short"
    jargon = set(JARGON[lang].split())
    plain = [w for w in found if w.lower() not in jargon and not w.isdigit()]
    return "jargon" if len(plain) < MIN_PLAIN_WORDS else None


def problems(text: str, lang: str) -> list[str]:
    """Every rule on one interpretive text."""
    kind = too_short(text, lang)
    out = [kind] if kind else []
    out += [f"scale word: {p}" for p in scale_words(text, lang)]
    plain = _plain(text)
    if lang == "en":
        plain = re.sub(r"\bCancer\b", "", plain)  # the sign, which the banned list's illness is not
    out += [f"banned: {p}" for p in word_list("banned", lang) if contains(plain, _plain(p))]
    out += [f"wrong-language word: {p}" for p in word_list("purity", lang) if contains(plain, _plain(p))]
    out += [f"fear wording: {p}" for p in FEAR[lang] if contains(plain, p)]
    if lang != "en" and re.search("[A-Za-z]{2,}", text):
        out.append("Latin letters")
    if lang == "en" and re.search("[ऀ-ॿ]", text):
        out.append("Devanagari in English")
    return out


def card_problems(card, lang: str) -> list[str]:
    """A FactorCard (or its dict) in `lang`: the text rules on every interpretive field, and the practice rules."""
    c = card if isinstance(card, dict) else card.model_dump()
    # a layer that the report has said before is left out (backend/app/once.py)
    left_out = set(CARD_FIELDS if c.get("compact") else c.get("said") or ())
    fields = [(f, c[f]) for f in CARD_FIELDS if c[f] or f not in left_out]
    fields += [(f"actions.{i}", a) for i, a in enumerate(c["actions"])]
    out = [f"{name}: {p}" for name, text in fields for p in problems(text, lang)]
    if practice := c.get("practice"):
        if not practice.get("source"):
            out.append("practice: no source")
        if hit := PRACTICE_BANNED.search(practice["text"]):
            out.append(f"practice: wording {hit.group()}")
        out += [f"practice: scale word: {p}" for p in scale_words(practice["text"], lang)]
    return out
