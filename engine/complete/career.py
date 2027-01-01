"""C3.1: career, promotion and foreign settlement. Nothing here speaks of visa or immigration rules."""

from engine.complete.context import ChapterContext, action, career_reasons, chapter, planet_reason, reason
from engine.complete.windows import for_purpose
from engine.constants import PLANETS, SIGN_LORDS
from engine.depth.conditions import associated, links
from engine.positions import aspected_signs, dignity

DUSTHANA = {6, 8, 12}
HOME_HOUSES = {1, 2, 4, 10, 11}


def tenth_and_d10(cx: ChapterContext) -> tuple[list[dict], dict]:
    chart = cx.chart
    d10 = chart.vargas["D10"]
    lord = cx.lord(10)
    house = chart.houses[9]
    tenth = reason("tenth_house", "supporting" if chart.sav[9] >= 28 else "neutral", [f"c.house.10.sav.{chart.sav[9]}"],
                   sav=chart.sav[9], occupants=list(house.occupants), aspected_by=list(house.aspected_by))  # fmt: skip
    reasons = [planet_reason(cx, "tenth_lord", lord), tenth]
    d10_lord = SIGN_LORDS[d10["lagna"]]
    standing = dignity(lord, d10[lord])
    polarity = {"exalted": "supporting", "own": "supporting", "debilitated": "weakening"}.get(standing, "neutral")
    if "D10" in cx.sensitivity["low"]:  # C4.3: a D10 near its boundary does not tip the reading
        polarity = "neutral"
    reasons.append(reason("d10_tenth_lord", polarity, [f"c.complete.d10.{lord}.{standing}"], planet=lord,
                          sign=d10[lord], dignity=standing))  # fmt: skip
    data = {"d10": {"lagna": d10["lagna"], "lagna_lord": d10_lord, "tenth_lord_sign": d10[lord],
                    "tenth_lord_dignity": standing,
                    "tenth_occupants": [p for p in PLANETS if d10[p] == (d10["lagna"] + 9) % 12]}}  # fmt: skip
    return reasons, data


def foreign_factors(cx: ChapterContext) -> list[dict]:
    """Every factor, found or not: {id, present, points, params}."""
    cfg, chart = cx.cfg["foreign"], cx.chart
    l4, l9, l12, rahu = cx.lord(4), cx.lord(9), cx.lord(12), chart.planets["rahu"]
    fourth = chart.houses[3]
    malefics = [p for p in [*fourth.occupants, *fourth.aspected_by] if p not in cx.depth.benefics]
    l4_why = [w for w, found in (
        ("combust", chart.planets[l4].combust), ("debilitated", cx.facts.debilitated(l4)),
        ("dusthana", cx.placed(l4) in DUSTHANA),
        ("with_malefic", any(x not in cx.depth.benefics for x in links(chart, l4))),
    ) if found]  # fmt: skip
    dispositor = SIGN_LORDS[rahu.sign]
    link = l9 == l12 or cx.placed(l9) == 12 or cx.placed(l12) == 9 or associated(chart, l9, l12)
    abroad_md = [m.lord for m in chart.timeline
                 if m.end > cx.as_of and m.start < cx.horizon and cx.signifies(m.lord) & {9, 12}]  # fmt: skip
    found = {
        "lord12_in_1_9_10": (cx.placed(l12) in (1, 9, 10), {"planet": l12, "house": cx.placed(l12)}),
        "lord4_afflicted": (bool(l4_why), {"planet": l4, "why": l4_why}),
        "house4_afflicted": (bool(malefics), {"planets": list(dict.fromkeys(malefics))}),
        "rahu_in_house": (rahu.house in cfg["rahu_houses"], {"house": rahu.house}),
        "rahu_dispositor": (bool(cx.signifies(dispositor) & {9, 12}), {"planet": dispositor}),
        "link_9_12": (link, {"lord9": l9, "lord12": l12}),
        "dasha_sequence": (bool(abroad_md), {"md": abroad_md}),
    }
    return [{"id": k, "present": bool(v), "points": cfg["points"][k] if v else 0, "params": p,
             "condition_ids": [f"c.complete.foreign.{k}"]} for k, (v, p) in found.items()]  # fmt: skip


def _level(score: int, floors: dict) -> str:
    return next((name for name, floor in floors.items() if score >= floor), "weak")


def stay_tendency(cx: ChapterContext, first) -> dict:
    """Years of the longest unbroken run of antardashas of the 9th or 12th, within the horizon and from the first
    going window: a dasha-based tendency, not a duration."""
    cfg = cx.cfg["foreign"]["stay_years"]
    days = run = 0
    for _, a in cx.depth.antardashas_between(first, cx.horizon):
        run = run + (min(a.end, cx.horizon) - max(a.start, first)).days if cx.signifies(a.lord) & {9, 12} else 0
        days = max(days, run)
    years = round(days / 365.25, 1)
    name = "long" if years >= cfg["long"] else "medium" if years >= cfg["medium"] else "short"
    return {"tendency": name, "years_of_abroad_periods": years}


