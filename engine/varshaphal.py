"""Tajika annual chart: the solar return, Muntha, the year lord and the Mudda dasha.

The return that belongs to a calendar year can fall a little outside it: for a birth in early January the year's
return may be on 31 December of the previous year.

`basis` strings name the source only; they are not for user-facing reports.
"""

from datetime import UTC, date, timedelta

from pydantic import BaseModel

from engine.chart import FIRST_YEAR, LAST_YEAR, compute_chart
from engine.constants import EXALTATION, SEVEN, SIGN_LORDS, VIMSHOTTARI
from engine.daily import _zone
from engine.ephemeris import EphemerisRangeError, get_ephemeris
from engine.models import BirthInput, Chart, DashaPeriod
from engine.timezones import jd_to_datetime
from engine.vargas import varga_sign

TAJIKA = "Tajika Neelakanthi"
BASIS = {
    "solar_return": f"{TAJIKA}: the year begins when the Sun returns to its natal sidereal longitude",
    "muntha": f"{TAJIKA}: the lagna moved forward one sign for each completed year",
    "office_bearers": f"{TAJIKA}: the five claimants to the lordship of the year",
    "strength": f"{TAJIKA}: Pancha-vargiya bala (sign, exaltation, hadda, drekkana, navamsa)",
    "friendship": f"{TAJIKA}: friends and enemies by position in the annual chart",
    "drekkana": f"{TAJIKA}: decans ruled in weekday-lord order from Mars in Aries",
    "year_lord": f"{TAJIKA}: the strongest claimant that aspects the annual lagna, else the strongest claimant",
    "moon_year_lord": f"{TAJIKA}: the Moon hands the year to the planet in itthashala with her, else her sign lord",
    "mudda": "Widely published standard method: Mudda dasha, Vimshottari proportions over one year",
}

# Lord of the annual lagna's triplicity for a day and a night return (Tajika table), Aries first.
TRIRASHI_DAY = [
    "sun", "venus", "saturn", "venus", "jupiter", "moon", "mercury", "mars", "saturn", "mars", "jupiter", "moon",
]  # fmt: skip
TRIRASHI_NIGHT = [
    "jupiter", "moon", "mercury", "mars", "sun", "venus", "saturn", "venus", "saturn", "mars", "jupiter", "moon",
]  # fmt: skip
# Hadda (terms): planet and upper degree within each sign, Aries first.
_HADDA = """
jupiter 6 venus 12 mercury 20 mars 25 saturn 30
venus 8 mercury 14 jupiter 22 saturn 27 mars 30
mercury 6 venus 12 jupiter 17 mars 24 saturn 30
mars 7 venus 13 mercury 19 jupiter 26 saturn 30
jupiter 6 venus 11 saturn 18 mercury 24 mars 30
mercury 7 venus 17 jupiter 21 mars 28 saturn 30
saturn 6 mercury 14 jupiter 21 venus 28 mars 30
mars 7 venus 11 mercury 19 jupiter 24 saturn 30
jupiter 12 venus 17 mercury 21 mars 26 saturn 30
mercury 7 jupiter 14 venus 22 saturn 26 mars 30
mercury 7 venus 13 jupiter 20 mars 25 saturn 30
venus 12 jupiter 16 mercury 19 mars 28 saturn 30
"""
HADDA = [[(w[i], int(w[i + 1])) for i in range(0, 10, 2)] for w in (r.split() for r in _HADDA.strip().splitlines())]
# Mudda dasha order: the remainder of (birth nakshatra number + completed years - 2) by nine, 1 = Sun ... 0 = Venus.
MUDDA_ORDER = ["sun", "moon", "mars", "rahu", "jupiter", "saturn", "mercury", "ketu", "venus"]
_VIMSHOTTARI_YEARS = dict(VIMSHOTTARI)
# Lords of the thirty-six decans from 0 Aries, repeating.
DECAN_LORDS = ["mars", "sun", "venus", "mercury", "moon", "saturn", "jupiter"]
# Deeptamsha: the orb of each planet in degrees.
DEEPTAMSHA = {"sun": 15, "moon": 12, "mars": 8, "mercury": 7, "jupiter": 9, "venus": 7, "saturn": 9}


