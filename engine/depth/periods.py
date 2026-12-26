"""S2: antardasha rows of the running and the next Mahadasha, pratyantar rows of the coming months.

Facts named ad_* describe the sub-period lord against the major one. A pratyantar rule that names `pd` is matched
against the three lords; one written for two levels only is read as (antardasha lord, pratyantar lord), the way the
pratyantar chapter is laid out (B241).
"""

from datetime import date

from engine.depth import rules
from engine.depth.conditions import associated, links, lord
from engine.depth.context import Context
from engine.depth.ingress import stays
from engine.models import DashaPeriod


def transit_share(ctx: Context, start: date, end: date) -> float:
    """Share of the period with Jupiter or Saturn well placed from the natal Moon."""
    cfg, chart = ctx.cfg["period"], ctx.chart
    spans = []
    for planet in ("jupiter", "saturn"):
        good = cfg[f"{planet}_good"]
        for s in stays(planet, start, end, chart.settings.ayanamsa, chart.time.utc_offset_minutes):
            if (s.sign - chart.moon_sign) % 12 + 1 in good:
                spans.append((max(s.start, start), min(s.end, end)))
    total, reached = 0, start
    for a, b in sorted(spans):
        total += max(0, (b - max(a, reached)).days)
        reached = max(reached, b)
    return total / max(1, (end - start).days)


def sub_facts(ctx: Context, major: str, sub: str, start: date, end: date) -> dict:
    """The condition vocabulary for the lord of a sub-period. What needs a birth time is left out without one."""
    chart = ctx.chart
    p = chart.planets[sub]
    joined = links(chart, sub)
    share = transit_share(ctx, start, end)
    facts = {
        "md": major,
        "ad": sub,
        "ad_dignity": ["moolatrikona", "own"] if p.dignity == "moolatrikona" else p.dignity,
        "ad_house_from_md": (p.sign - chart.planets[major].sign) % 12 + 1,
        "ad_combust": p.combust,
        "ad_with_benefic": any(n in ctx.benefics for n in joined),
        "ad_with_malefic": any(n not in ctx.benefics for n in joined),
        "moon_waxing": ctx.waxing,
        "transit_support": share >= ctx.cfg["period"]["transit_support_share"],
        "ad_strength": ctx.strengths[sub]["verdict"],
    }
    if not chart.time_dependent:
        facts |= {
            "ad_house_from_lagna": p.house,
            "ad_rules_house": list(p.lord_of) or None,
            "ad_with_lagna_lord": associated(chart, sub, lord(chart, 1)),
            "ad_is_yogakaraka": sub in ctx.yogakarakas,
            "ad_with_yogakaraka": any(associated(chart, sub, y) for y in ctx.yogakarakas),
        }
    return facts


def fact_ids(prefix: str, facts: dict) -> list[str]:
    ids = []
    for key, value in facts.items():
        if key in ("md", "ad", "pd") or value is None:
            continue
        name = key.removeprefix("ad_")
        if value is True:
            ids.append(f"{prefix}.{name}")
        elif value is False:
            if key in ("moon_waxing", "transit_support"):
                ids.append(f"{prefix}.no_{name}")
        else:
            ids += [f"{prefix}.{name}.{v}" for v in (value if isinstance(value, list) else [value])]
    return ids


def thirds(start: date, end: date) -> list[dict]:
    step = (end - start) / 3
    edges = [start, start + step, start + step * 2, end]
    return [{"part": n, "start": edges[i], "end": edges[i + 1]} for i, n in enumerate(("beginning", "middle", "end"))]


def _judge(ctx: Context, lord_name: str, found: list[dict]) -> dict:
    cfg = ctx.cfg["period"]
    good = [r["id"] for r in found if r.get("polarity") == "good"]
    care = [r["id"] for r in found if r.get("polarity") == "care"]
    # the lord's strength, moved by the balance of what the texts say: one or many rules on a side count alike
    lean = (len(good) - len(care)) / max(1, len(good) + len(care))
    score = round(ctx.strengths[lord_name]["score"] + 2 * cfg["rule_weight"] * lean, 3)
    tone = "favourable" if score >= cfg["favourable_min"] else "care" if score <= cfg["care_max"] else "mixed"
    return {
        "verdict": tone,
        "score": score,
        "strength": ctx.strengths[lord_name]["verdict"],
        "conflict": {"good": good, "care": care} if good and care else None,
    }


def _status(ctx: Context, period: DashaPeriod) -> str:
    return "past" if period.end <= ctx.as_of else "future" if period.start > ctx.as_of else "current"


def _row(ctx: Context, period: DashaPeriod, lord_name: str, ids: list[str], found: list[dict]) -> dict:
    chart = ctx.chart
    p = chart.planets[lord_name]
    themes = list(dict.fromkeys(t for r in found for t in r.get("themes") or []))
    houses = [] if chart.time_dependent else sorted({p.house, *p.lord_of})
    return {
        "start": period.start,
        "end": period.end,
        "status": _status(ctx, period),
        "houses": houses,
        "themes": themes,
        "parts": thirds(period.start, period.end),
        "matched": [{"id": r["id"], "polarity": r.get("polarity"), "part": r.get("part")} for r in found],
        "condition_ids": ids,
        "rule_ids": [r["id"] for r in found],
        **_judge(ctx, lord_name, found),
    }


def antardasha_row(ctx: Context, major: str, period: DashaPeriod) -> dict:
    facts = sub_facts(ctx, major, period.lord, period.start, period.end)
    found = rules.matching("antardasha", facts)
    ids = [f"c.md.{major}", f"c.ad.{period.lord}", *fact_ids(f"c.ad.{period.lord}", facts)]
    return {"md": major, "ad": period.lord, **_row(ctx, period, period.lord, ids, found)}


def antardashas(ctx: Context) -> list[dict]:
    """Every antardasha of the running Mahadasha and of the next one; those over before birth are left out."""
    i = ctx.running(ctx.as_of)
    born = ctx.chart.birth.birth_date
    return [
        antardasha_row(ctx, m.lord, a)
        for m in ctx.mahadashas[i : i + 2]
        for a in m.children
        if a.end > born
    ]


def pratyantars(ctx: Context) -> list[dict]:
    end = ctx.as_of + ctx.days(round(ctx.cfg["pratyantar_months"] * 30.4375))
    out = []
    for m, a in ctx.antardashas_between(ctx.as_of, end):
        over = None
        for period in a.children:
            if period.end <= ctx.as_of or period.start >= end or period.end <= period.start:
                continue
            facts = sub_facts(ctx, a.lord, period.lord, period.start, period.end)  # two-level view
            found = [r for r in rules.matching("pratyantar", facts) if "pd" not in r["when"]]
            if any("pd" in r["when"] for r in rules.load("pratyantar", rules.ROOT)):
                over = over or sub_facts(ctx, m.lord, a.lord, a.start, a.end)
                found += [r for r in rules.matching("pratyantar", {**over, "pd": period.lord}) if "pd" in r["when"]]
            prefix = f"c.pd.{period.lord}"
            ids = [f"c.md.{m.lord}", f"c.ad.{a.lord}", prefix, *fact_ids(prefix, facts)]
            ids = [x.replace(".from_md.", ".from_ad.") for x in ids]
            row = _row(ctx, period, period.lord, ids, found)
            del row["parts"]
            out.append({"md": m.lord, "ad": a.lord, "pd": period.lord, **row})
    return out
