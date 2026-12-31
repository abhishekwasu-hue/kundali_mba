"""Build a complete patrika: the detailed patrika's sections (reused, shortened or enlarged here, never forked) and
the chapters of sections/, in the order of config/report_complete.yaml, fitted to its page budget."""

import importlib
import io
import logging
import re

from pypdf import PdfReader

from backend import i18n
from backend.app.detailed import builder as detailed
from backend.app.detailed import cards, rules, suit
from backend.app.detailed.contract import Claim, Collapse, Document, Factor, Grid, Heading, Note, Section, Table, dump
from backend.app.detailed.render import render_pdf
from backend.app.once import once, whole_cards
from backend.audience import Filter
from engine.complete import CompleteInputs, compute_complete
from engine.complete.config import load
from engine.detailed.saturn import saturn_table

from . import common as c
from . import phrases
from .validator import section_page_problems, section_pages

log = logging.getLogger(__name__)
OWN = ("glance", "dasha_phala", "career", "income", "family", "wealth", "health", "questions", "timeline")
MAX_RENDERS = 4
# The list lengths of each fit level, from the longest (-3) to the shortest (3). Level 0 is printed first; a page
# count over the budget moves it up. `house_size`: sections printed in the body size instead of the small print. The
# body font itself never changes.
_SHORT = ("nature", "remedies")
# sections shortened to their own budget, apart from the document's level: the level each starts at
_ADAPTIVE = {"dasha_phala": 0, "income": 0, "career": 0}
# `phala_years`: antardashas starting within this many years are written out; the rest (past and far) are one table
_BASE = {"phala_years": 8, "reasons": 10, "stream_reasons": 3, "windows": 6, "cards": 12, "phala_rules": 2,
         "phala_dense": 2, "timeline_dense": 1, "house_rules": 6, "house_size": _SHORT}  # fmt: skip
FIT = {
    -3: _BASE | dict(reasons=30, stream_reasons=8, phala_years=99, phala_rules=5, phala_dense=0,
                     house_rules=20,
                     house_size=(*_SHORT, "houses", "yogas", "dashas", "jaimini", "varshaphal", "transits")),
    -2: _BASE | dict(phala_years=15, reasons=20, stream_reasons=5, phala_rules=3, house_rules=10,
                     house_size=(*_SHORT, "houses", "yogas")),
    -1: _BASE | dict(phala_years=12, reasons=15, stream_reasons=4, house_rules=8),
    0: _BASE,
    1: _BASE | dict(phala_years=6, phala_rules=1, house_rules=4),
    2: _BASE | dict(phala_years=4, phala_rules=1, house_rules=3, windows=4, reasons=7, house_size=("nature",)),
    3: _BASE | dict(phala_years=2, phala_rules=1, house_rules=2, windows=3, reasons=5, stream_reasons=2, cards=6,
                    house_size=()),
}  # fmt: skip


def section_ids() -> tuple[str, ...]:
    return tuple(s["id"] for s in load()["sections"])


def _walk(blocks: list):
    for block in blocks:
        yield block
        if isinstance(block, Collapse):
            yield from _walk(block.blocks)


def _cover(ctx, section: Section) -> None:
    section.title = c.common("label_section_cover", ctx.lang)


def _dashas(ctx, section: Section) -> None:
    """The phala has its own section; the pratyantars are those of the running Mahadasha only (C2.10)."""
    phala = rules.say("dashas", "phala", ctx.lang)
    cut = next((i for i, b in enumerate(section.blocks) if getattr(b, "text", None) == phala), len(section.blocks))
    seen = False
    kept = []
    for block in section.blocks[:cut]:
        if isinstance(block, Collapse):
            if seen:
                continue
            seen = True
        kept.append(block)
    section.blocks = kept


