"""C3.5: the person's own questions, the direct answer first. An answer the module marks private carries the block
id "private": shared and family views drop those blocks."""

from backend import i18n
from backend.app.detailed.contract import Note, Rule

from .. import common as c
from .. import questions as answers


def build(ctx):
    lang = ctx.lang
    inputs = ctx.settings.get("complete")
    asked = [q for q in (inputs.questions if inputs else []) if q.strip()]
    blocks: list = [] if asked else [Note(text=c.own("no_questions", lang))]
    for number, text in enumerate(asked, 1):
        found = answers.answer(ctx, text)
        title = f"{c.common('label_section_questions', lang)} {i18n.num(number, lang)}: {text}"
        part: list = [c.heading(title, 2), Note(text=found["direct"])]
        for r in found["reasons"]:
            if r["rule_ids"] and r["source"]:
                polarity = {"supporting": "good", "weakening": "care"}.get(r["polarity"], "mixed")
                part.append(Rule(text=r["text"], source=r["source"], rule_ids=r["rule_ids"], polarity=polarity))
            else:
                part.append(Note(text=r["text"], rule_ids=r["rule_ids"]))
        part += [Note(text=w["text"]) for w in found["windows"]]
        part += [Note(text=t) for t in found["actions"]]
        part += c.factor_cards(ctx, found["factors"])
        if found["limit_note"]:
            part.append(Note(text=found["limit_note"]))
        if found["private"]:
            for block in part:
                block.id = "private"
        blocks += part
    return c.section(ctx, "questions", blocks)
