"""What every engine needs, worked out once per chart."""

from datetime import date, timedelta

from engine.constants import PLANETS
from engine.depth.conditions import moon_waxing, natural_benefics, yogakarakas
from engine.depth.strength import weigh
from engine.models import Chart, DashaPeriod


class Context:
    def __init__(self, chart: Chart, as_of: date, cfg: dict) -> None:
        self.chart, self.as_of, self.cfg = chart, as_of, cfg
        self.strengths = {p: weigh(chart, p, cfg) for p in PLANETS}
        self.benefics = natural_benefics(chart)
        self.yogakarakas = yogakarakas(chart)
        self.waxing = moon_waxing(chart)
        # the 120 years after birth and the cycle after them (very old birth dates)
        self.mahadashas: list[DashaPeriod] = chart.timeline

    def running(self, day: date) -> int:
        """Index of the Mahadasha of that day."""
        return next((i for i, m in enumerate(self.mahadashas) if m.start <= day < m.end), len(self.mahadashas) - 1)

    def antardashas_between(self, start: date, end: date):
        for m in self.mahadashas:
            if m.end > start and m.start < end:
                for a in m.children:
                    if a.end > start and a.start < end:
                        yield m, a

    def add_years(self, day: date, years: int) -> date:
        try:
            return day.replace(year=day.year + years)
        except ValueError:  # 29 February
            return day.replace(year=day.year + years, day=28)

    def days(self, n: float) -> timedelta:
        return timedelta(days=n)
