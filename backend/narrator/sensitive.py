"""Questions that no chart may answer: a person's death or lifespan, the outcome of a grave illness or operation, how
a pregnancy goes, the sex of a child. Every place that answers a typed question asks `kind_of` first, before it looks
for a topic, and gives `answer`: a fixed text without a date or a reading. Such a question is never sent to a model.

The words are in content/questions/sensitive.yaml. The lists of all languages are read for every question, as people
write in another language than the report's, and in Latin letters."""

import re
from functools import cache
from pathlib import Path

import yaml

from backend import i18n
from backend.narrator.redact import plain
from backend.narrator.schema import Paragraph, Section

ROOT = Path(__file__).resolve().parents[2]
# a question about dying of an illness is one about dying; a child's sex is asked before how the birth goes
KINDS = ("child_sex", "death", "pregnancy", "illness")
WITHHELD = "withheld"  # the `qtype` of a section, and the topic or outcome elsewhere, of a question so answered
_CHAR = r"\w\u0900-\u0963\u0966-\u097f"
_CLAUSE = re.compile(r"(?<=[.;,!?।\n])\s*")
FEW_WORDS = 4  # "death yoga", "my cancer": nothing is asked in so many words, yet it is the question


def _data() -> dict:
    return yaml.safe_load((ROOT / "content" / "questions" / "sensitive.yaml").read_text(encoding="utf-8"))


def _normal(text: str) -> str:
    text = plain(text).replace("\u0901", "\u0902").replace("\u2019", "'").lower()
    return re.sub(r"[^\S\n]+", " ", text).strip()


@cache
def _patterns() -> dict[str, dict[str, re.Pattern]]:
    data = _data()

    def one(source: str) -> str:
        for name in ("person", "person_dev"):
            source = source.replace(f"{{{name}}}", f"(?:{data[name]})")
        source = plain(source).replace("\u0901", "\u0902")
        return source.replace("<", rf"(?<![{_CHAR}])").replace(">", rf"(?![{_CHAR}])")

    def all_of(sources: list[str]) -> re.Pattern:
        return re.compile("|".join(f"(?:{one(s)})" for s in sources) or r"(?!)")

    out = {"common": {k: all_of(data[k]) for k in ("asks_something", "outcome")}}
    for kind in KINDS:
        out[kind] = {k: all_of(data[kind].get(k, [])) for k in ("neutral", "asks", "names", "with_outcome")}
    return out


def kind_of(text: str) -> str | None:
    """Which of KINDS a typed question is about, or None for a question the chart may answer."""
    text = _normal(text or "")
    common = _patterns()["common"]
    short = len(text.split()) <= FEW_WORDS
    for kind in KINDS:
        found = _patterns()[kind]
        said = re.sub(r" +", " ", found["neutral"].sub(" \u2022 ", text))
        if found["asks"].search(said):
            return kind
        if found["names"].search(said):
            if short or (kind == "illness" and common["outcome"].search(said)):
                return kind
            if any(found["names"].search(c) and common["asks_something"].search(c) for c in _CLAUSE.split(said)):
                return kind
        if found["with_outcome"].search(said) and common["outcome"].search(said):
            return kind
    return None


@cache
def _helpline() -> str:
    """The number the wellbeing card shows (config/wellbeing_phrases.yaml)."""
    return yaml.safe_load((ROOT / "config" / "wellbeing_phrases.yaml").read_text(encoding="utf-8"))["helpline"]


@cache
def _answers() -> dict:
    return _data()["answers"]


def answer(kind: str, lang: str) -> str:
    return _answers()[kind][lang].format(helpline=i18n.num(_helpline(), lang))


def section(kind: str, number: int, title: str, lang: str) -> Section:
    """The report section of such a question: it keeps its number and its title, and holds the fixed answer alone."""
    return Section(id=f"question_{number}", title=title, paragraphs=[Paragraph(text=answer(kind, lang))],
                   qtype=WITHHELD)  # fmt: skip
