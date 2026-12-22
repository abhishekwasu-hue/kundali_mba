"""Assemble the full natal chart."""

from engine.ashtakavarga import bhinnashtakavarga, sarvashtakavarga
from engine.constants import PLANETS, SEVEN, SIGN_LORDS
from engine.dashas import vimshottari
from engine.ephemeris import EphemerisRangeError, get_ephemeris
from engine.houses import sripati, whole_sign_houses
from engine.jaimini import jaimini
from engine.models import BirthInput, Chart, EngineSettings, Lagna, Planet
from engine.panchang import panchang
from engine.positions import baladi_avastha, body_positions, dignity, is_combust, point
from engine.shadbala import shadbala
from engine.timezones import resolve_time
from engine.vargas import all_vargas
from engine.yogas import evaluate_yogas

BORDER_DEGREES = 1.0


def _lagna(longitude: float, unknown: bool) -> Lagna:
    data = point(longitude)
    border = None
    if data["degree"] < BORDER_DEGREES:
        border = (data["sign"] - 1) % 12
    elif data["degree"] > 30 - BORDER_DEGREES:
        border = (data["sign"] + 1) % 12
    return Lagna(**data, near_border=border is not None and not unknown, border_sign=border)


FIRST_YEAR, LAST_YEAR = 1850, 2149


def compute_chart(birth: BirthInput, settings: EngineSettings | None = None) -> Chart:
    if not FIRST_YEAR <= birth.birth_date.year <= LAST_YEAR:
        raise EphemerisRangeError(f"supported birth years are {FIRST_YEAR} to {LAST_YEAR}")
    settings = settings or EngineSettings()
    resolved = resolve_time(birth)
    jd, lat, lon = resolved.jd_ut, birth.latitude, birth.longitude
    offset = resolved.utc_offset_minutes
    eph = get_ephemeris()
    unknown = birth.time_accuracy == "unknown"

    positions = body_positions(jd, settings)
    asc, mc = eph.angles(jd, lat, lon, settings.ayanamsa)
    lagna = _lagna(asc, unknown)
    sun = positions["sun"].longitude

    planets: dict[str, Planet] = {}
    for name in PLANETS:
        pos = positions[name]
        data = point(pos.longitude)
        retro = pos.speed < 0
        planets[name] = Planet(
            id=name,
            **data,
            speed=pos.speed,
            retrograde=retro,
            combust=is_combust(name, pos.longitude, sun, retro),
            house=(data["sign"] - lagna.sign) % 12 + 1,
            lord_of=[(s - lagna.sign) % 12 + 1 for s in range(12) if SIGN_LORDS[s] == name],
            dignity=dignity(name, data["sign"], data["degree"]),
            baladi=baladi_avastha(data["sign"], data["degree"]),
        )

    longitudes = {name: p.longitude for name, p in planets.items()}
    signs = {name: p.sign for name, p in planets.items()}
    vargas = all_vargas({"lagna": asc, **longitudes})
    bav = bhinnashtakavarga({**{p: signs[p] for p in SEVEN}, "lagna": lagna.sign})
    sav = sarvashtakavarga(bav)
    return Chart(
        birth=birth,
        settings=settings,
        time=resolved,
        ayanamsa_degrees=eph.ayanamsa(jd, settings.ayanamsa),
        time_dependent=unknown,
        analysis_reference="moon" if unknown else "lagna",
        lagna=lagna,
        planets=planets,
        houses=whole_sign_houses(lagna.sign, signs),
        chalit=sripati(asc, mc, longitudes, {n: p.house for n, p in planets.items()}),
        vargas=vargas,
        dashas=vimshottari(planets["moon"].longitude, jd, offset, settings.dasha_year_days),
        shadbala=shadbala(jd, lat, lon, offset, settings.ayanamsa, positions, vargas, asc, mc),
        bav=bav,
        sav=[sav[(lagna.sign + i) % 12] for i in range(12)],
        sav_by_sign=sav,
        yogas=evaluate_yogas(planets, lagna.sign),
        jaimini=jaimini({p: planets[p].degree for p in SEVEN}, signs, vargas["D9"], lagna.sign),
        panchang=panchang(jd, lat, lon, offset, settings),
    )
