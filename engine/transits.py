"""Transits. BPHS ch. 66-72 for bindus; Sade Sati and Ashtama Shani are Saturn over the 12th, 1st, 2nd and the 8th
from the Moon (Phaladeepika ch. 26)."""

from datetime import UTC, date, datetime, time, timedelta

from engine.constants import PLANETS, SPECIAL_ASPECTS
from engine.models import (
    Chart,
    DegreeHit,
    DoubleTransit,
    EngineSettings,
    NatalHit,
    SaturnEpisode,
    SaturnStatus,
    SignPeriod,
    SignStay,
    TransitEvent,
    TransitPlanet,
    Transits,
)  # fmt: skip
from engine.positions import aspected_signs, body_positions, point, separation

FOCUS_HOUSES = (2, 7, 10, 11)
CONJUNCTION_ORB = 5.0
DAYS_BACK, DAYS_AHEAD = 365, 548  # 12 months and 18 months
STAY_PLANETS = tuple(p for p in PLANETS if p != "moon")  # the Moon changes sign every two days
CROSSING_PLANETS = ("mars", "jupiter", "saturn", "rahu", "ketu")
STATION_PLANETS = ("mars", "jupiter", "saturn")  # the mean node never stands still
FAST_PLANETS = ("sun", "mars", "mercury", "venus")
DEGREE_HIT_DAYS = 60
EPISODE_GAP = timedelta(days=730)  # two Sade Satis are some twenty years apart
SATURN_LOOK_BACK = timedelta(days=int(10 * 365.25))  # a Sade Sati, with its returns, lasts up to about eight years


