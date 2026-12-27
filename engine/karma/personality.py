"""K3A: the factors of the personality chapter. Narration comes from the rule and guidance libraries only."""

from datetime import date

from engine.constants import PLANETS, SIGNS
from engine.depth import natal
from engine.depth.conditions import KENDRAS
from engine.karma.factors import Facts, factor
from engine.models import Chart

SYNTHESIS = ("strengths", "work", "decision", "stress", "relationship", "learning", "money")
SECTIONS = ("lagna", "nakshatra", "moon", "sun_ak", "lagna_planets", "special", "d9", "arudha", "panchang",
            *(f"synthesis.{k}" for k in SYNTHESIS), "manage", "forward")  # fmt: skip
# every weakness condition a "manage" item can emit, for the guidance coverage check
FACTOR_IDS = tuple(f"c.{p}.{w}" for p in PLANETS
                   for w in ("combust", "war.lost", "dignity.debilitated", "strength.mild"))  # fmt: skip
MISSING_SOURCES = [
    "Phaladeepika ch. 9 (lagna sign results)",
    "Brihat Jataka ch. 17-18 (Moon sign results)",
    "Brihat Samhita ch. 15 (nakshatra results for lagna and Moon)",
    "Saravali / Brihat Jataka passage for the naisargika Dasha",
    "BPHS ch. 24 v. 145-148 as a rule record",
    "Character results of the birth panchang (vaara, tithi, yoga, karana, gana, yoni, nadi)",
]


def _item(section: str, trait_id: str, factors: list[dict], manage: bool = False) -> dict:
    unique = list({f["condition_id"]: f for f in factors}.values())
    return {"section": section, "trait_id": trait_id, "factors": unique, "tendency": len(unique) < 2,
            "manage": manage}  # fmt: skip


def base_items(f: Facts) -> list[dict]:
    """Sections lagna .. arudha (panchang has no cited character result yet)."""
    chart, out = f.chart, []

    def add(section: str, trait_id: str, factors: list[dict]) -> None:
        if factors:
            out.append(_item(section, trait_id, factors))

    if f.timed:
        lord = f.lord(1)
        add("lagna", "lagna.sign", [factor(f"c.lagna.sign.{SIGNS[chart.lagna.sign]}")])
        add("lagna", "lagna.lord", [f.lord_in(1), f.strength(lord),
                                    factor(f"c.{lord}.dignity.{chart.planets[lord].dignity}")])  # fmt: skip
        n, pada = chart.lagna.nakshatra + 1, chart.lagna.pada
        add("nakshatra", "nakshatra.lagna", [factor(f"c.nakshatra.lagna.{n}"),
                                             factor(f"c.nakshatra.lagna.pada.{pada}")])  # fmt: skip
    moon = chart.planets["moon"]
    nak = natal.nakshatra(f.ctx)["moon"]
    add("moon", "moon.sign", [f.sign("moon")])
    add("moon", "moon.nakshatra", [factor(nak["condition_ids"][0], nak["rule_ids"]),
                                   factor(nak["condition_ids"][1])])  # fmt: skip
    add("moon", "moon.strength", [f.strength("moon"), factor(f"c.moon.paksha.{chart.panchang.paksha}"),
                                  factor(f"c.moon.avastha.{moon.baladi}")])  # fmt: skip
    layer = natal.jaimini_layer(f.ctx)
    ak = layer["karakas"][0]
    add("sun_ak", "sun.sign", [f.sign("sun")])
    add("sun_ak", "atmakaraka", [factor(ak["condition_ids"][0], ak["rule_ids"]), f.strength(ak["planet"])])
    karakamsha = layer["points"]["karakamsha"]
    add("sun_ak", "karakamsha", [factor(karakamsha["condition_ids"][0], karakamsha["rule_ids"])])
    if f.timed:
        house = chart.houses[0]
        for p in [*house.occupants, *(x for x in house.aspected_by if x not in house.occupants)]:
            first = f.in_house(p) if p in house.occupants else factor(f"c.house.1.aspected_by.{p}")
            x = chart.planets[p]
            add("lagna_planets", f"lagna_planet.{p}",
                [first, f.strength(p), factor(f"c.{p}.avastha.{x.baladi}"), *f.weaknesses(p),
                 *([factor(f"c.{p}.dignity.{x.dignity}")] if x.dignity != "neutral" else [])])  # fmt: skip
    for y in f.yogas.get("neecha_bhanga", []):
        p = y.planets[0]
        add("special", f"neecha_bhanga.{p}", [factor(f"c.yoga.neecha_bhanga.{p}"),
                                              factor(f"c.{p}.dignity.debilitated")])  # fmt: skip
    for p, result in f.war.items():
        if result == "lost":
            winner = next((w for w, r in f.war.items() if r == "won"
                           and abs((chart.planets[w].longitude - chart.planets[p].longitude + 180) % 360 - 180) <= 1),
                          None)  # fmt: skip
            add("special", f"war.{p}", [factor(f"c.{p}.war.lost"),
                                        *([factor(f"c.{winner}.war.won")] if winner else [])])  # fmt: skip
    for p, x in chart.planets.items():
        if x.combust:
            add("special", f"combust.{p}", [factor(f"c.{p}.combust")])
        if chart.vargas["D9"][p] == x.sign:
            add("special", f"vargottama.{p}", [factor(f"c.{p}.vargottama")])
        if f.timed and p in ("rahu", "ketu") and x.house in KENDRAS:
            add("special", f"node_kendra.{p}", [f.in_house(p)])
    if f.timed and chart.vargas["D9"]["lagna"] == chart.lagna.sign:
        add("special", "vargottama.lagna", [factor("c.lagna.vargottama")])
    for y in f.yogas.get("parivartana", []):
        add("special", "parivartana." + ".".join(sorted(y.planets)),
            [factor(f"c.yoga.parivartana.{p}") for p in y.planets])  # fmt: skip
    if f.timed:
        lord = f.lord(1)
        add("d9", "d9.lagna", [factor(f"c.d9.lagna.sign.{SIGNS[chart.vargas['D9']['lagna']]}")])
        add("d9", "d9.lagna_lord", [factor(f"c.d9.{lord}.sign.{SIGNS[chart.vargas['D9'][lord]]}")])
    add("d9", "d9.moon", [factor(f"c.d9.moon.sign.{SIGNS[chart.vargas['D9']['moon']]}")])
    if f.timed:
        point = layer["points"]["arudha_lagna"]
        add("arudha", "arudha.lagna", [factor(c, point["rule_ids"] if c == point["condition_ids"][1] else ())
                                       for c in point["condition_ids"][:2]])  # fmt: skip
    return out


