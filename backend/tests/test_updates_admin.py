# ruff: noqa: F811 - fixtures imported from test_money are parameter names here
"""S7: the dashboard, the template review, the send history and the kill switches."""

from datetime import timedelta

import pytest

from backend.app import db
from backend.app.money import models as m
from backend.app.money.billing import AuditLog
from backend.tests.test_money import admin, client, sign_in, uid, user  # noqa: F401 - fixtures
from backend.updates import compose, contract
from backend.updates import models as um

API = "/api/v1/admin/updates"


def ok(reply, status=200):
    assert reply.status_code == status, reply.text
    return reply.json()


@pytest.fixture
def texts(monkeypatch):
    found = [{"id": "ad_change", "lang": "en", "body": "A sub-period begins.", "hash": ""}]
    found[0]["hash"] = contract.text_hash(found[0]["body"])
    monkeypatch.setattr(compose, "templates", lambda: found)
    return found


def audited(action):
    with db.session() as s:
        return s.query(AuditLog).filter(AuditLog.action == action).count()


def test_only_staff_with_the_permission(client, user, admin):
    for path in ("dashboard", "templates", "channels", "users/x/sends"):
        assert client.get(f"{API}/{path}", headers=user).status_code == 403, path


def test_a_template_is_approved_only_for_the_text_that_was_read(client, admin, texts):
    item = ok(client.get(f"{API}/templates?status=review_pending", headers=admin))["items"][0]
    body = {"template_id": "ad_change", "lang": "en", "status": "approved", "hash": item["hash"]}
    texts[0].update(body="A changed text.", hash=contract.text_hash("A changed text."))
    assert client.post(f"{API}/templates/review", json=body, headers=admin).json()["detail"] == "templateChanged"
    ok(client.post(f"{API}/templates/review", json=body | {"hash": texts[0]["hash"]}, headers=admin))
    with db.session() as s:
        assert contract.approved(s, ["ad_change"], "en", {"ad_change": texts[0]["hash"]})
    assert ok(client.get(f"{API}/templates?status=review_pending", headers=admin))["items"] == []
    assert audited("template_review") == 1
    missing = body | {"template_id": "none"}
    assert client.post(f"{API}/templates/review", json=missing, headers=admin).status_code == 404


def test_kill_switches(client, admin):
    reply = ok(client.put(f"{API}/channels/app", json={"killed": True, "reason": "test stop"}, headers=admin))
    assert reply["killed"]
    with db.session() as s:
        assert not contract.channel_open(s, "app")
    ok(client.put(f"{API}/channels/whatsapp", json={"daily_limit": 100, "marketing_paused": True,
                                                    "reason": "quality low"}, headers=admin))  # fmt: skip
    found = {c["channel"]: c for c in ok(client.get(f"{API}/channels", headers=admin))["items"]}
    assert found["whatsapp"]["daily_limit"] == 100 and found["whatsapp"]["marketing_paused"]
    ok(client.put(f"{API}/channels/whatsapp", json={"daily_limit": None, "reason": "back to normal"}, headers=admin))
    found = {c["channel"]: c for c in ok(client.get(f"{API}/channels", headers=admin))["items"]}
    assert found["whatsapp"]["daily_limit"] == contract.config()["whatsapp"]["daily_unique_users"]
    assert audited("update_channel") == 3
    assert client.put(f"{API}/channels/sms", json={"reason": "no such"}, headers=admin).status_code == 404


def test_dashboard_and_send_history(client, user, admin):
    me = uid(client, user)
    with db.session() as s:
        s.add(m.Subscription(id="s1", user_id=me, plan_id="seva_yearly", path="gateway", status="active",
                             period_end=db.now() + timedelta(days=30)))  # fmt: skip
        s.add(m.Payment(id="p1", user_id=me, quote_id="q", provider="razorpay", product_type="subscription",
                        amount_paise=49900, status="partially_refunded", platform="web", path="gateway"))  # fmt: skip
        s.add(m.Refund(id="r1", user_id=me, payment_id="p1", amount_paise=9900, status="done"))
        for n in range(52):
            s.add(um.UpdateSend(user_id=me, channel="email", category="marketing", code="ad_change",
                                status="delivered" if n else "failed", params_enc="secret"))  # fmt: skip
        s.add(um.WhatsAppContact(phone_hash="h", user_id=me, stopped_at=db.now()))
        s.commit()
    d = ok(client.get(f"{API}/dashboard", headers=admin))
    assert d["subscribers"] == [{"plan_id": "seva_yearly", "subscribers": 1, "cancelling": 0}]
    email = next(r for r in d["sends"] if r["channel"] == "email")
    assert (email["delivered"], email["failed"]) == (51, 1)
    assert d["revenue"] == [{"path": "gateway", "collected_paise": 49900, "refunded_paise": 9900,
                             "est_fee_paise": 800, "est_net_paise": 39200}]  # fmt: skip
    assert d["opt_outs"]["whatsapp_stop"] == 1
    first = ok(client.get(f"{API}/users/{me}/sends", headers=admin))
    assert len(first["items"]) == 50 and "secret" not in str(first)
    rest = ok(client.get(f"{API}/users/{me}/sends?cursor={first['next_cursor']}", headers=admin))
    assert len(rest["items"]) == 2 and rest["next_cursor"] is None
    assert audited("send_history_read") == 2
