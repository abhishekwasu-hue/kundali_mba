"""C3.2: income streams ranked, business, trading read as trade, and the income timeline."""

from backend import i18n
from backend.app.detailed.contract import Note

from .. import common as c
from .. import phrases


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
        if s["supported"] and not c.result(ctx)["provisional"]:
            out += c.windows(ctx, s["windows"], c.label("subject", s["stream"], lang))
    return out


def _business(ctx, chapter: dict) -> list:
    lang, found = ctx.lang, chapter["data"]["business"]
    out = [c.heading(c.own("detail_business", lang), 2)]
    if fields := phrases.fields_text(found["kinds"], lang, most=8):
        out.append(Note(text=_say(ctx, "kinds", fields=fields)))
    out.append(Note(text=_say(ctx, f"mode_{found['mode']}")))
    out += [Note(text=_say(ctx, f"terms_{t}")) for t in found["partnership_terms"]]
    for phase in found["phases"]:
        name = c.label("phase", phase["id"], lang)
        if phase["start"] and phase["end"]:
            out.append(Note(text=_say(ctx, "phase_span", phase=name, start=c.day(phase["start"], ctx),
                                      end=c.day(phase["end"], ctx))))  # fmt: skip
        else:
            out.append(Note(text=_say(ctx, "phase_open", phase=name)))
    if not c.result(ctx)["provisional"]:
        out += c.windows(ctx, chapter["windows"]["business_start"], c.label("subject", "business_start", lang))
    return out


def _trading(ctx, chapter: dict) -> list:
    lang, found = ctx.lang, chapter["data"]["trading"]
    rows = [[c.label("phase", p["id"], lang), c.label("state", p["state"], lang)] for p in found["phases"]]
    return [c.heading(c.own("detail_trading", lang), 2), Note(text=_say(ctx, "trading_as_trade")),
            *c.table(c.own("detail_trading", lang), [c.own("col_phase", lang), c.own("col_state", lang)], rows),
            *c.factor_cards(ctx, found["weak_factors"])]  # fmt: skip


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
    lang, chapter = ctx.lang, c.result(ctx)["chapters"]["income"]
    used = {f["condition_id"] for f in chapter["data"]["trading"]["weak_factors"]}
    blocks = [*c.provisional(ctx), *c.verdict_table(ctx, chapter["verdicts"]),
              c.heading(c.own("detail_reasons", lang), 3), *c.reasons(ctx, chapter["reasons"], c.limit(ctx, "reasons")),
              *_streams(ctx, chapter), *_business(ctx, chapter), *_trading(ctx, chapter), *_timeline(ctx, chapter),
              *c.actions(ctx, chapter["actions"]),
              *c.factor_cards(ctx, [f for f in chapter["factors"] if f["condition_id"] not in used])]  # fmt: skip
    return c.section(ctx, "income", blocks)
