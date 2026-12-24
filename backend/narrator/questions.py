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


def intent(text: str, lang: str) -> tuple[str | None, int]:
    """What the question asks for: "months", "year" (with the months it spans), "when", or None."""
    text = text.lower()
    asked = {
        kind: any(_found(w, text, "mr" if lang == "mr" else lang) for w in words)
        for kind, words in _data("keywords.yaml")["intents"][lang].items()
    }
    kind = next((k for k in ("months", "year", "when") if asked[k]), None)
    return kind, 24 if asked["two_years"] else 12


def on_subject(sentence: str, topic: str, lang: str) -> bool:
    """Whether a sentence speaks of the topic itself (content/questions/subjects.yaml)."""
    start = r"\b" if lang == "en" else rf"(?<!{_WORD})"
    words = _data("subjects.yaml")[lang][topic]
    return any(re.search(start + re.escape(w), sentence.lower()) for w in words)


def scores(text: str, lang: str) -> dict[str, int]:
    """Matched keywords per topic; a longer phrase counts for more."""
    text = text.lower()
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
