"""With no birth time, a value is given only if it is the same through the whole birth day."""

from datetime import time

from engine.ephemeris import BodyPosition
from engine.models import Chart
from engine.positions import body_positions


def unknown_time(chart: Chart) -> bool:
    return chart.birth.time_accuracy == "unknown"


def day_instants(chart: Chart) -> list[float]:
    """Start, middle and last minute of the local birth day (Julian days, UT)."""
    t = time(12) if unknown_time(chart) else chart.birth.birth_time  # the engine reckons an unknown time as noon
    start = chart.time.jd_ut - (t.hour * 3600 + t.minute * 60 + t.second) / 86400
    return [start, start + 0.5, start + 1 - 1 / 1440]


def instants(chart: Chart) -> list[float]:
    return day_instants(chart) if unknown_time(chart) else [chart.time.jd_ut]


def positions_over(chart: Chart) -> list[dict[str, BodyPosition]]:
    return [body_positions(jd, chart.settings) for jd in instants(chart)]


def stable(values: list):
    """The common value, or None when they differ."""
    return values[0] if all(v == values[0] for v in values[1:]) else None
