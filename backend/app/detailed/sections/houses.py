"""Section 14: one page per house, with the facts and the cited results, supporting and weakening side by side."""

from backend.i18n import house as house_name
from backend.i18n import num, planet, sign
from engine.constants import SIGN_LORDS
from engine.depth import rules as classical
from engine.depth.conditions import aspects, house_types, links, natural_benefics
from engine.depth.config import load_settings
from engine.depth.context import Context
from engine.depth.houses import analyse
from engine.depth.strength import weigh
from engine.detailed.bhavabala import bhava_bala

from .. import cards, rules
from ..contract import KV, Heading, Note, Section

# BPHS ch. 32 (karakas of the bhavas)
KARAKAS = (
    "sun",
    "jupiter",
    "mars",
    "moon",
    "jupiter",
    "mars",
    "venus",
    "saturn",
    "jupiter",
    "mercury",
    "jupiter",
    "saturn",
)
STRONG = ("own", "exalted", "moolatrikona")


def house_facts(chart, n: int) -> dict:
    """The condition vocabulary of content/rules_detailed/houses.yaml."""
    house = chart.houses[n - 1]
    lord = house.lord
    p = chart.planets[lord]
    good = natural_benefics(chart)
    lagna_lord = chart.planets[chart.houses[0].lord]
    lord10 = chart.planets[chart.houses[9].lord]
    joined = links(chart, lord)
    aspecting = house.aspected_by
    facts = {
        "house": n,
        "lord_in": p.house,
        "lord_group": house_types(p.house),
        "lord_dignity": p.dignity,
        "lord_with_benefic": any(x in good for x in joined),
        "lord_with_malefic": any(x not in good for x in joined),
        "occupants": house.occupants,
        "benefic_in": any(x in good for x in house.occupants),
        "malefic_in": any(x not in good for x in house.occupants),
        "benefic_aspect": any(x in good for x in aspecting),
        "malefic_aspect": any(x not in good for x in aspecting),
        "benefic_in_kendra_trikona": any(chart.planets[x].house in (1, 4, 5, 7, 9, 10) for x in good),
        "jupiter_link": lord == "jupiter" or "jupiter" in joined,
        "all_benefics_aspect": all(aspects(chart, x, house.sign) for x in ("jupiter", "venus", "mercury")),
        "lord_strong": p.dignity in STRONG or weigh(chart, lord)["verdict"] == "strong",
        "lord1_strong": lagna_lord.dignity in STRONG or weigh(chart, chart.houses[0].lord)["verdict"] == "strong",
        "lord5_strong": chart.planets[chart.houses[4].lord].dignity in STRONG,
        "lord_with_lord10": p.house == chart.planets[chart.houses[9].lord].house,
        "lord1_in": lagna_lord.house,
        "lord_with": [x for x, q in chart.planets.items() if x != lord and q.sign == p.sign],
        "lord_aspected_by": [x for x in chart.planets if x != lord and aspects(chart, x, p.sign)],
        "lord10_benefic_aspect": any(x in good and aspects(chart, x, lord10.sign) for x in chart.planets),
        "lords_3_10_weak": all(weigh(chart, chart.houses[k - 1].lord)["verdict"] == "mild"
                               for k in (3, 10)),  # fmt: skip
        "malefic_in_11": any(x not in good for x in chart.houses[10].occupants),
        "lord_with_lord6": lagna_lord.house == chart.planets[chart.houses[5].lord].house,
    }
    return facts


def _weaknesses(house: dict, lang: str) -> list:
    """K2: the cards of the engine's negative house factors."""
    n, out = house["house"], []
    for f in house["factors"]:
        if f["weight"] >= 0:
            continue
        kind = f["id"].rsplit(".", 1)[1]
        if kind == "sav":
            out += cards.computed([f["id"]], lang, "why_sav", n=num(n, lang), bindus=num(f["value"], lang))
        elif kind == "lord_strength":
            owner = planet(house["lord"]["planet"], lang)
            out += cards.computed([f["id"]], lang, "why_lord", n=num(n, lang), planet=owner)
        elif kind == "malefic_link":
            names = ", ".join(planet(x, lang) for x in f["value"])
            out += cards.computed([f["id"]], lang, "why_malefic", n=num(n, lang), planets=names)
    return out


def build(ctx) -> Section:
    lang, chart = ctx.lang, ctx.chart
    say = lambda key, **kw: rules.say("houses", key, lang, **kw)  # noqa: E731
    none = rules.say("common", "none", lang)
    names = lambda ps: ", ".join(planet(x, lang) for x in ps) or none  # noqa: E731
    blocks: list = [Note(text=say("moon_note"))] if chart.time_dependent else []
    bala = None if chart.time_dependent else bhava_bala(chart)  # needs the cusps and Shadbala
    read = None if chart.time_dependent else analyse(Context(chart, ctx.as_of, load_settings()))
    blocks += cards.words_note(("sav", "lord_karaka"), lang)
    for h in chart.houses:
        n = h.number
        lord = SIGN_LORDS[h.sign]
        at = chart.planets[lord].house
        blocks.append(Heading(text=say("head", n=num(n, lang), name=house_name(n, lang))))
        rows = [
            (rules.say("common", "sign", lang), sign(h.sign, lang)),
            (say("lord"), planet(lord, lang)),
            (say("lord_at"), house_name(at, lang)),
            (say("occupants"), names(h.occupants)),
            (say("aspects"), names(h.aspected_by)),
            (say("sav"), num(chart.sav[n - 1], lang)),
            (say("karaka"), planet(KARAKAS[n - 1], lang)),
        ]  # fmt: skip
        if bala:
            row = bala[n - 1]
            value = say("bala_value", rupas=num(f"{row['rupas']:.2f}", lang), rank=num(row["rank"], lang))
            rows.insert(-1, (say("bala"), value))
        blocks.append(KV(rows=rows, dense=1, keep=True))
        found = rules.match("houses", house_facts(chart, n))
        found += classical.matching("bhava_lords", {"lord_of": n, "in_house": at})
        for x in h.occupants:
            found += rules.match("planets_house", {"planet": x, "house": n})
        claim = rules.claim(say("claim", n=num(n, lang)), found, lang)
        claim.dense = int(len(claim.for_) + len(claim.against) > 5)
        blocks.append(claim)
        if read:
            blocks += _weaknesses(read[n - 1], lang)
    return Section(id="houses", title=say("title"), intro=[say("intro1"), say("intro2")], blocks=blocks)
