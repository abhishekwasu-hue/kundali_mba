"""C3.3: marriage and family from the native's chart. Nothing about relationships outside the marriage."""

from backend import i18n
from backend.app.detailed.contract import Grid, Note
from backend.app.detailed.sections.charts import chart_block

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
    chart = ctx.chart
    found = [("seventh", data["seventh"]["sign"]), ("upapada", data["upapada"]["sign"]),
             ("second_from_ul", data["second_from_ul"]["sign"]), ("fifth", chart.houses[4].sign),
             ("fourth", chart.houses[3].sign)]  # fmt: skip
    return c.places(ctx, found, c.own("detail_places", ctx.lang))


def _given(ctx, notes: list[str]) -> list:
    """The spouse's work and the children, as the order form gave them."""
    lang, inputs = ctx.lang, ctx.settings["complete"]
    lines = []
    if work := inputs.spouse_profession.strip():
        lines.append(phrases.say("family", "given_spouse_profession", lang, work=work))
    if "children_given" in notes:
        count = inputs.children_count or len(inputs.children_birth_years)
        lines.append(phrases.say("family", "given_children", lang, count=i18n.num(count, lang)))
        if years := inputs.children_birth_years:
            text = ", ".join(i18n.num(y, lang) for y in sorted(years))
            lines.append(phrases.say("family", "given_birth_years", lang, years=text))
    if "children_age" in notes:
        lines.append(phrases.say("family", "children_age", lang))
    return c.given(ctx, lines)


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
              *_facts(ctx, chapter["data"]), *_given(ctx, chapter["notes"])]  # fmt: skip
    if not c.result(ctx)["provisional"]:
        blocks += [*_places(ctx, chapter["data"]), *_charts(ctx), Note(text=say("window_note"))]
        for purpose in PURPOSES:
            if purpose == "marriage" and married:
                blocks.append(Note(text=say("married_no_window")))
            elif purpose != "children" or not {"children_given", "children_age"} & set(chapter["notes"]):
                blocks += c.windows(ctx, chapter["windows"][purpose], c.label("subject", purpose, lang))
    blocks += [*c.actions(ctx, chapter["actions"]), *_habits(ctx), *c.factor_cards(ctx, chapter["factors"])]
    return c.section(ctx, "family", blocks)
