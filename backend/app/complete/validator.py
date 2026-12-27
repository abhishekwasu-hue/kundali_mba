"""Checks a finished complete patrika (change order 18, C4): the detailed checks over its own section list, then the
language, card, order, date and privacy rules. An empty list means it may be sold. The page count (C4.6) needs a
rendered PDF, so it is checked apart: page_problems (the builder fits it; CI checks the answer-key charts)."""

import re
from collections.abc import Callable, Iterator

from backend import i18n
from backend.app.detailed import cards
from backend.app.detailed.contract import Rule
from backend.app.detailed.validator import _blocks, _strings
from backend.app.detailed.validator import validate as validate_blocks
from backend.karma import textcheck
from engine.complete.config import load

from . import phrases

SECTION_IDS = tuple(s["id"] for s in load()["sections"])
OPTIONAL = ("lalkitab",)
# K3: the personality chapter comes before every verdict on an area of life (the at-a-glance table of C2 excepted)
VERDICT_SECTIONS = ("career", "income", "family", "wealth", "health", "houses", "planets", "questions", "timeline")
# C3.3: relationships outside the marriage are spoken of in the person's own question (C3.5) and nowhere else
PRIVATE_WORDS = re.compile(
    r"\baffairs? (outside|with another)|\b(extra[- ]?marital|adulter\w*|illicit|paramour|infidelity)\b|"
    r"विवाहबाह्य|विवाहेतर|व्यभिचार|परस्त्री|परपुरुष|अनैतिक संबंध|नाजायज",
    re.I,
)
_GEMS = re.compile(r"\b(buy|purchase|order now|for sale)\b|खरेदी करा|खरीदें", re.I)


def _texts(section: dict) -> Iterator[str]:
    yield from _strings({k: section[k] for k in ("title", "intro", "blocks")})


def _cards(document: dict) -> list[str]:
    """K2: every weakening rule with a guidance entry is printed as its card; every card passes the text rules."""
    lang, out = document["lang"], []
    for section in document["sections"]:
        for block in _blocks(section["blocks"]):
            if block["type"] == "rule":
                rule = Rule.model_validate(block)
                if cards._is_weakening(rule) and cards.factor(rule.rule_ids, lang) is not None:
                    out.append(f"{section['id']}: weakening rule without its card: {rule.rule_ids[0]}")
            elif block["type"] == "factor" and not (block["what"] and block["actions"]):
                out.append(f"{section['id']}: card without guidance: {block['factor_id']}")
    return out


def _language(document: dict, private: tuple[str, ...]) -> list[str]:
    """K1 and K2.4: full sentences in the chapters' notes and intros; no word that fixes a scale of money."""
    lang, out = document["lang"], []
    for section in document["sections"]:
        where = section["id"]
        found = set()
        for text in _texts(section):
            for mine in filter(None, private):
                text = text.replace(mine, " ")
            found |= set(textcheck.scale_words(text, lang))
        out += [f"{where}: scale word: {p}" for p in sorted(found)]
        out += [f"{where}: intro is not a full sentence: {t}" for t in section["intro"]
                if textcheck.too_short(t, lang) == "short"]  # fmt: skip
    return out


def _order(document: dict) -> list[str]:
    ids = [s["id"] for s in document["sections"]]
    if "nature" not in ids:
        return ["personality chapter missing"]
    at = ids.index("nature")
    return [f"{i}: comes before the personality chapter" for i in ids[:at] if i in VERDICT_SECTIONS]


def _sensitivity(document: dict) -> list[str]:
    """C4.3: the note on divisional charts near a boundary is said once."""
    lang = document["lang"]
    leads = {phrases.phrases("common")[k][lang].split("{")[0].strip() for k in ("sensitivity_low", "sensitivity_ok")}
    said = sum(any(lead and t.startswith(lead) for lead in leads) for s in document["sections"] for t in _strings(s))
    return [] if said <= 1 else [f"birth-time sensitivity said {said} times"]


def _remedies(document: dict) -> list[str]:
    """C4.4: a practice names its source; nothing is offered for sale."""
    out = []
    for section in document["sections"]:
        for block in _blocks(section["blocks"]):
            if block["type"] == "factor" and (practice := block.get("practice")) and not practice.get("source"):
                out.append(f"{section['id']}: practice without a source: {block['factor_id']}")
        if section["id"] == "remedies":
            out += [f"remedies: sale wording: {m.group()}" for t in _texts(section) if (m := _GEMS.search(t))]
    return out


def _dates(document: dict) -> list[str]:
    """C4.5: a dated row has DD-MM-YYYY and its dasha period, or says that it rests on a transit."""
    lang, out = document["lang"], []
    date = re.compile(r"[0-9०-९]{2}-[0-9०-९]{2}-[0-9०-९]{4}")
    head = {k: phrases.say("common", f"label_col_{k}", lang) for k in ("from", "to", "period", "source")}
    transit = phrases.say("common", "label_source_transit", lang)
    months = "|".join(i18n.name("months", m, lang) for m in range(1, 13))
    spelled = re.compile(rf"(?<![0-9०-९])[0-9०-९]{{1,2}} ({months}) [0-9०-९]{{4}}")
    for section in document["sections"]:
        where = section["id"]
        out += [f"{where}: date not in DD-MM-YYYY: {m.group()}" for t in _texts(section) if (m := spelled.search(t))]
        for block in _blocks(section["blocks"]):
            if block["type"] != "table" or head["from"] not in block["head"] or head["to"] not in block["head"]:
                continue
            start, end = block["head"].index(head["from"]), block["head"].index(head["to"])
            period = block["head"].index(head["period"]) if head["period"] in block["head"] else None
            source = block["head"].index(head["source"]) if head["source"] in block["head"] else None
            for row in block["rows"]:
                if not (date.fullmatch(str(row[start])) and date.fullmatch(str(row[end]))):
                    out.append(f"{where}: row without its dates: {row}")
                if period is not None and row[period] in ("", "-") and (source is None or row[source] != transit):
                    out.append(f"{where}: dated row without a period or transit: {row}")
    return out


def _private(document: dict) -> list[str]:
    """C3.3 and C6.3: relationships outside the marriage appear only in the person's own question."""
    out = []
    for section in document["sections"]:
        if section["id"] == "questions":
            continue
        out += [f"{section['id']}: private subject: {m.group()}" for t in _texts(section)
                if (m := PRIVATE_WORDS.search(t))]  # fmt: skip
        out += [f"{section['id']}: private block" for b in _blocks(section["blocks"]) if b.get("id") == "private"]
    return out


def page_problems(pages: int, timed: bool = True) -> list[str]:
    """C4.6: the rendered page count."""
    low = load()["pages"]["min"] if timed else load()["min_pages_unknown_time"]
    high = load()["pages"]["max"]
    return [] if low <= pages <= high else [f"{pages} pages, outside {low}-{high}"]


def validate(document: dict, private: tuple[str, ...] = (), resolves: Callable[[str], bool] | None = None) -> list[str]:
    """`private` holds the person's own words (name, place, questions), which are not scanned for wording."""
    out = validate_blocks(document, private, resolves, section_ids=SECTION_IDS, optional=OPTIONAL)
    out += _cards(document) + _language(document, private) + _order(document) + _sensitivity(document)
    return out + _remedies(document) + _dates(document) + _private(document)
