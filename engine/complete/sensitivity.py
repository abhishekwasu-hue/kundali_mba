"""C4.3: minutes to the next change of the lagna of D9, D10, D7, D24 and D60, before and after the stated time."""

from engine.complete.context import ChapterContext
from engine.ephemeris import get_ephemeris
from engine.vargas import varga_sign

STEP = 0.25  # minutes: the shortest shashtiamsa lasts about half a minute at the highest latitude taken
DAY = 1440


def varga_sensitivity(cx: ChapterContext) -> dict:
    """{applicable, limit, vargas: {"D9": {before, after, minutes, low_weight}}, low: ["D60", ...]}. `before` and
    `after` are None when nothing changes within the search span."""
    cfg = cx.cfg["sensitivity"]
    divisions, limit = cfg["vargas"], cfg["low_weight_minutes"]
    if not cx.timed:
        return {"applicable": False, "limit": limit, "vargas": {}, "low": [f"D{d}" for d in divisions]}
    chart = cx.chart
    eph = get_ephemeris()

    def lagnas(minutes: float) -> dict[int, int]:
        asc = eph.angles(chart.time.jd_ut + minutes / DAY, chart.birth.latitude, chart.birth.longitude,
                         chart.settings.ayanamsa)[0]  # fmt: skip
        return {d: varga_sign(asc, d) for d in divisions}

    now = lagnas(0)
    found = {d: {"before": None, "after": None} for d in divisions}
    for side, sign in (("before", -1), ("after", 1)):
        left = set(divisions)
        for k in range(1, int(cfg["search_minutes"] / STEP) + 1):
            if not left:
                break
            at = lagnas(sign * k * STEP)
            for d in [d for d in left if at[d] != now[d]]:
                found[d][side] = k * STEP
                left.remove(d)
    out = {}
    for d, row in found.items():
        near = [x for x in row.values() if x is not None]
        minutes = min(near) if near else None
        doubtful = chart.birth.time_accuracy != "exact"
        low = minutes is not None and minutes <= (max(limit, 15) if doubtful else limit)
        out[f"D{d}"] = row | {"minutes": minutes, "low_weight": low}
    return {"applicable": True, "limit": limit, "vargas": out, "low": [k for k, v in out.items() if v["low_weight"]]}
