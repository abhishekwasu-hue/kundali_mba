"""Build a detailed patrika: each module sections/<id>.py offers build(ctx) -> Section | None."""
import importlib
from dataclasses import dataclass, field
from datetime import date

from backend.app.once import once, whole_cards
from backend.findings.windows import settled_at

from . import cards, suit
from .contract import SECTION_IDS, Claim, Document, Rule, Section, dump
from .rules import localise_source


@dataclass
class Ctx:
    chart: object               # engine.models.Chart
    birth: object               # the BirthData the chart was made from
    name: str
    lang: str                   # mr | hi | en
    as_of: date
    chart_style: str = "north"
    settings: dict = field(default_factory=dict)  # kp, lalkitab (bools); place/time for ruling planets; track;
    # complete (CompleteInputs) and activity: whom the text is for (suit.py)
    cache: dict = field(default_factory=dict)     # engine results shared between sections


def settle_of(ctx: Ctx):
    """How this report reads a dasha period: agreed with the plan of the standard report (findings.windows)."""
    if "settle" not in ctx.cache:
        ctx.cache["settle"] = settled_at(ctx.chart, ctx.as_of)
    return ctx.cache["settle"]


def modules(ctx: Ctx) -> dict[str, bool]:
    return {key: bool(ctx.settings.get(key, True)) for key in ("kp", "lalkitab")}


def build_section(section_id: str, ctx: Ctx) -> Section | None:
    module = importlib.import_module(f".sections.{section_id}", __package__)
    return module.build(ctx)


class MissingSection(RuntimeError):
    """A required section has no module or returned nothing."""


def _localise(blocks: list, lang: str) -> None:
    for block in blocks:
        if block.type == "rule":
            block.source = localise_source(block.source, lang)
        _localise(getattr(block, "blocks", []), lang)
        if isinstance(block, Claim):
            _localise([*block.for_, *(r for r in block.against if isinstance(r, Rule))], lang)


def build(ctx: Ctx, only: tuple[str, ...] = SECTION_IDS, allow_missing: bool = False, whole: bool = False) -> Document:
    """`allow_missing` is for development only, while section modules are still being written. Otherwise every
    section that is switched on must be there; only "lalkitab" may return None (hidden while its sources are
    pending). `whole`: the document as it is stored, with every repeat still in it; a reader gets once(document)."""
    on = modules(ctx)
    sections = []
    for section_id in SECTION_IDS:
        if section_id not in only or not on.get(section_id, True):
            continue
        try:
            section = build_section(section_id, ctx)
        except ModuleNotFoundError as error:
            if not allow_missing or error.name != f"{__package__}.sections.{section_id}":
                raise
            continue
        if section is not None:
            sections.append(section)
        elif section_id != "lalkitab" and not allow_missing:
            raise MissingSection(section_id)
    for section in sections:
        _localise(section.blocks, ctx.lang)
    cards.attach(sections, ctx.lang)
    whole_cards(sections, ctx.lang)
    suit.apply(ctx, sections)
    document = Document(name=ctx.name, lang=ctx.lang, as_of=ctx.as_of.isoformat(), chart_style=ctx.chart_style,
                        modules=on, sections=sections)
    return document if whole else Document.model_validate(once(dump(document)))