def _sign_change(longitudes_of, jd: float, sign: int, step: float) -> float:
    """The moment the planet leaves `sign`, going from `jd` backwards (step < 0) or forwards (step > 0): a period
    that runs past the range looked at is given with its real start and end, never with the range's edge."""
    inside = jd
    for _ in range(40):  # 40 x 60 grid points of 4 days: more than any stay lasts
        grid = [inside + step * k for k in range(1, 61)]
        signs = [int(x // 30) for x in longitudes_of(grid)]
        out = next((k for k, s in enumerate(signs) if s != sign), None)
        if out is None:
            inside = grid[-1]
            continue
        lo, hi = (grid[out], grid[out - 1] if out else inside)  # lo is outside the sign, hi inside
        while abs(hi - lo) > 0.005:
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if int(longitudes_of([mid])[0] // 30) != sign else (lo, mid)
        return hi
    return inside


def sign_periods(
    planet: str, start: date, end: date, settings: EngineSettings, offset_minutes: float = 0
) -> list[SignPeriod]:
    """Stays of a slow planet in each sign, retrograde re-entries included, exact to one day. Dates are local dates
    at the given time offset, as in `timeline`."""
    from engine.ephemeris import get_ephemeris

    eph = get_ephemeris()

    def sign_at(jd: float) -> int:
        return int(eph.longitudes([jd], planet, settings.ayanamsa)[0] // 30)

    shift = offset_minutes / 1440

    def local_date(jd: float) -> date:
        return date.fromordinal(int(jd + shift - 1721424.5 + 1e-6))

    first, last = (d.toordinal() + 1721424.5 - shift for d in (start, end))  # local midnights
    grid = [first + 4.0 * k for k in range(int((last - first) / 4) + 1)] + [last]
    signs = [int(x // 30) for x in eph.longitudes(grid, planet, settings.ayanamsa)]
    def many(jds: list[float]):
        return eph.longitudes(jds, planet, settings.ayanamsa)

    begin, current = _sign_change(many, first, signs[0], -4.0), signs[0]
    out = []
    for k in range(1, len(grid)):
        if signs[k] == current:
            continue
        lo, hi = grid[k - 1], grid[k]
        while hi - lo > 0.005:
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if sign_at(mid) == current else (lo, mid)
        out.append(SignPeriod(sign=current, start=local_date(begin), end=local_date(hi)))
        begin, current = hi, signs[k]
    leaves = _sign_change(many, last, current, 4.0)
    out.append(SignPeriod(sign=current, start=local_date(begin), end=local_date(leaves)))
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


def saturn_episodes(statuses: list[SaturnStatus], today: date) -> list[SaturnEpisode]:
    """Stays of one kind less than EPISODE_GAP apart are one period: Saturn steps back for some months and returns."""
    out: list[SaturnEpisode] = []
    for s in sorted(statuses, key=lambda s: s.start):
        last = next((e for e in reversed(out) if e.kind == s.kind), None)
        if last and s.start - last.end < EPISODE_GAP:
            last.stays.append(s)
            last.end = s.end
        else:
            out.append(SaturnEpisode(kind=s.kind, start=s.start, end=s.end, stays=[s]))
    return [e for e in out if e.end > today]


def _touched(planet: str, sign: int) -> set[int]:
    return {sign, *aspected_signs(planet, sign)}


def double_transits(
    saturn: list[SignPeriod], jupiter: list[SignPeriod], base_sign: int, houses: tuple[int, ...] = FOCUS_HOUSES
) -> list[DoubleTransit]:
    """Both Saturn and Jupiter occupy or aspect a house's sign. Accepts any sign stays with sign, start and end."""
    out: list[DoubleTransit] = []
    for house in houses:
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


def natal_points(chart: Chart) -> dict[str, float]:
    return {"lagna": chart.lagna.longitude, **{p: chart.planets[p].longitude for p in PLANETS}}


def natal_hits(planet: str, longitude: float, natal: dict[str, float]) -> list[NatalHit]:
    """Joined: same sign and within 5 degrees. Aspect: the full sign aspects of BPHS ch. 26 (Mars also 4 and 8,
    Jupiter 5 and 9, Saturn 3 and 10); the nodes are given the 7th only."""
    sign = int(longitude // 30)
    aspected = set(aspected_signs(planet, sign))
    out = []
    for name, natal_longitude in natal.items():
        natal_sign = int(natal_longitude // 30)
        orb = separation(longitude, natal_longitude)
        if natal_sign == sign and orb <= CONJUNCTION_ORB:
            out.append(NatalHit(point=name, kind="conjunct", orb=round(orb, 2)))
        elif natal_sign in aspected:
            out.append(NatalHit(point=name, kind="aspect"))
    return out


def _offset(longitude: float, target: float) -> float:
    return (longitude - target + 180) % 360 - 180


def degree_hits(planet: str, longitudes: list[float], natal: dict[str, float]) -> list[DegreeHit]:
    """The first day, among daily longitudes from the report date, on which the planet stands within 5 degrees of a
    natal point or of an exact full aspect on it (BPHS ch. 26)."""
    places = (1, 7, *SPECIAL_ASPECTS.get(planet, ()))
    out = []
    for name, target in natal.items():
        for place in places:
            for day, longitude in enumerate(longitudes):
                if separation((longitude + (place - 1) * 30) % 360, target) <= CONJUNCTION_ORB:
                    out.append(DegreeHit(planet=planet, point=name, place=place, days=day))
                    break
    return out


def timeline(chart: Chart, today: date) -> tuple[list[SignStay], list[TransitEvent], list[DegreeHit]]:
    """Sign stays from 12 months back to 18 months ahead, and the dated events of the next 18 months: ingresses,
    stations of Mars, Jupiter and Saturn, and exact crossings of the natal lagna, Moon, Sun and dasha lords by the
    slow planets and Mars. Dates are local dates at the birth place's time offset."""
    from engine.ephemeris import get_ephemeris

    eph = get_ephemeris()
    settings = chart.settings
    shift = chart.time.utc_offset_minutes / 1440
    start, end = today - timedelta(days=DAYS_BACK), today + timedelta(days=DAYS_AHEAD)
    grid = [start.toordinal() + 1721424.5 - shift + k for k in range((end - start).days + 1)]  # local midnights

    def local_date(jd: float) -> date:
        return date.fromordinal(int(jd + shift - 1721424.5))

    natal = natal_points(chart)
    targets = ["moon", "sun"] + ([] if chart.time_dependent else ["lagna"])
    targets += [d.lord for d in chart.running_dasha(today)]
    targets = list(dict.fromkeys(targets))

    stays: list[SignStay] = []
    events: list[TransitEvent] = []
    hits: list[DegreeHit] = []
    natal_known = {k: v for k, v in natal.items() if k != "lagna" or not chart.time_dependent}
    for planet in STAY_PLANETS:

        def longitude_at(jd: float, planet: str = planet) -> float:
            return eph.longitudes([jd], planet, settings.ayanamsa, settings.true_node)[0]

        def root(lo: float, hi: float, before, at=longitude_at) -> float:
            while hi - lo > 0.005:  # about seven minutes
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if before(at(mid)) else (lo, mid)
            return hi

        longitudes = [float(x) for x in eph.longitudes(grid, planet, settings.ayanamsa, settings.true_node)]

        if planet in FAST_PLANETS:
            hits += degree_hits(planet, longitudes[DAYS_BACK : DAYS_BACK + DEGREE_HIT_DAYS + 1], natal_known)

        def add(kind: str, jd: float, longitude: float, at: str = "", planet: str = planet) -> None:
            day = local_date(jd)
            if day >= today:
                data = point(longitude)
                events.append(
                    TransitEvent(planet=planet, kind=kind, date=day, sign=data["sign"],
                                 degree=round(data["degree"], 2), point=at)
                )  # fmt: skip

        def many(jds: list[float], planet: str = planet):
            return eph.longitudes(jds, planet, settings.ayanamsa, settings.true_node)

        sign = int(longitudes[0] // 30)
        entered = local_date(_sign_change(many, grid[0], sign, -4.0))
        for k in range(1, len(grid)):
            now_sign = int(longitudes[k] // 30)
            if now_sign != sign:
                jd = root(grid[k - 1], grid[k], lambda x, s=sign: int(x // 30) == s)
                stays.append(SignStay(planet=planet, sign=sign, start=entered, end=local_date(jd)))
                entered, sign = local_date(jd), now_sign
                add("ingress", jd, now_sign * 30 + (0 if _offset(longitudes[k], longitudes[k - 1]) > 0 else 29.99))
            if planet in CROSSING_PLANETS:
                for name in targets:
                    a, b = _offset(longitudes[k - 1], natal[name]), _offset(longitudes[k], natal[name])
                    if (a < 0) != (b < 0) and abs(a - b) < 90:
                        jd = root(grid[k - 1], grid[k], lambda x, t=natal[name], s=a < 0: (_offset(x, t) < 0) == s)
                        add("crossing", jd, natal[name], name)
            if planet in STATION_PLANETS and k + 1 < len(grid):
                a, b = _offset(longitudes[k], longitudes[k - 1]), _offset(longitudes[k + 1], longitudes[k])
                if (a < 0) != (b < 0):
                    lo, hi = grid[k - 1], grid[k + 1]
                    while hi - lo > 0.02:
                        mid = (lo + hi) / 2
                        speed = eph.position(mid, planet, settings.ayanamsa, settings.true_node).speed
                        lo, hi = (mid, hi) if (speed < 0) == (a < 0) else (lo, mid)
                    add("direct" if a < 0 else "retrograde", hi, longitude_at(hi))
        leaves = local_date(_sign_change(many, grid[-1], sign, 4.0))
        stays.append(SignStay(planet=planet, sign=sign, start=entered, end=leaves))
    events.sort(key=lambda e: (e.date, PLANETS.index(e.planet), e.kind, e.point))
    return stays, events, hits


def compute_transits(chart: Chart, as_of: date | None = None, years_ahead: int = 10) -> Transits:
    # today where the chart's clock runs (IST for a birth in India), not wherever the server is
    today = as_of or (datetime.now(UTC) + timedelta(minutes=chart.time.utc_offset_minutes)).date()
    noon = datetime.combine(today, time(12)) - timedelta(minutes=chart.time.utc_offset_minutes)
    jd = noon.toordinal() + 1721424.5 + (noon.hour + noon.minute / 60) / 24
    positions = body_positions(jd, chart.settings)
    natal = natal_points(chart)
    if chart.time_dependent:
        natal.pop("lagna")  # without a birth time the lagna degree means nothing
    base = chart.lagna.sign if chart.analysis_reference == "lagna" else chart.moon_sign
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
                house_from_lagna=(sign - base) % 12 + 1,  # the Moon when the time is unknown
                house_from_moon=(sign - chart.moon_sign) % 12 + 1,
                bav_bindus=chart.bav[name][sign] if name in chart.bav else None,
                nakshatra=point(p.longitude)["nakshatra"],
                pada=point(p.longitude)["pada"],
                hits=natal_hits(name, p.longitude, natal),
            )
        )
    start, end = today - timedelta(days=int(3 * 365.25)), today + timedelta(days=int(years_ahead * 365.25))
    saturn = sign_periods("saturn", today - SATURN_LOOK_BACK, end, chart.settings, chart.time.utc_offset_minutes)
    jupiter = sign_periods("jupiter", start, end, chart.settings, chart.time.utc_offset_minutes)
    stays, events, hits = timeline(chart, today)
    statuses = saturn_statuses(saturn, chart.moon_sign, today)
    return Transits(
        stays=stays,
        events=events,
        degree_hits=hits,
        as_of=today,
        planets=planets,
        saturn_periods=[s for s in statuses if s.end > today],
        saturn_episodes=saturn_episodes(statuses, today),
        saturn_signs=[p for p in saturn if p.end > today],
        jupiter_signs=[p for p in jupiter if p.end > today],
        double_transits=[d for d in double_transits(saturn, jupiter, base) if d.end > today],
    )


# Birth-to-100 lists (change order 14). The ephemeris covers 1850-2149; the sign search looks some years past its
# ends, so the range asked for is kept inside these.
LIFETIME_FIRST, LIFETIME_LAST = date(1853, 1, 1), date(2145, 1, 1)


def saturn_lifetime(chart: Chart, years: int = 100) -> tuple[list[SaturnEpisode], bool]:
    """Every Sade Sati and Ashtama Shani that touches the first `years` years of life, whole (retrograde returns and
    the breaks between stays included), and whether the ephemeris covered all of them."""
    birth = chart.birth.birth_date
    last_birthday = birth + timedelta(days=round(years * 365.25))
    start, end = max(birth - SATURN_LOOK_BACK, LIFETIME_FIRST), min(last_birthday + SATURN_LOOK_BACK, LIFETIME_LAST)
    periods = sign_periods("saturn", start, end, chart.settings, chart.time.utc_offset_minutes)
    episodes = saturn_episodes(saturn_statuses(periods, chart.moon_sign, birth), date.min)
    complete = last_birthday <= LIFETIME_LAST and birth >= LIFETIME_FIRST
    return [e for e in episodes if e.end > birth and e.start < last_birthday], complete
