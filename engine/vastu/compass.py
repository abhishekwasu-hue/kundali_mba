"""Directions: zones, the mean of several compass readings and magnetic declination (World Magnetic Model 2025)."""

import math
import warnings
from datetime import date as Date
from functools import lru_cache

from pygeomag import GeoMag

ZONES_8 = ("N", "NE", "E", "SE", "S", "SW", "W", "NW")
ZONES_16 = ("N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW")
ZONES_32 = (
    "N", "NbE", "NNE", "NEbN", "NE", "NEbE", "ENE", "EbN", "E", "EbS", "ESE", "SEbE", "SE", "SEbS", "SSE", "SbE",
    "S", "SbW", "SSW", "SWbS", "SW", "SWbW", "WSW", "WbS", "W", "WbN", "WNW", "NWbW", "NW", "NWbN", "NNW", "NbW",
)  # fmt: skip
_ZONES = {8: ZONES_8, 16: ZONES_16, 32: ZONES_32}

WMM_FROM = Date(2025, 1, 1)
WMM_UNTIL = Date(2029, 12, 31)


def zone_of(heading: float, n: int = 8) -> str:
    """Sector centred on each direction; the lower edge belongs to the sector (N of 8 is 337.5 up to 22.5)."""
    if n not in _ZONES:
        raise ValueError("zones are 8, 16 or 32")
    width = 360 / n
    return _ZONES[n][int(((heading + width / 2) % 360) // width) % n]


def average_heading(readings) -> dict:
    """Circular mean of headings ({heading, accuracy} or numbers) and the largest distance of one from it."""
    headings = [float(r["heading"] if isinstance(r, dict) else r) % 360 for r in readings]
    if not headings:
        raise ValueError("no compass reading")
    x = sum(math.cos(math.radians(h)) for h in headings)
    y = sum(math.sin(math.radians(h)) for h in headings)
    if math.hypot(x, y) < 1e-6 * len(headings):
        raise ValueError("the readings point opposite ways and have no average")
    mean = math.degrees(math.atan2(y, x)) % 360
    spread = max(abs((h - mean + 180) % 360 - 180) for h in headings)
    return {"magnetic": 0.0 if round(mean, 4) == 360 else round(mean, 4), "spread": round(spread, 4)}


@lru_cache
def _model() -> GeoMag:
    return GeoMag(coefficients_file="wmm/WMM_2025.COF")


def decimal_year(day: Date) -> float:
    start = Date(day.year, 1, 1)
    return day.year + (Date(day.year, day.month, day.day) - start).days / (Date(day.year + 1, 1, 1) - start).days


def declination(lat: float, lon: float, date) -> float:
    """Degrees east of true north at sea level: true heading = magnetic heading + declination."""
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("latitude or longitude out of range")
    day = Date(date.year, date.month, date.day)
    if not WMM_FROM <= day <= WMM_UNTIL:
        warnings.warn(f"WMM2025 is valid {WMM_FROM} to {WMM_UNTIL}; {day} is an extrapolation", stacklevel=2)
    result = _model().calculate(glat=lat, glon=lon, alt=0, time=decimal_year(day), allow_date_outside_lifespan=True)
    return float(result.d)
