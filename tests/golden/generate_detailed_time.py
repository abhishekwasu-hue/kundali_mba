"""Write tests/golden/detailed_time.json: KP cusps, lords and Saturn's stays of the dummy profiles from the Swiss
Ephemeris and PyJHora's table of the 249 KP divisions (both AGPL, used as black boxes; nothing of the engine is
imported). Run only in the oracle virtualenv: python tests/golden/generate_detailed_time.py"""

import json
from datetime import date
from importlib.metadata import version
from pathlib import Path

import swisseph as swe
from jhora import const

HERE = Path(__file__).parent
PROFILES = json.loads((HERE / "depth.json").read_text())["profiles"]
NAMES = ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "ketu", "rahu"]  # PyJHora: 0 = Sun
LORDS = {0: "sun", 1: "moon", 2: "mars", 3: "mercury", 4: "jupiter", 5: "venus", 6: "saturn", 7: "rahu", 8: "ketu"}
CODES = dict(zip(["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu"],
                 [swe.SUN, swe.MOON, swe.MARS, swe.MERCURY, swe.JUPITER, swe.VENUS, swe.SATURN, swe.MEAN_NODE]))  # fmt: skip
FLAGS = swe.FLG_SIDEREAL | swe.FLG_TRUEPOS


def lords(longitude: float) -> list:
    """[number 1..249, sign lord, star lord, sub lord] from PyJHora's table (degrees within the sign)."""
    sign, degree = int(longitude // 30), longitude % 30
    for number, (s, _, lo, hi, sign_lord, star, sub) in const.prasna_kp_249_dict.items():
        if s == sign and lo <= degree < hi:
            return [number, LORDS[sign_lord], LORDS[star], LORDS[sub]]
    raise ValueError(longitude)


def julian(day: str, clock: str, offset: int) -> float:
    y, m, d = map(int, day.split("-"))
    h, mi = map(int, clock.split(":"))
    return swe.julday(y, m, d, h + mi / 60 - offset / 60)


def kp(day: str, clock: str, lat: float, lon: float, offset: int) -> dict:
    swe.set_sid_mode(swe.SIDM_KRISHNAMURTI)
    jd = julian(day, clock, offset)
    cusps = swe.houses_ex(jd, lat, lon, b"P", swe.FLG_SIDEREAL)[0]
    planets = {p: swe.calc_ut(jd, code, FLAGS)[0][0] for p, code in CODES.items()}
    planets["ketu"] = (planets["rahu"] + 180) % 360
    return {
        "cusps": [[x, *lords(x)] for x in cusps],
        "planets": {p: [x, *lords(x)] for p, x in planets.items()},
    }


def saturn(day: str, clock: str, lat: float, lon: float, offset: int) -> list:
    """[kind, sign, first local date, date of leaving] of every stay from the 12th, 1st, 2nd and 8th from the Moon
    that ends after the birth and starts before the 100th birthday (Lahiri)."""
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    jd = julian(day, clock, offset)
    moon = int(swe.calc_ut(jd, swe.MOON, FLAGS)[0][0] // 30)
    y, m, d = map(int, day.split("-"))
    first, hundred = date(y, m, d), date(y + 100, m, min(d, 28))

    def sign(t: float) -> int:
        return int(swe.calc_ut(t, swe.SATURN, FLAGS)[0][0] // 30)

    def local(t: float) -> str:
        return date.fromordinal(int(t + offset / 1440 - 1721424.5)).isoformat()

    t = swe.julday(y - 4, m, 1, 0.0)
    end = swe.julday(y + 110, m, 1, 0.0)
    stays, current, began = [], sign(t), t
    while t < end:
        u = t + 1
        if sign(u) != current:
            lo, hi = t, u
            while hi - lo > 0.001:
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if sign(mid) == current else (lo, mid)
            stays.append((current, began, hi))
            current, began = sign(u), hi
        t = u
    episodes: dict[str, list[list]] = {"sade_sati": [], "ashtama_shani": []}  # stays under two years apart are one
    for s, a, b in stays:
        place = (s - moon) % 12 + 1
        if place in (12, 1, 2, 8):
            found = episodes["ashtama_shani" if place == 8 else "sade_sati"]
            if not found or a - found[-1][-1][2] >= 730:
                found.append([])
            found[-1].append((s, a, b))
    out = [
        [kind, s, local(a), local(b)]
        for kind, groups in episodes.items()
        for group in groups
        if local(group[-1][2]) > first.isoformat() and local(group[0][1]) < hundred.isoformat()
        for s, a, b in group
    ]
    return sorted(out, key=lambda row: row[2])


if __name__ == "__main__":
    data = {
        "source": f"Swiss Ephemeris {swe.version}; PyJHora {version('PyJHora')} KP 249 table",
        "profiles": {n: {"input": p["input"], "kp": kp(*p["input"]), "saturn": saturn(*p["input"])}
                     for n, p in PROFILES.items()},
    }  # fmt: skip
    (HERE / "detailed_time.json").write_text(json.dumps(data, indent=1) + "\n")
