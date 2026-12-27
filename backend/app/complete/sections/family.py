"""C3.3: marriage and family from the native's chart. Nothing about relationships outside the marriage."""

from backend import i18n
from backend.app.detailed.contract import Grid, Note
from backend.app.detailed.sections.charts import chart_block
from engine.constants import PLANETS, SIGN_LORDS
from engine.positions import aspected_signs

from .. import common as c
from .. import phrases

PURPOSES = ("marriage", "children", "home_move")


def _facts(ctx, data: dict) -> list:
    lang = ctx.lang
    say = lambda key, **kw: phrases.say("family", key, lang, **kw)  # noqa: E731
    out = [Note(text=say("darakaraka", planet=phrases.planets([data["darakaraka"]], lang)))]
    if d9 := data.get("d9"):
        if d9["seventh_occupants"]:
            out.append(Note(text=say("d9", planets=phrases.planets(d9["seventh_occupants"], lang))))
        out.append(Note(text=say(f"spouse_career_{'yes' if data['spouse_career']['support'] else 'no'}")))
        out += [Note(text=say(f"friction_{k}")) for k in data["friction"]]
        if data["d7"]["fifth_occupants"]:
            out.append(Note(text=say("d7", planets=phrases.planets(data["d7"]["fifth_occupants"], lang))))
    return out


def _places(ctx, data: dict) -> list:
    """The signs the chapter reads, with who sits in each and who looks at it."""
    lang, chart = ctx.lang, ctx.chart
    signs = {p: chart.planets[p].sign for p in PLANETS}
    found = [("seventh", data["seventh"]["sign"]), ("upapada", data["upapada"]["sign"]),
             ("second_from_ul", data["second_from_ul"]["sign"]), ("fifth", chart.houses[4].sign),
             ("fourth", chart.houses[3].sign)]  # fmt: skip
    none = c.common("label_no", lang)
    rows = []
    for key, sign in found:
        inside = [p for p, s in signs.items() if s == sign]
        seeing = [p for p, s in signs.items() if sign in aspected_signs(p, s)]
        rows.append([c.own(f"place_{key}", lang), i18n.sign(sign, lang), i18n.planet(SIGN_LORDS[sign], lang),
                     phrases.planets(inside, lang) or none, phrases.planets(seeing, lang) or none])  # fmt: skip
    head = [c.own("col_place", lang), c.own("col_sign", lang),
            c.own("col_lord", lang), c.own("col_inside", lang), c.own("col_seeing", lang)]  # fmt: skip
    title = c.own("detail_places", lang)
    return [c.heading(title, 3, keep=True), *c.table(title, head, rows)]


def _charts(ctx) -> list:
    items = []
    for d in (9, 7):
        signs = ctx.chart.vargas[f"D{d}"]
        title = f"D{i18n.num(d, ctx.lang)}"
        items.append(chart_block(title, ctx.chart, signs["lagna"], signs))
    return [c.heading(c.own("detail_family_charts", ctx.lang), 3, keep=True), Grid(columns=2, items=items)]


def _habits(ctx) -> list:
    lang, out = ctx.lang, []
    for name, count in (("marriage", 5), ("children", 4), ("home", 4), ("talk", 4)):
        out.append(c.heading(c.own(f"detail_family_{name}", lang), 3, keep=True))
        out += [Note(text=phrases.say("family", f"{name}_{k}", lang)) for k in range(1, count + 1)]
    return out


def build(ctx):
    lang, chapter = ctx.lang, c.result(ctx)["chapters"]["family"]
    say = lambda key: phrases.say("family", key, lang)  # noqa: E731
    married = ctx.settings.get("complete") and ctx.settings["complete"].marital_status == "married"
    blocks = [*c.provisional(ctx), Note(text=say("spouse_judged_from_native_chart")),
              *(c.verdict_table(ctx, chapter["verdicts"]) if chapter["verdicts"] else []),
              c.heading(c.own("detail_reasons", lang), 3), *c.reasons(ctx, chapter["reasons"]),
              *_facts(ctx, chapter["data"])]  # fmt: skip
    if not c.result(ctx)["provisional"]:
        blocks += [*_places(ctx, chapter["data"]), *_charts(ctx), Note(text=say("window_note"))]
        for purpose in PURPOSES:
            if purpose == "marriage" and married:
                blocks.append(Note(text=say("married_no_window")))
            else:
                blocks += c.windows(ctx, chapter["windows"][purpose], c.label("subject", purpose, lang))
    blocks += [*c.actions(ctx, chapter["actions"]), *_habits(ctx), *c.factor_cards(ctx, chapter["factors"])]
    return c.section(ctx, "family", blocks)
