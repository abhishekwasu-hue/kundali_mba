"""C4.2: the timing method tried on the person's own past events. Only factors that fired are applied forward."""

from datetime import date, timedelta

from engine.complete.context import ChapterContext
from engine.complete.windows import LEVELS, double_transit_spans


def check_events(cx: ChapterContext) -> dict:
    """{events: [{kind, year, month, md, ad, pd, fired: [...]}], skipped: [...], fired: [...], applied: [...],
    confidence: "not_checked" | "checked" | "low"} and sets cx.factors to `applied`."""
    rows, skipped = [], []
    born = cx.chart.birth.birth_date
    for e in sorted(cx.inputs.events, key=lambda e: e.day):
        entry = {"kind": e.kind, "year": e.year, "month": e.month}
        running = cx.chart.running_dasha(e.day)
        if not cx.timed or not (born < e.day <= cx.as_of) or len(running) < 3:
            skipped.append(entry)
            continue
        spec = cx.cfg["events"][e.kind]
        lords = dict(zip(LEVELS, (p.lord for p in running), strict=True))
        # a natural significator counts as in the windows, but not for its Mahadasha: years long, it times no event
        fired = [k for k, lord in lords.items() if cx.signifies(lord) & set(spec["houses"])
                 or (k != "md" and lord in spec.get("planets", ()))]  # fmt: skip
        first = date(e.year, e.month, 1)
        if double_transit_spans(cx, spec["transit"], first, first + timedelta(days=31)):
            fired.append("double_transit")
        rows.append(entry | lords | {"fired": fired})
    default = list(cx.cfg["windows"]["factors"])
    fired = [f for f in (*LEVELS, "double_transit") if any(f in r["fired"] for r in rows)]
    # only the factors the method already uses are kept or dropped: a Mahadasha that fired does not become one more
    # demand, and stands alone only when nothing else fired
    applied = [f for f in default if f in fired] or fired or default
    cx.factors = tuple(applied)
    confidence = "not_checked" if not rows else "checked" if fired else "low"
    return {"events": rows, "skipped": skipped, "fired": fired, "applied": applied, "confidence": confidence}
