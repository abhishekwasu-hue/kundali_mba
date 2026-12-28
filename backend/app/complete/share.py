"""The complete patrika as handed to others (PROMPT 17 B2: health and relationship details are never shown to family).

The health and family (marriage, children, home) chapters go whole, with their rows in the at-a-glance table and the
timeline and the table of past life events. Private blocks (answers about marriage, children, health and
outside the marriage) are dropped by the caller. Other chapters read every house and may still mention these matters
(docs/OPEN_QUESTIONS.md B1052)."""

from . import common as c

CHAPTERS = ("health", "family")
GLANCE = ("marriage", "children", "health")
TIMELINE = ("marriage", "children", "home_move")
QUESTION_TOPICS = ("health", "marriage", "children")  # answers about these are printed as private blocks


def _without_rows(block: dict, column: int, names: set[str]) -> list[dict]:
    if block.get("type") != "table":
        return [block]
    rows = [r for r in block["rows"] if r[column] not in names]
    # `marked` holds row numbers, which move when a row goes; neither table marks any
    return [block | {"rows": rows, "marked": []}] if rows else []


def shareable(document: dict) -> dict:
    lang = document.get("lang", "mr")
    glance = {c.label("verdict", n, lang) for n in GLANCE}
    timeline = {c.label("subject", n, lang) for n in TIMELINE}
    events = c.own("detail_events", lang)
    sections = []
    for section in document["sections"]:
        blocks = section["blocks"]
        if section["id"] in CHAPTERS:
            continue
        if section["id"] == "glance":
            blocks = [out for b in blocks for out in _without_rows(b, 0, glance)]
        elif section["id"] == "timeline":
            # the past events table and what was learnt from it come last
            end = next((n for n, b in enumerate(blocks)
                        if b.get("type") == "heading" and b.get("text") == events), len(blocks))  # fmt: skip
            blocks = [out for b in blocks[:end] for out in _without_rows(b, 2, timeline)]
        sections.append(section | {"blocks": blocks})
    return document | {"sections": sections}
