"""C2: the computed facts of change order 13. Facts and rule ids only, no prose."""

from collections import Counter

from engine.career import charts
from engine.constants import PLANETS, SIGN_LORDS, SIGNS
from engine.depth.conditions import links
from engine.depth.context import Context
from engine.positions import aspected_signs, dignity
from engine.shadbala import ishta_kashta

KENDRA, TRINE, FUNCTIONAL_BAD = {4, 7, 10}, {1, 5, 9}, {3, 6, 8, 11}
DAMAGE_HOUSES = (2, 6, 7, 10, 11)


def functional(chart) -> dict:
    """C2.7: the functional nature of each planet for the rising sign as BPHS ch. 34 v. 19-44 states it
    (definitions.yaml); planets the text leaves out are neutral. Without the definitions, the general method: a
    kendra and a trikona make a yogakaraka, 1/5/9 good, 3/6/8/11 adverse, 2 and 7 marakas."""
    table = charts.definitions().get("functional_by_lagna", {}).get("signs", {})
    row = None if chart.time_dependent else table.get(SIGNS[chart.lagna.sign])
    out = {}
    for name, p in chart.planets.items():
        lords = [] if chart.time_dependent else list(p.lord_of)
        owned = set(lords)
        if row:
            role = next((r for r, key in (("yogakaraka", "yoga"), ("benefic", "benefic"), ("malefic", "malefic"))
                         if name in row[key]), "neutral")  # fmt: skip
            maraka = name in row["maraka"]
        else:
            role = ("yogakaraka" if owned & KENDRA and owned & {5, 9} else "benefic" if owned & TRINE else
                    "malefic" if owned & FUNCTIONAL_BAD else "neutral")  # fmt: skip
            maraka = bool(owned & {2, 7})
        ids = [f"c.career.functional.{name}.{role}"] if not chart.time_dependent else []
        ids += [f"c.career.functional.{name}.maraka"] if maraka else []
        out[name] = {"role": role, "maraka": maraka, "lords": lords, "condition_ids": ids, "rule_ids": []}
    return out


def war(chart) -> dict[str, str]:
    """Planetary war (BPHS ch. 27 v. 20), as the Shadbala settled it: {planet: "won" | "lost"}."""
    out = {}
    for name, bala in chart.shadbala.items():
        points = bala.parts.get("yuddha", 0)
        if points:
            out[name] = "won" if points > 0 else "lost"
    return out


def planet_state(ctx: Context, name: str, wars: dict) -> dict:
    """How much a planet can deliver (C2.9)."""
    chart = ctx.chart
    p = chart.planets[name]
    out = {
        "planet": name, "sign": p.sign, "house": p.house, "dignity": p.dignity,
        "dignity_d9": dignity(name, chart.vargas["D9"][name]), "combust": p.combust, "avastha": p.baladi,
        "avastha_share": ctx.cfg["strength"]["avastha_share"][p.baladi], "war": wars.get(name),
        "strength": ctx.strengths[name]["verdict"], "score": ctx.strengths[name]["score"],
        "shadbala_ratio": None, "ishta": None, "kashta": None,
    }  # fmt: skip
    bala = chart.shadbala.get(name)
    if bala:
        longitudes = {n: chart.planets[n].longitude for n in ("sun", "moon")}
        ishta, kashta = ishta_kashta(name, bala.parts, longitudes, chart.ayanamsa_degrees)
        out |= {"shadbala_ratio": round(bala.ratio, 2), "ishta": round(ishta, 1), "kashta": round(kashta, 1)}
    c = f"c.career.{name}"
    ids = [f"{c}.dignity.{p.dignity}", f"{c}.d9.{out['dignity_d9']}", f"{c}.avastha.{p.baladi}"]
    ids += [f"{c}.combust"] if p.combust else []
    ids += [f"{c}.war.{wars[name]}"] if name in wars else []
    return out | {"condition_ids": ids, "rule_ids": []}


