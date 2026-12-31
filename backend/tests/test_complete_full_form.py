"""An order whose form is filled to the last field is delivered: nothing a person can type or tick may make a finished
patrika fail its own checks. The person is fictional."""

import copy
import json
from datetime import date
from functools import cache
from pathlib import Path

import pytest

from backend.app import service
from backend.app.complete import builder, validator
from backend.app.detailed import builder as detailed
from backend.app.detailed.contract import dump
from backend.app.detailed.validator import validate as validate_detailed
from backend.app.detailed.validator import without_own
from backend.app.schemas import Karma, ProfileData
from backend.karma.chapter import chapter
from backend.narrator import sensitive
from engine import compute_chart
from engine.complete import CompleteInputs

AS_OF = date(2026, 12, 31)
FORM = json.loads((Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "complete_full_form.json")
                  .read_text(encoding="utf-8"))  # fmt: skip


def person() -> ProfileData:
    return ProfileData(**{k: v for k, v in FORM.items() if k != "about"})


@cache
def chart():
    return compute_chart(service.birth_input(person().birth))


def context(lang: str) -> detailed.Ctx:
    p = person()
    settings = {"complete": p.complete, "gender": p.gender, "track": p.karma.track_input()}
    return detailed.Ctx(chart=chart(), birth=p.birth, name=p.name, lang=lang, as_of=AS_OF, settings=settings)


def test_the_fixture_fills_every_field():
    """A field added to the form later must be added here."""
    karma, form = FORM["karma"], FORM["complete"]
    assert set(karma) == set(Karma.model_fields) and set(form) == set(CompleteInputs.model_fields)
    for name, model in (("track", Karma), ("family_business", CompleteInputs), ("compare", CompleteInputs)):
        inner = model.model_fields[name].annotation.__args__[0]
        given = karma if model is Karma else form
        assert set(given[name]) == set(inner.model_fields)
    assert all(v not in (None, "", []) for part in (karma, karma["track"], form) for v in part.values())


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
def test_a_full_form_makes_a_complete_patrika_that_passes(lang):
    ctx = context(lang)
    document = dump(builder.compose(ctx))
    p = person()
    own = (p.name, p.birth.place_name, *p.complete.own_words())
    assert validator.validate(document, private=own, computed=ctx.cache["complete"]) == []
    asked = next(s for s in document["sections"] if s["id"] == "questions")
    headings = [b["text"] for b in asked["blocks"] if b["type"] == "heading" and ": " in b["text"]]
    for text in p.complete.questions:  # a date in a question is printed as it was typed
        assert any(h.endswith(text) for h in headings), text
    texts = [b["text"] for b in asked["blocks"] if b["type"] == "note"]
    assert sensitive.answer("death", lang) in texts and sensitive.answer("child_sex", lang) in texts


def test_a_full_form_makes_a_detailed_patrika_that_passes():
    document = dump(detailed.build(context("mr")))
    assert validate_detailed(document, private=(person().name, person().birth.place_name)) == []


@pytest.mark.parametrize("lang", ["mr", "hi", "en"])
@pytest.mark.parametrize("years", [1, 15, 60])
def test_the_experience_curve_writes_full_dates(lang, years):
    """The complete patrika prints dates as DD-MM-YYYY: a full date can be rewritten so, a month and year cannot."""
    track = Karma(experience_years=years).track_input()
    found = chapter(chart(), lang, AS_OF, track)
    blocks = [{"type": "note", "text": b["text"]} for s in found["sections"] if s["id"] == "experience"
              for b in s["blocks"] if b["type"] != "factor"]  # fmt: skip
    note = [builder.Note(text=b["text"]) for b in blocks]
    document = builder.Document(kind="complete", name="-", lang=lang, as_of=AS_OF.isoformat(), modules={},
                                sections=[builder.Section(id="nature", title="-", intro=[], blocks=note)])  # fmt: skip
    assert validator._dates(dump(builder._numeric_dates(document))) == []


def test_the_persons_own_words_are_cut_out_whole():
    question = "Will a teacher get 5 lakh by March 2027?"
    assert without_own(f"Question 1: {question}", ("teacher", question)).strip() == "Question 1:"
    assert without_own("PR in the PRESS", ("PR",)) == "  in the PRESS"
    assert without_own("आपका काम: PR।", ("PR",)) == "आपका काम:  ।"  # a danda ends the word


def test_our_own_dates_are_still_checked():
    sections = [builder.Section(id="career", title="-", intro=[], blocks=[builder.Note(text="From March 2027 on.")])]
    document = dump(builder.Document(kind="complete", name="-", lang="en", as_of=AS_OF.isoformat(), modules={},
                                     sections=sections))  # fmt: skip
    assert validator._dates(document, ("June 2009",)) and not validator._dates(copy.deepcopy(document), ("March 2027",))
