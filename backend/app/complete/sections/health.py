"""C2.21: daily routine, yoga and breathing. No medical claims: the chart is read only for habits to tend."""

from backend import i18n
from backend.app.detailed import cards, rules
from backend.app.detailed.contract import Note
from engine.karma.factors import Facts

from .. import common as c
from .. import phrases

ROUTINE = ("sleep", "meals", "movement", "breath", "quiet")


def _plan(ctx) -> list:
    """A day, a week, postures and breathing, and the mind: general routine lines, no claim about any illness."""
    lang = ctx.lang
    say = lambda key: phrases.say("health", key, lang)  # noqa: E731
    title = c.own("detail_health_day", lang)
    rows = [[say(f"label_time_{k}"), say(f"day_{k}")] for k in ("morning", "day", "evening", "night")]
    out = [c.heading(title, 3, keep=True), *c.table(title, [c.own("col_time", lang), c.own("col_do", lang)], rows)]
    for name, count in (("week", 4), ("yoga", 4), ("mind", 3)):
        out.append(c.heading(c.own(f"detail_health_{name}", lang), 3, keep=True))
        out += [Note(text=say(f"{name}_{k}")) for k in range(1, count + 1)]
    return out


def build(ctx):
    lang = ctx.lang
    say = lambda key: phrases.say("health", key, lang)  # noqa: E731
    blocks = [Note(text=say("not_medical")), c.heading(c.own("detail_actions", lang), 3),
              *(Note(text=say(f"routine_{k}")) for k in ROUTINE),
              Note(text=rules.say("remedies", "routine", lang))]  # fmt: skip
    blocks += c.actions(ctx, [{"id": f"health.{k}", "params": {}} for k in ("routine", "breath", "doctor")])
    blocks += _plan(ctx)
    facts = Facts(ctx.chart, ctx.as_of)
    weak = [f for p in ("moon", "sun", "mercury", "saturn") for f in facts.weaknesses(p)]
    blocks += c.factor_cards(ctx, weak)
    level = cards.capacity_of(ctx)["resilience"]["level"]
    word = i18n.t(f"karmaResilience{level.title()}", lang)
    blocks.append(Note(text=rules.say("karma", "resilience", lang, level=word)))
    return c.section(ctx, "health", blocks)
