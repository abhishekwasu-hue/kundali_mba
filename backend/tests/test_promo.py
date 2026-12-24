# ruff: noqa: F811 - fixtures imported from test_money are parameter names here
"""Coupons (the money path), banners and the content editor."""

import json
import threading
from datetime import timedelta

import pytest
from sqlalchemy import select

from backend.app import db
from backend.app.money import billing, gateway
from backend.app.money import models as m
from backend.tests.test_money import (  # noqa: F401 - fixtures
    admin,
    books_agree,
    captured,
    client,
    count,
    coupons,
    key,
    needs_pg,
    order,
    plans,
    profile,
    recharge,
    row,
    sign_in,
    store,
    together,
    uid,
    use_files,
    user,
)

API = "/api/v1/admin"


def switch(client, admin, name, on=True):
    reply = client.put(f"{API}/flags/{name}", json={"enabled": on, "reason": "test"}, headers=admin)
    assert reply.status_code == 200, reply.text


def quote(client, user, expect=201, **body):
    body = {"product": "report", "product_id": "career", "platform": "web", **body}
    reply = client.post("/api/v1/quotes", json=body, headers=user)
    assert reply.status_code == expect, reply.text
    return reply.json()


def make(client, admin, expect=201, **body):
    body = {"code": "SAVE10", "percent_off": 10, "products": ["report"], **body}
    reply = client.post(f"{API}/coupons", json=body, headers=admin)
    assert reply.status_code == expect, reply.text
    return reply.json()


def test_coupons_are_made_by_an_admin_and_off_until_switched_on(client, admin, user):
    assert client.get(f"{API}/coupons", headers=admin).json() == {"items": []}  # none is seeded
    assert client.get(f"{API}/coupons", headers=user).status_code == 403
    assert client.post(f"{API}/coupons", json={}, headers=user).status_code == 403
    made = make(client, admin, code="save10", total_uses=5, uses_per_user=1)
    assert (made["code"], made["paid_uses"], made["active"]) == ("SAVE10", 0, True)
    assert quote(client, user, 422, coupon="SAVE10")["detail"] == "badCoupon"  # the module is off
    switch(client, admin, "coupons")
    assert quote(client, user, coupon=" save10 ")["discount_paise"] == 1990
    assert make(client, admin, 409)["detail"] == "codeExists"
    make(client, admin, 422, code="BOTH", paise_off=100)
    make(client, admin, 422, code="NONE", percent_off=0)
    assert make(client, admin, 422, code="SUB", products=["subscription"])["detail"] == "offerNeeded"
    make(client, admin, 422, code="bad code")
    make(client, admin, 422, code="PHYS", products=["physical_good"])
    make(client, admin, 422, code="BACK", starts_at="2027-01-02T00:00:00Z", ends_at="2027-01-01T00:00:00Z")

    def edit(code, expect=200, **body):
        reply = client.put(f"{API}/coupons/{code}", json=body, headers=admin)
        assert reply.status_code == expect, reply.text
        return reply.json()

    edit("NOPE", 404)
    for rules in ({"active": False}, {"starts_at": "2099-01-01T00:00:00Z"}, {"ends_at": "2020-01-01T00:00:00Z"}):
        edit("save10", **rules)
        assert quote(client, user, 422, coupon="SAVE10")["detail"] == "badCoupon", rules
    assert edit("SAVE10", starts_at="2020-01-01T05:30:00+05:30", ends_at="2099-01-01T00:00:00Z",
                percent_off=99)["percent_off"] == 10  # fmt: skip
    assert quote(client, user, coupon="SAVE10")["discount_paise"] == 1990
    with db.session() as s:
        assert {"coupon_add", "coupon_edit"} <= set(s.scalars(select(m.AuditLog.action)))


def test_no_coupon_where_a_store_sells_and_none_on_credit(client, user, admin, plans):
    coupons({"TEN": {"percent_off": 10, "gateway_offer_id": "offer_1"}})
    for product, product_id in (("report", "career"), ("subscription", "monthly")):
        for platform in ("android", "ios"):
            reply = quote(client, user, 422, product=product, product_id=product_id, platform=platform, coupon="TEN")
            assert reply["detail"] == "couponNotHere"
    reply = quote(client, user, 422, product="wallet_recharge", amount_paise=20000, coupon="TEN")
    assert reply["detail"] == "badCoupon"


