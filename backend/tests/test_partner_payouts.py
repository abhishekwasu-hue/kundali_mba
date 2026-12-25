# ruff: noqa: F811 - pytest fixtures are imported from the money tests
"""Puja partners' earnings and payouts, and shipping. PostgreSQL when it answers."""

import json
import threading
from datetime import timedelta

import pytest
from fastapi import HTTPException
from sqlalchemy import func, select

from backend.app import config, db
from backend.app.consult import billing as consult_billing
from backend.app.money import core, reconcile
from backend.app.money import models as m
from backend.app.store import orders, payouts, shipping
from backend.app.store.models import PartnerEarning, PartnerPayout, PujaPartner, StoreItem, StoreOrder
from backend.tests.test_money import (  # noqa: F401  (fixtures)
    admin,
    alerts,
    books_agree,
    captured,
    client,
    count,
    key,
    needs_pg,
    refund,
    sign_in,
    store,
    user,
)  # fmt: skip
from backend.tests.test_store_m8 import act, add_item, add_slot, cart, get, on, state

BANK = {"account_name": "Shri Temple Trust", "account_number": "123456789012", "ifsc": "SBIN0001234"}
URL = "/api/v1/admin/partners"


@pytest.fixture(autouse=True)
def taxed(monkeypatch, tmp_path):
    """18% store tax, and no minimum payout."""
    import yaml

    from backend.app.consult.config import DEFAULT_FILE

    data = yaml.safe_load(DEFAULT_FILE.read_text(encoding="utf-8"))
    data["payout"]["min_paise"] = 0
    (tmp_path / "consult.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")
    monkeypatch.setenv("CONSULT_FILE", str(tmp_path / "consult.yaml"))
    monkeypatch.setenv("STORE_TAX_RATE_BPS", "1800")
    # one finance person does everything in these tests; the two-person rule has its own test
    monkeypatch.setenv("PARTNER_PAYOUT_SINGLE_PERSON", "true")


def env(monkeypatch, **values):
    for name, value in values.items():
        monkeypatch.setenv(name.upper(), str(value))
    config.get_settings.cache_clear()


def post(client, who, path, expect=200, headers=None, **body):
    reply = client.post(path, json=body, headers={**who, **(headers or key())})
    assert reply.status_code == expect, reply.text
    return reply.json()


def partner(client, admin, bank=True, **over):
    body = {"kind": "temple", "name": "Temple", "contact": "9876543210", **over}
    reply = client.post(URL, json=body, headers=admin)
    assert reply.status_code == 201, reply.text
    ident = reply.json()["id"]
    if bank:
        assert client.put(f"{URL}/{ident}/bank", json=BANK, headers=admin).status_code == 200
    return ident


def performed(client, admin, user, partner_id, price=10000, done=True):
    """A paid puja booking, marked done: (order id, payment intent)."""
    on("puja")
    item = add_item(client, admin, "puja", price=price, stock=0)
    assert client.put(f"/api/v1/admin/store/items/{item}/partner", json={"partner_id": partner_id},
                      headers=admin).status_code == 200  # fmt: skip
    made = cart(client, user, slot_id=add_slot(client, admin, item))
    captured(client, made["payment"])
    if done:
        act(client, admin, f"/admin/store/orders/{made['order']['id']}/done")
    return made["order"]["id"], made["payment"]


def earning(order_id) -> PartnerEarning:
    with db.session() as s:
        return s.scalar(select(PartnerEarning).where(PartnerEarning.order_id == order_id))


def booked(account) -> int:
    with db.session() as s:
        return s.scalar(select(func.coalesce(func.sum(m.LedgerEntry.amount_paise), 0))
                        .where(m.LedgerEntry.account_id == account))  # fmt: skip


def later(monkeypatch, days=30):
    at = db.now() + timedelta(days=days)
    monkeypatch.setattr(consult_billing, "clock", lambda: at)


def run(client, admin, expect=201, **kw):
    return post(client, admin, f"{URL}/payouts/run", expect, **kw)["payout_ids"]


