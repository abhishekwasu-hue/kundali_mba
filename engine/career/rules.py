"""Rule records of content/rules_career/*.yaml and their machine conditions (docs/modules/career.md).

`evaluate` returns "met", "partly" or "not". The keys of one mapping must all hold; a list is any of (the lords_*
keys name a set needed together). A record with one condition is met or not; with several it is partly met when some
hold and the others are known and fail. A condition that cannot be known (no birth time, or one the engine does not
compute) keeps the record from being met or partly met, and so does an unknown key, which `unknown_keys` reports
and the tests refuse. Records marked `definition` are reference only. A missing folder or file gives no rules.
"""

import itertools
import logging
from dataclasses import dataclass, field, replace
from functools import lru_cache
from pathlib import Path

import yaml

from engine.career import charts
from engine.constants import SEVEN, SIGN_LORDS, SIGNS
from engine.depth.conditions import links
from engine.positions import aspected_signs, dignity

ROOT = Path(__file__).resolve().parents[2] / "content" / "rules_career"
LOG = logging.getLogger(__name__)
_ARUDHA = {"al": 1, "a2": 2, "a7": 7, "a10": 10, "a11": 11, "ul": 12}
POINTS = (*_ARUDHA, "karakamsha_d9", "karakamsha_d1")
_KARAKA = {"ak": "atmakaraka", "amk": "amatyakaraka"}
# keys that choose what the other keys speak of
SELECTORS = ("house", "planet", "point", "karaka", "from", "from_house", "from_point", "argala_on", "point_from")
COMBINE = ("any", "all", "not", "also")
# keys that only sharpen another key of the same mapping
MODIFIERS = ("either_rules", "definition", "by")
_HOUSE = (  # noqa: SIM905
    "lord_in lord_dignity lord_avastha lord_combust lord_with lord_aspects_own occupant sav_below sav_at_least "
    "lord_strength lord_defeated_in_war lord_aspected_by lord_with_lord_of lord_vaisheshikamsa lord_aspects_house "
    "lord_ishta_gt_kashta lord_with_or_aspected_by eleventh_lord_from_second_lord occupant_not_lord_of "
    "occupant_avastha empty_or_benefic occupant_strength occupant_lord_of linked_planet lord_aspected_by_lord_of "
    "no_benefic_link not_aspected_by"
).split()
_PLANET = (  # noqa: SIM905
    "in_house in_sign dignity dignity_d9 combust avastha strength with_planet planet_rules planet_with "
    "with_debilitated d9_house_occupant aspects_house in_kendra_from not_dignity vargottama aspected_by_count "
    "with_lord_of house_from_sun"
).split()
_POINT = ("has", "no_aspect", "occupant_dignity", "with_nature", "argala")
_EITHER = ("aspected_by", "linked", "functional")  # of a house, a planet or a point
_CHART = (  # noqa: SIM905
    "lords_exchange lords_joined lords_mutual_aspect lords_opposed lords_aspect lords_mutual_kendra lords_linked "
    "relation marak_link argala_aspects_lagna house_karaka nabhasa dhana_pattern trimurti lunar_yoga solar_yoga "
    "yoga benefics_upachaya_from_moon benefics_in malefics_in benefics_only_in sav_pattern ashtakavarga_planet "
    "livelihood_strength livelihood_planet tenth_sign planet_avastha"
).split()
_DASHA = (  # noqa: SIM905
    "md ad md_start md_in_house md_dignity md_combust md_with md_rules_house md_with_lord_of "
    "md_aspected_by_trikona_lord md_lord_of md_lord_strength moon_waxing transit bav_high bav_low "
    "ad_house_from_lagna ad_house_from_md ad_from_md ad_with ad_aspected_by ad_with_lord_of ad_in_sign ad_dignity "
    "ad_strength ad_with_benefic ad_with_malefic ad_with_lagna_lord ad_with_yogakaraka ad_rules_house"
).split()
KNOWN = frozenset((*SELECTORS, *COMBINE, *MODIFIERS, *_HOUSE, *_PLANET, *_POINT, *_EITHER, *_CHART, *_DASHA))


def _walk(node):
    if isinstance(node, dict):
        for key, value in node.items():
            yield key
            if key in COMBINE:
                yield from _walk(value)
    elif isinstance(node, list):
        for x in node:
            yield from _walk(x)


def unknown_keys(records) -> dict[str, list[str]]:
    out = {r["id"]: sorted(set(_walk(r.get("when") or {})) - KNOWN) for r in records}
    return {k: v for k, v in out.items() if v}


