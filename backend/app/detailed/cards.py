"""Change order 15 in the patrika: the factor card under every weakening point, one full card per guidance entry,
and what the person brings to a period (capacity, tempering).

This is the only place that asks backend.karma.contract.card, so the only place a missing guidance entry is met:
the weakening point then stays as it was, and the id is logged (tools/check_karma.py fails the build on it).
"""

import logging

from backend import i18n
from backend.i18n.inflect import fill
from backend.karma import library, textcheck
from backend.karma.contract import FactorCard, MissingGuidance, card
from backend.narrator.karma_cards import offset_key
from engine.karma import capacity, temper, years_of_practice

from . import rules
from .contract import Claim, Factor, Heading, Note, Rule, Section

log = logging.getLogger(__name__)
ADVERSE = ("weakening", "care", "mixed")


def factor(rule_ids: list[str], lang: str, **facts) -> Factor | None:
    """The card of a weakening factor, or None while no guidance entry covers its ids."""
    try:
        found = card(rule_ids, lang, facts)
    except MissingGuidance as missing:
        log.warning("no guidance entry for %s", missing)
        return None
    # citations in the reader's language; a source handed in is already localised
    if found.source and "source" not in facts:
        found.source = rules.localise_source(found.source, lang)
    if found.practice:
        found.practice.source = rules.localise_source(found.practice.source, lang)
    return Factor(**found.model_dump(), dense=1)


MISSING = "missing"  # factor_id of the stand-in below
# the patrika's own readings (phrases/*.yaml) that are weakenings, for the guidance coverage check; its other lines
# that are not "good" (KP, divisional charts, middling bands) are information, not factors
FACTOR_IDS = ("sav.attention", "bb.low", "sb.below", "ik.kashta", "jg.swapna", "jg.sushupti", "gochara.effort",
              "gochara.vedha", "saturn.now.prepare", "varshaphal.muntha.care")  # fmt: skip


def make_card(rule_ids: list[str], lang: str, facts: dict | None = None) -> FactorCard:
    """contract.card for the personality chapter, which needs a card back: a stand-in that the section drops."""
    found = factor(rule_ids, lang, **(facts or {}))
    if found is not None:
        return FactorCard(**found.model_dump(exclude={"id", "keep", "page_break", "dense"}))
    return FactorCard(factor_id=MISSING, rule_ids=rule_ids, what="", why="", source="", daily="", reduces="",
                      actions=[""], improves="", closing="", compact=True)  # fmt: skip


def computed(rule_ids: list[str], lang: str, key: str | None = None, **values) -> list[Factor]:
    """[card] of a factor the engine computed; `key` is its "why" sentence in phrases/karma.yaml."""
    facts = {"why": rules.say("karma", key, lang, **values)} if key else {}
    found = factor(rule_ids, lang, **facts)
    return [found] if found else []


def _is_weakening(rule: Rule) -> bool:
    rule_id = rule.rule_ids[0]
    if rule_id.startswith("rm.") or rule.polarity == "good":  # rm.*: practices, not factors
        return False
    record = library.record(rule_id)
    return record is not None and record.get("polarity") in ADVERSE or rule_id in FACTOR_IDS


def _carded(rule, lang: str):
    if not isinstance(rule, Rule) or not _is_weakening(rule):
        return rule
    # the rule's own sentence is the "what" when it follows the text rules; the source line is already localised
    said = {} if textcheck.problems(rule.text, lang) else {"what": rule.text}
    found = factor(rule.rule_ids, lang, source=rule.source, **said)
    if found is None:
        return rule
    found.dense = rule.dense or 1
    return found


def attach(sections: list[Section], lang: str) -> None:
    """Every weakening rule of the document becomes its card (after the sources are localised)."""

    def walk(blocks: list) -> None:
        for k, block in enumerate(blocks):
            if isinstance(block, Claim):
                block.against = [_carded(r, lang) for r in block.against]
                if any(isinstance(r, Factor) for r in block.against):
                    block.dense = block.dense or 1  # cards are printed in the small print
            else:
                walk(getattr(block, "blocks", []))
                blocks[k] = _carded(block, lang)

    for section in sections:
        walk(section.blocks)


def compact_repeats(sections: list[Section], lang: str) -> None:
    """In print order: the first card of a guidance entry is full, a repeat keeps what, one action and a pointer."""
    seen: set[str] = set()
    pointer = i18n.t("karmaCardPointer", lang)

    def walk(blocks: list) -> None:
        for block in blocks:
            if isinstance(block, Factor):
                if block.factor_id in seen:
                    block.compact, block.actions, block.practice = True, block.actions[:1], None
                    block.closing = pointer
                elif not block.compact:
                    seen.add(block.factor_id)
            elif isinstance(block, Claim):
                walk(block.against)
            else:
                walk(getattr(block, "blocks", []))

    for section in sections:
        walk(section.blocks)


# -- capacity (K3) -----------------------------------------------------------------------------------------


def capacity_of(ctx) -> dict:
    if "capacity" not in ctx.cache:
        ctx.cache["capacity"] = capacity(ctx.chart, ctx.as_of, ctx.settings.get("track"))
    return ctx.cache["capacity"]


def tempered(ctx, verdict: str) -> tuple[str | None, list[str]]:
    """(label, sentences) for a care verdict of a running or coming period; the classical caution stays."""
    found = temper(verdict, capacity_of(ctx))
    if not found["label"]:
        return None, []
    lang = ctx.lang
    notes = [i18n.t(key, lang) for key in found["conditions"]]
    return i18n.t("karmaConsolidate", lang), [*notes, i18n.t(offset_key(found["offsets"]), lang)]


def practice_note(ctx, start) -> list[str]:
    """The years of practice the person will have when a coming period (within the horizon) starts."""
    cap = capacity_of(ctx)
    ends = [p["end"] for p in cap["experience"]]
    years = cap["track"]["facts"].get("years_in_field")
    if years is None or not ends or not ctx.as_of < start < max(ends):
        return []
    total = years_of_practice(years, ctx.as_of, start)
    return [fill(i18n.t("karmaExperienceNote", ctx.lang), ctx.lang, years=i18n.num(total, ctx.lang))]


def words_note(keys, lang: str, dense: int = 1) -> list:
    """K1: the keyword labels of a page, each explained in a full sentence, once."""
    table = rules.phrases("karma")["word"]
    found = [table[k][lang] for k in dict.fromkeys(keys) if k in table]
    if not found:
        return []
    title = rules.say("karma", "words_title", lang)
    return [Heading(text=title, level=3, dense=dense), *(Note(text=t, dense=dense) for t in found)]


def note(text: str) -> Note:
    return Note(text=text, dense=1)
