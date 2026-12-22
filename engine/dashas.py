"""Vimshottari dasha to three levels, BPHS ch. 46 (periods) and ch. 51 (sub-periods)."""

from datetime import timedelta

from engine.constants import VIMSHOTTARI
from engine.models import DashaPeriod
from engine.positions import NAK
from engine.timezones import jd_to_datetime

TOTAL = 120


def vimshottari(moon_longitude: float, jd_ut: float, offset_minutes: float, year_days: float) -> list[DashaPeriod]:
    """Nine Mahadashas covering 120 years. The first one starts before birth (its elapsed part included)."""
    nak = moon_longitude % 360 / NAK
    first = int(nak) % 9
    start_jd = jd_ut - (nak - int(nak)) * VIMSHOTTARI[first][1] * year_days

    def day(jd: float):
        return (jd_to_datetime(jd) + timedelta(minutes=offset_minutes)).date()

    def build(start: float, index: int, years: float, depth: int) -> DashaPeriod:
        children = []
        if depth < 3:
            cursor = start
            for k in range(9):
                sub = (index + k) % 9
                sub_years = years * VIMSHOTTARI[sub][1] / TOTAL
                children.append(build(cursor, sub, sub_years, depth + 1))
                cursor += sub_years * year_days
        return DashaPeriod(
            lord=VIMSHOTTARI[index][0], start=day(start), end=day(start + years * year_days), children=children
        )

    out, cursor = [], start_jd
    for k in range(9):
        index = (first + k) % 9
        out.append(build(cursor, index, VIMSHOTTARI[index][1], 1))
        cursor += VIMSHOTTARI[index][1] * year_days
    return out
