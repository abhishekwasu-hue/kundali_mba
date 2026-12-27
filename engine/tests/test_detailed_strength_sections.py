"""Change order 14: the relations, strength and ashtakavarga sections in three languages."""

from datetime import date, time

import pytest

from backend.app.detailed import builder
from backend.app.detailed.sections.relations import phrases
from backend.narrator.validator import contains, word_list
from engine.chart import compute_chart
from engine.models import BirthInput

SECTIONS = ("relations", "strength", "ashtakavarga")
BIRTHS = [("1990-08-15", "10:30", "exact"), ("1978-11-02", "22:15", "exact"), ("1995-01-26", "05:45", "unknown")]


def ctx(day, clock, accuracy, lang):
    birth = BirthInput(birth_date=date.fromisoformat(day), birth_time=time.fromisoformat(clock), latitude=18.5,
                       longitude=73.8, utc_offset_minutes=330, time_accuracy=accuracy)  # fmt: skip
    return builder.Ctx(chart=compute_chart(birth), birth=birth, name="Dummy", lang=lang, as_of=date(2026, 1, 1))


def strings(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for key, value in node.items():
            if key not in ("id", "rule_ids", "type", "chart", "tone", "mark", "polarity"):
                yield from strings(value)
    elif isinstance(node, list | tuple):
        for value in node:
            yield from strings(value)


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
@pytest.mark.parametrize("birth", BIRTHS)
def test_sections_build_with_clean_wording(birth, lang):
    document = builder.build(ctx(*birth, lang), only=SECTIONS)
    assert [s.id for s in document.sections] == list(SECTIONS)
    for section in document.sections:
        assert 2 <= len(section.intro) <= 3
        for block in section.blocks:
            if block.type == "table":
                assert block.rows and all(len(r) == len(block.head) for r in block.rows)
            if block.type == "rule":
                assert block.rule_ids and block.source and "{" not in block.text
        for text in strings(section.model_dump()):
            plain = "" if text == "Cancer" else text  # the sign, not the illness
            assert not [p for p in word_list("banned", lang) if contains(plain, p)], text
            if lang != "en":
                assert not any(c in "0123456789" for c in text), text


def test_every_phrase_has_three_languages():
    for name in SECTIONS:
        data = phrases(name)
        records = [*data["words"].values(), *(r["text"] for r in data.get("rules", []))]
        for record in records:
            assert set(record) == {"mr", "hi", "en"}
            for lang, text in record.items():
                assert not [p for p in word_list("banned", lang) if contains(text, p)], text
