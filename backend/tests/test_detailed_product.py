# ruff: noqa: F811 - fixtures imported from the other test files are parameter names here
"""PROMPT 14: buying, writing and reading the detailed patrika, and the checks before it is delivered."""

import importlib.util
import sys
from datetime import timedelta
from types import SimpleNamespace

import pytest

from backend.app import db
from backend.app.detailed import builder, validator
from backend.app.detailed.contract import SECTION_IDS, Note, Section
from backend.app.money import models as m
from backend.app.money import reports
from backend.tests.test_money import (  # noqa: F401 - fixtures
    admin,
    captured,
    client,
    key,
    order,
    profile,
    sign_in,
    user,
)

API = "/api/v1"


@pytest.fixture
def stubbed(monkeypatch):
    """Sections that are not written yet are stood in for by a note; written ones are used as they are."""
    real = builder.build_section

    def build(section_id, ctx):
        if importlib.util.find_spec(f"backend.app.detailed.sections.{section_id}"):
            return real(section_id, ctx)
        return Section(id=section_id, title=section_id, intro=["-"], blocks=[Note(text="-")])

    monkeypatch.setattr(builder, "build_section", build)


def price(client, admin):
    body = {"kind": "report", "id": "detailed", "price_paise": 19900}  # a test price only: none is configured
    assert client.put(f"{API}/admin/billing/prices", json=body, headers=admin).status_code == 200


def work():
    with db.session() as s:
        while reports.run_one(s, db.now() + timedelta(minutes=1)):
            pass


def bought(client, user, **options):
    made = order(client, user, profile(client, user), report="detailed", **options)
    captured(client, made["payment"])
    work()
    return client.get(f"{API}/reports/orders/{made['order']['id']}", headers=user).json()


def test_listed_but_not_on_sale_without_a_price(client, user):
    items = {i["id"]: i for i in client.get(f"{API}/reports/catalogue").json()["items"]}
    assert items["detailed"]["price_paise"] is None and not items["detailed"]["on_sale"]
    assert items["detailed"]["max_questions"] == 0
    order(client, user, profile(client, user), report="detailed", expect=409)


def test_written_from_rules_and_served_as_data_and_pdf(client, admin, user, stubbed, monkeypatch):
    price(client, admin)
    made = bought(client, user, chart_style="south", kp=False, lang="mr")
    assert made["status"] == "ready"
    url = f"{API}/reports/orders/{made['id']}"
    document = client.get(f"{url}/document", headers=user).json()
    assert document["kind"] == "detailed" and document["chart_style"] == "south"
    assert document["modules"] == {"kp": False, "lalkitab": True}
    ids = [s["id"] for s in document["sections"]]
    assert "kp" not in ids and set(SECTION_IDS) - set(ids) <= {"kp", "lalkitab"}
    other = sign_in(client, monkeypatch, "other@example.com")
    assert client.get(f"{url}/document", headers=other).status_code == 404

    monkeypatch.setitem(sys.modules, "backend.app.detailed.render",
                        SimpleNamespace(render_pdf=lambda d: b"%PDF-" + d["kind"].encode()))  # fmt: skip
    reply = client.get(f"{url}/pdf", headers=user)
    assert reply.status_code == 200 and reply.content == b"%PDF-detailed"


def test_pdf_waits_for_its_template(client, admin, user, stubbed, monkeypatch):
    price(client, admin)
    made = bought(client, user)
    monkeypatch.setitem(sys.modules, "backend.app.detailed.render", None)  # an import of it fails
    assert client.get(f"{API}/reports/orders/{made['id']}/pdf", headers=user).status_code == 503


def test_admin_flags_switch_the_separate_systems_off(client, admin, user, stubbed):
    price(client, admin)
    with db.session() as s:
        for name in ("detailed_kp", "detailed_lalkitab"):
            s.add(db.FeatureFlag(name=name, enabled=False))
        s.commit()
    made = bought(client, user)
    document = client.get(f"{API}/reports/orders/{made['id']}/document", headers=user).json()
    assert document["modules"] == {"kp": False, "lalkitab": False}


