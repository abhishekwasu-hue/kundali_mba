"""Transits. BPHS ch. 66-72 for bindus; Sade Sati and Ashtama Shani are Saturn over the 12th, 1st, 2nd and the 8th
from the Moon (Phaladeepika ch. 26)."""

from datetime import date, datetime, time, timedelta

from engine.constants import PLANETS
from engine.models import (
    Chart,
    DoubleTransit,
    EngineSettings,
    SaturnStatus,
    SignPeriod,
    TransitPlanet,
    Transits,
)  # fmt: skip
from engine.positions import aspected_signs, body_positions

FOCUS_HOUSES = (2, 7, 10, 11)


def _noon_jd(day: date) -> float:
    return day.toordinal() + 1721424.5 + 0.5


def _date(jd: float) -> date:
    return date.fromordinal(int(jd - 1721424.5))


def sign_periods(planet: str, start: date, end: date, settings: EngineSettings) -> list[SignPeriod]:
    """Stays of a slow planet in each sign, retrograde re-entries included, exact to one day."""
    from engine.ephemeris import get_ephemeris

    eph = get_ephemeris()

    def sign_at(jd: float) -> int:
        return int(eph.longitudes([jd], planet, settings.ayanamsa)[0] // 30)

    first, last = _noon_jd(start), _noon_jd(end)
    grid = [first + 4.0 * k for k in range(int((last - first) / 4) + 1)] + [last]
    signs = [int(x // 30) for x in eph.longitudes(grid, planet, settings.ayanamsa)]
    begin, current = first, signs[0]
    out = []
    for k in range(1, len(grid)):
        if signs[k] == current:
            continue
        lo, hi = grid[k - 1], grid[k]
        while hi - lo > 0.02:
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if sign_at(mid) == current else (lo, mid)
        out.append(SignPeriod(sign=current, start=_date(begin), end=_date(hi)))
        begin, current = hi, signs[k]
    out.append(SignPeriod(sign=current, start=_date(begin), end=end))
    return out


def saturn_statuses(periods: list[SignPeriod], moon_sign: int, today: date) -> list[SaturnStatus]:
    out = []
    for p in periods:
        place = (p.sign - moon_sign) % 12 + 1
        if place in (12, 1, 2):
            kind, phase = "sade_sati", {12: 1, 1: 2, 2: 3}[place]
        elif place == 8:
            kind, phase = "ashtama_shani", 1
        else:
            continue
        out.append(SaturnStatus(kind=kind, phase=phase, start=p.start, end=p.end, current=p.start <= today < p.end))
    return out


def _touched(planet: str, sign: int) -> set[int]:
    return {sign, *aspected_signs(planet, sign)}


def double_transits(saturn: list[SignPeriod], jupiter: list[SignPeriod], base_sign: int) -> list[DoubleTransit]:
    out: list[DoubleTransit] = []
    for house in FOCUS_HOUSES:
        sign = (base_sign + house - 1) % 12
        spans = []
        for s in saturn:
            for j in jupiter:
                lo, hi = max(s.start, j.start), min(s.end, j.end)
                if lo < hi and sign in _touched("saturn", s.sign) and sign in _touched("jupiter", j.sign):
                    spans.append([lo, hi])
        spans.sort()
        merged: list[list[date]] = []
        for lo, hi in spans:
            if merged and lo <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], hi)
            else:
                merged.append([lo, hi])
        out += [DoubleTransit(house=house, start=lo, end=hi) for lo, hi in merged]
    return out


def compute_transits(chart: Chart, as_of: date | None = None, years_ahead: int = 10) -> Transits:
    today = as_of or datetime.now().date()
    noon = datetime.combine(today, time(12)) - timedelta(minutes=chart.time.utc_offset_minutes)
    jd = noon.toordinal() + 1721424.5 + (noon.hour + noon.minute / 60) / 24
    positions = body_positions(jd, chart.settings)
    planets = []
    for name in PLANETS:
        p = positions[name]
        sign = int(p.longitude // 30)
        planets.append(
            TransitPlanet(
                id=name,
                sign=sign,
                degree=p.longitude % 30,
                retrograde=p.speed < 0,
                house_from_lagna=(sign - chart.lagna.sign) % 12 + 1,
                house_from_moon=(sign - chart.moon_sign) % 12 + 1,
                bav_bindus=chart.bav[name][sign] if name in chart.bav else None,
            )
        )
    start, end = today - timedelta(days=int(3 * 365.25)), today + timedelta(days=int(years_ahead * 365.25))
    saturn = sign_periods("saturn", start, end, chart.settings)
    jupiter = sign_periods("jupiter", start, end, chart.settings)
    base = chart.lagna.sign if chart.analysis_reference == "lagna" else chart.moon_sign
    return Transits(
        as_of=today,
        planets=planets,
        saturn_periods=[s for s in saturn_statuses(saturn, chart.moon_sign, today) if s.end > today],
        saturn_signs=[p for p in saturn if p.end > today],
        jupiter_signs=[p for p in jupiter if p.end > today],
        double_transits=[d for d in double_transits(saturn, jupiter, base) if d.end > today],
    )
