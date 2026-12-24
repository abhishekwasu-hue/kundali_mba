# ruff: noqa: F811 - pytest fixtures are imported from the money tests
"""M8: store, puja booking and live sessions. Same fixtures as the money tests (PostgreSQL when it answers)."""

import threading
from datetime import timedelta
from pathlib import Path

import pytest
from fastapi import HTTPException
from sqlalchemy import select

from backend.app import config, db, privacy
from backend.app.consult import providers
from backend.app.consult.models import Astrologer
from backend.app.money import core, gateway, reconcile
from backend.app.money import models as m
from backend.app.security import decrypt
from backend.app.store import content, orders
from backend.app.store.models import LiveSession, PujaSlot, StoreItem, StoreOrder
from backend.tests.test_money import (  # noqa: F401  (fixtures)
    admin,
    alerts,
    balance,
    books_agree,
    captured,
    client,
    count,
    hook,
    key,
    needs_pg,
    recharge,
    refund,
    sign_in,
    store,
    uid,
    use_files,
    user,
)  # fmt: skip
from backend.tools import gen_openapi

ADDRESS = {"name": "Test Buyer", "phone": "9876543210", "line1": "1 Test Road", "city": "Pune",
           "state": "Maharashtra", "pincode": "411001"}  # fmt: skip
WORDS = {"mr": "पितळी दिवा", "hi": "पीतल का दीया", "en": "Brass lamp"}


def on(*names, value=True):
    with db.session() as s:
        for name in names:
            row = s.get(db.FeatureFlag, name) or db.FeatureFlag(name=name)
            row.enabled = value
            s.add(row)
        s.commit()


def later(**delta):
    return (db.now() + timedelta(**delta)).isoformat()


def add_item(client, admin, kind="physical", price=10000, stock=5, **over):
    body = {"kind": kind, "names": WORDS, "about": WORDS, "price_paise": price, "stock": stock, "active": True, **over}
    reply = client.post("/api/v1/admin/store/items", json=body, headers=admin)
    assert reply.status_code == 201, reply.text
    return reply.json()["id"]


def add_slot(client, admin, item, capacity=2, **delta):
    body = {"starts_at": later(**(delta or {"days": 3})), "capacity": capacity}
    reply = client.post(f"/api/v1/admin/store/items/{item}/slots", json=body, headers=admin)
    assert reply.status_code == 201, reply.text
    return reply.json()["id"]


def cart(client, user, expect=201, headers=None, **over):
    body = {"platform": "web", "lang": "en", **over}
    priced = client.post("/api/v1/store/price", json=body, headers=user)
    total = priced.json().get("total_paise", 1) if priced.status_code == 200 else 1
    body = {"address": ADDRESS, "expected_total_paise": total, **body}
    reply = client.post("/api/v1/store/orders", json=body, headers={**user, **(headers or key())})
    assert reply.status_code == expect, reply.text
    return reply.json()


def get(model, ident):
    with db.session() as s:
        return s.get(model, ident)


def state(client, user, order_id):
    return client.get(f"/api/v1/store/orders/{order_id}", headers=user).json()


def act(client, who, path, expect=200, **body):
    if "/admin/store/refunds/" in path:
        body.setdefault("reason", "agreed with the buyer")
    reply = client.post(f"/api/v1{path}", json=body, headers={**who, **key()})
    assert reply.status_code == expect, reply.text
    return reply.json()


def test_flags_off_and_openapi(client, admin, user):
    for path in ("/store/items", "/live/sessions", "/store/items?kind=puja"):
        assert client.get("/api/v1" + path).status_code == 404
    on("store")
    assert client.get("/api/v1/store/items?kind=puja").status_code == 404
    item = add_item(client, admin, "puja", stock=0)
    cart(client, user, lines=[{"item_id": item, "qty": 1}], expect=404)
    cart(client, user, slot_id="nothing", expect=404)  # puja is off
    cart(client, user, expect=422)
    assert (gen_openapi.FOLDER / "G.json").read_text(encoding="utf-8") == gen_openapi.document_g()


def test_content_check_and_admin(client, admin, user):
    for claim in ("This lamp cures diabetes", "हा दिवा आजार बरा करतो", "चमत्कारी दीया", "Guaranteed result",
                  "You are in great danger", "call me on 9876543210", "सर्व दोष दूर करा"):  # fmt: skip
        assert content.problems(claim), claim
    assert not content.problems("A brass lamp used in the evening prayer. षोडशोपचार पूजा.")
    body = {"kind": "physical", "names": WORDS, "about": {**WORDS, "en": "Heals illness"}, "price_paise": 100}
    reply = client.post("/api/v1/admin/store/items", json=body, headers=admin)
    assert (reply.status_code, reply.json()["detail"]) == (422, "claimNotAllowed")
    for bad in ({"names": {"en": "x"}}, {"about": {**WORDS, "hi": " "}}):
        assert client.post("/api/v1/admin/store/items", json={**body, "about": WORDS, **bad},
                           headers=admin).status_code == 422  # fmt: skip
    assert client.post("/api/v1/admin/store/items", json=body, headers=user).status_code == 403
    item = add_item(client, admin, active=False)
    edit = {"kind": "physical", "names": WORDS, "about": WORDS, "price_paise": 12000, "stock": 2, "active": True}
    assert client.put(f"/api/v1/admin/store/items/{item}", json=edit, headers=admin).status_code == 200
    assert client.put(f"/api/v1/admin/store/items/{item}", json={**edit, "kind": "puja"},
                      headers=admin).status_code == 404  # fmt: skip
    assert client.get("/api/v1/admin/store/items", headers=admin).json()["items"][0]["price_paise"] == 12000
    assert client.post(f"/api/v1/admin/store/items/{item}/slots", json={"starts_at": later(days=1), "capacity": 1},
                       headers=admin).status_code == 404  # fmt: skip
    puja = add_item(client, admin, "puja")
    past = {"starts_at": later(days=-1), "capacity": 1}
    assert client.post(f"/api/v1/admin/store/items/{puja}/slots", json=past, headers=admin).status_code == 422
    aware = {"starts_at": later(days=1) + "Z", "capacity": 1}
    assert client.post(f"/api/v1/admin/store/items/{puja}/slots", json=aware, headers=admin).status_code == 201


