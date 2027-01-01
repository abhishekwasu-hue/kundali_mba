"""Krishnamurti Paddhati: Placidus cusps, sign / star / sub lords, four-level significators and ruling planets
(change order 14, D1.17 and D2.5). The method follows K. S. Krishnamurti's KP Readers, written here from the method
itself. KP is a separate system: it uses its own ayanamsa and house division and does not feed the rest of the report.
"""

from datetime import UTC, datetime, timedelta

import numpy as np

from engine.constants import PLANETS, SEVEN, SIGN_LORDS, VIMSHOTTARI, WEEKDAYS
from engine.ephemeris import get_ephemeris
from engine.models import Chart, EngineSettings
from engine.panchang import sun_times
from engine.positions import aspected_signs, body_positions
from engine.timezones import jd_to_datetime

AYANAMSA = "kp"
NAK = 360 / 27
_ORDER = [name for name, _ in VIMSHOTTARI]
_WEEKDAY_LORDS = dict(zip(WEEKDAYS, ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn"], strict=True))


def _table() -> list[tuple[float, float, str, str, str]]:
    """The 249 divisions: (from, to, sign lord, star lord, sub lord). Each nakshatra is cut into nine subs in
    Vimshottari proportions beginning with its own lord; a sub that crosses a sign border is two divisions."""
    out = []
    for nak in range(27):
        start, first = nak * NAK, nak % 9
        for k in range(9):
            sub, years = VIMSHOTTARI[(first + k) % 9]
            end = start + NAK * years / 120
            cut = (int(start // 30) + 1) * 30
            pieces = [(start, cut), (cut, end)] if start + 1e-9 < cut < end - 1e-9 else [(start, end)]
            out += [(a, b, SIGN_LORDS[int((a + 1e-9) // 30) % 12], _ORDER[first], sub) for a, b in pieces]
            start = end
    return out


SUBS = _table()
_STARTS = np.array([row[0] for row in SUBS])


def kp_lords(longitude: float) -> dict:
    """{sign_lord, star_lord, sub_lord, number (1..249)} of a KP-sidereal longitude."""
    i = int(np.searchsorted(_STARTS, longitude % 360 + 1e-9, side="right")) - 1
    _, _, sign_lord, star_lord, sub_lord = SUBS[i]
    return {"sign_lord": sign_lord, "star_lord": star_lord, "sub_lord": sub_lord, "number": i + 1}


def _nutation(jd: float) -> tuple[float, float]:
    """(nutation in longitude, in obliquity) in degrees, to about half an arcsecond (Meeus ch. 22)."""
    t = (jd - 2451545.0) / 36525
    node, sun, moon = np.radians([125.04452 - 1934.136261 * t, 280.4665 + 36000.7698 * t, 218.3165 + 481267.8813 * t])
    dpsi = -17.20 * np.sin(node) - 1.32 * np.sin(2 * sun) - 0.23 * np.sin(2 * moon) + 0.21 * np.sin(2 * node)
    deps = 9.20 * np.cos(node) + 0.57 * np.cos(2 * sun) + 0.10 * np.cos(2 * moon) - 0.09 * np.cos(2 * node)
    return float(dpsi / 3600), float(deps / 3600)


def placidus(jd_ut: float, lat: float, lon: float, ayanamsa: str = AYANAMSA) -> list[float]:
    """The twelve Placidus cusps, sidereal in `ayanamsa`; the sidereal time comes from the adapter's midheaven."""
    eph = get_ephemeris()
    asc, mc = eph.angles(jd_ut, lat, lon, ayanamsa)
    t = (jd_ut - 2451545.0) / 36525
    mean = 23.43929111 - (46.8150 * t + 0.00059 * t**2 - 0.001813 * t**3) / 3600
    dpsi, deps = _nutation(jd_ut)
    shift = eph.ayanamsa(jd_ut, ayanamsa) + dpsi
    eps, phi = np.radians(mean + deps), np.radians(lat)
    mc_t = np.radians(mc + shift)
    ramc = np.arctan2(np.sin(mc_t) * np.cos(eps), np.cos(mc_t))

    def on_ecliptic(ra: float) -> float:
        return float(np.arctan2(np.sin(ra), np.cos(ra) * np.cos(eps)))

    def cusp(offset: float, share: float, diurnal: bool) -> float:
        """A point that has run `share` of its own semi-arc: `offset` is its first guess from the meridian."""
        ra = ramc + np.radians(offset)
        for _ in range(60):
            dec = np.arcsin(np.sin(eps) * np.sin(on_ecliptic(ra)))
            ad = np.arcsin(np.clip(np.tan(phi) * np.tan(dec), -1, 1))
            arc = np.pi / 2 + (ad if diurnal else -ad)
            new = ramc + share * arc if diurnal else ramc + np.pi - share * arc
            if abs(new - ra) < 1e-11:
                break
            ra = new
        return float((np.degrees(on_ecliptic(ra)) - shift) % 360)

    c11, c12 = cusp(30, 1 / 3, True), cusp(60, 2 / 3, True)
    c2, c3 = cusp(120, 2 / 3, False), cusp(150, 1 / 3, False)
    upper = {1: asc, 2: c2, 3: c3, 10: mc, 11: c11, 12: c12}
    return [upper[h] if h in upper else (upper[(h + 5) % 12 + 1] + 180) % 360 for h in range(1, 13)]


def house_of(longitude: float, cusps: list[float]) -> int:
    for h in range(12):
        if (longitude - cusps[h]) % 360 < (cusps[(h + 1) % 12] - cusps[h]) % 360:
            return h + 1
    return 12


def significators(planets: dict[str, dict], cusps: list[dict]) -> dict:
    """Four levels, strongest first. For a house: 1 planets in the star of its occupants, 2 its occupants, 3 planets
    in the star of its owner (lord of the sign on the cusp), 4 its owner. A planet's levels are the mirror image."""
    occupies = {p: d["house"] for p, d in planets.items()}
    owns = {p: [c["house"] for c in cusps if c["sign_lord"] == p] for p in PLANETS}
    by_planet = {}
    for p, d in planets.items():
        star = d["star_lord"]
        by_planet[p] = {1: [occupies[star]], 2: [occupies[p]], 3: owns[star], 4: owns[p]}
    by_house = {
        h: {level: [p for p in PLANETS if h in by_planet[p][level]] for level in (1, 2, 3, 4)} for h in range(1, 13)
    }
    return {"planets": by_planet, "houses": by_house}


def node_agents(planets: dict[str, dict]) -> dict[str, list[str]]:
    """The planets Rahu and Ketu act for (KP Reader III), in order: those joined with the node (same sign), or, when
    there are none, those aspecting it; then its star lord and its sign lord."""
    signs = {p: int(d["longitude"] // 30) for p, d in planets.items()}
    out = {}
    for node in ("rahu", "ketu"):
        joined = [p for p in SEVEN if signs[p] == signs[node]]
        seen = [p for p in SEVEN if signs[node] in aspected_signs(p, signs[p])]
        own = [planets[node]["star_lord"], planets[node]["sign_lord"]]
        out[node] = list(dict.fromkeys(p for p in [*(joined or seen), *own] if p in SEVEN))
    return out


def _jd(at: datetime) -> float:
    at = at.astimezone(UTC)
    return at.toordinal() + 1721424.5 + (at.hour + at.minute / 60 + at.second / 3600) / 24


def ruling_planets(
    at: datetime, lat: float, lon: float, offset_minutes: float, true_node: bool = False, ayanamsa: str = AYANAMSA
) -> dict:
    """Day lord (the day runs from sunrise), and the sign and star lords of the Moon and of the lagna, at `at`
    (timezone-aware) and the given place."""
    jd = _jd(at)
    moon = body_positions(jd, EngineSettings(ayanamsa=ayanamsa, true_node=true_node))["moon"].longitude
    asc = get_ephemeris().angles(jd, lat, lon, ayanamsa)[0]
    rise = sun_times(jd, lat, lon)[0]
    day = (jd_to_datetime(rise if rise is not None else jd) + timedelta(minutes=offset_minutes)).date()
    m, a = kp_lords(moon), kp_lords(asc)
    return {
        "at": at,
        "offset_minutes": offset_minutes,
        "day_lord": _WEEKDAY_LORDS[WEEKDAYS[(day.weekday() + 1) % 7]],
        "moon_sign_lord": m["sign_lord"],
        "moon_star_lord": m["star_lord"],
        "lagna_sign_lord": a["sign_lord"],
        "lagna_star_lord": a["star_lord"],
    }


def kp(chart: Chart, at: datetime, place: dict | None = None, ayanamsa: str = AYANAMSA) -> dict:
    """`at` (timezone-aware) and `place` ({latitude, longitude, utc_offset_minutes}; default the birth place) are for
    the ruling planets only. Returns {ayanamsa, ayanamsa_degrees, time_dependent, cusps, planets, significators,
    node_agents, ruling}. Without a birth time the cusps, houses and significators are None."""
    jd, birth, settings = chart.time.jd_ut, chart.birth, chart.settings
    positions = body_positions(jd, settings.model_copy(update={"ayanamsa": ayanamsa}))
    planets = {p: {"longitude": positions[p].longitude, **kp_lords(positions[p].longitude)} for p in PLANETS}
    cusps = sig = None
    if not chart.time_dependent:
        longitudes = placidus(jd, birth.latitude, birth.longitude, ayanamsa)
        cusps = [{"house": h + 1, "longitude": x, **kp_lords(x)} for h, x in enumerate(longitudes)]
        for d in planets.values():
            d["house"] = house_of(d["longitude"], longitudes)
        sig = significators(planets, cusps)
    where = place or {
        "latitude": birth.latitude,
        "longitude": birth.longitude,
        "utc_offset_minutes": chart.time.utc_offset_minutes,
    }
    return {
        "ayanamsa": ayanamsa,
        "ayanamsa_degrees": get_ephemeris().ayanamsa(jd, ayanamsa),
        "time_dependent": chart.time_dependent,
        "cusps": cusps,
        "planets": planets,
        "significators": sig,
        "node_agents": node_agents(planets),
        "ruling": ruling_planets(
            at, where["latitude"], where["longitude"], where["utc_offset_minutes"], settings.true_node, ayanamsa
        ),
    }
