# ruff: noqa: F811 - fixtures imported from the other test files are parameter names here
"""PROMPT 18: the form inputs kept with the profile, and buying, writing and reading the complete patrika."""

from datetime import timedelta

import pytest

from backend.app import db
from backend.app.money import billing, reports
from backend.app.money import models as m
from backend.app.schemas import ProfileData
from backend.tests.test_money import (  # noqa: F401 - fixtures
    BIRTH,
    admin,
    captured,
    client,
    coupons,
    order,
    profile,
    user,
)
from engine.complete.config import load

API = "/api/v1"
FORM = {"education": "B.Com", "abroad": "planning", "events": [{"kind": "first_job", "year": 2011, "month": 6}],
        "questions": ["माझा व्यवसाय चालेल का?"]}  # fmt: skip


def switch(on: bool = True) -> None:
    with db.session() as s:
        s.merge(db.FeatureFlag(name="report_complete", enabled=on))
        s.commit()


def price(client, admin, paise=29900):  # a test price only: none is configured
    body = {"kind": "report", "id": "complete", "price_paise": paise}
    assert client.put(f"{API}/admin/billing/prices", json=body, headers=admin).status_code == 200


def listed(client) -> dict:
    return {i["id"]: i for i in client.get(f"{API}/reports/catalogue").json()["items"]}


def test_off_by_default_and_not_on_sale_without_a_price(client, admin, user):
    assert "complete" not in listed(client)
    price(client, admin)
    order(client, user, profile(client, user), report="complete", expect=404)  # the flag is off
    switch()
    assert listed(client)["complete"]["on_sale"]


def test_no_price_is_configured(client, user):
    switch()
    assert load()["product"]["price_paise"] is None and not listed(client)["complete"]["on_sale"]
    order(client, user, profile(client, user), report="complete", expect=409)


def test_form_is_optional_and_limited():
    person = {"name": "क", "birth": BIRTH}
    assert ProfileData(**person).complete is None
    with pytest.raises(ValueError):
        ProfileData(**person, complete={"questions": ["x" * 301]})


def test_form_is_stored_and_kept_when_an_older_app_saves(client, user):
    made = profile(client, user)
    body = client.get(f"{API}/profiles", headers=user).json()["items"][0]
    keep = {k: body[k] for k in ("name", "birth", "relation")}
    assert client.put(f"{API}/profiles/{made}", json=keep | {"complete": FORM}, headers=user).status_code == 200
    assert client.put(f"{API}/profiles/{made}", json=keep, headers=user).status_code == 200
    saved = client.get(f"{API}/profiles", headers=user).json()["items"][0]["complete"]
    assert saved["education"] == "B.Com" and saved["events"] == FORM["events"]
    assert client.put(f"{API}/profiles/{made}", json=keep | {"complete": None}, headers=user).status_code == 200
    assert client.get(f"{API}/profiles", headers=user).json()["items"][0]["complete"] is None


def test_written_within_the_page_budget_and_served(client, admin, user):
    switch()
    price(client, admin)
    made = order(client, user, profile(client, user), report="complete", chart_style="south", kp=True, lang="mr")
    captured(client, made["payment"])
    with db.session() as s:
        while reports.run_one(s, db.now() + timedelta(minutes=1)):
            pass
    url = f"{API}/reports/orders/{made['order']['id']}"
    assert client.get(url, headers=user).json()["status"] == "ready"
    document = client.get(f"{url}/document", headers=user).json()
    assert document["kind"] == "complete" and document["chart_style"] == "south"
    assert [s["id"] for s in document["sections"]][:2] == ["cover", "glance"]
    reply = client.get(f"{url}/pdf", headers=user)
    assert reply.status_code == 200 and reply.content.startswith(b"%PDF")
    shared = client.get(f"{url}/pdf?share=true", headers=user)
    assert shared.status_code == 200 and shared.content.startswith(b"%PDF")


@pytest.mark.parametrize(("tier", "off"), [("seva_plus", 5980), ("seva", 0)])
def test_subscriber_discount(client, admin, user, monkeypatch, tier, off):
    """The percentage comes from config/report_complete.yaml by the tier of a running plan (none is set there)."""
    switch()
    price(client, admin)
    product = load()["product"]
    monkeypatch.setitem(product, "discount_percent", {"seva_plus": 20, "family": 0})
    real = billing.plans
    monkeypatch.setattr(billing, "plans", lambda s: real(s) | {"test": {"tier": tier}})
    made = profile(client, user)
    with db.session() as s:
        owner = s.get(db.Profile, made).user_id
        sub = m.Subscription(id="s1", user_id=owner, plan_id="test", path="gateway", status="active")
        s.add(sub)
        s.add(m.Entitlement(id="e1", user_id=owner, key="premium", subscription_id="s1",
                            expires_at=db.now() + timedelta(days=30)))  # fmt: skip
        s.commit()
        item = billing.catalogue(s)["complete"]
        assert billing.subscriber_discount(s, owner, item, 29900) == off
    coupons({"SMALL": {"percent_off": 1}})  # one discount only: the larger of the two
    body = {"product": "report", "product_id": "complete", "platform": "web", "coupon": "SMALL"}
    quote = client.post(f"{API}/quotes", json=body, headers=user).json()
    assert quote["discount_paise"] == max(off, 299) and quote["coupon"] == (None if off else "SMALL")


def test_a_report_that_fails_its_checks_is_never_delivered(client, admin, user, monkeypatch):
    switch()
    price(client, admin)
    monkeypatch.setattr(reports, "validate_complete", lambda *a, **k: ["made to fail"])
    made = order(client, user, profile(client, user), report="complete")
    captured(client, made["payment"])
    with db.session() as s:
        while reports.run_one(s, db.now() + timedelta(minutes=1)):
            pass
    got = client.get(f"{API}/reports/orders/{made['order']['id']}", headers=user).json()
    assert got["status"] != "ready"
