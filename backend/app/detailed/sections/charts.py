"""Section 3: lagna, Moon and Navamsa charts with the planet table and the birth-time note."""

from types import SimpleNamespace

from backend import i18n
from backend.app.part1 import _chart_data
from backend.narrator import partb_section
from engine.constants import PLANETS, VIMSHOTTARI
from engine.partb.sensitivity import sensitivity

from ..contract import ChartBlock, Grid, Heading, Note, Section, Table
from .cover import degrees, intro, phrases, say

_SPAN = 360 / 27
_YEARS = sum(years for _, years in VIMSHOTTARI)


def star_and_sub(longitude: float) -> tuple[str, str]:
    """Nakshatra lord and sub lord: a nakshatra is cut in Vimshottari proportions, starting from its own lord."""
    star = int(longitude % 360 // _SPAN)
    done = (longitude % 360 - star * _SPAN) / _SPAN * _YEARS
    index = star % 9
    for step in range(9):
        lord, years = VIMSHOTTARI[(index + step) % 9]
        if done < years:
            return VIMSHOTTARI[index][0], lord
        done -= years
    return VIMSHOTTARI[index][0], VIMSHOTTARI[(index + 8) % 9][0]


def chart_block(title: str, chart, lagna_sign: int, signs: dict[str, int], **extra) -> ChartBlock:
    return ChartBlock(title=title, chart=_chart_data(chart, lagna_sign, signs), **extra)


def build(ctx) -> Section:
    lang, chart = ctx.lang, ctx.chart
    t = lambda *p: say("charts", lang, *p)  # noqa: E731
    unknown = chart.time_dependent
    signs = {p: chart.planets[p].sign for p in PLANETS}
    items = [chart_block(t("moon"), chart, chart.moon_sign, signs)]
    if not unknown:
        items = [chart_block(t("d1"), chart, chart.lagna.sign, signs), *items,
                 chart_block(t("d9"), chart, chart.vargas["D9"]["lagna"], chart.vargas["D9"])]  # fmt: skip
    blocks = [Note(text=t("no_time"))] if unknown else []
    blocks += [Grid(columns=2, items=items), Heading(text=t("planets"))]  # the grid carries the key

    def row(name: str, p, house: str, lords: str, dignity: str, state: str, d9: int) -> list[str]:
        star, sub = star_and_sub(p.longitude)
        return [name, i18n.sign(p.sign, lang), degrees(p.degree, lang),
                f"{i18n.nakshatra(p.nakshatra, lang)} - {i18n.num(p.pada, lang)}", i18n.planet(star, lang),
                i18n.planet(sub, lang), house, lords, dignity, state, i18n.sign(d9, lang)]  # fmt: skip

    rows = []
    if not unknown:
        rows.append(row(i18n.name("terms", "lagna", lang), chart.lagna, i18n.num(1, lang), "-", "-", "-",
                        chart.vargas["D9"]["lagna"]))  # fmt: skip
    for name in PLANETS:
        p = chart.planets[name]
        state = [t("marks", "retrograde")] if p.retrograde and name not in ("rahu", "ketu") else []
        state += [t("marks", "combust")] if p.combust else []
        dignity = i18n.dignity_name(p.dignity, lang) if p.dignity else "-"
        rows.append(row(i18n.planet(name, lang), p, i18n.num(p.house, lang),
                        ", ".join(i18n.num(h, lang) for h in p.lord_of) or "-", dignity, " ".join(state) or "-",
                        chart.vargas["D9"][name]))  # fmt: skip
    head = [c[lang] for c in phrases("charts")["columns"]]
    blocks.append(Table(caption=t("planets"), head=head, rows=rows, wide=True))
    note = None
    if not unknown:
        writer = partb_section._Writer(chart, SimpleNamespace(as_of=ctx.as_of), lang,
                                       SimpleNamespace(sensitivity=sensitivity(chart)))  # fmt: skip
        note = writer.birth_time()
    if note:
        blocks += [Heading(text=t("birth_time"), level=3), *(Note(text=x) for x in note["lines"])]
    return Section(id="charts", title=t("title"), intro=intro("charts", lang), blocks=blocks)

