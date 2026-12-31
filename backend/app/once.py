"""Said once: a report prints each explanatory sentence at its first mention, and only what is new after that
(docs/KUNDLI_RULES.md section 14).

`once(document)` is the one pass over a detailed or complete patrika, in print order:

- a card, rule, note or closing line keeps the sentences the reader has not met yet; the first card of a guidance entry
  is the full one, a later card (`compact`) keeps what differs: the rule read there, its own step, a new chart fact;
- a layer that the first card leaves out because another point has already said it is named in the card's `said`;
- sources are numbers, "[12]", with one list at the end of the report;
- a heading or a claim that keeps nothing names the sections that explain it (block "see").

It runs on what a reader is given, not on what is stored: the order keeps the whole document, so that a copy without the
private sections still has every first mention in it, and an older stored report becomes shorter too.

`once_report(part1, sections, lang)` does the same for the standard, paid and career reports.
`problems(whole, short)` checks that nothing distinct was lost."""

import copy
import re
from collections.abc import Iterator

from backend import i18n
from backend.app.detailed import rules

MIN = 25  # characters: a shorter sentence is a label, and labels repeat
LAYERS = ("why", "daily", "reduces", "actions", "practice", "improves", "closing")
# In these sections a sentence may be said a second time: the answer to a person's own question has its reasons with it.
SECOND = ("questions",)
_SPLIT = re.compile(r"(?<=[।?!])\s+|(?<=[^\s.\d]{3}\.)\s+(?=[^\s\d])|(?<=\)\.)\s+|\n")
_NUMBER = re.compile(r"^([0-9०-९]+)\.\s+")
_REF = re.compile(r"\[[0-9०-९]+\]")


def sentences(text: str) -> list[str]:
    return [s.strip() for s in _SPLIT.split(text or "") if s.strip()]


def _key(sentence: str) -> str:
    return _NUMBER.sub("", sentence).strip().rstrip(".।").casefold()


def _pointers() -> set[str]:
    """The stock "it is explained elsewhere" sentences: with a full first mention they say nothing."""
    from backend.karma.chapter import _file  # that package imports this one

    return {_key(x) for lang in ("mr", "hi", "en") for x in (
        i18n.t("karmaCardPointer", lang), _file("phrases")["f.weak"][lang])}  # fmt: skip


class _Reader:
    """What the reader has met so far: sentence -> the section it stands in, and how often it was printed."""

    def __init__(self, lang: str) -> None:
        self.lang = lang
        self.section = ""
        self.most = 1
        self.where: dict[str, str] = {}
        self.count: dict[str, int] = {}
        self.cards: set[str] = set()
        self.full: dict[str, dict] = {}  # the full card of each guidance entry, wherever it stands in the document
        self.sources: dict[str, int] = {}
        self.refs: list[str] = []  # the sections that said what was just left out
        self.short = {_key(e[lang]): e["short"][lang] for e in rules.phrases("once")["short_forms"]}
        self.pointers = _pointers()

    def told(self, sentence: str) -> bool:
        return self.count.get(_key(sentence), 0) >= self.most

    def tell(self, sentence: str) -> None:
        key = _key(sentence)
        self.where.setdefault(key, self.section)
        self.count[key] = self.count.get(key, 0) + 1

    def fresh(self, text: str) -> str:
        """The sentences of a text not met yet. One that states a fact about its own place stays, in its short form."""
        kept, dropped, news = [], False, False
        for s in sentences(text):
            key = _key(s)
            if key in self.pointers:
                dropped = True
            elif len(s) < MIN:
                kept.append(s)
            elif not self.told(s):
                self.tell(s)
                kept.append(s)
                news = True
            elif key in self.short:
                kept.append(self.short[key])
                dropped = news = True
            else:
                dropped = True
                self.refs.append(self.where[key])
        if not dropped:
            return text
        return " ".join(kept) if news else ""

    def source(self, text: str) -> str:
        if not text or _REF.fullmatch(text):
            return text
        return f"[{i18n.num(self.sources.setdefault(text, len(self.sources) + 1), self.lang)}]"


def whole_cards(sections, lang: str) -> None:
    """Before a patrika is stored: a card written short gets the layers of its library entry, so that it can be the
    complete first mention where the full card is missing. Done before the texts are kept to what suits the reader."""
    for section in sections:
        for one in _short_cards(section.blocks):
            if whole := _library(one.model_dump(), lang):
                one.practice = type(one).model_validate(one.model_dump() | {"practice": whole["practice"]}).practice
                one.closing, one.actions = whole["closing"], list(dict.fromkeys(one.actions + whole["actions"]))[:4]


