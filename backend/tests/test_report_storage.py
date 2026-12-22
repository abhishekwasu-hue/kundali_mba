"""The whole report content is stored per kundli, so its PDF can be rebuilt at any time without the LLM.

Renders real PDFs: needs the Playwright Chromium (CHROMIUM_PATH if it is not Playwright's own).
"""

from io import BytesIO

from pypdf import PdfReader
from sqlalchemy import select

from backend.app import db, service
from backend.app.security import decrypt
from backend.narrator.llm import Narration, Usage
from backend.narrator.schema import section_ids
from backend.narrator.template import TemplateNarrator
from backend.tests.test_api import BODY, client, guest, work  # noqa: F401  (client is a fixture)


class FakeClaude:
    """Writes like the Claude narrator (same return type and token counts), without a network call."""

    name = "anthropic"
    calls = 0

    def narrate(self, chart, transits, report, person, lang, fallback=None):
        FakeClaude.calls += 1
        analysis = TemplateNarrator().narrate(chart, report, person, lang)
        usage = [
            Usage("claude-opus-5-6", input_tokens=100, output_tokens=200, cache_write_tokens=50),
            Usage("claude-opus-5-6", input_tokens=10, output_tokens=20, cache_read_tokens=50),
            Usage("claude-sonnet-5-6", input_tokens=5, output_tokens=6),
        ]
        return Narration(analysis=analysis, usage=usage)


def pdf_text(response) -> str:
    assert response.status_code == 200 and response.content.startswith(b"%PDF")
    return "\n".join(page.extract_text() for page in PdfReader(BytesIO(response.content)).pages)


def test_report_content_is_stored_and_the_pdf_is_rebuilt_without_the_llm(client, monkeypatch):  # noqa: F811
    FakeClaude.calls = 0
    monkeypatch.setattr(service, "make_narrator", FakeClaude)
    me = guest(client)
    kundli_id = client.post("/api/v1/kundli", json=BODY, headers=me).json()["id"]
    assert work()

    with db.session() as s:
        row = s.scalars(select(db.Kundli).where(db.Kundli.id == kundli_id)).one()
        stored = decrypt(row.result_enc)
        costs = s.scalars(select(db.ReportCost).where(db.ReportCost.kundli_id == kundli_id)).all()
    assert stored["part1"]["planets"] and stored["part1"]["dashas"]
    findings = stored["findings"]
    assert findings["findings"] and len(findings["months"]) == 12 and findings["phases"] and findings["house_scores"]
    person = service.person_of(service.KundliRequest(**BODY))
    assert [x["id"] for x in stored["analysis"]["sections"]] == section_ids(person)
    models = {m["model"]: m for m in stored["narration"]["models"]}
    assert stored["narration"]["narrator"] == "anthropic"
    assert models["claude-opus-5-6"] == {
        "model": "claude-opus-5-6", "input_tokens": 160, "output_tokens": 220, "cached_tokens": 50,
        "cost_inr": models["claude-opus-5-6"]["cost_inr"],
    }  # fmt: skip
    assert models["claude-sonnet-5-6"]["output_tokens"] == 6 and len(costs) == 2

    def no_llm():
        raise AssertionError("the narrator was asked again")

    monkeypatch.setattr(service, "make_narrator", no_llm)
    with db.session() as s:  # a job that runs twice must not write (or pay for) the report again
        service.narrate(s, s.get(db.Kundli, kundli_id))
    first = pdf_text(client.get(f"/api/v1/kundli/{kundli_id}/pdf", headers=me))
    second = pdf_text(client.get(f"/api/v1/kundli/{kundli_id}/pdf", headers=me))
    assert first == second and FakeClaude.calls == 1
    assert len(first) > 3000
