"""The five limbs of the day. Surya Siddhanta ch. 2 (tithi, yoga, karana); the vara runs sunrise to sunrise."""

from datetime import timedelta

from engine.constants import WEEKDAYS
from engine.ephemeris import get_ephemeris
from engine.models import EngineSettings, Panchang
from engine.positions import point
from engine.timezones import jd_to_datetime

_MOVABLE = ["bava", "balava", "kaulava", "taitila", "gara", "vanija", "vishti"]


def karana_name(elongation: float) -> str:
    half = int(elongation % 360 // 6)  # 0..59
    if half == 0:
        return "kimstughna"
    if half >= 57:
        return ["shakuni", "chatushpada", "naga"][half - 57]
    return _MOVABLE[(half - 1) % 7]


def sun_times(jd_ut: float, lat: float, lon: float) -> tuple[float | None, float | None, float | None]:
    """(sunrise that began the current vedic day, the sunset after it, the next sunrise)."""
    eph = get_ephemeris()
    before = eph.next_sun_event(jd_ut - 1.05, lat, lon, "rise")
    if before is not None and before > jd_ut:  # sunrise drifts fast at high latitudes: look further back
        earlier = eph.next_sun_event(jd_ut - 2.1, lat, lon, "rise")
        before = earlier if earlier is not None and earlier <= jd_ut else None
    if before is None:
        return None, None, None
    following = eph.next_sun_event(before + 0.1, lat, lon, "rise")
    if following is not None and following <= jd_ut:
        before, following = following, eph.next_sun_event(following + 0.1, lat, lon, "rise")
    return before, eph.next_sun_event(before, lat, lon, "set"), following


def panchang(jd_ut: float, lat: float, lon: float, offset_minutes: float, settings: EngineSettings) -> Panchang:
    eph = get_ephemeris()
    sun = eph.position(jd_ut, "sun", settings.ayanamsa).longitude
    moon = eph.position(jd_ut, "moon", settings.ayanamsa).longitude
    elongation = (moon - sun) % 360
    tithi = int(elongation // 12) + 1
    shift = timedelta(minutes=offset_minutes)
    rise, sset, _ = sun_times(jd_ut, lat, lon)
    day_start = jd_to_datetime(rise if rise is not None else jd_ut) + shift
    nak = point(moon)
    return Panchang(
        tithi=tithi,
        paksha="shukla" if tithi <= 15 else "krishna",
        vara=WEEKDAYS[(day_start.weekday() + 1) % 7],
        nakshatra=nak["nakshatra"],
        nakshatra_pada=nak["pada"],
        yoga=int((sun + moon) % 360 // (360 / 27)) + 1,
        karana=karana_name(elongation),
        sunrise=(jd_to_datetime(rise) + shift).replace(tzinfo=None, microsecond=0) if rise else None,
        sunset=(jd_to_datetime(sset) + shift).replace(tzinfo=None, microsecond=0) if sset else None,
        moon_sign=nak["sign"],
    )
