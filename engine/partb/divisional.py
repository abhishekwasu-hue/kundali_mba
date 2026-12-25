"""B4: what there is to read in the D9 (Navamsa) and D10 (Dasamsa). BPHS ch. 6-7."""

from pydantic import BaseModel

from engine.constants import PLANETS, SIGN_LORDS
from engine.models import Chart
from engine.partb.day import positions_over, stable, unknown_time
from engine.positions import dignity
from engine.vargas import varga_sign

RANK = {"debilitated": 0, "enemy": 1, "neutral": 2, "friend": 3, "own": 4, "moolatrikona": 5, "exalted": 6}
KENDRA = (1, 4, 7, 10)


class VargaPlanet(BaseModel):
    planet: str
    sign: int
    dignity: str
    house: int | None  # from the divisional lagna
    d1_dignity: str | None
    change: str | None  # "better" | "same" | "weaker" than in the birth chart


class VargaReading(BaseModel):
    division: int
    lagna: int | None
    lagna_lord: str | None
    lagna_lord_house: int | None
    planets: list[VargaPlanet]  # without a birth time, only those whose sign holds all day
    kendra_planets: list[str]
    tenth_lord: str | None = None  # D10 only
    tenth_lord_house: int | None = None
    d1_tenth_lord: str | None = None
    d1_tenth_lord_house: int | None = None


class Divisional(BaseModel):
    d9: VargaReading
    d10: VargaReading
    vargottama: list[str]  # same sign in D1 and D9; "lagna" included when known


def _reading(chart: Chart, division: int, positions: list) -> VargaReading:
    lagna = None if unknown_time(chart) else chart.vargas[f"D{division}"]["lagna"]

    def house(sign: int) -> int | None:
        return None if lagna is None else (sign - lagna) % 12 + 1

    rows = []
    for name in PLANETS:
        sign = stable([varga_sign(p[name].longitude, division) for p in positions])
        if sign is None:
            continue
        here = dignity(name, sign)
        d1 = chart.planets[name].dignity
        if unknown_time(chart):
            d1 = stable([dignity(name, int(p[name].longitude // 30), p[name].longitude % 30) for p in positions])
        change = None
        if d1 is not None:
            change = "better" if RANK[here] > RANK[d1] else "weaker" if RANK[here] < RANK[d1] else "same"
        rows.append(VargaPlanet(planet=name, sign=sign, dignity=here, house=house(sign), d1_dignity=d1, change=change))
    by_name = {r.planet: r for r in rows}
    lord = None if lagna is None else SIGN_LORDS[lagna]
    out = VargaReading(
        division=division,
        lagna=lagna,
        lagna_lord=lord,
        lagna_lord_house=by_name[lord].house if lord in by_name else None,
        planets=rows,
        kendra_planets=[r.planet for r in rows if r.house in KENDRA],
    )
    if division == 10 and lagna is not None:
        tenth = SIGN_LORDS[(lagna + 9) % 12]
        d1_tenth = SIGN_LORDS[(chart.lagna.sign + 9) % 12]
        out.tenth_lord, out.tenth_lord_house = tenth, by_name[tenth].house
        out.d1_tenth_lord, out.d1_tenth_lord_house = d1_tenth, by_name[d1_tenth].house
    return out


def divisional(chart: Chart) -> Divisional:
    positions = positions_over(chart)
    vargottama = [
        name
        for name in PLANETS
        if stable([varga_sign(p[name].longitude, 9) == int(p[name].longitude // 30) for p in positions])
    ]
    if not unknown_time(chart) and chart.vargas["D9"]["lagna"] == chart.lagna.sign:
        vargottama.insert(0, "lagna")
    return Divisional(d9=_reading(chart, 9, positions), d10=_reading(chart, 10, positions), vargottama=vargottama)