def test_goods_order_life(client, admin, user):
    on("store")
    item = add_item(client, admin, stock=3)
    listed = client.get("/api/v1/store/items?lang=en").json()["items"]
    assert listed[0]["name"] == "Brass lamp" and listed[0]["available"]
    lines = [{"item_id": item, "qty": 1}, {"item_id": item, "qty": 1}]
    priced = client.post("/api/v1/store/price", json={"platform": "android", "lines": lines}, headers=user).json()
    assert priced["price_paise"] == 20000 and priced["path"] == "gateway"  # goods never go through a store
    cart(client, user, lines=lines, expected_total_paise=1, expect=409)
    assert get(StoreItem, item).stock == 3
    cart(client, user, lines=lines, address={**ADDRESS, "city": ""}, expect=422)
    cart(client, user, lines=[{"item_id": "none", "qty": 1}], expect=404)
    same = key()
    made = cart(client, user, lines=lines, platform="android", headers=same)
    again = cart(client, user, lines=lines, platform="android", headers=same)
    assert made == again and get(StoreItem, item).stock == 1 and made["quote"]["refund_terms"] == "refundTermsGoods"
    cart(client, user, lines=lines, expect=409)  # one left
    order_id, intent = made["order"]["id"], made["payment"]
    pay_id = captured(client, intent)
    captured(client, intent, pay_id)  # the same money again
    assert state(client, user, order_id)["status"] == "paid"
    invoice = client.get("/api/v1/me/invoices", headers=user).json()["items"][0]
    assert invoice["description"] == "storeGoods" and invoice["total_paise"] == intent["amount_paise"]
    assert client.delete("/api/v1/me", headers=user).status_code in (405, 409)
    with db.session() as s:
        assert privacy.blocker(s, s.get(db.User, uid(client, user))) == "orderPending"
    fulfil = f"/admin/store/orders/{order_id}"
    act(client, admin, f"{fulfil}/deliver", 409)
    act(client, admin, f"{fulfil}/done", 409)
    act(client, admin, "/admin/store/orders/none/ship", 404)
    assert client.get("/api/v1/admin/store/orders", headers=admin).json()["items"][0]["address"]["city"] == "Pune"
    act(client, admin, f"{fulfil}/ship", tracking="AWB1")
    act(client, user, f"/store/orders/{order_id}/cancel", 409)
    act(client, user, f"/store/orders/{order_id}/return", 409, reason="too early")
    act(client, admin, f"{fulfil}/deliver")
    assert state(client, user, order_id)["can_return"]
    act(client, user, f"/store/orders/{order_id}/return", reason="broken")
    act(client, user, f"/store/orders/{order_id}/return", reason="broken")  # once
    act(client, admin, f"{fulfil}/return_reject")
    act(client, user, f"/store/orders/{order_id}/return", reason="still broken")
    back = f"/admin/store/refunds/{order_id}"
    act(client, admin, f"{back}/cancel", 409)
    act(client, admin, f"{back}/return_accept")
    act(client, admin, f"{back}/return_accept", 409)
    assert state(client, user, order_id)["status"] == "refunded" and get(StoreItem, item).stock == 3
    assert state(client, user, order_id)["address"]["phone"] == ADDRESS["phone"]
    assert count(m.CreditNote) == 1 and count(m.Refund) == 1
    books_agree()
    broken = cart(client, user, lines=lines[:1])
    captured(client, broken["payment"])
    for step in ("ship", "deliver"):
        act(client, admin, f"/admin/store/orders/{broken['order']['id']}/{step}")
    act(client, user, f"/store/orders/{broken['order']['id']}/return", reason="broken")
    act(client, admin, f"/admin/store/refunds/{broken['order']['id']}/return_accept", restock=False)
    assert get(StoreItem, item).stock == 2  # written off


def test_cancel_expiry_and_late_money(client, admin, user, monkeypatch):
    on("store")
    item = add_item(client, admin, stock=2)
    lines = [{"item_id": item, "qty": 1}]
    first = cart(client, user, lines=lines)
    act(client, user, f"/store/orders/{first['order']['id']}/cancel")
    act(client, user, f"/store/orders/{first['order']['id']}/cancel")  # again: nothing more
    assert get(StoreItem, item).stock == 2
    second = cart(client, user, lines=lines)
    with db.session() as s:
        assert orders.expire(s) == 0
        assert orders.expire(s, db.now() + timedelta(hours=1)) == 1
    assert get(StoreItem, item).stock == 2
    captured(client, second["payment"])  # money after the hold ran out goes back
    assert state(client, user, second["order"]["id"])["status"] == "refunded"
    assert "cancelledOrder" in alerts() and get(StoreItem, item).stock == 2
    third = cart(client, user, lines=lines)
    captured(client, third["payment"])
    act(client, user, f"/store/orders/{third['order']['id']}/cancel")
    assert state(client, user, third["order"]["id"])["status"] == "refunded" and get(StoreItem, item).stock == 2
    fourth = cart(client, user, lines=lines)
    act(client, admin, f"/admin/store/refunds/{fourth['order']['id']}/cancel")
    act(client, admin, "/admin/store/refunds/none/cancel", 404)
    assert get(StoreItem, item).stock == 2
    other = sign_in(client, monkeypatch, "other@example.com")
    act(client, other, f"/store/orders/{fourth['order']['id']}/cancel", 404)
    assert client.get(f"/api/v1/store/orders/{fourth['order']['id']}", headers=other).status_code == 404
    assert len(client.get("/api/v1/store/orders?limit=2", headers=user).json()["items"]) == 2
    mine = cart(client, admin, lines=lines)
    act(client, admin, f"/admin/store/refunds/{mine['order']['id']}/cancel", 403)
    books_agree()