def _yogas(ctx, section: Section) -> None:
    """Every yoga that is not formed shares one row (C2.9)."""
    absent = rules.say("yogas", "not_formed", ctx.lang)
    table = next((b for b in section.blocks if isinstance(b, Table)), None)
    if table is None:
        return
    gone = [r for r in table.rows if r[1] == absent]
    if len(gone) > 1:
        names = ", ".join(r[0] for r in gone)
        table.rows = [r for r in table.rows if r[1] != absent] + [[names, absent, "-", "-"]]


def _capped(ctx, section: Section) -> None:
    most = c.limit(ctx, "house_rules")
    for block in section.blocks:
        if isinstance(block, Claim):
            block.for_, block.against = block.for_[:most], block.against[:most]


def _sensitivity(ctx, section: Section) -> None:
    found, lang = c.result(ctx)["sensitivity"], ctx.lang
    if not found["applicable"]:
        return
    low = ", ".join(x.replace(x[1:], i18n.num(x[1:], lang)) for x in found["low"])
    text = c.common("sensitivity_low", lang, vargas=low) if low else c.common("sensitivity_ok", lang)
    section.blocks.append(Note(text=text))


def _compare(ctx, section: Section) -> None:
    rows, lang = c.result(ctx)["compare"], ctx.lang
    if not rows:
        return

    def value(field: str, v) -> str:
        if field == "moon_nakshatra":
            return i18n.nakshatra(v, lang)
        if field == "lagna":
            return f"{i18n.sign(int(v // 30), lang)} {i18n.num(f'{v % 30:.2f}', lang)}"
        return f"{i18n.planet(v['lord'], lang)} {i18n.num(v['days'], lang)}"

    said = []
    for row in rows:
        why = row["reason"] or ""
        key = "compare_match" if row["match"] else "compare_year" if why.startswith("year") else \
            "compare_ayanamsa" if why.startswith("ayanamsa") else "compare_unexplained"  # fmt: skip
        said.append([c.label("compare", row["field"], lang), value(row["field"], row["ours"]),
                     value(row["field"], row["theirs"]), c.common(key, lang)])  # fmt: skip
    head = [c.col(k, lang) for k in ("field", "ours", "theirs", "reason")]
    # typed on the order form: not for the copy to share
    section.blocks += [b.model_copy(update={"id": "typed"}) for b in c.table(c.own("detail_compare", lang), head, said)]


def _nature(ctx, section: Section) -> None:
    """The years of practice start with a coming antardasha: by full date."""
    _full_dates(section, [a.start for m in ctx.chart.timeline for a in m.children if a.start > ctx.as_of], ctx.lang)


def build_section(section_id: str, ctx) -> Section | None:
    if section_id in OWN:
        module = importlib.import_module(f".sections.{section_id}", __package__)
        return module.build(ctx)
    section = detailed.build_section(section_id, ctx)
    if section is not None and section_id in ADJUST:
        ADJUST[section_id](ctx, section)
    return section


# the work advice of the guidance entries; under wealth it gives way to a money habit
_WORK_SKILL = ("तुमच्या कामातील एक कौशल्य", "अपने काम का एक कौशल", "one work skill")


def _money_habits(sections: list[Section], lang: str) -> None:
    saving = phrases.say("wealth", "card_saving", lang)
    for section in sections:
        for block in _walk(section.blocks) if section.id == "wealth" else ():
            cards_here = [r for r in block.against if isinstance(r, Factor)] if isinstance(block, Claim) else [block]
            for card in cards_here:
                if isinstance(card, Factor):
                    card.actions = list(dict.fromkeys(saving if any(w in a for w in _WORK_SKILL) else a
                                                      for a in card.actions))  # fmt: skip


def _full_dates(section: Section, days, lang: str) -> None:
    """C4.5: a month and year of a reused section by its full date; `days` are the dates it was written from."""
    words = {i18n.month_year(d, lang): phrases.date_text(d, lang) for d in days}
    for block in _walk(section.blocks):
        for name in ("text", "title", "summary", "caption"):
            if isinstance(value := getattr(block, name, None), str):
                for old, new in words.items():
                    value = value.replace(old, new)
                setattr(block, name, value)