def test_an_order_is_idempotent(client, admin, user):
    price(client, admin)
    pid, headers = profile(client, user), key()
    first = order(client, user, pid, report="detailed", headers=headers)
    again = order(client, user, pid, report="detailed", headers=headers)
    assert first["order"]["id"] == again["order"]["id"]


def test_a_report_that_fails_the_checks_is_never_delivered(client, admin, user, stubbed, monkeypatch):
    price(client, admin)
    monkeypatch.setattr(reports, "validate_detailed", lambda *a, **k: ["charts: empty table"])
    made = bought(client, user)
    assert made["status"] == "queued"
    with db.session() as s:
        assert s.get(m.ReportOrder, made["id"]).document_enc is None
    assert client.get(f"{API}/reports/orders/{made['id']}/document", headers=user).status_code == 409


def test_the_builder_fails_on_a_missing_section(monkeypatch):
    ctx = builder.Ctx(chart=None, birth=None, name="x", lang="en", as_of=db.now().date())
    nothing = lambda section_id, ctx: None  # noqa: E731
    monkeypatch.setattr(builder, "build_section", nothing)
    with pytest.raises(builder.MissingSection):
        builder.build(ctx)
    assert builder.build(ctx, only=("lalkitab",)).sections == []
    assert builder.build(ctx, allow_missing=True).sections == []


def document(blocks=None, **changes):
    sections = [{"id": i, "title": i, "intro": ["-"], "system": None, "blocks": [{"type": "note", "text": "-"}]}
                for i in SECTION_IDS]  # fmt: skip
    sections[1]["blocks"] = blocks or sections[1]["blocks"]
    return {"lang": "en", "modules": {"kp": True, "lalkitab": True}, "sections": sections, **changes}


def check(value, resolves=lambda i: i == "known"):
    return validator.validate(value, resolves=resolves)


def test_validator():
    assert check(document()) == []
    without = document()
    without["sections"] = [s for s in without["sections"] if s["id"] not in ("lalkitab", "houses")]
    assert check(without) == ["missing section: houses"]
    empty = [{"type": "table", "head": ["a"], "rows": []}, {"type": "kv", "rows": []}]
    assert check(document(empty)) == ["basic: empty table", "basic: empty kv"]
    rule = {"type": "rule", "rule_ids": ["known"], "text": "A Cancer lagna."}
    claim = {"type": "claim", "for": [rule], "against": [{**rule, "rule_ids": ["made.up"]}]}
    assert check(document([claim])) == ["basic: unknown rule id made.up"]
    assert check(document([{"type": "collapse", "blocks": [{"type": "note", "text": "a risk of cancer"}]}])) == [
        "basic: banned wording: cancer"
    ]


def test_varga_and_library_ids_resolve():
    resolves = validator.resolver()
    assert resolves("bphs.varga.D9") and resolves("jm.karakamsha_sign.1")


def test_other_reports_are_not_served_as_data(client, user):
    made = order(client, user, profile(client, user))
    captured(client, made["payment"])
    work()
    assert client.get(f"{API}/reports/orders/{made['order']['id']}/document", headers=user).status_code == 404


def test_kp_ruling_planets_are_of_the_moment_of_the_order(client, admin, user):
    price(client, admin)
    made = bought(client, user, lang="en")
    document = client.get(f"{API}/reports/orders/{made['id']}/document", headers=user).json()
    kp = next(s for s in document["sections"] if s["id"] == "kp")
    shown = next(v for b in kp["blocks"] if b["type"] == "kv" for k, v in b["rows"] if k == "Ruling planets for")
    with db.session() as s:
        ordered = s.get(m.ReportOrder, made["id"]).created_at
    local = ordered + timedelta(minutes=330)  # the dummy profile is born in India
    assert shown.endswith(f"{local:%H:%M}")
