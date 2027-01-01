"""C3.1: career, promotion and foreign settlement. Nothing here speaks of visa or immigration rules."""

from backend import i18n
from backend.app.detailed.contract import Grid, Note
from backend.app.detailed.sections.charts import chart_block

from .. import common as c
from .. import phrases
from . import young

PURPOSES = ("promotion", "go_abroad", "settle_abroad", "return_home")


def _facts(ctx, data: dict) -> list:
    lang = ctx.lang
    say = lambda key, **kw: phrases.say("career", key, lang, **kw)  # noqa: E731
    fields = data["livelihood"].get("fields", []) + data["tenth_sign"].get("fields", [])
    out = []
    if text := phrases.fields_text(list(dict.fromkeys(fields)), lang, most=8):
        out.append(Note(text=say("fields", fields=text)))
    if tenth := (data.get("d10") or {}).get("tenth_occupants"):
        out.append(Note(text=say("tenth_occupants", planets=phrases.planets(tenth, lang))))
    if (a10 := data.get("a10")) and a10["occupants"]:
        out.append(Note(text=say("a10_occupants", planets=phrases.planets(a10["occupants"], lang))))
    return out


def _foreign(ctx, data: dict) -> list:
    lang, found = ctx.lang, data.get("foreign")
    if not found:
        return []
    say = lambda key, **kw: phrases.say("career", key, lang, **kw)  # noqa: E731
    out = [c.heading(c.own("detail_foreign", lang), 3),
           Note(text=say("foreign_level", level=c.label("level", found["level"], lang)))]  # fmt: skip
    rows = [[c.own(f"foreign_{f['id']}", lang), c.common("label_yes" if f["present"] else "label_no", lang)]
            for f in found["factors"]]  # fmt: skip
    out += c.table(c.own("detail_foreign", lang), [c.own("col_factor", lang), c.own("col_found", lang)], rows)
    out += [Note(text=phrases.foreign_text(f["id"], f["params"], lang)) for f in found["factors"] if f["present"]]
    if data["stay"]["told"]:
        out.append(Note(text=say(f"stay_{data['stay']['tendency']}")))
    if c.reader(ctx).works:
        out.append(Note(text=say(f"money_{data['money']['lean']}")))
    return out


def _given(ctx) -> list:
    """Education, work, employer and country as the order form gave them."""
    lang, inputs = ctx.lang, ctx.settings["complete"]
    say = lambda key, **kw: phrases.say("career", key, lang, **kw)  # noqa: E731
    lines = []
    if text := inputs.education.strip():
        lines.append(say("given_education", education=text))
    if text := inputs.profession.strip():
        lines.append(say("given_work", work=text))
    if text := inputs.current_role.strip():
        lines.append(say("given_role", role=text))
    if inputs.employer_type and c.reader(ctx).at_work:
        lines.append(say(f"employer_{inputs.employer_type}"))
    if text := inputs.country.strip():
        lines.append(say("given_country", country=text))
    return c.given(ctx, lines)


def _places(ctx) -> list:
    """The houses of work and of living abroad, and the D10."""
    lang, chart = ctx.lang, ctx.chart
    found = [(f"c{n}", chart.houses[n - 1].sign) for n in (10, 6, 2, 11, 9, 12)]
    signs = chart.vargas["D10"]
    d10 = chart_block(f"D{i18n.num(10, lang)}", chart, signs["lagna"], signs)
    return [Note(text=phrases.say("career", "places_note", lang)),
            *c.places(ctx, found, c.own("detail_career_places", lang)),
            c.heading(c.own("detail_career_chart", lang), 3, keep=True), Grid(columns=1, items=[d10])]  # fmt: skip


def build(ctx):
    who = c.reader(ctx)
    if who.minor:
        return young.build(ctx, "career")
    lang, chapter = ctx.lang, c.result(ctx)["chapters"]["career"]
    data = chapter["data"]
    verdicts = {k: v for k, v in chapter["verdicts"].items() if who.works or k == "foreign"
                if who.at_work or k != "promotion"}  # fmt: skip
    blocks = [*c.provisional(ctx), *c.verdict_table(ctx, verdicts),
              c.heading(c.own("detail_reasons", lang), 3), *c.reasons(ctx, chapter["reasons"], c.limit(ctx, "reasons")),
              *_facts(ctx, data), *_given(ctx),
              *(_places(ctx) if not c.result(ctx)["provisional"] else []), *_foreign(ctx, data)]  # fmt: skip
    if not c.result(ctx)["provisional"]:
        for purpose in PURPOSES:
            if not who.at_work and purpose == "promotion" or not who.works and not chapter["windows"][purpose]:
                continue
            if purpose == "go_abroad" and "already_abroad" in chapter["notes"]:
                blocks.append(Note(text=phrases.say("career", "already_abroad", lang)))
                continue
            blocks += c.windows(ctx, chapter["windows"][purpose], c.label("subject", purpose, lang))
    blocks += [*c.actions(ctx, chapter["actions"]), *c.factor_cards(ctx, chapter["factors"])]
    return c.section(ctx, "career", blocks, None if who.works else ("career", "settled"))
