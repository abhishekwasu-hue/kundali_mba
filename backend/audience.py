"""Keeps a text to its reader. engine/audience.py says who the reader is and which kinds of content do not suit them;
content/audience.yaml holds the words that show each kind and what is said instead; here both are applied to
sentences, guidance cards and whole reports. Every report goes through this one filter."""

import re
import unicodedata
from datetime import date
from functools import cache, lru_cache
from pathlib import Path

import yaml

from backend.i18n.inflect import oblique_hi
from engine.audience import Audience, reader_of
from engine.complete.inputs import CompleteInputs

PATH = Path(__file__).resolve().parents[1] / "content" / "audience.yaml"
NOT_READ = "not_read"  # Section.qtype of the kind answer about a matter that is not read at this age (aside)
CARD_TEXTS = ("what", "why", "daily", "reduces", "improves", "closing")
# words a clause must have to stand on its own when its neighbour is left out: what any printed sentence has
MIN_CLAUSE = 6
_LETTER = r"[\w\u0900-\u0963\u0966-\u097F]"
_SENTENCE = re.compile(r"(?<=[.।!?])(?<![0-9०-९][.।])\s+")  # not after the number that opens a list line
# a sentence, the chart reason at its end in brackets, its stop
_PARTS = re.compile(r"^(?P<body>.*?)(?P<reason>\s*\((?:[^()]|\([^()]*\))*\))?(?P<stop>[.।!?]?)$", re.S)
# a clause that opens with a word pointing back
_BACKWARD = re.compile(
    r"(?:(?:it|its|they|their|this|that|these|them|तो|ती|ते|हा|ही|हे|वह|वे|यह|ये|त्या|उस|उन|इस)(?![\w\u0900-\u097f])|"
    r"(?:त्याच|त्यांच|त्यामु|त्यान|त्यात|उसक|उनक|उसस|उसमे|उसने|इसक|इसस))",
    re.I,
)
# the chart reason in brackets names houses ("house of wealth"): that speaks of the chart, not of money
_NAMING = frozenset({"grown", "finance"})
# a health warning is for every reader: who should not fast without a doctor's advice
_SAFETY = re.compile("गर्भवती महिल|pregnant women")
# what a reading of the chart may still say of a reader who could marry or have children later
_AHEAD = frozenset({"spouse", "children", "marriage"})


@cache
def content() -> dict:
    return yaml.safe_load(PATH.read_text(encoding="utf-8"))


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


@cache
def _patterns(lang: str) -> dict[str, re.Pattern]:
    out = {}
    for tag, words in content()["tags"].items():
        if lang == "en":
            out[tag] = re.compile(rf"\b(?:{'|'.join(words['en'])})(?!\w)", re.I)
            continue
        parts = [w.replace(">", f"(?!{_LETTER})").replace("<", f"(?<!{_LETTER})") for w in words[lang]]
        out[tag] = re.compile(_nfc("|".join(parts)))
    return out


@lru_cache(maxsize=65536)
def tags(text: str, lang: str) -> frozenset[str]:
    """What the text presumes or speaks of."""
    text = _nfc(text)
    return frozenset(tag for tag, pattern in _patterns(lang).items() if pattern.search(text))


def life_of(profile: dict) -> CompleteInputs | None:
    """What a stored profile (ProfileData as a dict) tells of the person's life."""
    return CompleteInputs(**profile["complete"]) if profile.get("complete") else None


def reader_of_profile(profile: dict, as_of: date) -> Audience:
    born = date.fromisoformat(str(profile["birth"]["birth_date"]))
    return reader_of(born, as_of, life_of(profile), (profile.get("karma") or {}).get("activity") or "other")


def note(key: str, lang: str) -> str:
    return content()["notes"][key][lang]


def aside(reader: Audience, matter: str, lang: str, number: int = 0, name: str = "") -> str:
    """The kind answer to a question about a matter that is not read at the reader's age; "" when it is read."""
    key = "later" if reader.too_young_for(matter) else "not_dated" if reader.past_age_for(matter) else ""
    if not key:
        return ""
    choices = content()["notes"][key]
    text = choices[number % len(choices)][lang]
    return text.format(name=name) if name else re.sub(r"^\{name\}, (.)", lambda m: m[1].upper(), text)


def asked_about(reader: Audience, matter: str) -> frozenset[str]:
    """The tags a reader's own question brings into its answer."""
    if reader.minor:
        return frozenset()
    if matter == "marriage":
        return frozenset({"marriage"} if reader.past_age_for(matter) else {"marriage", "spouse"})
    if matter == "children":
        return frozenset({"children"})
    return frozenset({"job"} if matter in ("career", "career_direction", "job_change", "compare") else ())


