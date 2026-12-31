"""C3.4: wealth, property and investment timing. Astrological guidance, not financial advice (the note is fixed)."""

from engine.complete.context import RANK, ChapterContext, action, career_reasons, chapter, planet_reason
from engine.complete.windows import for_purpose
from engine.detailed.saturn import saturn_table


def assets(cx: ChapterContext) -> list[dict]:
    out = []
    for name, spec in cx.cfg["assets"].items():
        if not (cx.reader.minor or cx.reader.earns_by(name, cx.inputs.trades)):
            continue
        lean = 0.25 * cx.career["domains"]["trade"]["score"] if name == "market_as_trade" else 0.0
        v = cx.verdict(spec["houses"], spec["karakas"], lean)
        if name == "market_as_trade":  # the word the income chapter prints for trade
            v = cx.domain("trade")
        reasons = [planet_reason(cx, f"asset.{name}.karaka", p) for p in spec["karakas"]]
        if cx.timed:
            reasons += [planet_reason(cx, f"asset.{name}.lord{n}", cx.lord(n)) for n in spec["houses"]]
        out.append({"asset": name, **v, "suits": v["level"] in ("strong", "good"), "reasons": reasons})
    return sorted(out, key=lambda a: (RANK[a["level"]], -a["score"]))


def consolidation(cx: ChapterContext) -> list[dict]:
    """Saturn over the Moon's houses (Sade Sati, Ashtama Shani) and antardashas read with care: a time to hold."""
    out = []
    for e in saturn_table(cx.chart)["episodes"]:
        if e["end"] > cx.as_of and e["start"] < cx.horizon:
            out.append({"kind": e["kind"], "start": max(e["start"], cx.as_of), "end": min(e["end"], cx.horizon),
                        "mark": "plan_ahead" if e["kind"] == "sade_sati" else "care"})  # fmt: skip
    out += [{"kind": "period", "start": max(p["start"], cx.as_of), "end": p["end"], "md": p["md"], "ad": p["ad"],
             "mark": "care"} for p in cx.phala["rows"]
            if p["verdict"] == "care" and p["end"] > cx.as_of and p["start"] < cx.horizon]  # fmt: skip
    return sorted(out, key=lambda w: w["start"])


def wealth_chapter(cx: ChapterContext) -> dict:
    """verdicts: property, wealth. windows: property_purchase, investment, consolidation. data: assets."""
    found = assets(cx)
    windows = {"property_purchase": for_purpose(cx, "property_purchase"), "investment": for_purpose(cx, "investment"),
               "consolidation": consolidation(cx)}  # fmt: skip
    verdicts = {"wealth": cx.domain("wealth_retention"), "property": cx.verdict([4], ["mars"])}
    factors = cx.facts.weaknesses("jupiter")
    if cx.timed:
        factors += cx.facts.weaknesses(cx.lord(2)) + cx.facts.weaknesses(cx.lord(4))
    return chapter(cx, "wealth", verdicts=verdicts,
                   reasons=career_reasons(cx, ["wealth_gain", "wealth_retention"]), windows=windows,
                   actions=[action("wealth.save_first", asset="long_term_saving"),
                            action("wealth.match_asset", asset=found[0]["asset"]), action("wealth.adviser")],
                   factors=factors, data={"assets": found}, notes=["not_financial_advice"])  # fmt: skip