def _saturn(ctx, section: Section) -> None:
    """The episodes of Saturn."""
    spans = [x for e in saturn_table(ctx.chart)["episodes"] for x in (e, *e["stays"])]
    born = ctx.chart.birth.birth_date
    _full_dates(section, sorted({max(x[k], born) for x in spans for k in ("start", "end")}), ctx.lang)


def _house_size(section: Section) -> None:
    for block in _walk(section.blocks):
        if not isinstance(block, Table | Grid):  # wide tables and chart grids keep their layout
            block.dense = 0


def _numeric_dates(document: Document, own: tuple[str, ...] = ()) -> Document:
    """C4.5: every full date of the reused sections as DD-MM-YYYY in the report's digits. `own`: the person's own words,
    printed as they were typed."""
    lang = document.lang
    months = {i18n.name("months", m, lang): m for m in range(1, 13)}
    digits = r"[0-9०-९]"
    typed = "".join(rf"{re.escape(x)}|" for x in sorted(own, key=len, reverse=True) if len(x) > 2)
    pattern = re.compile(rf"{typed}(?<!{digits})({digits}{{1,2}}) ({'|'.join(months)}) ({digits}{{4}})")

    def numeric(found: re.Match) -> str:
        if not found[1]:
            return found[0]
        d, m, y = int(found[1]), months[found[2]], int(found[3])
        return i18n.num(f"{d:02d}-{m:02d}-{y}", lang)

    def walk(value):
        if isinstance(value, str):
            return pattern.sub(numeric, value)
        if isinstance(value, list):
            return [walk(v) for v in value]
        if isinstance(value, dict):
            return {k: v if k in ("id", "rule_ids") else walk(v) for k, v in value.items()}
        return value

    return Document.model_validate(walk(dump(document)))


def _questions(ctx, sections: list[Section]) -> None:
    """The last pass over the answers: the heading is the person's own question, and its subject may be spoken of."""
    fit, asked = Filter(suit.reader(ctx), ctx.lang), iter(ctx.cache.get("asked_about") or [])
    for section in sections:
        if section.id != "questions":
            continue
        out: list = []
        starts = [i for i, b in enumerate(section.blocks) if isinstance(b, Heading) and b.level == 2]
        if not starts:  # nothing was asked
            continue
        for start, end in zip(starts, [*starts[1:], len(section.blocks)], strict=True):
            part = section.blocks[start + 1 : end]
            if (about := next(asked)) is not None:  # None: a fixed answer, given word for word
                suit.blocks(part, fit, about)
            out += [section.blocks[start], *(part or [Note(text=fit.advice())])]
        section.blocks = out or section.blocks


def _computed(ctx) -> None:
    """compute_complete runs once; every section reads ctx.cache["complete"]."""
    ctx.settings["complete"] = ctx.settings.get("complete") or CompleteInputs()
    if "complete" not in ctx.cache:
        ctx.cache["complete"] = compute_complete(ctx.chart, ctx.as_of, ctx.settings["complete"],
                                                 ctx.settings.get("gender"), suit.reader(ctx).activity,
                                                 detailed.settle_of(ctx))  # fmt: skip


ADJUST = {
    "nature": _nature, "cover": _cover, "dashas": _dashas, "yogas": _yogas, "houses": _capped,
    "saturn": _saturn, "planets": _capped,
    "vargas": _sensitivity, "basic": _compare,
}  # fmt: skip


