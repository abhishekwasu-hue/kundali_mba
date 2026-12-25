"""House scores and planet strength on a 0..1 scale. Weights live in weights.yaml.

Sources: BPHS ch. 72 (SAV), ch. 3 (dignity), ch. 24 (house lords in houses), ch. 26 (aspects), ch. 27 (Shadbala).
"""

from functools import lru_cache
from pathlib import Path

import yaml

from engine.constants import NATURAL_BENEFICS
from engine.models import Chart
from engine.positions import aspected_signs, dignity

HERE = Path(__file__).parent


@lru_cache(maxsize=1)
def config() -> dict:
    return yaml.safe_load((HERE / "weights.yaml").read_text(encoding="utf-8"))


def clamp(x: float) -> float:
    return min(1.0, max(0.0, x))


def scale(x: float, bounds: list[float]) -> float:
    return clamp((x - bounds[0]) / (bounds[1] - bounds[0]))


def reference_houses(chart: Chart):
    """(sign of house n, house of planet p, SAV of house n) counted from the lagna, or the Moon if time is unknown."""
    base = chart.moon_sign if chart.analysis_reference == "moon" else chart.lagna.sign

    def sign(n: int) -> int:
        return (base + n - 1) % 12

    def house(planet: str) -> int:
        return (chart.planets[planet].sign - base) % 12 + 1

    def sav(n: int) -> int:
        return chart.sav_by_sign[sign(n)]

    return sign, house, sav


def lord_of(chart: Chart, n: int) -> str:
    from engine.constants import SIGN_LORDS

    return SIGN_LORDS[reference_houses(chart)[0](n)]


def dignity_value(chart: Chart, planet: str, division: str = "D1") -> float:
    table = config()["dignity"]
    if division == "D1":
        d = chart.planets[planet].dignity
        if d == "debilitated" and any(
            y.id == "neecha_bhanga" and y.status == "present" and y.planets[0] == planet for y in chart.yogas
        ):
            return table["neecha_bhanga"]
        return table[d]
    return table[dignity(planet, chart.vargas[division][planet])]


def shadbala_value(chart: Chart, planet: str) -> float:
    if planet not in chart.shadbala:  # Rahu and Ketu have no Shadbala
        return 0.5
    return scale(chart.shadbala[planet].ratio, config()["shadbala_range"])


def planet_strength(chart: Chart, planet: str) -> float:
    """Without a birth time Shadbala and the navamsa change with the assumed hour: the sign placement alone counts."""
    if chart.time_dependent:
        return dignity_value(chart, planet)
    return (dignity_value(chart, planet) + shadbala_value(chart, planet) + dignity_value(chart, planet, "D9")) / 3


def placement_value(house: int, own_house: int) -> float:
    table = config()["placement"]
    if house == own_house:
        return table["self"]
    if house in (1, 4, 5, 7, 9, 10):
        return table["kendra_trikona"]
    if house in (2, 11):
        return table["wealth_gain"]
    return table["courage"] if house == 3 else table["dusthana"]


def influence(chart: Chart, n: int) -> float:
    w = config()["influence"]
    sign_of, _, _ = reference_houses(chart)
    target, lord = sign_of(n), lord_of(chart, n)
    value = w["base"]
    for name, p in chart.planets.items():
        benefic = name in NATURAL_BENEFICS
        if p.sign == target:
            if benefic:
                value += w["benefic_occupant"]
            else:
                value += w["malefic_upachaya"] if n in (3, 6, 10, 11) else w["malefic_occupant"]
        elif target in aspected_signs(name, p.sign):
            value += w["benefic_aspect"] if benefic else w["malefic_aspect"]
    lp = chart.planets[lord]
    if lp.sign == target or target in aspected_signs(lord, lp.sign):
        value += w["lord_present"]
    return clamp(value)


def house_components(chart: Chart, n: int) -> dict[str, float]:
    _, house, sav = reference_houses(chart)
    lord = lord_of(chart, n)
    parts = {
        "sav": scale(sav(n), config()["sav_range"]),
        "dignity": dignity_value(chart, lord),
        "placement": placement_value(house(lord), n),
        "shadbala": shadbala_value(chart, lord),
        "influence": influence(chart, n),
        "d9": dignity_value(chart, lord, "D9"),
    }
    if chart.time_dependent:  # both depend on the hour of birth
        del parts["shadbala"], parts["d9"]
    return parts


def house_score(chart: Chart, n: int) -> float:
    weights = config()["house_score"]
    parts = house_components(chart, n)
    return round(10 * sum(weights[k] * v for k, v in parts.items()) / sum(weights[k] for k in parts), 1)


def connected(chart: Chart, planet: str, houses: list[int]) -> bool:
    """A dasha lord activates a house it rules, occupies or aspects (BPHS ch. 46-47)."""
    sign_of, house, _ = reference_houses(chart)
    signs = {sign_of(n) for n in houses}
    p = chart.planets[planet]
    return (
        any(lord_of(chart, n) == planet for n in houses)
        or house(planet) in houses
        or bool(signs & set(aspected_signs(planet, p.sign)))
    )
