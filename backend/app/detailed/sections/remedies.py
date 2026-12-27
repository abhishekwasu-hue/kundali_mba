"""Section 16: only cited practices (BPHS ch. 84, the dasha chapters, ch. 85-94) and a daily routine."""

from engine.constants import PLANETS

from .. import rules
from ..contract import Heading, Note, Section
from .yogas import birth_conditions


def build(ctx) -> Section:
    lang, chart = ctx.lang, ctx.chart
    say = lambda key: rules.say("remedies", key, lang)  # noqa: E731
    now = next((i for i, m in enumerate(chart.timeline) if m.start <= ctx.as_of < m.end), 0)
    lords = [m.lord for m in chart.timeline[now : now + 2]]
    weak = [
        p for p in PLANETS if chart.planets[p].dignity == "debilitated" or (chart.planets[p].combust and p != "sun")
    ]
    blocks: list = [Heading(text=say("running"))]
    blocks += [rules.block(r, lang) for md in lords for r in rules.match("remedies", {"md": md, "kind": "dasha"})]
    blocks.append(Heading(text=say("planets")))
    for p in dict.fromkeys([*lords, *weak]):
        blocks += [rules.block(r, lang) for r in rules.match("remedies", {"planet": p})]
    keys, _ = birth_conditions(chart)
    if keys:
        blocks.append(Heading(text=say("birth")))
        blocks += [rules.block(r, lang) for k in keys for r in rules.match("remedies", {"birth": k})]
    blocks += [Note(text=say("routine")), Note(text=say("caution"))]
    return Section(id="remedies", title=say("title"), intro=[say("intro1"), say("intro2")], blocks=blocks)