WHY = {"reason": "checked with the bank"}


def pay(client, admin, ident, reference, expect=200, headers=None):
    return post(client, admin, f"{URL}/payouts/{ident}/release", expect, headers, reference=reference, **WHY)


def undo(client, admin, ident, expect=200, **over):
    return post(client, admin, f"{URL}/payouts/{ident}/reverse", expect, **{**WHY, **over})


def test_payout_from_done_to_reversal(client, admin, user, monkeypatch):
    env(monkeypatch, puja_commission_bps=1500)
    pid = partner(client, admin)
    order_id, _ = performed(client, admin, user, pid)
    e = earning(order_id)
    assert (e.gross_paise, e.commission_paise, e.net_paise) == (8475, 1271, 7204)  # before 18% tax
    assert booked("partner_payable") == 7204
    assert run(client, admin) == []  # still inside the window
    later(monkeypatch)
    settings = client.put("/api/v1/admin/consult/settings", headers=admin, json={"key": "payout", "value": {
        "every_days": 7, "min_paise": 1, "auto_release": False, "tds_bps": 100, "tcs_bps": 50}})  # fmt: skip
    assert settings.status_code == 200, settings.text
    once = key()
    first = run(client, admin, headers=once)
    assert run(client, admin, headers=once) == first and run(client, admin) == []
    (row,) = client.get(f"{URL}/payouts/list", headers=admin).json()["items"]
    assert (row["amount_paise"], row["tds_paise"], row["tcs_paise"], row["net_paise"]) == (7204, 72, 36, 7096)
    ident = row["id"]
    assert row["changed"] is False
    once = key()
    for headers in (once, once, key()):  # the same transfer booked once
        assert pay(client, admin, ident, "UTR0001", headers=headers)["status"] == "paid"
    pay(client, admin, ident, "UTR0002", 409)
    pay(client, admin, ident, "- - - -", 422)
    assert (booked("partner_payable"), booked("bank"), booked("tax_withheld")) == (0, 7096, 108)
    books_agree()
    undo(client, admin, ident, 422)  # a paid one needs the reference of the return
    undo(client, admin, ident, 422, return_reference="RET1", reason="x")
    for _ in range(2):
        assert undo(client, admin, ident, return_reference="ret 0001")["return_reference"] == "RET0001"
    assert (booked("partner_payable"), booked("bank"), booked("tax_withheld")) == (7204, 0, 0)
    with db.session() as s:
        audit = s.scalars(select(m.AuditLog).where(m.AuditLog.action == "partner_payout_reverse")
                          .order_by(m.AuditLog.id)).first()  # fmt: skip
        assert json.loads(audit.before) == "paid" and json.loads(audit.after)["reason"] == WHY["reason"]
    pay(client, admin, ident, "UTR0001", 409)
    pay(client, admin, "nothing", "UTR0001", 404)
    (again,) = run(client, admin)
    assert undo(client, admin, again)["status"] == "reversed"  # cancelled while pending
    books_agree()
    assert client.get(URL, headers=admin).json()["items"][0]["owed_paise"] == 7204


def test_refunds_take_the_share_back(client, admin, user, monkeypatch):
    env(monkeypatch, puja_commission_bps=1000)
    pid = partner(client, admin)
    order_id, intent = performed(client, admin, user, pid)
    net = earning(order_id).net_paise
    refund(client, admin, intent["payment_id"], 3333)
    assert earning(order_id).reversed_paise == (net * 3333 + 5000) // 10000
    later(monkeypatch)
    (first,) = run(client, admin)
    pay(client, admin, first, "UTR0009")
    refund(client, admin, intent["payment_id"], 6667)  # the rest, after it was paid out
    e = earning(order_id)
    assert (e.reversed_paise, payouts.outstanding(e)) == (net, -e.paid_paise)
    assert get(StoreOrder, order_id).status == "refunded" and booked("partner_payable") == -e.paid_paise
    assert run(client, admin) == []  # netted against what comes next
    books_agree()
    with db.session() as s:  # repeating it changes nothing
        payouts.sync(s, s.get(m.Payment, intent["payment_id"]))
        s.commit()
    assert earning(order_id).reversed_paise == net
    other, _ = performed(client, admin, user, pid, price=50000)
    later(monkeypatch)
    (made,) = run(client, admin)
    with db.session() as s:
        assert s.get(PartnerPayout, made).amount_paise == earning(other).net_paise - e.paid_paise
    books_agree()


