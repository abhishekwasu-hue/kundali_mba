"""S1: the dated events of a chart, with houses, topics and importance. Pure functions.

Dasha periods: BPHS ch. 46 and 51. Transits and Saturn over the Moon: as engine/transits.py. The year of the
varshaphal starts at the solar return. Strength: backend/findings/scoring.planet_strength (change order 12).
The weights and lead times are in config/updates.yaml."""

from datetime import date, datetime, timedelta

from backend.findings.scoring import lord_of, planet_strength
from backend.updates.contract import TOPICS, Event, config, day_before
from engine.constants import SIGN_LORDS
from engine.models import Chart
from engine.timezones import jd_to_datetime
from engine.transits import compute_transits
from engine.varshaphal import solar_return

INGRESS_PLANETS = ("jupiter", "saturn", "rahu", "ketu")
STATIONS = ("jupiter", "saturn")  # Mercury only for those who chose it (S1.4)
CROSSINGS = ("mars", "jupiter", "saturn", "rahu", "ketu")  # natal_hit, as the alerts page
SIDEREAL_YEAR = 365.25636


def moon_based(chart: Chart) -> bool:
    """S2.1: the birth time is not sure, or the lagna is within the configured margin of a sign boundary."""
    margin = config()["cusp_margin_degrees"]
    degree = chart.lagna.longitude % 30
    return chart.birth.time_accuracy != "exact" or chart.lagna.near_border or min(degree, 30 - degree) < margin


class Frame:
    """The houses of a chart counted from the lagna, or from the Moon sign when the lagna is not sure."""

    def __init__(self, chart: Chart, topics: tuple[str, ...]) -> None:
        self.chart, self.moon = chart, moon_based(chart)
        self.base = chart.moon_sign if self.moon else chart.lagna.sign
        self.chosen = tuple(t for t in topics if t in TOPICS)

    def house(self, sign: int) -> int:
        return (sign - self.base) % 12 + 1

    def ruled(self, planet: str) -> list[int]:
        return sorted(self.house(s) for s, lord in enumerate(SIGN_LORDS) if lord == planet)

    def occupied(self, planet: str) -> list[int]:
        return [self.house(self.chart.planets[planet].sign)]

    def topics(self, houses: list[int]) -> list[str]:
        table = config()["topic_houses"]
        return [t for t in TOPICS if set(table[t]) & set(houses)]

    def significance(self, planet: str, houses: list[int] | None = None) -> float:
        """How much the lord of a period (or a transiting planet) means to this native (S1.3)."""
        w = config()["importance"]
        key = set(w["key_houses"])
        value = 0.0
        lagna_lord = None if self.moon else lord_of(self.chart, 1)
        if planet in (lagna_lord, SIGN_LORDS[self.chart.moon_sign]):
            value += w["lagna_or_moon_lord"]
        if set(self.ruled(planet)) & key:
            value += w["rules_key_house"]
        if set(self.occupied(planet)) & key:
            value += w["occupies_key_house"]
        chosen = {h for t in self.chosen for h in config()["topic_houses"][t]}
        if set(houses if houses is not None else self.ruled(planet) + self.occupied(planet)) & chosen:
            value += w["chosen_topic"]
        return round(value, 3)

    def event(self, kind: str, day: date, houses: list[int], *, sign: int | None = None, **fields) -> Event:
        w = config()["importance"]
        planet = fields.get("planet", "")
        significance = self.significance(planet, houses) if planet else 0.0
        strength = planet_strength(self.chart, planet) if planet else 0.0
        importance = w["kind"][kind] + w["significance_weight"] * significance + w["strength_weight"] * strength
        if sign is not None:
            fields |= {"house_from_moon": (sign - self.chart.moon_sign) % 12 + 1,
                       "house_from_lagna": None if self.moon else self.house(sign), "sign": sign}  # fmt: skip
        elif planet:
            natal = self.chart.planets[planet].sign
            fields |= {"house_from_moon": (natal - self.chart.moon_sign) % 12 + 1,
                       "house_from_lagna": None if self.moon else self.house(natal)}  # fmt: skip
        fields |= {"significance": significance, "importance": round(importance, 3), "moon_based": self.moon}
        return Event(kind=kind, date=day, houses=sorted(set(houses)), topics=self.topics(houses), **fields)


def _dashas(frame: Frame, today: date, until: date) -> list[Event]:
    """Antardasha changes (a new Mahadasha is its first Antardasha) and significant Pratyantar changes."""
    chart, out = frame.chart, []
    if chart.time_dependent:  # without a birth time the periods are not known
        return out
    threshold = config()["importance"]["pd_threshold"]
    # a quarter of an hour moves these dates by weeks, more than most Pratyantars last (RESEARCH_ANSWERS_BOOKS B805)
    fine = chart.birth.time_accuracy == "exact"

    def houses(lord: str) -> list[int]:
        return frame.ruled(lord) + frame.occupied(lord)

    for maha in chart.timeline:
        for antar in maha.children:
            if today <= antar.start <= until:
                level = "mahadasha" if antar.start == maha.start else "antardasha"
                lord = maha.lord if level == "mahadasha" else antar.lord
                out.append(frame.event("ad_change", antar.start, houses(lord), planet=lord, level=level,
                                       maha=maha.lord, antar=antar.lord, end=antar.end))  # fmt: skip
            for pd in antar.children:
                if not fine or pd.start == antar.start or not today <= pd.start <= until:
                    continue
                if frame.significance(pd.lord) < threshold:
                    continue
                out.append(frame.event("pd_change", pd.start, houses(pd.lord), planet=pd.lord, level="pratyantar",
                                       maha=maha.lord, antar=antar.lord, end=pd.end))  # fmt: skip
    return out


