"""Write tests/golden/part_b.json: the expected inputs of the Part B computations from the Swiss Ephemeris and
PyJHora (AGPL), used as black boxes. Run only in the oracle virtualenv:
SE_EPHE_PATH=<folder with *.se1> python tests/golden/generate_part_b.py"""

import json
import os
import random
from pathlib import Path

import swisseph as swe
from jhora import const, utils
from jhora.horoscope.chart import charts, dosha
from jhora.horoscope.match import compatibility
from jhora.panchanga import drik

HERE = Path(__file__).parent
BODIES = {
    "sun": swe.SUN, "moon": swe.MOON, "mars": swe.MARS, "mercury": swe.MERCURY, "jupiter": swe.JUPITER,
    "venus": swe.VENUS, "saturn": swe.SATURN, "rahu": swe.MEAN_NODE,
}  # fmt: skip
NAMES = ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu"]
# date, local time, UTC offset hours, latitude, longitude. The first rows sit at awkward places on purpose.
CURATED = [
    ("1990-06-21", "05:55", 5.5, 18.52, 73.86), ("1990-06-21", "06:05", 5.5, 18.52, 73.86),
    ("1985-12-31", "00:01", 5.5, 18.52, 73.86), ("1985-12-31", "23:59", 5.5, 28.61, 77.21),
    ("2001-03-20", "18:45", 5.5, 19.07, 72.88), ("1975-06-20", "02:30", 1.0, 66.0, 14.0),
    ("2010-12-22", "11:00", 2.0, 65.5, 25.5), ("1962-02-04", "17:30", 5.5, 13.08, 80.27),
    ("1947-08-15", "00:00", 5.5, 28.61, 77.21), ("2024-05-05", "12:00", -3.0, -54.8, -68.3),
]  # fmt: skip


def cases() -> list[tuple]:
    rng = random.Random(10)
    out = list(CURATED)
    while len(out) < 60:
        date = f"{rng.randint(1900, 2050)}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}"
        clock = f"{rng.randint(0, 23):02d}:{rng.randint(0, 59):02d}"
        offset = rng.choice([-8.0, -5.0, 0.0, 1.0, 3.0, 5.5, 8.0, 10.0])
        out.append((date, clock, offset, round(rng.uniform(-60, 65), 2), round(offset * 15 + rng.uniform(-7, 7), 2)))
    return out


def longitudes(jd: float) -> dict:
    flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL | swe.FLG_TRUEPOS
    out = {name: swe.calc_ut(jd, code, flags)[0][0] for name, code in BODIES.items()}
    out["ketu"] = (out["rahu"] + 180) % 360
    return out


def ascendant(jd: float, lat: float, lon: float) -> float:
    return swe.houses_ex(jd, lat, lon, b"O", swe.FLG_SWIEPH | swe.FLG_SIDEREAL)[1][0]


def sun_event(jd: float, lat: float, lon: float, kind: int) -> float:
    return swe.rise_trans(jd, swe.SUN, kind | swe.BIT_HINDU_RISING, (lon, lat, 0), 0, 0, swe.FLG_SWIEPH)[1][0]


def row(case: tuple) -> dict:
    date, clock, offset, lat, lon = case
    year, month, day = map(int, date.split("-"))
    hour, minute = map(int, clock.split(":"))
    jd = swe.julday(year, month, day, hour + minute / 60 - offset)
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    at = longitudes(jd)
    # the last sunrise at or before the birth: its local date gives the Vedic weekday
    rises, start = [], jd - 2.2
    while (event := sun_event(start, lat, lon, swe.CALC_RISE)) <= jd:
        rises.append(event)
        start = event + 0.1
    rise = rises[-1]
    weekday = int(rise + offset / 24 + 1.5) % 7  # 0 = Sunday
    elongation = (at["moon"] - at["sun"]) % 360
    out = {
        "input": {"date": date, "time": clock, "offset": offset * 60, "lat": lat, "lon": lon},
        "longitudes": at,
        "weekday": weekday,
        "tithi": int(elongation // 12) + 1,
        "half_tithi": int(elongation // 6),
        "yoga": int((at["sun"] + at["moon"]) % 360 // (40 / 3)) + 1,
        "nakshatra": int(at["moon"] // (40 / 3)),
        "lagna": {str(m): ascendant(jd + m / 1440, lat, lon) for m in (-5, 0, 5)},
        "moon_around": {str(m): longitudes(jd + m / 1440)["moon"] for m in (-5, 5)},
        "sunrise_gap_minutes": (jd - rise) * 1440,
    }
    place = drik.Place("p", lat, lon, offset)
    local = utils.julian_day_number(drik.Date(year, month, day), (hour, minute, 0))
    for n in (9, 10):
        chart = charts.divisional_chart(local, place, n)[:10]
        out[f"d{n}"] = {("lagna" if k == const._ascendant_symbol else NAMES[k]): s for k, (s, _) in chart}
    rasi = charts.rasi_chart(local, place)[:10]
    houses = ["" for _ in range(12)]
    for k, (sign, _) in rasi:
        houses[sign] += ("" if not houses[sign] else "/") + str(k)
    out["kalsarpa_by_sign"] = bool(dosha.kala_sarpa(houses))
    out["mars_from_lagna_dosha"] = bool(
        dosha.manglik(rasi, include_lagna_house=True, include_2nd_house=True, apply_exceptions=False)[0]
    )
    return out


def main() -> None:
    swe.set_ephe_path(os.environ.get("SE_EPHE_PATH", ""))
    const.set_node_mode(False)
    drik.set_planet_list(set_rahu_ketu_as_true_nodes=False, include_western_planets=False)
    drik.set_ayanamsa_mode("LAHIRI")
    south = [compatibility.gana_south_deva, compatibility.gana_south_manushya, compatibility.gana_south_rakshasa]
    tables = {
        "yoni": [compatibility.yoni_categories[i].lower() for i in compatibility.yoni_mappings],
        "gana": [next(i for i, group in enumerate(south) if n in group) for n in range(1, 28)],
    }
    rows = [row(c) for c in cases()]
    (HERE / "part_b.json").write_text(json.dumps({"tables": tables, "rows": rows}, indent=1) + "\n")


if __name__ == "__main__":
    main()
