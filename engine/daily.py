"""Day panchang for any civil date and place, with end times and the day's time divisions.

The five limbs are those running at sunrise and every one that starts before the next sunrise. Sunrise is the engine's
Hindu sunrise (centre of the disc, no refraction); moonrise and moonset are the almanac ones (upper limb, refraction).
`basis` strings name the classical text or the standard method only; they are not for user-facing reports.
"""

from datetime import UTC, datetime, time, timedelta, timezone, tzinfo
from datetime import date as Date
from zoneinfo import ZoneInfo

from pydantic import BaseModel

from engine.constants import NAKSHATRAS, WEEKDAY_LORDS, WEEKDAYS
from engine.ephemeris import get_ephemeris
from engine.models import BirthInput, EngineSettings
from engine.panchang import karana_name
from engine.timezones import jd_to_datetime, resolve_time, zone_for

_TITHI = [
    "pratipada", "dwitiya", "tritiya", "chaturthi", "panchami", "shashthi", "saptami",
    "ashtami", "navami", "dashami", "ekadashi", "dwadashi", "trayodashi", "chaturdashi",
]  # fmt: skip
TITHIS = [f"shukla_{n}" for n in _TITHI] + ["purnima"] + [f"krishna_{n}" for n in _TITHI] + ["amavasya"]
YOGAS = [
    "vishkambha", "priti", "ayushman", "saubhagya", "shobhana", "atiganda", "sukarma", "dhriti", "shula",
    "ganda", "vriddhi", "dhruva", "vyaghata", "harshana", "vajra", "siddhi", "vyatipata", "variyana",
    "parigha", "shiva", "siddha", "sadhya", "shubha", "shukla", "brahma", "indra", "vaidhriti",
]  # fmt: skip

# Eighth of the daytime (1-8), Sunday first. Standard weekday method (Muhurta Chintamani tradition).
RAHU_PART = [8, 2, 7, 5, 6, 4, 3]
YAMAGANDA_PART = [5, 4, 3, 2, 1, 7, 6]
GULIKA_PART = [7, 6, 5, 4, 3, 2, 1]
# Choghadiya in the order they follow each other by day; a day starts with its weekday lord's own one.
CHOGHADIYA = ["udveg", "char", "labh", "amrit", "kaal", "shubh", "rog"]
CHOGHADIYA_LORDS = ["sun", "venus", "mercury", "moon", "saturn", "jupiter", "mars"]
CHOGHADIYA_QUALITY = {
    "amrit": "good", "shubh": "good", "labh": "good", "char": "neutral",
    "udveg": "bad", "kaal": "bad", "rog": "bad",
}  # fmt: skip
# Chaldean order of the planets, slowest first: each hora passes to the next one.
HORA_ORDER = ["saturn", "jupiter", "mars", "sun", "venus", "mercury", "moon"]

BASIS = {
    "tithi": "Surya Siddhanta: each twelve degrees of the Moon's distance from the Sun",
    "vara": "Surya Siddhanta: the weekday runs from sunrise to sunrise",
    "nakshatra": "BPHS: the sidereal zodiac in twenty-seven equal parts, taken by the Moon",
    "yoga": "Surya Siddhanta: the sum of the Sun and Moon longitudes in twenty-seven equal parts",
    "karana": "Surya Siddhanta: half a tithi, four fixed and seven repeating",
    "sunrise": "Widely published Hindu sunrise: centre of the disc on the horizon",
    "moonrise": "Standard almanac method: upper limb with refraction and parallax",
    "rahu_kalam": "Widely published standard method: a weekday's eighth of the daytime",
    "yamaganda": "Widely published standard method: a weekday's eighth of the daytime",
    "gulika": "Widely published standard method: a weekday's eighth of the daytime",
    "abhijit": "Muhurta Chintamani: the middle one of the day's fifteen muhurtas, not used on Wednesday",
    "choghadiya": "Widely published standard method: eight parts of day and of night by weekday",
    "hora": "Surya Siddhanta: planetary hours in order of speed, starting with the weekday lord",
}


