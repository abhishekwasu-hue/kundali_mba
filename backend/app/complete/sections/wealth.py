"""C3.4: asset kinds, property and investment windows, consolidation; always with the not-advice note."""

from backend.app.detailed.contract import Note

from .. import common as c
from .. import phrases
from . import young


def _say(ctx, key: str, **values) -> str:
    return phrases.say("wealth", key, ctx.lang, **values)


def build(ctx):
    if c.reader(ctx).minor:
        return young.build(ctx, "wealth")
    lang, chapter = ctx.lang, c.result(ctx)["chapters"]["wealth"]
    assets = chapter["data"]["assets"]
    blocks = [*c.provisional(ctx), Note(text=_say(ctx, "not_financial_advice")),
              *c.verdict_table(ctx, chapter["verdicts"]),
              c.heading(c.own("detail_reasons", lang), 3),
              *c.reasons(ctx, chapter["reasons"], c.limit(ctx, "reasons"))]  # fmt: skip
    name = lambda a: c.label("asset", a, lang)  # noqa: E731
    blocks += c.table(c.col("asset", lang), [c.col("asset", lang), c.col("verdict", lang)],
                      [[name(a["asset"]), c.level_cell(a["level"], lang)] for a in assets])  # fmt: skip
    seen: set = set()
    for a in assets:
        blocks += [c.heading(name(a["asset"]), 3, keep=True),
                   Note(text=_say(ctx, "asset_suits", asset=name(a["asset"]),
                                  level=c.label("level", a["level"], lang)))]  # fmt: skip
        blocks += c.reasons(ctx, a["reasons"], c.limit(ctx, "stream_reasons"), seen)
    if not c.result(ctx)["provisional"]:
        for purpose in ("property_purchase", "investment"):
            blocks += c.windows(ctx, chapter["windows"][purpose], c.label("subject", purpose, lang))
    for w in chapter["windows"]["consolidation"][: c.limit(ctx, "windows")]:
        values = {"start": c.day(w["start"], ctx), "end": c.day(w["end"], ctx)}
        if w["kind"] == "period":
            values["period"] = phrases.period_text(w, lang)
        blocks.append(Note(text=_say(ctx, f"consolidation_{w['kind']}", **values)))
    blocks += [*c.actions(ctx, chapter["actions"]), *c.factor_cards(ctx, chapter["factors"])]
    return c.section(ctx, "wealth", blocks)