def test_a_refund_gives_back_only_what_was_paid_and_the_use_stays_used(client, user, admin):
    coupons({"HALF": {"percent_off": 50, "total_uses": 1}})
    pid = profile(client, user)
    idem = key()
    made = order(client, user, pid, coupon="HALF", headers=idem)
    assert order(client, user, pid, coupon="HALF", headers=idem) == made and count(m.Payment) == 1
    captured(client, made["payment"])
    assert made["payment"]["amount_paise"] == 9950

    def refund(amount, expect):
        body = {"payment_id": made["payment"]["payment_id"], "amount_paise": amount, "reason": "asked for it"}
        reply = client.post(f"{API}/refunds", json=body, headers={**admin, **key()})
        assert reply.status_code == expect, reply.text

    refund(19900, 409)  # the list price was never paid
    refund(9950, 201)
    assert client.get(f"{API}/coupons", headers=admin).json()["items"][0]["paid_uses"] == 1
    assert quote(client, user, 422, coupon="HALF")["detail"] == "badCoupon"
    books_agree()


def test_the_total_limit_is_held_by_open_orders_and_checked_when_money_arrives(client, user, admin, monkeypatch):
    coupons({"LAST": {"paise_off": 100, "total_uses": 1}})
    other = sign_in(client, monkeypatch, "other@example.com")
    first, second = profile(client, user), profile(client, other)
    late = quote(client, other, coupon="LAST")
    made = order(client, user, first, coupon="LAST")
    order(client, other, second, coupon="LAST", quote_id=late["id"], expect=422)  # held by the open order
    with db.session() as s:  # the first order's quote runs out, so the use is free again
        s.get(m.Quote, made["quote"]["id"]).expires_at = db.now() - timedelta(minutes=1)
        s.commit()
    taken = order(client, other, second, coupon="LAST", quote_id=late["id"])
    captured(client, taken["payment"])
    captured(client, made["payment"])  # the money of the first arrives after all: over the limit, so it goes back
    assert row(m.Payment, id=made["payment"]["payment_id"]).status in ("paid", "refunded")
    assert row(m.Refund, payment_id=made["payment"]["payment_id"]).amount_paise == 19800
    assert row(m.ReportOrder, id=made["order"]["id"]).status == "cancelled"
    assert row(m.Payment, id=taken["payment"]["payment_id"]).status == "paid"


def test_a_coupon_that_is_gone_is_refused(client, user):
    with db.session() as s:
        try:
            billing.check_coupon_uses(s, uid(client, user), "GONE", lock=True)
        except Exception as error:
            assert error.detail == "badCoupon"
        else:
            raise AssertionError("accepted")
        assert billing.coupon_rule(s, "GONE") is None


@needs_pg
def test_many_buyers_at_once_cannot_pass_the_total_limit(client, admin, monkeypatch):
    coupons({"FEW": {"paise_off": 100, "total_uses": 2}})
    buyers = [sign_in(client, monkeypatch, f"b{i}@example.com") for i in range(3)]
    ready = [(who, profile(client, who), quote(client, who, coupon="FEW")["id"]) for who in buyers]

    def buy(who, pid, quote_id):
        def call():
            body = {"report_id": "career", "profile_ids": [pid], "platform": "web", "coupon": "FEW",
                    "quote_id": quote_id}  # fmt: skip
            return client.post("/api/v1/reports/orders", json=body, headers={**who, **key()}).status_code

        return call

    assert sorted(together(*[buy(*r) for r in ready])) == [201, 201, 422]
    assert count(m.Payment) == 2


# -- banners ---------------------------------------------------------------------------------------------------


def banner(**extra):
    now = db.now()
    return {"lang": "en", "title": "Diwali", "body": "New reports are here.", "link": "/reports",
            "starts_at": (now - timedelta(days=1)).isoformat(), "ends_at": (now + timedelta(days=1)).isoformat(),
            **extra}  # fmt: skip


def test_banners(client, admin, user):
    assert client.get("/api/v1/banners").status_code == 404  # off until switched on
    switch(client, admin, "banners")
    assert client.get("/api/v1/banners").json() == {"items": []}
    assert client.post(f"{API}/banners", json=banner(), headers=user).status_code == 403
    made = client.post(f"{API}/banners", json=banner(), headers=admin)
    assert made.status_code == 201, made.text
    client.post(f"{API}/banners", json=banner(lang="mr", title="दिवाळी", link=""), headers=admin)
    past = banner(starts_at="2020-01-01T00:00:00Z", ends_at="2020-01-02T00:00:00Z")
    client.post(f"{API}/banners", json=past, headers=admin)
    assert [b["title"] for b in client.get("/api/v1/banners?lang=en").json()["items"]] == ["Diwali"]
    for bad, detail in (
        ({"link": "https://evil.example"}, "badLink"),
        ({"link": "javascript:alert(1)"}, "badLink"),
        ({"link": "//evil.example"}, "badLink"),
        ({"title": "<script>x</script>"}, "plainTextOnly"),
        ({"body": "This mala cures diabetes."}, "textRefused"),
        ({"title": "   "}, "badContent"),
        ({"ends_at": "2000-01-01T00:00:00Z"}, "badContent"),
    ):
        reply = client.post(f"{API}/banners", json=banner(**bad), headers=admin)
        assert reply.json()["detail"] == detail, bad
    url = f"{API}/banners/{made.json()['id']}"
    assert client.put(url, json=banner(active=False), headers=admin).status_code == 200
    assert client.put(f"{API}/banners/none", json=banner(), headers=admin).status_code == 404
    assert client.get("/api/v1/banners").json() == {"items": []}
    listed = client.get(f"{API}/banners", headers=admin).json()
    assert len(listed["items"]) == 3 and "/reports" in listed["links"]


