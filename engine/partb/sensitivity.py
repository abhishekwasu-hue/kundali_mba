"""B7: what changes if the birth time is a few minutes out."""

from datetime import date, timedelta

from pydantic import BaseModel

from engine.constants import PLANETS
from engine.dashas import vimshottari
from engine.ephemeris import get_ephemeris
from engine.models import Chart
from engine.panchang import sun_times
from engine.partb.day import unknown_time
from engine.partb.settings import PartBSettings, load_settings
from engine.positions import body_positions, point
from engine.vargas import varga_sign

# changed item -> the parts of a report whose conclusions depend on it
AFFECTS = {
    "lagna": ["personality", "houses", "lordships", "yogas", "mangal_dosha"],
    "d9_lagna": ["marriage", "d9"],
    "d10_lagna": ["career", "d10"],
    "moon_nakshatra": ["moon_traits", "panchang", "dashas", "matching"],
    "moon_pada": ["moon_traits", "panchang"],
    "moon_sign": ["moon_traits", "panchang", "transits", "sade_sati"],
    "planet_houses": ["houses"],
    "dasha_dates": ["dashas", "timing"],
    "vaar": ["panchang"],
}


class Sensitivity(BaseModel):
    applicable: bool  # False without a birth time
    minutes: float = 0
    changes: list[str] = []  # keys of AFFECTS
    planet_houses_changed: list[str] = []
    dasha_shift_days: int = 0
    near_sunrise: bool = False
    near_sunset: bool = False
    lagna_near_sign_edge: bool = False
    confirm_birth_time: bool = False  # print the note
    lower_confidence: list[str] = []  # report parts


def _at(chart: Chart, jd: float) -> dict:
    birth, settings = chart.birth, chart.settings
    positions = body_positions(jd, settings)
    asc = get_ephemeris().angles(jd, birth.latitude, birth.longitude, settings.ayanamsa)[0]
    moon = point(positions["moon"].longitude)
    lagna = point(asc)["sign"]
    dashas = vimshottari(
        positions["moon"].longitude, jd, chart.time.utc_offset_minutes, settings.dasha_year_days
    )  # fmt: skip
    return {
        "lagna": lagna,
        "d9_lagna": varga_sign(asc, 9),
        "d10_lagna": varga_sign(asc, 10),
        "moon_nakshatra": moon["nakshatra"],
        "moon_pada": (moon["nakshatra"], moon["pada"]),
        "moon_sign": moon["sign"],
        "houses": {p: (int(positions[p].longitude // 30) - lagna) % 12 + 1 for p in PLANETS},
        "dashas": dashas,
    }


def _shift(a: list, b: list, born: date) -> int:
    """Largest move of a Mahadasha or Antardasha start after birth, matched by lords."""

    def starts(periods: list) -> dict[tuple, date]:
        out = {}
        for m in periods:
            out[(m.lord,)] = m.start
            out.update({(m.lord, c.lord): c.start for c in m.children})
        return out

    x, y = starts(a), starts(b)
    cycle = timedelta(days=43830)  # 120 years: the same lords' period one cycle on
    gaps = []
    for key, start in x.items():
        if start > born and key in y:
            gaps.append(min(abs((y[key] - start + k * cycle).days) for k in (-1, 0, 1)))
    return max(gaps, default=0)


def sensitivity(chart: Chart, settings: PartBSettings | None = None) -> Sensitivity:
    cfg = (settings or load_settings()).sensitivity
    if unknown_time(chart):
        return Sensitivity(applicable=False)
    birth, jd = chart.birth, chart.time.jd_ut
    minutes = max(cfg.minutes, cfg.approximate_minutes) if birth.time_accuracy != "exact" else cfg.minutes
    step = minutes / 1440
    now, ends = _at(chart, jd), [_at(chart, jd - step), _at(chart, jd + step)]
    keys = ("lagna", "d9_lagna", "d10_lagna", "moon_nakshatra", "moon_pada", "moon_sign")
    changes = [k for k in keys if any(e[k] != now[k] for e in ends)]
    houses = [p for p in PLANETS if any(e["houses"][p] != now["houses"][p] for e in ends)]
    if houses:
        changes.append("planet_houses")
    shift = max(_shift(now["dashas"], e["dashas"], birth.birth_date) for e in ends)
    if shift >= cfg.dasha_shift_days:
        changes.append("dasha_dates")

    rise, sset, following = sun_times(jd, birth.latitude, birth.longitude)
    window = cfg.near_sun_event_minutes / 1440

    def near(*events) -> bool:
        return any(e is not None and abs(jd - e) <= window for e in events)

    near_rise = near(rise, following)
    if near_rise and abs(jd - min((e for e in (rise, following) if e), key=lambda e: abs(jd - e))) <= step:
        changes.append("vaar")
    edge = min(chart.lagna.degree, 30 - chart.lagna.degree) <= cfg.lagna_edge_degrees
    lower = sorted({part for key in changes for part in AFFECTS[key]})
    return Sensitivity(
        applicable=True,
        minutes=minutes,
        changes=changes,
        planet_houses_changed=houses,
        dasha_shift_days=shift,
        near_sunrise=near_rise,
        near_sunset=near(sset),
        lagna_near_sign_edge=edge,
        confirm_birth_time=bool(changes) or near_rise or near(sset) or edge,
        lower_confidence=lower,
    )
