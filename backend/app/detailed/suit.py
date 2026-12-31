"""The last pass over a patrika: every text of every block is kept to the person it is for (backend/audience.py). What
does not suit them is left out; a period or a section left with nothing says so in a sentence of its own."""

from backend.audience import Filter
from engine.audience import Audience, reader_of

from .contract import KV, Bars, Block, Claim, Collapse, Factor, Grid, Heading, Legend, Note, Rule, Section, Table

MIN_INTRO = 6  # words of an intro sentence that lost its neighbour
NO_TAGS: frozenset[str] = frozenset()


def reader(ctx) -> Audience:
    """`ctx.settings`: `complete` (CompleteInputs) and `activity` (KarmaProfile.activity), where they are known."""
    if "reader" not in ctx.cache:
        ctx.cache["reader"] = reader_of(ctx.chart.birth.birth_date, ctx.as_of, ctx.settings.get("complete"),
                                        ctx.settings.get("activity") or "other")  # fmt: skip
    return ctx.cache["reader"]


def _rule(rule: Rule, fit: Filter, exempt) -> Rule | None:
    text = fit.clean(rule.text, exempt, True)
    if not text:
        return None
    return rule.model_copy(update={"text": text, "detail": fit.clean(rule.detail, exempt, True) or None
                                   if rule.detail else None})  # fmt: skip


def _card(card: Factor, fit: Filter, exempt) -> Factor:
    return Factor.model_validate(fit.card(card.model_dump(), exempt))


def _claim(claim: Claim, fit: Filter, exempt) -> list[Block]:
    had = bool(claim.for_ or claim.against)
    title = fit.terms(claim.title)
    if fit.unfit(title, exempt, True):
        return []
    claim.title = title
    claim.for_ = [r for x in claim.for_ if (r := _rule(x, fit, exempt))]
    claim.against = [r for x in claim.against
                     if (r := _card(x, fit, exempt) if isinstance(x, Factor) else _rule(x, fit, exempt))
                     and not (isinstance(r, Factor) and fit.again(r.what))]  # fmt: skip
    if had and not (claim.for_ or claim.against):
        quiet = fit.quiet_period()
        return [Heading(text=title, level=3, keep=True, id=claim.id), Note(text=quiet, dense=claim.dense)]
    claim.net = fit.clean(claim.net, exempt, True) or fit.quiet_period()
    claim.notes = [n for x in claim.notes if (n := fit.clean(x, exempt, True))]
    return [claim]


def _cell(cell, fit: Filter, exempt):
    if isinstance(cell, dict):
        return cell | {"v": fit.cell(cell["v"], exempt)}
    return fit.cell(cell, exempt)


def _table(table: Table, fit: Filter, exempt) -> list[Block]:
    table.caption = fit.terms(table.caption)
    if fit.unfit(table.caption, exempt, True):
        return []
    table.head = [fit.terms(h) for h in table.head]
    rows = [[_cell(x, fit, exempt) for x in row] for row in table.rows]
    # a row goes when what it is about goes: its first cell, or the matter of a dated row
    keep = [i for i, (new, old) in enumerate(zip(rows, table.rows, strict=True))
            if not any(n == "-" and isinstance(o, str) and o != "-" and len(o.split()) < 12
                       for n, o in zip(new[:3], old[:3], strict=False))]  # fmt: skip
    table.rows, table.marked = [rows[i] for i in keep], [keep.index(i) for i in table.marked if i in keep]
    return [table] if table.rows else []


def _one(block, fit: Filter, exempt) -> list[Block]:
    match block:
        case Heading():
            block.text = fit.terms(block.text)
            return [] if fit.unfit(block.text, exempt, True) else [block]
        case Note() if block.id != "typed":  # what the person told is given back as it was
            block.text = fit.clean(block.text, exempt, True)
            return [block] if block.text else []
        case Factor():
            card = _card(block, fit, exempt)
            return [] if fit.again(card.what) else [card]
        case Rule():
            kept = _rule(block, fit, exempt)
            return [kept] if kept else []
        case Claim():
            return _claim(block, fit, exempt)
        case Table():
            return _table(block, fit, exempt)
        case KV():
            block.rows = [(fit.terms(k), v) for k, x in block.rows if (v := fit.cell(x, exempt)) != "-" or x == "-"]
            return [block] if block.rows else []
        case Bars():
            block.title = fit.terms(block.title)
            for bar in block.rows:
                bar.label = fit.terms(bar.label)
        case Grid():
            for item in block.items:
                item.title = fit.terms(item.title)
        case Legend():
            block.items = [(k, fit.terms(v)) for k, v in block.items]
        case Collapse():
            block.summary = fit.terms(block.summary)
            blocks(block.blocks, fit, exempt)
            return [block] if block.blocks else []
    return [block]


def _headed(found: list[Block]) -> list[Block]:
    """Without the headings that have nothing left under them."""
    out: list[Block] = []
    for block in reversed(found):
        if isinstance(block, Heading) and (not out or isinstance(out[-1], Heading) and out[-1].level <= block.level):
            continue
        out.append(block)
    return out[::-1]


def blocks(found: list, fit: Filter, exempt=NO_TAGS) -> None:
    """In place."""
    kept: list[Block] = []
    closed = None  # the level of a heading whose subject does not suit the reader: what stands under it goes with it
    for block in found:
        if closed and isinstance(block, Heading) and block.level <= closed:
            closed = None
        if closed:
            continue
        said = _one(block, fit, exempt)
        if not said and isinstance(block, Heading):
            closed = block.level
        kept += said
    found[:] = _headed(kept)


def section(part: Section, fit: Filter) -> None:
    fit.quiet_said = False
    part.title = fit.terms(part.title)
    said = [(fit.terms(x), fit.clean(x, reading=True)) for x in part.intro]
    # a sentence or two can go, not leave a stump
    part.intro = [new for old, new in said if new and (new == old or len(new.split()) >= MIN_INTRO)] or [fit.advice()]
    blocks(part.blocks, fit)
    if not part.blocks:
        part.blocks.append(Note(text=fit.advice()))


def apply(ctx, sections: list[Section], skip: tuple[str, ...] = ()) -> None:
    """`skip`: sections whose words are not swept as a whole (the person's own questions)."""
    if not sections:
        return
    fit = Filter(reader(ctx), ctx.lang)
    for part in sections:
        if part.id not in skip:
            section(part, fit)
