"""C3.3: marriage and family, from the native's chart. Extramarital or outside-the-home readings are not computed
here at all: only a user's own question may be answered about them, in the questions chapter (C3.5)."""

from engine.complete.context import ChapterContext, action, chapter, planet_reason, reason
from engine.complete.windows import for_purpose
from engine.constants import PLANETS, SIGN_LORDS
from engine.jaimini import arudha as pada
from engine.positions import aspected_signs


def _place(cx: ChapterContext, sign: int) -> dict:
    signs = {p: cx.chart.planets[p].sign for p in PLANETS}
    inside = [p for p, s in signs.items() if s == sign]
    seen = [p for p, s in signs.items() if sign in aspected_signs(p, s)]
    good = cx.depth.benefics
    return {"sign": sign, "lord": SIGN_LORDS[sign], "occupants": inside, "aspects": seen,
            "benefic": [p for p in [*inside, *seen] if p in good],
            "malefic": [p for p in [*inside, *seen] if p not in good]}  # fmt: skip


def _side(place: dict) -> str:
    gap = len(set(place["benefic"])) - len(set(place["malefic"]))
    return "supporting" if gap > 0 else "weakening" if gap < 0 else "neutral"


def friction(cx: ChapterContext) -> list[str]:
    """What to manage: money, family, communication."""
    seventh = cx.lord(7)
    out = []
    if cx.signifies(seventh) & {2, 8, 12} - {7}:
        out.append("money")
    if cx.signifies(seventh) & {4, 6}:
        out.append("family")
    if cx.facts.weaknesses("mercury") or cx.signifies(seventh) & {3}:
        out.append("communication")
    return out or ["communication"]


def family_chapter(cx: ChapterContext) -> dict:
    """verdicts: marriage, children. windows: marriage (single or not told), children
    (married or not told), home_move.
    data: seventh, upapada, second_from_ul, darakaraka, d9, a7_from_al, friction, spouse_career, d7, home."""
    chart = cx.chart
    karakas = {"male": ["venus"], "female": ["jupiter"]}.get(cx.gender, ["venus", "jupiter"])
    dk = chart.jaimini.karakas["darakaraka"]
    d9, d7 = chart.vargas["D9"], chart.vargas["D7"]
    reasons = [planet_reason(cx, "marriage_karaka", p) for p in karakas]
    reasons.append(planet_reason(cx, "darakaraka", dk))
    reader = cx.reader
    windows = {"marriage": [], "children": [], "home_move": []}
    data = {"darakaraka": dk, "karakas": karakas, "judged_from": "native_chart"}
    factors = [f for p in karakas for f in cx.facts.weaknesses(p)]
    actions = [action(f"family.{a}") for a in (("talk_money", "shared_time", "respect_roles") if reader.married else
                                               ("keep_ties", "say_needs", "own_circle"))]  # fmt: skip
    notes = ["spouse_judged_from_native_chart"]
    if not cx.timed:
        return chapter(cx, "family", verdicts={}, reasons=reasons, windows=windows, actions=actions,
                       factors=factors, data=data, notes=notes)  # fmt: skip
    l7, l5 = cx.lord(7), cx.lord(5)
    ul = chart.jaimini.arudhas[12]
    seventh = _place(cx, chart.houses[6].sign)
    second = _place(cx, (ul + 1) % 12)
    lean = {"supporting": 0.3, "weakening": -0.3, "neutral": 0.0}
    reasons.append(planet_reason(cx, "seventh_lord", l7))
    for rid, place in (("seventh_house", seventh), ("second_from_ul", second)):
        reasons.append(reason(rid, _side(place), occupants=place["occupants"], aspects=place["aspects"]))
    a7_from_al = (chart.jaimini.arudhas[7] - chart.jaimini.arudha_lagna) % 12 + 1
    reasons.append(reason("a7_from_al", "weakening" if a7_from_al in (6, 8, 12) else "neutral",
                          [f"c.career.arudha.a7_from_al.{a7_from_al}"], place=a7_from_al))  # fmt: skip
    data |= {
        "seventh": seventh, "upapada": _place(cx, ul), "second_from_ul": second,
        "d9": {"lagna": d9["lagna"], "seventh_sign": (d9["lagna"] + 6) % 12,
               "seventh_occupants": [p for p in PLANETS if d9[p] == (d9["lagna"] + 6) % 12],
               "seventh_lord_sign": d9[l7]},
        "a7": pada(chart.houses[6].sign, chart.planets[l7].sign), "a7_from_al": a7_from_al, "friction": friction(cx),
        # the spouse's work: the 10th from the 7th is the 4th; support shows when the 7th lord reaches work and gain
        "spouse_career": {"support": bool(cx.signifies(l7) & {2, 10, 11}), "lord": l7},
        "d7": {"lagna": d7["lagna"], "fifth_sign": (d7["lagna"] + 4) % 12, "fifth_lord_sign": d7[l5],
               "fifth_occupants": [p for p in PLANETS if d7[p] == (d7["lagna"] + 4) % 12]},
        "home": {"lord": cx.lord(4), "occupants": list(chart.houses[3].occupants)},
    }  # fmt: skip
    reasons += [planet_reason(cx, "fifth_lord", l5), planet_reason(cx, "children_karaka", "jupiter")]
    verdicts = {
        "marriage": cx.verdict([7], [l7, *karakas], lean[_side(seventh)] + lean[_side(second)]),
        "children": cx.verdict([5], [l5, "jupiter"]),
    }
    factors += cx.facts.weaknesses(l7) + cx.facts.weaknesses(l5)
    if reader.may_marry:  # a widowed or separated person is not told when to marry; the questions chapter answers one
        windows["marriage"] = for_purpose(cx, "marriage")
    # no birth windows for a person who already has children; for others the engine cuts them by age
    if cx.inputs.has_children:
        notes.append("children_given")
    elif cx.depth.add_years(chart.birth.birth_date, cx.cfg["ages"]["children"][1] + 1) <= cx.as_of:
        notes.append("children_age")
    elif reader.marital in (None, "married"):
        windows["children"] = for_purpose(cx, "children")
    windows["home_move"] = for_purpose(cx, "home_move")
    return chapter(cx, "family", verdicts=verdicts, reasons=reasons, windows=windows, actions=actions,
                   factors=factors, data=data, notes=notes)  # fmt: skip
