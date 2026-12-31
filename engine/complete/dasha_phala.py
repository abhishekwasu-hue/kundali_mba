"""C2.11: every antardasha from some years before the report date to the last age, with the BPHS antardasha-chapter
conditions (ch. 52-60) that each one meets. It reuses the depth rows; nothing is read twice."""

from engine.depth.periods import antardasha_row

MARKS = {"favourable": "opportunity", "mixed": "plan_ahead", "care": "care"}


def dasha_phala(cx) -> dict:
    """`cx` is a ChapterContext. {from, to, provisional, rows: [antardasha_row + mark]}. `matched` of a row lists the
    rule records whose conditions hold; a row is never clipped, so its dates are those of the antardasha itself.
    Without a birth time the dates are approximate (provisional)."""
    born = cx.chart.birth.birth_date
    start = max(born, cx.depth.add_years(cx.as_of, -cx.cfg["past_years"]))
    end = max(cx.as_of, cx.depth.add_years(born, cx.cfg["last_age"]))
    rows = []
    for major, sub in cx.depth.antardashas_between(start, end):
        if sub.end <= sub.start:
            continue
        row = antardasha_row(cx.depth, major.lord, sub)
        if cx.settle:
            row["verdict"] = cx.settle(major.lord, sub.lord, sub.start, sub.end, row["verdict"])
        rows.append(row | {"mark": MARKS[row["verdict"]]})
    return {"from": start, "to": end, "provisional": not cx.timed, "rows": rows}