@lru_cache(maxsize=8)
def load(root: Path = ROOT) -> tuple[dict, ...]:
    out = []
    for path in sorted(root.glob("*.yaml")) if root.is_dir() else []:
        if path.stem == "definitions":
            continue
        records = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader) or []
        out += [r for r in records if isinstance(r, dict) and r.get("id") and r.get("when")]
    for rule_id, keys in unknown_keys(out).items():
        LOG.error("career rule %s has unknown condition keys %s: it can never match", rule_id, keys)
    return tuple(out)


def verified(rule: dict) -> bool:
    return (rule.get("source") or {}).get("status") == "read"


def is_definition(rule: dict) -> bool:
    return "definition" in (rule.get("when") or {}) or bool(rule.get("definition"))


def is_period_rule(rule: dict) -> bool:
    return bool(set(_walk(rule.get("when") or {})) & set(_DASHA) - {"moon_waxing"})


# houses a general bhava rule lists (BPHS ch. 11: "the house whose lord ..."); it is read house by house
_GENERAL_HOUSES = 4


def per_domain(records, domains: dict) -> list[dict]:
    """A general bhava rule (four or more houses) speaks of each house by itself: it is copied to every domain that
    reads one of its houses, limited to that domain's houses."""
    out = []
    for r in records:
        houses = r["when"].get("house")
        if not isinstance(houses, list) or len(houses) < _GENERAL_HOUSES:
            out.append(r)
            continue
        for name, d in domains.items():
            shared = [h for h in d["houses"] if h in houses]
            if shared:
                out.append({**r, "domain": name, "when": {**r["when"], "house": shared}})
    return out


def is_planet_state_rule(rule: dict) -> bool:
    """The result of a planet being in a state, whatever the chart: nearly every chart has one such planet, so it is
    a note on the planet and not a finding for a verdict."""
    return "planet_avastha" in (rule.get("when") or {})


def _list(x) -> list:
    return list(x) if isinstance(x, (list, tuple)) else [x]


def _sign(x) -> int:
    return SIGNS.index(x) if isinstance(x, str) and not x.isdigit() else int(x) - 1


def _dig(have: str, wanted) -> bool:
    have_all = {have, "own"} if have == "moolatrikona" else {have}
    return bool(have_all & set(_list(wanted)))


def _slug(v) -> str:
    if isinstance(v, dict):
        return "_".join(f"{k}_{_slug(x)}" for k, x in sorted(v.items()))
    return "_".join(_slug(x) if isinstance(x, (dict, list)) else str(x) for x in _list(v)).lower().replace(" ", "")


def _compare(value: int, expression: str) -> bool:
    return value >= int(expression.removeprefix(">="))


