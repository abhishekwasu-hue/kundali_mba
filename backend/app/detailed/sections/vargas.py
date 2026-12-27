"""Section 4: the sixteen vargas, four to a page, with the summary table and the vimshopaka strength."""

from backend import i18n
from engine.constants import EXALTATION, PLANETS, SEVEN, SIGN_LORDS
from engine.ephemeris import get_ephemeris
from engine.vargas import VARGAS, varga_sign
from engine.vimshopaka import vimshopaka

from ..contract import Grid, Heading, Note, Rule, Section, Table
from .charts import chart_block
from .cover import intro, say

MINUTES = 5


def changing_lagnas(ctx) -> list[int]:
    """Divisions whose lagna sign differs within five minutes either side of the birth time."""
    chart, birth = ctx.chart, ctx.birth
    if chart.time_dependent:
        return []
    eph, step = get_ephemeris(), MINUTES / 1440
    ends = [eph.angles(chart.time.jd_ut + d, birth.latitude, birth.longitude, chart.settings.ayanamsa)[0]
            for d in (-step, step)]  # fmt: skip
    return [d for d in VARGAS if any(varga_sign(a, d) != chart.vargas[f"D{d}"]["lagna"] for a in ends)]


def _exalted(planet: str, sign: int) -> bool:
    value = EXALTATION.get(planet)
    return value is not None and sign == (value[0] if isinstance(value, tuple) else value)


def build(ctx) -> Section:
    lang, chart = ctx.lang, ctx.chart
    t = lambda *p, **v: say("vargas", lang, *p, **v)  # noqa: E731
    changed = changing_lagnas(ctx)
    label = lambda d: f"{t('rules', f'bphs.varga.D{d}', 'name')} (D{i18n.num(d, lang)})"  # noqa: E731
    blocks = [Note(text=t("no_time"))] if chart.time_dependent else []
    if changed:
        blocks.append(Note(text=t("changed_list", list=", ".join(label(d) for d in changed))))
    for start in range(0, len(VARGAS), 4):
        group = VARGAS[start:start + 4]
        items = []
        for d in group:
            signs = chart.vargas[f"D{d}"]
            base = signs["moon"] if chart.time_dependent else signs["lagna"]
            items.append(chart_block(label(d), chart, base, signs, mark=t("changes") if d in changed else None))
        blocks.append(Grid(columns=2, items=items, page_break=start > 0, dense=1))
        for d in group:
            key = f"bphs.varga.D{d}"
            blocks.append(Rule(text=t("line", varga=label(d), matter=t("rules", key, "matter")), rule_ids=[key],
                               source=t("source"), polarity="mixed", dense=2))  # fmt: skip
    blocks.append(Heading(text=t("summary"), page_break=True))
    for half in (VARGAS[:8], VARGAS[8:]):
        head = [t("planet"), *(f"D{i18n.num(d, lang)}" for d in half)]
        rows = [[i18n.planet(p, lang), *(i18n.sign(chart.vargas[f"D{d}"][p], lang) for d in half)] for p in PLANETS]
        blocks.append(Table(caption=t("summary"), head=head, rows=rows, wide=True, dense=1))
    rows = []
    for p in SEVEN:
        signs = [chart.vargas[f"D{d}"][p] for d in VARGAS]
        own = sum(SIGN_LORDS[s] == p or _exalted(p, s) for s in signs)
        points = vimshopaka(p, chart.vargas)
        tone = "good" if points >= 15 else "mid" if points >= 10 else "low"
        rows.append([i18n.planet(p, lang), i18n.num(own, lang),
                     {"v": i18n.num(f"{points:.2f}", lang), "tone": tone}])  # fmt: skip
    blocks.append(Table(caption=t("count"), head=[t("planet"), t("own"), t("vimshopaka")], rows=rows, dense=1))
    return Section(id="vargas", title=t("title"), intro=intro("vargas", lang), blocks=blocks)
