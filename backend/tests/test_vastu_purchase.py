# ruff: noqa: F811 - fixtures imported from the other test files are parameter names here
"""Buying the Vastu report (V19): the gates, idempotency, payment, writing, download, refunds and deletion."""

from datetime import timedelta

from sqlalchemy import select

from backend.app import db, pdf, privacy
from backend.app.money import core, reports
from backend.app.money import models as m
from backend.app.security import decrypt
from backend.app.vastu import privacy as vastu_privacy
from backend.tests.test_money import (  # noqa: F401 - fixtures
    admin,
    alerts,
    balance,
    books_agree,
    captured,
    client,
    count,
    key,
    recharge,
    sign_in,
    trusted_web,
    uid,
    user,
)
from backend.tests.test_vastu import API, HOUSE, V, flags, needs_engine, new_property, ok, refused, save_plan

PRICE = 14900  # a test price only: none is configured


def price(client, admin) -> None:
    body = {"kind": "report", "id": "vastu", "price_paise": PRICE}
    ok(client.put(f"{API}/admin/billing/prices", json=body, headers=admin))


def ready_to_sell(client, admin, user) -> str:
    flags(vastu_report=True)
    price(client, admin)
    pid = new_property(client, user)
    ok(save_plan(client, user, pid, HOUSE))
    return pid


def buy(client, user, pid, headers=None, **body):
    body = {"platform": "web", "lang": "en", **body}
    return client.post(f"{V}/properties/{pid}/report/orders", json=body, headers={**user, **(headers or key())})


def work() -> None:
    with db.session() as s:
        while reports.run_one(s, db.now() + timedelta(minutes=1)):
            pass


def status(order_id) -> str:
    with db.session() as s:
        return s.get(m.ReportOrder, order_id).status


def download(client, user, pid, lang="en"):
    return client.get(f"{V}/properties/{pid}/report/pdf?lang={lang}", headers=user)


def test_nothing_is_sold_while_a_switch_is_off_or_there_is_no_price(client, admin, user):
    pid = new_property(client, user)
    quote = {"product": "report", "product_id": "vastu", "platform": "web"}
    refused(buy(client, user, pid), 404, "featureOff")
    refused(client.get(f"{V}/properties/{pid}/report", headers=user), 404, "featureOff")
    refused(client.post(f"{API}/quotes", json=quote, headers=user), 404, "featureOff")  # paid_reports is on
    flags(vastu_report=True)
    offer = ok(client.get(f"{V}/properties/{pid}/report", headers=user))
    assert offer == {"product_id": "vastu", "price_paise": None, "currency": "INR", "on_sale": False, "orders": []}
    refused(client.post(f"{API}/quotes", json=quote, headers=user), 409, "priceUnavailable")
    ok(save_plan(client, user, pid, HOUSE))
    refused(buy(client, user, pid), 409, "priceUnavailable")
    assert count(m.ReportOrder) == 0 and count(m.Payment) == 0
    price(client, admin)
    flags(vastu=False)
    refused(client.post(f"{API}/quotes", json=quote, headers=user), 404, "featureOff")


def test_the_kundli_report_routes_do_not_sell_it(client, admin, user):
    flags(vastu_report=True)
    price(client, admin)
    assert "vastu" not in [i["id"] for i in ok(client.get(f"{API}/reports/catalogue"))["items"]]
    body = {"report_id": "vastu", "profile_ids": ["x"], "platform": "web"}
    refused(client.post(f"{API}/reports/orders", json=body, headers={**user, **key()}), 404, "not found")


def test_who_may_buy_and_what(client, admin, user, monkeypatch):
    pid = ready_to_sell(client, admin, user)
    guest = {"Authorization": "Bearer " + ok(client.post(f"{API}/auth/guest"))["token"]}
    refused(buy(client, guest, pid), 403, "signInFirst")
    other = sign_in(client, monkeypatch, "other@example.com")
    refused(buy(client, other, pid), 404, "not found")
    refused(client.get(f"{V}/properties/{pid}/report", headers=other), 404, "not found")
    refused(buy(client, user, pid, headers={"X-None": "1"}), 400, "idempotencyKeyNeeded")
    empty = new_property(client, user)
    refused(buy(client, user, empty), 409, "vastuPlanNeeded")
    refused(buy(client, user, pid, floor=3), 404, "not found")
    ok(client.delete(f"{API}/me/consents/storage", headers=user), 204)
    refused(buy(client, user, pid), 422, "needConsent")
    assert count(m.ReportOrder) == 0