@dataclass
class Facts:
    """What a condition may ask of one chart."""

    chart: object
    benefics: set[str]
    functional: dict
    tenth_sign: int | None
    livelihood: set[str]
    strengths: dict = field(default_factory=dict)  # planet -> strong | moderate | mild
    ashta: dict = field(default_factory=dict)  # planet -> (ishta, kashta)
    md: str | None = None
    ad: str | None = None

    def for_period(self, md: str, ad: str) -> "Facts":
        return replace(self, md=md, ad=ad)

    @property
    def timed(self) -> bool:
        return not self.chart.time_dependent

    def base(self, origin: str) -> int | None:
        chart = self.chart
        if origin == "moon":
            return chart.moon_sign
        if origin == "ak":
            return chart.planets[chart.jaimini.karakas["atmakaraka"]].sign
        if not self.timed:
            return None
        if origin == "al":
            return chart.jaimini.arudhas[1]
        if origin == "stronger_of_lagna_moon":
            lagna, moon = chart.lagna.sign, chart.moon_sign
            score = {"strong": 2, "moderate": 1, "mild": 0}
            return moon if score.get(self.strengths.get(SIGN_LORDS[moon]), 0) > score.get(
                self.strengths.get(SIGN_LORDS[lagna]), 0) else lagna  # fmt: skip
        return chart.lagna.sign

    def is_kind(self, planet: str, wanted) -> bool:
        kinds = {planet, "planet", "benefic" if planet in self.benefics else "malefic"}
        return bool(kinds & set(_list(wanted)))

    def any_kind(self, planets, wanted) -> bool:
        return any(self.is_kind(p, wanted) for p in planets)

    def signs(self, point: str | None = None) -> dict[str, int]:
        """The chart a point is read in: the Navamsa for karakamsha_d9, the Rasi otherwise."""
        if point == "karakamsha_d9":
            return {p: self.chart.vargas["D9"][p] for p in self.chart.planets}
        return {p: x.sign for p, x in self.chart.planets.items()}

    def point_sign(self, point: str) -> int | None:
        if point.startswith("karakamsha"):
            return self.chart.jaimini.karakamsa
        return self.chart.jaimini.arudhas[_ARUDHA[point]] if self.timed else None

    def occupants(self, sign: int, signs: dict | None = None) -> list[str]:
        return [p for p, s in (signs or self.signs()).items() if s == sign]

    def aspecting(self, sign: int, signs: dict | None = None) -> list[str]:
        return [p for p, s in (signs or self.signs()).items() if sign in aspected_signs(p, s)]

    def sees(self, planet: str, sign: int) -> bool:
        return sign in aspected_signs(planet, self.chart.planets[planet].sign)

    def joined(self, planet: str) -> list[str]:
        return [p for p in self.occupants(self.chart.planets[planet].sign) if p != planet]

    def seen_by(self, planet: str) -> list[str]:
        return [p for p in self.aspecting(self.chart.planets[planet].sign) if p != planet]

    def owner(self, house: int) -> str:
        return SIGN_LORDS[(self.chart.houses[0].sign + house - 1) % 12]

    def house_of(self, planet: str, base: int | None = None) -> int:
        base = self.chart.houses[0].sign if base is None else base
        return (self.chart.planets[planet].sign - base) % 12 + 1

    def owns(self, planet: str, base: int) -> set[int]:
        return {(s - base) % 12 + 1 for s in range(12) if SIGN_LORDS[s] == planet}

    def strength_is(self, planet: str, wanted) -> bool:
        have = self.strengths.get(planet)
        return bool({have, "weak" if have == "mild" else have} & set(_list(wanted)))

    def avasthas(self, planet: str) -> set[str]:
        p = self.chart.planets[planet]
        out = {p.baladi}
        if planet in SEVEN:
            awake = charts.jagradadi(planet, p.sign, p.degree)
            out |= {awake, *charts.lajjitadi(self.chart, planet, self.benefics)}
            out |= {"prabuddha"} if awake == "jagrat" else set()
        return out

    def yoga(self, name: str) -> bool:
        return any(y.id == name and y.status == "present" for y in self.chart.yogas)


@dataclass(frozen=True)
class Scope:
    house: int | None = None
    planet: str | None = None
    point: str | None = None
    origin: str = "lagna"
    from_house: int = 1
    from_point: str | None = None
    argala_on: object = None


def _relation(f: Facts, either: list | None) -> bool:
    """A lord of an angle and a lord of a trine exchanged, joined, placed in each other's sign or aspecting."""
    chart, base = f.chart, f.chart.houses[0].sign
    for a, b in itertools.product((1, 4, 7, 10), (1, 5, 9)):
        x, y = f.owner(a), f.owner(b)
        if a == b or x == y:
            continue
        sx, sy = chart.planets[x].sign, chart.planets[y].sign
        # joined, exchanged or mutually aspecting, as the report's raja yoga reads it (engine/yogas)
        linked = sx == sy or (SIGN_LORDS[sx] == y and SIGN_LORDS[sy] == x) or (f.sees(x, sy) and f.sees(y, sx))
        if linked and (not either or (f.owns(x, base) | f.owns(y, base)) & set(either)):
            return True
    return False


def _lords(f: Facts, key: str, wanted, node: dict) -> bool:
    chart = f.chart
    if key == "lords_aspect":
        first, second = ([f.owner(n) for n in pair] for pair in wanted)
        return any(x != y and f.sees(x, chart.planets[y].sign) for x in first for y in second)
    names = [n if isinstance(n, str) else f.owner(n) for n in wanted]
    x, y = names
    a, b = chart.planets[x].sign, chart.planets[y].sign
    exchange = x != y and SIGN_LORDS[a] == y and SIGN_LORDS[b] == x
    mutual = x != y and f.sees(x, b) and f.sees(y, a)
    match key:
        case "lords_exchange":
            return exchange
        case "lords_joined":
            placed = "in_house" not in node or f.house_of(x) in _list(node["in_house"])
            return x != y and a == b and placed
        case "lords_mutual_aspect":
            return mutual
        case "lords_opposed":
            return (a - b) % 12 == 6
        case "lords_mutual_kendra":
            return x != y and (a - b) % 3 == 0
        case "lords_linked":
            own = SIGN_LORDS[a] == x and SIGN_LORDS[b] == y
            return x != y and (a == b or exchange or mutual or own)
    return False


