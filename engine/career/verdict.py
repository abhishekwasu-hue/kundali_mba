"""C3: one verdict a domain, both sides kept, and the comparison of job, business, farming and trade."""

from engine.career import rules
from engine.constants import SIGN_LORDS

VERDICTS = ("weak", "moderate", "moderate_good", "strong")


def hit(rule: dict, held: list[str], failed: list[str]) -> dict:
    return {
        "rule_id": rule["id"], "weight": int(rule.get("weight", 1)), "polarity": rule["polarity"],
        "rule_ids": [rule["id"]], "condition_ids": held, "unmet_condition_ids": failed,
    }  # fmt: skip


def match(records, facts: rules.Facts) -> dict:
    """Natal records sorted into met, partly, cancelled and the unverified ones that matched."""
    met, partly, unverified = [], [], []
    for r in records:
        if rules.is_period_rule(r) or rules.is_definition(r):
            continue
        status, held, failed = rules.evaluate(r, facts)
        if status == "not":
            continue
        if not rules.verified(r):
            if status == "met":
                unverified.append(r["id"])
            continue
        (met if status == "met" else partly).append((r, hit(r, held, failed)))
    notes = [(r, h) for r, h in met if rules.is_planet_state_rule(r)]
    met = [(r, h) for r, h in met if not rules.is_planet_state_rule(r)]
    partly = [(r, h) for r, h in partly if not rules.is_planet_state_rule(r)]
    cancelled_by = {target: r["id"] for r, _ in met for target in r.get("cancels") or []}
    cancelled = [(r, {**h, "cancelled_by": cancelled_by[r["id"]]}) for r, h in met if r["id"] in cancelled_by]
    met = [(r, h) for r, h in met if r["id"] not in cancelled_by]
    return {"met": met, "partly": partly, "cancelled": cancelled, "unverified": unverified, "notes": notes}


def _top(side: list[dict]) -> list[dict]:
    counted = [h for h in side if h.get("counted", True)]
    return sorted(counted, key=lambda h: (-h["weight"], str(h["rule_id"] or h["condition_ids"])))[:3]


def name_of(score: float, cfg: dict) -> str:
    v = cfg["verdict"]
    if score >= v["strong_min"]:
        return "strong"
    return "moderate_good" if score >= v["good_min"] else "moderate" if score >= v["moderate_min"] else "weak"


def count_once(side: list[dict]) -> list[dict]:
    """B424: records resting on exactly the same facts (one clause repeated by several texts) add weight once: the
    heaviest counts, the others stay listed with `counted: False`."""
    seen: set = set()
    for h in sorted(side, key=lambda h: (-h["weight"], str(h["rule_id"]))):
        key = frozenset(h["condition_ids"])
        h["counted"] = key not in seen
        seen.add(key)
    return [h for h in side if h["counted"]]


def judge(base: float, supporting: list[dict], weakening: list[dict], partly: list[dict], cfg: dict) -> dict:
    s = sum(h["weight"] for h in count_once(supporting))
    w = sum(h["weight"] for h in count_once(weakening))
    lean = (s - w) / max(1, s + w)
    score = round(base + 2 * cfg["verdict"]["rule_weight"] * lean, 3)
    verdict = name_of(score, cfg)
    heavy = [h for h in weakening if h["weight"] >= 3]
    capped = verdict == "strong" and bool(heavy)
    if capped:
        verdict = "moderate_good"
    return {
        "verdict": verdict, "score": score, "base": round(base, 3), "capped": capped,
        "supporting": supporting, "weakening": weakening, "partly": partly,
        "top_supporting": _top(supporting), "top_weakening": _top(weakening),
        "contrarian": {
            "weakening": [h["rule_id"] or h["condition_ids"][0] for h in weakening],
            "partly": [h["rule_id"] for h in partly],
            "must_mention": [h["rule_id"] or h["condition_ids"][0] for h in heavy],
        },
        "condition_ids": list(dict.fromkeys(c for h in supporting + weakening for c in h["condition_ids"])),
        "rule_ids": [h["rule_id"] for h in supporting + weakening if h["rule_id"]],
    }  # fmt: skip


