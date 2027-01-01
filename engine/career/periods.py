"""C2.11 and C3.5, C3.7: antardasha verdicts for work and trade, double-transit windows and the two phases."""

from engine.career import rules, verdict
from engine.depth.ingress import stays
from engine.depth.periods import antardasha_row
from engine.depth.rules import get as classical
from engine.transits import double_transits

TRADE_THEMES = {"trade", "business", "partnership", "commerce"}


def rows(ctx, facts: rules.Facts, records, conflicts: list[dict], cfg: dict, settle=None) -> list[dict]:
    """Every antardasha from the report date to the horizon."""
    end = ctx.add_years(ctx.as_of, cfg["dasha_horizon_years"])
    conflicted = {c["planet"]: c for c in conflicts}
    period_rules = [r for r in records if rules.is_period_rule(r)]
    depth = ctx.cfg["period"]
    out = []
    for major, sub in ctx.antardashas_between(ctx.as_of, end):
        row = antardasha_row(ctx, major.lord, sub)
        supporting, weakening, partly = [], [], []
        here = facts.for_period(major.lord, sub.lord)
        for r in period_rules:
            status, held, failed = rules.evaluate(r, here)
            if status == "not" or not rules.verified(r):
                continue
            h = verdict.hit(r, held, failed) | {"domain": r["domain"], "part": r.get("part")}
            if status == "partly":
                partly.append(h)
            else:
                (supporting if r["polarity"] == "supporting" else weakening).append(h)
        ids = list(row["condition_ids"])
        s = sum(h["weight"] for h in verdict.count_once(supporting))
        w = sum(h["weight"] for h in verdict.count_once(weakening))
        score = row["score"] + 2 * depth["rule_weight"] * (s - w) / max(1, s + w)
        role = facts.functional[sub.lord]
        if role["lords"]:
            score += cfg["functional_dasha"][role["role"]] + (cfg["maraka_dasha"] if role["maraka"] else 0)
            ids += role["condition_ids"]
        score = round(score, 3)
        tone = ("favourable" if score >= depth["favourable_min"] else
                "care" if score <= depth["care_max"] else "mixed")  # fmt: skip
        varga = None
        for who in (sub.lord, major.lord):
            if who in conflicted:
                ids += conflicted[who]["condition_ids"]
        if sub.lord in conflicted:
            # C2.8: the Navamsa is never ignored (Jataka Parijata ch. 6 v. 35 lets it decide):
            # a D1 exaltation it undoes cannot read as wholly good, and a D1 fall it lifts cannot read as wholly adverse
            varga = conflicted[sub.lord]["kind"]
            if (varga, tone) in (("d1_exalted_d9_debilitated", "favourable"), ("d1_debilitated_d9_exalted", "care")):
                tone = "mixed"
        if settle:
            tone = settle(major.lord, sub.lord, sub.start, sub.end, tone)
        matched = [classical(i) or {} for i in row["rule_ids"]]
        trade_ids = [r["id"] for r in matched if r and TRADE_THEMES & set(r.get("themes") or [])]
        trade_ids += [h["rule_id"] for h in supporting + weakening if h["domain"] in ("trade", "partnership")]
        early = {m["id"] for m in row["matched"] if m["polarity"] == "good" and m["part"] == "beginning"}
        late = {m["id"] for m in row["matched"] if m["polarity"] == "care" and m["part"] in ("middle", "end")}
        early |= {h["rule_id"] for h in supporting if h["part"] == "start"}
        late |= {h["rule_id"] for h in weakening if h["part"] in ("middle", "end")}
        out.append(
            {
                "md": major.lord, "ad": sub.lord, "start": sub.start, "end": sub.end, "status": row["status"],
                "verdict": tone, "score": score, "themes": row["themes"], "supporting": supporting,
                "weakening": weakening, "partly": partly, "trade_rule_ids": trade_ids,
                "good_first_adverse_later": bool(early and late), "varga_conflict": varga,
                "condition_ids": list(dict.fromkeys(ids)),
                "rule_ids": list(dict.fromkeys(row["rule_ids"] + [h["rule_id"] for h in supporting + weakening])),
            }
        )  # fmt: skip
    return out


def windows(ctx, periods: list[dict], cfg: dict) -> list[dict]:
    """Double transit of Jupiter and Saturn (a modern method, K. N. Rao), always with the antardashas of its dates."""
    chart = ctx.chart
    if chart.time_dependent:
        return []
    end = ctx.add_years(ctx.as_of, cfg["dasha_horizon_years"])
    args = (chart.settings.ayanamsa, chart.time.utc_offset_minutes)
    saturn = stays("saturn", ctx.as_of, end, *args)
    jupiter = stays("jupiter", ctx.as_of, end, *args)
    out = []
    for d in double_transits(saturn, jupiter, chart.lagna.sign, tuple(cfg["window_houses"])):
        a, b = max(d.start, ctx.as_of), min(d.end, end)
        if a >= b:
            continue
        same = [
            {"md": p["md"], "ad": p["ad"], "verdict": p["verdict"], "start": max(a, p["start"]),
             "end": min(b, p["end"])}
            for p in periods if p["start"] < b and p["end"] > a
        ]  # fmt: skip
        out.append(
            {
                "house": d.house, "start": a, "end": b, "method": "double_transit_modern_kn_rao",
                "antardashas": same, "inside_adverse": any(p["verdict"] == "care" for p in same),
                "condition_ids": [f"c.career.window.double_transit.house.{d.house}"], "rule_ids": [],
            }
        )  # fmt: skip
    return sorted(out, key=lambda x: (x["start"], x["house"]))


def phases(ctx, periods: list[dict], spans: list[dict], experience_years: float | None, cfg: dict) -> dict:
    """C3.5: preparation first, then results from the first favourable antardasha of a result house."""
    chart, p_cfg = ctx.chart, cfg["preparation"]
    experienced = experience_years is not None and experience_years >= p_cfg["experienced_years"]
    earliest = ctx.as_of + ctx.days(0 if experienced else round(p_cfg["min_months"] * 30.4375))
    result = set(p_cfg["result_houses"])

    def relates(p, houses) -> bool:  # without a birth time no house is known: any good antardasha counts
        return chart.time_dependent or bool(verdict.linked_houses(chart, p["ad"]) & houses)

    first = next((p for p in periods if p["end"] > earliest and p["verdict"] == "favourable" and relates(p, result)),
                 None)  # fmt: skip
    begin = max(first["start"], earliest) if first else None

    def brief(p, a, b) -> dict:
        return {"md": p["md"], "ad": p["ad"], "verdict": p["verdict"], "start": a, "end": b}

    horizon = ctx.add_years(ctx.as_of, cfg["dasha_horizon_years"])
    limit = begin or horizon
    preparation = [brief(p, max(p["start"], ctx.as_of), min(p["end"], limit))
                   for p in periods if p["start"] < limit and p["end"] > ctx.as_of]  # fmt: skip
    results = [brief(p, max(p["start"], begin), p["end"]) for p in periods if begin and p["end"] > begin]
    if experienced and begin and begin <= ctx.as_of:
        preparation = []
    return {
        "preparation": {"start": ctx.as_of, "end": limit, "periods": preparation,
                        "learning_periods": [x for x in preparation
                                             if verdict.linked_houses(chart, x["ad"]) & set(p_cfg["learning_houses"])]},
        "results": {"start": begin, "periods": results,
                    "windows": [w for w in spans if begin and w["end"] > begin]},
        "shortened": experienced,
        "condition_ids": ["c.career.phase.experienced" if experienced else "c.career.phase.preparation"],
        "rule_ids": [],
    }  # fmt: skip
