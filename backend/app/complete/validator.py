"""Checks a finished complete patrika (change order 18, C4): the detailed checks over its own section list, then the
language, card, order, date and privacy rules. An empty list means it may be sold. The page count (C4.6) needs a
rendered PDF, so it is checked apart: page_problems (the builder fits it; CI checks the answer-key charts)."""

import io
import math
import re
from collections.abc import Callable, Iterator
from datetime import date

from pypdf import PdfReader

from backend import i18n
from backend.app.detailed import cards
from backend.app.detailed.contract import Rule
from backend.app.detailed.validator import _blocks, _strings, without_own
from backend.app.detailed.validator import validate as validate_blocks
from backend.karma import textcheck
from engine.complete.config import load

from . import phrases
from .questions import PRIVATE_WORDS, outside_marriage

SECTION_IDS = tuple(s["id"] for s in load()["sections"])
OPTIONAL = ("lalkitab",)
CHAPTERS = ("career", "income", "family", "wealth")
_LATIN = str.maketrans("०१२३४५६७८९", "0123456789")
# K3: the personality chapter comes before every verdict on an area of life (the at-a-glance table of C2 excepted)
VERDICT_SECTIONS = ("career", "income", "family", "wealth", "health", "houses", "planets", "questions", "timeline")
_DIGIT = "[0-9०-९]"
# no promise of an outcome, no advice on entry papers of a country, no sum of money
_DEV = "\u0900-\u0963\u0966-\u097f"  # Devanagari without the dandas, which end a sentence
_SURE_MR = r"(नक्की|निश्चितच|निश्चितपणे|हमखास|खात्रीने)(च)?"
_SURE_HI = "(अवश्य|\u091c\u093c?रूर|\u095bरूर|निश्चित रूप से|निश्चय ही|पक्का)"
_OUTCOME = r"(यश|सफलता|नोकरी|नौकरी|विवाह|लग्न|शादी|लाभ|फायदा|प्रगती|तरक्की|पदोन्नती|पदोन्नति|प्रमोशन)"
_GUARANTEE = re.compile(
    r"\b(will (definitely|surely|certainly)|(definitely|certainly|surely) will)\b|(?<!no )(?<!not )\bguarantee[sd]?\b|"
    r"\bassured\b|\b(success|job|marriage|promotion|profit) is (sure|certain)\b|"
    rf"{_SURE_MR}\s+([{_DEV}]+\s+){{0,3}}?[{_DEV}]+(ईल|एल|ेल|तील|शील|णार)(?![{_DEV}])|"
    rf"{_SURE_HI}\s+([{_DEV}]+\s+){{0,3}}?(होगा|होगी|होंगे|होंगी|[{_DEV}]*(ेगा|ेगी|एँगे|एंगे|ओगे|ओगी))(?![{_DEV}])|"
    rf"{_OUTCOME}\s+(निश्चित|नक्की|पक्की|पक्का|पक्के|अटळ|तय)\s+(आहे|है|हैं)(?![{_DEV}])",
    re.I,
)
_VISA = re.compile(
    r"\b(visa|immigration|green card|work permit|residence permit|citizenship|H-?1B)\b|"
    r"\b(permanent residen(cy|ce)|PR) (application|petition|file)\b|"
    r"व्हिसा|व्हीसा|वीज़ा|वीजा|इमिग्रेशन|नागरिकत्व|नागरिकता|पी\.?आर\.?\s+(अर्ज|आवेदन|फाइल|फाईल)",
    re.I,
)
_NUMBER_WORD = (
    r"(एक|दोन|तीन|चार|पाच|सहा|सात|आठ|नऊ|दहा|वीस|पन्नास|शंभर|दो|पांच|पाँच|छह|नौ|दस|बीस|पचास|सौ|हजार|हज़ार|"
    r"one|two|three|four|five|six|seven|eight|nine|ten|twenty|fifty|hundred|thousand)"
)
_MONEY = re.compile(
    rf"(₹|€|£|\bRs\.?|\b(INR|USD|EUR|GBP)\b|\$)\s*{_DIGIT}|{_DIGIT}[0-9०-९,.]*\s*"
    rf"(रुपय\S*|रुपया\S*|रु\.|रु(?![{_DEV}])|/-|rupees?\b|lakhs?\b|crores?\b|Cr\b|लाख|कोटी|करोड़|dollars?\b|"
    r"euros?\b|pounds?\b)|"
    rf"(?<![{_DEV}a-z]){_NUMBER_WORD}\s+(lakhs?\b|crores?\b|million\b|लाख|कोटी|करोड़|(हजार |हज़ार )?रुप)|"
    r"(लाख|कोटी|करोड़|हजार|हज़ार)\s+रुप",
    re.I,
)
_ENGLISH_MONTHS = ("January|February|March|April|May|June|July|August|September|October|November|December|"
                   "Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept|Sep|Oct|Nov|Dec")