def _lords_named(node) -> list[int]:
    """The house numbers whose lords a mapping speaks of (for marak_link)."""
    out: list[int] = []
    if isinstance(node, list):
        return [n for x in node for n in _lords_named(x)]
    if isinstance(node, dict):
        out += [n for n in _list(node.get("house", [])) if isinstance(n, int)]
        out += [n for n in node.get("lords_exchange", []) if isinstance(n, int)]
        for key in COMBINE:
            out += _lords_named(node.get(key, []))
    return out


def _chart_atom(f: Facts, key: str, wanted, node: dict, scope: Scope) -> bool | None:
    chart = f.chart
    if key in ("lords_exchange", "lords_joined", "lords_mutual_aspect", "lords_opposed", "lords_aspect",
               "lords_mutual_kendra", "lords_linked"):  # fmt: skip
        return _lords(f, key, wanted, node) if f.timed else None
    match key:
        case "planet_avastha":
            return any(f.avasthas(p) & set(_list(wanted)) for p in SEVEN)
        case "relation":
            return _relation(f, node.get("either_rules")) if f.timed else None
        case "marak_link":
            if not f.timed:
                return None
            killers = {f.owner(2), f.owner(7)}
            owners = {f.owner(n) for n in _lords_named(node)}
            return any((set(f.joined(x)) | set(f.seen_by(x))) & killers for x in owners) == bool(wanted)
        case "argala_aspects_lagna":
            if not f.timed or scope.argala_on is None:
                return None
            lagna = chart.lagna.sign
            forming = charts.argala(f.signs(), _argala_target(f, scope.argala_on))
            return any(chart.planets[p].sign == lagna or f.sees(p, lagna) for p in forming) == bool(wanted)
        case "nabhasa":
            return charts.nabhasa(chart, wanted, f.benefics)
        case "dhana_pattern":
            return charts.dhana_pattern(chart, wanted)
        case "lunar_yoga":
            names = ["durudhara" if n == "duradhara" else n for n in _list(wanted)]
            stars, moon = SEVEN[2:], chart.moon_sign
            second = any(chart.planets[p].sign == (moon + 1) % 12 for p in stars)
            twelfth = any(chart.planets[p].sign == (moon - 1) % 12 for p in stars)
            have = {"durudhara" if second and twelfth else "sunapha" if second else
                    "anapha" if twelfth else "kemadruma"}  # fmt: skip
            if "kemadruma" in have and not f.yoga("kemadruma"):
                have = set()  # cancelled
            return bool(have & set(names))
        case "solar_yoga":
            sun = chart.planets["sun"].sign
            second = [p for p in SEVEN[2:] if chart.planets[p].sign == (sun + 1) % 12]
            twelfth = [p for p in SEVEN[2:] if chart.planets[p].sign == (sun - 1) % 12]
            name = "ubhayachari" if second and twelfth else "vesi" if second else "vosi" if twelfth else None
            by = node.get("by")
            return name in _list(wanted) and (not by or all(f.is_kind(p, by) for p in second + twelfth))
        case "yoga":
            return any(f.yoga(n) for n in _list(wanted))
        case "benefics_upachaya_from_moon":
            return _compare(sum((chart.planets[p].sign - chart.moon_sign) % 12 + 1 in (3, 6, 10, 11)
                                for p in f.benefics), wanted)  # fmt: skip
        case "benefics_in" | "malefics_in" | "benefics_only_in":
            base = f.base(scope.origin)
            if base is None:
                return None
            group = [p for p in chart.planets if (p in f.benefics) != (key == "malefics_in")]
            return all(f.house_of(p, base) in _list(wanted) for p in group)
        case "sav_pattern":
            if not f.timed or wanted != "11>10,12<11,lagna_max":
                return None
            return chart.sav[10] > chart.sav[9] and chart.sav[11] < chart.sav[10] and chart.sav[0] == max(chart.sav)
        case "livelihood_strength":
            return any(f.strength_is(p, wanted) for p in f.livelihood)
        case "livelihood_planet":
            return bool(f.livelihood & set(_list(wanted)))
        case "tenth_sign":
            return None if f.tenth_sign is None else f.tenth_sign in [_sign(x) for x in _list(wanted)]
    return None  # trimurti, house_karaka, ashtakavarga_planet: the places are not given (B449)


