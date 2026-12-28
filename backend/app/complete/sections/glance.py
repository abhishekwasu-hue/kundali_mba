"""At a glance (C2.2): one table of verdicts with their key dates. Nothing private is ever listed here."""

from .. import common as c
from .. import phrases

# row -> (chapter, verdict, window purpose); the income row takes the first-ranked stream
ROWS = (("career", "career", "promotion"), ("career", "promotion", "promotion"), ("career", "foreign", "settle_abroad"),
        ("income", "income", None), ("income", "business", "business_start"), ("income", "trading", "trading"),
        ("family", "marriage", "marriage"), ("family", "children", "children"),
        ("wealth", "property", "property_purchase"))  # fmt: skip


def _date(ctx, window: dict | None) -> str:
    """The next date of a span: its start, or for a running one its end (never the report's own date)."""
    if not window:
        return "-"
    period = phrases.period_text(window, ctx.lang)
    if window["start"] <= ctx.as_of:
        return c.common("running_until", ctx.lang, end=c.day(window["end"], ctx), period=period)
    return f"{c.day(window['start'], ctx)} ({period})"


def build(ctx):
    lang, chapters = ctx.lang, c.result(ctx)["chapters"]
    business = ctx.settings["complete"].employer_type == "business"
    rows = []
    for chapter_id, name, purpose in ROWS:
        chapter = chapters[chapter_id]
        verdict = chapter["verdicts"].get(name)
        if purpose is None:
            purpose = chapter["data"]["streams"][0]["stream"]
        found = next((w for w in chapter["windows"].get(purpose, []) if w["end"] > ctx.as_of), None)
        if name == "foreign" and verdict and verdict["level"] == "weak":
            found = None  # a weak reading is not dressed with a date
        shown = "growth" if name == "promotion" and business else name
        rows.append([c.label("verdict", shown, lang), c.level_cell(verdict["level"], lang) if verdict else "-",
                     _date(ctx, found)])  # fmt: skip
    rows.append([c.label("verdict", "health", lang), c.common("label_glance_health", lang),
                 c.common("label_glance_every_day", lang)])  # fmt: skip
    periods = [p for p in c.result(ctx)["dasha_phala"]["rows"] if p["end"] > ctx.as_of]
    for name, period in zip(("current_dasha", "next_dasha"), [*periods[:2], None, None], strict=False):
        cell = c.mark_cell(c.VERDICT_MARKS[period["verdict"]], lang) if period else "-"
        rows.append([c.label("verdict", name, lang), cell, _date(ctx, period)])
    blocks = c.provisional(ctx)
    blocks += c.table(c.common("label_section_glance", lang),
                      [c.col("matter", lang), c.col("verdict", lang), c.col("key_date", lang)], rows)  # fmt: skip
    return c.section(ctx, "glance", blocks)