def _short_cards(blocks: list) -> Iterator:
    for block in blocks:
        if block.type == "factor" and block.compact:
            yield block
        for inner in (getattr(block, "blocks", None), getattr(block, "against", None)):
            yield from _short_cards(inner or [])


# -- the blocks of a patrika ---------------------------------------------------------------------------------------


def _library(card: dict, lang: str) -> dict | None:
    """The guidance library's own card for the point of `card`: its layers are fixed text."""
    from backend.karma.contract import MissingGuidance
    from backend.karma.contract import card as make

    try:
        return make(card["rule_ids"], lang).model_dump()
    except MissingGuidance:
        return None


def _card(card: dict, reader: _Reader, before: str = "", cite: bool = True) -> dict | None:
    """`before`: the paragraph directly above the card; what it says is not said again on the card. `cite`: the
    source becomes a number of the source list."""
    source = reader.source if cite else str
    if card.get("compact") and cite and card["factor_id"] not in reader.cards and (
            whole := reader.full.get(card["factor_id"]) or (card if len(card["actions"]) > 1 else None)):  # fmt: skip
        # written short because another section explains it: the first mention is the one that is complete
        card = card | {"compact": False, "practice": whole["practice"], "closing": whole["closing"],
                       "actions": list(dict.fromkeys(card["actions"] + whole["actions"]))[:4]}  # fmt: skip
    first = card["factor_id"] not in reader.cards and not card.get("compact")
    out = {**card, "compact": not first, "said": []}
    above = {_key(s) for s in sentences(before)}
    if not first or {_key(s) for s in sentences(card["what"])} <= above:
        out["what"] = reader.fresh(card["what"])
    else:  # the first full card always says what it is about
        for s in sentences(card["what"]):
            reader.tell(s)
    for name in ("why", "daily", "reduces"):
        out[name] = reader.fresh(card.get(name) or "")
    out["actions"] = [kept for a in card["actions"] if (kept := reader.fresh(a))]
    practice = card.get("practice")
    text = reader.fresh(practice["text"]) if practice else ""
    out["practice"] = {"text": text, "source": source(practice["source"])} if text else None
    out["improves"], out["closing"] = (reader.fresh(card.get(k) or "") for k in ("improves", "closing"))
    if first:
        reader.cards.add(card["factor_id"])
        out["said"] = [k for k in ("what", *LAYERS) if k in (card.get("said") or []) or card.get(k) and not out[k]
                       or k == "actions" and len(out[k]) < len(card[k])]  # fmt: skip
    elif not (out["what"] or out["why"] or out["actions"] or out["practice"]):
        return None  # nothing new about the point
    elif not (out["what"] or out["why"]) and all(reader.count.get(_key(s), 0) < 2 for s in sentences(card["what"])):
        out["what"] = card["what"]  # a new step alone would not say what it is for
        for s in sentences(card["what"]):
            reader.tell(s)
    out["source"] = source(card.get("source") or "")
    return out


def _rule(rule: dict, reader: _Reader) -> dict | None:
    text, detail = reader.fresh(rule["text"]), reader.fresh(rule.get("detail") or "")
    if not text and not detail:
        return None
    if not text:  # a new step for a point already explained
        text, detail = detail, ""
    return rule | {"text": text, "detail": detail or None, "source": reader.source(rule["source"])}


def _sections(reader: _Reader) -> list[str]:
    found = list(dict.fromkeys(reader.refs))
    return [s for s in found if s != reader.section] or found


def _claim(claim: dict, reader: _Reader) -> dict:
    out = dict(claim)
    for side in ("for", "against"):
        out[side] = [kept for r in claim.get(side) or []
                     if (kept := (_card if r["type"] == "factor" else _rule)(r, reader)) is not None]  # fmt: skip
    if (claim.get("for") or claim.get("against")) and not out["for"] + out["against"]:
        out["see"] = _sections(reader)
    out["net"] = reader.fresh(claim.get("net") or "")
    out["notes"] = [kept for t in claim.get("notes") or [] if (kept := reader.fresh(t))]
    return out


def _grid(grid: dict, reader: _Reader) -> dict:
    """The footnote under a marked chart is printed once; the star stays on every chart it belongs to."""
    items = [x | {"mark": reader.fresh(x["mark"]) or "*"} if x.get("mark") else x for x in grid["items"]]
    return grid | {"items": items}


def _renumbered(blocks: list[dict], lang: str) -> list[dict]:
    """A numbered list that lost a line counts on without a gap."""
    out, n = [], 0
    for block in blocks:
        if block["type"] == "note" and _NUMBER.match(block["text"]):
            n += 1
            block = block | {"text": _NUMBER.sub(f"{i18n.num(n, lang)}. ", block["text"], count=1)}
        else:
            n = 0
        out.append(block)
    return out


