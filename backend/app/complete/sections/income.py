"""C3.2: income streams ranked, business, trading read as trade, and the income timeline."""

from backend import i18n
from backend.app.detailed.contract import Note, Table

from .. import common as c
from .. import phrases
from . import young


def _say(ctx, key: str, **values) -> str:
    return phrases.say("income", key, ctx.lang, **values)


def _streams(ctx, chapter: dict) -> list:
    lang = ctx.lang
    found = chapter["data"]["streams"]
    rows = [[i18n.num(s["rank"], lang), c.label("subject", s["stream"], lang), c.level_cell(s["level"], lang)]
            for s in found]  # fmt: skip
    out = c.table(c.col("stream", lang), [c.col("rank", lang), c.col("stream", lang), c.col("verdict", lang)], rows)
    seen: set = set()
    for s in found:
        name = c.label("subject", s["stream"], lang)
        out += [c.heading(name, 3, keep=True),
                Note(text=_say(ctx, "stream_rank", stream=name, rank=i18n.num(s["rank"], lang),
                               level=c.label("level", s["level"], lang)))]  # fmt: skip
        out += c.reasons(ctx, s["reasons"], c.limit(ctx, "stream_reasons"), seen)
        if not c.result(ctx)["provisional"]:
            found = [(f"c{n}", ctx.chart.houses[n - 1].sign) for n in s["houses"]]
            out += c.places(ctx, found, _say(ctx, "label_stream_places", stream=name))
        if s["supported"] and not c.result(ctx)["provisional"]:
            out += c.windows(ctx, s["windows"], name, headed=False)
    return out


def _business(ctx, chapter: dict) -> list:
    lang, found = ctx.lang, chapter["data"]["business"]
    out = [c.heading(c.own("detail_business", lang), 2)]
    if fields := phrases.fields_text(found["kinds"], lang, most=8):
        out.append(Note(text=_say(ctx, "kinds", fields=fields)))
    out.append(Note(text=_say(ctx, f"mode_{found['mode']}")))
    out += [Note(text=_say(ctx, f"terms_{t}")) for t in found["partnership_terms"]]
    rows = []
    for phase in found["phases"]:
        name = c.label("phase", phase["id"], lang)
        if phase["start"] and phase["end"]:
            rows.append([name, c.day(phase["start"], ctx), c.day(phase["end"], ctx)])
        elif phase["start"]:
            out.append(Note(text=_say(ctx, "phase_from", phase=name, start=c.day(phase["start"], ctx))))
        else:
            out.append(Note(text=_say(ctx, "phase_open", phase=name)))
    if rows:
        head = [c.own("col_phase", lang), c.col("from", lang), c.col("to", lang)]
        out.append(Table(id="phases", caption=c.own("detail_phases", lang), head=head, rows=rows))
    if not c.result(ctx)["provisional"]:
        out += c.windows(ctx, chapter["windows"]["business_start"], c.label("subject", "business_start", lang))
    return out


def _places(ctx) -> list:
    """The houses of money and of trade."""
    lang, chart = ctx.lang, ctx.chart
    found = [(f"c{n}", chart.houses[n - 1].sign) for n in (2, 11, 10, 7, 3, 5)]
    return c.places(ctx, found, c.own("detail_income_places", lang))


def _given(ctx) -> list:
    """The family business and the trading experience as the order form gave them."""
    lang, inputs = ctx.lang, ctx.settings["complete"]
    lines = []
    if (business := inputs.family_business) and business.kind.strip():
        lines.append(_say(ctx, "family_business_given", kind=business.kind.strip()))
        if who := business.run_by.strip():
            lines.append(_say(ctx, "family_business_run_by", who=who))
        if business.wish:
            lines.append(_say(ctx, f"family_business_wish_{business.wish}"))
    if inputs.trading_years:
        lines.append(_say(ctx, "trading_years", years=i18n.num(inputs.trading_years, lang)))
    return c.given(ctx, lines)


def _trading(ctx, chapter: dict, extra: list) -> list:
    lang, found = ctx.lang, chapter["data"]["trading"]
    rows = [[c.label("phase", p["id"], lang), c.label("state", p["state"], lang)] for p in found["phases"]]
    title = c.own("detail_trading_phases", lang)
    return [c.heading(c.own("detail_trading", lang), 2), Note(text=_say(ctx, "trading_as_trade")),
            *c.table(title, [c.own("col_phase", lang), c.own("col_state", lang)], rows),
            *c.factor_cards(ctx, found["weak_factors"] + extra)]  # fmt: skip


def _timeline(ctx, chapter: dict) -> list:
    lang = ctx.lang
    none = c.common("label_no", lang)
    rows = [[phrases.period_text(p, lang), c.day(p["start"], ctx), c.day(p["end"], ctx),
             ", ".join(i18n.num(h, lang) for h in p["money_houses"]) or none,
             c.mark_cell(c.VERDICT_MARKS[p["tone"]], lang)] for p in chapter["data"]["timeline"]]  # fmt: skip
    head = [c.col("period", lang), c.col("from", lang), c.col("to", lang), c.own("col_houses", lang),
            c.col("mark", lang)]  # fmt: skip
    return [c.heading(c.own("detail_timeline", lang), 2), *c.table(c.own("detail_timeline", lang), head, rows)]


def build(ctx):
    who = c.reader(ctx)
    if who.minor:
        return young.build(ctx, "income")
    lang, chapter = ctx.lang, c.result(ctx)["chapters"]["income"]
    used = {f["condition_id"] for f in chapter["data"]["trading"]["weak_factors"]}
    rest = [f for f in chapter["factors"] if f["condition_id"] not in used]
    trades = ctx.settings["complete"].trading not in (None, "none")
    verdicts = {k: v for k, v in chapter["verdicts"].items() if who.works or k == "income" or k == "trading" and trades}
    blocks = [*c.provisional(ctx), *c.verdict_table(ctx, verdicts),
              c.heading(c.own("detail_reasons", lang), 3), *c.reasons(ctx, chapter["reasons"], c.limit(ctx, "reasons")),
              *(_places(ctx) if not c.result(ctx)["provisional"] else []), *_given(ctx), *_streams(ctx, chapter),
              *(_business(ctx, chapter) if who.works else []),
              *(_trading(ctx, chapter, rest) if who.works or trades else c.factor_cards(ctx, chapter["factors"])),
              *_timeline(ctx, chapter), *c.actions(ctx, chapter["actions"])]  # fmt: skip
    return c.section(ctx, "income", blocks, None if who.works else ("income", "settled"))