def test_refund_by_dashboard_and_its_reversal(client, admin, user):
    on("store")
    item = add_item(client, admin, stock=1)
    made = cart(client, user, lines=[{"item_id": item, "qty": 1}])
    pay_id = captured(client, made["payment"])
    order_id = made["order"]["id"]
    entity = {"id": "rfnd_x", "payment_id": pay_id, "amount": made["payment"]["amount_paise"], "currency": "INR"}
    hook(client, "refund.processed", {"refund": entity})
    assert state(client, user, order_id)["status"] == "refunded" and get(StoreItem, item).stock == 1
    hook(client, "refund.failed", {"refund": entity})
    assert state(client, user, order_id)["status"] == "paid" and get(StoreItem, item).stock == 0
    # the last one was sold meanwhile: the order stands, and staff are told
    with db.session() as s:
        row = s.get(StoreOrder, order_id)
        row.status, row.held = "refunded", False
        s.flush()
        payment = s.scalars(select(m.Payment).where(m.Payment.target_id == order_id)).one()
        orders.unrefunded(s, payment)
        orders.unrefunded(s, payment)  # already standing
        s.commit()
    assert "stockShort" in alerts()
    for delivered, kind, stands in ((None, "physical", "shipped"), (db.now(), "physical", "delivered"),
                                    (None, "puja", "done")):  # fmt: skip
        with db.session() as s:
            row = s.get(StoreOrder, order_id)
            row.status, row.held, row.delivered_at, row.kind = "refunded", True, delivered, kind
            s.flush()
            orders.unrefunded(s, s.scalars(select(m.Payment).where(m.Payment.target_id == order_id)).one())
            assert row.status == stands
    with db.session() as s:
        payment = m.Payment(target_id="none")
        orders.refunded(s, payment)
        orders.unrefunded(s, payment)
        assert orders.paid(s, payment) == "cancelledOrder"


def test_puja_booking(client, admin, user, monkeypatch):
    on("puja")
    item = add_item(client, admin, "puja", price=50000, stock=0)
    slot = add_slot(client, admin, item, capacity=2)
    near = add_slot(client, admin, item, hours=2)
    cart(client, user, slot_id="none", expect=404)
    listed = client.get("/api/v1/store/items?kind=puja&lang=mr").json()["items"][0]
    assert [x["left"] for x in listed["slots"]] == [2, 2]
    names = {"name": "Test Buyer", "phone": "9876543210"}
    cart(client, user, slot_id=slot, places=3, address=names, expect=409)
    made = cart(client, user, slot_id=slot, places=2, address=names)
    assert made["order"]["kind"] == "puja" and get(PujaSlot, slot).booked == 2
    captured(client, made["payment"])
    act(client, user, f"/store/orders/{made['order']['id']}/cancel")
    assert get(PujaSlot, slot).booked == 0
    soon = cart(client, user, slot_id=near, address=names)
    captured(client, soon["payment"])
    act(client, user, f"/store/orders/{soon['order']['id']}/cancel", 409)
    act(client, admin, f"/admin/store/orders/{soon['order']['id']}/done")
    assert state(client, user, soon["order"]["id"])["status"] == "done"
    invoices = client.get("/api/v1/me/invoices", headers=user).json()["items"]
    assert {i["description"] for i in invoices} == {"pujaBooking"}
    numbers = sorted(int(i["number"].rsplit("/", 1)[1]) for i in invoices)
    assert numbers == list(range(numbers[0], numbers[0] + 2))  # no gaps


def test_store_tax_settings_in_production(client, admin, user, monkeypatch):
    on("store")
    item = add_item(client, admin)
    lines = [{"item_id": item, "qty": 1}]
    from backend.app.money import billing

    settings = config.get_settings()
    base = {"seller_name": "S", "seller_address": "A", "seller_gstin": "G"}
    for extra, ready in (({}, False), ({"store_tax_rate_bps": 500}, False),
                         ({"store_tax_rate_bps": 500, "store_hsn_code": "9405"}, True)):  # fmt: skip
        assert billing.tax_setup("physical_good", settings.model_copy(update={**base, **extra}))[2] is ready
    assert not billing.tax_setup("physical_service", settings.model_copy(update=base))[2]
    assert config.Settings(store_tax_rate_bps="").store_tax_rate_bps is None
    monkeypatch.setenv("STORE_TAX_RATE_BPS", "500")
    monkeypatch.setenv("STORE_HSN_CODE", "9405")
    config.get_settings.cache_clear()
    made = cart(client, user, lines=lines)
    assert made["quote"]["tax_rate_bps"] == 500
    captured(client, made["payment"])
    invoice = client.get("/api/v1/me/invoices", headers=user).json()["items"][0]
    assert invoice["sac"] == "9405" and invoice["tax_rate_bps"] == 500


def test_gateway_off_takes_no_stock(client, admin, user, monkeypatch):
    on("store")
    item = add_item(client, admin, stock=1)
    monkeypatch.setenv("PAYMENT_GATEWAY", "")
    config.get_settings.cache_clear()
    cart(client, user, lines=[{"item_id": item, "qty": 1}], expect=503)
    assert get(StoreItem, item).stock == 1 and count(StoreOrder) == 0


def test_account_deletion(client, admin, user):
    on("store")
    item = add_item(client, admin, stock=2)
    made = cart(client, user, lines=[{"item_id": item, "qty": 1}])
    paid = cart(client, user, lines=[{"item_id": item, "qty": 1}])
    captured(client, paid["payment"])
    act(client, admin, f"/admin/store/orders/{paid['order']['id']}/ship")
    act(client, admin, f"/admin/store/orders/{paid['order']['id']}/deliver")
    me = uid(client, user)
    with db.session() as s:
        row = s.get(db.User, me)
        assert privacy.blocker(s, row) is None
        data = privacy.build_zip(s, me)
        privacy.delete_account(s, row)
    assert data
    kept = get(StoreOrder, made["order"]["id"])
    assert kept.status == "cancelled" and kept.address_enc is None and kept.user_id != me
    assert get(StoreItem, item).stock == 1