def base_score(ctx, house_scores: dict, houses: list[int], karakas: list[str]) -> float:
    """The shared strength: the houses (engine.depth.houses) and the karakas (engine.depth.strength) averaged."""
    values = [house_scores[h] for h in houses if h in house_scores]
    values += [ctx.strengths[k]["score"] for k in karakas]
    return sum(values) / max(1, len(values))


def domains(ctx, found: dict, damage: list[dict], house_scores: dict, cfg: dict) -> dict:
    out = {}
    for name, d in cfg["domains"].items():
        mine = [(r, h) for r, h in found["met"] if r["domain"] == name]
        supporting = [h for r, h in mine if r["polarity"] == "supporting"]
        weakening = [h for r, h in mine if r["polarity"] == "weakening"]
        weakening += [
            {"rule_id": None, "weight": x["weight"], "polarity": "weakening", "rule_ids": [],
             "condition_ids": x["condition_ids"], "unmet_condition_ids": []}
            for x in damage if x["house"] in d["houses"]
        ]  # fmt: skip
        partly = [h for r, h in found["partly"] if r["domain"] == name]
        base = base_score(ctx, house_scores, d["houses"], d["karakas"])
        out[name] = judge(base, supporting, weakening, partly, cfg)
        out[name]["cancelled"] = [h for r, h in found["cancelled"] if r["domain"] == name]
    return out


def linked_houses(chart, planet: str) -> set[int]:
    if chart.time_dependent:
        return set()
    p = chart.planets[planet]
    return {p.house, *p.lord_of}


def comparison(ctx, judged: dict, house_scores: dict, periods: list[dict], found: dict, cfg: dict) -> dict:
    chart = ctx.chart
    tone = {"favourable": 1, "mixed": 0, "care": -1}
    rows = []
    for name, o in cfg["options"].items():
        # only a statement about the livelihood itself names a field, not a passing word on money
        field_hits = list(dict.fromkeys(
            r["id"] for r, _ in found["met"]
            if r["domain"] in ("profession_field", "trade") and set(r.get("fields") or []) & set(o["fields"])
        ))  # fmt: skip
        if o["domains"]:
            natal = sum(judged[d]["score"] for d in o["domains"]) / len(o["domains"])
            # the word matches the score that ranks the option (all its domains), with the same cap (C3.2)
            natal_verdict = name_of(natal, cfg)
            heavy = any(h["weight"] >= 3 for d in o["domains"] for h in judged[d]["weakening"])
            if natal_verdict == "strong" and heavy:
                natal_verdict = "moderate_good"
        else:  # no domain of its own (farming): its houses and planets, with the field rules
            natal = base_score(ctx, house_scores, o["houses"], o["planets"]) - 1.5 + 0.5 * min(2, len(field_hits))
            natal_verdict = name_of(natal, cfg)
        owners = set() if chart.time_dependent else {SIGN_LORDS[chart.houses[h - 1].sign] for h in o["houses"]}
        total, days, good = 0.0, 0, []
        for p in periods:
            length = max(0, (p["end"] - max(p["start"], ctx.as_of)).days)
            relates = p["ad"] in owners | set(o["planets"]) or bool(linked_houses(chart, p["ad"]) & set(o["houses"]))
            days += length
            if relates:
                total += tone[p["verdict"]] * length
                if p["verdict"] == "favourable" and length:
                    good.append({k: p[k] for k in ("md", "ad", "start", "end")})
        period_score = total / days if days else 0.0
        score = round(natal + cfg["comparison_period_weight"] * period_score, 3)
        reasons = {
            side: _top([h for d in o["domains"] for h in judged[d][side]]) for side in ("supporting", "weakening")
        }
        rows.append(
            {
                "option": name, "score": score, "natal_score": round(natal, 3), "period_score": round(period_score, 3),
                "verdict": natal_verdict, "good_periods": good, **reasons,
                # farming has no domain of its own: without a rule that names it there is nothing to rank it on
                "text_basis": bool(o["domains"] or field_hits),
                "condition_ids": [f"c.career.option.{name}"], "rule_ids": field_hits,
            }
        )  # fmt: skip
    rows.sort(key=lambda r: (not r["text_basis"], -r["score"]))
    for i, r in enumerate(rows):
        r["rank"] = i + 1
    return {"ranked": rows, "condition_ids": [f"c.career.comparison.first.{rows[0]['option']}"], "rule_ids": []}