_GEMS = re.compile(r"\b(buy|purchase|order now|for sale)\b|खरेदी करा|खरीदें", re.I)


def _day(text: str) -> date:
    d, m, y = str(text).translate(_LATIN).split("-")
    return date(int(y), int(m), int(d))


def _texts(section: dict) -> Iterator[str]:
    yield from _strings({k: section[k] for k in ("title", "intro", "blocks")})


def _wording(document: dict, private: tuple[str, ...]) -> list[str]:
    """Promises, entry-paper advice and sums of money. The person's own words are not scanned."""
    out = []
    for section in document["sections"]:
        for text in _texts(section):
            text = without_own(text, private)
            for name, pattern in (("guarantee", _GUARANTEE), ("visa advice", _VISA), ("money amount", _MONEY)):
                if found := pattern.search(text):
                    out.append(f"{section['id']}: {name}: {found.group()}")
    return list(dict.fromkeys(out))


def _repeats(document: dict) -> list[str]:
    """Nothing is printed twice over: a heading or a dated table within a section, the card pointer in the report."""
    lang, out = document["lang"], []
    head = phrases.say("common", "label_col_from", lang)
    tables: dict = {}
    for section in document["sections"]:
        headings: set = set()
        for block in _blocks(section["blocks"]):
            if block["type"] == "heading" and section["id"] in CHAPTERS:
                if block["text"] in headings:
                    out.append(f"{section['id']}: heading printed twice: {block['text']}")
                headings.add(block["text"])
            if block["type"] == "table" and head in block["head"] and len(block["head"]) > 4:
                key = str([r[:3] for r in block["rows"]])
                first = tables.setdefault(key, f"{section['id']}: {block['caption']}")
                if first != f"{section['id']}: {block['caption']}":
                    out.append(f"{section['id']}: the same dated table twice: {first}")
            if block["type"] == "factor" and block["compact"] and block["closing"]:
                out.append(f"{section['id']}: repeated card with a pointer sentence: {block['factor_id']}")
    return out


def _factor_cards(document: dict, computed: dict) -> list[str]:
    """K2: each weak factor a chapter found is carded in that chapter's section."""
    lang, out = document["lang"], []
    by_id = {s["id"]: s for s in document["sections"]}
    for cid, chapter in computed["chapters"].items():
        printed = {b["factor_id"] for b in _blocks(by_id.get(cid, {"blocks": []})["blocks"]) if b["type"] == "factor"}
        found = list(chapter["factors"]) + chapter["data"].get("trading", {}).get("weak_factors", [])
        for f in found:
            card = cards.factor([f["condition_id"], *f["rule_ids"]], lang)
            if card and card.factor_id not in printed:
                out.append(f"{cid}: factor card missing: {card.factor_id}")
    return list(dict.fromkeys(out))