def _transits(frame: Frame, today: date, until: date) -> list[Event]:
    chart = frame.chart
    transits = compute_transits(chart, today, years_ahead=2)
    out = []
    for e in transits.events:
        if not today <= e.date <= until:
            continue
        here = [frame.house(e.sign)]
        if e.kind == "ingress" and e.planet in INGRESS_PLANETS:
            stay = next((s for s in transits.stays if s.planet == e.planet and s.start == e.date), None)
            out.append(frame.event("slow_ingress", e.date, here, planet=e.planet, sign=e.sign,
                                   end=stay.end if stay else None))  # fmt: skip
        elif e.kind == "crossing" and e.planet in CROSSINGS and not (e.point == "lagna" and frame.moon):
            out.append(frame.event("natal_hit", e.date, here, planet=e.planet, sign=e.sign, point=e.point))
        elif e.kind in ("retrograde", "direct") and e.planet in STATIONS:
            out.append(frame.event("station", e.date, here, planet=e.planet, sign=e.sign, motion=e.kind))
    moon = chart.moon_sign
    for s in transits.saturn_periods:
        if today <= s.start <= until:
            sign = (moon + (-1, 0, 1)[s.phase - 1]) % 12 if s.kind == "sade_sati" else (moon + 7) % 12
            kind = "sade_sati_phase" if s.kind == "sade_sati" else "ashtama_shani"
            out.append(frame.event(kind, s.start, [frame.house(sign)], planet="saturn", sign=sign, phase=s.phase,
                                   edge="start", end=s.end))  # fmt: skip
    for episode in transits.saturn_episodes:
        if today <= episode.end <= until:
            last = max(episode.stays, key=lambda s: s.end)
            sign = (moon + (-1, 0, 1)[last.phase - 1]) % 12 if episode.kind == "sade_sati" else (moon + 7) % 12
            kind = "sade_sati_phase" if episode.kind == "sade_sati" else "ashtama_shani"
            out.append(frame.event(kind, episode.end, [frame.house(sign)], planet="saturn", sign=sign,
                                   phase=last.phase, edge="end"))  # fmt: skip
    return out


def mercury_stations(chart: Chart, today: date, until: date) -> list[tuple[date, str, int]]:
    """(local date, "retrograde" | "direct", sign). Mercury keeps either motion for more than two weeks, so a daily
    grid misses no station."""
    from engine.ephemeris import get_ephemeris

    eph, settings = get_ephemeris(), chart.settings
    shift = chart.time.utc_offset_minutes / 1440

    def speed(jd: float) -> float:
        return eph.position(jd, "mercury", settings.ayanamsa, settings.true_node).speed

    first = today.toordinal() + 1721424.5 - shift  # local midnight
    out = []
    before = speed(first)
    for k in range(1, (until - today).days + 2):
        after = speed(first + k)
        if (before < 0) != (after < 0):
            lo, hi = first + k - 1, first + k
            while hi - lo > 0.02:
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if (speed(mid) < 0) == (before < 0) else (lo, mid)
            day = date.fromordinal(int(hi + shift - 1721424.5))
            if today <= day <= until:
                sign = int(eph.longitudes([hi], "mercury", settings.ayanamsa)[0] // 30)
                out.append((day, "direct" if before < 0 else "retrograde", sign))
        before = after
    return out


def birthdays(chart: Chart, today: date, until: date) -> list[tuple[date, int]]:
    """(local date of the solar return, calendar year of the varshaphal) within the window."""
    born = chart.birth.birth_date
    out = []
    for year in range(max(today.year - 1, born.year + 1), until.year + 1):
        jd = solar_return(chart.planets["sun"].longitude, chart.time.jd_ut + (year - born.year) * SIDEREAL_YEAR,
                          chart.settings.ayanamsa, chart.settings.apparent_positions)  # fmt: skip
        moment = jd_to_datetime(jd) + timedelta(minutes=chart.time.utc_offset_minutes)
        day = moment.date() if isinstance(moment, datetime) else moment
        if today <= day <= until:
            out.append((day, year))
    return out


def detect(chart: Chart, today: date, days: int, topics: tuple[str, ...] = (), *, mercury: bool = False) -> list[Event]:
    """Every event from `today` to `today + days`, by date and then importance (highest first)."""
    until = today + timedelta(days=days)
    frame = Frame(chart, tuple(topics))
    out = _dashas(frame, today, until) + _transits(frame, today, until)
    if mercury:
        out += [frame.event("station", day, [frame.house(sign)], planet="mercury", sign=sign, motion=motion)
                for day, motion, sign in mercury_stations(chart, today, until)]  # fmt: skip
    for day, _year in birthdays(chart, today, until):
        out.append(frame.event("birthday", day, []))
    return sorted(out, key=lambda e: (e.date, -e.importance, e.key))


def send_dates(event: Event) -> list[date]:
    """The days on which the event's message goes out (S1.4)."""
    return [day_before(event.date, n) for n in config()["lead_days"][event.kind]]