def livelihood(ctx: Context, states: dict) -> dict:
    """C2.1: the lord of the Navamsa held by the 10th lord, counted from the lagna, the Moon and the Sun."""
    chart = ctx.chart
    refs = {"lagna": chart.lagna.sign, "moon": chart.moon_sign, "sun": chart.planets["sun"].sign}
    if chart.time_dependent:
        refs.pop("lagna")
    methods = []
    for ref, sign in refs.items():
        tenth = (sign + 9) % 12
        lord = SIGN_LORDS[tenth]
        navamsa = chart.vargas["D9"][lord]
        planet = SIGN_LORDS[navamsa]
        methods.append(
            {
                "from": ref, "tenth_sign": tenth, "tenth_lord": lord, "navamsa_sign": navamsa, "planet": planet,
                "occupants_of_tenth": [p for p, x in chart.planets.items() if x.sign == tenth],
                "condition_ids": [f"c.career.livelihood.{ref}.{planet}"], "rule_ids": [],
            }
        )  # fmt: skip
    counts = Counter(m["planet"] for m in methods)
    # the most agreed planet; a tie goes to the stronger one
    planet = max(counts, key=lambda p: (counts[p], states[p]["score"]))
    agree = counts[planet]
    return {
        "methods": methods, "planet": planet, "planets": sorted(counts), "agreement": agree, "of": len(methods),
        "strength": states[planet], "fields": [],
        "condition_ids": [f"c.career.livelihood.agreement.{agree}_of_{len(methods)}"], "rule_ids": [],
    }  # fmt: skip


def tenth_sign(ctx: Context) -> dict:
    """C2.2 (Saravali): the stronger of the 10th lords from the lagna and the Moon gives the 10th sign."""
    chart = ctx.chart
    refs = {"moon": chart.moon_sign}
    if not chart.time_dependent:
        refs = {"lagna": chart.lagna.sign, **refs}
    choices = {r: ((s + 9) % 12, SIGN_LORDS[(s + 9) % 12]) for r, s in refs.items()}
    ref = max(choices, key=lambda r: ctx.strengths[choices[r][1]]["score"])
    sign, lord = choices[ref]
    return {"sign": sign, "from": ref, "lord": lord, "fields": [],
            "condition_ids": [f"c.career.tenth_sign.{sign + 1}.from.{ref}"], "rule_ids": []}  # fmt: skip


def trade(ctx: Context, states: dict, karakas: list[str]) -> dict:
    """C2.3: the 7th house and the karakas of trade."""
    chart = ctx.chart
    out = {"karakas": [states[k] for k in karakas], "rule_ids": []}
    if chart.time_dependent:
        return out | {"house": None, "condition_ids": []}
    h = chart.houses[6]
    owner = SIGN_LORDS[h.sign]
    out["house"] = {"sign": h.sign, "lord": states[owner], "occupants": list(h.occupants),
                    "aspected_by": list(h.aspected_by), "sav": chart.sav[6]}  # fmt: skip
    ids = [f"c.career.house.7.sign.{h.sign + 1}", f"c.career.house.7.lord_in.{chart.planets[owner].house}",
           f"c.career.house.7.sav.{chart.sav[6]}"]  # fmt: skip
    return out | {"condition_ids": ids}


def _split(planets: list[str], benefics: set[str]) -> dict:
    return {"benefic": [p for p in planets if p in benefics], "malefic": [p for p in planets if p not in benefics]}


def karakamsha(ctx: Context, report_uses: str) -> dict:
    """C2.4: the 10th from the Karakamsha, read in the Navamsa and in the Rasi; both stored."""
    chart = ctx.chart
    atma = chart.jaimini.karakas["atmakaraka"]
    sign = chart.jaimini.karakamsa
    tenth = (sign + 9) % 12
    out = {"atmakaraka": atma, "sign": sign, "tenth": tenth, "report_uses": report_uses}
    for key, signs in (("d9", {p: chart.vargas["D9"][p] for p in PLANETS}),
                       ("d1", {p: chart.planets[p].sign for p in PLANETS})):  # fmt: skip
        inside = [p for p, s in signs.items() if s == tenth]
        seen = [p for p, s in signs.items() if tenth in aspected_signs(p, s)]
        out[key] = {"occupants": _split(inside, ctx.benefics), "aspects": _split(seen, ctx.benefics)}
    return out | {"condition_ids": [f"c.career.karakamsha.sign.{sign + 1}"], "rule_ids": []}


