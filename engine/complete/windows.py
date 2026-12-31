"""C5.3: the one window engine. AD/PD windows whose lords signify the target houses, confirmed by the double
transit of Jupiter and Saturn (a modern method, K. N. Rao) on the target signs. Every chapter uses it."""

from datetime import date, timedelta

from engine.complete.context import ChapterContext
from engine.transits import double_transits

LEVELS = ("md", "ad", "pd")


def target_signs(cx: ChapterContext, transit_houses) -> list[int]:
    """The signs of the houses and the signs their lords stand in."""
    out = []
    for n in transit_houses:
        out += [cx.chart.houses[n - 1].sign, cx.chart.planets[cx.lord(n)].sign]
    return list(dict.fromkeys(out))


def double_transit_spans(cx: ChapterContext, transit_houses, start: date, end: date) -> list[tuple[date, date]]:
    """Merged spans in which both planets touch any one of the target signs, cut to [start, end)."""
    saturn, jupiter = cx.stays("saturn", start, end), cx.stays("jupiter", start, end)
    spans = []
    for sign in target_signs(cx, transit_houses):
        spans += [(max(d.start, start), min(d.end, end)) for d in double_transits(saturn, jupiter, sign, (1,))]
    merged: list[list[date]] = []
    for lo, hi in sorted((a, b) for a, b in spans if a < b):
        if merged and lo <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], hi)
        else:
            merged.append([lo, hi])
    return [(a, b) for a, b in merged]


def periods(cx: ChapterContext, start: date, end: date):
    """(md, ad, pd) periods overlapping [start, end)."""
    for m, a in cx.depth.antardashas_between(start, end):
        for p in a.children:
            if p.end > start and p.start < end:
                yield m, a, p


def windows(cx: ChapterContext, houses, transit_houses=(), planets=(), start: date | None = None,
            end: date | None = None, factors=None, limit: int | None = None) -> list[dict]:  # fmt: skip
    """Windows from `start` (the report date) to `end` (the horizon).

    `factors`: which of md, ad, pd, double_transit are required (default cx.factors: see C4.2). A lord meets its
    factor when it signifies one of `houses` or is one of `planets`. Each window:
    {start, end, md, ad, pd: [lords], houses: [signified], factors: [...], strength, mark: "opportunity"}.
    Empty without a birth time. The `limit` strongest are kept and returned in date order."""
    if not cx.timed:
        return []
    cfg = cx.cfg["windows"]
    start, end = start or cx.as_of, end or cx.horizon
    need = tuple(cx.factors if factors is None else factors)
    wanted, extra = set(houses), set(planets)
    spans = double_transit_spans(cx, transit_houses, start, end) if "double_transit" in need else [(start, end)]
    pieces = []
    for m, a, p in periods(cx, start, end):
        lords = {"md": m.lord, "ad": a.lord, "pd": p.lord}
        hit = {k: cx.signifies(v) & wanted for k, v in lords.items()}
        if any(k in need and not (hit[k] or lords[k] in extra) for k in LEVELS):
            continue
        signified = hit["md"] | hit["ad"] | hit["pd"]
        strength = sum(len(hit[k]) for k in LEVELS) + sum(lords[k] in extra for k in LEVELS)
        for lo, hi in spans:
            x, y = max(lo, p.start, start), min(hi, p.end, end)
            if x < y:
                pieces.append({"start": x, "end": y, "md": m.lord, "ad": a.lord, "pd": [p.lord],
                               "houses": sorted(signified), "factors": list(need), "strength": strength,
                               "mark": "opportunity"})  # fmt: skip
    merged: list[dict] = []
    gap = timedelta(days=cfg["merge_gap_days"])
    for w in sorted(pieces, key=lambda w: w["start"]):
        last = merged[-1] if merged else None
        if last and (last["md"], last["ad"]) == (w["md"], w["ad"]) and w["start"] - last["end"] <= gap:
            last["end"] = max(last["end"], w["end"])
            last["pd"] = list(dict.fromkeys(last["pd"] + w["pd"]))
            last["houses"] = sorted({*last["houses"], *w["houses"]})
            last["strength"] = max(last["strength"], w["strength"])
        else:
            merged.append(w)
    long_enough = [w for w in merged if (w["end"] - w["start"]).days >= cfg["min_days"]]
    keep = sorted(long_enough, key=lambda w: (-w["strength"], w["start"]))[: limit or cfg["max_per_purpose"]]
    return sorted(keep, key=lambda w: w["start"])


def marked(cx: ChapterContext, found: list[dict]) -> list[dict]:
    """The mark is decided here, once, for every chapter and the timeline: a window inside an antardasha read with
    care is "plan_ahead"."""
    care = [(p["start"], p["end"]) for p in cx.career["dasha"] if p["verdict"] == "care"]
    return [w | {"mark": "plan_ahead"} if any(a < w["end"] and b > w["start"] for a, b in care) else w
            for w in found]  # fmt: skip


def age_span(cx: ChapterContext, name: str, start: date | None = None, end: date | None = None) -> tuple[date, date]:
    """[start, end) cut to the ages config `ages` allows for a purpose or topic; start >= end: nothing is left."""
    low, high = cx.cfg["ages"][name]
    born = cx.chart.birth.birth_date
    return (max(start or cx.as_of, cx.depth.add_years(born, low)),
            min(end or cx.horizon, cx.depth.add_years(born, high + 1)))  # fmt: skip


def for_purpose(cx: ChapterContext, purpose: str, **over) -> list[dict]:
    """The windows of a named purpose in config/report_complete.yaml."""
    if not cx.reader.dated(purpose):
        return []
    spec = cx.cfg["purposes"][purpose]
    if required := spec.get("require"):
        asked = {*over.get("factors", cx.factors), *required}
        over["factors"] = [f for f in (*LEVELS, "double_transit") if f in asked]
    over["start"], over["end"] = age_span(cx, purpose, over.get("start"), over.get("end"))
    if over["start"] >= over["end"]:
        return []
    found = windows(cx, spec["houses"], spec["transit"], spec.get("planets", ()), **over)
    fixed = {"mark": spec["mark"]} if "mark" in spec else {}
    return [w | fixed | {"purpose": purpose} for w in marked(cx, found)]
