"""PROMPT 18: the complete patrika's builder - order of the sections, page budget, reused sections and dates.
Every birth here is fictional."""

import io
import re
from datetime import date, time
from functools import cache

import pytest
from pypdf import PdfReader

from backend import i18n
from backend.app import service
from backend.app.complete import builder, validator
from backend.app.detailed import builder as detailed
from backend.app.detailed.contract import dump
from backend.app.detailed.render import render_pdf
from backend.app.schemas import ProfileData
from engine import compute_chart
from engine.complete.config import load

AS_OF = date(2026, 12, 27)
QUESTIONS = ["माझे करिअर कसे राहील?", "Is there an affair?"]


def make(lang: str, accuracy: str = "exact"):
    person = ProfileData(
        name="चाचणी", gender="female",
        birth={"birth_date": date(1985, 3, 14), "birth_time": time(7, 40), "time_accuracy": accuracy,
               "latitude": 18.52, "longitude": 73.86, "utc_offset_minutes": 330},
        complete={"events": [{"kind": "first_job", "year": 2008, "month": 7}], "questions": QUESTIONS},
    )  # fmt: skip
    ctx = detailed.Ctx(
        chart=compute_chart(service.birth_input(person.birth)),
        birth=person.birth,
        name=person.name,
        lang=lang,
        as_of=AS_OF,
        settings={"complete": person.complete, "gender": person.gender},
    )
    return ctx, builder.build(ctx)


@cache
def built(lang: str = "mr", accuracy: str = "exact"):
    ctx, document = make(lang, accuracy)
    return ctx, dump(document)


def section(document: dict, sid: str) -> dict:
    return next(s for s in document["sections"] if s["id"] == sid)


@pytest.mark.parametrize("lang", i18n.LANGS)
def test_within_the_page_budget_in_the_config_order(lang):
    ctx, document = built(lang)
    pages = len(PdfReader(io.BytesIO(render_pdf(document))).pages)
    assert pages <= load()["pages"]["max"], (pages, ctx.cache["fit"])
    assert len(ctx.cache["fit"]) <= builder.MAX_RENDERS
    ids = [s["id"] for s in document["sections"]]
    assert ids == [i for i in builder.section_ids() if i in ids]
    assert set(builder.section_ids()) - set(ids) <= {"lalkitab"}
    assert validator.validate(document, private=(ctx.name, *QUESTIONS)) == []


def test_full_dates_are_numeric_and_rows_are_dated():
    _, document = built()
    text = str(document["sections"])
    months = "|".join(i18n.name("months", n, "mr") for n in range(1, 13))
    assert not re.search(rf"[०-९]{{1,2}} ({months}) [०-९]{{4}}", text)
    timeline = section(document, "timeline")["blocks"]
    rows = next(b for b in timeline if b["type"] == "table")["rows"]
    assert rows and all(re.fullmatch(r"[०-९]{2}-[०-९]{2}-[०-९]{4}", r[0]) for r in rows)


def test_private_answers_stay_in_the_questions_section():
    _, document = built()
    private = [b for b in section(document, "questions")["blocks"] if b["id"] == "private"]
    assert private
    assert all(b["id"] != "private" for s in document["sections"] if s["id"] != "questions" for b in s["blocks"])
    assert not any(q in str(section(document, sid)) for sid in ("glance", "timeline") for q in QUESTIONS)


def test_reused_sections_are_shortened_without_changing_the_detailed_report():
    ctx, document = built()
    yogas = next(b for b in section(document, "yogas")["blocks"] if b["type"] == "table")
    assert sum(r[1] == "बनलेला नाही" or r[2] == "-" for r in yogas["rows"]) >= 1
    again = detailed.Ctx(chart=ctx.chart, birth=ctx.birth, name=ctx.name, lang="mr", as_of=AS_OF)
    full = dump(detailed.build(again))
    assert full["kind"] == "detailed"
    assert len(str(section(full, "dashas"))) > 3 * len(str(section(document, "dashas")))
    absent = next(b for b in section(full, "yogas")["blocks"] if b["type"] == "table")
    assert len(absent["rows"]) > len(yogas["rows"])


def test_unknown_birth_time_has_no_windows_and_is_not_padded():
    ctx, document = built("mr", "unknown")
    assert ctx.cache["fit"][0][0] == 0  # it starts at the usual list lengths, not at the longest
    assert ctx.cache["fit"][-1][1] <= load()["pages"]["max"]
    assert not any(b["type"] == "table" and b["caption"] == "बढतीचा काळ"
                   for b in section(document, "career")["blocks"])  # fmt: skip
