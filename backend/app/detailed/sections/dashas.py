"""Section 9: Vimshottari (MD, AD, PD), Yogini and Char dasha, and the phala of every period in the life span."""

from datetime import timedelta

from backend.i18n import fmt_date, planet, sign
from engine.constants import SIGNS
from engine.dashas_other import YOGINIS, char_dasha, yogini_dasha
from engine.depth import rules as classical
from engine.depth.conditions import links, natural_benefics
from engine.depth.config import load_settings
from engine.depth.context import Context
from engine.depth.periods import sub_facts

from .. import cards, rules
from ..builder import settle_of
from ..contract import Collapse, Heading, Note, Section, Table

LIFE_YEARS = 100


def _md_facts(chart, lord: str) -> dict:
    p = chart.planets[lord]
    facts = {"md": lord, "md_dignity": p.dignity}
    if not chart.time_dependent:
        facts |= {"md_house": p.house, "md_rules_house": list(p.lord_of) or None,
                  "md_benefic": any(x in natural_benefics(chart) for x in links(chart, lord))}
    return facts


READING = {"met": "favourable", "not_met": "care"}


def _claim(ctx, title: str, found: list, period, lang: str, lords: tuple[str, str] | None = None,
           mark: str | None = None):  # fmt: skip
    """The claim of a period. That of an antardasha (`lords`) is held against the report's one timeline (and against
    the `mark` printed beside it), so its badge never says the opposite of what another table or report says. A care
    verdict of a running or coming period passes through capacity (K3.2); a coming one also says how much practice
    the person will have by then."""
    claim = rules.claim(title, found, lang)
    said = READING.get(claim.status)
    if lords and said:
        verdict = settle_of(ctx)(*lords, period.start, period.end, said)
        if verdict == "mixed" or (mark and {said, mark} == {"favourable", "care"}):
            claim.status = "partly"
            claim.notes.append(rules.say("dashas", "settled_note", lang))
    if period.end > ctx.as_of:
        if claim.status == "not_met":
            claim.label, claim.notes = cards.tempered(ctx, "care")
        claim.notes += cards.practice_note(ctx, period.start)
    return claim


def build(ctx) -> Section:
    lang, chart = ctx.lang, ctx.chart
    say = lambda key, **kw: rules.say("dashas", key, lang, **kw)  # noqa: E731
    common = lambda key: rules.say("common", key, lang)  # noqa: E731
    day = lambda d: fmt_date(d, lang)  # noqa: E731
    born = chart.birth.birth_date
    last = born + timedelta(days=round(LIFE_YEARS * chart.settings.dasha_year_days))
    mds = [m for m in chart.timeline if m.end > born and m.start < last]
    span = [common("start"), common("end")]
    alive = lambda periods: [p for p in periods if p.end > born and p.start < last and p.end > p.start]  # noqa: E731
    dates = lambda p: [day(max(p.start, born)), day(p.end)]  # noqa: E731

    blocks: list = [Note(text=say("no_time"))] if chart.time_dependent else []
    blocks += [Heading(text=say("vim")), *cards.words_note(("dasha",), lang, dense=3)]
    blocks.append(
        Table(caption=say("vim"), head=[say("lord"), *span], rows=[[planet(m.lord, lang), *dates(m)] for m in mds])
    )
    for m in mds:
        rows = [[planet(a.lord, lang), *dates(a)] for a in alive(m.children)]
        caption = say("antar", lord=planet(m.lord, lang))
        blocks.append(Table(caption=caption, head=[say("sub"), *span], rows=rows, dense=3))
    now = next((i for i, m in enumerate(mds) if m.start <= ctx.as_of < m.end), 0)
    for m in mds[now : now + 3]:
        rows = [
            [planet(a.lord, lang), planet(p.lord, lang), *dates(p)]
            for a in alive(m.children)
            for p in alive(a.children)
        ]
        head = [say("sub"), say("pd"), *span]
        blocks.append(Collapse(summary=say("praty", lord=planet(m.lord, lang)), dense=2, blocks=[
            Table(caption=say("praty", lord=planet(m.lord, lang)), head=head, rows=rows)]))  # fmt: skip

    ruler = {y[0]: y[1] for y in YOGINIS}
    rows = [[say(y.lord), planet(ruler[y.lord], lang), *dates(y)] for y in alive(yogini_dasha(chart, cycles=4))]
    blocks += [
        Heading(text=say("yogini"), dense=2),
        Table(caption=say("yogini"), head=[say("yogini_col"), say("yogini_planet"), *span], rows=rows, dense=2),
    ]
    blocks.append(Heading(text=say("char"), dense=2))
    if chart.time_dependent:  # it starts from the lagna, which would be that of a made-up noon
        blocks.append(Note(text=say("char_no_time"), dense=2))
    else:
        rows = [[sign(SIGNS.index(c.lord), lang), *dates(c)] for c in alive(char_dasha(chart, cycles=2))]
        table = Table(caption=say("char"), head=[common("sign"), *span], rows=rows, dense=2, keep=True)
        # the table comes before the method note, so that its heading stays with it
        blocks += [table, Note(text=say("char_note"), dense=2)]

    blocks += [Heading(text=say("phala"), page_break=True), Note(text=say("phala_note"))]
    first = len(blocks)
    depth = Context(chart, ctx.as_of, load_settings())
    for m in mds:
        title = say("md_title", lord=planet(m.lord, lang), start=day(max(m.start, born)), end=day(m.end))
        blocks.append(Heading(text=title, level=3))
        found = rules.match("dashas", _md_facts(chart, m.lord))
        blocks.append(_claim(ctx, title, found, m, lang) if found else Note(text=say("no_rule")))
        for a in alive(m.children):
            facts = sub_facts(depth, m.lord, a.lord, a.start, a.end)
            found = classical.matching("antardasha", facts)
            title = say("ad_title", md=planet(m.lord, lang), lord=planet(a.lord, lang),
                        start=day(max(a.start, born)), end=day(a.end))  # fmt: skip
            missing = Note(text=f"{title}: {say('no_rule')}")
            blocks.append(_claim(ctx, title, found, a, lang, (m.lord, a.lord)) if found else missing)
    for block in blocks[first:]:
        block.dense = 1
    return Section(id="dashas", title=say("title"), intro=[say("intro1"), say("intro2")], blocks=blocks)
