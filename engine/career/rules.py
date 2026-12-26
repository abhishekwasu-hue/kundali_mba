"""Rule records of content/rules_career/*.yaml and their machine conditions (docs/modules/career.md).

`evaluate` returns "met", "partly" or "not". A record with one condition is met or not; with several it is partly
met when some hold and not all. A condition that cannot be known (no birth time) or that the engine does not know
keeps the record from ever being met. A missing folder or file gives no rules.
"""

from functools import lru_cache
from pathlib import Path

import yaml

from engine.constants import SIGN_LORDS, SIGNS
from engine.depth.conditions import links
from engine.positions import aspected_signs, dignity

ROOT = Path(__file__).resolve().parents[2] / "content" / "rules_career"
HOUSE_KEYS = ("lord_in", "lord_dignity", "lord_avastha", "lord_combust", "lord_with", "lord_aspects_own",
              "occupant", "aspected_by", "sav_below", "sav_at_least")  # fmt: skip
PLANET_KEYS = ("in_house", "in_sign", "dignity", "dignity_d9", "combust", "avastha")
POINTS = ("al", "a2", "a7", "a10", "a11", "karakamsha_d9", "karakamsha_d1")
_ARUDHA = {"al": 1, "a2": 2, "a7": 7, "a10": 10, "a11": 11}
_SELECTORS = {"house", "planet", "point", "point_from", "from_house", "has"}


@lru_cache(maxsize=8)
def load(root: Path = ROOT) -> tuple[dict, ...]:
    out = []
    for path in sorted(root.glob("*.yaml")) if root.is_dir() else []:
        if path.stem == "definitions":
            continue
        records = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader) or []
        out += [r for r in records if isinstance(r, dict) and r.get("id") and r.get("when")]
    return tuple(out)


def verified(rule: dict) -> bool:
    return (rule.get("source") or {}).get("status") == "read"


def _list(x) -> list:
    return list(x) if isinstance(x, (list, tuple)) else [x]


def _sign(x) -> int:
    return SIGNS.index(x) if isinstance(x, str) and not x.isdigit() else int(x) - 1


def _dig(have: str, wanted) -> bool:
    have_all = {have, "own"} if have == "moolatrikona" else {have}
    return bool(have_all & set(_list(wanted)))


class Facts:
    """What a condition may ask of one chart. `extra` carries tenth_sign, livelihood planets and functional roles."""

    def __init__(self, chart, benefics: set[str], functional: dict, tenth_sign: int | None,
                 livelihood: set[str], md: str | None = None, ad: str | None = None) -> None:  # fmt: skip
        self.chart, self.benefics, self.functional = chart, benefics, functional
        self.tenth_sign, self.livelihood, self.md, self.ad = tenth_sign, livelihood, md, ad
        self.timed = not chart.time_dependent

    def for_period(self, md: str, ad: str) -> "Facts":
        return Facts(self.chart, self.benefics, self.functional, self.tenth_sign, self.livelihood, md, ad)

    def is_kind(self, planet: str, wanted) -> bool:
        kinds = {planet, "planet", "benefic" if planet in self.benefics else "malefic"}
        return bool(kinds & set(_list(wanted)))

    def any_kind(self, planets, wanted) -> bool:
        return any(self.is_kind(p, wanted) for p in planets)

    def point_sign(self, point: str) -> int:
        if point in _ARUDHA:
            return self.chart.jaimini.arudhas[_ARUDHA[point]]
        return self.chart.jaimini.karakamsa

    def point_signs(self, point: str) -> dict[str, int]:
        """The chart a point is read in: the Navamsa for karakamsha_d9, the Rasi otherwise."""
        if point == "karakamsha_d9":
            return {p: self.chart.vargas["D9"][p] for p in self.chart.planets}
        return {p: x.sign for p, x in self.chart.planets.items()}

    def occupants(self, sign: int, signs: dict[str, int]) -> list[str]:
        return [p for p, s in signs.items() if s == sign]

    def aspecting(self, sign: int, signs: dict[str, int]) -> list[str]:
        return [p for p, s in signs.items() if sign in aspected_signs(p, s)]


def _house_atom(f: Facts, house: int, key: str, wanted) -> bool:
    chart = f.chart
    h = chart.houses[house - 1]
    owner = SIGN_LORDS[h.sign]
    p = chart.planets[owner]
    match key:
        case "lord_in":
            return p.house in _list(wanted)
        case "lord_dignity":
            return _dig(p.dignity, wanted)
        case "lord_avastha":
            return p.baladi in _list(wanted)
        case "lord_combust":
            return p.combust == bool(wanted)
        case "lord_with":
            return f.any_kind(links(chart, owner), wanted)
        case "lord_aspects_own":
            return (p.sign == h.sign or h.sign in aspected_signs(owner, p.sign)) == bool(wanted)
        case "occupant":
            return f.any_kind(h.occupants, wanted)
        case "aspected_by":
            return f.any_kind(h.aspected_by, wanted)
        case "sav_below":
            return chart.sav[house - 1] < wanted
        case "sav_at_least":
            return chart.sav[house - 1] >= wanted
    return False