def test_a_refund_that_did_not_happen_gives_it_back(client, admin, user, monkeypatch):
    env(monkeypatch, puja_commission_bps=0)
    order_id, intent = performed(client, admin, user, partner(client, admin))
    refund(client, admin, intent["payment_id"], 10000)
    e = earning(order_id)
    assert e.reversed_paise == e.net_paise
    with db.session() as s:
        row = s.scalar(select(m.Refund))
        from backend.tests.test_money import hook

        ref, amount, payment_id = row.provider_refund_id, row.amount_paise, row.payment_id
        gateway_payment = s.get(m.Payment, payment_id).provider_payment_id
    hook(client, "refund.failed", {"refund": {"id": ref, "payment_id": gateway_payment, "amount": amount}})
    assert earning(order_id).reversed_paise == 0 and get(StoreOrder, order_id).status == "done"
    books_agree()


def test_unset_commission_releases_nothing(client, admin, user, monkeypatch):
    env(monkeypatch, puja_commission_bps="")
    pid = partner(client, admin)
    order_id, intent = performed(client, admin, user, pid)
    refund(client, admin, intent["payment_id"], 5000)
    assert earning(order_id) is None and run(client, admin) == [] and booked("partner_payable") == 0
    set_ = client.put(f"{URL}/{pid}/commission", json={"commission_bps": 2000}, headers=admin)
    assert set_.json() == {"commission_bps": 2000}
    assert run(client, admin) == []  # accrued now; its window starts now
    e = earning(order_id)
    assert (e.net_paise, e.reversed_paise) == (6780, 3390)
    later(monkeypatch, 90)
    assert len(run(client, admin)) == 1
    books_agree()


def test_nothing_is_earned_without_a_partner_or_bank(client, admin, user, monkeypatch):
    env(monkeypatch, puja_commission_bps=1000)
    order_id, _ = performed(client, admin, user, "")
    assert earning(order_id) is None
    other, _ = performed(client, admin, user, partner(client, admin, bank=False))
    later(monkeypatch)
    assert earning(other) and run(client, admin) == []  # no bank details
    with db.session() as s:
        assert payouts.accrue(s, None, s.get(StoreOrder, other)) is None
        payment = s.scalar(select(m.Payment).where(m.Payment.target_id == other))
        assert payouts.accrue(s, payment, s.get(StoreOrder, other)) is None  # once
        s.add(PartnerEarning(id="x", order_id="y", partner_id="z", gross_paise=1, commission_paise=0,
                             net_paise=1, available_at=db.now()))  # fmt: skip
        s.flush()
        assert list(payouts.problems(s)) == [("partnerEarningsMismatch", "")]


def test_staff_rules(client, admin, user, monkeypatch):
    pid = partner(client, admin, bank=False)
    assert client.get(f"{URL}/{pid}/bank", headers=admin).status_code == 404
    for bad in ({"account_name": "x y"}, {**BANK, "ifsc": "bad"}):
        assert client.put(f"{URL}/{pid}/bank", json=bad, headers=admin).status_code == 422
    assert client.put(f"{URL}/{pid}/bank", json={"account_name": "Pandit", "upi": "a.b@upi"}, headers=admin).is_success
    assert client.get(f"{URL}/{pid}/bank", headers=admin).json()["upi"] == "a.b@upi"
    with db.session() as s:
        assert "upi" not in s.get(PujaPartner, pid).bank_enc  # encrypted
    body = {"kind": "pandit", "name": "Pandit", "active": False}
    assert client.put(f"{URL}/{pid}", json=body, headers=admin).status_code == 200
    assert client.put(f"{URL}/nothing", json=body, headers=admin).status_code == 404
    for path in (URL, f"{URL}/payouts/list", f"{URL}/{pid}/bank", f"{URL}/orders/unassigned"):
        assert client.get(path, headers=user).status_code == 403
    puja = add_item(client, admin, "puja", stock=0)
    goods = add_item(client, admin)
    for item, partner_id, status in ((puja, pid, 422), (puja, "nothing", 422), (goods, "", 404)):
        reply = client.put(f"/api/v1/admin/store/items/{item}/partner", json={"partner_id": partner_id}, headers=admin)
        assert reply.status_code == status
    assert get(StoreItem, puja).partner_id == ""


