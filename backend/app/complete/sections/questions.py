"""C3.5: the person's own questions, the direct answer first. An answer the module marks private carries the block
id "private": the copy made for sharing leaves those blocks out."""

from backend import i18n
from backend.app.detailed.contract import Note, Rule
from backend.audience import asked_about
from backend.narrator.sensitive import WITHHELD

from .. import common as c
from .. import questions as answers

# the houses read for each topic of a question
HOUSES = {"career": (10, 6, 2, 11), "travel": (12, 9, 3, 7), "business": (7, 10, 11, 3), "money": (2, 11, 5, 9),
          "trading": (7, 11, 2, 5), "marriage": (7, 2, 11), "children": (5, 9, 2), "home": (4, 11, 2),
          "education": (4, 5, 9), "spiritual": (9, 12, 5), "general": (10, 2, 11)}  # fmt: skip


def build(ctx):
    lang = ctx.lang
    inputs = ctx.settings.get("complete")
    asked = [q for q in (inputs.questions if inputs else []) if q.strip()]
    exempt = ctx.cache["asked_about"] = []  # for the last pass over the report (builder._questions)
    blocks: list = [] if asked else [Note(text=c.own("no_questions", lang))]
    for number, text in enumerate(asked, 1):
        found = answers.answer(ctx, text)
        exempt.append(None if found["topic"] == WITHHELD else asked_about(c.reader(ctx), found["topic"]))
        title = f"{c.common('label_question_number', lang)} {i18n.num(number, lang)}: {text}"
        part: list = [c.heading(title, 2), Note(text=found["direct"])]
        for r in found["reasons"]:
            if r["rule_ids"] and r["source"]:
                polarity = {"supporting": "good", "weakening": "care"}.get(r["polarity"], "mixed")
                part.append(Rule(text=r["text"], source=r["source"], rule_ids=r["rule_ids"], polarity=polarity))
            else:
                part.append(Note(text=r["text"], rule_ids=r["rule_ids"]))
        if houses := HOUSES.get(found["topic"]):
            signs = [(f"c{n}", ctx.chart.houses[n - 1].sign) for n in houses]
            if not ctx.chart.time_dependent:
                part += c.places(ctx, signs, c.own("detail_question_places", lang))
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