def _house_atom(f: Facts, key: str, wanted, node: dict, scope: Scope) -> bool | None:
    chart = f.chart
    base = f.base(scope.origin)
    if base is None:
        return None
    n = scope.house
    sign = (base + n - 1) % 12
    owner = SIGN_LORDS[sign]
    p = chart.planets[owner]
    inside = f.occupants(sign)
    chosen = [x for x in inside if f.is_kind(x, node["occupant"])] if "occupant" in node else inside
    match key:
        case "lord_in":
            return f.house_of(owner, base) in _list(wanted)
        case "lord_dignity":
            return _dig(p.dignity, wanted)
        case "lord_avastha":
            return bool(f.avasthas(owner) & set(_list(wanted)))
        case "lord_combust":
            return p.combust == bool(wanted)
        case "lord_with":
            return f.any_kind(f.joined(owner), wanted)
        case "lord_aspected_by":
            return f.any_kind(f.seen_by(owner), wanted)
        case "lord_aspects_own":
            return (p.sign == sign or f.sees(owner, sign)) == bool(wanted)
        case "lord_aspects_house":
            return f.sees(owner, (base + wanted - 1) % 12)
        case "occupant":
            return bool(chosen)
        case "aspected_by":
            return f.any_kind(f.aspecting(sign), wanted)
        case "not_aspected_by":
            return not f.any_kind(f.aspecting(sign), wanted)
        case "linked_planet":
            return f.any_kind([*inside, *f.aspecting(sign), owner], wanted)
        case "sav_below":
            return chart.sav_by_sign[sign] < wanted
        case "sav_at_least":
            return chart.sav_by_sign[sign] >= wanted
        case "lord_strength":
            return f.strength_is(owner, wanted)
        case "lord_defeated_in_war":
            bala = chart.shadbala.get(owner)
            return bool(bala and bala.parts.get("yuddha", 0) < 0) == bool(wanted)
        case "lord_with_lord_of":
            lords = {SIGN_LORDS[(base + h - 1) % 12] for h in _list(wanted)}
            return bool(set(f.joined(owner)) & lords)
        case "lord_vaisheshikamsa":
            return charts.vaisheshikamsa(chart, owner) >= charts.VAISHESHIKAMSA[wanted]
        case "lord_ishta_gt_kashta":
            if owner not in f.ashta:
                return None
            ishta, kashta = f.ashta[owner]
            return (ishta > kashta) == bool(wanted)
        case "lord_with_or_aspected_by":
            amk = chart.jaimini.karakas["amatyakaraka"]
            who = {"amk": amk, "amk_dispositor": SIGN_LORDS[chart.planets[amk].sign]}
            near = {*f.joined(owner), *f.seen_by(owner)}
            return any(who.get(x, x) in near or who.get(x, x) == owner for x in _list(wanted))
        case "eleventh_lord_from_second_lord":
            second, eleventh = SIGN_LORDS[(base + 1) % 12], SIGN_LORDS[(base + 10) % 12]
            return (chart.planets[eleventh].sign - chart.planets[second].sign) % 12 + 1 in _list(wanted)
        case "occupant_not_lord_of":
            return any(not f.owns(x, base) & set(_list(wanted)) for x in chosen)
        case "occupant_lord_of":
            return any(f.owns(x, base) & set(_list(wanted)) for x in chosen)
        case "occupant_avastha":
            return any(f.avasthas(x) & set(_list(wanted)) for x in chosen)
        case "occupant_strength":
            return any(f.strength_is(x, wanted) for x in chosen)
        case "empty_or_benefic":
            return all(x in f.benefics for x in inside) == bool(wanted)
        case "lord_aspected_by_lord_of":
            other = SIGN_LORDS[(base + wanted - 1) % 12]
            return other != owner and f.sees(other, p.sign)
        case "no_benefic_link":
            return (not set(links(chart, owner)) & f.benefics) == bool(wanted)
        case "functional":
            return _functional(f, owner, wanted)
        case "linked":
            return f.any_kind([*inside, *f.aspecting(sign)], wanted)
    return None


def _functional(f: Facts, planet: str, wanted) -> bool | None:
    if not f.timed:
        return None
    role = f.functional[planet]
    return bool({role["role"], "maraka" if role["maraka"] else role["role"]} & set(_list(wanted)))