def money_place(cx: ChapterContext) -> dict:
    """Whether the money lords lean to the homeland or abroad."""
    out = {"homeland": [], "abroad": []}
    for n in (2, 11):
        lord = cx.lord(n)
        near = {cx.placed(lord), *(cx.placed(p) for p in links(cx.chart, lord))}
        foreign_lord = lord in (cx.lord(9), cx.lord(12)) or "rahu" in links(cx.chart, lord)
        if cx.placed(lord) in (9, 12) or 12 in near or foreign_lord:
            out["abroad"].append(f"lord{n}_abroad_link")
        if cx.placed(lord) in HOME_HOUSES:
            out["homeland"].append(f"lord{n}_home_place")
    for side, lords in (("homeland", [cx.lord(4)]), ("abroad", [cx.lord(9), cx.lord(12)])):
        out[side] += [f"strong.{p}" for p in dict.fromkeys(lords) if cx.facts.verdict(p) == "strong"]
    gap = len(out["abroad"]) - len(out["homeland"])
    margin = cx.cfg["foreign"]["money_margin"]
    lean = "abroad" if gap >= margin else "homeland" if -gap >= margin else "balanced"
    return {"lean": lean, **out}


def career_chapter(cx: ChapterContext) -> dict:
    """verdicts: career, promotion, foreign. windows: promotion, go_abroad, settle_abroad, return_home;
    education for a minor.
    data: livelihood, tenth_sign, karakamsha, a10, d10, strongest, foreign {level, score, factors}, stay, money."""
    chart = cx.chart
    reasons = career_reasons(cx, ["profession_field", "job"])
    strongest = sorted(cx.depth.strengths, key=lambda p: -cx.depth.strengths[p]["score"])[:3]
    reasons += [planet_reason(cx, "livelihood_planet", cx.career["livelihood"]["planet"])]
    reasons += [planet_reason(cx, "strongest", p) for p in strongest]
    data = {"livelihood": cx.career["livelihood"], "tenth_sign": cx.career["tenth_sign"],
            "karakamsha": cx.career["karakamsha"], "strongest": strongest, "a10": None}  # fmt: skip
    factors = [f for p in dict.fromkeys([cx.career["livelihood"]["planet"]]) for f in cx.facts.weaknesses(p)]
    verdicts = {"career": cx.domain("profession_field")}
    windows = {k: [] for k in ("promotion", "go_abroad", "settle_abroad", "return_home")}
    actions = [action("career.build_on_livelihood", planet=cx.career["livelihood"]["planet"])]
    if cx.timed:
        lord = cx.lord(10)
        found, extra = tenth_and_d10(cx)
        reasons += found
        data |= extra
        a10 = chart.jaimini.arudhas[10]
        data["a10"] = {"sign": a10, "occupants": [p for p in PLANETS if chart.planets[p].sign == a10],
                       "aspects": [p for p in PLANETS if a10 in aspected_signs(p, chart.planets[p].sign)]}
        factors += cx.facts.weaknesses(lord)
        factors += [{"condition_id": c, "rule_ids": []} for d in cx.career["damage"] if d["house"] == 10
                    for c in d["condition_ids"]]  # fmt: skip
        # a person who already lives abroad is not told when to go
        windows = {k: [] if k == "go_abroad" and cx.inputs.abroad == "living" else for_purpose(cx, k)
                   for k in windows}  # fmt: skip
        if cx.reader.minor:  # the one dated matter of a child or teenager
            windows["education"] = for_purpose(cx, "education")
        verdicts["promotion"] = cx.verdict([10, 11], [lord])
        rows = foreign_factors(cx)
        score = sum(r["points"] for r in rows)
        level = _level(score, cx.cfg["foreign"]["levels"])
        data["foreign"] = {"level": level, "score": score, "factors": rows}
        verdicts["foreign"] = {"level": level, "score": score}
        data["money"] = money_place(cx)
        first = next((w["start"] for w in windows["go_abroad"]), None)
        living = cx.inputs.abroad == "living"
        data["stay"] = stay_tendency(cx, cx.as_of if living or first is None else first)
        data["stay"]["told"] = living or level != "weak"  # no long stay abroad where going is not indicated
        if windows["go_abroad"]:  # nobody returns before the first going is over
            back = windows["go_abroad"][0]["end"]
            windows["return_home"] = [w for w in windows["return_home"] if w["start"] >= back]
        if cx.reader.at_work:
            actions.append(action("career.prepare_before_window", purpose="promotion"))
        else:
            actions.append(action("career.prepare_start" if cx.reader.works else "career.share_experience"))
        if living or not cx.reader.past_age_for("travel"):
            actions.append(action("career.abroad_settle" if living else "career.foreign_prepare"))
    return chapter(cx, "career", verdicts=verdicts, reasons=reasons, windows=windows, actions=actions,
                   factors=factors, data=data,
                   notes=["already_abroad"] if cx.inputs.abroad == "living" else [])  # fmt: skip
