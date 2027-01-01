"""Bhava bala of the twelve houses in virupas, BPHS ch. 27 v. 26-31 (Santhanam).

On the Sripati bhava madhya of each house:
- lord: the Shadbala of the lord of the sign the cusp falls in (v. 29 "superadd the strength of the lord");
- dig (v. 26-28): the arc from the powerless cusp, folded to 180, / 3;
- drishti (v. 29): a quarter of the benefic less a quarter of the malefic Sputa Drishti on the cusp, with the whole
  of Jupiter's and Mercury's (B.V. Raman's reading of "add that Grah's Drik Bal also"; docs/OPEN_QUESTIONS.md);
- occupant (v. 30): +60 for each of Jupiter, Mercury in the bhava, -60 for each of Saturn, Mars, Sun;
- rising (v. 31): +15 to Sirshodaya signs for a day birth, Prishtodaya for a night birth, Ubhayodaya (Pisces) in
  twilight.
"""

from engine.constants import SEVEN, SIGN_LORDS
from engine.ephemeris import get_ephemeris
from engine.panchang import sun_times
from engine.shadbala import benefics, sputa_drishti

_HUMAN, _QUADRUPED, _INSECT, _WATER = 6, 3, 0, 9  # the powerless house (0 = the 1st)
SIRSHODAYA = {2, 4, 5, 6, 7, 10}
PRISHTODAYA = {0, 1, 3, 8, 9}
UBHAYODAYA = {11}
TWILIGHT_DAYS = 72 / 1440  # BPHS ch. 9 v. 14: three ghatis before sunrise and after sunset


def powerless_house(cusp: float) -> int:
    """v. 26-28: which house cusp (index 0..11) the bhava's strength is measured from."""
    sign, degree = int(cusp % 360 // 30), cusp % 30
    if sign in (2, 5, 6, 10) or (sign == 8 and degree < 15):
        return _HUMAN  # from the 7th
    if sign in (0, 1, 4) or (sign == 8 and degree >= 15) or (sign == 9 and degree < 15):
        return _QUADRUPED  # from the 4th
    if sign in (3, 7):
        return _INSECT  # from the lagna
    return _WATER  # Capricorn second half, Pisces: from the 10th


def dig(cusp: float, cusps: list[float]) -> float:
    arc = abs(cusp - cusps[powerless_house(cusp)]) % 360
    return min(arc, 360 - arc) / 3


def _birth_part(chart) -> str | None:
    jd = chart.time.jd_ut
    rise, sset, next_rise = sun_times(jd, chart.birth.latitude, chart.birth.longitude)
    if rise is None or sset is None:
        return None
    if sset <= jd <= sset + TWILIGHT_DAYS or (next_rise is not None and next_rise - TWILIGHT_DAYS <= jd < next_rise):
        return "twilight"
    return "day" if rise <= jd < sset else "night"


def bhava_bala(chart) -> list[dict]:
    """One dict per house 1..12: house, sign, lord, lord_bala, dig, drishti, occupant, rising, total, rupas, rank."""
    get_ephemeris()  # configured before sun_times
    cusps = chart.chalit.midpoints
    at = {p: chart.planets[p].longitude for p in SEVEN}
    good = benefics(chart.planets, {p: v.sign for p, v in chart.planets.items()})
    part = _birth_part(chart)
    rising = {"day": SIRSHODAYA, "night": PRISHTODAYA, "twilight": UBHAYODAYA}.get(part, set())
    out = []
    for n, cusp in enumerate(cusps, 1):
        sign = int(cusp % 360 // 30)
        lord = SIGN_LORDS[sign]
        aspect = 0.0
        for p in SEVEN:
            value = sputa_drishti(cusp - at[p], p)
            aspect += value if p in ("jupiter", "mercury") else (value if p in good else -value) / 4
        occupant = 0.0
        for p in SEVEN:
            if chart.chalit.houses[p] == n:
                occupant += 60.0 if p in ("jupiter", "mercury") else -60.0 if p in ("sun", "mars", "saturn") else 0.0
        row = {
            "house": n, "sign": sign, "lord": lord, "lord_bala": chart.shadbala[lord].total,
            "dig": dig(cusp, cusps), "drishti": aspect, "occupant": occupant,
            "rising": 15.0 if sign in rising else 0.0,
        }  # fmt: skip
        row["total"] = sum(row[k] for k in ("lord_bala", "dig", "drishti", "occupant", "rising"))
        row["rupas"] = row["total"] / 60
        out.append(row)
    for rank, row in enumerate(sorted(out, key=lambda r: -r["total"]), 1):
        row["rank"] = rank
    return out