def _planet_atom(f: Facts, key: str, wanted, node: dict, scope: Scope) -> bool | None:
    chart, name = f.chart, scope.planet
    p = chart.planets[name]
    base = f.base(scope.origin)
    d9 = chart.vargas["D9"]
    match key:
        case "in_house":
            return None if base is None else f.house_of(name, base) in _list(wanted)
        case "in_sign":
            return p.sign in [_sign(x) for x in _list(wanted)]
        case "dignity":
            return _dig(p.dignity, wanted)
        case "not_dignity":
            return not _dig(p.dignity, wanted)
        case "dignity_d9":
            return _dig(dignity(name, d9[name]), wanted)
        case "combust":
            return p.combust == bool(wanted)
        case "avastha":
            return bool(f.avasthas(name) & set(_list(wanted)))
        case "strength":
            return f.strength_is(name, wanted)
        case "with_planet" | "planet_with":
            return f.any_kind(f.joined(name), wanted)
        case "aspected_by":
            return f.any_kind(f.seen_by(name), wanted)
        case "linked":
            return f.any_kind([*f.joined(name), *f.seen_by(name)], wanted)
        case "planet_rules":
            return None if base is None else bool(f.owns(name, base) & set(_list(wanted)))
        case "with_debilitated":
            return any(chart.planets[x].dignity == "debilitated" for x in f.joined(name)) == bool(wanted)
        case "d9_house_occupant":
            if not f.timed:
                return None
            sign = (d9["lagna"] + wanted["house"] - 1) % 12
            return f.any_kind([x for x in chart.planets if d9[x] == sign], wanted["planet"])
        case "aspects_house":
            return None if base is None else f.sees(name, (base + wanted - 1) % 12)
        case "in_kendra_from":
            origins = [f.base(o) for o in _list(wanted)]
            found = any(b is not None and (p.sign - b) % 3 == 0 for b in origins)
            return True if found else None if None in origins else False
        case "vargottama":
            return (p.sign == d9[name]) == bool(wanted)
        case "aspected_by_count":
            return _compare(len(f.seen_by(name)), wanted)
        case "with_lord_of":
            if base is None:
                return None
            lords = {SIGN_LORDS[(base + h - 1) % 12] for h in _list(wanted)} - {name}
            return bool(set(f.joined(name)) & lords)
        case "house_from_sun":
            return (p.sign - chart.planets["sun"].sign) % 12 + 1 in _list(wanted)
        case "functional":
            return _functional(f, name, wanted)
    return None


def _argala_target(f: Facts, on) -> int:
    lagna = f.chart.lagna.sign
    if on in ("al", "al7"):  # the Arudha Lagna, and the seventh from it
        return (f.chart.jaimini.arudhas[1] + (6 if on == "al7" else 0)) % 12
    return lagna if on == "lagna" else (lagna + on - 1) % 12


def _point_atom(f: Facts, key: str, wanted, node: dict, scope: Scope) -> bool | None:
    point = scope.point
    start = f.point_sign(point)
    if start is None:
        return None
    if scope.from_point:  # where the point itself falls, counted from another pada
        other = f.point_sign(scope.from_point)
        if key == "from_house":
            return None if other is None else (start - other) % 12 + 1 in _list(wanted)
    signs = f.signs(point)
    sign = (start + scope.from_house - 1) % 12
    inside = f.occupants(sign, signs)
    chosen = [x for x in inside if f.is_kind(x, node["has"])] if "has" in node else inside
    match key:
        case "has":
            return bool(chosen)
        case "linked":
            return f.any_kind([*inside, *f.aspecting(sign, signs)], wanted)
        case "aspected_by":
            return f.any_kind(f.aspecting(sign, signs), wanted)
        case "no_aspect":
            return (not f.aspecting(sign, signs)) == bool(wanted)
        case "occupant_dignity":
            sky = f.chart.planets
            return any(_dig(dignity(x, sign, None if point == "karakamsha_d9" else sky[x].degree), wanted)
                       for x in chosen)  # fmt: skip
        case "with_nature":
            named = set(_list(node.get("has", [])))
            return f.any_kind([x for x in inside if x not in named], wanted)
        case "argala":
            return bool(charts.argala(signs, sign))
        case "in_sign":
            return sign in [_sign(x) for x in _list(wanted)]
    return None


