"""C2.21: daily routine, yoga and breathing. No medical claims: the chart is read only for habits to tend."""

from backend import i18n
from backend.app.detailed import cards, rules
from backend.app.detailed.contract import Note
from engine.karma.factors import Facts

from .. import common as c
from .. import phrases

ROUTINE = ("sleep", "meals", "movement", "breath", "quiet")


def build(ctx):
    lang = ctx.lang
    say = lambda key: phrases.say("health", key, lang)  # noqa: E731
    blocks = [Note(text=say("not_medical")), c.heading(c.own("detail_actions", lang), 3),
              *(Note(text=say(f"routine_{k}")) for k in ROUTINE),
              Note(text=rules.say("remedies", "routine", lang))]  # fmt: skip
    blocks += c.actions(ctx, [{"id": f"health.{k}", "params": {}} for k in ("routine", "breath", "doctor")])
    facts = Facts(ctx.chart, ctx.as_of)
    weak = [f for p in ("moon", "sun", "mercury", "saturn") for f in facts.weaknesses(p)]
    blocks += c.factor_cards(ctx, weak)
    level = cards.capacity_of(ctx)["resilience"]["level"]
    word = i18n.t(f"karmaResilience{level.title()}", lang)
    blocks.append(Note(text=rules.say("karma", "resilience", lang, level=word)))
    return c.section(ctx, "health", blocks)
