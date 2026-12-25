"""B1: birth panchang and avakahada chakra."""

from datetime import datetime

from pydantic import BaseModel

from engine.constants import SIGN_LORDS, VIMSHOTTARI, WEEKDAY_LORDS, WEEKDAYS
from engine.matching import NAKSHATRA_GANA, NAKSHATRA_YONI, SIGN_VARNA, MoonPosition, nadi_of, vashya
from engine.models import Chart
from engine.panchang import karana_name, sun_times
from engine.partb.day import positions_over, stable, unknown_time
from engine.partb.settings import PartBSettings, load_settings

PAYA_BY_HOUSE = {1: "gold", 6: "gold", 11: "gold", 2: "silver", 5: "silver", 9: "silver",
                 3: "copper", 7: "copper", 10: "copper", 4: "iron", 8: "iron", 12: "iron"}  # fmt: skip


class BirthPanchang(BaseModel):
    """None: not known without the birth time (or, for paya, switched off)."""

    vaar: str | None
    vaar_lord: str | None
    vaar_basis: str | None  # "sunrise", or "civil_no_sunrise" where the sun does not rise that day
    sunrise: datetime | None
    sunset: datetime | None
    tithi: int | None  # 1..30
    paksha: str | None
    nakshatra: int | None
    pada: int | None
    yoga: int | None  # 1..27
    karana: str | None
    moon_sign: int | None
    rashi_lord: str | None
    nakshatra_lord: str | None
    varna: str | None
    vashya: str | None
    yoni: str | None
    gana: str | None
    nadi: str | None
    paya: str | None


def _limbs(chart: Chart, positions: dict) -> dict:
    sun, moon = positions["sun"].longitude, positions["moon"].longitude
    m = MoonPosition.from_longitude(moon)
    elongation = (moon - sun) % 360
    tithi = int(elongation // 12) + 1
    return {
        "tithi": tithi,
        "paksha": "shukla" if tithi <= 15 else "krishna",
        "nakshatra": m.nakshatra,
        "pada": m.pada,
        "yoga": int((sun + moon) % 360 // (360 / 27)) + 1,
        "karana": karana_name(elongation),
        "moon_sign": m.sign,
        "rashi_lord": SIGN_LORDS[m.sign],
        "nakshatra_lord": VIMSHOTTARI[m.nakshatra % 9][0],
        "varna": SIGN_VARNA[m.sign],
        "vashya": vashya(m),
        "yoni": NAKSHATRA_YONI[m.nakshatra],
        "gana": NAKSHATRA_GANA[m.nakshatra],
        "nadi": nadi_of(m.nakshatra),
    }


def birth_panchang(chart: Chart, settings: PartBSettings | None = None) -> BirthPanchang:
    settings = settings or load_settings()
    rows = [_limbs(chart, p) for p in positions_over(chart)]
    out = {key: stable([r[key] for r in rows]) for key in rows[0]}
    day = dict.fromkeys(("vaar", "vaar_lord", "vaar_basis", "sunrise", "sunset", "paya"))
    if not unknown_time(chart):
        birth = chart.birth
        rise = sun_times(chart.time.jd_ut, birth.latitude, birth.longitude)[0]
        has_rise = rise is not None and chart.time.jd_ut - rise < 1.5
        vaar = chart.panchang.vara
        if not has_rise:  # weekday of the local civil date
            vaar = WEEKDAYS[(birth.birth_date.weekday() + 1) % 7]
        day = {
            "vaar": vaar,
            "vaar_lord": WEEKDAY_LORDS[WEEKDAYS.index(vaar)],
            "vaar_basis": "sunrise" if has_rise else "civil_no_sunrise",
            "sunrise": chart.panchang.sunrise if has_rise else None,
            "sunset": chart.panchang.sunset if has_rise else None,
            "paya": PAYA_BY_HOUSE[chart.planets["moon"].house] if settings.panchang.paya_method != "off" else None,
        }
    return BirthPanchang(**out, **day)
