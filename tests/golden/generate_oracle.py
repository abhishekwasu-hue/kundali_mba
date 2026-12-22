"""Write tests/golden/oracle/*.json with PyJHora (AGPL). Run only in a separate virtualenv:

    uv venv oracle && uv pip install -r requirements-dev.txt
    python tests/golden/generate_oracle.py

PyJHora is used strictly as a black box: engine code is written from the classical texts, never from its source.
"""

import json
import sys
from importlib.metadata import version
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

from charts import _BORDER, CITIES, rows  # noqa: E402
from jhora import const, utils  # noqa: E402
from jhora.horoscope.chart import ashtakavarga, charts, strength  # noqa: E402
from jhora.horoscope.dhasa.graha import vimsottari  # noqa: E402
from jhora.panchanga import drik  # noqa: E402

NAMES = ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu"]
VARGAS = [2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60]
METHOD = {2: 2}  # the traditional Parashari hora (Leo and Cancer only)
BALAS = ["sthana", "kala", "dig", "cheshta", "naisargika", "drik", "total"]

const.set_node_mode(False)
# Vimshottari year of 365.25 days, the engine default (the oracle otherwise uses solar returns).
const.dhasa_year_duration_default = const.DHASA_YEAR_DURATION.MEAN_SIDEREAL_YEAR
const.sidereal_year = 365.25
drik.set_planet_list(set_rahu_ketu_as_true_nodes=False, include_western_planets=False)
drik.set_ayanamsa_mode("LAHIRI")


def border_times() -> None:
    """First whole minute after 08:00 whose lagna is within 0.6 degree of a sign border."""
    out = {}
    for d, city, offset in _BORDER:
        lat, lon = CITIES[city]
        place = drik.Place(city, lat, lon, offset / 60)
        for minute in range(8 * 60, 24 * 60):
            jd = utils.julian_day_number(drik.Date(*map(int, d.split("-"))), (minute // 60, minute % 60, 0))
            degree = drik.ascendant(jd, place)[1]
            if min(degree, 30 - degree) < 0.6:
                out[f"{d}_{city}"] = f"{minute // 60:02d}:{minute % 60:02d}"
                break
    (HERE / "border_times.json").write_text(json.dumps(out, indent=1) + "\n")


def expected(row: dict) -> dict:
    dob = drik.Date(*map(int, row["date"].split("-")))
    tob = (*map(int, row["time"].split(":")), 0)
    place = drik.Place(row["place"], row["lat"], row["lon"], row["offset"] / 60)
    jd = utils.julian_day_number(dob, tob)
    rasi = charts.rasi_chart(jd, place)[:10]

    def label(key):
        return "lagna" if key == const._ascendant_symbol else NAMES[key]

    longitudes = {label(k): s * 30 + deg for k, (s, deg) in rasi}
    stars = {k: list(drik.nakshatra_pada(v)[:2]) for k, v in longitudes.items()}
    vargas = {}
    for n in VARGAS:
        vargas[f"D{n}"] = {
            label(k): s for k, (s, _) in charts.divisional_chart(jd, place, n, chart_method=METHOD.get(n, 1))[:10]
        }
    _, periods = vimsottari.get_dhasa_antardhasa(dob, tob, place, return_exact_bounds=True)
    houses = utils.get_house_planet_list_from_planet_positions(rasi)
    bav, sav, _ = ashtakavarga.get_ashtaka_varga(houses)
    bala = strength.shad_bala(jd, place)
    return {
        "longitudes": longitudes,
        "nakshatra_pada": stars,
        "vargas": vargas,
        # (lords, start) in Julian days of local time
        "vimshottari": [[[NAMES[x] for x in lords], start] for lords, start, *_ in periods],
        "bav": {NAMES[i]: list(map(int, bav[i])) for i in range(7)},
        "sav_by_sign": list(map(int, sav)),
        "shadbala": {n: dict(zip(NAMES, map(float, values))) for n, values in zip(BALAS, bala)},
        "sthana_kala_parts": {
            fn: list(map(float, getattr(strength, "_" + fn)(jd, place)))
            for fn in (
                "nathonnath_bala",
                "paksha_bala",
                "tribhaga_bala",
                "abda_bala",
                "masa_bala",
                "vaara_bala",
                "hora_bala",
                "ayana_bala",
                "yuddha_bala",
                "sapthavargaja_bala",
            )
        },
    }


if __name__ == "__main__":
    border_times()
    (HERE / "oracle").mkdir(exist_ok=True)
    for row in rows():
        data = {"input": row, "source": "PyJHora " + version("PyJHora"), "expected": expected(row)}
        path = HERE / "oracle" / f"{row['id']}.json"
        path.write_text(json.dumps(data, indent=1) + "\n")
    print(len(rows()), "charts written")