@needs_engine
def test_bought_once_written_and_downloaded(client, admin, user, monkeypatch):
    pid = ready_to_sell(client, admin, user)
    refused(download(client, user, pid), 409, "priceUnavailable")  # nothing bought: never free
    idem = key()
    made = ok(buy(client, user, pid, headers=idem), 201)
    order = made["order"]
    assert order["report_id"] == "vastu" and order["property_id"] == pid and order["status"] == "awaiting_payment"
    assert made["payment"]["amount_paise"] == PRICE == made["quote"]["total_paise"]
    assert ok(buy(client, user, pid, headers=idem), 201) == made
    refused(buy(client, user, pid, headers=idem, lang="hi"), 422, "idempotencyKeyReused")
    other_property = new_property(client, user)  # the same key for another property is another request
    refused(buy(client, user, other_property, headers=idem), 422, "idempotencyKeyReused")
    assert count(m.ReportOrder) == 1 and count(m.Payment) == 1
    refused(download(client, user, pid), 409, "priceUnavailable")  # not paid yet

    captured(client, made["payment"], payment_id="pay_v", event_id="evt_v")
    captured(client, made["payment"], payment_id="pay_v", event_id="evt_v")
    captured(client, made["payment"], payment_id="pay_v", event_id="evt_v2")
    assert status(order["id"]) == "queued" and count(m.Invoice) == 1
    refused(download(client, user, pid), 409, "reportNotReady")
    work()
    assert status(order["id"]) == "ready"
    with db.session() as s:
        document = decrypt(s.get(m.ReportOrder, order["id"]).document_enc)
    assert document["kind"] == "vastu" and "data:font" not in document["html"]  # fonts are added on printing

    offer = ok(client.get(f"{V}/properties/{pid}/report", headers=user))
    assert [o["id"] for o in offer["orders"]] == [order["id"]] and offer["on_sale"]
    printed = []
    monkeypatch.setattr(pdf, "html_to_pdf", lambda html: printed.append(html) or b"%PDF-fake")
    for reply in (download(client, user, pid, "mr"),  # no Marathi one was bought: the one there is
                  client.get(f"{API}/reports/orders/{order['id']}/pdf", headers=user)):  # fmt: skip
        assert reply.status_code == 200 and reply.content == b"%PDF-fake"
        assert reply.headers["content-disposition"].endswith('.pdf"')
    assert printed[0] == printed[1] and "data:font/ttf" in printed[0] and "Home" in printed[0]
    flags(vastu_report=False)  # switched off: no new sale, what was bought stays
    assert client.get(f"{API}/reports/orders/{order['id']}/pdf", headers=user).status_code == 200
    books_agree()
    assert privacy.build_zip is not None and not alerts()


def test_with_a_quote_and_from_the_wallet(client, admin, user, trusted_web):
    pid = ready_to_sell(client, admin, user)
    quote = {"product": "report", "product_id": "vastu", "platform": "web"}
    asked = ok(client.post(f"{API}/quotes", json=quote, headers=user), 201)
    refused(buy(client, user, pid, pay_with="wallet", quote_id=asked["id"]), 409, "walletBalanceLow")
    recharge(client, user, PRICE * 2)
    idem = key()
    made = ok(buy(client, user, pid, pay_with="wallet", quote_id=asked["id"], headers=idem), 201)
    assert made["order"]["status"] == "queued" and made["payment"]["path"] == "wallet"
    assert ok(buy(client, user, pid, pay_with="wallet", quote_id=asked["id"], headers=idem), 201) == made
    assert balance(client, user) == PRICE and count(m.ReportOrder) == 1
    books_agree()


def test_deleting_the_property_refunds_what_was_not_written(client, admin, user, trusted_web):
    pid = ready_to_sell(client, admin, user)
    recharge(client, user, PRICE)
    made = ok(buy(client, user, pid, pay_with="wallet"), 201)
    unpaid = ok(buy(client, user, pid), 201)
    ok(client.delete(f"{V}/properties/{pid}", headers=user), 204)
    with db.session() as s:
        rows = {o.id: o for o in s.scalars(select(m.ReportOrder))}
        assert rows[unpaid["order"]["id"]].status == "cancelled"
        assert all(o.data_enc is None and o.property_id is None for o in rows.values())
        while core.settle_one(s):
            pass
    assert status(made["order"]["id"]) in ("cancelled", "refunded") and balance(client, user) == PRICE
    books_agree()
    captured(client, unpaid["payment"])  # paid after all: it goes back
    with db.session() as s:
        payment = s.scalar(select(m.Payment).where(m.Payment.target_id == unpaid["order"]["id"]))
        assert s.scalar(select(m.Refund).where(m.Refund.payment_id == payment.id)) is not None


@needs_engine
def test_deleting_the_account_data_wipes_the_bought_report(client, admin, user, trusted_web):
    pid = ready_to_sell(client, admin, user)
    recharge(client, user, PRICE)
    made = ok(buy(client, user, pid, pay_with="wallet"), 201)
    work()
    with db.session() as s:
        vastu_privacy.erase(s, uid(client, user))
        s.commit()
        row = s.get(m.ReportOrder, made["order"]["id"])
        assert row.document_enc is None and row.property_id is None
    assert client.get(f"{API}/reports/orders/{made['order']['id']}/pdf", headers=user).status_code in (404, 409)
    assert count(m.Refund) == 0  # it was delivered
