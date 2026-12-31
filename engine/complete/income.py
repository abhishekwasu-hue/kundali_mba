"""C3.2: income streams, business and trading. Market trading is read as trade (KUNDLI_RULES, change order 13 C3.6),
never as speculation; wording made from this is scale-neutral."""

from engine.complete.context import LEVELS, RANK, ChapterContext, action, career_reasons, chapter, planet_reason, reason
from engine.complete.windows import age_span, for_purpose
from engine.depth.conditions import associated, links

PHASES = ("learning", "practice", "results")
MONEY_HOUSES = {2, 11}
# the weakening factors only this chapter emits (tools/list_factor_ids.py)
FACTOR_IDS = ("c.complete.moon.with_rahu", "c.complete.trading.inconsistent")


def streams(cx: ChapterContext) -> list[dict]:
    """Ranked. Progress in a profession is not listed for a retired person or a homemaker; a family business is listed only when the person has one; a stream is `supported` unless weak."""
    out = []
    for name, spec in cx.cfg["streams"].items():
        family = cx.inputs.family_business
        if name == "family_business" and not (family and family.kind):
            continue
        if name == "profession" and cx.reader.activity in ("retired", "homemaker"):
            continue  # no post in which to make progress
        linked = [n for n in spec["houses"] if cx.timed and cx.signifies(cx.lord(n)) & MONEY_HOUSES]
        lean = 0.25 * len(linked)
        if spec["domains"]:
            lean += 0.25 * sum(cx.career["domains"][d]["score"] for d in spec["domains"]) / len(spec["domains"])
        v = cx.verdict(spec["houses"], spec["karakas"], lean)
        if name == "trading":  # one word for trade: the chapter's own verdict
            v = cx.domain("trade")
        reasons = [planet_reason(cx, f"stream.{name}.karaka", p) for p in spec["karakas"]]
        if cx.timed:
            reasons += [planet_reason(cx, f"stream.{name}.lord{n}", cx.lord(n)) for n in spec["houses"]]
        reasons += [reason(f"stream.{name}.money_link.{n}", "supporting", house=n) for n in linked]
        out.append({"stream": name, **v, "supported": v["level"] != "weak", "reasons": reasons,
                    "houses": spec["houses"], "windows": for_purpose(cx, name)})  # fmt: skip
    out.sort(key=lambda s: (RANK[s["level"]], -s["score"]))
    for i, s in enumerate(out):
        s["rank"] = i + 1
    return out


def business(cx: ChapterContext) -> dict:
    ranked = {r["option"]: r for r in cx.career["comparison"]["ranked"]}
    own, shared = cx.domain("profession_field"), cx.domain("partnership")
    mode = "partnership" if shared["score"] > own["score"] else "own"
    kinds = list(dict.fromkeys(cx.career["livelihood"]["fields"] + cx.career["tenth_sign"]["fields"]))
    return {
        "rank_among_options": ranked["business"]["rank"], "kinds": kinds,
        "kind_planet": cx.career["livelihood"]["planet"], "mode": mode,
        # a partnership: skills and roles in writing, never pooled money
        "partnership_terms": ["skills_and_roles_in_writing", "no_pooled_money"],
        "phases": business_phases(cx),
    }


def business_phases(cx: ChapterContext) -> list[dict]:
    """Learning, then a limited start, then expansion, in that order in time: expansion is the first favourable
    antardasha that begins after the start does. A phase with nothing left of it is not listed; `end` or `start`
    None: not dated. Dates lie within the ages of a business start (config `ages`); past them there is no phase."""
    phases = cx.career["phases"]
    first, last = age_span(cx, "business_start")
    if first >= last:
        return []
    begin = phases["results"]["start"]
    begin = max(begin, first) if begin and begin < last else None
    learned = begin or min(max(phases["preparation"]["end"], first), last)
    scale = next((s for s in cx.career["advice"]["scale"]
                  if s["stance"] == "expand" and begin and max(begin, cx.as_of) < s["start"] < last), None)  # fmt: skip
    out = [{"id": "learning", "start": first, "end": learned}] if learned > first else []
    out.append({"id": "small_start", "start": max(begin, first) if begin else None,
                "end": scale["start"] if scale else None})  # fmt: skip
    out.append({"id": "scale", "start": scale["start"] if scale else None,
                "end": min(scale["end"], last) if scale else None})
    return out


def trading_factors(cx: ChapterContext) -> list[dict]:
    """The weak factors of trading; each needs a factor card."""
    chart = cx.chart
    out = []
    if associated(chart, "moon", "rahu") or "rahu" in links(chart, "moon"):
        out.append({"condition_id": FACTOR_IDS[0], "rule_ids": []})
    out += cx.facts.weaknesses("mercury") + cx.facts.weaknesses("moon")
    track = cx.inputs.trading in ("practising", "active")
    if track and cx.career["advice"]["retention"]:
        out.append({"condition_id": FACTOR_IDS[1], "rule_ids": []})
    return out


def trading(cx: ChapterContext) -> dict:
    stage = {"active": "results", "practising": "practice"}.get(cx.inputs.trading, "learning")
    at = PHASES.index(stage)
    return {
        "read_as": "trade", "verdict": cx.domain("trade"), "current_phase": stage,
        "phases": [{"id": p, "state": "done" if i < at else "now" if i == at else "ahead"}
                   for i, p in enumerate(PHASES)],
        "weak_factors": trading_factors(cx),
    }  # fmt: skip


def income_timeline(cx: ChapterContext) -> list[dict]:
    """Every antardasha to the horizon with what it does for money (verdicts of the PROMPT 13 rows)."""
    out = []
    for p in cx.career["dasha"]:
        money = sorted(cx.signifies(p["ad"]) & {2, 6, 10, 11})
        start = max(p["start"], cx.as_of)
        out.append({"md": p["md"], "ad": p["ad"], "start": start, "end": p["end"], "money_houses": money,
                    "tone": p["verdict"]})  # fmt: skip
    return out


def income_chapter(cx: ChapterContext) -> dict:
    """verdicts: income, business, trading. windows: business_start and one list per stream.
    data: streams, business, trading, timeline."""
    found = streams(cx)
    trade = trading(cx)
    windows = {s["stream"]: s["windows"] for s in found} | {"business_start": for_purpose(cx, "business_start")}
    reasons = career_reasons(cx, ["wealth_gain", "trade", "partnership"])
    option = next(r for r in cx.career["comparison"]["ranked"] if r["option"] == "business")
    verdicts = {"income": cx.domain("wealth_gain"), "trading": trade["verdict"],
                "business": {"level": LEVELS[option["verdict"]], "score": option["natal_score"]}}
    actions = [action("income.first_stream", stream=found[0]["stream"])] if found else []
    actions.append(action("income.partnership_in_writing" if cx.reader.works else "income.known_people"))
    if cx.reader.works or cx.inputs.trading not in (None, "none"):
        actions += [action(f"trading.{a}") for a in ("steady_size", "written_rules", "review_record")]
    factors = trade["weak_factors"] + [f for p in (cx.lord(11), cx.lord(2)) if cx.timed
                                       for f in cx.facts.weaknesses(p)]  # fmt: skip
    return chapter(cx, "income", verdicts=verdicts, reasons=reasons, windows=windows, actions=actions,
                   factors=factors, data={"streams": found, "business": business(cx), "trading": trade,
                                          "timeline": income_timeline(cx)})  # fmt: skip
