"""Section 15: half a page per planet."""

from datetime import timedelta

from backend.i18n import dignity_name, fmt_date, name, num, planet, sign
from backend.i18n import house as house_name
from engine.constants import PLANETS
from engine.depth.conditions import yogakarakas

from .. import rules
from ..contract import KV, Heading, Section


def build(ctx) -> Section:
    lang, chart = ctx.lang, ctx.chart
    say = lambda key, **kw: rules.say("planets", key, lang, **kw)  # noqa: E731
    none = rules.say("common", "none", lang)
    born = chart.birth.birth_date
    last = born + timedelta(days=round(100 * chart.settings.dasha_year_days))
    yk = yogakarakas(chart)
    blocks: list = []
    for x in PLANETS:
        p = chart.planets[x]
        marks = [say(k) for k, on in (("retro", p.retrograde), ("combust", p.combust)) if on]
        rows = [
            (rules.say("common", "sign", lang), sign(p.sign, lang)),
            (rules.say("common", "dignity", lang), ", ".join([dignity_name(p.dignity, lang), *marks])),
            (say("avastha"), name("baladi", p.baladi, lang)),
        ]
        if not chart.time_dependent:
            owned = set(p.lord_of)
            nature = "yogakaraka" if x in yk else "trikona" if owned & {1, 5, 9} else \
                "kendra" if owned & {4, 7, 10} else "dusthana" if owned & {6, 8, 12} else "other"  # fmt: skip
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
    return Section(id="planets", title=say("title"), intro=[say("intro1"), say("intro2")], blocks=blocks)
