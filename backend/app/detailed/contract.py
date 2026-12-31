"""Data contract of the detailed patrika: a document is sections of typed blocks.

Every string is already in the report's language. Charts are data; the PDF template
and the app draw them. A cell is a str or {"v": str, "tone": "good"|"mid"|"low"}.
"""
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from backend.karma.contract import FactorCard

SECTION_IDS = ("cover", "basic", "nature", "charts", "vargas", "relations", "strength", "ashtakavarga", "yogas",
               "dashas", "jaimini", "saturn", "transits", "varshaphal", "houses", "planets", "remedies",
               "kp", "lalkitab", "glossary")
OPTIONAL_SECTIONS = ("kp", "lalkitab")
Polarity = Literal["good", "mixed", "care"]
Cell = str | dict


class _Base(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Block(_Base):
    id: str | None = None
    keep: bool = False
    page_break: bool = False
    dense: int = Field(default=0, ge=0, le=3)  # PDF layout: 0 normal, 1 small print, 2-3 small print in columns


class Heading(Block):
    type: Literal["heading"] = "heading"
    text: str
    level: Literal[2, 3] = 2


class Note(Block):
    """Fixed template wording only; an interpretive sentence must be a Rule or a Claim."""
    type: Literal["note"] = "note"
    text: str
    rule_ids: list[str] = Field(default_factory=list)  # set on the sentences of the personality chapter


class Rule(Block):
    type: Literal["rule"] = "rule"
    text: str
    rule_ids: list[str] = Field(min_length=1)
    source: str
    polarity: Polarity
    detail: str | None = None


class Factor(FactorCard, Block):
    """The guidance card of a weakening factor (change order 15, K2), printed directly under it."""


class Claim(Block):
    type: Literal["claim"] = "claim"
    title: str
    status: Literal["met", "partly", "not_met"]
    for_: list[Rule] = Field(default_factory=list, alias="for")
    against: list[Rule | Factor] = Field(default_factory=list)  # a weakening rule with guidance is its card
    net: str  # "" when the same closing words were already printed
    label: str | None = None  # replaces the status wording of a tempered care verdict (K3.2)
    notes: list[str] = Field(default_factory=list)  # conditions of the tempering, years of practice
    see: list[str] = Field(default_factory=list)  # every reason stands in these sections already (backend/app/once.py)
    model_config = ConfigDict(extra="forbid", populate_by_name=True)


class KV(Block):
    type: Literal["kv"] = "kv"
    rows: list[tuple[str, str]]


class Table(Block):
    type: Literal["table"] = "table"
    caption: str
    head: list[str]
    rows: list[list[Cell]]
    marked: list[int] = Field(default_factory=list)
    wide: bool = False


class ChartBlock(Block):
    """chart = {"lagna_sign": 0-11, "planets_by_sign": ...} shaped like part1["charts"]["d1"]."""
    type: Literal["chart"] = "chart"
    title: str
    chart: dict[str, Any]
    points: list[int] | None = None
    mark: str | None = None


class Grid(Block):
    type: Literal["grid"] = "grid"
    columns: int = 2
    items: list[ChartBlock]


class Bar(_Base):
    label: str
    value: float
    max: float
    ref: float | None = None
    tone: Literal["good", "mid", "low"]


class Bars(Block):
    type: Literal["bars"] = "bars"
    title: str
    rows: list[Bar]


class Legend(Block):
    type: Literal["legend"] = "legend"
    items: list[tuple[str, str]]


class Collapse(Block):
    type: Literal["collapse"] = "collapse"
    summary: str
    blocks: list["AnyBlock"]


class See(Block):
    """Under a heading whose whole content was already said: the ids of the sections that explain it."""
    type: Literal["see"] = "see"
    sections: list[str] = Field(min_length=1)


AnyBlock = See | Heading | Note | Factor | Rule | Claim | KV | Table | ChartBlock | Grid | Bars | Legend | Collapse
Collapse.model_rebuild()


class Section(_Base):
    id: str
    title: str
    intro: list[str]  # the 2-3 line "what this page tells you" box
    system: Literal["kp", "lalkitab"] | None = None
    blocks: list[AnyBlock]


class Document(_Base):
    kind: Literal["detailed", "complete"] = "detailed"
    version: int = 1
    name: str
    lang: Literal["mr", "hi", "en"]
    as_of: str
    chart_style: Literal["north", "south", "east"] = "north"
    modules: dict[str, bool]
    sections: list[Section]
    once: bool = False  # the reader's form: each sentence at its first mention only (backend/app/once.py)


def dump(document: Document) -> dict:
    """The stored/served JSON (claim blocks use the key "for")."""
    return document.model_dump(mode="json", by_alias=True)