def _dasha_atom(f: Facts, key: str, wanted, node: dict) -> bool | None:
    if key == "moon_waxing":
        moon, sun = f.chart.planets["moon"].longitude, f.chart.planets["sun"].longitude
        return ((moon - sun) % 360 < 180) == bool(wanted)
    if f.md is None or key in ("transit", "bav_high", "bav_low"):
        return None  # transit results are not judged here (B450)
    chart, md, ad = f.chart, f.md, f.ad
    major, sub = chart.planets[md], chart.planets[ad]
    needs_houses = key in ("md_in_house", "md_rules_house", "md_with_lord_of", "md_aspected_by_trikona_lord",
                           "md_lord_of", "md_lord_strength", "ad_house_from_lagna", "ad_with_lord_of",
                           "ad_with_lagna_lord", "ad_with_yogakaraka", "ad_rules_house")  # fmt: skip
    if needs_houses and not f.timed:
        return None
    base = chart.houses[0].sign
    match key:
        case "md":
            return md in _list(wanted)
        case "ad":
            return ad in _list(wanted)
        case "md_start":
            return (md == ad) == bool(wanted)
        case "md_in_house":
            return f.house_of(md) in _list(wanted)
        case "md_dignity":
            return _dig(major.dignity, wanted)
        case "md_combust":
            return major.combust == bool(wanted)
        case "md_with":
            return f.any_kind(f.joined(md), wanted)
        case "md_rules_house" | "md_lord_of":
            return bool(f.owns(md, base) & set(_list(wanted)))
        case "md_lord_strength":
            return f.strength_is(md, wanted)
        case "md_with_lord_of":
            return bool(set(f.joined(md)) & ({f.owner(h) for h in _list(wanted)} - {md}))
        case "md_aspected_by_trikona_lord":
            return bool(set(f.seen_by(md)) & {f.owner(5), f.owner(9)}) == bool(wanted)
        case "ad_house_from_lagna":
            return f.house_of(ad) in _list(wanted)
        case "ad_house_from_md" | "ad_from_md":
            return (sub.sign - major.sign) % 12 + 1 in _list(wanted)
        case "ad_with":
            return f.any_kind(f.joined(ad), wanted)
        case "ad_aspected_by":
            return f.any_kind(f.seen_by(ad), wanted)
        case "ad_with_lord_of":
            return bool(set(f.joined(ad)) & ({f.owner(h) for h in _list(wanted)} - {ad}))
        case "ad_in_sign":
            return sub.sign in [_sign(x) for x in _list(wanted)]
        case "ad_dignity":
            return _dig(sub.dignity, wanted)
        case "ad_strength":
            return f.strength_is(ad, wanted)
        case "ad_with_benefic" | "ad_with_malefic":
            kind = key.removeprefix("ad_with_")
            return f.any_kind(links(chart, ad), kind) == bool(wanted)
        case "ad_with_lagna_lord":
            owner = f.owner(1)
            return (owner == ad or owner in links(chart, ad)) == bool(wanted)
        case "ad_with_yogakaraka":
            stars = {p for p, r in f.functional.items() if r["role"] == "yogakaraka"}
            return bool(stars & ({ad, *links(chart, ad)})) == bool(wanted)
        case "ad_rules_house":
            return bool(f.owns(ad, base) & set(_list(wanted)))
    return None


@dataclass
class Part:
    """One condition of the top level: its id, whether it holds, and whether it states an absence."""

    id: str
    value: bool | None
    negative: bool = False


def _all(parts: list[Part]) -> bool | None:
    values = [p.value for p in parts]
    return False if False in values else None if None in values or not values else True


def _any(parts: list[Part]) -> bool | None:
    values = [p.value for p in parts]
    return True if True in values else None if None in values else False


def _rank(parts: list[Part]) -> tuple:
    return (_all(parts) is True, sum(p.value is True and not p.negative for p in parts),
            sum(p.value is True for p in parts))  # fmt: skip


def _scopes(node: dict, scope: Scope, f: Facts):
    """Every way of choosing the subject a mapping speaks of (a list is any of)."""
    axes = []
    for key, name in (("house", "house"), ("planet", "planet"), ("point", "point"), ("from", "origin"),
                      ("argala_on", "argala_on")):  # fmt: skip
        if key in node:
            axes.append([(name, v) for v in _list(node[key])])
    if "karaka" in node:
        karakas = f.chart.jaimini.karakas
        axes.append([("planet", karakas[_KARAKA[k]]) for k in _list(node["karaka"])])
    if "from_house" in node and "from_point" not in node:
        axes.append([("from_house", v) for v in _list(node["from_house"])])
    if "from_point" in node:
        axes.append([("from_point", node["from_point"])])
    for chosen in itertools.product(*axes):
        yield replace(scope, **dict(chosen))


