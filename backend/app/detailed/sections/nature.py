"""Section "nature" (change order 15, K3A and K4): the personality chapter of backend/karma/chapter.py (nature and
strengths, then resilience, track record and the experience curve). It comes before any verdict on an area of life."""

from backend import i18n

from .. import cards, rules
from ..contract import Factor, Heading, Note, Section


def chapter_blocks(ctx) -> list:
    """The one call into the chapter, as blocks of this report. Empty while the module is not there."""
    try:
        from backend.karma.chapter import chapter
    except ModuleNotFoundError as error:
        if error.name != "backend.karma.chapter":
            raise
        return []
    found = chapter(ctx.chart, ctx.lang, ctx.as_of, ctx.settings.get("track"), make_card=cards.make_card)
    blocks: list = []
    for part in found["sections"]:
        blocks.append(Heading(text=part["heading"], dense=1))
        for b in part["blocks"]:
            if b["type"] == "factor":
                if b["factor_id"] != cards.MISSING:
                    blocks.append(Factor(**b, dense=1))
                continue
            if b.get("title"):
                blocks.append(Heading(text=b["title"], level=3, dense=1))
            blocks.append(Note(text=b["text"], rule_ids=b["rule_ids"], dense=1))
    return blocks


def build(ctx) -> Section:
    lang = ctx.lang
    say = lambda key, **kw: rules.say("karma", key, lang, **kw)  # noqa: E731
    blocks = chapter_blocks(ctx)
    if not blocks:
        level = i18n.t(f"karmaResilience{cards.capacity_of(ctx)['resilience']['level'].title()}", lang)
        blocks = [Note(text=say("resilience", level=level))]
    return Section(
        id="nature", title=i18n.t("karmaNatureTitle", lang), intro=[say("nature_intro1"), say("nature_intro2")],
        blocks=blocks,
    )  # fmt: skip