class Strength(BaseModel):
    planet: str
    offices: list[str]
    bala: float  # out of 20
    aspects_lagna: bool


class Varshaphal(BaseModel):
    year: int
    completed_years: int
    start_jd: float  # the solar return
    end_jd: float  # the next one
    chart: Chart
    time_dependent: bool  # True when the birth time is unknown: the annual lagna is then provisional
    day_return: bool
    muntha_sign: int
    muntha_house: int
    muntha_lord: str
    claimants: list[Strength]
    year_lord: str
    mudda: list[DashaPeriod]
    basis: dict[str, str] = BASIS


def solar_return(natal_sun: float, near_jd: float, ayanamsa: str, apparent: bool = False) -> float:
    """The moment near `near_jd` (within a few days) at which the Sun is at `natal_sun`."""
    eph = get_ephemeris()
    jd = near_jd
    for _ in range(8):
        sun = eph.position(jd, "sun", ayanamsa, apparent=apparent)
        gap = (natal_sun - sun.longitude + 180) % 360 - 180
        jd += gap / sun.speed
        if abs(gap) < 1e-7:
            break
    return jd


def decan_lord(longitude: float) -> str:
    return DECAN_LORDS[int(longitude % 360 // 10) % 7]


def _relation(planet: str, lord: str, own: float, signs: dict[str, int]) -> float:
    """Share of the full points: own 1, friend 3/4, neutral 1/2, enemy 1/4, by where the lord stands."""
    if planet == lord:
        return own
    place = (signs[lord] - signs[planet]) % 12 + 1
    return own * (0.75 if place in (3, 5, 9, 11) else 0.25 if place in (1, 4, 7, 10) else 0.5)


def pancha_vargiya(planet: str, longitude: float, signs: dict[str, int]) -> float:
    """Five-fold strength of one of the seven planets, out of 20. `signs` are those of the annual chart."""
    sign, degree = int(longitude % 360 // 30), longitude % 30
    hadda = next(lord for lord, limit in HADDA[sign] if degree < limit)
    exalted_sign, exalted_degree = EXALTATION[planet]
    from_fall = abs((longitude - (exalted_sign * 30 + exalted_degree + 180) + 180) % 360 - 180)
    total = (
        _relation(planet, SIGN_LORDS[sign], 30, signs)
        + from_fall / 9  # 20 at deep exaltation, 0 at deep debilitation
        + _relation(planet, hadda, 15, signs)
        + _relation(planet, decan_lord(longitude), 10, signs)
        + _relation(planet, SIGN_LORDS[varga_sign(longitude, 9)], 5, signs)
    )
    return total / 4


def aspects_sign(from_sign: int, to_sign: int) -> bool:
    """Tajika aspect by sign: all places but the 2nd, 6th, 8th and 12th."""
    return (to_sign - from_sign) % 12 + 1 not in (2, 6, 8, 12)


def itthashala(fast: str, fast_longitude: float, slow: str, slow_longitude: float) -> bool:
    """The faster planet aspects the slower one, is behind it in degree and within the mean of their orbs."""
    behind = slow_longitude % 30 - fast_longitude % 30
    in_aspect = aspects_sign(int(fast_longitude % 360 // 30), int(slow_longitude % 360 // 30))
    return in_aspect and 0 <= behind <= (DEEPTAMSHA[fast] + DEEPTAMSHA[slow]) / 2


def moon_year_lord(longitudes: dict[str, float], signs: dict[str, int], trirashi_lord: str) -> str:
    """Who rules the year when the choice falls on the Moon."""
    partners = [p for p in SEVEN if p != "moon" and itthashala("moon", longitudes["moon"], p, longitudes[p])]
    if partners:
        return max(partners, key=lambda p: pancha_vargiya(p, longitudes[p], signs))
    if trirashi_lord == "moon":
        return "moon"
    return SIGN_LORDS[signs["moon"]]  # the Moon herself when she is in Cancer


def mudda_lord(birth_nakshatra: int, completed_years: int) -> str:
    return MUDDA_ORDER[(birth_nakshatra + 1 + completed_years - 2 - 1) % 9]


def mudda_dasha(first: str, start_jd: float, end_jd: float, offset_minutes: float) -> list[DashaPeriod]:
    """Nine full periods from the solar return to the next one."""
    order = [name for name, _ in VIMSHOTTARI]
    at = order.index(first)

    def day(jd: float) -> date:
        return (jd_to_datetime(jd) + timedelta(minutes=offset_minutes)).date()

    out, cursor = [], start_jd
    for k in range(9):
        lord = order[(at + k) % 9]
        end = cursor + (end_jd - start_jd) * _VIMSHOTTARI_YEARS[lord] / 120
        out.append(DashaPeriod(lord=lord, start=day(cursor), end=day(end)))
        cursor = end
    return out


def varshaphal(natal: Chart, year: int, latitude: float | None = None, longitude: float | None = None) -> Varshaphal:
    """The year that starts with the solar return of calendar `year`. The place defaults to the birth place."""
    birth, settings = natal.birth, natal.settings
    years = year - birth.birth_date.year
    if years < 0:
        raise ValueError("the year is before the birth")
    if not FIRST_YEAR <= year < LAST_YEAR:
        raise EphemerisRangeError(f"supported years are {FIRST_YEAR} to {LAST_YEAR - 1}")
    lat = birth.latitude if latitude is None else latitude
    lon = birth.longitude if longitude is None else longitude
    natal_sun = natal.planets["sun"].longitude
    sidereal_year = 365.25636

    def nth(n: int) -> float:
        near = natal.time.jd_ut + n * sidereal_year
        return solar_return(natal_sun, near, settings.ayanamsa, settings.apparent_positions)

    start, end = nth(years), nth(years + 1)
    moment = jd_to_datetime(start).astimezone(UTC)
    tz = _zone(moment.date(), lat, lon, None)[1]
    offset = moment.astimezone(tz).utcoffset().total_seconds() / 60
    local = (moment + timedelta(minutes=offset, seconds=0.5)).replace(tzinfo=None, microsecond=0)
    chart = compute_chart(
        BirthInput(
            birth_date=local.date(),
            birth_time=local.time(),
            latitude=lat,
            longitude=lon,
            utc_offset_minutes=offset,
        ),
        settings,
    )
    sunrise, sunset = chart.panchang.sunrise, chart.panchang.sunset
    day_return = sunrise is not None and sunset is not None and sunrise <= local < sunset

    lagna = chart.lagna.sign
    muntha = (natal.lagna.sign + years) % 12
    moon_or_sun = "sun" if day_return else "moon"
    offices = {
        "muntha_lord": SIGN_LORDS[muntha],
        "birth_lagna_lord": SIGN_LORDS[natal.lagna.sign],
        "year_lagna_lord": SIGN_LORDS[lagna],
        "trirashi_lord": (TRIRASHI_DAY if day_return else TRIRASHI_NIGHT)[lagna],
        "day_night_lord": SIGN_LORDS[chart.planets[moon_or_sun].sign],
    }
    signs = {name: p.sign for name, p in chart.planets.items()}
    longitudes = {name: p.longitude for name, p in chart.planets.items()}
    claimants = [
        Strength(
            planet=p,
            offices=[name for name, lord in offices.items() if lord == p],
            bala=round(pancha_vargiya(p, longitudes[p], signs), 2),
            aspects_lagna=aspects_sign(chart.planets[p].sign, lagna),
        )
        for p in SEVEN
        if p in offices.values()
    ]
    claimants.sort(key=lambda c: (-c.bala, -len(c.offices)))
    year_lord = next((c.planet for c in claimants if c.aspects_lagna), claimants[0].planet)
    if year_lord == "moon":
        year_lord = moon_year_lord(longitudes, signs, offices["trirashi_lord"])
    return Varshaphal(
        year=year,
        completed_years=years,
        start_jd=start,
        end_jd=end,
        chart=chart,
        time_dependent=natal.time_dependent,
        day_return=day_return,
        muntha_sign=muntha,
        muntha_house=(muntha - lagna) % 12 + 1,
        muntha_lord=offices["muntha_lord"],
        claimants=claimants,
        year_lord=year_lord,
        mudda=mudda_dasha(mudda_lord(natal.planets["moon"].nakshatra, years), start, end, offset),
    )