# -- content ---------------------------------------------------------------------------------------------------


def draft(client, admin, key, body, revision=0, lang="en", expect=200):
    data = {"body": body, "revision": revision}
    reply = client.put(f"{API}/content/{key}/{lang}", json=data, headers=admin)
    assert reply.status_code == expect, reply.text
    return reply.json()


def test_content_draft_publish_history_and_withdraw(client, admin, user):
    listed = client.get(f"{API}/content", headers=admin).json()["items"]
    assert {"help", "learn:dasha", "legal:terms"} <= {i["key"] for i in listed}
    assert not any("interpret" in i["key"] or "horoscope" in i["key"] for i in listed)
    assert client.get(f"{API}/content", headers=user).status_code == 403
    assert client.get(f"{API}/content/nothing/en", headers=admin).status_code == 404
    page = client.get(f"{API}/content/help/en", headers=admin).json()
    assert page["draft"] is None and page["history"] == [] and page["live"]["items"]
    url = f"{API}/content/help/en"
    body = {"items": [{"q": "New question?", "a": "New answer."}]}
    assert draft(client, admin, "help", body) == {"revision": 1}
    assert draft(client, admin, "help", body, revision=1) == {"revision": 2}
    draft(client, admin, "help", body, expect=409)  # someone else's draft is not overwritten
    assert client.get("/api/v1/help").json()["items"][0]["q"] != "New question?"  # a draft is not shown
    assert client.get(f"{API}/content", headers=admin).json()["items"][0]["drafts"] == "en"
    assert client.post(f"{url}/publish", json={"revision": 1}, headers=admin).status_code == 409
    assert client.post(f"{url}/withdraw", headers=admin).status_code == 409
    assert client.post(f"{url}/publish", json={"revision": 2}, headers=admin).json() == {"version": 1}
    assert client.post(f"{url}/publish", json={"revision": 2}, headers=admin).status_code == 409
    assert client.get("/api/v1/help").json() == body
    assert client.get("/api/v1/help?lang=mr").json()["items"][0]["q"] != "New question?"
    assert client.post(f"{url}/withdraw", headers=admin).status_code == 200
    assert client.get("/api/v1/help").json()["items"][0]["q"] != "New question?"
    page = client.get(url, headers=admin).json()
    assert [(v["version"], v["status"]) for v in page["history"]] == [(2, "withdrawn"), (1, "published")]
    with db.session() as s:
        actions = set(s.scalars(select(m.AuditLog.action)))
    assert {"content_draft", "content_publish", "content_withdraw"} <= actions


def test_content_keeps_the_draft_marking_and_takes_plain_text_only(client, admin):
    text = {"title": "Terms", "sections": [["Who", "{company_name} runs this."]], "draft": False, "draft_notice": ""}
    draft(client, admin, "legal:terms", text)
    url = f"{API}/content/legal:terms/en"
    client.post(f"{url}/publish", json={"revision": 1}, headers=admin)
    shown = client.get("/api/v1/legal/terms").json()
    assert shown["draft"] is True and "lawyer" in shown["notice"] and shown["title"] == "Terms"
    assert "{" not in shown["sections"][0]["text"]
    draft(client, admin, "learn:dasha", {"body": "# Edited\n\nText & more."})
    client.post(f"{API}/content/learn:dasha/en/publish", json={"revision": 1}, headers=admin)
    assert client.get("/api/v1/learn/dasha").json()["title"] == "Edited"
    assert "Edited" in [a["title"] for a in client.get("/api/v1/learn").json()["items"]]
    for key_, body, detail in (
        ("help", {"items": [{"q": "a?", "a": "<img src=x onerror=1>"}]}, "plainTextOnly"),
        ("learn:dasha", {"body": "# T\n\n[x](javascript:alert(1))"}, "plainTextOnly"),
        ("learn:dasha", {"body": "no heading"}, "badContent"),
        ("learn:dasha", {"body": "# T\n\nThis remedy cures cancer."}, "textRefused"),
        ("help", {"items": []}, "badContent"),
        ("help", {"items": [{"q": "only"}]}, "badContent"),
        ("help", {"items": [{"q": 1, "a": "x"}]}, "badContent"),
        ("help", {"items": "text"}, "badContent"),
        ("legal:terms", {"title": "T", "sections": []}, "badContent"),
        ("legal:terms", {"title": "T", "sections": [["h", "{secret.key}"]]}, "badContent"),
        ("legal:terms", {"title": "T", "sections": [["one"]]}, "badContent"),
    ):
        assert draft(client, admin, key_, body, expect=422)["detail"] == detail, body