@needs_pg
def test_payouts_and_refunds_run_at_once(client, admin, user, monkeypatch):
    env(monkeypatch, puja_commission_bps=1000)
    order_id, intent = performed(client, admin, user, partner(client, admin))
    at = db.now() + timedelta(days=30)

    def together(*jobs):
        errors, barrier = [], threading.Barrier(len(jobs))

        def work(job):
            with db.session() as s:
                barrier.wait()
                try:
                    job(s)
                    s.commit()
                except HTTPException as error:
                    errors.append(error.detail)

        threads = [threading.Thread(target=work, args=(job,)) for job in jobs]
        for t in threads:
            t.start()
        for t in threads:
            t.join(30)
        return errors

    assert together(*[lambda s: payouts.create_payouts(s, at)] * 4) == []
    assert count(PartnerPayout) == 1
    with db.session() as s:
        ident = s.scalar(select(PartnerPayout.id))
    assert len(together(*[lambda s, i=i: payouts.release(s, ident, f"UTR000{i}") for i in range(4)])) == 3
    assert booked("partner_payable") == 0

    def resync(s):
        payouts.sync(s, core.locked_payment(s, m.Payment.id == intent["payment_id"]))

    refund(client, admin, intent["payment_id"], 10000)
    assert together(resync, resync, lambda s: payouts.reverse(s, ident, "RET001"),
                    lambda s: payouts.reverse(s, ident, "RET001")) == []
    assert booked("partner_payable") == 0 and earning(order_id).paid_paise == 0
    books_agree()
    with db.session() as s:
        assert not list(reconcile._problems(s, db.now()))


# -- shipping -------------------------------------------------------------------------------------------------


def parcel(client, admin, user):
    on("store")
    item = add_item(client, admin)
    made = cart(client, user, lines=[{"item_id": item, "qty": 1}])
    captured(client, made["payment"])
    return made["order"]["id"]


def send(client, order_id, status, event="e1", expect=200, signature=None, **more):
    body = json.dumps({"event_id": event, "order_id": order_id, "status": status, **more}).encode()
    signature = shipping.Fake().sign(body) if signature is None else signature
    reply = client.post("/api/v1/webhooks/shipping", content=body, headers={"x-shipping-signature": signature})
    assert reply.status_code == expect, reply.text
    return reply.json()


def test_fee_is_part_of_the_total(client, admin, user, monkeypatch):
    on("store")
    item = add_item(client, admin)
    lines = [{"item_id": item, "qty": 1}]
    assert cart(client, user, lines=lines)["quote"]["total_paise"] == 10000  # default: no fee
    env(monkeypatch, shipping_fee_paise=500, shipping_free_above_paise=20000)
    made = cart(client, user, lines=lines)
    assert (made["quote"]["total_paise"], made["order"]["shipping_paise"]) == (10500, 500)
    assert cart(client, user, lines=[{"item_id": item, "qty": 2}])["order"]["shipping_paise"] == 0