class Limb(BaseModel):
    number: int  # 1-based: tithi 1..30, nakshatra 1..27, yoga 1..27, karana half-tithi 1..60
    id: str
    ends: datetime


class Period(BaseModel):
    id: str
    start: datetime
    end: datetime
    quality: str = ""  # good / neutral / bad, choghadiya only
    usable: bool = True  # False: Abhijit on Wednesday


class DayPanchang(BaseModel):
    date: Date
    zone: str
    vara: str
    sunrise: datetime
    sunset: datetime
    next_sunrise: datetime
    moonrise: datetime | None  # within the civil day; None on the day the Moon does not rise
    moonset: datetime | None
    moon_sign: int  # at sunrise, 0 = Aries
    tithi: list[Limb]
    nakshatra: list[Limb]
    yoga: list[Limb]
    karana: list[Limb]
    rahu_kalam: Period
    yamaganda: Period
    gulika: Period
    abhijit: Period
    choghadiya: list[Period]  # 8 by day, then 8 by night
    hora: list[Period]  # 12 by day, then 12 by night; id is the ruling planet
    basis: dict[str, str]


def _weekday(day: Date) -> int:
    return (day.weekday() + 1) % 7  # 0 = Sunday


def choghadiya_names(weekday: int) -> list[str]:
    """Eight day and eight night names. By night the first is the fifth weekday's, and the step is five places."""
    first = CHOGHADIYA_LORDS.index(WEEKDAY_LORDS[weekday])
    night = CHOGHADIYA_LORDS.index(WEEKDAY_LORDS[(weekday + 4) % 7])
    return [CHOGHADIYA[(first + i) % 7] for i in range(8)] + [CHOGHADIYA[(night + 5 * i) % 7] for i in range(8)]


def hora_lords(weekday: int) -> list[str]:
    first = HORA_ORDER.index(WEEKDAY_LORDS[weekday])
    return [HORA_ORDER[(first + i) % 7] for i in range(24)]


def _split(start: datetime, end: datetime, parts: int) -> list[tuple[datetime, datetime]]:
    # Split elapsed time, not wall-clock time: subtraction inside one ZoneInfo ignores a clock change.
    first, last = start.astimezone(UTC), end.astimezone(UTC)
    edges = [(first + (last - first) * i / parts).astimezone(start.tzinfo) for i in range(parts + 1)]
    return list(zip(edges, edges[1:], strict=False))


def day_divisions(weekday: int, sunrise: datetime, sunset: datetime, next_sunrise: datetime) -> dict:
    """Every weekday and daylight based period, from the three times alone."""
    eighths = _split(sunrise, sunset, 8)

    def eighth(name: str, table: list[int]) -> Period:
        start, end = eighths[table[weekday] - 1]
        return Period(id=name, start=start, end=end)

    muhurta = _split(sunrise, sunset, 15)[7]
    chogs = eighths + _split(sunset, next_sunrise, 8)
    horas = _split(sunrise, sunset, 12) + _split(sunset, next_sunrise, 12)
    return {
        "rahu_kalam": eighth("rahu_kalam", RAHU_PART),
        "yamaganda": eighth("yamaganda", YAMAGANDA_PART),
        "gulika": eighth("gulika", GULIKA_PART),
        "abhijit": Period(id="abhijit", start=muhurta[0], end=muhurta[1], usable=weekday != 3),
        "choghadiya": [
            Period(id=name, start=a, end=b, quality=CHOGHADIYA_QUALITY[name])
            for name, (a, b) in zip(choghadiya_names(weekday), chogs, strict=True)
        ],
        "hora": [Period(id=p, start=a, end=b) for p, (a, b) in zip(hora_lords(weekday), horas, strict=True)],
    }