def test_content_editor_starts_from_the_file_text(client, admin):
    for key_ in ("learn:dasha", "legal:terms"):
        assert client.get(f"{API}/content/{key_}/hi", headers=admin).json()["live"], key_


@needs_pg
@pytest.mark.parametrize("limits", [{"total_uses": 1}, {}])
def test_no_coupon_lock_is_held_while_the_gateway_is_asked(client, admin, monkeypatch, limits):
    coupons({"SLOW": {"paise_off": 100, **limits}})
    buyers = [sign_in(client, monkeypatch, f"b{i}@example.com") for i in range(2)]
    ready = [(who, profile(client, who), quote(client, who, coupon="SLOW")["id"]) for who in buyers]
    asked, release, answers = threading.Event(), threading.Event(), []
    create = gateway.Razorpay.create_order

    def slow(self, *args):
        if not asked.is_set():
            asked.set()
            assert release.wait(30)
        return create(self, *args)

    monkeypatch.setattr(gateway.Razorpay, "create_order", slow)

    def buy(who, pid, quote_id):
        body = {"report_id": "career", "profile_ids": [pid], "platform": "web", "coupon": "SLOW", "quote_id": quote_id}
        answers.append(client.post("/api/v1/reports/orders", json=body, headers={**who, **key()}).status_code)

    first = threading.Thread(target=buy, args=ready[0])
    first.start()
    assert asked.wait(30)
    second = threading.Thread(target=buy, args=ready[1])
    second.start()
    second.join(30)
    done = list(answers)
    release.set()
    first.join(30)
    assert done == [201]  # the second did not wait for the first one's gateway call
    assert answers == ([201, 422] if limits else [201, 201]) and count(m.Payment) == len(answers) - bool(limits)


@pytest.mark.parametrize("off", ["coupon", "module"])
def test_a_quote_does_not_outlive_a_coupon_switched_off(client, admin, user, off):
    coupons({"TEN": {"percent_off": 10, "gateway_offer_id": "offer_1"}})
    pid = profile(client, user)
    made = quote(client, user, coupon="TEN")["id"]
    if off == "coupon":
        assert client.put(f"{API}/coupons/TEN", json={"active": False}, headers=admin).status_code == 200
    else:
        switch(client, admin, "coupons", on=False)
    for pay_with in ("new_payment", "wallet"):
        reply = order(client, user, pid, coupon="TEN", quote_id=made, pay_with=pay_with, expect=422)
        assert reply["detail"] == "badCoupon"
    assert count(m.Payment) == 0


def test_a_revision_is_never_reused_after_a_publish(client, admin):
    url = f"{API}/content/help/en"
    body = {"items": [{"q": "a?", "a": "first"}]}
    seen = draft(client, admin, "help", body)["revision"]
    assert client.post(f"{url}/publish", json={"revision": seen}, headers=admin).status_code == 200
    later = draft(client, admin, "help", {"items": [{"q": "a?", "a": "unseen"}]})["revision"]
    assert later > seen
    assert client.post(f"{url}/publish", json={"revision": seen}, headers=admin).status_code == 409
    draft(client, admin, "help", body, revision=seen, expect=409)


def test_unstorable_text_and_times_are_refused_not_errors(client, admin):
    raw = {**admin, "content-type": "application/json"}
    content = '{"body": {"items": [{"q": "a", "a": "x\\ud800"}]}, "revision": 0}'
    assert client.put(f"{API}/content/help/en", content=content, headers=raw).status_code == 422
    for name in ("title", "body", "link"):
        text = json.dumps(banner(**{name: "x\ud800"}))
        assert client.post(f"{API}/banners", content=text, headers=raw).status_code == 422, name
    for when in ("9999-12-31T23:00:00-05:00", "0001-01-01T00:00:00+05:00", "9999-12-31T00:00:00Z"):
        assert client.post(f"{API}/banners", json=banner(ends_at=when), headers=admin).status_code == 422, when
        make(client, admin, 422, ends_at=when)