@needs_pg
def test_stock_and_places_cannot_be_oversold(client, admin):
    on("store")
    item = add_item(client, admin, stock=3)
    slot = add_slot(client, admin, add_item(client, admin, "puja"), capacity=3)
    for kind, ref, lines in (("physical", "", [{"item_id": item, "qty": 1, "unit_paise": 100}]),
                             ("puja", slot, [{"item_id": "p", "qty": 1, "unit_paise": 100}])):  # fmt: skip
        won, gate = [], threading.Barrier(8)

        def buy(n, kind=kind, ref=ref, lines=lines, won=won, gate=gate):
            with db.session() as s:
                gate.wait()
                try:
                    orders.create(s, f"u{n}", kind, ref, lines, None)
                    s.commit()
                    won.append(n)
                except Exception:
                    s.rollback()

        threads = [threading.Thread(target=buy, args=(n,)) for n in range(8)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        assert len(won) == 3
    assert get(StoreItem, item).stock == 0 and get(PujaSlot, slot).booked == 3


@needs_pg
def test_same_key_at_once_makes_one_order(client, admin, user):
    on("store")
    item = add_item(client, admin, stock=5)
    body = {"platform": "web", "lines": [{"item_id": item, "qty": 1}], "address": ADDRESS}
    total = client.post("/api/v1/store/price", json=body, headers=user).json()["total_paise"]
    headers, replies = {**user, **key()}, []

    def send():
        replies.append(client.post("/api/v1/store/orders", json={**body, "expected_total_paise": total},
                                   headers=headers))  # fmt: skip

    threads = [threading.Thread(target=send) for _ in range(4)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert {r.status_code for r in replies} == {201} and len({r.json()["order"]["id"] for r in replies}) == 1
    assert count(StoreOrder) == 1 and get(StoreItem, item).stock == 4


# -- live sessions -------------------------------------------------------------------------------------------


def host_of(client, monkeypatch) -> tuple[dict, str]:
    headers = sign_in(client, monkeypatch, "host@example.com")
    with db.session() as s:
        s.add(Astrologer(id="host1", user_id=uid(client, headers), status="approved", display_name="Host",
                         languages=",mr,", skills=",vedic,"))  # fmt: skip
        s.commit()
    return headers, "host1"


def add_live(client, admin, host_id, price=0, capacity=2, expect=201, **over):
    body = {"titles": WORDS, "about": WORDS, "host_astrologer_id": host_id, "starts_at": later(minutes=5),
            "duration_minutes": 30, "capacity": capacity, "price_paise": price, **over}  # fmt: skip
    reply = client.post("/api/v1/admin/live", json=body, headers=admin)
    assert reply.status_code == expect, reply.text
    return reply.json().get("id")


def ticket(client, who, live_id, expect=201, headers=None, **over):
    body = {"platform": "web", "lang": "en", **over}
    if "expected_total_paise" not in body:
        items = client.get("/api/v1/live/sessions").json()["items"]
        row = next((x for x in items if x["id"] == live_id), {})
        body["expected_total_paise"] = row.get("quote", {}).get("total_paise", 0)
    reply = client.post(f"/api/v1/live/sessions/{live_id}/orders", json=body, headers={**who, **(headers or key())})
    assert reply.status_code == expect, reply.text
    return reply.json()


def test_free_live_session(client, admin, user, monkeypatch):
    on("live_sessions")
    monkeypatch.setenv("CALL_PROVIDER", "fake")
    config.get_settings.cache_clear()
    host, host_id = host_of(client, monkeypatch)
    add_live(client, admin, "nobody", expect=422)
    add_live(client, admin, host_id, price=50, expect=422)
    add_live(client, admin, host_id, expect=422, titles={**WORDS, "en": "Cure your illness"})
    live = add_live(client, admin, host_id, capacity=1)
    far = add_live(client, admin, host_id, starts_at=later(days=2))
    act(client, admin, f"/admin/live/{far}/start", 409)
    join = f"/live/sessions/{live}/join"
    act(client, user, join, 403)
    act(client, user, "/live/sessions/none/join", 404)
    same = key()
    made = ticket(client, user, live, headers=same)
    assert made["payment"] is None and ticket(client, user, live, headers=same) == made
    ticket(client, user, live, expect=409)  # alreadyBooked
    other = sign_in(client, monkeypatch, "other@example.com")
    ticket(client, other, live, expect=409)  # full
    ticket(client, other, "none", expect=404)
    act(client, user, join, 409)  # not started
    early = act(client, host, join)
    assert early["host"] and early["video"] and not early["recording"]
    assert providers.read_jwt(early["token"], "fake-secret-for-tests-only-32ch")["video"]["canPublish"]
    assert client.get("/api/v1/me/live/hosting", headers=host).json()["items"][0]["id"] == live
    act(client, user, f"/live/sessions/{live}/start", 404)  # not the host
    act(client, host, f"/live/sessions/{live}/end", 409)
    act(client, host, f"/live/sessions/{live}/start")
    viewer = act(client, user, join)
    grant = providers.read_jwt(viewer["token"], "fake-secret-for-tests-only-32ch")["video"]
    assert grant["canPublish"] is False and "roomRecord" not in grant and viewer["identity"].startswith("v-")
    providers.FAKE.down = True
    act(client, user, join, 503)
    act(client, host, f"/live/sessions/{live}/end")  # a provider that is down does not stop the ending
    providers.FAKE.down = False
    act(client, user, join, 409)
    assert state(client, user, made["order"]["id"])["status"] == "done"
    act(client, admin, "/admin/live/none/end", 404)
    monkeypatch.setenv("CALL_PROVIDER", "")
    config.get_settings.cache_clear()
    act(client, admin, f"/admin/live/{far}/cancel")
    assert client.get("/api/v1/live/sessions").json()["items"] == []
    live = add_live(client, admin, host_id)
    act(client, host, f"/live/sessions/{live}/join", 503)
    assert {x["state"] for x in client.get("/api/v1/admin/live", headers=admin).json()["items"]} == {
        "ended", "cancelled", "scheduled"}  # fmt: skip


def test_paid_live_tickets(client, admin, user, monkeypatch, tmp_path, store):  # noqa: F811
    on("live_sessions")
    host, host_id = host_of(client, monkeypatch)
    live = add_live(client, admin, host_id, price=9900, capacity=10, starts_at=later(days=1),
                    play_product_id="live_1", apple_product_id="live_1a")  # fmt: skip
    ticket(client, user, live, expected_total_paise=1, expect=409)
    assert get(LiveSession, live).booked == 0
    made = ticket(client, user, live)
    captured(client, made["payment"])
    order_id = made["order"]["id"]
    assert state(client, user, order_id)["can_cancel"]
    act(client, user, f"/store/orders/{order_id}/cancel")
    assert state(client, user, order_id)["status"] == "refunded" and get(LiveSession, live).booked == 0
    # wallet credit bought on the web pays it only when the platform claim is trusted; promo credit never
    paid_from = ticket(client, user, live, pay_with="wallet", expect=409)
    assert paid_from["detail"] == "walletBalanceLow"
    use_files(monkeypatch, tmp_path, lambda d: d.update(trust_web_platform=True))
    recharge(client, user, amount=50000)
    spent = ticket(client, user, live, pay_with="wallet")
    assert spent["payment"]["path"] == "wallet" and balance(client, user) == 50000 - spent["payment"]["amount_paise"]
    act(client, user, f"/store/orders/{spent['order']['id']}/cancel")
    assert balance(client, user) == 50000 and state(client, user, spent["order"]["id"])["status"] == "refunded"
    books_agree()
    # a store purchase: verified on the server, and cancelled in the store
    bought = ticket(client, user, live, platform="android")
    assert bought["payment"]["store"]["product_id"] == "live_1"
    store.purchases["token-live-1"] = gateway.StorePurchase("T1", "live_1", bought["payment"]["payment_id"])
    body = {"payment_id": bought["payment"]["payment_id"], "purchase_token": "token-live-1"}
    assert client.post("/api/v1/payments/play/verify", json=body, headers=user).status_code == 200
    act(client, user, f"/store/orders/{bought['order']['id']}/cancel", 409)
    other = sign_in(client, monkeypatch, "other@example.com")
    second = ticket(client, other, live)
    captured(client, second["payment"])
    waiting = sign_in(client, monkeypatch, "third@example.com")
    third = ticket(client, waiting, live)
    act(client, admin, f"/admin/live/{live}/cancel")
    assert state(client, other, second["order"]["id"])["status"] == "refunded"
    assert state(client, waiting, third["order"]["id"])["status"] == "cancelled"
    assert state(client, user, bought["order"]["id"])["status"] == "cancelled" and "refundInStore" in alerts()
    assert get(LiveSession, live).booked == 0
    with db.session() as s:
        row = s.get(StoreOrder, order_id)
        row.status = "paid"
        s.flush()
        assert orders.may_cancel(s, None, row) == "cancelTooLate"
        row.kind = "puja"
        assert orders.may_cancel(s, None, row) == "cancelTooLate"


def test_an_order_that_moved_on_is_left_alone(client, admin, user, monkeypatch):
    on("store")
    item = add_item(client, admin, stock=1)
    made = cart(client, user, lines=[{"item_id": item, "qty": 1}])
    order_id = made["order"]["id"]
    with db.session() as s:
        s.scalars(select(m.Payment).where(m.Payment.target_id == order_id)).one().status = "paid"
        s.commit()
        assert orders.expire(s, db.now() + timedelta(hours=1)) == 0  # paid meanwhile: not expired
        live = LiveSession(id="l1", titles="{}", about="{}", host_astrologer_id="h", starts_at=db.now(),
                           duration_minutes=10, capacity=1)  # fmt: skip
        s.add(live)
        s.get(StoreOrder, order_id).kind, s.get(StoreOrder, order_id).ref_id = "live", "l1"
        s.commit()
        real = orders.lock

        def moved(session, ident):
            payment, row = real(session, ident)
            row.status = "done"
            return payment, row

        monkeypatch.setattr(orders, "lock", moved)
        orders.end_live(s, live, "cancelled")
    assert get(StoreOrder, order_id).status == "done"


def test_only_a_waiting_order_has_a_price(client):
    from backend.app.money import billing

    with db.session() as s, pytest.raises(HTTPException) as refused:
        billing.product(s, "physical_good", "none", None)
    assert refused.value.status_code == 404


# -- review fixes --------------------------------------------------------------------------------------------


def paid_goods(client, user, item, qty=1):
    made = cart(client, user, lines=[{"item_id": item, "qty": qty}])
    captured(client, made["payment"])
    return made["order"]["id"], made["payment"]


def rows(model, *where):
    with db.session() as s:
        return s.scalars(select(model).where(*where)).all()


def change(model, ident, **values):
    with db.session() as s:
        row = s.get(model, ident)
        for name, value in values.items():
            setattr(row, name, value)
        s.commit()


def paid_live(client, admin, user, monkeypatch, **over):
    """A paid ticket of a session that starts in five minutes."""
    on("live_sessions")
    host, host_id = host_of(client, monkeypatch)
    live = add_live(client, admin, host_id, price=9900, **over)
    made = ticket(client, user, live)
    captured(client, made["payment"])
    return host, live, made["order"]["id"]


def test_an_interrupted_cancellation_is_finished(client, admin, user, monkeypatch):
    _, live, order_id = paid_live(client, admin, user, monkeypatch)
    real = orders.cancel_locked

    def broken(*args):
        raise RuntimeError("stopped half way")

    monkeypatch.setattr(orders, "cancel_locked", broken)
    act(client, admin, f"/admin/live/{live}/cancel")
    assert get(StoreOrder, order_id).status == "paid"
    with db.session() as s:
        assert ("liveOrderUnsettled", order_id) in list(reconcile._problems(s, db.now()))
    monkeypatch.setattr(orders, "cancel_locked", real)
    with db.session() as s:
        orders.sweep_live(s)  # what the worker does
        core.settle(s)
    assert state(client, user, order_id)["status"] == "refunded" and get(LiveSession, live).booked == 0
    books_agree()
    # and staff may run the cancellation again
    change(StoreOrder, order_id, status="paid")
    act(client, admin, f"/admin/live/{live}/cancel")
    assert get(StoreOrder, order_id).status == "cancelled"
    change(LiveSession, live, state="ended")
    change(StoreOrder, order_id, status="paid")
    act(client, admin, f"/admin/live/{live}/end")
    assert get(StoreOrder, order_id).status == "done"


def test_a_failed_refund_keeps_a_cancelled_order_cancelled(client, admin, user):
    on("store")
    item = add_item(client, admin, stock=2)
    order_id, intent = paid_goods(client, user, item)
    act(client, user, f"/store/orders/{order_id}/cancel")
    assert get(StoreOrder, order_id).status == "refunded"
    first = rows(m.Refund)[0]
    payment = get(m.Payment, first.payment_id)
    entity = {"id": first.provider_refund_id, "payment_id": payment.provider_payment_id,
              "amount": first.amount_paise, "currency": "INR"}  # fmt: skip
    hook(client, "refund.failed", {"refund": entity})
    after = get(StoreOrder, order_id)
    assert after.status in ("cancelled", "refunded") and after.cancelled_at and not after.held
    assert get(StoreItem, item).stock == 2
    with db.session() as s:
        core.settle(s)
    live = [r for r in rows(m.Refund) if r.status != "failed"]
    assert [(r.auto, r.amount_paise) for r in live] == [(True, intent["amount_paise"])]
    assert state(client, user, order_id)["status"] == "refunded"
    # the same when it was staff's refund, asked before the order was cancelled, that fails after being booked
    order_id, intent = paid_goods(client, user, item)
    with db.session() as s:
        payment = core.locked_payment(s, m.Payment.id == intent["payment_id"])
        staff = core.reserve_refund(s, payment, intent["amount_paise"], "staff").id
        s.commit()
    act(client, user, f"/store/orders/{order_id}/cancel")
    with db.session() as s:
        core.send_refund(s, staff)
    payment, made = get(m.Payment, intent["payment_id"]), get(m.Refund, staff)
    assert made.status == "done" and not made.auto
    hook(client, "refund.failed", {"refund": {"id": made.provider_refund_id, "payment_id": payment.provider_payment_id,
                                              "amount": made.amount_paise, "currency": "INR"}})  # fmt: skip
    assert get(StoreOrder, order_id).status in ("cancelled", "refunded")
    with db.session() as s:
        core.settle(s)
    again = rows(m.Refund, m.Refund.payment_id == intent["payment_id"], m.Refund.status != "failed")
    assert [(r.auto, r.status) for r in again] == [(True, "done")]
    assert state(client, user, order_id)["status"] == "refunded" and get(StoreItem, item).stock == 2
    books_agree()


def test_a_pending_staff_refund_that_fails_is_made_up(client, admin, user, monkeypatch):
    on("store")
    item = add_item(client, admin, stock=1)
    order_id, intent = paid_goods(client, user, item)
    with db.session() as s:
        payment = core.locked_payment(s, m.Payment.id == intent["payment_id"])
        pending = core.reserve_refund(s, payment, 4000, "staff")
        s.commit()
    act(client, user, f"/store/orders/{order_id}/cancel")
    owed = intent["amount_paise"] - 4000
    assert sorted(r.amount_paise for r in rows(m.Refund)) == sorted([4000, owed])
    with db.session() as s:
        payment = core.locked_payment(s, m.Payment.id == intent["payment_id"])
        core.fail_refund(s, payment, s.get(m.Refund, pending.id))
        s.commit()
        core.settle(s)
    done = [r for r in rows(m.Refund) if r.status == "done"]
    assert sum(r.amount_paise for r in done) == intent["amount_paise"]
    assert state(client, user, order_id)["status"] == "refunded"


def test_editing_an_item_leaves_its_stock(client, admin, user):
    on("store")
    item = add_item(client, admin, stock=5)
    paid_goods(client, user, item)  # sold while staff had the form open
    edit = {"kind": "physical", "names": WORDS, "about": WORDS, "price_paise": 11000, "stock": 5, "active": True}
    assert client.put(f"/api/v1/admin/store/items/{item}", json=edit, headers=admin).status_code == 200
    assert get(StoreItem, item).stock == 4
    path, same = f"/api/v1/admin/store/items/{item}/stock", key()
    for _ in range(2):
        reply = client.post(path, json={"delta": 3, "reason": "new delivery"}, headers={**admin, **same})
        assert reply.json() == {"id": item, "stock": 7}
    too_many = {"delta": -8, "reason": "broken in store"}
    assert client.post(path, json=too_many, headers={**admin, **key()}).status_code == 409
    assert client.post(path, json=too_many, headers=admin).status_code == 400  # no key
    assert client.post(path, json=too_many, headers={**user, **key()}).status_code == 403
    assert get(StoreItem, item).stock == 7 and count(m.AuditLog, m.AuditLog.action == "store_stock") == 1


def test_no_shipping_while_money_is_going_back(client, admin, user):
    on("store", "puja")
    item = add_item(client, admin, stock=3)
    order_id, intent = paid_goods(client, user, item)
    with db.session() as s:
        payment = core.locked_payment(s, m.Payment.id == intent["payment_id"])
        pending = core.reserve_refund(s, payment, 100, "staff")
        s.commit()
    reply = act(client, admin, f"/admin/store/orders/{order_id}/ship", 409)
    assert reply["detail"] == "refundPending"
    change(m.Refund, pending.id, status="done", amount_paise=intent["amount_paise"])
    act(client, admin, f"/admin/store/orders/{order_id}/ship", 409)
    change(m.Refund, pending.id, status="failed")
    change(m.Payment, intent["payment_id"], status="refunded")
    act(client, admin, f"/admin/store/orders/{order_id}/ship", 409)
    change(m.Payment, intent["payment_id"], status="paid")
    act(client, admin, f"/admin/store/orders/{order_id}/ship")


def test_unpaid_orders_are_capped(client, admin, user, monkeypatch):
    on("store")
    monkeypatch.setenv("STORE_MAX_OPEN_ORDERS", "2")
    monkeypatch.setenv("STORE_MAX_UNITS", "4")
    config.get_settings.cache_clear()
    item = add_item(client, admin, stock=50)
    one = [{"item_id": item, "qty": 1}]
    assert cart(client, user, lines=[{"item_id": item, "qty": 5}], expect=409)["detail"] == "tooManyOrders"
    cart(client, user, lines=one)
    cart(client, user, lines=one)
    assert cart(client, user, lines=one, expect=409)["detail"] == "tooManyOrders"
    assert get(StoreItem, item).stock == 48


@needs_pg
def test_the_gateway_is_not_asked_under_the_stock_lock(client, admin, user, monkeypatch):
    on("store")
    item = add_item(client, admin, stock=1)
    fake = gateway.get_gateway()
    real, free = fake.create_order, []

    def create_order(*args):
        with db.session() as s:  # another buyer could take the row now
            s.execute(select(StoreItem).where(StoreItem.id == item).with_for_update(nowait=True))
            s.rollback()
        free.append(True)
        return real(*args)

    monkeypatch.setattr(fake, "create_order", create_order)
    monkeypatch.setattr(gateway, "get_gateway", lambda: fake)
    monkeypatch.setattr(core, "get_gateway", lambda: fake)
    cart(client, user, lines=[{"item_id": item, "qty": 1}])
    assert free == [True] and get(StoreItem, item).stock == 0
    # gone between the look and the taking: nothing is kept
    monkeypatch.setattr(orders, "_left", lambda *a: True)
    cart(client, user, lines=[{"item_id": item, "qty": 1}], expect=409)
    assert count(StoreOrder) == 1


def test_a_host_who_does_not_come(client, admin, user, monkeypatch):
    monkeypatch.setenv("CALL_PROVIDER", "fake")
    config.get_settings.cache_clear()
    host, live, order_id = paid_live(client, admin, user, monkeypatch)
    change(LiveSession, live, starts_at=db.now() - timedelta(minutes=5))
    act(client, user, f"/store/orders/{order_id}/cancel", 409)  # the host still has a few minutes
    change(LiveSession, live, starts_at=db.now() - timedelta(minutes=11))
    assert state(client, user, order_id)["can_cancel"]
    with db.session() as s:
        orders.sweep_live(s)
    assert get(LiveSession, live).state == "scheduled"
    change(LiveSession, live, starts_at=db.now() - timedelta(minutes=31))
    act(client, host, f"/live/sessions/{live}/start", 409)  # too late
    act(client, admin, f"/admin/live/{live}/start", 409)
    with db.session() as s:
        orders.sweep_live(s)
        core.settle(s)
    assert get(LiveSession, live).state == "cancelled"
    assert state(client, user, order_id)["status"] == "refunded"


def test_a_suspended_host(client, admin, user, monkeypatch):
    monkeypatch.setenv("CALL_PROVIDER", "fake")
    config.get_settings.cache_clear()
    host, live, order_id = paid_live(client, admin, user, monkeypatch)
    act(client, host, f"/live/sessions/{live}/start")
    change(Astrologer, "host1", status="suspended")
    assert client.get("/api/v1/live/sessions").json()["items"] == []
    act(client, user, f"/live/sessions/{live}/join", 409)
    other = sign_in(client, monkeypatch, "other@example.com")
    ticket(client, other, live, expect=404, expected_total_paise=9900)
    providers.FAKE.closed.clear()
    with db.session() as s:
        orders.sweep_live(s)
        core.settle(s)
    assert get(LiveSession, live).state == "cancelled" and providers.FAKE.closed == ["live-" + live]
    assert state(client, user, order_id)["status"] == "refunded"
    # before the start a buyer may leave at once
    later_one = add_live(client, admin, "host1", expect=422) or live
    change(LiveSession, later_one, state="scheduled", starts_at=db.now())
    change(StoreOrder, order_id, status="paid")
    with db.session() as s:
        assert orders.may_cancel(s, None, s.get(StoreOrder, order_id)) is None


def test_return_reason_is_kept_only_on_the_order(client, admin, user):
    on("store")
    item = add_item(client, admin, stock=1)
    order_id, _ = paid_goods(client, user, item)
    for step in ("ship", "deliver"):
        act(client, admin, f"/admin/store/orders/{order_id}/{step}")
    act(client, user, f"/store/orders/{order_id}/return", reason="it arrived cracked")
    row = get(StoreOrder, order_id)
    assert "cracked" not in row.return_reason_enc and decrypt(row.return_reason_enc) == "it arrived cracked"
    assert not any("cracked" in a.after for a in rows(m.AuditLog))
    listed = client.get("/api/v1/admin/store/orders?status=return_requested", headers=admin).json()["items"]
    assert listed[0]["return_reason"] == "it arrived cracked"
    act(client, admin, f"/admin/store/refunds/{order_id}/return_accept")
    with db.session() as s:
        privacy.delete_account(s, s.get(db.User, uid(client, user)))
    row = get(StoreOrder, order_id)
    assert row.return_reason_enc is None and row.address_enc is None


def test_staff_store_refunds_need_a_key_and_a_reason(client, admin, user):
    on("store")
    item = add_item(client, admin, stock=1)
    order_id, intent = paid_goods(client, user, item)
    path = f"/api/v1/admin/store/refunds/{order_id}/cancel"
    assert client.post(path, json={}, headers={**admin, **key()}).status_code == 422
    assert client.post(path, json={"reason": "no stock"}, headers=admin).status_code == 400
    same = key()
    for _ in range(2):
        reply = client.post(path, json={"reason": "no stock"}, headers={**admin, **same})
        assert reply.status_code == 200 and reply.json()["status"] == "refunded"
    assert count(m.Refund) == 1 and count(m.AuditLog, m.AuditLog.action == "order_cancel") == 1


def test_addresses_are_shown_only_while_needed_and_then_cleared(client, admin, user):
    on("store")
    item = add_item(client, admin, stock=2)
    order_id, _ = paid_goods(client, user, item)
    listed = client.get("/api/v1/admin/store/orders?status=paid", headers=admin).json()["items"]
    assert listed[0]["address"]["city"] == "Pune" and count(m.AuditLog, m.AuditLog.action == "address_view") == 1
    waiting = cart(client, user, lines=[{"item_id": item, "qty": 1}])["order"]["id"]
    unpaid = client.get("/api/v1/admin/store/orders?status=awaiting_payment", headers=admin).json()["items"]
    assert unpaid[0]["address"] is None and count(m.AuditLog, m.AuditLog.action == "address_view") == 1
    for step in ("ship", "deliver"):
        act(client, admin, f"/admin/store/orders/{order_id}/{step}")
    act(client, user, f"/store/orders/{waiting}/cancel")
    start = db.now()
    with db.session() as s:
        orders.clear_addresses(s, start)
        orders.clear_addresses(s, start + timedelta(days=29))
    assert get(StoreOrder, order_id).address_enc
    act(client, user, f"/store/orders/{order_id}/return", reason="broken")  # open again: the clock stops
    with db.session() as s:
        orders.clear_addresses(s, start + timedelta(days=31))
    assert get(StoreOrder, order_id).address_enc and get(StoreOrder, order_id).closed_at is None
    assert get(StoreOrder, waiting).address_enc is None
    act(client, admin, f"/admin/store/orders/{order_id}/return_reject")
    with db.session() as s:
        orders.clear_addresses(s, start)
        orders.clear_addresses(s, start + timedelta(days=31))
    assert get(StoreOrder, order_id).address_enc is None


def test_looked_at_again_under_the_lock(client, admin, user, monkeypatch):
    _, live, order_id = paid_live(client, admin, user, monkeypatch)
    change(Astrologer, "host1", status="suspended")
    answers = iter([False])  # approved again between the first look and the locked one
    monkeypatch.setattr(orders, "host_approved", lambda *a: next(answers, True))
    with db.session() as s:
        orders.sweep_live(s)
        assert not orders.refund_blocks(s, None)
    assert get(LiveSession, live).state == "scheduled" and get(StoreOrder, order_id).status == "paid"


def test_a_session_left_running_is_ended(client, admin, user, monkeypatch):
    monkeypatch.setenv("CALL_PROVIDER", "fake")
    config.get_settings.cache_clear()
    host, live, order_id = paid_live(client, admin, user, monkeypatch)
    act(client, host, f"/live/sessions/{live}/start")
    length = get(LiveSession, live).duration_minutes
    providers.FAKE.closed.clear()
    change(LiveSession, live, starts_at=db.now() - timedelta(minutes=length + 29))
    with db.session() as s:
        orders.sweep_live(s)
    assert get(LiveSession, live).state == "live"
    change(LiveSession, live, starts_at=db.now() - timedelta(minutes=length + 31))
    with db.session() as s:
        orders.sweep_live(s)
    assert get(LiveSession, live).state == "ended" and providers.FAKE.closed == ["live-" + live]
    assert get(StoreOrder, order_id).status == "done"
    with db.session() as s:
        privacy.delete_account(s, s.get(db.User, uid(client, user)))
    assert not count(m.ReconciliationAlert, m.ReconciliationAlert.code == "liveEndedEarly")


def test_a_session_ended_at_once_is_reported(client, admin, user, monkeypatch):
    monkeypatch.setenv("CALL_PROVIDER", "fake")
    config.get_settings.cache_clear()
    host, live, _ = paid_live(client, admin, user, monkeypatch)
    act(client, host, f"/live/sessions/{live}/start")
    act(client, host, f"/live/sessions/{live}/end")
    assert count(m.ReconciliationAlert, m.ReconciliationAlert.code == "liveEndedEarly") == 1


def test_resume_and_replay_of_an_unpaid_order(client, admin, user, monkeypatch):
    on("store")
    item = add_item(client, admin, stock=5)
    headers = key()
    made = cart(client, user, headers=headers, lines=[{"item_id": item, "qty": 1}])
    order_id, intent = made["order"]["id"], made["payment"]
    assert 0 < intent["expires_in"] <= config.get_settings().quote_minutes * 60
    again = cart(client, user, headers=headers, lines=[{"item_id": item, "qty": 1}])  # a replay while it is open
    assert again["payment"]["gateway"] == intent["gateway"] and again["payment"]["expires_in"] <= intent["expires_in"]
    listed = client.get("/api/v1/store/orders", headers=user).json()["items"][0]
    assert listed["can_pay"] and listed["pay_paise"] == intent["amount_paise"] and listed["product"] == "physical_good"
    resumed = act(client, user, f"/store/orders/{order_id}/pay")["payment"]
    assert resumed["gateway"] == intent["gateway"] and resumed["payment_id"] == intent["payment_id"]
    act(client, sign_in(client, monkeypatch, "other@example.com"), f"/store/orders/{order_id}/pay", 404)
    act(client, user, f"/store/orders/{order_id}/cancel")
    act(client, user, f"/store/orders/{order_id}/pay", 409)
    cart(client, user, headers=headers, lines=[{"item_id": item, "qty": 1}], expect=409)  # no money for it any more
    assert not state(client, user, order_id)["can_pay"]


def test_the_android_payment_sdk_is_pinned_and_test_builds_stay_out_of_play():
    gradle = (Path(__file__).resolve().parents[2] / "app/android/app/build.gradle.kts").read_text(encoding="utf-8")
    for artifact in ("checkout:1.6.41", "standard-core:1.7.24", "core:1.0.24"):
        assert f'"com.razorpay:{artifact}"' in gradle
    assert 'applicationIdSuffix = ".test"' in gradle and ":bundleRelease" in gradle