def test_webhook_moves_a_parcel_once(client, admin, user, monkeypatch):
    order_id = parcel(client, admin, user)
    reply = client.post("/api/v1/webhooks/shipping", content=b"{}")
    assert reply.status_code == 503  # manual: no courier
    env(monkeypatch, shipping_provider="fake")
    send(client, order_id, "shipped", expect=503, signature="x")  # no secret
    env(monkeypatch, shipping_webhook_secret="s3cret")
    send(client, order_id, "shipped", expect=400, signature="wrong")
    send(client, "", "shipped", expect=400)
    send(client, order_id, 5, expect=400)
    client_reply = client.post("/api/v1/webhooks/shipping", content=b"x" * 33_000)
    assert client_reply.status_code == 413
    assert send(client, order_id, "shipped", tracking="AB1") == {"ok": True, "duplicate": False}
    assert send(client, order_id, "shipped", tracking="AB1")["duplicate"]
    send(client, order_id, "lost", "e2")
    send(client, "nothing", "shipped", "e3")
    assert state(client, user, order_id)["status"] == "shipped"
    send(client, order_id, "delivered", "e4")
    send(client, order_id, "shipped", "e5")  # late: never backwards
    assert (state(client, user, order_id)["status"], get(StoreOrder, order_id).tracking) == ("delivered", "AB1")
    assert get(StoreOrder, order_id).delivered_at


def test_delivery_alone_and_refunding_parcels(client, admin, user, monkeypatch):
    env(monkeypatch, shipping_provider="fake", shipping_webhook_secret="s3cret")
    order_id = parcel(client, admin, user)
    send(client, order_id, "delivered")
    assert state(client, user, order_id)["status"] == "delivered"
    other = parcel(client, admin, user)
    with monkeypatch.context() as patch:
        patch.setattr(orders, "refund_blocks", lambda db, payment: True)
        send(client, other, "shipped", "e9")
    assert state(client, user, other)["status"] == "paid" and "shippedWhileRefunding" in alerts()


def test_providers(client, admin, user, monkeypatch):
    env(monkeypatch, shipping_provider="fake")
    order_id = parcel(client, admin, user)
    act(client, admin, f"/admin/store/orders/{order_id}/ship")
    assert get(StoreOrder, order_id).tracking.startswith("FAKE-")
    env(monkeypatch, shipping_provider="acme")
    other = parcel(client, admin, user)
    act(client, admin, f"/admin/store/orders/{other}/ship", expect=503)


def test_manual_is_what_staff_type_and_fake_is_never_in_production(client, admin, user, monkeypatch):
    order_id = parcel(client, admin, user)
    act(client, admin, f"/admin/store/orders/{order_id}/ship", tracking="AWB 77")
    assert get(StoreOrder, order_id).tracking == "AWB 77"
    env(monkeypatch, shipping_provider="fake")
    monkeypatch.setattr(config.Settings, "production", property(lambda self: True))
    with pytest.raises(shipping.NotConfigured):
        shipping.get_shipping()


def test_a_refund_after_the_run_stops_the_release(client, admin, user, monkeypatch):
    env(monkeypatch, puja_commission_bps=1000)
    pid = partner(client, admin)
    order_id, intent = performed(client, admin, user, pid)
    later(monkeypatch)
    (made,) = run(client, admin)
    refund(client, admin, intent["payment_id"], 2000)
    assert client.get(f"{URL}/payouts/list", headers=admin).json()["items"][0]["changed"]
    assert pay(client, admin, made, "UTR0001", 409)["detail"] == "payoutChanged"
    assert booked("bank") == 0
    undo(client, admin, made)
    (again,) = run(client, admin)  # for what is still owed
    with db.session() as s:
        e = earning(order_id)
        assert s.get(PartnerPayout, again).amount_paise == e.net_paise - e.reversed_paise
    pay(client, admin, again, "UTR0001")
    books_agree()


def test_a_refund_under_way_holds_the_earning_back(client, admin, user, monkeypatch):
    env(monkeypatch, puja_commission_bps=1000)
    pid = partner(client, admin)
    _, intent = performed(client, admin, user, pid)
    later(monkeypatch)
    (made,) = run(client, admin)
    with db.session() as s:  # reserved, the gateway has not answered
        payment = s.get(m.Payment, intent["payment_id"])
        s.add(m.Refund(id="r1", user_id=payment.user_id, payment_id=payment.id, amount_paise=100, status="pending",
                       ))  # fmt: skip
        s.commit()
    pay(client, admin, made, "UTR0001", 409)
    undo(client, admin, made)
    assert run(client, admin) == []


