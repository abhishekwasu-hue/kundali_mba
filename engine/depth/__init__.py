"""Chart-specific depth (change order 11): computed facts and matched classical rules, no prose.

Contract: docs/modules/depth.md. `compute_depth` is the one entry point for a report; `past.rank_candidates` is the
separate, on-demand birth-time aid (S8).
"""

from datetime import UTC, date, datetime, timedelta

from engine.depth import houses, natal, past, periods, timeline
from engine.depth.conditions import matches
from engine.depth.config import load_settings
from engine.depth.context import Context
from engine.depth.strength import weigh
from engine.models import Chart

__all__ = ["compute_depth", "load_settings", "matches", "weigh"]


def compute_depth(chart: Chart, as_of: date | None = None, settings: dict | None = None, windows=()) -> dict:
    """`windows`: the report's question windows (A3) as mappings or objects with start, end and, optionally,
    subject and kind; the engine only places them in their years."""
    as_of = as_of or (datetime.now(UTC) + timedelta(minutes=chart.time.utc_offset_minutes)).date()
    ctx = Context(chart, as_of, load_settings(settings))
    return {
        "as_of": as_of,
        "provisional": chart.time_dependent,  # houses are counted from the Moon when the time is unknown
        "strength": ctx.strengths,
        "houses": houses.analyse(ctx),
        "antardashas": periods.antardashas(ctx),
        "pratyantars": periods.pratyantars(ctx),
        "nakshatra": natal.nakshatra(ctx),
        "jaimini": natal.jaimini_layer(ctx),
        "avasthas": natal.avasthas(ctx),
        "timeline": timeline.years(ctx, windows),
        "past_periods": past.past_periods(ctx),
    }
