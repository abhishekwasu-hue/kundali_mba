"""B3: the Mahadasha table from birth to 120 years, with the periods running on the report date.

Every start and end is the period's own computed date; nothing is cut at birth or at the end of the table.
"""

from datetime import date, timedelta

from pydantic import BaseModel

from engine.models import Chart, DashaPeriod
from engine.partb.day import unknown_time
from engine.partb.settings import PartBSettings, load_settings


class PeriodRow(BaseModel):
    lord: str
    start: date
    end: date
    current: bool = False
    next: bool = False
    started_before_birth: bool = False
    ended_before_birth: bool = False
    continues_beyond_table: bool = False


class DashaTable(BaseModel):
    available: bool  # False without a birth time: the dates could be years out
    as_of: date
    table_end: date | None = None
    mahadashas: list[PeriodRow] = []
    current: list[PeriodRow] = []  # Mahadasha, Antardasha, Pratyantar on the report date
    current_antardashas: list[PeriodRow] = []
    next_antardashas: list[PeriodRow] = []


def dasha_table(chart: Chart, as_of: date, settings: PartBSettings | None = None) -> DashaTable:
    settings = settings or load_settings()
    if unknown_time(chart):
        return DashaTable(available=False, as_of=as_of)
    born = chart.birth.birth_date
    end = born + timedelta(days=round(settings.dasha_table.years * chart.settings.dasha_year_days))
    running = chart.running_dasha(as_of) if born <= as_of else []

    def row(p: DashaPeriod, **flags) -> PeriodRow:
        return PeriodRow(
            lord=p.lord, start=p.start, end=p.end, started_before_birth=p.start < born < p.end,
            ended_before_birth=p.end <= born, continues_beyond_table=p.end > end, **flags,
        )  # fmt: skip

    timeline = chart.timeline
    mahas = [p for p in timeline if p.end > born and p.start < end]
    now = running[0] if running else None
    following = None
    if now is not None:
        following = next((p for p in timeline if p.start >= now.end), None)

    def antardashas(maha: DashaPeriod | None) -> list[PeriodRow]:
        if maha is None:
            return []
        return [row(p, current=len(running) > 1 and p == running[1]) for p in maha.children]

    return DashaTable(
        available=True,
        as_of=as_of,
        table_end=end,
        mahadashas=[row(p, current=p == now, next=p == following) for p in mahas],
        current=[row(p, current=True) for p in running],
        current_antardashas=antardashas(now),
        next_antardashas=antardashas(following),
    )
