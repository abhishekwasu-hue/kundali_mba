"""Write tests/golden/depth.json: answer keys for the PROMPT_08 dummy profiles with PyJHora and Swiss Ephemeris (both
AGPL) as black boxes. Run only in the separate oracle virtualenv, as generate_oracle.py:

    python tests/golden/generate_depth.py

Nothing of the engine is imported; only the fictional birth data are shared with the tests.
"""

import json
from datetime import date
from importlib.metadata import version
from pathlib import Path

import swisseph as swe
from jhora import const, utils
from jhora.horoscope.chart import arudhas, charts, house
from jhora.horoscope.dhasa.graha import vimsottari
from jhora.panchanga import drik

HERE = Path(__file__).parent
NAMES = ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu"]
AS_OF = date(2026, 12, 24)
# PROMPT_08 section 2 (tests/regression_set.DUMMY), fictional people: id, date, time, lat, lon, offset minutes
PROFILES = [
    ("rohan", "1990-08-15", "10:30", 18.5204, 73.8567, 330),
    ("meera", "1995-01-26", "05:45", 21.1458, 79.0882, 330),
    ("arjun", "1978-11-02", "22:15", 19.9975, 73.7898, 330),
    ("sara", "2001-03-11", "23:58", 51.5074, -0.1278, 0),
]

const.set_node_mode(False)
const.dhasa_year_duration_default = const.DHASA_YEAR_DURATION.MEAN_SIDEREAL_YEAR
const.sidereal_year = 365.25
drik.set_planet_list(set_rahu_ketu_as_true_nodes=False, include_western_planets=False)
drik.set_ayanamsa_mode("LAHIRI")


def signs_of(positions) -> dict:
    return {("lagna" if k == const._ascendant_symbol else NAMES[k]): s for k, (s, _) in positions[:10]}


def local_day(jd: float) -> str:
    y, m, d, _ = swe.revjul(jd)
    return date(y, m, d).isoformat()


def ingresses(body: int, offset: int) -> list:
    """(local date, new sidereal sign) of every change from the report date over ten years, day steps and bisection."""
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL | swe.FLG_TRUEPOS | swe.FLG_NOABERR | swe.FLG_NOGDEFL

    def sign(jd):
        return int(swe.calc_ut(jd, body, flags)[0][0] // 30)

    start = swe.julday(AS_OF.year, AS_OF.month, AS_OF.day, 0) - offset / 1440
    out, previous = [], sign(start)
    for k in range(1, 3653):
        now = sign(start + k)
        if now != previous:
            lo, hi = start + k - 1, start + k
            for _ in range(14):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if sign(mid) == previous else (lo, mid)
            out.append([local_day(hi + offset / 1440), now])
            previous = now
    return out


def expected(day: str, clock: str, lat: float, lon: float, offset: int) -> dict:
    dob = drik.Date(*map(int, day.split("-")))
    tob = (*map(int, clock.split(":")), 0)
    place = drik.Place("place", lat, lon, offset / 60)
    jd = utils.julian_day_number(dob, tob)
    rasi = charts.rasi_chart(jd, place)[:10]
    navamsa = charts.divisional_chart(jd, place, 9)[:10]
    signs, d9 = signs_of(rasi), signs_of(navamsa)
    degrees = {NAMES[k]: d for k, (_, d) in rasi[1:10]}
    seven = sorted(NAMES[:7], key=degrees.get, reverse=True)
    eight = sorted(NAMES[:8], key=lambda p: 30 - degrees[p] if p == "rahu" else degrees[p], reverse=True)
    padas = arudhas.bhava_arudhas_from_planet_positions(rasi)  # from the lagna's house onwards
    nak, pada = drik.nakshatra_pada(signs["moon"] * 30 + degrees["moon"])[:2]
    now = utils.julian_day_number(drik.Date(AS_OF.year, AS_OF.month, AS_OF.day), (12, 0, 0))
    _, rows = vimsottari.get_dhasa_antardhasa(dob, tob, place, return_exact_bounds=True)
    periods = [(NAMES[lords[0]], NAMES[lords[1]], start) for lords, start, *_ in rows]
    running = max(i for i, p in enumerate(periods) if p[2] <= now)
    majors = list(dict.fromkeys(p[0] for p in periods[running:]))[:2]
    antardashas = []
    for i, (md, ad, start) in enumerate(periods[:-1]):
        end = periods[i + 1][2]
        if md in majors and abs(i - running) < 30 and end > jd:
            antardashas.append([md, ad, local_day(start), local_day(end)])
    return {
        "lagna_sign": signs["lagna"],
        "planet_signs": {p: signs[p] for p in NAMES},
        "karakas7": seven,
        "karakas8": eight,
        "karakas_oracle": [NAMES[i] for i in house.chara_karakas(rasi)],
        "karakamsha": d9[seven[0]],
        "arudha_lagna": int(padas[0]),
        "a7": int(padas[6]),
        "a10": int(padas[9]),
        "upapada": int(padas[11]),
        "moon_nakshatra": [int(nak), int(pada)],
        "pada_navamsa": d9["moon"],
        "antardashas": antardashas,
        "jupiter": ingresses(swe.JUPITER, offset),
        "saturn": ingresses(swe.SATURN, offset),
    }


if __name__ == "__main__":
    data = {
        "source": f"PyJHora {version('PyJHora')}, pyswisseph {version('pyswisseph')}",
        "as_of": AS_OF.isoformat(),
        "profiles": {
            name: {"input": [day, clock, lat, lon, offset], "expected": expected(day, clock, lat, lon, offset)}
            for name, day, clock, lat, lon, offset in PROFILES
        },
    }
    (HERE / "depth.json").write_text(json.dumps(data, indent=1) + "\n")