def compose(ctx, level: int = 0, whole: bool = False) -> Document:
    """The document at one fit level, as a reader gets it, or `whole` as it is stored (backend/app/once.py).
    A required section that returns nothing is an error; only Lal Kitab may."""
    _computed(ctx)
    ctx.cache.pop("printed_windows", None)
    ctx.settings["fit"] = FIT[level]
    on = detailed.modules(ctx)
    sections = []
    for section_id in section_ids():
        if not on.get(section_id, True):
            continue
        ctx.settings["fit"] = FIT[ctx.cache.get("own_levels", _ADAPTIVE).get(section_id, level)]
        section = build_section(section_id, ctx)
        if section is not None:
            sections.append(section)
        elif section_id != "lalkitab":
            raise detailed.MissingSection(section_id)
    ctx.settings["fit"] = FIT[level]
    for section in sections:
        detailed._localise(section.blocks, ctx.lang)
    cards.attach(sections, ctx.lang)
    # without a birth time the document is short: the Saturn table is printed in the body size too
    short = ("saturn",) if ctx.cache["complete"]["provisional"] else ()
    for section in sections:
        if section.id in (*ctx.settings["fit"]["house_size"], *short):
            _house_size(section)
    _money_habits(sections, ctx.lang)
    whole_cards(sections, ctx.lang)
    suit.apply(ctx, sections, skip=("questions",))
    _questions(ctx, sections)
    document = Document(kind="complete", name=ctx.name, lang=ctx.lang, as_of=ctx.as_of.isoformat(),
                        chart_style=ctx.chart_style, modules=on, sections=sections)  # fmt: skip
    document = _numeric_dates(document, (ctx.name, *ctx.settings["complete"].own_words()))
    return document if whole else reader(document)


def reader(document: Document) -> Document:
    return Document.model_validate(once(dump(document)))


def _refit(levels: dict[str, int], sections: dict[str, int]) -> tuple[dict[str, int], int]:
    """One step shorter for a section over its budget; and the pages they are off by."""
    out, off = dict(levels), 0
    for problem in section_page_problems({k: v for k, v in sections.items() if k in levels}):
        sid = problem.split(":")[0]
        spec = next(x for x in load()["sections"] if x["id"] == sid)
        off += sections[sid] - spec["pages"]
        out[sid] = min(max(FIT), levels[sid] + 1)
    return out, off


def render(document: Document) -> tuple[int, dict[str, int]]:
    """(pages, pages of each section) of the printed document."""
    data = render_pdf(dump(document))  # which prints once(document)
    return len(PdfReader(io.BytesIO(data)).pages), section_pages(data)


def build(ctx, fit: bool = True, whole: bool = False) -> Document:
    """`ctx` is the detailed builder's Ctx; its settings also take `complete` (CompleteInputs), `gender` and `track`.
    With `fit` the PDF is rendered and counted, and the lists are shortened until the document and its sections are
    within their budgets (at most MAX_RENDERS renders; the closest is kept). A budget is an upper limit: a report that
    says everything in fewer pages is never lengthened. ctx.cache["fit"] records (level, pages) tried."""
    if not fit:
        return compose(ctx, whole=whole)
    _computed(ctx)
    unknown = ctx.cache["complete"]["provisional"]
    high = load()["pages"]["max"]
    level, tried = 0, ctx.cache.setdefault("fit", [])
    ctx.cache["own_levels"] = dict(_ADAPTIVE)
    best = None
    for _ in range(MAX_RENDERS):
        document = compose(ctx, level, whole=True)
        count, sections = render(document)
        tried.append((level, count))
        off = max(count - high, 0)
        levels, sections_off = _refit(ctx.cache["own_levels"], sections)
        if unknown:  # the sections that rest on houses are short then
            levels, sections_off = ctx.cache["own_levels"], 0
        if best is None or (off, sections_off) < best[0]:
            best = ((off, sections_off), document)
        if not off and not sections_off:
            break
        step = 2 if off > 8 else 1
        moved = min(max(FIT), level + step) if off else level
        if moved == level and levels == ctx.cache["own_levels"]:
            break
        level, ctx.cache["own_levels"] = moved, levels
    ctx.cache.pop("own_levels", None)
    if best[0][0]:
        log.warning("complete patrika outside the page budget by %s pages", best[0][0])
    return best[1] if whole else reader(best[1])