def _glance(document: dict) -> list[str]:
    """A key date lies ahead of the report's own date."""
    as_of = date.fromisoformat(document["as_of"])
    out = []
    for section in document["sections"]:
        if section["id"] != "glance":
            continue
        for block in _blocks(section["blocks"]):
            for row in block["rows"] if block["type"] == "table" else []:
                for d, m, y in re.findall(r"(\d{2})-(\d{2})-(\d{4})", str(row[2]).translate(_LATIN)):
                    if date(int(y), int(m), int(d)) <= as_of:
                        out.append(f"glance: key date is not ahead: {row[0]}")
    return out


def _marks(document: dict) -> list[str]:
    """One window has one mark, wherever it is printed."""
    lang = document["lang"]
    head = {k: phrases.say("common", f"label_col_{k}", lang) for k in ("from", "to", "matter", "mark")}
    subjects = {
        phrases.label("subject", k.removeprefix("label_subject_"), lang)
        for k in phrases.phrases("common") if k.startswith("label_subject_")
    }  # fmt: skip
    seen: dict = {}
    out = []
    for section in document["sections"]:
        for block in _blocks(section["blocks"]):
            if block["type"] != "table" or not {head["from"], head["to"], head["mark"]} <= set(block["head"]):
                continue
            at = {k: block["head"].index(v) for k, v in head.items() if v in block["head"]}
            for row in block["rows"]:
                subject = row[at["matter"]] if "matter" in at else block["caption"]
                if subject not in subjects:
                    continue
                key = (subject, row[at["from"]], row[at["to"]])
                mark = row[at["mark"]]["v"]
                if seen.setdefault(key, mark) != mark:
                    out.append(f"{section['id']}: one window marked two ways: {subject} {row[at['from']]}")
    return out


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
            text = without_own(text, private)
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


def _dates(document: dict, private: tuple[str, ...] = ()) -> list[str]:
    """C4.5: a dated row has DD-MM-YYYY and its dasha period, or says that it rests on a transit; it does not end
    before it starts; phases follow each other in time; no other way of writing a date is used, save in the person's
    own words ("Will I get the job by March 2027?")."""
    lang, out = document["lang"], []
    date_form = re.compile(rf"{_DIGIT}{{2}}-{_DIGIT}{{2}}-{_DIGIT}{{4}}")
    head = {k: phrases.say("common", f"label_col_{k}", lang) for k in ("from", "to", "period", "source")}
    transit = phrases.say("common", "label_source_transit", lang)
    months = "|".join(i18n.name("months", m, lang) for m in range(1, 13))
    spelled = re.compile(rf"(?<!{_DIGIT})({_DIGIT}{{1,2}} )?({months}),? {_DIGIT}{{4}}(?!{_DIGIT})")
    english = re.compile(rf"\b({_ENGLISH_MONTHS})\.? ({_DIGIT}{{1,2}}(st|nd|rd|th)?,? )?{_DIGIT}{{4}}(?!{_DIGIT})")
    # year first, dots or slashes, a day or month of one digit, a month and year alone
    other = re.compile(
        rf"(?<!{_DIGIT})({_DIGIT}{{4}}-{_DIGIT}{{2}}-{_DIGIT}{{2}}|{_DIGIT}{{1,2}}[/.]{_DIGIT}{{1,2}}[/.]{_DIGIT}{{2,4}})|"
        rf"(?<![0-9०-९-])(({_DIGIT}-{_DIGIT}{{1,2}}|{_DIGIT}{{2}}-{_DIGIT})-{_DIGIT}{{4}}|{_DIGIT}{{1,2}}-{_DIGIT}{{4}})"
        rf"(?![0-9०-९-])"
    )
    for section in document["sections"]:
        where = section["id"]
        texts = [without_own(t, private) for t in _texts(section)]
        for pattern in (spelled, english, other):
            out += [f"{where}: date not in DD-MM-YYYY: {m.group()}" for t in texts
                    if (m := pattern.search(t))]  # fmt: skip
        for block in _blocks(section["blocks"]):
            if block["type"] != "table" or head["from"] not in block["head"] or head["to"] not in block["head"]:
                continue
            start, end = block["head"].index(head["from"]), block["head"].index(head["to"])
            period = block["head"].index(head["period"]) if head["period"] in block["head"] else None
            source = block["head"].index(head["source"]) if head["source"] in block["head"] else None
            last = None
            for row in block["rows"]:
                if not (date_form.fullmatch(str(row[start])) and date_form.fullmatch(str(row[end]))):
                    out.append(f"{where}: row without its dates: {row}")
                    continue
                lo, hi = (_day(row[start]), _day(row[end]))
                if hi < lo:
                    out.append(f"{where}: row ends before it starts: {row}")
                if block.get("id") == "phases":
                    if last and lo < last:
                        out.append(f"{where}: phase goes back in time: {row}")
                    last = hi
                elif period is not None and row[period] in ("", "-") and (source is None or row[source] != transit):
                    out.append(f"{where}: dated row without a period or transit: {row}")
    return out


