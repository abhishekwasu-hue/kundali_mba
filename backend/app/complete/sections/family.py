"""C3.3: marriage and family from the native's chart. Nothing about relationships outside the marriage."""

from backend import i18n
from backend.app.detailed.contract import Grid, Note
from backend.app.detailed.sections.charts import chart_block

from .. import common as c
from .. import phrases
from . import young

PURPOSES = ("marriage", "children", "home_move")


def _facts(ctx, data: dict) -> list:
    lang = ctx.lang
    say = lambda key, **kw: phrases.say("family", key, lang, **kw)  # noqa: E731
    out = [Note(text=say("darakaraka", planet=phrases.planets([data["darakaraka"]], lang)))]
    if d9 := data.get("d9"):
        if d9["seventh_occupants"]:
            out.append(Note(text=say("d9", planets=phrases.planets(d9["seventh_occupants"], lang))))
        if c.reader(ctx).married:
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
    who = c.reader(ctx)
    title = "detail_places" if who.married or who.may_marry else "detail_places_ties"
    return c.places(ctx, found, c.own(title, ctx.lang))


def _given(ctx, notes: list[str]) -> list:
    """The spouse's work and the children, as the order form gave them."""
    lang, inputs = ctx.lang, ctx.settings["complete"]
    lines, grown = [], "" if c.reader(ctx).raising else "_grown"
    if (work := inputs.spouse_profession.strip()) and c.reader(ctx).married:
        lines.append(phrases.say("family", "given_spouse_profession", lang, work=work))
    if "children_given" in notes:
        count = inputs.children_count or len(inputs.children_birth_years)
        lines.append(phrases.say("family", f"given_children{grown}", lang, count=i18n.num(count, lang)))
        if years := inputs.children_birth_years:
            text = ", ".join(i18n.num(y, lang) for y in sorted(years))
            lines.append(phrases.say("family", f"given_birth_years{grown}", lang, years=text))
    if "children_age" in notes and c.reader(ctx).married:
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
    """The lists for this person's situation: a partner, small or grown children and an age are never presumed."""
    lang, who, out = ctx.lang, c.reader(ctx), []
    say = lambda key: phrases.say("family", key, lang)  # noqa: E731
    lists = [(c.own("detail_family_marriage", lang), [f"marriage_{k}" for k in range(1, 6)]) if who.married else
             (say("label_habits_ties"), [f"ties_{k}" for k in range(1, 6)])]  # fmt: skip
    if who.raising:
        lists.append((c.own("detail_family_children", lang), [f"children_{k}" for k in range(1, 5)]))
    elif who.has_children:
        lists.append((say("label_habits_grown"), [f"grown_{k}" for k in range(1, 5)]))
    first = ("own_home_1", "own_home_2") if who.elder else ("home_1", "home_2")
    lists.append((c.own("detail_family_home", lang), [*first, "home_3", "home_4"]))
    if who.married and not who.elder:
        lists.append((c.own("detail_family_talk", lang), [f"talk_{k}" for k in range(1, 5)]))
    else:
        lists.append((say("label_talk_own"), [f"talk_own_{k}" for k in range(1, 5)]))
    for title, keys in lists:
        out += [c.heading(title, 3, keep=True), *(Note(text=say(k)) for k in keys)]
    return out


def build(ctx):
    who = c.reader(ctx)
    if who.minor:
        return young.build(ctx, "family")
    lang, chapter = ctx.lang, c.result(ctx)["chapters"]["family"]
    say = lambda key: phrases.say("family", key, lang)  # noqa: E731
    judged = "spouse_judged_from_native_chart" if who.married else "judged_ahead" if who.may_marry else "judged_ties"
    # what is read: a marriage where there is or may be one, children where there are any or may be
    topics = {"marriage": who.married or who.may_marry, "children": who.married or who.may_marry or who.has_children}
    verdicts = {k: v for k, v in chapter["verdicts"].items() if topics[k]}
    blocks = [*c.provisional(ctx), Note(text=say(judged)), *(c.verdict_table(ctx, verdicts) if verdicts else []),
              c.heading(c.own("detail_reasons", lang), 3), *c.reasons(ctx, chapter["reasons"]),
              *_facts(ctx, chapter["data"]), *_given(ctx, chapter["notes"])]  # fmt: skip
    if not c.result(ctx)["provisional"]:
        blocks += [*_places(ctx, chapter["data"]), *_charts(ctx)]
        if who.married or who.may_marry:
            blocks.append(Note(text=say("window_note")))
        for purpose in PURPOSES:
            if purpose == "marriage" and who.married:
                blocks.append(Note(text=say("married_no_window")))
            elif (purpose == "home_move" or purpose == "marriage" and who.may_marry
                  or purpose == "children" and who.marital in (None, "married")
                  and not {"children_given", "children_age"} & set(chapter["notes"])):  # fmt: skip
                blocks += c.windows(ctx, chapter["windows"][purpose], c.label("subject", purpose, lang))
    blocks += [*c.actions(ctx, chapter["actions"]), *_habits(ctx), *c.factor_cards(ctx, chapter["factors"])]
    return c.section(ctx, "family", blocks, None if who.married or who.may_marry else ("family", "ties"))
