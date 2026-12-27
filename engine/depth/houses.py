"""S1: every house with its facts, the bhava-lord rule that applies and a weighted verdict."""

from engine.constants import SIGNS
from engine.depth import rules
from engine.depth.conditions import lord
from engine.depth.context import Context
from engine.depth.strength import band, link_factors, verdict


def analyse(ctx: Context) -> list[dict]:
    chart, cfg = ctx.chart, ctx.cfg["strength"]
    out = []
    for h in chart.houses:
        n = h.number
        owner = lord(chart, n)
        p = chart.planets[owner]
        bindus = chart.sav[n - 1]
        c = f"c.house.{n}"
        ids = [f"{c}.sign.{SIGNS[h.sign]}", f"{c}.sav.{bindus}", f"{c}.lord.{owner}", f"{c}.lord_in.{p.house}",
               f"{c}.lord.sign.{SIGNS[p.sign]}", f"{c}.lord.dignity.{p.dignity}",
               f"{c}.lord.avastha.{p.baladi}"]  # fmt: skip
        ids += [f"{c}.lord.combust"] if p.combust else []
        ids += [f"{c}.occupant.{name}" for name in h.occupants]
        ids += [f"{c}.aspect.{name}" for name in h.aspected_by]
        # the lord's own strength, then what the house itself holds
        factors = [{"id": f"{c}.lord_strength", "value": ctx.strengths[owner]["verdict"],
                    "weight": ctx.strengths[owner]["score"]},
                   {"id": f"{c}.sav", "value": bindus, "weight": band(cfg["sav"], bindus)}]  # fmt: skip
        others = list(dict.fromkeys([*h.occupants, *h.aspected_by]))
        factors += link_factors(c, others, ctx.benefics, cfg)
        score = round(sum(f["weight"] for f in factors), 3)
        # the text's rules are counted from the lagna: without a birth time none is applied
        found = [] if chart.time_dependent else rules.matching("bhava_lords", {"lord_of": n, "in_house": p.house})
        out.append(
            {
                "house": n,
                "sign": h.sign,
                "sav": bindus,
                "occupants": list(h.occupants),
                "aspected_by": list(h.aspected_by),
                "lord": {
                    "planet": owner,
                    "house": p.house,
                    "sign": p.sign,
                    "dignity": p.dignity,
                    "combust": p.combust,
                    "avastha": p.baladi,
                    "strength": ctx.strengths[owner]["verdict"],
                },
                "verdict": verdict(score, cfg),
                "score": score,
                "factors": factors,
                "condition_ids": ids,
                "rule_ids": [r["id"] for r in found],
            }
        )
    return out


# the weakening factor ids this module can emit, for the guidance coverage check (tools/list_factor_ids.py)
FACTOR_IDS = tuple(f"c.house.{n}.{m}" for n in range(1, 13) for m in ("lord_strength", "sav", "malefic_link"))