def _one(block: dict, reader: _Reader, before: str) -> dict | None:
    match block["type"]:
        case "note" if block.get("id") != "typed":  # what the person typed is given back as it was
            text = reader.fresh(block["text"])
            return block | {"text": text} if text else None
        case "rule":
            return _rule(block, reader)
        case "factor":
            return _card(block, reader, before)
        case "claim":
            return _claim(block, reader)
        case "grid":
            return _grid(block, reader)
        case "chart" if block.get("mark"):
            return block | {"mark": reader.fresh(block["mark"]) or "*"}
        case "collapse":
            inner = _blocks(block["blocks"], reader)
            return block | {"blocks": inner} if inner else None
    return block


def _blocks(blocks: list[dict], reader: _Reader) -> list[dict]:
    out: list[dict] = []
    heading, before, refs, gone, kinds = None, "", [], set(), set()

    def close() -> None:
        """A heading whose rules, or whose whole content, were said elsewhere names where."""
        if heading is not None and refs and (not kinds or "rule" in gone and kinds == {"note"}):
            reader.refs = refs
            at = next(i for i, b in enumerate(out) if b is heading) + 1
            out.insert(at, {"type": "see", "id": heading.get("id"), "keep": False, "page_break": False,
                        "dense": heading.get("dense", 0), "sections": _sections(reader)})  # fmt: skip

    for block in blocks:
        if block["type"] == "heading":
            close()
            heading, before, refs, gone, kinds = block, "", [], set(), set()
            out.append(block)
            continue
        reader.refs = []
        kept = _one(block, reader, before)
        if kept is not None:
            out.append(kept)
            kinds.add(block["type"])
        else:
            refs += reader.refs
            gone.add(block["type"])
        before = block["text"] if block["type"] == "note" else before if block["type"] == "factor" else ""
    close()
    return _renumbered(out, reader.lang)


def _without_empty_headings(blocks: list[dict]) -> list[dict]:
    out: list[dict] = []
    for block in reversed(blocks):
        if block["type"] == "heading":
            after = out[-1] if out else None
            if after is None or (after["type"] == "heading" and after["level"] <= block["level"]):
                continue
        out.append(block)
    return out[::-1]


def _source_list(reader: _Reader) -> list[dict]:
    if not reader.sources:
        return []
    title, lang = rules.say("once", "sources", reader.lang), reader.lang
    base = {"id": "sources", "keep": False, "page_break": False}
    items = [[f"[{i18n.num(n, lang)}]", text] for text, n in reader.sources.items()]
    return [base | {"type": "heading", "text": title, "level": 2, "dense": 0},
            base | {"type": "note", "text": rules.say("once", "sources_note", lang), "rule_ids": [], "dense": 0},
            base | {"type": "legend", "items": items, "dense": 1}]


def once(document: dict) -> dict:
    """The document as a reader gets it. Safe to call twice: a document that went through it comes back as it is."""
    if document.get("once"):
        return document
    document = copy.deepcopy(document)
    reader = _Reader(document["lang"])
    for card in cards_of(document["sections"]):
        if not card.get("compact"):
            reader.full.setdefault(card["factor_id"], card)
    sections = []
    for section in document["sections"]:
        reader.section, reader.most = section["id"], 2 if section["id"] in SECOND else 1
        for line in section["intro"]:
            for s in sentences(line):
                reader.tell(s)
        if blocks := _without_empty_headings(_blocks(section["blocks"], reader)):
            sections.append(section | {"blocks": blocks})
    if sections:
        sections[-1]["blocks"] = sections[-1]["blocks"] + _source_list(reader)
    return document | {"sections": sections, "once": True}


# -- the standard report -------------------------------------------------------------------------------------------


def _groups(part1: dict, sections: list) -> Iterator[tuple[list[str], list[dict], list[str]]]:
    """(lines, cards, notes) in the order report.html prints them; the lists are the report's own."""
    def of(*places: str):
        for block in (b for b in (part1.get("partb") or {}).get("blocks", []) if b["place"] in places):
            for group in (block, *block["groups"]):
                yield group["lines"], group.get("cards") or [], group.get("notes") or []

    yield from of("top")
    yield from of("charts")
    yield [], part1.get("planet_cards") or [], []
    for row in [*(part1.get("house_scores") or []), *(part1.get("yogas") or [])]:
        yield [row.get("line") or ""], row.get("cards") or [], []
    for place in ("strength", "dasha", "career"):
        yield from of(place)
    yield [], part1.get("saturn_cards") or [], []
    for section in sections:
        plain = isinstance(section, dict)
        for p in section["paragraphs"] if plain else section.paragraphs:
            get = p.get if plain else lambda key, p=p: getattr(p, key, None)
            yield [get("text") or ""], get("cards") or [], get("notes") or []
    yield from of("end")


