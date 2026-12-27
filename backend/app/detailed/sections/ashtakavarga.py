"""Section "ashtakavarga": BAV, prastara, SAV (BPHS ch. 66 and 72), the reductions and pinda (ch. 67-69)."""

from backend import i18n
from backend.app.part1 import _chart_data, _house_band
from engine.constants import PLANETS, SEVEN
from engine.detailed.prastara import CONTRIBUTORS, prastara, shodhana

from ..contract import ChartBlock, Grid, Heading, Note, Section, Table
from .relations import rule, words

_TONE = {"strength": "good", "middle": "mid", "attention": "low"}


def build(ctx) -> Section:
    lang, chart = ctx.lang, ctx.chart
    w = words("ashtakavarga", lang)
    n = lambda v: i18n.num(v, lang)  # noqa: E731
    signs = [i18n.sign(s, lang) for s in range(12)]
    base = chart.houses[0].sign
    data = _chart_data(chart, base, {p: chart.planets[p].sign for p in PLANETS})
    who = lambda c: w("lagna") if c == "lagna" else i18n.planet(c, lang)  # noqa: E731

    blocks = [Note(text=w("moon_base"))] if chart.time_dependent else []
    blocks.append(Heading(text=w("bav")))
    blocks.append(Grid(columns=2, items=[
        ChartBlock(title=i18n.planet(p, lang), chart=data, points=chart.bav[p]) for p in SEVEN
    ], dense=1))  # fmt: skip
    blocks.append(Heading(text=w("prastara"), page_break=True, dense=1))
    for p, rows in prastara(chart).items():
        body = [[who(c), *(n(v) for v in rows[c]), n(sum(rows[c]))] for c in CONTRIBUTORS]
        body.append([w("total"), *(n(v) for v in chart.bav[p]), n(sum(chart.bav[p]))])
        blocks.append(Table(caption=f"{w('prastara')}: {i18n.planet(p, lang)}",
                            head=[w("contributor"), *signs, w("total")], rows=body, marked=[len(body) - 1],
                            wide=True, dense=1))  # fmt: skip

    blocks.append(Heading(text=w("sav")))
    blocks.append(ChartBlock(title=w("sav"), chart=data, points=chart.sav_by_sign, dense=1))
    bands = [_house_band(v) for v in chart.sav]
    blocks.append(Table(
        caption=w("sav"), head=[w("house"), w("sign"), w("points"), ""],
        rows=[[n(i + 1), signs[(base + i) % 12], {"v": n(v), "tone": _TONE[bands[i]]}, w(f"b_{bands[i]}")]
              for i, v in enumerate(chart.sav)], dense=1,
    ))  # fmt: skip
    for band in _TONE:
        houses = [n(i + 1) for i, b in enumerate(bands) if b == band]
        if houses:
            found_rule = rule("ashtakavarga", f"sav.{band}", lang, houses=", ".join(houses))
            found_rule.dense = 1
            blocks.append(found_rule)

    found = shodhana(chart)
    for key in ("trikona", "ekadhipatya"):
        blocks.append(Table(caption=w(key), head=[w("planet"), *signs], wide=True, dense=1,
                            rows=[[i18n.planet(p, lang), *(n(v) for v in found[p][key])] for p in SEVEN]))
    keys = ("rasi_pinda", "graha_pinda", "pinda")
    blocks.append(Table(caption=w("pinda"), head=[w("planet"), *(w(k) for k in keys)],
                        rows=[[i18n.planet(p, lang), *(n(found[p][k]) for k in keys)] for p in SEVEN], dense=1))
    blocks.append(Note(text=w("note"), dense=1))
    return Section(id="ashtakavarga", title=w("title"), intro=[w("intro1"), w("intro2")], blocks=blocks)