def _planet_atom(f: Facts, planet: str, key: str, wanted) -> bool:
    p = f.chart.planets[planet]
    match key:
        case "in_house":
            return p.house in _list(wanted)
        case "in_sign":
            return p.sign in [_sign(x) for x in _list(wanted)]
        case "dignity":
            return _dig(p.dignity, wanted)
        case "dignity_d9":
            return _dig(dignity(planet, f.chart.vargas["D9"][planet]), wanted)
        case "combust":
            return p.combust == bool(wanted)
        case "avastha":
            return p.baladi in _list(wanted)
    return False


def _functional(f: Facts, planet: str, wanted) -> bool:
    role = f.functional[planet]
    return bool({role["role"], "maraka" if role["maraka"] else role["role"]} & set(_list(wanted)))


def _atoms(when: dict, f: Facts) -> list[tuple[str, bool | None]]:
    """(condition id, held) for every condition; None when it cannot be known."""
    out: list[tuple[str, bool | None]] = []
    used = set(_SELECTORS & set(when))

    def add(name: str, value: bool | None) -> None:
        out.append((f"c.career.{name}", value))

    def slug(v) -> str:
        return "_".join(str(x) for x in _list(v)).lower()

    houses = _list(when["house"]) if "house" in when else []
    keys = [k for k in HOUSE_KEYS if k in when]
    if houses and keys:
        used |= set(keys)
        if not f.timed:
            for k in keys:
                add(f"house.{slug(houses)}.{k}.{slug(when[k])}", None)
        else:
            # a list of houses: the house that meets the most of the conditions is taken
            best = max(houses, key=lambda h: sum(_house_atom(f, h, k, when[k]) for k in keys))
            for k in keys:
                add(f"house.{best}.{k}.{slug(when[k])}", _house_atom(f, best, k, when[k]))
    planets = _list(when["planet"]) if "planet" in when else []
    keys = [k for k in PLANET_KEYS if k in when and "point" not in when]
    if planets and keys:
        used |= set(keys)
        best = max(planets, key=lambda p: sum(_planet_atom(f, p, k, when[k]) for k in keys))
        for k in keys:
            known = f.timed or k != "in_house"
            add(f"{best}.{k}.{slug(when[k])}", _planet_atom(f, best, k, when[k]) if known else None)
    if "functional" in when:
        used.add("functional")
        owners = planets or [SIGN_LORDS[f.chart.houses[h - 1].sign] for h in houses]
        value = any(_functional(f, p, when["functional"]) for p in owners) if f.timed and owners else None
        add(f"{slug(owners)}.functional.{slug(when['functional'])}", value)
    if "point" in when:
        for point in _list(when["point"])[:1]:
            if point not in POINTS:
                add(f"point.{point}", None)
                continue
            known = f.timed or point.startswith("karakamsha")
            signs = f.point_signs(point)
            base = f.point_sign(point)
            sign = (base + int(_list(when.get("from_house", 1))[0]) - 1) % 12
            froms = _list(when.get("from_house", 1))
            label = f"{point}.from.{slug(froms)}"
            if "has" in when:
                value = any(f.any_kind(f.occupants((base + n - 1) % 12, signs), when["has"]) for n in froms)
                add(f"{label}.has.{slug(when['has'])}", value if known else None)
            if "aspected_by" in when:
                used.add("aspected_by")
                add(f"{label}.aspected_by.{slug(when['aspected_by'])}",
                    f.any_kind(f.aspecting(sign, signs), when["aspected_by"]) if known else None)  # fmt: skip
            if "in_house" in when:
                used.add("in_house")
                other = when.get("point_from")
                start = f.point_sign(other) if other else f.chart.lagna.sign
                add(f"{point}.in_house_from.{other or 'lagna'}.{slug(when['in_house'])}",
                    (base - start) % 12 + 1 in _list(when["in_house"]) if f.timed else None)  # fmt: skip
    if "tenth_sign" in when:
        used.add("tenth_sign")
        wanted = [_sign(x) for x in _list(when["tenth_sign"])]
        add(f"tenth_sign.{slug(when['tenth_sign'])}", None if f.tenth_sign is None else f.tenth_sign in wanted)
    if "livelihood_planet" in when:
        used.add("livelihood_planet")
        add(f"livelihood.{slug(when['livelihood_planet'])}",
            bool(f.livelihood & set(_list(when["livelihood_planet"]))))  # fmt: skip
    for key in ("md", "ad"):
        if key in when:
            used.add(key)
            have = getattr(f, key)
            add(f"{key}.{slug(when[key])}", None if have is None else have in _list(when[key]))
    for key in set(when) - used:
        add(f"unknown.{key}", None)
    return out


def evaluate(rule: dict, facts: Facts) -> tuple[str, list[str], list[str]]:
    """(status, ids of the conditions that hold, ids of those that do not or cannot be known)."""
    atoms = _atoms(rule.get("when") or {}, facts)
    held = [c for c, v in atoms if v is True]
    failed = [c for c, v in atoms if v is not True]
    if atoms and not failed:
        return "met", held, failed
    # partly: something holds, and everything else is known (an unknown condition is not a near miss)
    if held and all(v is not None for _, v in atoms):
        return "partly", held, failed
    return "not", held, failed


def is_period_rule(rule: dict) -> bool:
    return bool({"md", "ad"} & set(rule.get("when") or {}))
