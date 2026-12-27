"""C3.3: marriage and family from the native's chart. Nothing about relationships outside the marriage."""

from backend.app.detailed.contract import Note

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


def build(ctx):
    lang, chapter = ctx.lang, c.result(ctx)["chapters"]["family"]
    say = lambda key: phrases.say("family", key, lang)  # noqa: E731
    married = ctx.settings.get("complete") and ctx.settings["complete"].marital_status == "married"
    blocks = [*c.provisional(ctx), Note(text=say("spouse_judged_from_native_chart")),
              *(c.verdict_table(ctx, chapter["verdicts"]) if chapter["verdicts"] else []),
              c.heading(c.own("detail_reasons", lang), 3), *c.reasons(ctx, chapter["reasons"]),
              *_facts(ctx, chapter["data"])]  # fmt: skip
    if not c.result(ctx)["provisional"]:
        for purpose in PURPOSES:
            if purpose == "marriage" and married:
                blocks.append(Note(text=say("married_no_window")))
            else:
                blocks += c.windows(ctx, chapter["windows"][purpose], c.label("subject", purpose, lang))
    blocks += [*c.actions(ctx, chapter["actions"]), *c.factor_cards(ctx, chapter["factors"])]
    return c.section(ctx, "family", blocks)
