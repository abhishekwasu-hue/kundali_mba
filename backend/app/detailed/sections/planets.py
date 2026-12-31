"""Section 15: half a page per planet."""

from datetime import timedelta

from backend import i18n
from backend.i18n import dignity_name, fmt_date, name, num, planet, sign
from backend.i18n import house as house_name
from backend.i18n.inflect import fill
from engine.constants import PLANETS, SEVEN
from engine.depth.conditions import yogakarakas
from engine.karma.factors import Facts

from .. import cards, rules
from ..contract import KV, Heading, Note, Section


def _weaknesses(ctx, facts: Facts, x: str) -> list:
    """K2: the factor cards of what weakens this planet, with the weak-planet rule where it applies."""
    lang, chart = ctx.lang, ctx.chart
    named = planet(x, lang)
    keys = {"combust": "why_combust", "war.lost": "why_war", "dignity.debilitated": "why_debilitated"}
    out: list = []
    for f in facts.weaknesses(x):
        kind = f["condition_id"].removeprefix(f"c.{x}.")
        if kind == "strength.mild":
            found = cards.computed([f["condition_id"]], lang)
            out += [Note(text=fill(i18n.t("karmaWeakPlanet", lang), lang, planet=named), dense=1), *found]
        else:
            out += cards.computed([f["condition_id"]], lang, keys[kind], planet=named)
    p = chart.planets[x]
    if p.baladi in ("vriddha", "mrita"):
        ids = [f"av.{p.baladi}", f"c.{x}.avastha.{p.baladi}"]
        out += cards.computed(ids, lang, f"why_{p.baladi}", planet=named)
    if not chart.time_dependent and x in SEVEN and chart.shadbala[x].ratio < 1:
        out += cards.computed([f"c.{x}.shadbala"], lang, "why_shadbala", planet=named)
    return out


def build(ctx) -> Section:
    lang, chart = ctx.lang, ctx.chart
    say = lambda key, **kw: rules.say("planets", key, lang, **kw)  # noqa: E731
    none = rules.say("common", "none", lang)
    born = chart.birth.birth_date
    last = born + timedelta(days=round(100 * chart.settings.dasha_year_days))
    yk = yogakarakas(chart)
    blocks: list = []
    used: list[str] = []  # keyword labels, explained once at the top of the page (K1)
    facts = Facts(chart, ctx.as_of)
    for x in PLANETS:
        p = chart.planets[x]
        marks = [say(k) for k, on in (("retro", p.retrograde), ("combust", p.combust)) if on]
        used += [p.dignity, p.baladi, *(k for k, on in (("retro", p.retrograde), ("combust", p.combust)) if on)]
        rows = [
            (rules.say("common", "sign", lang), sign(p.sign, lang)),
            (rules.say("common", "dignity", lang), ", ".join([dignity_name(p.dignity, lang), *marks])),
            (say("avastha"), name("baladi", p.baladi, lang)),
        ]
        if not chart.time_dependent:
            owned = set(p.lord_of)
            nature = "yogakaraka" if x in yk else "trikona" if owned & {1, 5, 9} else \
                "kendra" if owned & {4, 7, 10} else "dusthana" if owned & {6, 8, 12} else "other"  # fmt: skip
            used.append(nature)
            rows += [
                (rules.say("common", "house", lang), house_name(p.house, lang)),
                (say("rules_houses"), ", ".join(num(h, lang) for h in p.lord_of) or none),
                (say("nature"), say(nature)),
            ]
        spans = [f"{fmt_date(max(m.start, born), lang)} - {fmt_date(m.end, lang)}"
                 for m in chart.timeline if m.lord == x and m.end > born and m.start < last]  # fmt: skip
        rows.append((say("periods"), "; ".join(spans) or say("no_period")))
        blocks.append(Heading(text=planet(x, lang), level=3, keep=True, dense=1))
        blocks.append(KV(rows=rows, keep=True, dense=1))
        found = rules.match("planets_sign", {"planet": x, "sign": p.sign})
        if not chart.time_dependent:
            found += rules.match("planets_house", {"planet": x, "house": p.house})
        if found:  # Rahu and Ketu have no sign result, and no house result without a birth time
            claim = rules.claim(say("claim", planet=planet(x, lang)), found, lang)
            claim.dense = 1
            blocks.append(claim)
        blocks += _weaknesses(ctx, facts, x)
    blocks = [*cards.words_note(used, lang), *blocks]
    return Section(id="planets", title=say("title"), intro=[say("intro1"), say("intro2")], blocks=blocks)
