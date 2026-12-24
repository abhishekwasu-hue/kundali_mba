"""Load and validate the rule library in content/vastu/ (schema: docs/modules/vastu.md). Rules come only from there."""

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, model_validator

from engine.vastu.compass import ZONES_8, ZONES_16

ROOT = Path(__file__).resolve().parents[2]
DEFAULT = "content/vastu"

CATEGORIES = (
    "site", "slope", "soil_test", "shape", "mandala", "entrance", "room_placement", "water", "trees", "ayadi",
    "muhurta", "construction_order",
)  # fmt: skip
ROOM_TYPES = (
    "entrance", "kitchen", "puja", "master_bedroom", "bedroom", "toilet", "bathroom", "living", "dining", "store",
    "staircase", "overhead_tank", "underground_tank", "septic_tank", "balcony", "open_space", "parking", "study",
    "guest_room", "utensil_store", "treasury",
)  # fmt: skip
PADAS = tuple(f"{side}{i}" for side in "NESW" for i in range(1, 9))
OBSTRUCTIONS = ("tree", "road", "corner", "well", "pillar", "temple", "water_drain", "mud", "crossroad")
DOOR_FAULTS = (
    "self_opening", "self_closing", "too_large", "too_low", "door_over_door", "narrow", "not_closing", "crooked",
    "bent_in", "bent_out", "centre",
)  # fmt: skip
SITE_TESTS = {
    "pit_refill": ("surplus", "equal", "deficit"),
    "pit_water": ("full", "partial", "dry"),
    "lamp": None,
    "flower": ("fresh", "faded"),
    "soil_colour": ("white", "red", "yellow", "black", "mixed"),
    "soil_smell": ("pleasant", "unpleasant"),
}
SPECIES_EXTRA = ("thorny", "milky", "fruit")
SLOPES = (*ZONES_8, "level")

# fact -> (keys it needs, keys it may have)
FACTS = {
    "room_zone": ({"room", "in"}, {"zones"}),
    "room_in_center": ({"room"}, set()),
    "room_on_marma": ({"room"}, set()),
    "entrance_pada": ({"in"}, set()),
    "entrance_unclear": (set(), set()),
    "entrance_obstruction": ({"in"}, set()),
    "obstruction_far": (set(), set()),
    "door_fault": ({"in"}, set()),
    "water_zone": ({"in"}, set()),
    "tree": ({"species", "side"}, set()),
    "slope_down": ({"in"}, set()),
    "site_test": ({"name", "equals"}, set()),
    "shape": ({"in"}, set()),
    "corner": ({"zone", "state"}, {"towards"}),
}


def _check(values, allowed, what: str) -> None:
    bad = [v for v in values if v not in allowed]
    if bad or not values:
        raise ValueError(f"{what}: {bad or 'empty list'}")


def check_condition(node: dict) -> None:
    if not isinstance(node, dict):
        raise ValueError(f"a condition is a mapping, not {node!r}")
    for joint in ("all", "any"):
        if joint in node:
            if len(node) != 1 or not node[joint]:
                raise ValueError(f"`{joint}` takes a non-empty list and no other key")
            for child in node[joint]:
                check_condition(child)
            return
    if "not" in node:
        if len(node) != 1:
            raise ValueError("`not` takes no other key")
        check_condition(node["not"])
        return
    fact = node.get("fact")
    if fact not in FACTS:
        raise ValueError(f"unknown fact {fact!r}")
    need, may = FACTS[fact]
    keys = set(node) - {"fact"}
    if not need <= keys <= need | may:
        raise ValueError(f"{fact}: keys {sorted(keys)}, needs {sorted(need)}")
    if "room" in need:
        _check([node["room"]], ROOM_TYPES, "room")
    if fact == "room_zone":
        zones = node.get("zones", 8)
        _check([zones], (8, 16), "zones")
        _check(node["in"], (*(ZONES_8 if zones == 8 else ZONES_16), "center"), "zone")
    elif fact == "entrance_pada":
        _check(node["in"], PADAS, "pada")
    elif fact == "entrance_obstruction":
        _check(node["in"], OBSTRUCTIONS, "obstruction")
    elif fact == "door_fault":
        _check(node["in"], DOOR_FAULTS, "door fault")
    elif fact == "water_zone":
        _check(node["in"], (*ZONES_8, "center"), "zone")
    elif fact == "tree":
        _check(node["side"], ZONES_8, "side")
    elif fact == "slope_down":
        _check(node["in"], SLOPES, "slope")
    elif fact == "site_test":
        _check([node["name"]], SITE_TESTS, "site test")
        allowed = SITE_TESTS[node["name"]]
        if allowed:
            equals = node["equals"]
            _check(equals if isinstance(equals, list) else [equals], allowed, node["name"])
    elif fact == "shape":
        _check(node["in"], ("square", "rectangle", "irregular"), "shape")
    elif fact == "corner":
        _check([node["zone"]], ("NE", "SE", "SW", "NW"), "corner")
        _check([node["state"]], ("cut", "extended"), "state")
        if "towards" in node:
            _check(node["towards"], ("N", "E", "S", "W"), "towards")
            if node["state"] != "extended":
                raise ValueError("corner: `towards` goes with an extended corner")


