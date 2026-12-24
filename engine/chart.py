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
APPROX_DAYS = 15 / 1440  # "about ± 15 minutes"


def _lagna(longitude: float, unknown: bool) -> Lagna:
    data = point(longitude)
    border = None
    if data["degree"] < BORDER_DEGREES:
        border = (data["sign"] - 1) % 12
    elif data["degree"] > 30 - BORDER_DEGREES:
        border = (data["sign"] + 1) % 12
    return Lagna(**data, near_border=border is not None and not unknown, border_sign=border)


FIRST_YEAR, LAST_YEAR = 1850, 2149


def _time_sensitive(
    jd: float, lat: float, lon: float, offset: float, settings: EngineSettings, accuracy: str
) -> list[str]:
    """What differs at either end of the doubt about the birth time: 15 minutes each way, or, with no time at all,
    the whole birth day (the lagna is not looked at then, it is not used). The Moon moves one way only, so the two
    ends are enough for it."""
    if accuracy == "exact":
        return []
    eph = get_ephemeris()

    def at(moment: float) -> dict:
        moon = body_positions(moment, settings)["moon"].longitude
        moon_point = point(moon)
        first = vimshottari(moon, moment, offset, settings.dasha_year_days)[0]
        out = {"moon_sign": moon_point["sign"], "nakshatra": moon_point["nakshatra"], "pada": moon_point["pada"]}
        if accuracy != "unknown":
            asc = eph.angles(moment, lat, lon, settings.ayanamsa)[0]
            vargas = all_vargas({"lagna": asc})
            out = {"lagna": point(asc)["sign"], "d9_lagna": vargas["D9"]["lagna"],
                   "d10_lagna": vargas["D10"]["lagna"], **out}
        return {**out, "dasha": (first.lord, first.end)}

    before, after = (-0.5, 0.5 - 1 / 1440) if accuracy == "unknown" else (-APPROX_DAYS, APPROX_DAYS)
    now, ends = at(jd), [at(jd + before), at(jd + after)]

    def differs(key: str) -> bool:
        if key == "dasha":  # another first lord, or its end a month or more away
            return any(e[key][0] != now[key][0] or abs((e[key][1] - now[key][1]).days) >= 30 for e in ends)
        return any(e[key] != now[key] for e in ends)

    return [key for key in now if differs(key)]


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
    # without a birth time the noon lagna means nothing: houses and lordships are counted from the Moon sign
    base = int(positions["moon"].longitude // 30) if unknown else lagna.sign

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
            house=(data["sign"] - base) % 12 + 1,
            lord_of=[(s - base) % 12 + 1 for s in range(12) if SIGN_LORDS[s] == name],
            dignity=dignity(name, data["sign"], data["degree"]),
            baladi=baladi_avastha(data["sign"], data["degree"]),
        )

    longitudes = {name: p.longitude for name, p in planets.items()}
    signs = {name: p.sign for name, p in planets.items()}
    vargas = all_vargas({"lagna": asc, **longitudes})
    bav = bhinnashtakavarga({**{p: signs[p] for p in SEVEN}, "lagna": base})
    sav = sarvashtakavarga(bav)
    yogas = evaluate_yogas(planets, base)
    if unknown:
        yogas = [y.model_copy(update={"detail": "moon"}) if y.detail == "lagna+moon" else y for y in yogas]
    return Chart(
        birth=birth,
        settings=settings,
        time=resolved,
        ayanamsa_degrees=eph.ayanamsa(jd, settings.ayanamsa),
        time_dependent=unknown,
        time_sensitive=_time_sensitive(jd, lat, lon, offset, settings, birth.time_accuracy),
        analysis_reference="moon" if unknown else "lagna",
        lagna=lagna,
        planets=planets,
        houses=whole_sign_houses(base, signs),
        chalit=sripati(asc, mc, longitudes, {n: (p.sign - lagna.sign) % 12 + 1 for n, p in planets.items()}),
        vargas=vargas,
        dashas=vimshottari(planets["moon"].longitude, jd, offset, settings.dasha_year_days),
        shadbala=shadbala(jd, lat, lon, offset, settings.ayanamsa, positions, vargas, asc, mc),
        bav=bav,
        sav=[sav[(base + i) % 12] for i in range(12)],
        sav_by_sign=sav,
        yogas=yogas,
        jaimini=jaimini({p: planets[p].degree for p in SEVEN}, signs, vargas["D9"], base),
        panchang=panchang(jd, lat, lon, offset, settings),
    )