def _synthesis(f: Facts) -> list[dict]:
    def houses(*numbers: int) -> list[dict]:
        return [f.lord_in(n) for n in numbers] if f.timed else []

    def states(*planets: str) -> list[dict]:
        return [f.strength(p) for p in planets] if f.timed else []

    strong = [p for p in PLANETS if f.timed and f.verdict(p) == "strong"]
    nak = natal.nakshatra(f.ctx)["moon"]
    star = factor(nak["condition_ids"][0], nak["rule_ids"])
    wanted = {
        "strengths": [f.strength(p) for p in strong],
        "work": houses(10, 1) + states(f.lord(10)),
        "decision": [f.sign("mercury"), *states("mercury", "moon")],
        "stress": [star, *states("moon"), *houses(6)],
        "relationship": [f.sign("moon"), *houses(7), *states("venus")],
        "learning": [f.sign("mercury"), *houses(5), *states("jupiter")],
        "money": houses(2, 11) + states(f.lord(2)),
    }
    return [_item(f"synthesis.{k}", f"synthesis.{k}", v) for k, v in wanted.items() if v]


def _manage(f: Facts) -> list[dict]:
    """The weaknesses of the planets that shape temperament, one item per planet."""
    chart = f.chart
    planets = ["moon", "mercury", "sun", chart.jaimini.karakas["atmakaraka"]]
    if f.timed:
        planets = [f.lord(1), *planets, *chart.houses[0].occupants]
    return [_item("manage", f"manage.{p}", found, True) for p in dict.fromkeys(planets) if (found := f.weaknesses(p))]


def personality(chart: Chart, as_of: date | None = None) -> dict:
    """{items: [{section, trait_id, factors: [{condition_id, rule_ids}], tendency, manage}], missing_sources: [str]}.
    Items are in the order of SECTIONS. `tendency`: fewer than two supporting factors."""
    f = Facts(chart, as_of or chart.birth.birth_date)
    items = base_items(f) + _synthesis(f) + _manage(f)
    best = [f.strength(p) for p in PLANETS if f.timed and f.verdict(p) == "strong"]
    forward = best[:3] or [factor(f"c.moon.sign.{SIGNS[chart.planets['moon'].sign]}")]
    items.append(_item("forward", "forward", forward))
    items.sort(key=lambda i: SECTIONS.index(i["section"]))
    return {"items": items, "missing_sources": list(MISSING_SOURCES)}
