"""The condition vocabulary of docs/modules/depth.md and the association facts it needs."""

from engine.constants import SIGN_LORDS
from engine.models import Chart
from engine.positions import aspected_signs
from engine.shadbala import benefics

KENDRAS, TRIKONAS, UPACHAYAS, DUSTHANAS = (1, 4, 7, 10), (1, 5, 9), (3, 6, 10, 11), (6, 8, 12)


def _values(x) -> list:
    return list(x) if isinstance(x, (list, tuple, set)) else [x]


def matches(rule_when: dict, facts: dict) -> bool:
    """Every key of `when` must hold. A list in the rule means any of; a list in the facts (the houses a planet
    rules) holds if any one of them is wanted. A fact that is not known never matches."""
    for key, wanted in (rule_when or {}).items():
        have = facts.get(key)
        if have is None or not set(_values(have)) & set(_values(wanted)):
            return False
    return True


def natural_benefics(chart: Chart) -> set[str]:
    """BPHS ch. 3: Jupiter, Venus, the waxing Moon and an unafflicted Mercury."""
    return benefics(chart.planets, {name: p.sign for name, p in chart.planets.items()})


def moon_waxing(chart: Chart) -> bool:
    return (chart.planets["moon"].longitude - chart.planets["sun"].longitude) % 360 < 180


def aspects(chart: Chart, planet: str, sign: int) -> bool:
    return sign in aspected_signs(planet, chart.planets[planet].sign)


def links(chart: Chart, planet: str) -> list[str]:
    """The planets joined with (same sign) or aspecting the planet."""
    sign = chart.planets[planet].sign
    return [n for n, p in chart.planets.items() if n != planet and (p.sign == sign or aspects(chart, n, sign))]


def associated(chart: Chart, a: str, b: str) -> bool:
    """Joined, or either one aspecting the other."""
    return a != b and (b in links(chart, a) or a in links(chart, b))


def lord(chart: Chart, house: int) -> str:
    return SIGN_LORDS[chart.houses[house - 1].sign]


def yogakarakas(chart: Chart) -> set[str]:
    """A planet ruling both a kendra (4, 7, 10) and a trikona (5, 9). BPHS ch. 34."""
    return {
        name
        for name, p in chart.planets.items()
        if set(p.lord_of) & {4, 7, 10} and set(p.lord_of) & {5, 9}
    }


def house_types(house: int) -> list[str]:
    groups = {"kendra": KENDRAS, "trikona": TRIKONAS, "upachaya": UPACHAYAS, "dusthana": DUSTHANAS}
    return [name for name, houses in groups.items() if house in houses]
