"""The annual chart of the running year (change order 14, D1.13): the existing Tajika engine, printed."""

from datetime import datetime, time, timedelta

from backend import i18n
from backend.app.part1 import _chart_data
from backend.i18n.inflect import fill
from backend.narrator.transit_section import phrases as themes
from engine.timezones import jd_to_datetime
from engine.varshaphal import Varshaphal, varshaphal

from ..contract import KV, ChartBlock, Note, Section, Table
from .saturn import intro, phrases, rule

SUPPORTING_HOUSES = (1, 2, 3, 5, 9, 10, 11)  # Tajika: where the muntha helps


def running_year(ctx) -> Varshaphal:
    """The annual chart that holds `as_of` (never before the birth year)."""
    noon = datetime.combine(ctx.as_of, time(12)) - timedelta(minutes=ctx.chart.time.utc_offset_minutes)
    jd = noon.toordinal() + 1721424.5 + (noon.hour + noon.minute / 60) / 24
    first = ctx.chart.birth.birth_date.year
    out = varshaphal(ctx.chart, max(ctx.as_of.year, first))
    if jd < out.start_jd and out.year > first:
        out = varshaphal(ctx.chart, out.year - 1)
    return out


def build(ctx) -> Section:
    said, lang = phrases("varshaphal"), ctx.lang
    v = ctx.cache.get("varshaphal") or ctx.cache.setdefault("varshaphal", running_year(ctx))
    kv, head = said["kv"], said["head"]
    offset = timedelta(minutes=ctx.chart.time.utc_offset_minutes)
    start, end = ((jd_to_datetime(j) + offset).date() for j in (v.start_jd, v.end_jd))
    rows = [
        (kv["period"][lang], fill(said["range"][lang], lang, a=i18n.fmt_date(start, lang), b=i18n.fmt_date(end, lang))),
        (kv["age"][lang], i18n.num(v.completed_years, lang)),
        (kv["return"][lang], kv["day" if v.day_return else "night"][lang]),
        (kv["lagna"][lang], i18n.sign(v.chart.lagna.sign, lang)),
        (
            kv["muntha"][lang],
            fill(kv["muntha_value"][lang], lang,
                sign=i18n.sign(v.muntha_sign, lang), house=i18n.num(v.muntha_house, lang)
            ),
        ),
        (kv["muntha_lord"][lang], i18n.planet(v.muntha_lord, lang)),
        (kv["year_lord"][lang], i18n.planet(v.year_lord, lang)),
    ]
    good = v.muntha_house in SUPPORTING_HOUSES
    blocks = [KV(rows=rows)]
    if v.time_dependent:
        blocks.append(Note(text=said["unknown_note"][lang]))
    else:
        blocks.append(
            rule(
                said["rules"]["muntha_good" if good else "muntha_care"],
                lang,
                house=i18n.num(v.muntha_house, lang),
                theme=themes()["houses"][v.muntha_house][lang],
            )
        )
    blocks.append(
        rule(
            said["rules"]["year_lord"],
            lang,
            planet=i18n.planet(v.year_lord, lang),
            gift=themes()["planets"].get(v.year_lord, {}).get("gift", said["moon_gift"])[lang],
        )
    )
    signs = {name: p.sign for name, p in v.chart.planets.items()}
    blocks += [
        ChartBlock(title=said["chart_title"][lang], chart=_chart_data(v.chart, v.chart.lagna.sign, signs)),
        Table(
            caption=said["claim_caption"][lang],
            head=[head[k][lang] for k in ("lord", "bala", "lagna")],
            rows=[
                [
                    i18n.planet(c.planet, lang),
                    i18n.num(f"{c.bala:.2f}", lang),
                    said["yes" if c.aspects_lagna else "no"][lang],
                ]
                for c in v.claimants
            ],
        ),
        Table(
            caption=said["mudda_caption"][lang],
            head=[head[k][lang] for k in ("lord", "start", "end")],
            rows=[
                [i18n.planet(d.lord, lang), i18n.fmt_date(d.start, lang), i18n.fmt_date(d.end, lang)] for d in v.mudda
            ],
            marked=[k for k, d in enumerate(v.mudda) if d.start <= ctx.as_of < d.end],
        ),
    ]
    for block in blocks:
        block.dense = block.dense or 1
    return Section(id="varshaphal", title=said["title"][lang], intro=intro(said, lang), blocks=blocks)
