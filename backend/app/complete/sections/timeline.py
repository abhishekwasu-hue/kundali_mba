"""C3.6: one table of every dated window, and the past events the method was tried on (C4.2)."""

from backend.app.detailed.contract import Note

from .. import common as c
from .. import phrases


def _events(ctx) -> list:
    lang, found = ctx.lang, c.result(ctx)["validation"]
    out = [c.heading(c.own("detail_events", lang), 3), Note(text=c.common(f"confidence_{found['confidence']}", lang))]
    none = c.common("label_no", lang)
    rows = [[c.label("event", e["kind"], lang), phrases.period_text(e, lang),
             ", ".join(c.label("factor", f, lang) for f in e["fired"]) or none] for e in found["events"]]  # fmt: skip
    if rows:
        out.insert(1, Note(text=c.common("events_intro", lang)))
        out += c.table(c.own("detail_events", lang),
                       [c.col("event", lang), c.col("running", lang), c.col("fired", lang)], rows)  # fmt: skip
        factors = ", ".join(c.label("factor", f, lang) for f in found["applied"])
        out.append(Note(text=c.common("events_applied", lang, factors=factors)))
    return out


def build(ctx):
    lang = ctx.lang
    rows = []
    for r in c.result(ctx)["timeline"]:
        rows.append([c.day(r["start"], ctx), c.day(r["end"], ctx), c.label("subject", r["subject"], lang),
                     phrases.period_text(r, lang) or "-", c.label("source", r["source"], lang),
                     c.mark_cell(r["mark"], lang)])  # fmt: skip
    head = [c.col(k, lang) for k in ("from", "to", "matter", "period", "source", "mark")]
    blocks = [*c.provisional(ctx)]
    blocks += c.table(c.common("label_section_timeline", lang), head, rows, wide=True,
                      dense=c.limit(ctx, "timeline_dense"))  # fmt: skip
    blocks += _events(ctx)
    return c.section(ctx, "timeline", blocks)
