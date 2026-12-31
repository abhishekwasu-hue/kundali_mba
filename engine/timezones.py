"""Civil time -> UTC, including historical Indian civil time.

References for the override table
- Indian Standard Time (UTC+5:30) from 1906-01-01; before that railways used Madras Time (UTC+5:21:10):
  Reed and Low, The Indian Year Book 1936-37, pp. 27-28, as cited in the IANA tz database, file `asia`.
- Bombay Time (UTC+4:51) stayed in civil use in Bombay until 1955; Calcutta Time (UTC+5:53:20) in Calcutta until
  1948: "Bombay Time", "Calcutta Time" and "Time in India", Wikipedia. Published sources give the YEAR only, so
  every birth in the last year is flagged and the user is asked.
- War time (IST + 1 hour) 1942-09-01 to 1945-10-15: "Time in India", Wikipedia; IANA tz database. The IANA database
  also lists 1941-10-01 to 1942-05-15 from one source its maintainers call dubious: that stretch is flagged and IST
  is the default.
"""

from datetime import UTC, date, datetime, time, timedelta
from functools import lru_cache
from math import asin, cos, radians, sin, sqrt
from zoneinfo import ZoneInfo

from engine.models import BirthInput, ResolvedTime, TimeStandard

IST, WAR, BOMBAY, CALCUTTA, MADRAS = 330.0, 390.0, 291.0, 353 + 20 / 60, 321 + 10 / 60
IST_START = date(1906, 1, 1)
WAR_START, WAR_END = datetime(1942, 9, 1), datetime(1945, 10, 15)
EARLY_WAR_START, EARLY_WAR_END = datetime(1941, 10, 1), datetime(1942, 5, 15)
# name, latitude, longitude, radius km, offset, last year in civil use
CITY_TIMES = [
    ("bombay_time", 19.0, 72.85, 40.0, BOMBAY, 1955),
    ("calcutta_time", 22.57, 88.36, 40.0, CALCUTTA, 1948),
]


class TimeZoneError(ValueError):
    pass


@lru_cache(maxsize=1)
def _finder():
    from timezonefinder import TimezoneFinder

    return TimezoneFinder(in_memory=True)


def zone_for(lat: float, lon: float, country: str = "") -> str:
    """`country` (when known) decides near a border, where the zone map is too coarse."""
    if country == "IN":
        return "Asia/Kolkata"
    name = _finder().timezone_at(lat=lat, lng=lon)
    if not name:
        raise TimeZoneError("no time zone for these coordinates")
    return name


def _distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = radians(lat1), radians(lat2)
    a = sin((p2 - p1) / 2) ** 2 + cos(p1) * cos(p2) * sin(radians(lon2 - lon1) / 2) ** 2
    return 12742 * asin(sqrt(a))


def _indian_options(local: datetime, lat: float, lon: float) -> tuple[list[TimeStandard], list[str]]:
    """Candidate standards, the default first."""
    lmt = TimeStandard(id="local_mean_time", utc_offset_minutes=lon * 4)
    ist = TimeStandard(id="ist", utc_offset_minutes=IST)
    war = TimeStandard(id="war_time", utc_offset_minutes=WAR)
    if local.date() < IST_START:
        return [TimeStandard(id="madras_time", utc_offset_minutes=MADRAS), lmt], ["before_ist"]
    options, notes = [ist], []
    if WAR_START <= local < WAR_END:
        options, notes = [war, ist], ["war_time"]
    elif EARLY_WAR_START <= local < EARLY_WAR_END:
        options, notes = [ist, war], ["early_war_time"]
    for name, clat, clon, radius, offset, last_year in CITY_TIMES:
        if local.year <= last_year and _distance_km(lat, lon, clat, clon) <= radius:
            city = TimeStandard(id=name, utc_offset_minutes=offset)
            # City time leads in peace years; the government war-time order leads during the war.
            options = options + [city] if "war_time" in notes else [city] + options
            notes.append(name if local.year < last_year else name + "_last_year")
    return options, notes


def _julian_day(utc: datetime) -> float:
    return (utc - datetime(2000, 1, 1, 12, tzinfo=UTC)).total_seconds() / 86400 + 2451545.0


def jd_to_datetime(jd: float) -> datetime:
    return datetime(2000, 1, 1, 12, tzinfo=UTC) + timedelta(days=jd - 2451545.0)


def resolve_time(birth: BirthInput) -> ResolvedTime:
    clock = time(12, 0) if birth.time_accuracy == "unknown" else birth.birth_time
    local = datetime.combine(birth.birth_date, clock.replace(tzinfo=None))
    zone = zone_for(birth.latitude, birth.longitude, birth.country)
    notes: list[str] = []
    options: list[TimeStandard] = []
    if birth.utc_offset_minutes is not None:
        chosen = TimeStandard(id="explicit", utc_offset_minutes=birth.utc_offset_minutes)
    elif zone in ("Asia/Kolkata", "Asia/Calcutta"):
        options, notes = _indian_options(local, birth.latitude, birth.longitude)
        chosen = options[0]
    else:
        tz = ZoneInfo(zone)
        first, second = (local.replace(tzinfo=tz, fold=f).utcoffset() for f in (0, 1))
        minutes = [first.total_seconds() / 60, second.total_seconds() / 60]
        options = [TimeStandard(id="civil", utc_offset_minutes=minutes[0])]
        if minutes[0] != minutes[1]:
            # The clock was moved: this time occurred twice (or was skipped).
            options.append(TimeStandard(id="civil_after_change", utc_offset_minutes=minutes[1]))
            notes.append("clock_change")
        chosen = options[0]
    if birth.time_standard and options:
        match = next((o for o in options if o.id == birth.time_standard), None)
        if not match:
            raise TimeZoneError(f"time standard {birth.time_standard!r} does not apply to this birth")
        chosen = match
    utc = (local - timedelta(minutes=chosen.utc_offset_minutes)).replace(tzinfo=UTC)
    return ResolvedTime(
        zone=zone,
        standard=chosen.id,
        utc_offset_minutes=chosen.utc_offset_minutes,
        utc=utc,
        jd_ut=_julian_day(utc),
        ambiguous=len(options) > 1 and not birth.time_standard,
        options=options if len(options) > 1 else [],
        notes=notes,
    )
