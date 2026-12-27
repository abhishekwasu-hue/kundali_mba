"""At a glance (C2.2): one table of verdicts with their key dates. Nothing private is ever listed here."""

from datetime import timedelta

from .. import common as c
from .. import phrases

# row -> (chapter, verdict, window purpose); the income row takes the first-ranked stream
ROWS = (("career", "career", "promotion"), ("career", "promotion", "promotion"), ("career", "foreign", "go_abroad"),
        ("income", "income", None), ("income", "business", "business_start"), ("income", "trading", "trading"),
        ("family", "marriage", "marriage"), ("family", "children", "children"),
        ("wealth", "property", "property_purchase"))  # fmt: skip


def _date(ctx, window: dict | None) -> str:
    if not window:
        return "-"
    return f"{c.day(window['start'], ctx)} ({phrases.period_text(window, ctx.lang)})"


def build(ctx):
    lang, chapters = ctx.lang, c.result(ctx)["chapters"]
    rows = []
    for chapter_id, name, purpose in ROWS:
        chapter = chapters[chapter_id]
        verdict = chapter["verdicts"].get(name)
        if purpose is None:
            purpose = chapter["data"]["streams"][0]["stream"]
        found = next((w for w in chapter["windows"].get(purpose, []) if w["end"] > ctx.as_of), None)
        rows.append([c.label("verdict", name, lang), c.level_cell(verdict["level"], lang) if verdict else "-",
                     _date(ctx, found)])  # fmt: skip
    periods = [p for p in c.result(ctx)["dasha_phala"]["rows"] if p["end"] > ctx.as_of]
    named = ("health", "current_dasha", "next_dasha")
    for name, period in zip(named, [periods[0] if periods else None, *periods[:2], None, None], strict=False):
        start = max(period["start"], ctx.as_of - timedelta(days=36500)) if period else None
        cell = c.mark_cell(c.VERDICT_MARKS[period["verdict"]], lang) if period and name != "health" else "-"
        when = f"{c.day(start, ctx)} ({phrases.period_text(period, lang)})" if period else "-"
        rows.append([c.label("verdict", name, lang), cell, when])
    blocks = c.provisional(ctx)
    blocks += c.table(c.common("label_section_glance", lang),
                      [c.col("matter", lang), c.col("verdict", lang), c.col("key_date", lang)], rows)  # fmt: skip
    return c.section(ctx, "glance", blocks)