def stands_in(what: str, lang: str) -> bool:
    """`what`: of a card. Whether it is the general sentence given in place of a point that does not suit the reader."""
    return what in {x["what"][lang] for x in content()["card"].values()}


class Filter:
    """One report's filter: it remembers the advice it has given, so that nothing is said twice."""

    def __init__(self, reader: Audience, lang: str) -> None:
        self.reader, self.lang = reader, lang
        groups = [("minor", reader.minor), ("not_married", not reader.minor and not reader.married),
                  ("past_marrying", not reader.minor and not reader.married and not reader.may_marry),
                  ("no_children", not reader.minor and not reader.has_children), ("elder", reader.elder),
                  ("no_job", not reader.minor and not reader.at_work)]  # fmt: skip
        self._terms = [t[lang] for name, on in groups if on for t in content()["terms"][name]]
        if lang == "hi":  # the same names before a postposition
            self._terms += [pair for old, new in self._terms if (pair := (oblique_hi(old), oblique_hi(new)))[0] != old]
        self.changed: list[tuple[str, str]] = []  # (as written, as this reader gets it), for Trace.follow
        stages = (reader.stage, "young") if reader.minor else (reader.stage,)
        self.pool = [t[lang] for stage in stages for t in content()["advice"][stage]]
        self.given: list[str] = []
        self.steps: dict[tuple, str] = {}  # the advice put into a card, the same wherever the card stands
        self.stood = False
        self.quiet_said = False  # quiet_period was said in this section

    # -- sentences -----------------------------------------------------------------------------------------------
    def terms(self, text: str) -> str:
        """Names of matters in the reader's words."""
        for old, new in self._terms:
            if old in text:
                text = text.replace(old, new)
            elif self.lang == "en" and (capital := old[:1].upper() + old[1:]) in text:
                text = text.replace(capital, new[:1].upper() + new[1:])
        return text

    def unfit(self, text: str, exempt=frozenset(), reading: bool = False) -> frozenset[str]:
        """The kinds of content in the text that its reader should not get. `exempt`: what the reader asked about.
        `reading`: a statement read from the chart, not advice; for an adult who may still marry it can speak of a
        partner or children to come."""
        ruled_out = self.reader.unfit - frozenset(exempt)
        if reading and not self.reader.minor and (self.reader.may_marry or self.reader.married):
            ruled_out -= _AHEAD
        return ruled_out & tags(text, self.lang) if ruled_out and not _SAFETY.search(text) else frozenset()

    def fits(self, text: str, exempt=frozenset(), reading: bool = False) -> bool:
        return not self.unfit(self.terms(text), exempt, reading)

    def _clauses(self, sentence: str, exempt, reading) -> str:
        """The parts of a sentence divided by semicolons that suit the reader, with its bracketed reason."""
        found = _PARTS.match(sentence)
        body, reason, stop = found["body"], found["reason"] or "", found["stop"]
        if self.unfit(reason, frozenset(exempt) | _NAMING, True):
            return ""
        if reason and not self.unfit(body, exempt, reading):
            return sentence
        parts = body.split("; ")
        kept = [p for p in parts if not self.unfit(p, exempt, reading)]
        if len(parts) == 1 or not kept or sum(len(p.split()) for p in kept) < MIN_CLAUSE:
            return ""
        if kept[0] != parts[0] and _BACKWARD.match(kept[0]):  # "it" would point at what was left out
            return ""
        text = "; ".join(kept)
        return f"{text[:1].upper() + text[1:]}{reason}{stop}"

    def clean(self, text: str, exempt=frozenset(), reading: bool = False) -> str:
        """The text without what does not suit the reader; "" when nothing is left."""
        written, text = text, self.terms(text)
        if self.unfit(text, exempt, reading):
            kept = [s if not self.unfit(s, exempt, reading) else self._clauses(s, exempt, reading)
                    for s in _SENTENCE.split(text)]  # fmt: skip
            text = " ".join(s for s in kept if s)
        if text and text != written:
            self.changed.append((written, text))
        return text

    def advice(self, said=()) -> str:
        """The next piece of advice of the reader's stage that this report has not given."""
        fresh = [a for a in self.pool if a not in self.given and a not in said]
        fresh = [a for a in fresh if a not in self.steps.values()] or fresh
        chosen = fresh[0] if fresh else self.pool[len(self.given) % len(self.pool)]
        self.given.append(chosen)
        return chosen

    def quiet_period(self) -> str:
        """What is said of a dasha period or a list whose every reading was about something else in life."""
        key = "period_later" if self.reader.minor else "period_quiet"
        again, self.quiet_said = self.quiet_said, True
        return note(f"{key}_again" if again else key, self.lang)

    def text(self, text: str, exempt=frozenset(), reading: bool = False) -> str:
        """`clean`, and the stage's advice where nothing is left."""
        return self.clean(text, exempt, reading) or (self.advice() if text else text)

    # -- guidance cards ------------------------------------------------------------------------------------------
    def card(self, card: dict, exempt=frozenset()) -> dict:
        """A factor card (backend/karma/contract.py) for the reader: the same factor, with the fields that do not
        suit them said another way. Its actions stay as many as the contract asks."""
        instead = content()["card"]["young" if self.reader.minor else "adult"]
        out = dict(card)
        for key in CARD_TEXTS:
            if card.get(key):
                out[key] = self.clean(card[key], exempt, key in ("what", "why")) or instead[key][self.lang]
        # one who asks when they will get a job has no seniors yet to report to
        advised = frozenset(exempt) - (frozenset() if self.reader.at_work else {"job"})
        steps = [self.clean(a, advised) for a in card.get("actions") or []]
        kept = [a for a in steps if a]
        least = min(len(steps), 1 if card.get("compact") else 2)
        turn = sum(map(ord, str(card.get("factor_id", ""))))  # the same card reads the same wherever it stands
        turned = [self.pool[(turn + i) % len(self.pool)] for i in range(len(self.pool))]
        turned.sort(key=self.given.__contains__)
        while len(kept) < least:
            slot = (card.get("factor_id"), len(kept))
            if self.steps.get(slot) in (None, *kept):
                self.steps[slot] = next(s for s in turned if s not in kept)
            kept.append(self.steps[slot])
        out["actions"] = kept
        if (practice := card.get("practice")) and isinstance(practice, dict):
            out["practice"] = practice if all(self.fits(v) for v in practice.values() if isinstance(v, str)) else None
        return out

    def again(self, what: str) -> bool:
        """Whether a card whose point does not suit the reader says only what such a card has said before."""
        if not stands_in(what, self.lang):
            return False
        met, self.stood = self.stood, True
        return met

    # -- tables and the plain-data part of the standard report ---------------------------------------------------
    def cell(self, text: str, exempt=frozenset()) -> str:
        """A table cell: the entries of its list that suit the reader; a cell with none left holds a dash."""
        text = self.terms(text)
        if not self.unfit(text, exempt, True):
            return text
        if len(text.split()) > 12:  # a sentence rather than a list of names
            return self.clean(text, exempt, True) or "-"
        kept = [p for p in re.split(r"[;,] ", text) if not self.unfit(p, exempt, True)]
        return ", ".join(kept) or "-"

    def block(self, block: dict) -> dict | None:
        """One block of part1.partb (backend/narrator/partb_section.py), or None when it is not for this reader."""
        if block["place"] == "career" and not self.reader.works:
            return None
        block["title"] = self.terms(block["title"])
        had = bool(block["lines"] or block["groups"])
        block["lines"] = [x for x in (self.clean(line, reading=True) for line in block["lines"]) if x]
        groups = []
        for group in block["groups"]:
            lines = [x for x in (self.clean(line, reading=True) for line in group["lines"]) if x]
            cards = [self.card(c) for c in group.get("cards") or []]
            if self.fits(group["heading"], reading=True) and (lines or cards):
                groups.append({**group, "heading": self.terms(group["heading"]), "lines": lines, "cards": cards})
        block["groups"] = groups
        for table in block["tables"]:
            table["caption"] = self.terms(table["caption"])
            table["rows"] = [[self.cell(x) if isinstance(x, str) else x for x in row] for row in table["rows"]]
            keep = [i for i, row in enumerate(table["rows"]) if row[0] != "-"]
            table["marked"] = [keep.index(i) for i in table["marked"] if i in keep]
            table["rows"] = [table["rows"][i] for i in keep]
        block["tables"] = [t for t in block["tables"] if t["rows"]]
        block["cards"] = [self.card(c) for c in block.get("cards") or []]
        if had and not (block["lines"] or block["groups"] or block["tables"]):
            block["lines"] = [self.advice()]
        return block