def _parts(node: dict, scope: Scope, f: Facts) -> list[Part]:
    """The top-level conditions of a mapping, for the subject that meets the most of them."""
    best: list[Part] | None = None
    for here in _scopes(node, scope, f):
        parts = _atoms(node, here, f)
        if best is None or _rank(parts) > _rank(best):
            best = parts
    return best or []


def _label(scope: Scope) -> str:
    out = []
    if scope.origin != "lagna":
        out.append(f"from.{scope.origin}")
    if scope.point:
        out.append(f"{scope.point}.{scope.from_house}")
    if scope.house:
        out.append(f"house.{scope.house}")
    if scope.planet:
        out.append(scope.planet)
    if scope.argala_on is not None:
        out.append(f"argala_on.{scope.argala_on}")
    return ".".join(out) or "chart"


def _atoms(node: dict, scope: Scope, f: Facts) -> list[Part]:
    out: list[Part] = []
    label = f"c.career.{_label(scope)}"

    def add(key: str, wanted, value: bool | None) -> None:
        negative = (wanted is False or key.startswith("no") or key in ("empty_or_benefic",))
        out.append(Part(f"{label}.{key}.{_slug(wanted)}", value, negative))

    for key, wanted in node.items():
        if key in SELECTORS or key in MODIFIERS or key in COMBINE:
            continue
        if key in ("moon_waxing",) or key in _DASHA:
            add(key, wanted, _dasha_atom(f, key, wanted, node))
        elif key in _CHART:
            add(key, wanted, _chart_atom(f, key, wanted, node, scope))
        elif key == "in_house" and "lords_joined" in node:
            continue  # read with lords_joined
        elif scope.point and key in (*_POINT, *_EITHER, "in_sign"):
            add(key, wanted, _point_atom(f, key, wanted, node, scope))
        elif scope.point and key == "in_house":  # where the point falls, from another pada or the lagna
            start = f.point_sign(scope.point)
            other = f.point_sign(node["point_from"]) if "point_from" in node else f.base("lagna")
            add(key, wanted, None if start is None or other is None else (start - other) % 12 + 1 in _list(wanted))
        elif key == "argala" and scope.argala_on is not None:
            value = bool(charts.argala(f.signs(), _argala_target(f, scope.argala_on))) if f.timed else None
            add(key, wanted, value)
        elif scope.house and key in (*_HOUSE, *_EITHER):
            add(key, wanted, _house_atom(f, key, wanted, node, scope))
        elif scope.planet and key in (*_PLANET, *_EITHER):
            add(key, wanted, _planet_atom(f, key, wanted, node, scope))
        else:
            add(key, wanted, None)  # unknown, or without the subject it needs
    if scope.point and "from_point" in node:
        add("from_house", node["from_house"], _point_atom(f, "from_house", node["from_house"], node, scope))
    if scope.planet and "karaka" in node and len(out) == 0:
        add("karaka", node["karaka"], True)
    for sub in _list(node.get("all", [])):
        out += _parts(sub, scope, f)
    if "also" in node:
        out += _parts(node["also"], Scope(), f)
    if "any" in node:
        choices = [_parts(sub, scope, f) for sub in node["any"]]
        values = [Part("", _all(c)) for c in choices]
        value = _any(values)
        held = next((c for c in choices if _all(c) is True), None)
        ident = "+".join(p.id for p in held) if held else f"{label}.any.{_slug(node['any'])}"
        out.append(Part(ident, value))
    if "not" in node:
        inner = _all(_parts(node["not"], scope, f))
        out.append(Part(f"{label}.not.{_slug(node['not'])}", None if inner is None else not inner, True))
    return out


def evaluate(rule: dict, facts: Facts) -> tuple[str, list[str], list[str]]:
    """(status, ids of the conditions that hold, ids of those that do not or cannot be known)."""
    when = rule.get("when") or {}
    if is_definition(rule) or set(_walk(when)) - KNOWN:
        return "not", [], []
    parts = _parts(when, Scope(), facts)
    held = [p.id for p in parts if p.value is True]
    failed = [p.id for p in parts if p.value is not True]
    value = _all(parts)
    if value is True:
        return "met", held, failed
    # partly: something positive holds and everything else is known; of a period rule only within its own periods
    near = all(p.value is not None for p in parts) and any(p.value is True and not p.negative for p in parts)
    if near and all(p.value is True for p in parts if ".chart.md." in p.id or ".chart.ad." in p.id):
        return "partly", held, failed
    return "not", held, failed