def arudha(ctx: Context) -> dict | None:
    """C2.5: AL, A2, A7, A10, A11 and the places from AL. None without a birth time."""
    chart = ctx.chart
    if chart.time_dependent:
        return None
    padas = {key: chart.jaimini.arudhas[n] for key, n in (("al", 1), ("a2", 2), ("a7", 7), ("a10", 10), ("a11", 11))}
    al = padas["al"]
    signs = {p: x.sign for p, x in chart.planets.items()}

    def place(n: int) -> dict:
        sign = (al + n - 1) % 12
        inside = [p for p, s in signs.items() if s == sign]
        seen = [p for p, s in signs.items() if sign in aspected_signs(p, s)]
        return {"sign": sign, "occupants": _split(inside, ctx.benefics), "aspects": _split(seen, ctx.benefics)}

    a7_from_al = (padas["a7"] - al) % 12 + 1
    adverse = a7_from_al in (6, 8, 12)
    ids = [f"c.career.arudha.{k}.sign.{s + 1}" for k, s in padas.items()]
    ids.append(f"c.career.arudha.a7_from_al.{a7_from_al}")
    return {"padas": padas, "seventh_from_al": place(7), "eleventh_from_al": place(11), "a7_from_al": a7_from_al,
            "a7_adverse": adverse, "condition_ids": ids, "rule_ids": []}  # fmt: skip


def damage(ctx: Context, wars: dict, cfg: dict) -> list[dict]:
    """C2.6: why a house of livelihood or money is damaged (BPHS bhava effects)."""
    chart = ctx.chart
    if chart.time_dependent:
        return []
    out = []
    for n in DAMAGE_HOUSES:
        h = chart.houses[n - 1]
        owner = SIGN_LORDS[h.sign]
        p = chart.planets[owner]
        causes = []
        if chart.sav[n - 1] < cfg["sav_damage_below"]:
            causes.append("sav_low")
        if p.baladi in cfg["weak_avasthas"]:
            causes.append("lord_weak_avastha")
        unaspecting = p.sign != h.sign and h.sign not in aspected_signs(owner, p.sign)
        if unaspecting and any(x not in ctx.benefics for x in links(chart, owner)):
            causes.append("lord_unaspecting_with_malefic")
        if wars.get(owner) == "lost":
            causes.append("lord_defeated_in_war")
        out += [{"house": n, "cause": c, "lord": owner, "weight": cfg["damage_weights"][c],
                 "condition_ids": [f"c.career.damage.house.{n}.{c}"], "rule_ids": []} for c in causes]  # fmt: skip
    return out


def varga_conflicts(ctx: Context) -> list[dict]:
    """C2.8: exalted in one of D1 and D9 and debilitated in the other."""
    out = []
    for name, p in ctx.chart.planets.items():
        d9 = dignity(name, ctx.chart.vargas["D9"][name])
        kind = {("exalted", "debilitated"): "d1_exalted_d9_debilitated",
                ("debilitated", "exalted"): "d1_debilitated_d9_exalted"}.get((p.dignity, d9))  # fmt: skip
        if kind:
            out.append({"planet": name, "kind": kind, "d1": p.dignity, "d9": d9,
                        "condition_ids": [f"c.career.varga.{name}.{kind}"], "rule_ids": []})  # fmt: skip
    return out


# the weakening factor ids this module can emit, for the guidance coverage check (tools/list_factor_ids.py)
FACTOR_IDS = tuple(
    [f"c.career.damage.house.{n}.{c}" for n in DAMAGE_HOUSES
     for c in ("sav_low", "lord_weak_avastha", "lord_unaspecting_with_malefic", "lord_defeated_in_war")]
    + [f"c.career.varga.{p}.{k}" for p in PLANETS for k in ("d1_exalted_d9_debilitated", "d1_debilitated_d9_exalted")]
    + [f"c.career.{p}.{s}" for p in PLANETS for s in
       ("combust", "war.lost", "dignity.debilitated", "d9.debilitated", "avastha.vriddha", "avastha.mrita")]
    + [f"c.career.functional.{p}.{r}" for p in PLANETS for r in ("malefic", "maraka")]
    + [f"c.career.arudha.a7_from_al.{n}" for n in (6, 8, 12)]
)  # fmt: skip
