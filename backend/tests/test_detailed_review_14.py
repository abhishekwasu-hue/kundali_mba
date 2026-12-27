"""Checks added by the review of change order 14. Without a birth time nothing counted from the made-up noon lagna
is printed as if it were known."""

from datetime import date
from pathlib import Path

import pytest

from backend.app.detailed import builder
from backend.app.detailed.contract import dump
from backend.app.detailed.rules import say
from backend.narrator.partb_section import phrases as partb_phrases
from engine import compute_chart
from engine.models import BirthInput
from engine.partb.settings import load_settings


def _sections(accuracy: str, lang: str) -> dict[str, list[dict]]:
    birth = BirthInput(birth_date=date(1990, 8, 15), birth_time="10:30", latitude=18.52, longitude=73.86,
                       utc_offset_minutes=330, time_accuracy=accuracy)  # fmt: skip
    ctx = builder.Ctx(chart=compute_chart(birth), birth=birth, name="T", lang=lang, as_of=date(2026, 12, 24))
    document = dump(builder.build(ctx, only=("dashas", "jaimini", "varshaphal"), allow_missing=True))
    return {s["id"]: s["blocks"] for s in document["sections"]}


def _captions(blocks):
    return [b.get("caption") for b in blocks if b["type"] == "table"]


@pytest.mark.parametrize("lang", ("mr", "hi", "en"))
def test_unknown_birth_time_is_said_and_char_dasha_left_out(lang):
    found = _sections("unknown", lang)
    notes = {k: [b["text"] for b in v if b["type"] == "note"] for k, v in found.items()}
    assert say("dashas", "no_time", lang) == notes["dashas"][0]
    assert say("dashas", "char_no_time", lang) in notes["dashas"]
    assert say("dashas", "char", lang) not in _captions(found["dashas"])
    assert say("jaimini", "unsure", lang) == notes["jaimini"][0]
    assert say("varshaphal", "unknown_note", lang) in notes["varshaphal"]


def test_known_birth_time_keeps_the_char_dasha():
    found = _sections("exact", "en")
    assert say("dashas", "char", "en") in _captions(found["dashas"])
    assert say("dashas", "no_time", "en") not in [b.get("text") for b in found["dashas"]]


@pytest.mark.parametrize("lang", ("mr", "hi", "en"))
def test_every_yoga_row_names_its_source(lang):
    """Change order 14, D1.8: status, strength and source for every yoga, formed or not."""
    birth = BirthInput(birth_date=date(1990, 8, 15), birth_time="10:30", latitude=18.52, longitude=73.86,
                       utc_offset_minutes=330)  # fmt: skip
    ctx = builder.Ctx(chart=compute_chart(birth), birth=birth, name="T", lang=lang, as_of=date(2026, 12, 24))
    table = builder.build_section("yogas", ctx).blocks[0]
    assert table.head[-1] == say("yogas", "source", lang)
    for row in table.rows:
        assert row[-1].strip()
        if lang != "en":
            assert not any(c.isascii() and c.isalpha() for c in row[-1]), row[-1]


def test_the_kp_ayanamsa_is_a_setting_and_is_named_on_the_page():
    """Change order 14, D1.17: stored as a setting and shown."""
    birth = BirthInput(birth_date=date(1990, 8, 15), birth_time="10:30", latitude=18.52, longitude=73.86,
                       utc_offset_minutes=330)  # fmt: skip
    shown = {}
    for setting in (None, "lahiri"):
        ctx = builder.Ctx(chart=compute_chart(birth), birth=birth, name="T", lang="en", as_of=date(2026, 12, 24),
                          settings={"kp_ayanamsa": setting} if setting else {})  # fmt: skip
        section = builder.build_section("kp", ctx)
        shown[setting] = (section.blocks[0].rows[0][1], section.blocks[1].rows[0][1])
    assert shown[None][0].startswith("KP ") and shown["lahiri"][0].startswith("Lahiri ")
    assert shown[None][1] != shown["lahiri"][1]  # the first cusp moves with the ayanamsa


def test_manglik_lists_every_cancelling_rule_that_is_checked():
    """Change order 14, D1.8: "Manglik with all cancellation rules"."""
    birth = BirthInput(birth_date=date(1990, 8, 15), birth_time="10:30", latitude=18.52, longitude=73.86,
                       utc_offset_minutes=330)  # fmt: skip
    ctx = builder.Ctx(chart=compute_chart(birth), birth=birth, name="T", lang="en", as_of=date(2026, 12, 24))
    notes = " ".join(b.text for b in builder.build_section("yogas", ctx).blocks if b.type == "note")
    for rule in load_settings().manglik.cancellations:
        assert partb_phrases()["doshas"]["cancel"][rule]["en"] in notes


def test_a_caption_or_table_head_is_not_left_alone_at_the_foot_of_a_page():
    css = (Path(__file__).resolve().parents[1] / "report_templates" / "detailed.html").read_text(encoding="utf-8")
    assert "tbody tr:first-child { break-before: avoid; }" in css
    assert "color: var(--muted); break-after: avoid; }" in css