def once_report(part1: dict, sections: list, lang: str) -> None:
    """The cards and notes of one report, in place: its paragraphs already say nothing twice (KUNDLI_RULES 13.2).
    Here a card names its source itself, as there are few."""
    from backend.audience import stands_in

    reader, stood = _Reader(lang), False
    for lines, cards, notes in _groups(part1, sections):
        for card in [c for c in cards if stands_in(c["what"], lang)]:  # it has nothing of its own to add
            if stood:
                cards.remove(card)
            stood = True
        for s in (s for line in lines for s in sentences(line)):
            reader.tell(s)
        cards[:] = [kept for c in cards if (kept := _card(c, reader, " ".join(lines), cite=False)) is not None]
        notes[:] = [kept for n in notes if (kept := reader.fresh(n))]
    for block in (part1.get("partb") or {}).get("blocks", []):
        # a heading whose only card had nothing new goes with it
        block["groups"] = [g for g in block["groups"] if any(v for k, v in g.items() if k != "heading")]


def refill(sections: list[dict], composed: list[dict], lang: str, suit=None) -> None:
    """Before `once_report` runs again on changed sections: a card gets back what it left to a paragraph that may be
    gone now. The layers are the guidance library's fixed text; a card that was left out as a whole comes from
    `composed`, the same sections as the rules write them."""
    fresh = {s["id"]: s["paragraphs"] for s in composed}
    for section in sections:
        own = {c["factor_id"] for c in cards_of(section)}
        for k, paragraph in enumerate(fresh.get(section["id"], [])):
            missing = [c for c in paragraph.get("cards") or [] if c["factor_id"] not in own]
            if missing and section["paragraphs"]:
                section["paragraphs"][min(k, len(section["paragraphs"]) - 1)].setdefault("cards", []).extend(missing)
    for one in cards_of(sections):
        if (whole := _library(one, lang)) is None:
            continue
        whole = suit(whole) if suit else whole  # the library is written for every reader
        for name in ("what", *LAYERS):
            if name == "actions":
                one[name] = list(dict.fromkeys([*one[name], *whole[name]]))[:4]
            elif not one.get(name):
                one[name] = whole[name]
        one["said"] = []


# -- the check -----------------------------------------------------------------------------------------------------


def cards_of(node) -> Iterator[dict]:
    if isinstance(node, list):
        for x in node:
            yield from cards_of(x)
    elif isinstance(node, dict):
        if node.get("type") == "factor":
            yield node
        else:
            for v in node.values():
                yield from cards_of(v)


# not running text: ids, the names of things, and tables, whose cells are looked up and not read through
_NAMES = ("id", "type", "rule_ids", "factor_id", "source", "said", "see", "title", "summary", "chart", "label",
          "system")  # fmt: skip
_TABLES = ("heading", "table", "kv", "bars", "legend", "see")


def running(node) -> Iterator[str]:
    """Every sentence of the running text."""
    if isinstance(node, str):
        yield from (s for s in sentences(node) if len(s) >= MIN)
    elif isinstance(node, list):
        for x in node:
            yield from running(x)
    elif isinstance(node, dict) and node.get("type") not in _TABLES:
        for key, value in node.items():
            if key not in _NAMES:
                yield from running(value)


def _text(document: dict) -> dict[str, int]:
    count: dict[str, int] = {}
    for section in document["sections"]:
        for s in running([section["intro"], section["blocks"]]):
            count[_key(s)] = count.get(_key(s), 0) + 1
    return count


def problems(whole: dict, short: dict) -> list[str]:
    """The rule of section 14 on a finished pair: nothing distinct is lost, no sentence comes a third time, each
    guidance entry has its full card, and every source mark is in the list."""
    printed, pointers = _text(short), _pointers()
    out = [f"sentence lost: {s[:60]}" for s in _text(whole) if s not in printed and s not in pointers]
    out += [f"sentence printed {n} times: {s[:60]}" for s, n in printed.items() if n > 2]
    full = {c["factor_id"] for c in cards_of(short["sections"]) if not c["compact"]}
    out += [f"no full card: {i}" for i in dict.fromkeys(c["factor_id"] for c in cards_of(whole["sections"]))
            if i not in full]  # fmt: skip
    return out
