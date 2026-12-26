"""Whole-chart combinations the rule records name: argala, avasthas, nabhasa and dhana patterns, the yogas beside
the Moon and the Sun, and the Vaisheshikamsa grade. The patterns come from content/rules_career/definitions.yaml."""

from functools import lru_cache
from pathlib import Path

import yaml

from engine.constants import SEVEN, SIGN_LORDS, SIGNS
from engine.positions import aspected_signs, dignity, natural_relation

DEFINITIONS = Path(__file__).resolve().parents[2] / "content" / "rules_career" / "definitions.yaml"
ANGLES, PANAPHARAS, APOKLIMAS = (1, 4, 7, 10), (2, 5, 8, 11), (3, 6, 9, 12)
# BPHS ch. 31: a planet in these places from a point forms argala, checked from the paired place
ARGALA = ((2, 12), (4, 10), (11, 3), (5, 9))
DASAVARGA = ("D1", "D2", "D3", "D7", "D9", "D10", "D12", "D16", "D30", "D60")
VAISHESHIKAMSA = {"parijata": 2, "uttama": 3, "gopura": 4}


@lru_cache
def definitions() -> dict:
    return yaml.safe_load(DEFINITIONS.read_text(encoding="utf-8")) if DEFINITIONS.is_file() else {}


def argala(signs: dict[str, int], target: int) -> list[str]:
    """The planets forming an argala on a sign that is not obstructed (more planets than in the paired place)."""
    out: list[str] = []
    for place, counter in ARGALA:
        forming = [p for p, s in signs.items() if (s - target) % 12 + 1 == place]
        blocking = [p for p, s in signs.items() if (s - target) % 12 + 1 == counter]
        if len(forming) > len(blocking):
            out += forming
    return out


def jagradadi(planet: str, sign: int, degree: float) -> str:
    """BPHS ch. 45 v. 5: awake in own or exaltation sign, dreaming in a friend's or neutral one, else asleep."""
    d = dignity(planet, sign, degree)
    if d in ("own", "exalted", "moolatrikona"):
        return "jagrat"
    return "swapna" if d in ("friend", "neutral") else "sushupti"


def lajjitadi(chart, planet: str, benefics: set[str]) -> set[str]:
    """BPHS ch. 45 v. 11-18 (definitions.yaml avasthas), for the seven planets."""
    p = chart.planets[planet]
    with_ = {n for n, x in chart.planets.items() if n != planet and x.sign == p.sign}
    seen = {n for n, x in chart.planets.items() if n != planet and p.sign in aspected_signs(n, x.sign)}
    enemies = {n for n in SEVEN if n != planet and natural_relation(planet, n) == -1}
    out = set()
    fifth = (p.sign - chart.houses[0].sign) % 12 + 1 == 5
    if fifth and not chart.time_dependent and with_ & {"rahu", "ketu", "sun", "saturn", "mars"}:
        out.add("lajjita")
    if p.dignity in ("exalted", "moolatrikona"):
        out.add("garvita")
    if p.dignity == "enemy" or (with_ | seen) & enemies or "saturn" in with_:
        out.add("kshudhita")
    if p.sign % 4 == 3 and seen - benefics and not seen & benefics:  # Cancer, Scorpio, Pisces
        out.add("trushita")
    if p.dignity == "friend" or (with_ | seen) & benefics or "jupiter" in with_:
        out.add("mudita")
    if "sun" in with_ and ((with_ | seen) - benefics - {"sun"} or seen & enemies):
        out.add("kshobhita")
    return out


def vaisheshikamsa(chart, planet: str) -> int:
    """In how many of the ten divisions the planet holds its own or exaltation sign (BPHS ch. 6)."""
    return sum(
        SIGN_LORDS[chart.vargas[d][planet]] == planet or dignity(planet, chart.vargas[d][planet]) == "exalted"
        for d in DASAVARGA
    )


def nabhasa(chart, name: str, benefics: set[str]) -> bool | None:
    """BPHS ch. 35 v. 7-17, the seven planets. The house patterns need the birth time."""
    signs = [chart.planets[p].sign for p in SEVEN]
    modes = {s % 3 for s in signs}
    by_sign = {"rajju": modes == {0}, "musala": modes == {1}, "nala": modes == {2},
               "chakra": all(s % 2 == 0 for s in signs), "samudra": all(s % 2 == 1 for s in signs)}  # fmt: skip
    counts = {"gola": 1, "yuga": 2, "sula": 3, "kedara": 4, "pasha": 5, "damini": 6}
    if name in ("chakra", "samudra"):  # the text speaks of odd and even houses
        if chart.time_dependent:
            return None
        return all((s - chart.lagna.sign) % 12 % 2 == (name == "samudra") for s in signs)
    if name in by_sign:
        return by_sign[name]
    if name in counts:
        if len(set(signs)) != counts[name]:
            return False
        others = [n for n in definitions()["nabhasa"]["patterns"] if n not in counts]
        found = [nabhasa(chart, n, benefics) for n in others]
        return None if None in found else not any(found)
    if chart.time_dependent:
        return None
    house = {p: (chart.planets[p].sign - chart.lagna.sign) % 12 + 1 for p in SEVEN}
    houses = set(house.values())

    def angles(kind: set[str]) -> bool:
        return len({house[p] for p in SEVEN if p in kind} & set(ANGLES)) == 3

    def run(start: int, length: int) -> bool:
        return houses <= {(start + i - 1) % 12 + 1 for i in range(length)}

    match name:
        case "maal":
            return angles(benefics)
        case "sarpa":
            return angles(set(SEVEN) - benefics)
        case "gada":
            return any(houses == {a, (a + 3 - 1) % 12 + 1} for a in ANGLES)
        case "sakata":
            return houses <= {1, 7}
        case "vihaga":
            return houses <= {4, 10}
        case "hala":
            return any(houses <= {a, a + 4, a + 8} for a in (2, 3, 4))
        case "kamala":
            return houses <= set(ANGLES)
        case "vapi":
            return houses <= set(PANAPHARAS) or houses <= set(APOKLIMAS)
        case "shara":
            return run(4, 4)
        case "shakti":
            return run(7, 4)
        case "danda":
            return run(10, 4)
        case "nauka":
            return houses == set(range(1, 8))
    return None


def dhana_pattern(chart, name: str) -> bool | None:
    """BPHS ch. 41 (definitions.yaml dhana_patterns)."""
    if chart.time_dependent:
        return None
    lagna = chart.lagna.sign
    signs = {p: x.sign for p, x in chart.planets.items()}
    for alt in definitions().get("dhana_patterns", {}).get(name, {}).get("any", []):
        if name == "fifth_eleventh":
            fifth, eleventh = (lagna + 4) % 12, (lagna + 10) % 12
            if (SIGNS[fifth] in alt["fifth_sign"] and all(signs[p] == fifth for p in alt["in_5"])
                    and any(signs[p] == eleventh for p in alt["in_11"])):  # fmt: skip
                return True
        else:
            planet = alt["planet"]
            here = signs[planet]
            if SIGNS[lagna] in alt["lagna"] and here == lagna and SIGN_LORDS[lagna] == planet and all(
                signs[q] == here or here in aspected_signs(q, signs[q]) for q in alt["with"]
            ):
                return True
    return False
