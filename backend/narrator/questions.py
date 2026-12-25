"""Which topic a user's question is about, from keyword lists (change order 4, item 5)."""

import difflib
import re
from functools import cache
from pathlib import Path

import yaml

from backend.narrator.library import TOPICS
from backend.narrator.validator import _WORD

KEYWORDS = Path(__file__).resolve().parents[2] / "content" / "questions" / "keywords.yaml"
# the form's own category is the best guess when no word of the question is known
CATEGORY_TOPIC = {
    "career": "career", "money": "money", "education": "education", "family": "home", "marriage": "marriage",
    "health_lifestyle": "health", "business": "career", "other": "timing",
}  # fmt: skip


# When two topics match equally, the narrower one is meant: "my children's progress" is about the children.
TIE_ORDER = ("trading", "children", "marriage", "education", "home", "health", "travel", "spiritual", "money", "career")


@cache
def keywords(lang: str) -> dict[str, list[str]]:
    return yaml.safe_load(KEYWORDS.read_text(encoding="utf-8"))[lang]


def _found(word: str, text: str, lang: str) -> bool:
    # English allows a plural; Marathi joins case endings to the word, so only its start must match
    end = r"(?:s|es)?\b" if lang == "en" else "" if lang == "mr" and len(word) > 2 else rf"(?!{_WORD})"
    start = r"\b" if lang == "en" else rf"(?<!{_WORD})"
    return re.search(start + re.escape(word.lower()) + end, text) is not None


@cache
def _data(name: str) -> dict:
    return yaml.safe_load((KEYWORDS.parent / name).read_text(encoding="utf-8"))


# "कधीकधी" (sometimes) and the like ask for no time
_NOT_WHEN_MR = re.compile(rf"(?<!{_WORD})कधी(?:[\s-]*कधी|तरी|च|ही|काळी)(?!{_WORD})")
_MODAL = r"(?:will|shall|can|could|should|would|may|might|must)"
_ASKING_WHEN = (
    r"\s*(?:\?|$)",
    rf"\s+(?:{_MODAL}|is|are|am|do|does|did|to)\b",
    rf"\s+(?:(?:i|we|he|she|they|it)|(?:my|our|the)\s+\w+)\s*(?:{_MODAL}\b|'ll\b)",
)
# "when" that only opens a clause: "when I meditate I feel anxious"
_CLAUSE_WHEN = re.compile(rf"\bwhen\b(?!{'|'.join(_ASKING_WHEN)})")
_YEARS = {
    "en": r"\b(?:next|coming)\s+(two|three|four|five|[2-5])\s+years?\b",
    "mr": r"(?:येत्या|पुढील|पुढच्या)\s+(दोन|तीन|चार|पाच|[2-5२-५])\s+वर्ष",
    "hi": r"(?:अगले|आने वाले)\s+(दो|तीन|चार|पाँच|पांच|[2-5२-५])\s+(?:साल|वर्ष)",
}
_NUMBERS = {
    "two": 2, "three": 3, "four": 4, "five": 5, "दोन": 2, "दो": 2, "तीन": 3, "चार": 4, "पाच": 5, "पाँच": 5,
    "पांच": 5,
}  # fmt: skip
_HOW = {
    "en": r"\b(?:will|how|would|is|be)\b",
    "mr": r"कसे|कसा|कसं|कशी|राहील|असेल|चांगल|होईल",
    "hi": r"कैसा|कैसे|कैसी|रहेगा|अच्छा|होगा|होगी",
}


def _plain(text: str, lang: str) -> str:
    """Lower case, without the words that only look like a question about time."""
    text = text.lower()
    pattern = {"mr": _NOT_WHEN_MR, "en": _CLAUSE_WHEN}.get(lang)
    return pattern.sub(" ", text) if pattern else text


def asked_year(text: str, lang: str) -> int | None:
    """The calendar year a question asks about, as in "Will 2027 be good?"."""
    text = text.lower().translate(str.maketrans("०१२३४५६७८९", "0123456789"))
    found = re.search(r"(?<!\d)20\d\d(?!\d)", text)
    return int(found[0]) if found and re.search(_HOW[lang], text) else None


def intent(text: str, lang: str) -> tuple[str | None, int]:
    """What the question asks for: "months", "year" (with the months it spans), "when", or None."""
    text = _plain(text, lang)
    asked = {
        kind: any(_found(w, text, lang) for w in words)
        for kind, words in _data("keywords.yaml")["intents"][lang].items()
    }
    kind = next((k for k in ("months", "year", "when") if asked[k]), None)
    years = 2 if asked["two_years"] else 1
    if found := re.search(_YEARS[lang], text):
        years = _NUMBERS.get(found[1]) or int(found[1])
        kind = "months" if kind == "months" else "year"
    return kind, 12 * years


def on_subject(sentence: str, topic: str, lang: str) -> bool:
    """Whether a sentence speaks of the topic itself (content/questions/subjects.yaml)."""
    data, text = _data("subjects.yaml"), sentence.lower()
    excluded = data["exclude"][lang].get(topic, ())
    if topic != "health":  # advice about the body is off the subject of every other question
        excluded = (*excluded, *data["health_talk"][lang])
    if any(_speaks(w, text, lang) for w in excluded):
        return False
    return any(_speaks(w, text, lang) for w in data[lang][topic])


def _speaks(word: str, text: str, lang: str) -> bool:
    """A whole word, with its plural or verb ending in English. "stem*" matches any ending. In Marathi and Hindi
    case endings join the word, so its start must match, unless it is written "word="."""
    stem = re.escape(word.rstrip("*="))
    if lang == "en":
        pattern = rf"\b{stem}" + ("" if word.endswith("*") else r"(?:s|es|d|ed|ing|er|ers)?\b")
    else:
        pattern = rf"(?<!{_WORD}){stem}" + (rf"(?!{_WORD})" if word.endswith("=") else "")
    return re.search(pattern, text) is not None


def scores(text: str, lang: str) -> dict[str, int]:
    """Matched keywords per topic; a longer phrase counts for more."""
    text = _plain(text, lang)
    return {
        topic: sum(len(word.split()) for word in keywords(lang)[topic] if _found(word, text, lang)) for topic in TOPICS
    }


def classify(text: str, lang: str) -> str | None:
    """The topic, or None when no keyword matches. "When" words decide only when nothing else does."""
    found = scores(text, lang)
    subject = {t: n for t, n in found.items() if n and t != "timing"}
    if subject:
        return max(sorted(subject, key=TIE_ORDER.index), key=subject.get)
    return "timing" if found["timing"] else None


def closest(text: str, lang: str, category: str) -> tuple[str, str]:
    """Two topics to offer as choices: the category the user picked, then the topic whose words look most like
    the question's."""
    first = CATEGORY_TOPIC.get(category, "timing")
    words = re.findall(rf"{_WORD}+", text.lower())

    def likeness(topic: str) -> float:
        return max((difflib.SequenceMatcher(None, w, k).ratio() for w in words for k in keywords(lang)[topic]),
                   default=0.0)  # fmt: skip

    second = max((t for t in TOPICS if t != first), key=likeness)
    return first, second