class Basis(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: str
    chapter: int | str | None
    verse: str | None
    page: int | None
    quote: str | None
    verified: bool
    variants: list[dict] = []


class Rule(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str
    category: Literal[CATEGORIES]
    inputs: list[str]
    when: dict | None
    result_band: Literal["favourable", "neutral", "needs_attention"]
    else_band: Literal["favourable", "neutral", "needs_attention"] | None
    text_id: str
    else_text_id: str | None = None  # text of the `else_band` result, when `text_id` would not be true there
    basis: Basis
    source_type: Literal["classical", "traditional", "modern"]
    fear_rewrite: str | None

    @model_validator(mode="after")
    def _condition(self):
        if self.when is not None:
            check_condition(self.when)
        if self.source_type == "classical" and not self.basis.verified:
            raise ValueError("a classical rule needs a verified basis")
        return self


@dataclass(frozen=True)
class Library:
    rules: list[dict]
    mandala: dict
    ayadi: dict
    muhurta: dict
    site_guide: dict

    def rule(self, rule_id: str) -> dict:
        return next(r for r in self.rules if r["id"] == rule_id)


def _yaml(path: Path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _check_grid(size: int, grid: dict) -> None:
    """Every square belongs to exactly one deity, or to two halves."""
    share: dict[tuple, int] = {}
    for deity in grid["deities"]:
        for cell in deity["cells"]:
            share[tuple(cell)] = share.get(tuple(cell), 0) + 2
        for half in deity.get("half_cells", []):
            share[tuple(half["cell"])] = share.get(tuple(half["cell"]), 0) + 1
    if share != {(r, c): 2 for r in range(size) for c in range(size)}:
        raise ValueError(f"mandala {size * size}: the deities do not fill every square exactly once")


def _strings(node):
    """Every text id named by a key `*_id` or `*_ids` (rule ids left out)."""
    if isinstance(node, dict):
        for key, value in node.items():
            if str(key).endswith("_id") and isinstance(value, str):
                yield value
            yield from _strings(value)
    elif isinstance(node, list):
        for value in node:
            yield from _strings(value)


def _validate(lib: Library, root: Path) -> None:
    ids = [r["id"] for r in lib.rules]
    if len(ids) != len(set(ids)):
        raise ValueError(f"rule ids repeat: {sorted({i for i in ids if ids.count(i) > 1})}")
    named = [i for step in lib.site_guide["steps"] for i in step["rule_ids"]]
    named += [i for part in lib.ayadi["rules"].values() for i in part["rule_ids"]]
    if unknown := sorted(set(named) - set(ids)):
        raise ValueError(f"unknown rule ids: {unknown}")
    for grid in lib.mandala["grids"].values():
        _check_grid(grid["size"], grid)
    english = root / "text" / "en.yaml"
    if english.exists():
        texts = _yaml(english)
        used = set(_strings([lib.rules, lib.ayadi["values"], lib.site_guide]))
        used |= {r["fear_rewrite"] for r in lib.rules if r["fear_rewrite"]}
        if missing := sorted(used - set(texts)):
            raise ValueError(f"texts missing in {english}: {missing}")


@lru_cache
def _load(root: Path) -> Library:
    rules = []
    for path in sorted((root / "rules").glob("*.yaml")):
        for raw in _yaml(path):
            try:
                rules.append(Rule.model_validate(raw).model_dump())
            except ValueError as error:
                raise ValueError(f"{path.name}: {raw.get('id')}: {error}") from error
    if not rules:
        raise ValueError(f"no rules under {root}")
    mandala = _yaml(root / "mandala.yaml")
    lib = Library(
        rules=rules,
        mandala=mandala,
        ayadi=_yaml(root / "ayadi.yaml"),
        muhurta=_yaml(root / "muhurta.yaml"),
        site_guide=_yaml(root / "site_guide.yaml"),
    )
    _validate(lib, root)
    return lib


def load_library(root: str | Path = DEFAULT) -> Library:
    """Cached; treat the result as read only. A relative path is looked up from the current folder, then the repo."""
    path = Path(root)
    if not path.is_dir():
        path = ROOT / path
    return _load(path.resolve())