def _boundary(jd: float, value, span: float) -> tuple[int, float]:
    """(0-based part running at jd, the moment it ends) for an ever-increasing angle. Secant iteration."""
    start = value(jd)
    index = int(start // span)
    target = (index + 1) * span

    def gap(moment: float) -> float:
        return (target - value(moment) + 180) % 360 - 180

    x0, g0 = jd, target - start
    x1 = jd + g0 / 13
    for _ in range(12):
        g1 = gap(x1)
        if abs(g1) < 1e-6 or g1 == g0:
            break
        x0, g0, x1 = x1, g1, x1 - g1 * (x1 - x0) / (g1 - g0)
    return index, x1


def _zone(day: Date, lat: float, lon: float, offset_minutes: float | None) -> tuple[str, tzinfo]:
    if offset_minutes is not None:
        return "explicit", timezone(timedelta(minutes=offset_minutes))
    name = zone_for(lat, lon)
    if name in ("Asia/Kolkata", "Asia/Calcutta"):  # historical Indian civil time
        resolved = resolve_time(BirthInput(birth_date=day, latitude=lat, longitude=lon))
        return name, timezone(timedelta(minutes=resolved.utc_offset_minutes))
    return name, ZoneInfo(name)


def day_panchang(
    day: Date,
    lat: float,
    lon: float,
    utc_offset_minutes: float | None = None,
    settings: EngineSettings | None = None,
) -> DayPanchang:
    """Raises ValueError where the Sun does not rise or set that day, EphemerisRangeError outside the data."""
    settings = settings or EngineSettings()
    eph = get_ephemeris()
    zone, tz = _zone(day, lat, lon, utc_offset_minutes)
    midnight = datetime.combine(day, time(), tzinfo=tz).timestamp() / 86400 + 2440587.5

    def local(jd: float) -> datetime:
        return (jd_to_datetime(jd) + timedelta(seconds=0.5)).astimezone(tz).replace(microsecond=0)

    rise = eph.next_sun_event(midnight, lat, lon, "rise")
    sset = None if rise is None else eph.next_sun_event(rise, lat, lon, "set")
    following = None if sset is None else eph.next_sun_event(sset, lat, lon, "rise")
    if following is None:
        raise ValueError("no sunrise or sunset at this place on this date")

    def longitude(body: str, jd: float) -> float:
        return eph.longitudes([jd], body, settings.ayanamsa)[0]

    def elongation(jd: float) -> float:
        return (longitude("moon", jd) - longitude("sun", jd)) % 360

    def limbs(value, span: float, name) -> list[Limb]:
        out, jd = [], rise
        while jd < following:
            index, end = _boundary(jd, value, span)
            out.append(Limb(number=index + 1, id=name(index), ends=local(end)))
            jd = end + 1e-4  # about nine seconds into the next part
        return out

    def karana(index: int) -> str:
        return karana_name(index * 6 + 3)

    next_midnight = datetime.combine(day + timedelta(days=1), time(), tzinfo=tz).timestamp() / 86400 + 2440587.5
    civil = next_midnight - midnight  # 23 or 25 hours when the clock changes
    moon_events = {e: eph.next_moon_event(midnight, lat, lon, e, days=civil) for e in ("rise", "set")}
    weekday = _weekday(day)
    sunrise, sunset, next_sunrise = local(rise), local(sset), local(following)
    return DayPanchang(
        date=day,
        zone=zone,
        vara=WEEKDAYS[weekday],
        sunrise=sunrise,
        sunset=sunset,
        next_sunrise=next_sunrise,
        moonrise=None if moon_events["rise"] is None else local(moon_events["rise"]),
        moonset=None if moon_events["set"] is None else local(moon_events["set"]),
        moon_sign=int(longitude("moon", rise) // 30),
        tithi=limbs(elongation, 12, TITHIS.__getitem__),
        nakshatra=limbs(lambda j: longitude("moon", j), 360 / 27, NAKSHATRAS.__getitem__),
        yoga=limbs(lambda j: (longitude("moon", j) + longitude("sun", j)) % 360, 360 / 27, YOGAS.__getitem__),
        karana=limbs(elongation, 6, karana),
        basis=BASIS,
        **day_divisions(weekday, sunrise, sunset, next_sunrise),
    )