def _private(document: dict, private: tuple[str, ...] = ()) -> list[str]:
    """C3.3 and C6.3: relationships outside the marriage appear only in the person's own question."""
    out = []
    for section in document["sections"]:
        if section["id"] == "questions":
            continue
        for text in _texts(section):
            text = without_own(text, private)
            if outside_marriage(text):
                found = PRIVATE_WORDS.search(text)
                out.append(f"{section['id']}: private subject: {found.group() if found else text[:60]}")
        out += [f"{section['id']}: private block" for b in _blocks(section["blocks"]) if b.get("id") == "private"]
    return out


def section_pages(pdf: bytes) -> dict[str, int]:
    """Pages of each top-level section: every one starts on a new page and is a target of the contents list."""
    reader = PdfReader(io.BytesIO(pdf))
    starts = sorted((reader.get_destination_page_number(v), k.lstrip("/").removeprefix("sec-"))
                    for k, v in reader.named_destinations.items() if k.lstrip("/").startswith("sec-"))  # fmt: skip
    ends = [p for p, _ in starts[1:]] + [len(reader.pages)]
    return {sid: end - start for (start, sid), end in zip(starts, ends, strict=True)}


def section_page_problems(found: dict[str, int], timed: bool = True) -> list[str]:
    """C2: each section within its budget of config/report_complete.yaml, give or take the tolerance. `min` and
    `max` of a section, where given, replace that side (what the content cannot meet is logged in
    docs/OPEN_QUESTIONS.md). Without a birth time house sections are short, so only too long counts."""
    share = load()["section_tolerance"]
    out = []
    for spec in load()["sections"]:
        if (count := found.get(spec["id"])) is None:
            continue
        slack = max(1, math.ceil(spec["pages"] * share))
        low = spec.get("min", spec["pages"] - slack) if timed else 1
        high = spec.get("max", spec["pages"] + slack)
        if not low <= count <= high:
            out.append(f"{spec['id']}: {count} pages, budget {spec['pages']} ({low}-{high})")
    return out


def page_problems(pages: int, timed: bool = True, sections: dict[str, int] | None = None) -> list[str]:
    """C4.6: the rendered page count, and with `sections` (section_pages) each section's budget."""
    low = load()["pages"]["min"] if timed else load()["min_pages_unknown_time"]
    high = load()["pages"]["max"]
    out = [] if low <= pages <= high else [f"{pages} pages, outside {low}-{high}"]
    return out + (section_page_problems(sections, timed) if sections else [])


def validate(document: dict, private: tuple[str, ...] = (), resolves: Callable[[str], bool] | None = None,
             computed: dict | None = None) -> list[str]:  # fmt: skip
    """`private` holds the person's own words (name, place, questions, form answers), which are not scanned for
    wording. `computed` (compute_complete) adds the check that every weak factor of a chapter has its card."""
    out = validate_blocks(document, private, resolves, section_ids=SECTION_IDS, optional=OPTIONAL)
    out += _cards(document) + _language(document, private) + _order(document) + _sensitivity(document)
    out += _wording(document, private) + _repeats(document) + _glance(document) + _marks(document)
    if computed:
        out += _factor_cards(document, computed)
    return out + _remedies(document) + _dates(document, private) + _private(document, private)