def test_a_bank_reference_pays_once(client, admin, user, monkeypatch):
    env(monkeypatch, puja_commission_bps=1000)
    for _ in range(2):
        performed(client, admin, user, partner(client, admin))
    later(monkeypatch)
    first, second = run(client, admin)
    pay(client, admin, first, "UTR 00-17")
    assert pay(client, admin, second, "utr0017", 409)["detail"] == "duplicateReference"
    assert count(PartnerPayout, PartnerPayout.status == "paid") == 1
    books_agree()
    undo(client, admin, first, return_reference="RET0001")
    pay(client, admin, second, "utr0017")  # free again once nothing paid holds it


def test_finance_keeps_bank_details_without_the_store(client, admin, user, monkeypatch):
    pid = partner(client, admin, bank=False)
    someone = sign_in(client, monkeypatch, "money@example.com")
    ident = client.get("/api/v1/me", headers=someone).json()["id"]
    grant = {"role": "finance", "grant": True, "reason": "payouts"}
    assert client.put(f"/api/v1/admin/users/{ident}/roles", json=grant, headers=admin).status_code == 200
    someone = sign_in(client, monkeypatch, "money@example.com")  # a new role ends the old session
    reply = client.get(URL, headers=someone)
    assert reply.status_code == 200, reply.text
    (row,) = reply.json()["items"]
    assert (row["name"], row["has_bank"], row["contact"]) == ("Temple", False, "")
    assert client.put(f"{URL}/{pid}/bank", json=BANK, headers=someone).status_code == 200
    assert client.get(f"{URL}/{pid}/bank", headers=someone).json()["ifsc"] == BANK["ifsc"]
    assert client.get(f"{URL}/orders/unassigned", headers=someone).status_code == 403


def test_a_puja_done_without_a_partner_can_be_given_one(client, admin, user, monkeypatch):
    env(monkeypatch, puja_commission_bps=1000)
    order_id, _ = performed(client, admin, user, "")
    waiting, _ = performed(client, admin, user, "", done=False)
    listed = client.get(f"{URL}/orders/unassigned", headers=admin).json()["items"]
    assert [r["id"] for r in listed] == [order_id]
    pid, idle = partner(client, admin), partner(client, admin, active=False)
    path = f"{URL}/orders/{order_id}/assign"
    post(client, admin, path, 422, partner_id=idle, **WHY)
    post(client, admin, path, 422, partner_id="nothing", **WHY)
    post(client, admin, f"{URL}/orders/{waiting}/assign", 409, partner_id=pid, **WHY)
    post(client, admin, f"{URL}/orders/nothing/assign", 404, partner_id=pid, **WHY)
    once = key()
    for _ in range(2):
        post(client, admin, path, headers=once, partner_id=pid, **WHY)
    post(client, admin, path, 409, partner_id=pid, **WHY)
    assert earning(order_id).partner_id == pid and count(m.AuditLog, m.AuditLog.action == "puja_assign_done") == 1
    books_agree()


def test_whoever_changed_the_bank_details_does_not_mark_the_payout_paid(client, admin, user, monkeypatch):  # MON-14
    env(monkeypatch, partner_payout_single_person="false", puja_commission_bps=1500)
    pid = partner(client, admin)
    performed(client, admin, user, pid)
    later(monkeypatch)
    (payout,) = run(client, admin)
    assert pay(client, admin, payout, "UTR0001", expect=409)["detail"] == "secondPersonNeeded"
    someone = sign_in(client, monkeypatch, "money@example.com")
    ident = client.get("/api/v1/me", headers=someone).json()["id"]
    grant = {"role": "finance", "grant": True, "reason": "payouts"}
    assert client.put(f"/api/v1/admin/users/{ident}/roles", json=grant, headers=admin).status_code == 200
    someone = sign_in(client, monkeypatch, "money@example.com")  # a new role ends the old session
    pay(client, someone, payout, "UTR0001")
