"""Evaluators for rules.yaml. A rule gives the numbers and the source; an evaluator gives the logic of its kind."""

from collections.abc import Callable
from functools import lru_cache
from pathlib import Path

import yaml

from engine.constants import EXALTATION, SEVEN, SIGN_LORDS
from engine.models import Planet, Yoga
from engine.positions import aspected_signs

STARS = ["mars", "mercury", "jupiter", "venus", "saturn"]


@lru_cache(maxsize=1)
def load_rules() -> list[dict]:
    return yaml.safe_load((Path(__file__).parent / "rules.yaml").read_text(encoding="utf-8"))


class Context:
    def __init__(self, planets: dict[str, Planet], lagna_sign: int) -> None:
        self.planets, self.lagna = planets, lagna_sign

    def sign(self, planet: str) -> int:
        return self.planets[planet].sign

    def house(self, planet: str, base: int | None = None) -> int:
        return (self.sign(planet) - (self.lagna if base is None else base)) % 12 + 1

    def lord(self, house: int) -> str:
        return SIGN_LORDS[(self.lagna + house - 1) % 12]

    def linked(self, a: str, b: str) -> str | None:
        """BPHS ch. 34: conjunction, mutual aspect or exchange of signs."""
        sa, sb = self.sign(a), self.sign(b)
        if sa == sb:
            return "conjunction"
        if SIGN_LORDS[sa] == b and SIGN_LORDS[sb] == a:
            return "exchange"
        if sb in aspected_signs(a, sa) and sa in aspected_signs(b, sb):
            return "mutual_aspect"
        return None

    def weakened(self, planet: str, reasons: list[str]) -> str | None:
        p = self.planets[planet]
        if "combust" in reasons and p.combust:
            return "combust"
        return p.dignity if p.dignity in reasons else None


def _yoga(rule: dict, status: str, planets=(), houses=(), detail: str = "") -> Yoga:
    return Yoga(
        id=rule["id"], name_key=rule["name_key"], source=rule["source"], status=status,
        planets=list(dict.fromkeys(planets)), houses=sorted(set(houses)), detail=detail,
    )  # fmt: skip


def _lord_link(rule: dict, c: Context) -> list[Yoga]:
    found: dict[tuple[str, ...], Yoga] = {}
    for a in rule["a"]:
        for b in rule["b"]:
            if [a, b] in rule["exclude_pairs"] or a == b:
                continue
            la, lb = c.lord(a), c.lord(b)
            if la == lb:
                # One planet ruling both a kendra and a trikona is a yogakaraka (BPHS ch. 34).
                if rule["id"] != "raja_kendra_trikona" or 1 in (a, b):
                    continue
                link, houses = "yogakaraka", {a, b}
            else:
                link, houses = c.linked(la, lb), {a, b}
            if not link:
                continue
            key = tuple(sorted({la, lb}))
            if key in found:
                found[key].houses = sorted(set(found[key].houses) | houses)
            else:
                found[key] = _yoga(rule, "present", (la, lb), houses, link)
    return list(found.values())


def _mahapurusha(rule: dict, c: Context) -> list[Yoga]:
    p = rule["planet"]
    if c.planets[p].dignity not in ("own", "exalted", "moolatrikona"):
        return []
    refs = [name for name, base in (("lagna", c.lagna), ("moon", c.sign("moon"))) if c.house(p, base) in rule["kendra"]]
    return [_yoga(rule, "present", [p], [c.house(p)], "+".join(refs))] if refs else []


def _kendra_from(rule: dict, c: Context) -> list[Yoga]:
    p, ref = rule["planet"], rule["reference"]
    if c.house(p, c.sign(ref)) not in rule["houses"]:
        return []
    weak = c.weakened(p, rule["cancelled_by"])
    return [_yoga(rule, "cancelled" if weak else "present", [p, ref], [c.house(p), c.house(ref)], weak or "")]


def _conjunction(rule: dict, c: Context) -> list[Yoga]:
    ps = rule["planets"]
    if len({c.sign(p) for p in ps}) > 1:
        return []
    weak = next((w for p in ps if p != "sun" and (w := c.weakened(p, rule["cancelled_by"]))), None)
    return [_yoga(rule, "cancelled" if weak else "present", ps, [c.house(ps[0])], weak or "")]


def _neecha_bhanga(rule: dict, c: Context) -> list[Yoga]:
    out = []
    for p in SEVEN:
        if c.planets[p].dignity != "debilitated":
            continue
        sign = c.sign(p)
        helpers = {"dispositor": SIGN_LORDS[sign]}
        helpers["exaltation_lord"] = SIGN_LORDS[EXALTATION[p][0]]
        exalted_here = next((q for q in SEVEN if EXALTATION[q][0] == sign), None)
        if exalted_here:
            helpers["planet_exalted_here"] = exalted_here
        for reason, q in helpers.items():
            in_kendra = any(c.house(q, base) in rule["kendra"] for base in (c.lagna, c.sign("moon")))
            if q != p and in_kendra:
                out.append(_yoga(rule, "present", [p, q], [c.house(p)], reason))
                break
        else:
            lord = SIGN_LORDS[sign]
            if sign in aspected_signs(lord, c.sign(lord)):
                out.append(_yoga(rule, "present", [p, lord], [c.house(p)], "aspected_by_dispositor"))
    return out


def _dusthana_lords(rule: dict, c: Context) -> list[Yoga]:
    out = []
    for h in rule["houses"]:
        lord = c.lord(h)
        if c.house(lord) in rule["houses"]:
            out.append(_yoga(rule, "present", [lord], [h, c.house(lord)], {6: "harsha", 8: "sarala", 12: "vimala"}[h]))
    return out


def _exchange(rule: dict, c: Context) -> list[Yoga]:
    out = []
    for a in range(1, 13):
        for b in range(a + 1, 13):
            la, lb = c.lord(a), c.lord(b)
            if la != lb and c.house(la) == b and c.house(lb) == a:
                pair = {a, b}
                kind = "dainya" if pair & set(rule["dainya"]) else "khala" if pair & set(rule["khala"]) else "maha"
                out.append(_yoga(rule, "present", [la, lb], pair, kind))
    return out


def _kemadruma(rule: dict, c: Context) -> list[Yoga]:
    moon = c.sign("moon")
    if any(c.house(p, moon) in rule["flank"] for p in STARS):
        return []
    # Cancelled when a star planet stands in a kendra from the lagna or with / in a kendra from the Moon.
    helper = next((p for p in STARS if c.house(p) in rule["kendra"] or c.house(p, moon) in rule["kendra"]), None)
    planets = ["moon", helper] if helper else ["moon"]
    return [_yoga(rule, "cancelled" if helper else "present", planets, [c.house("moon")], "")]


KINDS: dict[str, Callable[[dict, Context], list[Yoga]]] = {
    "lord_link": _lord_link, "mahapurusha": _mahapurusha, "kendra_from": _kendra_from,
    "conjunction": _conjunction, "neecha_bhanga": _neecha_bhanga, "dusthana_lords": _dusthana_lords,
    "exchange": _exchange, "kemadruma": _kemadruma,
}  # fmt: skip


def evaluate_yogas(planets: dict[str, Planet], lagna_sign: int) -> list[Yoga]:
    """Every rule gives at least one entry, so absence is visible too."""
    context, out = Context(planets, lagna_sign), []
    for rule in load_rules():
        out += KINDS[rule["kind"]](rule, context) or [_yoga(rule, "absent")]
    return out
