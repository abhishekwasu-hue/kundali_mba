# ruff: noqa: F811 - fixtures imported from the other test files are parameter names here
"""PROMPT 18 with PROMPT 16 and 17: the plan tiers, the copies others see, export and erasure, the switches."""

import io
import json
import zipfile
from datetime import timedelta
from pathlib import Path

import pytest
import yaml

from backend import i18n
from backend.app import db, privacy
from backend.app.complete import common, share
from backend.app.detailed.contract import dump
from backend.app.money import billing, reports
from backend.app.money import models as m
from backend.app.money.routes import without_private
from backend.tests import test_complete_render
from backend.tests.test_complete_product import FORM, price, switch
from backend.tests.test_complete_render import built, section
from backend.tests.test_consult import clock, ok, pair, start  # noqa: F401 - fixtures
from backend.tests.test_money import (  # noqa: F401 - fixtures
    admin,
    captured,
    client,
    order,
    profile,
    uid,
    user,
)
from engine.complete.config import load

API = "/api/v1"
SECRETS = {"spouse_profession": "qzx-व्यवसाय", "children_birth_years": [2013], "marital_status": "married",
           "questions": ["qzx माझे करिअर कसे राहील?"]}  # fmt: skip


def give_details(client, user, profile_id, details=SECRETS):
    saved = client.get(f"{API}/profiles", headers=user).json()["items"][0]
    body = {k: saved[k] for k in ("name", "birth", "relation")} | {"complete": details}
    assert client.put(f"{API}/profiles/{profile_id}", json=body, headers=user).status_code == 200


def test_the_switches_stay_off():
    features = yaml.safe_load((Path(__file__).resolve().parents[2] / "config/features.yaml").read_text("utf-8"))
    assert not any(features[f] for f in ("report_complete", "paid_reports", "subscriptions", "coupons"))
    product = load()["product"]
    assert product["price_paise"] is None and not any(product["discount_percent"].values())


@pytest.mark.parametrize(("plan", "off"), [
    ("seva_yearly", 0), ("seva_plus_monthly", 3000), ("seva_plus_yearly", 3000), ("family_yearly", 6000),
])  # fmt: skip
def test_the_discount_follows_the_tier_of_the_plan(client, admin, user, monkeypatch, plan, off):
    """The plans and tiers of config/billing.yaml (PROMPT 16); the percentages are set only for this test."""
    monkeypatch.setitem(load()["product"], "discount_percent", {"seva_plus": 10, "family": 20})
    switch()
    price(client, admin, 30000)
    owner = uid(client, user)
    with db.session() as s:
        s.add(m.Subscription(id="s1", user_id=owner, plan_id=plan, path="gateway", status="active"))
        s.add(m.Entitlement(id="e1", user_id=owner, key="premium", subscription_id="s1",
                            expires_at=db.now() + timedelta(days=30)))  # fmt: skip
        s.commit()
        item = billing.catalogue(s)["complete"]
        assert billing.subscriber_discount(s, owner, item, 30000) == off
        s.get(m.Entitlement, "e1").expires_at = db.now() - timedelta(days=1)  # a plan that has run out
        s.commit()
        assert billing.subscriber_discount(s, owner, item, 30000) == 0


@pytest.mark.parametrize("lang", i18n.LANGS)
def test_the_copy_to_share_holds_nothing_of_health_marriage_or_children(lang):
    _, document = built(lang)
    out = without_private(document)
    ids = [s["id"] for s in out["sections"]]
    assert "health" not in ids and "family" not in ids
    assert {"career", "income", "glance", "timeline", "questions"} <= set(ids)
    hidden = {common.label("verdict", n, lang) for n in share.GLANCE}
    table = next(b for b in section(out, "glance")["blocks"] if b["type"] == "table")
    assert table["rows"] and not hidden & {r[0] for r in table["rows"]}
    assert hidden & {r[0] for b in section(document, "glance")["blocks"] if b["type"] == "table" for r in b["rows"]}
    subjects = {common.label("subject", n, lang) for n in share.TIMELINE}
    for block in section(out, "timeline")["blocks"]:
        assert block.get("text") != common.own("detail_events", lang)
        assert not subjects & {r[2] for r in block.get("rows", [])}
    assert section(document, "family")  # the buyer's own copy is as it was


def test_answers_about_marriage_children_and_health_are_left_out_of_the_copy_to_share(monkeypatch):
    asked = ["माझे लग्न कधी होईल?", "When will I have a child?", "How is my health?", "माझे करिअर कसे राहील?"]
    monkeypatch.setattr(test_complete_render, "QUESTIONS", asked)
    document = dump(test_complete_render.make("mr")[1])
    assert all(q in str(section(document, "questions")) for q in asked)
    shared = str(section(without_private(document), "questions"))
    assert asked[3] in shared and not any(q in shared for q in asked[:3])


def test_the_family_board_shows_nothing_of_the_form(client, user):
    with db.session() as s:
        s.merge(db.FeatureFlag(name="family_board", enabled=True))
        s.commit()
    give_details(client, user, profile(client, user))
    reply = client.get(f"{API}/family/board", headers=user)
    assert reply.status_code == 200 and "profile_id" in reply.text
    for word in ("qzx", "2013", "married", '"complete"'):
        assert word not in reply.text


def test_an_astrologer_does_not_get_the_form(pair):
    client, user, astro, astro_id, *_ = pair
    mine = profile(client, user)
    give_details(client, user, mine)
    one = start(client, user, astro, astro_id, profile_id=mine, share_consent=True)
    shared = ok(client.get(f"{API}/sessions/{one}/workspace?lang=mr", headers=astro))
    assert shared["shared"]
    assert "qzx" not in json.dumps(shared, ensure_ascii=False) and "complete" not in shared


def test_a_bought_report_is_shared_exported_and_erased_with_the_account(client, admin, user, monkeypatch):
    switch()
    price(client, admin)
    mine = profile(client, user)
    give_details(client, user, mine, FORM | SECRETS)
    made = order(client, user, mine, report="complete", lang="mr")
    captured(client, made["payment"])
    url = f"{API}/reports/orders/{made['order']['id']}"
    with db.session() as s:
        while reports.run_one(s, db.now() + timedelta(minutes=1)):
            pass
    assert client.get(url, headers=user).json()["status"] == "ready"
    stranger = client.get(f"{url}/pdf?share=true")  # nobody but the buyer, not even the copy to share
    assert stranger.status_code == 401

    monkeypatch.setattr(privacy, "render_pdf", lambda *args: b"%PDF-test")
    owner = uid(client, user)
    with db.session() as s:
        data = json.loads(zipfile.ZipFile(io.BytesIO(privacy.build_zip(s, owner))).read("data.json"))
    assert data["profiles"][0]["data"]["complete"]["spouse_profession"] == SECRETS["spouse_profession"]
    bought = data["report_orders"][0]
    assert bought["data"]["profile"]["complete"]["children_birth_years"] == [2013]
    assert bought["document"]["kind"] == "complete"

    with db.session() as s:
        privacy.delete_account(s, s.get(db.User, owner))
    with db.session() as s:
        row = s.get(m.ReportOrder, made["order"]["id"])
        assert row.user_id != owner and row.data_enc is None and row.document_enc is None
        assert not s.query(db.Profile).filter_by(user_id=owner).count()
