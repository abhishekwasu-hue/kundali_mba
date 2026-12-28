"""Section 2: birth panchang and avakahada chakra (PROMPT 10 B1) with the times used.

No ghatak or "favourable" table: the repository holds no cited source for them (docs/OPEN_QUESTIONS.md B551).
"""

from datetime import timedelta
from math import pi
from types import SimpleNamespace

from backend import i18n
from backend.narrator import partb_section
from engine.ephemeris import get_ephemeris
from engine.partb.panchang import birth_panchang

from ..contract import KV, Heading, Note, Section
from .cover import ayanamsa_text, intro, say


def _sidereal_hours(ctx) -> float:
    eph = get_ephemeris()
    theta = eph._sidereal_time(eph._time(ctx.chart.time.jd_ut), ctx.birth.longitude)[0]
    return theta * 12 / pi % 24


def build(ctx) -> Section:
    lang, chart = ctx.lang, ctx.chart
    t = lambda *p: say("basic", lang, *p)  # noqa: E731
    facts = SimpleNamespace(panchang=birth_panchang(chart))
    block = partb_section._Writer(chart, SimpleNamespace(as_of=ctx.as_of), lang, facts).panchang()
    blocks = [Heading(text=t("panchang")), *(Note(text=x) for x in block["lines"])]
    if block["tables"]:  # none when the unknown time leaves every row of the table open
        blocks.append(KV(rows=[tuple(row) for row in block["tables"][0]["rows"]]))
    rows = []
    if ctx.birth.time_accuracy != "unknown":
        lmt = chart.time.utc + timedelta(minutes=4 * ctx.birth.longitude)
        hours = _sidereal_hours(ctx)
        rows = [(t("lmt"), i18n.num(lmt.strftime("%H:%M:%S"), lang)),
                (t("sidereal"), i18n.num(f"{int(hours):02d}:{int(hours * 60 % 60):02d}", lang))]  # fmt: skip
    rows.append((t("ayanamsa"), ayanamsa_text(ctx)))
    blocks += [Heading(text=t("time"), level=3), KV(rows=rows)]
    return Section(id="basic", title=t("title"), intro=intro("basic", lang), blocks=blocks)
