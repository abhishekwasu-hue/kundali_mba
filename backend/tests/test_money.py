"""M3: ledger, payments, invoices, refunds, paid reports and subscriptions. No network: the fake gateway and a fake
store. Runs on PostgreSQL when MONEY_TEST_PG_URL (default: local database m3check) answers, else on SQLite; the
concurrency tests need PostgreSQL."""

import io
import itertools
import json
import os
import threading
import zipfile
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select, text
from sqlalchemy.exc import DBAPIError, IntegrityError

from backend.app import config, db, privacy, routes, security, worker
from backend.app.consult import billing as consult_billing
from backend.app.main import create_app
from backend.app.money import billing, core, events, gateway, invoices, ledger, reconcile, reports
from backend.app.money import models as m
from backend.tools import gen_openapi

ROOT = Path(__file__).resolve().parents[2]
PG_URL = os.environ.get("MONEY_TEST_PG_URL", "postgresql+pg8000://postgres:postgres@localhost:5432/m3check")
BIRTH = {"birth_date": "1989-03-23", "birth_time": "07:45", "place_name": "पुणे", "latitude": 18.52,
         "longitude": 73.86}  # fmt: skip


def _reachable() -> bool:
    try:
        engine = create_engine(PG_URL)
        with engine.connect():
            pass
        engine.dispose()
        return True
    except Exception:
        return False


HAS_PG = _reachable()
needs_pg = pytest.mark.skipif(not HAS_PG, reason="PostgreSQL is not available")
numbers = itertools.count(1)


class FakeStore:
    def __init__(self):
        self.purchases, self.acknowledged, self.external = {}, [], []
        self.fail_ack = self.fail_report = False

    def verify(self, product_id, token, subscription):
        if token not in self.purchases:
            raise gateway.BadSignature(token)
        return self.purchases[token]

    def acknowledge(self, product_id, token, consumable):
        if self.fail_ack:
            raise OSError("down")
        self.acknowledged.append((token, consumable))

    def parse_notification(self, headers, body):
        if headers.get("x-store") != "yes":
            raise gateway.BadSignature("store")
        return gateway.Event(**json.loads(body))

    def report_external(self, payment_id, amount):
        if self.fail_report:
            raise OSError("down")
        self.external.append(payment_id)

    def voided(self, since):
        return []

    def refund(self, order_id):
        pass


def _reset(url):
    engine = create_engine(url)
    db.Base.metadata.drop_all(engine)
    db.Base.metadata.create_all(engine)
    engine.dispose()


@pytest.fixture
def client(tmp_path, monkeypatch):
    for name, value in {
        "RUN_WORKER_IN_API": "false", "ADMIN_EMAILS": "owner@example.com", "PAYMENT_GATEWAY": "fake", "STAFF_TOTP": "0",
        "EXPORT_DIR": str(tmp_path / "exports"), "SELLER_GSTIN": "27AAAAA0000A1Z5", "SAC_CODE": "999799",
    }.items():  # fmt: skip
        monkeypatch.setenv(name, value)
    config.get_settings.cache_clear()
    security.limiter.clear()
    url = PG_URL if HAS_PG else f"sqlite:///{tmp_path}/money.db"
    _reset(url)
    factory = db.init_engine(url)
    with db.session() as s:
        for name in ("paid_reports", "subscriptions", "consult_chat"):
            s.add(db.FeatureFlag(name=name, enabled=True))
        s.commit()
    with TestClient(create_app()) as test_client:
        yield test_client
    factory.kw["bind"].dispose()
    config.get_settings.cache_clear()


@pytest.fixture
def store(monkeypatch):
    fake = FakeStore()
    monkeypatch.setitem(gateway.STORES, "play", fake)
    monkeypatch.setitem(gateway.STORES, "apple", fake)
    return fake


def key() -> dict:
    return {"Idempotency-Key": f"key-{next(numbers)}"}


def sign_in(client, monkeypatch, address="user@example.com", adult=True) -> dict:
    sent = []
    sender = type("Sender", (), {"send": lambda self, to, code: sent.append(code)})
    monkeypatch.setattr(routes, "get_sender", sender)
    assert client.post("/api/v1/auth/otp/request", json={"email": address}).status_code == 202
    reply = client.post("/api/v1/auth/otp/verify", json={"email": address, "code": sent[0]})
    headers = {"Authorization": f"Bearer {reply.json()['token']}"}
    if adult:
        client.patch("/api/v1/me", json={"age_confirmed": True}, headers=headers)
    return headers


def uid(client, headers) -> str:
    return client.get("/api/v1/me", headers=headers).json()["id"]


def profile(client, headers) -> str:
    client.post("/api/v1/me/consents", json={"purpose": "storage", "version": "1"}, headers=headers)
    reply = client.post("/api/v1/profiles", json={"name": "स्नेहा पाटील", "birth": BIRTH}, headers=headers)
    return reply.json()["id"]


@pytest.fixture
def admin(client, monkeypatch):
    headers = sign_in(client, monkeypatch, "owner@example.com")
    for kind, item, price in (("report", "career", 19900), ("report", "questions", 29900),
                              ("plan", "monthly", 9900)):  # fmt: skip
        body = {"kind": kind, "id": item, "price_paise": price}
        assert client.put("/api/v1/admin/billing/prices", json=body, headers=headers).status_code == 200
    return headers


@pytest.fixture
def user(client, monkeypatch, admin):
    return sign_in(client, monkeypatch)


def coupons(rules: dict) -> None:
    """Coupons as an admin would have made them, and the module switched on."""
    with db.session() as s:
        s.merge(db.FeatureFlag(name="coupons", enabled=True))
        for code, rule in rules.items():
            rule = {"percent_off": 0, "paise_off": 0, "products": "report,subscription", **rule}
            s.add(m.Coupon(code=code, created_by="test", **rule))
        s.commit()


def use_files(monkeypatch, tmp_path, billing_patch=None, reports_patch=None):
    """Copies of the two config files with changes."""
    import yaml

    for name, patch, variable in (("billing", billing_patch, "BILLING_FILE"),
                                  ("reports", reports_patch, "REPORTS_FILE")):  # fmt: skip
        data = yaml.safe_load((ROOT / "config" / f"{name}.yaml").read_text(encoding="utf-8"))
        if patch:
            patch(data)
        path = tmp_path / f"{name}-{next(numbers)}.yaml"
        path.write_text(yaml.safe_dump(data), encoding="utf-8")
        monkeypatch.setenv(variable, str(path))
    config.get_settings.cache_clear()


def hook(client, event, payload, event_id=None, expect=200, signature=None):
    body = json.dumps({"event": event, "payload": {k: {"entity": v} for k, v in payload.items()}}).encode()
    signature = signature if signature is not None else gateway.get_gateway().sign(body)
    headers = {"x-razorpay-signature": signature, "x-razorpay-event-id": event_id or f"evt{next(numbers)}"}
    reply = client.post("/api/v1/webhooks/razorpay", content=body, headers=headers)
    assert reply.status_code == expect, reply.text
    settle()  # what the worker does next
    return reply.json()


def captured(client, intent, payment_id=None, **kwargs):
    payment = {"id": payment_id or f"pay_{next(numbers)}", "order_id": intent["gateway"]["order_id"],
               "amount": intent["amount_paise"], "currency": "INR"}  # fmt: skip
    hook(client, "payment.captured", {"payment": payment}, **kwargs)
    return payment["id"]


def order(client, user, profile_id, report="career", expect=201, headers=None, **body):
    body = {"report_id": report, "profile_ids": [profile_id], "platform": "web", "lang": "en", **body}
    reply = client.post("/api/v1/reports/orders", json=body, headers={**user, **(headers or key())})
    assert reply.status_code == expect, reply.text
    return reply.json()


def recharge(client, user, amount=50000, platform="web", pay=True, **quote_body):
    body = {"product": "wallet_recharge", "amount_paise": amount, "platform": platform, **quote_body}
    quote = client.post("/api/v1/quotes", json=body, headers=user)
    assert quote.status_code == 201, quote.text
    reply = client.post("/api/v1/me/wallet/recharges", json={"quote_id": quote.json()["id"]},
                        headers={**user, **key()})  # fmt: skip
    assert reply.status_code == 201, reply.text
    intent = reply.json()
    if pay:
        intent["pay_id"] = captured(client, intent)
    return intent


def refund(client, admin, payment_id, amount, expect=201, headers=None):
    body = {"payment_id": payment_id, "amount_paise": amount, "reason": "asked by the user"}
    reply = client.post("/api/v1/admin/refunds", json=body, headers={**admin, **(headers or key())})
    assert reply.status_code == expect, reply.text
    return reply.json()


def balance(client, user) -> int:
    return client.get("/api/v1/me/wallet", headers=user).json()["balance_paise"]


def alerts() -> set[str]:
    with db.session() as s:
        return set(s.scalars(select(m.ReconciliationAlert.code)))


def count(model, *where) -> int:
    with db.session() as s:
        return s.scalar(select(func.count()).select_from(model).where(*where))


def books_agree() -> None:
    with db.session() as s:
        # payout rows are stamped by the movable consult clock, their events by the real one: the earlier of the
        # two never calls a fresh payout "stuck", whichever side of the real date the test clock stands
        assert list(reconcile._problems(s, min(db.now(), consult_billing.clock()))) == []


# -- router, tax, config -------------------------------------------------------------------------------------


def test_router_and_tax():
    import yaml

    settings = yaml.safe_load((ROOT / "config" / "billing.yaml").read_text(encoding="utf-8"))

    def path(platform, product, country="IN", table=settings):
        return billing.route(platform, country, product, table)

    assert path("web", "report") == ("gateway", False)
    assert path("android", "report") == ("play", False)
    assert path("ios", "subscription").path == "storekit"
    assert path("android", "realtime_session").path == "play"  # as the wallet recharge row
    assert path("ios", "realtime_session").path == "gateway"
    assert path("android", "physical_good").path == "gateway"
    assert path("windows", "report").path == "blocked" and path("web", "nothing").path == "blocked"
    on = {**settings, "play_user_choice": True}
    assert path("android", "report", table=on).user_choice and not path("android", "report", "US", on).user_choice
    for platform, product, wrong in (("android", "physical_good", "play"), ("ios", "report", "gateway"),
                                     ("web", "report", "play"), ("android", "report", "storekit"),
                                     ("web", "report", "wallet_recharge")):  # fmt: skip
        assert path(platform, product, table={"routes": {product: {platform: wrong}}}).path == "blocked"
    assert billing.tax_of(11800, 1800, True) == (10000, 1800, 11800)
    assert billing.tax_of(10000, 1800, False) == (10000, 1800, 11800)
    assert billing.tax_of(100, 1800, True) == (85, 15, 100)


def test_financial_year_runs_april_to_march_in_india():
    assert invoices.financial_year(datetime(2027, 3, 31, 18, 29)) == "26-27"
    assert invoices.financial_year(datetime(2027, 3, 31, 18, 30)) == "27-28"


def test_providers_refuse_unless_configured(monkeypatch):
    def cleared(**values):
        for name, value in values.items():
            monkeypatch.setenv(name, value)
        config.get_settings.cache_clear()

    cleared(PAYMENT_GATEWAY="")
    with pytest.raises(gateway.NotConfigured):
        gateway.get_gateway()
    cleared(PAYMENT_GATEWAY="fake", APP_ENV="production", SECRET_KEY="s", DATA_ENCRYPTION_KEY="d")
    with pytest.raises(gateway.NotConfigured):
        gateway.get_gateway()
    cleared(PAYMENT_GATEWAY="razorpay", APP_ENV="development", RAZORPAY_KEY_ID="rzp_test_x",
            RAZORPAY_KEY_SECRET="s", RAZORPAY_WEBHOOK_SECRET="w")  # fmt: skip
    assert gateway.get_gateway().key_id == "rzp_test_x"
    with pytest.raises(gateway.NotConfigured):
        gateway.get_store("play")
    config.get_settings.cache_clear()


def test_razorpay_requests_have_the_expected_shape(monkeypatch):
    seen = []

    class Reply(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    def open_(request, timeout):
        seen.append((request.get_method(), request.full_url, request.data, dict(request.header_items())))
        return Reply(b'{"id": "x_1", "status": "paid"}')

    monkeypatch.setattr(gateway.urllib.request, "urlopen", open_)
    rzp = gateway.Razorpay("rzp_test_x", "secret", "hook")
    assert rzp.create_order(100, "INR", "r") == "x_1" and rzp.create_subscription("plan_1", 12) == "x_1"
    rzp.cancel_subscription("sub_1")
    assert rzp.refund("pay_1", 50, "rf1") == ("x_1", "paid") and rzp.order_status("order_1") == "paid"
    assert rzp.refund_status("rf1") == "paid"
    seen.pop()
    assert [s[0] for s in seen] == ["POST", "POST", "POST", "POST", "GET"]
    assert seen[0][1] == "https://api.razorpay.com/v1/orders" and json.loads(seen[0][2])["amount"] == 100
    assert seen[3][3]["X-refund-idempotency"] == "rf1"
    for code, error in ((400, gateway.Rejected), (500, gateway.urllib.error.HTTPError),
                        (429, gateway.urllib.error.HTTPError)):  # fmt: skip

        def fail(request, timeout, code=code):
            raise gateway.urllib.error.HTTPError(request.full_url, code, "no", {}, None)

        monkeypatch.setattr(gateway.urllib.request, "urlopen", fail)
        with pytest.raises(error):
            rzp.order_status("o")


def test_ledger_refuses_bad_transactions(client):
    with db.session() as s:
        for entries in ([], [("a", 1)], [("a", 0), ("b", 0)], [("a", 1.5), ("b", -1.5)]):
            with pytest.raises(ledger.LedgerError):
                ledger.post(s, entries, "x")
        with pytest.raises(ledger.LedgerError):
            ledger.system_account(s, "elsewhere")
        with pytest.raises(ledger.LedgerError):
            ledger.move_user(s, "u1", -1, "revenue", "x")
        with pytest.raises(ledger.LedgerError):
            ledger.spend(s, "u1", 0, "report", "web", "t")
    assert not ledger.may_buy("gateway_web", "physical_good", "web")
    assert ledger.may_buy("promo", "realtime_session", "ios") and not ledger.may_buy("promo", "report", "web")
    assert not ledger.may_buy("gateway_app", "report", "web") and ledger.may_buy("play", "report", "android")
    assert not ledger.may_buy("play", "report", "ios") and not ledger.may_buy("gateway_web", "report", "ios")


# -- gates ---------------------------------------------------------------------------------------------------


def test_flags_stop_new_purchases_but_never_history_or_webhooks(client, monkeypatch, user):
    with db.session() as s:
        for row in s.scalars(select(db.FeatureFlag)):
            row.enabled = False
        s.commit()
    for product in ("report", "subscription", "wallet_recharge"):
        body = {"product": product, "platform": "web", "product_id": "career", "amount_paise": 20000}
        assert client.post("/api/v1/quotes", json=body, headers=user).json()["detail"] == "featureOff"
    assert client.get("/api/v1/reports/catalogue").status_code == 404
    assert client.get("/api/v1/plans").status_code == 404
    for path in ("/me/invoices", "/reports/orders", "/me/subscription", "/me/wallet"):
        assert client.get("/api/v1" + path, headers=user).status_code == 200, path
    assert client.post("/api/v1/me/subscription/cancel", headers=user).status_code == 404
    hook(client, "payment.captured", {"payment": {"id": "p", "order_id": "order_none", "amount": 1}})
    assert "unknownOrder" in alerts()


def test_buyers_must_be_signed_in_adults(client, monkeypatch, admin):
    guest = {"Authorization": "Bearer " + client.post("/api/v1/auth/guest").json()["token"]}
    child = sign_in(client, monkeypatch, "child@example.com", adult=False)
    quote = {"product": "report", "product_id": "career", "platform": "web"}
    for headers, code in ((guest, "signInFirst"), (child, "ageNeeded")):
        for path, body in (("/quotes", quote), ("/subscriptions", {"plan_id": "monthly", "platform": "web"}),
                           ("/reports/orders", {"report_id": "career", "profile_ids": ["x"], "platform": "web"}),
                           ("/me/wallet/recharges", {"quote_id": "x"}),
                           ("/payments/play/verify", {"payment_id": "x", "purchase_token": "12345678"})):  # fmt: skip
            reply = client.post("/api/v1" + path, json=body, headers={**headers, **key()})
            assert (reply.status_code, reply.json()["detail"]) == (403, code), path


def test_catalogue_quotes_and_coupons(client, monkeypatch, user, tmp_path):
    items = {i["id"]: i for i in client.get("/api/v1/reports/catalogue").json()["items"]}
    assert items["career"]["on_sale"] and not items["family"]["on_sale"]
    assert client.get("/api/v1/plans").json()["items"][0]["price_paise"] == 9900

    def ask(expect=201, **body):
        body = {"product": "report", "product_id": "career", "platform": "web", **body}
        reply = client.post("/api/v1/quotes", json=body, headers=user)
        assert reply.status_code == expect, reply.text
        return reply.json()

    assert ask()["total_paise"] == 19900 and ask()["tax_paise"] == 3036
    ask(404, product_id="nothing")
    assert ask(409, product_id="family")["detail"] == "priceUnavailable"
    ask(422, product="wallet_recharge", amount_paise=5)
    ask(422, product="wallet_recharge")
    assert ask(422, coupon="NO")["detail"] == "badCoupon"

    coupons({
        "TEN": {"percent_off": 10, "uses_per_user": 1}, "FLAT": {"paise_off": 100000},
        "OLD": {"percent_off": 10, "ends_at": datetime(2020, 1, 1)},
        "SUBS": {"percent_off": 10, "products": "subscription"},
    })  # fmt: skip
    assert ask(coupon="TEN")["discount_paise"] == 1990 and ask(coupon="FLAT")["total_paise"] == 100
    for code in ("OLD", "SUBS"):
        ask(422, coupon=code)
    ask(422, product="wallet_recharge", amount_paise=20000, coupon="TEN")
    pid = profile(client, user)
    captured(client, order(client, user, pid, coupon="TEN")["payment"])
    ask(422, coupon="TEN")


# -- paid reports ----------------------------------------------------------------------------------------------


def test_report_order_paid_once_written_invoiced_and_printed(client, user, monkeypatch):
    pid = profile(client, user)
    idem = key()
    first = order(client, user, pid, headers=idem)
    assert order(client, user, pid, headers=idem) == first and count(m.Payment) == 1
    assert order(client, user, pid, "questions", 422, idem, questions=[{"text": "Job?"}])["detail"] == \
        "idempotencyKeyReused"  # fmt: skip
    body = {"report_id": "career", "profile_ids": [pid], "platform": "web"}
    assert client.post("/api/v1/reports/orders", json=body, headers=user).json()["detail"] == "idempotencyKeyNeeded"
    order_id = first["order"]["id"]
    assert first["order"]["status"] == "awaiting_payment"
    assert client.get(f"/api/v1/reports/orders/{order_id}/pdf", headers=user).json()["detail"] == "reportNotReady"
    intent = first["payment"]
    # a wrong signature, a wrong amount: nothing is granted
    hook(client, "payment.captured", {"payment": {"id": "p1", "order_id": "x"}}, signature="bad", expect=400)
    hook(client, "payment.captured", {"payment": {"id": "p1", "order_id": intent["gateway"]["order_id"],
                                                  "amount": 1, "currency": "INR"}})  # fmt: skip
    assert "amountMismatch" in alerts()
    hook(client, "payment.failed", {"payment": {"id": "p0", "order_id": intent["gateway"]["order_id"]}})
    pay_id = captured(client, intent, event_id="same")
    payment = {"id": pay_id, "order_id": intent["gateway"]["order_id"], "amount": 19900, "currency": "INR"}
    assert hook(client, "payment.captured", {"payment": payment}, "same")["duplicate"]
    hook(client, "order.paid", {"payment": payment})  # another event for the same money
    hook(client, "payment.failed", {"payment": payment})
    captured(client, intent, "pay_other")
    assert "duplicatePayment" in alerts() and count(m.Invoice) == 1 and count(m.WebhookEvent) == 6
    hook(client, "payment.captured", {"payment": {**payment, "invoice_id": "inv_1"}})  # a subscription's own
    hook(client, "something.else", {})
    with db.session() as s:
        assert reports.run_one(s)
        assert not reports.run_one(s)
    assert client.get(f"/api/v1/reports/orders/{order_id}", headers=user).json()["status"] == "ready"
    pdf = client.get(f"/api/v1/reports/orders/{order_id}/pdf", headers=user)
    assert pdf.content.startswith(b"%PDF") and "_Kundli_en" in pdf.headers["content-disposition"]
    with db.session() as s:
        document = security.decrypt(s.get(m.ReportOrder, order_id).document_enc)
    assert {x["id"] for x in document["sections"]} == {
        "personality", "career", "money", "learning", "coming_years", "closing"}  # fmt: skip
    invoice = client.get("/api/v1/me/invoices", headers=user).json()["items"][0]
    assert invoice["number"].startswith("KM/") and invoice["number"].endswith("/000001")
    assert len(invoice["number"]) <= 16
    assert invoice["taxable_paise"] + invoice["tax_paise"] == 19900 and invoice["gstin"] == "27AAAAA0000A1Z5"
    assert invoice["buyer"]["email"] == "user@example.com"
    assert client.get(f"/api/v1/me/invoices/{invoice['id']}", headers=user).json() == invoice
    other = sign_in(client, monkeypatch, "other@example.com")
    for path in (f"/me/invoices/{invoice['id']}", f"/reports/orders/{order_id}", f"/reports/orders?cursor={order_id}"):
        assert client.get("/api/v1" + path, headers=other).status_code == 404
    order(client, other, pid, expect=404)
    books_agree()


def test_report_order_checks_and_quotes(client, user):
    pid = profile(client, user)
    order(client, user, pid, "nothing", 404)
    order(client, user, pid, questions=[{"text": "Job?"}], expect=422)
    assert order(client, user, pid, "questions", 422)["detail"] == "questionNeeded"
    order(client, user, pid, "family", 409)
    quote = client.post("/api/v1/quotes", json={"product": "report", "product_id": "career", "platform": "web"},
                        headers=user).json()  # fmt: skip
    order(client, user, pid, "questions", 404, quote_id=quote["id"], questions=[{"text": "Job?"}])
    assert order(client, user, pid, quote_id=quote["id"])["quote"]["id"] == quote["id"]
    assert order(client, user, pid, quote_id=quote["id"], expect=409)["detail"] == "quoteExpired"
    first = client.get("/api/v1/reports/orders?limit=1", headers=user).json()
    order(client, user, pid)
    page = client.get("/api/v1/reports/orders?limit=1", headers=user).json()
    rest = client.get(f"/api/v1/reports/orders?cursor={page['next_cursor']}", headers=user).json()
    assert [i["id"] for i in rest["items"]] == [first["items"][0]["id"]] and rest["next_cursor"] is None


def test_questions_report_and_failures(client, user, monkeypatch):
    pid = profile(client, user)
    made = order(client, user, pid, "questions", questions=[{"text": "Will my job change?"}])
    captured(client, made["payment"])
    with monkeypatch.context() as patch:
        patch.setattr(reports, "compose", lambda *a: 1 / 0)
        at = db.now()
        for attempt in range(reports.MAX_ATTEMPTS):
            with db.session() as s:
                assert reports.run_one(s, at + timedelta(hours=attempt))
    assert client.get(f"/api/v1/reports/orders/{made['order']['id']}", headers=user).json()["status"] == "failed"
    assert "reportFailed" in alerts()
    again = order(client, user, pid, "questions", questions=[{"text": "Will my job change?"}])
    captured(client, again["payment"])
    with db.session() as s:
        assert reports.run_one(s)
        sections = security.decrypt(s.get(m.ReportOrder, again["order"]["id"]).document_enc)["sections"]
    assert "question_1" in [x["id"] for x in sections]
    # a refund that arrives while the report is being written wins
    third = order(client, user, pid)
    captured(client, third["payment"])
    real = reports.compose

    def refunded_meanwhile(*args):
        with db.session() as s:
            s.get(m.ReportOrder, third["order"]["id"]).status = "refunded"
            s.commit()
        return real(*args)

    monkeypatch.setattr(reports, "compose", refunded_meanwhile)
    with db.session() as s:
        assert reports.run_one(s)
        assert s.get(m.ReportOrder, third["order"]["id"], populate_existing=True).document_enc is None
    monkeypatch.setattr(reports, "compose", lambda *a: 1 / 0)
    fourth = order(client, user, pid)
    captured(client, fourth["payment"])

    def gone(*args):
        with db.session() as s:
            s.get(m.ReportOrder, fourth["order"]["id"]).status = "refunded"
            s.commit()
        raise RuntimeError

    monkeypatch.setattr(reports, "compose", gone)
    with db.session() as s:
        assert reports.run_one(s)


# -- wallet ------------------------------------------------------------------------------------------------


def test_wallet_history_lists_only_the_persons_own_movements(client, user, admin, trusted_web, monkeypatch):
    path = "/api/v1/me/wallet/history"
    assert client.get(path, headers=user).json() == {"items": [], "next_cursor": None}
    recharge(client, user, amount=50000)
    order(client, user, profile(client, user), pay_with="wallet")
    items = client.get(path, headers=user).json()["items"]
    assert [(x["kind"], x["amount_paise"]) for x in items] == [("spend", -19900), ("recharge", 50000)]
    assert items[0]["at"].endswith("Z")
    first = client.get(path, params={"limit": 1}, headers=user).json()
    assert first["items"] == items[:1] and first["next_cursor"] == items[0]["id"]
    rest = client.get(path, params={"limit": 1, "cursor": first["next_cursor"]}, headers=user).json()
    assert rest == {"items": items[1:], "next_cursor": None}
    other = sign_in(client, monkeypatch, "other@example.com")
    assert client.get(path, headers=other).json()["items"] == []
    assert client.get(path).status_code == 401


def test_wallet_recharge_spend_and_lot_rules(client, user, admin, trusted_web):
    assert balance(client, user) == 0
    recharge(client, user, 30000, platform="ios")
    pid = profile(client, user)
    assert order(client, user, pid, pay_with="wallet", expect=409)["detail"] == "walletBalanceLow"
    web = recharge(client, user, 30000)
    assert order(client, user, pid, pay_with="wallet", platform="ios", expect=409)
    made = order(client, user, pid, pay_with="wallet")
    assert made["payment"]["path"] == "wallet" and made["order"]["status"] == "queued"
    assert balance(client, user) == 60000 - 19900 and count(m.Invoice) == 2
    assert client.get(f"/api/v1/reports/orders/{made['order']['id']}", headers=user).json()["status"] == "queued"
    lots = {x["funding"]: x["remaining_paise"] for x in client.get("/api/v1/me/wallet", headers=user).json()["lots"]}
    assert lots == {"gateway_app": 30000, "gateway_web": 10100}
    # a refund of a wallet purchase goes back to the lot it came from
    refund(client, admin, made["payment"]["payment_id"], 19900)
    lots = {x["funding"]: x["remaining_paise"] for x in client.get("/api/v1/me/wallet", headers=user).json()["lots"]}
    assert lots == {"gateway_app": 30000, "gateway_web": 30000}
    assert client.get(f"/api/v1/reports/orders/{made['order']['id']}", headers=user).json()["status"] == "refunded"
    # to source: no more than what remains in the recharge's lot
    order(client, user, pid, pay_with="wallet")
    with db.session() as s:
        payment_id = s.scalar(select(m.Payment.id).where(m.Payment.provider_payment_id == web["pay_id"]))
    assert refund(client, admin, payment_id, 30000, 409)["detail"] == "refundTooLarge"
    assert refund(client, admin, payment_id, 10100)["status"] == "done"
    assert balance(client, user) == 30000
    books_agree()


def test_adjustments_have_caps_an_audit_trail_and_roles(client, user, admin, monkeypatch):
    who = uid(client, user)

    def adjust(amount, expect=201, headers=admin, idem=None, target=who):
        body = {"user_id": target, "amount_paise": amount, "reason": "goodwill"}
        reply = client.post("/api/v1/admin/adjustments", json=body, headers={**headers, **(idem or key())})
        assert reply.status_code == expect, reply.text
        return reply.json()

    adjust(100, 403, headers=user)
    same = key()
    assert adjust(5000, idem=same) == adjust(5000, idem=same) and balance(client, user) == 5000
    for amount in (0, 100001, -100001):
        adjust(amount, 409)
    adjust(100, 404, target="nobody")
    visitor = {"Authorization": "Bearer " + client.post("/api/v1/auth/guest").json()["token"]}
    adjust(100, 404, target=uid(client, visitor))
    assert adjust(-9000, 409)["detail"] == "walletBalanceLow"
    adjust(-2000)
    assert balance(client, user) == 3000
    for _ in range(4):
        adjust(100000)
    adjust(100000, 409)  # the daily cap
    assert count(m.AuditLog, m.AuditLog.action == "adjustment") == 6
    with db.session() as s:
        s.add(db.UserRole(user_id=who, role="finance"))
        s.commit()
    staff = sign_in(client, monkeypatch)
    assert client.get("/api/v1/admin/reconciliation", headers=staff).status_code == 200
    assert client.get("/api/v1/admin/billing", headers=staff).status_code == 403
    books_agree()


def test_admin_billing_table_is_editable_and_logged(client, admin, user):
    def put(path, body, expect=200):
        reply = client.put("/api/v1/admin/billing/" + path, json=body, headers=admin)
        assert reply.status_code == expect, reply.text
        return reply.json()

    route = {"product_type": "report", "platform": "web", "path": "blocked"}
    assert put("routes", route)["routes"]["report"]["web"] == "blocked"
    assert put("routes", {**route, "path": "gateway"})["routes"]["report"]["web"] == "gateway"
    put("routes", {**route, "platform": "ios", "path": "gateway"}, 422)
    put("routes", {**route, "product_type": "nothing"}, 422)
    assert put("user-choice", {"play_user_choice": True})["play_user_choice"]
    put("prices", {"kind": "plan", "id": "nothing", "price_paise": 500}, 404)
    assert count(m.AuditLog, m.AuditLog.action == "setting") >= 6
    put("routes", route)
    pid = profile(client, user)
    assert order(client, user, pid, expect=409)["detail"] == "paymentPathBlocked"


def test_purchase_needs_a_configured_gateway(client, user, monkeypatch):
    pid = profile(client, user)
    monkeypatch.setenv("PAYMENT_GATEWAY", "")
    config.get_settings.cache_clear()
    assert order(client, user, pid, expect=503)["detail"] == "paymentsUnavailable"
    assert order(client, user, pid, platform="android", expect=503)["detail"] == "paymentsUnavailable"
    assert count(m.Payment) == 0 and count(m.IdempotencyKey) == 0
    assert client.post("/api/v1/webhooks/razorpay", content=b"{}").status_code == 503
    assert client.post("/api/v1/webhooks/play", content=b"{}").status_code == 503
    assert client.post("/api/v1/webhooks/razorpay", content=b"x" * 33000).status_code == 413
    assert client.post("/api/v1/webhooks/razorpay", content=iter([b"x" * 33000])).status_code == 413  # chunked
    body = {"payment_id": "x", "purchase_token": "12345678"}
    assert client.post("/api/v1/payments/play/verify", json=body, headers=user).status_code == 503


# -- refunds -----------------------------------------------------------------------------------------------


def test_refunds_are_capped_idempotent_and_make_credit_notes(client, user, admin, monkeypatch):
    pid = profile(client, user)
    made = order(client, user, pid)
    payment_id = made["payment"]["payment_id"]
    refund(client, admin, payment_id, 100, 409)  # not paid yet
    captured(client, made["payment"])
    refund(client, user, payment_id, 100, 403)
    refund(client, admin, "nothing", 100, 404)
    idem = key()
    first = refund(client, admin, payment_id, 9999, headers=idem)
    assert refund(client, admin, payment_id, 9999, headers=idem) == first and count(m.Refund) == 1
    assert first["status"] == "done" and first["credit_note"].startswith("CN/")
    assert refund(client, admin, payment_id, 9902, 409)["detail"] == "refundTooLarge"
    second = refund(client, admin, payment_id, 9901)
    assert second["credit_note"].endswith("/000002")
    invoice = client.get("/api/v1/me/invoices", headers=user).json()["items"][0]
    for field in ("total_paise", "tax_paise", "taxable_paise"):
        assert sum(n[field] for n in invoice["credit_notes"]) == invoice[field]
    with db.session() as s:
        assert s.get(m.Payment, payment_id).status == "refunded"
        assert s.get(m.ReportOrder, made["order"]["id"]).status == "refunded"
        with pytest.raises(ValueError, match="cannot go"):
            core.set_status(s, s.get(m.Payment, payment_id), "paid")
    books_agree()


def test_refund_outcomes_pending_rejected_unknown_and_from_outside(client, user, admin, monkeypatch):
    pay = recharge(client, user, 40000)
    payment_id = pay["payment_id"]

    def answer(result):
        def refund_(self, payment, amount, idem):
            if isinstance(result, Exception):
                raise result
            return result

        monkeypatch.setattr(gateway.Razorpay, "refund", refund_)

    answer(gateway.Rejected("400"))
    assert refund(client, admin, payment_id, 1000)["status"] == "failed" and balance(client, user) == 40000
    answer(("rf_wait", "pending"))
    assert refund(client, admin, payment_id, 2000)["status"] == "pending" and balance(client, user) == 38000
    hook(client, "refund.processed", {"refund": {"id": "rf_wait", "payment_id": pay["pay_id"], "amount": 2000}})
    hook(client, "refund.processed", {"refund": {"id": "rf_wait", "payment_id": pay["pay_id"], "amount": 2000}})
    answer(OSError("timeout"))
    idem = key()
    lost = refund(client, admin, payment_id, 3000, headers=idem)
    assert lost["status"] == "pending"
    with db.session() as s:  # reconciliation sees it after a day
        assert ("refundPending", lost["refund_id"]) in list(reconcile._problems(s, db.now() + timedelta(days=2)))
    hook(client, "refund.processed", {"refund": {"id": "rf_lost", "payment_id": pay["pay_id"], "amount": 3000}})
    assert refund(client, admin, payment_id, 3000, headers=idem)["status"] == "done" and count(m.Refund) == 3
    # made in the provider's dashboard
    hook(client, "refund.processed", {"refund": {"id": "rf_dash", "payment_id": pay["pay_id"], "amount": 5000}})
    assert balance(client, user) == 30000
    hook(client, "refund.processed", {"refund": {"id": "rf_big", "payment_id": pay["pay_id"], "amount": 99999}})
    assert "refundTooLarge" in alerts()
    hook(client, "refund.processed", {"refund": {"id": "rf_early", "payment_id": "pay_unknown", "amount": 1}},
         "early", expect=409)  # fmt: skip
    with db.session() as s:
        row = s.scalar(select(m.WebhookEvent).where(m.WebhookEvent.event_id == "early"))
        assert row.processed_at is None
    books_agree()


def test_outside_refund_of_spent_credit_is_recorded_with_an_alert(client, user, trusted_web):
    pay = recharge(client, user, 20000)
    pid = profile(client, user)
    order(client, user, pid, pay_with="wallet")
    hook(client, "refund.processed", {"refund": {"id": "r1", "payment_id": pay["pay_id"], "amount": 20000}})
    assert "refundExceedsCredit" in alerts() and balance(client, user) == 0
    books_agree()
    used = recharge(client, user, 20000)
    with db.session() as s:
        ledger.spend(s, uid(client, user), 20000, "realtime_session", "web", txn_id="session1")
        s.commit()
    hook(client, "refund.processed", {"refund": {"id": "r2", "payment_id": used["pay_id"], "amount": 20000}})
    assert balance(client, user) == 0
    books_agree()


# -- stores ------------------------------------------------------------------------------------------------


def trust(data):
    data["trust_web_platform"] = True


@pytest.fixture
def trusted_web(monkeypatch, tmp_path):
    use_files(monkeypatch, tmp_path, trust)


def with_store_ids(monkeypatch, tmp_path):
    def reports_(data):
        data["reports"]["career"] |= {"play_product_id": "career_play", "apple_product_id": "career_ios"}

    def billing_(data):
        data["plans"]["monthly"] |= {"play_product_id": "m_play", "play_base_plan_id": "bp",
                                     "apple_product_id": "m_ios", "gateway_plan_id": "plan_9900"}  # fmt: skip
        data["wallet"]["store_products"] = {"20000": {"play_product_id": "w200"}}

    use_files(monkeypatch, tmp_path, billing_, reports_)


def test_play_and_apple_purchases_are_verified_on_the_server(client, user, store, monkeypatch, tmp_path):
    pid = profile(client, user)
    assert order(client, user, pid, platform="android", expect=409)["detail"] == "priceUnavailable"
    with_store_ids(monkeypatch, tmp_path)
    for platform, provider, field, product in (("android", "play", "purchase_token", "career_play"),
                                               ("ios", "apple", "signed_transaction", "career_ios")):  # fmt: skip
        intent = order(client, user, pid, platform=platform)["payment"]
        assert intent["store"] == {"product_id": product, "account_id": intent["payment_id"]}
        token = f"token-{provider}-1"

        def verify(expect=200, payment=intent["payment_id"], token=token, provider=provider, field=field):
            reply = client.post(f"/api/v1/payments/{provider}/verify",
                                json={"payment_id": payment, field: token}, headers=user)  # fmt: skip
            assert reply.status_code == expect, reply.text
            return reply.json()

        verify(422)  # unknown token
        store.purchases[token] = gateway.StorePurchase("tx-" + provider, product, "someone-else")
        verify(422)
        store.purchases[token] = gateway.StorePurchase("tx-" + provider, product, intent["payment_id"], "pending")
        verify(409)  # not paid yet
        verify(404, payment="nothing")
        store.purchases[token] = gateway.StorePurchase("tx-" + provider, product, intent["payment_id"])
        store.fail_ack = True
        verify(503)
        store.fail_ack = False
        assert verify()["status"] == "paid" and verify()["status"] == "paid"
        store.purchases["token-twice"] = gateway.StorePurchase("tx2-" + provider, product, intent["payment_id"])
        verify(409, token="token-twice")
        second = order(client, user, pid, platform=platform)["payment"]
        store.purchases["token-again"] = gateway.StorePurchase("tx-" + provider, product, second["payment_id"])
        verify(409, second["payment_id"], "token-again")
    assert count(m.Invoice) == 2 and ("token-play-1", True) in store.acknowledged
    with db.session() as s:
        store_payment = s.scalar(select(m.Payment).where(m.Payment.provider == "play", m.Payment.status == "paid"))
    admin = sign_in(client, monkeypatch, "owner@example.com")
    assert refund(client, admin, store_payment.id, 100, 409)["detail"] == "storeRefundOnly"
    # a voided purchase arrives as a store notification
    event = {"event_id": "n1", "type": "refunded", "payment_ref": "tx-play", "refund_ref": "v1", "amount_paise": 19900}
    body = json.dumps(event).encode()
    assert client.post("/api/v1/webhooks/play", content=body).status_code == 400
    assert client.post("/api/v1/webhooks/play", content=b"[]", headers={"x-store": "yes"}).status_code == 400
    assert client.post("/api/v1/webhooks/play", content=body, headers={"x-store": "yes"}).status_code == 200
    with db.session() as s:
        assert s.get(m.Payment, store_payment.id).status == "refunded"
    books_agree()


def test_store_wallet_recharge_and_user_choice(client, user, admin, store, monkeypatch, tmp_path):
    with_store_ids(monkeypatch, tmp_path)
    intent = recharge(client, user, 20000, platform="android", pay=False)
    store.purchases["wallet-token"] = gateway.StorePurchase("tx-w", "w200", intent["payment_id"])
    body = {"payment_id": intent["payment_id"], "purchase_token": "wallet-token"}
    assert client.post("/api/v1/payments/play/verify", json=body, headers=user).status_code == 200
    assert client.get("/api/v1/me/wallet", headers=user).json()["lots"][0]["funding"] == "play"
    client.put("/api/v1/admin/billing/user-choice", json={"play_user_choice": True}, headers=admin)
    recharge(client, user, 30000, platform="android", alternative_billing=True)
    assert len(store.external) == 1
    store.fail_report = True
    recharge(client, user, 30000, platform="android", alternative_billing=True)
    assert "externalNotReported" in alerts()
    books_agree()


# -- subscriptions ---------------------------------------------------------------------------------------------


def subscribe(client, user, expect=201, platform="web", idem=None, **body):
    body = {"plan_id": "monthly", "platform": platform, **body}
    reply = client.post("/api/v1/subscriptions", json=body, headers={**user, **(idem or key())})
    assert reply.status_code == expect, reply.text
    return reply.json()


def mine(client, user):
    return client.get("/api/v1/me/subscription", headers=user).json()


def charged(client, sub, pay_id, amount=9900, end=None, expect=200):
    hook(client, "subscription.charged", {
        "subscription": {"id": sub["payment"]["gateway"]["subscription_id"], "current_end": end},
        "payment": {"id": pay_id, "amount": amount, "currency": "INR", "invoice_id": "i"}}, expect=expect)  # fmt: skip


def test_gateway_subscription_lifecycle(client, user, admin, monkeypatch, tmp_path):
    assert subscribe(client, user, 409)["detail"] == "planUnavailable"
    with_store_ids(monkeypatch, tmp_path)
    assert mine(client, user) == {"subscription": None, "entitlements": []}
    subscribe(client, user, 404, plan_id="nothing")
    sub = subscribe(client, user)
    end = int((datetime.now() + timedelta(days=30)).timestamp())
    charged(client, sub, "pay_s1", end=end)
    charged(client, sub, "pay_s1", end=end)  # the same charge again
    state = mine(client, user)
    assert state["subscription"]["status"] == "active" and state["entitlements"] == ["premium"]
    assert subscribe(client, user, 409)["detail"] == "activeSubscription"
    charged(client, sub, "pay_s2")  # renewal, without an end from the provider: one more period
    renewed = mine(client, user)["subscription"]["period_end"]
    assert count(m.Invoice) == 2 and renewed > state["subscription"]["period_end"]
    with monkeypatch.context() as patch:
        patch.setattr(gateway.Razorpay, "cancel_subscription", lambda *a: 1 / 0)
        assert client.post("/api/v1/me/subscription/cancel", headers=user).status_code == 503
    for _ in range(2):
        reply = client.post("/api/v1/me/subscription/cancel", headers=user).json()
        assert reply["subscription"]["cancel_at_period_end"] and reply["entitlements"] == ["premium"]
    ref = {"subscription": {"id": sub["payment"]["gateway"]["subscription_id"]}}
    hook(client, "subscription.cancelled", ref)
    assert mine(client, user)["subscription"]["status"] == "active"  # the paid period stays
    hook(client, "subscription.halted", ref)
    hook(client, "subscription.completed", ref)
    assert mine(client, user)["subscription"]["status"] == "halted"
    hook(client, "subscription.cancelled", {"subscription": {"id": "sub_unknown"}})
    assert "unknownSubscription" in alerts()
    with db.session() as s:
        s.scalar(select(m.Subscription)).period_end = db.now() - timedelta(days=1)
        s.commit()
    hook(client, "subscription.cancelled", ref)
    assert mine(client, user)["subscription"]["status"] == "cancelled"
    with db.session() as s:
        first = s.scalar(select(m.Payment.id).where(m.Payment.provider_payment_id == "pay_s1"))
    with db.session() as s:
        first = s.scalar(select(m.Payment.id).where(m.Payment.provider_payment_id == "pay_s2"))
        s.scalar(select(m.Subscription)).status = "active"
        s.scalar(select(m.Subscription)).period_end = s.get(m.Payment, first).period_end
        s.commit()
    refund(client, admin, first, 9900)
    state = mine(client, user)
    assert state["subscription"]["status"] == "refunded" and state["entitlements"] == []
    quote = client.post("/api/v1/quotes", json={"product": "subscription", "product_id": "monthly",
                                                "platform": "web"}, headers=user).json()  # fmt: skip
    assert subscribe(client, user, quote_id=quote["id"])["quote"]["id"] == quote["id"]
    books_agree()


def test_store_subscription_and_expiry(client, user, store, monkeypatch, tmp_path):
    with_store_ids(monkeypatch, tmp_path)
    sub = subscribe(client, user, platform="ios")
    account = sub["payment"]["store"]["account_id"]
    store.purchases["sub-token"] = gateway.StorePurchase("tx-1", "m_ios", account)
    body = {"payment_id": account, "signed_transaction": "sub-token"}
    assert client.post("/api/v1/payments/apple/verify", json=body, headers=user).status_code == 200
    assert store.acknowledged == [("sub-token", False)] and mine(client, user)["subscription"]["status"] == "active"
    assert client.post("/api/v1/me/subscription/cancel", headers=user).json()["detail"] == "cancelInStore"
    event = {"event_id": "s1", "type": "sub_charged", "subscription_ref": account, "payment_ref": "tx-2"}
    reply = client.post("/api/v1/webhooks/apple", content=json.dumps(event), headers={"x-store": "yes"})
    assert reply.status_code == 200 and count(m.Invoice) == 2
    with db.session() as s:
        assert reconcile.daily(s)
        assert not reconcile.daily(s)
        assert reconcile.daily(s, db.now() + timedelta(days=90))
        assert s.scalar(select(m.Subscription.status)) == "expired"


def test_grants_survive_missing_targets(client):
    with db.session() as s:
        lost = m.Payment(id="p-lost", target_id="none", product_type="subscription")
        core.activate(s, lost)
        core.failed(s, "razorpay", "order_nothing")


def test_edges_after_rows_are_gone(client, user, admin, monkeypatch):
    """Grants, refunds and reports whose order, subscription or account is no longer there."""
    who = uid(client, user)
    pay = recharge(client, user, 20000)
    with db.session() as s:
        payment = s.get(m.Payment, pay["payment_id"])
        refund_ = core.reserve_refund(s, payment, 1000, "x")
        refund_.ledger_txn_id = ""  # nothing was set aside
        core.fail_refund(s, payment, refund_)
        s.rollback()
        core.provider_refunded(s, "razorpay", pay["pay_id"], "r-known", 1000)
        s.scalar(select(m.Refund)).status = "failed"
        core.provider_refunded(s, "razorpay", pay["pay_id"], "r-known", 1000)  # a failed refund stays failed
        core._return_to_lots(s, payment, m.Refund(id="r0", amount_paise=0))
        lot = s.scalar(select(m.CreditLot))
        s.add(m.LedgerEntry(txn_id=payment.id, account_id="gateway", amount_paise=-5, kind="spend", ref=lot.id))
        lot.remaining_paise = lot.initial_paise  # already full: nothing to give back
        core._return_to_lots(s, payment, m.Refund(id="r1", amount_paise=5))
        s.rollback()
        for kind in ("report", "subscription"):
            gone = m.Payment(id=f"p-{kind}", user_id="gone", quote_id="q", provider="razorpay", product_type=kind,
                             product_id="career", target_id="none", amount_paise=100, status="paid",
                             platform="web", path="gateway")  # fmt: skip
            s.add(gone)
            s.flush()
            core._grant(s, gone)
            done = core.reserve_refund(s, gone, 100, "x")
            core.complete_refund(s, gone, done, "ref-" + kind)
            core.complete_refund(s, gone, done, "ref-" + kind)
        s.rollback()
    made = order(client, user, profile(client, user))
    captured(client, made["payment"])
    with db.session() as s:
        s.get(m.ReportOrder, made["order"]["id"]).user_id = "gone"
        s.commit()
        assert reports.run_one(s)
        assert s.get(m.ReportOrder, made["order"]["id"], populate_existing=True).status == "ready"
        clash = IntegrityError("insert", {}, Exception())
        real = s.flush

        def fails_for_the_key_row(*args):
            if any(isinstance(row, m.IdempotencyKey) for row in s.new):
                raise clash
            real(*args)

        monkeypatch.setattr(s, "flush", fails_for_the_key_row)
        with pytest.raises(IntegrityError):
            core.idempotent(s, who, "scope", "k", {}, dict)


def test_second_caller_with_the_same_key_gets_the_first_answer(client, user, monkeypatch):
    who = uid(client, user)
    recharge(client, user, 10000)
    recharge(client, user, 10000)
    with db.session() as s:
        ledger.spend(s, who, 100, "realtime_session", "web", txn_id="small")  # the second lot is not touched
        s.commit()
        assert core.idempotent(s, who, "scope", "k", {}, lambda: {"n": 1}) == {"n": 1}
    with db.session() as s:
        real, calls = s.get, []

        def not_yet_visible(*args, **kwargs):
            calls.append(1)
            return None if len(calls) == 1 else real(*args, **kwargs)

        monkeypatch.setattr(s, "get", not_yet_visible)
        assert core.idempotent(s, who, "scope", "k", {}, lambda: {"n": 2}) == {"n": 1}
    books_agree()


def test_guard_statements_exist_for_both_databases():
    for dialect in ("sqlite", "postgresql"):
        assert any("wallet_ledger" in x for x in m.guard_statements(dialect, "wallet_ledger"))


# -- reconciliation and protection ---------------------------------------------------------------------------


def test_reconciliation_finds_what_is_wrong(client, user, admin, monkeypatch):
    pay = recharge(client, user, 20000)
    waiting = recharge(client, user, 20000, pay=False)
    later = db.now() + timedelta(hours=2)
    monkeypatch.setattr(gateway.Razorpay, "order_status", lambda self, ref: "paid")
    with db.session() as s:
        assert ("missedCapture", waiting["payment_id"]) in list(reconcile._problems(s, later))
    monkeypatch.setattr(gateway.Razorpay, "order_status", lambda self, ref: "created")
    with db.session() as s:
        assert list(reconcile._problems(s, later)) == []
    monkeypatch.setattr(gateway.Razorpay, "order_status", lambda self, ref: 1 / 0)
    with db.session() as s:
        assert [c for c, _ in reconcile._problems(s, later)] == ["gatewayUnreachable"]
        s.add(m.LedgerEntry(txn_id="broken", account_id="gateway", amount_paise=5, kind="x"))
        s.get(m.Wallet, uid(client, user)).cached_balance_paise = 1
        s.scalar(select(m.CreditLot)).remaining_paise = 7
        s.add(m.Payment(id="noinvoice", user_id="x", quote_id="q", provider="razorpay", product_type="report",
                        amount_paise=1, status="paid", platform="web", path="gateway"))  # fmt: skip
        s.add(m.ReportOrder(id="stuck", user_id="x", report_id="career", lang="en", status="queued"))
        s.commit()
        monkeypatch.setenv("PAYMENT_GATEWAY", "")
        config.get_settings.cache_clear()
        record = reconcile.run(s, db.now() + timedelta(days=2))
    assert record.alerts == 5 and pay
    reply = client.get("/api/v1/admin/reconciliation", headers=admin).json()
    assert {a["code"] for a in reply["alerts"]} >= {
        "unbalancedTxn", "walletMismatch", "lotMismatch", "missingInvoice", "reportStuck"}  # fmt: skip
    assert reply["runs"][0]["alerts"] == 5


def test_append_only_tables_refuse_changes(client, user):
    pay = recharge(client, user, 20000)
    assert pay
    statements = [
        "UPDATE wallet_ledger SET amount_paise = 1", "DELETE FROM wallet_ledger", "DELETE FROM invoices",
        "UPDATE invoices SET total_paise = 1", "DELETE FROM webhook_events",
        "UPDATE webhook_events SET raw_enc = 'x'", "DELETE FROM payment_events", "UPDATE audit_log SET action = 'x'",
    ]  # fmt: skip
    for statement in statements:
        with db.session() as s, pytest.raises(DBAPIError, match="append-only"):
            s.execute(text(statement))
            s.commit()
    with db.session() as s:
        s.execute(text("UPDATE invoices SET buyer_enc = NULL"))  # what account deletion may do
        s.commit()


# -- export and deletion ---------------------------------------------------------------------------------------


def test_export_includes_money_and_deletion_anonymises_it(client, user, admin, monkeypatch):
    who = uid(client, user)
    pid = profile(client, user)
    made = order(client, user, pid)
    captured(client, made["payment"])
    with db.session() as s:
        assert reports.run_one(s)
    pay = recharge(client, user, 20000)
    with db.session() as s:
        data = json.loads(zipfile.ZipFile(io.BytesIO(privacy.build_zip(s, who))).read("data.json"))
    assert data["invoices"][0]["number"] and data["payments"] and data["wallet_ledger"]
    assert data["report_orders"][0]["document"]["sections"]
    reply = client.post("/api/v1/me/delete", headers=user)
    assert (reply.status_code, reply.json()["detail"]) == (409, "walletBalance")
    with db.session() as s:
        payment_id = s.scalar(select(m.Payment.id).where(m.Payment.provider_payment_id == pay["pay_id"]))
    monkeypatch.setattr(gateway.Razorpay, "refund", lambda *a: 1 / 0)
    pending = refund(client, admin, payment_id, 20000)
    assert client.post("/api/v1/me/delete", headers=user).json()["detail"] == "refundPending"
    monkeypatch.undo()
    monkeypatch.setattr(config.get_settings(), "payment_gateway", "fake")
    with db.session() as s:
        core.send_refund(s, pending["refund_id"])
    with db.session() as s:
        assert privacy.delete_account(s, s.get(db.User, who)) == 0
    for model in (m.Payment, m.Invoice, m.ReportOrder, m.WalletAccount, m.Wallet, m.Quote, m.CreditNote, m.Refund):
        assert count(model, model.user_id == who) == 0, model.__name__
        assert count(model) >= 1, model.__name__
    with db.session() as s:
        row = s.scalar(select(m.ReportOrder))
        assert row.data_enc is None and row.document_enc is None and row.profile_id is None
        assert s.scalar(select(m.Invoice)).buyer_enc is None
    assert count(m.IdempotencyKey, m.IdempotencyKey.user_id == who) == 0
    books_agree()


def test_subscription_blocks_deletion_and_money_after_deletion_is_reported(client, user, monkeypatch, tmp_path):
    with_store_ids(monkeypatch, tmp_path)
    who = uid(client, user)
    sub = subscribe(client, user)
    charged(client, sub, "pay_a")
    assert client.post("/api/v1/me/delete", headers=user).json()["detail"] == "activeSubscription"
    client.post("/api/v1/me/subscription/cancel", headers=user)
    waiting = recharge(client, user, 20000, pay=False)
    assert client.post("/api/v1/me/delete", headers=user).status_code == 202
    with db.session() as s:
        privacy.delete_account(s, s.get(db.User, who))
    captured(client, waiting)
    assert "paidAfterDeletion" in alerts()
    books_agree()


def test_profile_delete_and_erase_wipe_the_report_data(client, user):
    first, second = profile(client, user), profile(client, user)
    a, b = order(client, user, first), order(client, user, second)
    assert client.delete(f"/api/v1/profiles/{first}", headers=user).status_code == 204
    with db.session() as s:
        assert s.get(m.ReportOrder, a["order"]["id"]).data_enc is None
        assert s.get(m.ReportOrder, b["order"]["id"]).data_enc
    client.delete("/api/v1/me/consents/storage?erase=true", headers=user)
    with db.session() as s:
        assert s.get(m.ReportOrder, b["order"]["id"]).data_enc is None


def test_worker_writes_paid_reports(client, user, monkeypatch):
    made = order(client, user, profile(client, user))
    captured(client, made["payment"])
    stop = threading.Event()
    real = reports.run_one

    def once(session):
        done = real(session)
        stop.set()
        return done

    monkeypatch.setattr(worker.reports, "run_one", once)
    worker.run_forever(stop, idle_seconds=0.01)
    assert count(m.ReportOrder, m.ReportOrder.status == "ready") == 1 and count(m.ReconciliationRun) == 1


# -- concurrency (PostgreSQL) -----------------------------------------------------------------------------------


def together(*calls):
    barrier, results = threading.Barrier(len(calls)), [None] * len(calls)

    def run(i, call):
        barrier.wait()
        try:
            results[i] = call()
        except Exception as error:
            results[i] = error

    threads = [threading.Thread(target=run, args=(i, c)) for i, c in enumerate(calls)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(30)
    return results


@needs_pg
def test_concurrent_spends_cannot_overdraw(client, user):
    who = uid(client, user)
    recharge(client, user, 30000)

    def spend(n):
        def call():
            with db.session() as s:
                ledger.spend(s, who, 20000, "realtime_session", "web", txn_id=f"t{n}")
                s.commit()

        return call

    results = together(*(spend(n) for n in range(4)))
    assert sum(r is None for r in results) == 1
    assert all(isinstance(r, ledger.LedgerError) for r in results if r is not None), results
    assert balance(client, user) == 10000
    books_agree()


@needs_pg
def test_concurrent_events_grant_once_and_invoice_numbers_have_no_gaps(client, user):
    intents = [recharge(client, user, 20000, pay=False) for _ in range(5)]

    def event(intent, event_id):
        def call():
            with db.session() as s:
                e = gateway.Event(event_id, "paid", order_ref=intent["gateway"]["order_id"],
                                  payment_ref="pay-" + intent["payment_id"], amount_paise=20000)  # fmt: skip
                return events.receive(s, "razorpay", e, b"{}")

        return call

    # the same event twice, and a second event for the same money, next to other purchases
    calls = [event(i, "e-" + i["payment_id"]) for i in intents]
    results = together(*calls, event(intents[0], "e-" + intents[0]["payment_id"]), event(intents[0], "other"))
    assert not [r for r in results if isinstance(r, Exception)], results
    assert balance(client, user) == 100000 and count(m.Invoice) == 5
    with db.session() as s:
        numbers_ = sorted(int(n.rsplit("/", 1)[1]) for n in s.scalars(select(m.Invoice.number)))
    assert numbers_ == [1, 2, 3, 4, 5]
    with db.session() as s:  # a rollback gives the number back
        first = invoices.next_number(s, "KM", db.now())
        s.rollback()
        assert invoices.next_number(s, "KM", db.now()) == first
    books_agree()


@needs_pg
def test_concurrent_refunds_with_one_key_or_many(client, user, admin):
    pid = profile(client, user)
    made = order(client, user, pid)
    captured(client, made["payment"])
    payment_id = made["payment"]["payment_id"]
    who = uid(client, admin)

    def attempt(idem, amount):
        def call():
            with db.session() as s:

                def work():
                    payment = core.locked_payment(s, m.Payment.id == payment_id)
                    return {"refund_id": core.reserve_refund(s, payment, amount, "x").id}

                refund_id = core.idempotent(s, who, "refund", idem, amount, work)["refund_id"]
                return core.send_refund(s, refund_id).id

        return call

    same = together(attempt("one", 5000), attempt("one", 5000), attempt("one", 5000))
    assert len(set(same)) == 1 and count(m.Refund) == 1, same
    many = together(*(attempt(f"k{n}", 10000) for n in range(4)))
    assert sum(isinstance(r, str) for r in many) == 1, many
    assert all(isinstance(r, str | HTTPException) for r in many), many
    books_agree()


@needs_pg
def test_concurrent_orders_with_one_key_make_one_payment(client, user):
    pid = profile(client, user)
    idem = key()
    body = {"report_id": "career", "profile_ids": [pid], "platform": "web"}
    results = together(*[lambda: client.post("/api/v1/reports/orders", json=body,
                                             headers={**user, **idem}).json()] * 3)  # fmt: skip
    assert count(m.Payment) == 1 and len({r["order"]["id"] for r in results}) == 1, results


# -- migration and API file ---------------------------------------------------------------------------------


@pytest.mark.parametrize("backend", ["sqlite", pytest.param("postgresql", marks=needs_pg)])
def test_migration_matches_the_models_and_keeps_the_guards(backend, tmp_path, monkeypatch):
    url = f"sqlite:///{tmp_path}/migrated.db" if backend == "sqlite" else PG_URL
    engine = create_engine(url)
    if backend == "postgresql":
        with engine.begin() as connection:
            connection.execute(text("DROP SCHEMA public CASCADE; CREATE SCHEMA public"))
    monkeypatch.setenv("DATABASE_URL", url)
    config.get_settings.cache_clear()
    alembic = Config(str(ROOT / "alembic.ini"))
    command.upgrade(alembic, "head")
    with engine.connect() as connection:
        assert compare_metadata(MigrationContext.configure(connection), db.Base.metadata) == []
    with engine.begin() as connection:
        connection.execute(text("INSERT INTO audit_log (actor_id, action, target, \"before\", \"after\", "
                                "amount_paise, at) VALUES ('a','b','','','',0,CURRENT_TIMESTAMP)"))  # fmt: skip
    with pytest.raises(DBAPIError, match="append-only"), engine.begin() as connection:
        connection.execute(text("DELETE FROM audit_log"))
    command.downgrade(alembic, "0003")
    command.upgrade(alembic, "head")
    engine.dispose()
    config.get_settings.cache_clear()


def test_openapi_c_is_current():
    assert gen_openapi.PATH_C.read_text(encoding="utf-8") == gen_openapi.document_c()


# -- review findings ---------------------------------------------------------------------------------------------


def settle() -> None:
    with db.session() as s:
        core.settle(s)


def row(model, **where):
    with db.session() as s:
        return s.scalar(select(model).filter_by(**where))


@pytest.fixture
def plans(monkeypatch, tmp_path, store):
    with_store_ids(monkeypatch, tmp_path)
    return store


@pytest.fixture
def cancels(monkeypatch):
    """Cancellations asked of the gateway, as (subscription id, at cycle end)."""
    seen = []
    monkeypatch.setattr(
        gateway.Razorpay, "cancel_subscription", lambda self, ref, at_end=True: seen.append((ref, at_end))
    )
    return seen


def live(client, user, payment="pay_1", **kwargs):
    sub = subscribe(client, user, **kwargs)
    charged(client, sub, payment)
    return sub


def test_1_a_full_refund_cancels_the_mandate_and_retries(client, user, admin, plans, monkeypatch):
    live(client, user)
    monkeypatch.setattr(gateway.Razorpay, "cancel_subscription", lambda *a: 1 / 0)
    refund(client, admin, row(m.Payment, provider_payment_id="pay_1").id, 9900)
    state = row(m.Subscription)
    assert (state.status, state.mandate_live, state.mandate_cancel) == ("refunded", True, "now")
    with db.session() as s:
        assert ("mandateNotCancelled", state.id) in list(reconcile._problems(s, db.now()))
    # a charge that still comes through is reported and sent back
    charged(client, {"payment": {"gateway": {"subscription_id": state.provider_ref}}}, "pay_2")
    assert "chargeAfterRefund" in alerts() and row(m.Payment, provider_payment_id="pay_2").status == "refunded"
    assert mine(client, user)["entitlements"] == []
    seen = []
    monkeypatch.setattr(gateway.Razorpay, "cancel_subscription", lambda self, ref, at_end=True: seen.append(at_end))
    settle()
    assert seen == []  # not due yet
    with db.session() as s:
        s.scalar(select(m.Subscription)).mandate_retry_at = None
        s.commit()
    settle()
    assert seen == [False] and not row(m.Subscription).mandate_live
    books_agree()


def test_1_cancel_and_deletion_follow_the_mandate_not_the_status(client, user, plans, cancels):
    sub = live(client, user)
    hook(client, "subscription.halted", {"subscription": {"id": sub["payment"]["gateway"]["subscription_id"]}})
    assert client.post("/api/v1/me/delete", headers=user).json()["detail"] == "activeSubscription"
    assert client.post("/api/v1/me/subscription/cancel", headers=user).status_code == 200
    assert cancels == [(sub["payment"]["gateway"]["subscription_id"], False)]
    assert client.post("/api/v1/me/delete", headers=user).status_code == 202


def test_2_subscription_price_coupon_and_plan_amount(client, user, admin, plans, monkeypatch, tmp_path):
    def patch(data):
        data["plans"]["monthly"]["gateway_plan_id"] = "plan_9900"

    use_files(monkeypatch, tmp_path, patch)
    coupons({"PLAIN": {"percent_off": 10}, "OFFER": {"percent_off": 10, "gateway_offer_id": "offer_1"}})
    assert subscribe(client, user, 422, coupon="PLAIN")["detail"] == "badCoupon"
    made = subscribe(client, user, coupon="OFFER")
    assert made["quote"]["total_paise"] == 8910

    def price(**extra):
        body = {"kind": "plan", "id": "monthly", "price_paise": 12000, **extra}
        assert client.put("/api/v1/admin/billing/prices", json=body, headers=admin).status_code == 200

    price()  # the gateway plan still charges the old price
    assert subscribe(client, user, 409)["detail"] == "planUnavailable"
    price(gateway_plan_id="plan_12000")
    assert subscribe(client, user)["quote"]["total_paise"] == 12000
    monkeypatch.setattr(gateway.Razorpay, "plan_amount", lambda *a: 1 / 0)
    assert subscribe(client, user, 503)["detail"] == "paymentsUnavailable"


def test_2_a_charge_of_the_wrong_amount_is_returned_and_the_mandate_cancelled(client, user, plans, cancels):
    sub = subscribe(client, user)
    charged(client, sub, "pay_wrong", amount=500)
    stray = row(m.Payment, provider_payment_id="pay_wrong")
    assert (stray.status, stray.ungranted, stray.amount_paise) == ("refunded", True, 500)
    assert "amountMismatch" in alerts() and mine(client, user)["entitlements"] == []
    assert cancels == [(sub["payment"]["gateway"]["subscription_id"], False)]
    charged(client, sub, "pay_wrong", amount=500)
    assert count(m.Refund) == 1
    books_agree()


def test_3_wallet_refunds_never_return_more_than_was_spent(client, user, admin, trusted_web):
    recharge(client, user, 10000)
    recharge(client, user, 30000)
    made = order(client, user, profile(client, user), pay_with="wallet")
    payment_id = made["payment"]["payment_id"]
    for amount in (15000, 4900):
        refund(client, admin, payment_id, amount)
    lots = sorted(x["remaining_paise"] for x in client.get("/api/v1/me/wallet", headers=user).json()["lots"])
    assert lots == [10000, 30000]
    books_agree()
    with db.session() as s, pytest.raises(ledger.LedgerError):
        core._return_to_lots(s, s.get(m.Payment, payment_id), m.Refund(id="extra", amount_paise=1))
    with db.session() as s:
        first = s.scalar(select(m.Refund).where(m.Refund.amount_paise == 15000))
        first.amount_paise = 14000
        assert ("refundMismatch", first.id) in list(reconcile._problems(s, db.now()))


def test_4_one_pending_or_live_subscription(client, user, plans, cancels):
    first = subscribe(client, user)
    second = subscribe(client, user)
    old_ref = first["payment"]["gateway"]["subscription_id"]
    assert cancels == [(old_ref, False)] and row(m.Subscription, id=first["subscription_id"]).status == "cancelled"
    charged(client, second, "pay_new")
    charged(client, first, "pay_old")  # the checkout left open is paid after all
    assert row(m.Payment, provider_payment_id="pay_old").status == "refunded" and "replacedSubscription" in alerts()
    assert mine(client, user)["subscription"]["id"] == second["subscription_id"]
    assert mine(client, user)["entitlements"] == ["premium"]
    charged(client, first, "pay_old_again")
    assert row(m.Payment, provider_payment_id="pay_old_again").status == "refunded"
    books_agree()


def test_4_a_second_activation_is_cancelled_and_cancel_takes_an_id(client, user, plans, cancels, monkeypatch):
    first = live(client, user)
    with db.session() as s:  # a second one that slipped in before the first was live
        first_row = s.get(m.Subscription, first["subscription_id"])
        first_row.status = "pending"
        s.commit()
    second = subscribe(client, user)
    with db.session() as s:
        s.get(m.Subscription, first["subscription_id"]).status = "active"
        s.get(m.Subscription, first["subscription_id"]).mandate_live = True
        s.get(m.Subscription, second["subscription_id"]).status = "pending"
        s.commit()
    charged(client, second, "pay_2")
    assert "secondSubscription" in alerts() and row(m.Payment, provider_payment_id="pay_2").status == "refunded"
    assert not row(m.Subscription, id=second["subscription_id"]).mandate_live
    url = "/api/v1/me/subscription/cancel?subscription_id="
    assert client.post(url + "nothing", headers=user).status_code == 404
    assert client.post(url + second["subscription_id"], headers=user).status_code == 404
    assert client.post(url + first["subscription_id"], headers=user).status_code == 200
    assert not row(m.Subscription, id=first["subscription_id"]).mandate_live
    with db.session() as s:
        s.get(m.Subscription, first["subscription_id"]).period_end = db.now()
        s.commit()
    pending = subscribe(client, user)
    assert client.post(url + pending["subscription_id"], headers=user).status_code == 200
    assert row(m.Subscription, id=pending["subscription_id"]).status == "cancelled"


def test_4_a_second_store_charge_is_given_and_reported(client, user, plans):
    sub = subscribe(client, user, platform="ios")
    account = sub["payment"]["store"]["account_id"]
    with db.session() as s:
        s.get(m.Subscription, sub["subscription_id"]).status = "cancelled"
        s.commit()
    plans.purchases["sub-token"] = gateway.StorePurchase("tx-1", "m_ios", account)
    body = {"payment_id": account, "signed_transaction": "sub-token"}
    assert client.post("/api/v1/payments/apple/verify", json=body, headers=user).status_code == 200
    assert "replacedSubscription" in alerts() and mine(client, user)["entitlements"] == ["premium"]


def test_5_refund_failed_puts_everything_back(client, user, admin, plans, cancels, monkeypatch):
    live(client, user)
    pay = recharge(client, user, 20000)
    made = order(client, user, profile(client, user))
    report_pay = captured(client, made["payment"])
    with db.session() as s:
        assert reports.run_one(s)
    sub_payment = row(m.Payment, provider_payment_id="pay_1").id
    wallet_payment, order_payment = pay["payment_id"], made["payment"]["payment_id"]

    def failed(refund_id, gateway_payment, amount):
        ref = row(m.Refund, id=refund_id).provider_refund_id
        hook(client, "refund.failed", {"refund": {"id": ref, "payment_id": gateway_payment, "amount": amount}})

    for payment_id, gateway_payment, amount in (
        (wallet_payment, pay["pay_id"], 5000),
        (order_payment, report_pay, 19900),
        (sub_payment, "pay_1", 9900),
    ):
        done = refund(client, admin, payment_id, amount)
        failed(done["refund_id"], gateway_payment, amount)
        failed(done["refund_id"], gateway_payment, amount)  # told twice
        assert row(m.Refund, id=done["refund_id"]).status == "failed"
        assert row(m.Payment, id=payment_id).status == "paid"
        books_agree()
    assert balance(client, user) == 20000 and "creditNoteToReverse" in alerts()
    assert row(m.ReportOrder).status == "ready" and mine(client, user)["entitlements"] == ["premium"]
    # the next refund's credit note ignores the failed one
    assert refund(client, admin, order_payment, 19900)["status"] == "done"
    invoice = row(m.Invoice, payment_id=order_payment)
    with db.session() as s:
        note = s.scalars(
            select(m.CreditNote).where(m.CreditNote.invoice_id == invoice.id).order_by(m.CreditNote.number.desc())
        ).first()
        assert note.tax_paise == invoice.tax_paise
    # reported for a refund the provider had only accepted, and for one we never saw
    monkeypatch.setattr(gateway.Razorpay, "refund", lambda self, p, a, k: ("rf_wait", "pending"))
    waiting = refund(client, admin, wallet_payment, 1000)
    hook(client, "refund.failed", {"refund": {"id": "rf_wait", "payment_id": pay["pay_id"], "amount": 1000}})
    assert row(m.Refund, id=waiting["refund_id"]).status == "failed" and balance(client, user) == 20000
    hook(client, "refund.processed", {"refund": {"id": "rf_wait", "payment_id": pay["pay_id"], "amount": 1000}})
    assert "refundAfterFailure" in alerts()
    for payment_id in (pay["pay_id"], "pay_unknown"):
        hook(client, "refund.failed", {"refund": {"id": "rf_none", "payment_id": payment_id, "amount": 1}})
    assert "orphanRefund" in alerts()
    books_agree()


def test_5_failed_correction_of_stray_and_overspent_refunds(client, user, admin, trusted_web):
    pay = recharge(client, user, 20000)
    captured(client, pay, "pay_again")
    stray = row(m.Payment, provider_payment_id="pay_again")
    done = refund(client, admin, stray.id, stray.amount_paise)
    ref = row(m.Refund, id=done["refund_id"]).provider_refund_id
    hook(client, "refund.failed", {"refund": {"id": ref, "payment_id": "pay_again", "amount": 20000}})
    assert row(m.Payment, id=stray.id).status == "paid"
    order(client, user, profile(client, user), pay_with="wallet")
    for name in ("refund.processed", "refund.failed"):
        hook(client, name, {"refund": {"id": "rf_x", "payment_id": pay["pay_id"], "amount": 20000}})
    assert balance(client, user) == 100
    books_agree()
    with db.session() as s:  # everything spent: nothing was held, the whole of it is put back
        ledger.spend(s, uid(client, user), 100, "realtime_session", "web", txn_id="s9")
        s.commit()
    for name in ("refund.processed", "refund.failed"):
        hook(client, name, {"refund": {"id": "rf_y", "payment_id": pay["pay_id"], "amount": 20000}})
    books_agree()


def test_5_pending_refunds_are_polled_and_can_be_retried(client, user, admin, monkeypatch):
    pay = recharge(client, user, 30000)
    answers = {}
    monkeypatch.setattr(gateway.Razorpay, "refund", lambda self, p, a, k: (f"rf_{a}", "pending"))
    monkeypatch.setattr(gateway.Razorpay, "refund_status", lambda self, ref: answers[ref])
    one, two, three = (refund(client, admin, pay["payment_id"], a)["refund_id"] for a in (1000, 2000, 3000))
    answers.update({"rf_1000": "processed", "rf_2000": "failed", "rf_3000": "pending"})
    with db.session() as s:
        reconcile.run(s)
    assert [row(m.Refund, id=i).status for i in (one, two, three)] == ["done", "failed", "pending"]

    def retry(refund_id, expect=200, headers=admin):
        reply = client.post(f"/api/v1/admin/refunds/{refund_id}/retry", headers={**headers, **key()})
        assert reply.status_code == expect, reply.text
        return reply.json()

    retry(three, 403, user)
    retry("nothing", 404)
    assert retry(one, 409)["detail"] == "refundNotPending"
    answers.clear()  # the lookup fails: it stays pending
    assert retry(three)["status"] == "pending"
    answers["rf_3000"] = "processed"
    assert retry(three)["status"] == "done"
    monkeypatch.setattr(gateway.Razorpay, "refund", lambda *a: 1 / 0)
    lost = refund(client, admin, pay["payment_id"], 4000)["refund_id"]
    monkeypatch.setattr(gateway.Razorpay, "refund", lambda self, p, a, k: ("rf_late", "processed"))
    assert retry(lost)["status"] == "done"
    books_agree()


def test_6_refunding_a_past_period_keeps_the_current_access(client, user, admin, plans, cancels):
    sub = live(client, user)
    with db.session() as s:
        s.scalar(select(m.Payment)).period_end = db.now() - timedelta(days=1)
        s.commit()
    charged(client, sub, "pay_2")
    refund(client, admin, row(m.Payment, provider_payment_id="pay_1").id, 9900)
    assert mine(client, user)["entitlements"] == ["premium"]
    assert cancels == [(sub["payment"]["gateway"]["subscription_id"], True)]
    books_agree()


def test_charges_out_of_order_keep_the_later_end(client, user, plans):
    sub = subscribe(client, user)
    later, sooner = (int((datetime.now() + timedelta(days=d)).timestamp()) for d in (60, 30))
    charged(client, sub, "pay_2", end=later)
    end = row(m.Subscription).period_end
    charged(client, sub, "pay_1", end=sooner)
    assert row(m.Subscription).period_end == end and row(m.Payment, provider_payment_id="pay_1").period_end < end


def test_7_store_strays_are_rows_and_orphan_refunds_are_answered(client, user, plans):
    intent = order(client, user, profile(client, user), platform="android")["payment"]
    plans.purchases["token-one"] = gateway.StorePurchase("tx-1", "career_play", intent["payment_id"])
    plans.purchases["token-two"] = gateway.StorePurchase("tx-2", "career_play", intent["payment_id"])

    def verify(token):
        body = {"payment_id": intent["payment_id"], "purchase_token": token}
        return client.post("/api/v1/payments/play/verify", json=body, headers=user).status_code

    assert verify("token-one") == 200 and verify("token-two") == 409
    assert row(m.Payment, provider_payment_id="tx-2").ungranted
    assert [t for t, _ in plans.acknowledged] == ["token-one"]  # finding 9
    books_agree()
    orphan = {"refund": {"id": "rf_orphan", "payment_id": "pay_never", "amount": 100}}
    hook(client, "refund.processed", orphan, "old", expect=409)
    with db.session() as s:
        s.execute(text("DROP TRIGGER webhook_events_no_update" + (" ON webhook_events" if HAS_PG else "")))
        s.scalar(select(m.WebhookEvent).where(m.WebhookEvent.event_id == "old")).received_at -= events.ORPHAN_AFTER
        s.commit()
    hook(client, "refund.processed", orphan, "old")
    assert "orphanRefund" in alerts()
    pay = recharge(client, user, 20000)
    hook(client, "refund.processed", {"refund": {"id": "rf_k", "payment_id": pay["pay_id"], "amount": 100}})
    hook(client, "refund.processed", {"refund": {"id": "rf_k", "payment_id": "pay_never", "amount": 100}})


def test_7_captures_that_cannot_be_recorded_only_alert(client, user):
    first, second = recharge(client, user, 20000), recharge(client, user, 20000, pay=False)
    captured(client, second, first["pay_id"])  # a transaction already used by another order
    assert row(m.Payment, id=second["payment_id"]).status == "created"
    payment = {"order_id": second["gateway"]["order_id"], "amount": 20000, "currency": "INR"}
    hook(client, "payment.captured", {"payment": payment})
    assert {"duplicatePayment", "amountMismatch"} <= alerts()


def test_8_a_coupon_use_is_held_by_an_open_order(client, user, monkeypatch, tmp_path):
    coupons({"ONCE": {"percent_off": 10, "uses_per_user": 1}})
    pid = profile(client, user)
    quotes = [
        client.post(
            "/api/v1/quotes",
            headers=user,
            json={"product": "report", "product_id": "career", "platform": "web", "coupon": "ONCE"},
        ).json()
        for _ in range(2)
    ]
    order(client, user, pid, quote_id=quotes[0]["id"])
    assert order(client, user, pid, quote_id=quotes[1]["id"], expect=422)["detail"] == "badCoupon"
    order(client, user, pid, coupon="ONCE", expect=422)
    with db.session() as s:  # the first quote runs out
        s.get(m.Quote, quotes[0]["id"]).expires_at = db.now() - timedelta(seconds=1)
        s.commit()
    order(client, user, pid, quote_id=quotes[1]["id"])


def test_8_coupon_limit_also_holds_for_wallet_orders(client, user, monkeypatch, tmp_path):
    def patch(data):
        data["trust_web_platform"] = True

    use_files(monkeypatch, tmp_path, patch)
    coupons({"ONCE": {"paise_off": 100, "uses_per_user": 1}})
    recharge(client, user, 50000)
    pid = profile(client, user)
    order(client, user, pid, coupon="ONCE", pay_with="wallet")
    order(client, user, pid, coupon="ONCE", pay_with="wallet", expect=422)


def test_10_orders_whose_data_is_erased_are_cancelled_or_refunded(client, user, monkeypatch):
    first, second = profile(client, user), profile(client, user)
    unpaid, paid = order(client, user, first), order(client, user, second)
    captured(client, paid["payment"])
    who = uid(client, user)
    assert client.post("/api/v1/me/delete", headers=user).json()["detail"] == "reportPending"
    for pid in (first, second):
        assert client.delete(f"/api/v1/profiles/{pid}", headers=user).status_code == 204
    assert row(m.ReportOrder, id=unpaid["order"]["id"]).status == "cancelled"
    settle()
    assert row(m.ReportOrder, id=paid["order"]["id"]).status == "refunded"
    captured(client, unpaid["payment"])  # paid after it was cancelled
    assert row(m.Payment, id=unpaid["payment"]["payment_id"]).status == "refunded" and "cancelledOrder" in alerts()
    third = order(client, user, profile(client, user))
    captured(client, third["payment"])
    with db.session() as s:  # deleted all the same (as the guest route does): refunded, not lost
        privacy.delete_account(s, s.get(db.User, who))
    settle()
    assert row(m.Payment, id=third["payment"]["payment_id"]).status == "refunded"
    books_agree()


def test_10_store_orders_are_reported_for_refund_in_the_store(client, user, plans):
    pid = profile(client, user)
    intent = order(client, user, pid, platform="android")["payment"]
    plans.purchases["token-one"] = gateway.StorePurchase("tx-1", "career_play", intent["payment_id"])
    body = {"payment_id": intent["payment_id"], "purchase_token": "token-one"}
    assert client.post("/api/v1/payments/play/verify", json=body, headers=user).status_code == 200
    client.delete(f"/api/v1/profiles/{pid}", headers=user)
    assert "refundInStore" in alerts() and row(m.ReportOrder).status == "cancelled"
    with db.session() as s:  # an order with no payment at all
        s.scalar(select(m.ReportOrder)).status = "failed"
        s.scalar(select(m.ReportOrder)).id  # noqa: B018
        s.add(m.ReportOrder(id="lonely", user_id="x", report_id="career", lang="en", status="queued"))
        s.flush()
        core.drop_report_orders(s, m.ReportOrder.id == "lonely")
        core.auto_refund(s, m.Payment(id="p0", provider="wallet", amount_paise=0), "nothing")


def test_11_staff_cannot_move_their_own_money_and_debit_only_promo(client, user, admin):
    me, who = uid(client, admin), uid(client, user)

    def adjust(target, amount, expect):
        body = {"user_id": target, "amount_paise": amount, "reason": "goodwill"}
        reply = client.post("/api/v1/admin/adjustments", json=body, headers={**admin, **key()})
        assert reply.status_code == expect, reply.text
        return reply.json()

    assert adjust(me, 100, 403)["detail"] == "notYourself"
    pay = recharge(client, user, 20000)
    adjust(who, 500, 201)
    assert adjust(who, -600, 409)["detail"] == "walletBalanceLow"
    adjust(who, -500, 201)
    assert balance(client, user) == 20000
    mine_ = recharge(client, admin, 20000)
    assert refund(client, admin, mine_["payment_id"], 100, 403)["detail"] == "notYourself"
    with db.session() as s:
        s.add(m.Refund(id="own", user_id=me, payment_id=pay["payment_id"], amount_paise=1))
        s.commit()
    reply = client.post("/api/v1/admin/refunds/own/retry", headers={**admin, **key()})
    assert reply.json()["detail"] == "notYourself"


def test_12_production_sells_only_with_the_tax_details(client, user, monkeypatch):
    who = uid(client, user)
    monkeypatch.setattr(config.get_settings(), "app_env", "production")
    for name in ("seller_name", "seller_address", "seller_gstin", "sac_code"):
        monkeypatch.setattr(config.get_settings(), name, "x")
    with db.session() as s:
        assert billing.make_quote(s, who, "report", "career", platform="web")
        monkeypatch.setattr(config.get_settings(), "seller_address", " ")
        with pytest.raises(HTTPException) as refused:
            billing.make_quote(s, who, "report", "career", platform="web")
        assert refused.value.status_code == 503
        monkeypatch.setattr(config.get_settings(), "tax_rate_bps", 0)
        assert billing.make_quote(s, who, "report", "career", platform="web")


def test_a_claimed_web_platform_does_not_widen_a_lot(client, user):
    recharge(client, user, 30000, platform="web")
    lots = client.get("/api/v1/me/wallet", headers=user).json()["lots"]
    assert [x["funding"] for x in lots] == ["gateway_app"]
    made = order(client, user, profile(client, user), pay_with="wallet", expect=409)
    assert made["detail"] == "walletBalanceLow"


def test_a_store_purchase_given_up_is_only_marked(client, user, plans):
    first = subscribe(client, user, platform="ios")
    subscribe(client, user, platform="ios")
    assert row(m.Subscription, id=first["subscription_id"]).status == "cancelled"


def test_rare_paths_of_settling_and_correcting(client, user, admin, plans, monkeypatch):
    assert gateway.get_gateway().refund_status("rf") == "pending"
    intent = order(client, user, profile(client, user))["payment"]
    wrong = {"id": "pay_w", "order_id": intent["gateway"]["order_id"], "amount": 1, "currency": "INR"}
    for event in ("payment.captured", "order.paid"):
        hook(client, event, {"payment": wrong})
    assert count(m.Payment, m.Payment.ungranted) == 1
    captured(client, intent)
    with db.session() as s:
        payment = s.get(m.Payment, intent["payment_id"])
        s.get(m.ReportOrder, payment.target_id).status = "ready"
        core._grant(s, payment)  # an order that already moved on is left alone
        s.rollback()
    for kind in ("report", "subscription"):
        with db.session() as s:
            gone = m.Payment(id=f"c-{kind}", user_id="gone", quote_id="q", provider="razorpay", product_type=kind,
                             product_id="career", target_id="none", amount_paise=100, status="refunded",
                             platform="web", path="gateway")  # fmt: skip
            s.add(gone)
            back = m.Refund(id=f"r-{kind}", user_id="gone", payment_id=gone.id, amount_paise=100, status="done")
            s.add(back)
            s.flush()
            core._correct_refund(s, gone, back)
            assert gone.status == "paid"
            s.rollback()


def make_due():
    with db.session() as s:
        for refund_ in s.scalars(select(m.Refund)):
            refund_.next_attempt_at = None
        for sub_ in s.scalars(select(m.Subscription)):
            sub_.mandate_retry_at = None
        s.commit()


def test_A_a_refused_automatic_refund_stays_owed(client, user, admin, monkeypatch):
    keys = []

    def refuse(self, payment, amount, idem):
        keys.append(idem)
        raise gateway.Rejected("400")

    monkeypatch.setattr(gateway.Razorpay, "refund", refuse)
    pid = profile(client, user)
    made = order(client, user, pid)
    client.delete(f"/api/v1/profiles/{pid}", headers=user)
    captured(client, made["payment"])
    owed = row(m.Refund)
    assert (owed.status, owed.rejections) == ("pending", 1) and "autoRefundFailed" in alerts()
    settle()
    assert len(keys) == 1  # backing off
    make_due()
    settle()
    assert keys == [owed.id, f"{owed.id}-1"]
    with db.session() as s:
        assert ("autoRefundFailed", owed.id) in list(reconcile._problems(s, db.now()))
    assert client.post("/api/v1/me/delete", headers=user).json()["detail"] == "refundPending"
    # a refusal that comes as a status does the same
    monkeypatch.setattr(gateway.Razorpay, "refund", lambda *a: ("rf_f", "failed"))
    make_due()
    settle()
    assert row(m.Refund).rejections == 3 and row(m.Refund).provider_refund_id is None
    monkeypatch.setattr(gateway.Razorpay, "refund", lambda *a: ("rf_ok", "processed"))
    reply = client.post(f"/api/v1/admin/refunds/{owed.id}/retry", headers={**admin, **key()})
    assert reply.json()["status"] == "done"
    assert client.post("/api/v1/me/delete", headers=user).status_code == 202
    # later reported as failed after all: owed again under a new refund
    monkeypatch.setattr(gateway.Razorpay, "refund", refuse)
    payment = row(m.Payment).provider_payment_id
    hook(client, "refund.failed", {"refund": {"id": "rf_ok", "payment_id": payment, "amount": 19900}})
    assert count(m.Refund, m.Refund.status == "pending", m.Refund.auto) == 1
    assert row(m.ReportOrder).status == "refunded"
    with db.session() as s:  # the books agree; only the refund still owed is reported
        assert [c for c, _ in reconcile._problems(s, db.now())] == ["autoRefundFailed"]


def test_B_a_first_charge_coupon_does_not_break_renewals(client, user, plans, cancels, monkeypatch, tmp_path):
    def patch(data):
        data["plans"]["monthly"]["gateway_plan_id"] = "plan_9900"

    use_files(monkeypatch, tmp_path, patch)
    coupons({"OFFER": {"percent_off": 10, "gateway_offer_id": "offer_1", "uses_per_user": 1}})
    sub = subscribe(client, user, coupon="OFFER")
    charged(client, sub, "pay_1", amount=8910)
    charged(client, sub, "pay_2", amount=8910)  # an offer that goes on
    charged(client, sub, "pay_3")  # and one that has ended
    assert mine(client, user)["entitlements"] == ["premium"] and cancels == []
    with db.session() as s:
        totals = sorted((i.total_paise, i.taxable_paise + i.tax_paise) for i in s.scalars(select(m.Invoice)))
    assert totals == [(8910, 8910), (8910, 8910), (9900, 9900)]
    charged(client, sub, "pay_4", amount=12345)
    charged(client, sub, "pay_5", amount=0 + 777)  # and again, with the mandate already gone
    with db.session() as s:  # nothing left to record: no row, and the mandate is not asked for twice
        first = s.scalar(select(m.Payment).where(m.Payment.provider_payment_id == "pay_1"))
        core.subscription_mismatch(s, first, "", 0, "INR")
        s.rollback()
    assert row(m.Payment, provider_payment_id="pay_4").status == "refunded"
    assert row(m.Payment, provider_payment_id="pay_5").status == "refunded"
    assert cancels == [(sub["payment"]["gateway"]["subscription_id"], False)] and count(m.Invoice) == 3
    books_agree()


def test_C_the_coupon_limit_holds_when_the_money_arrives(client, user, plans, cancels, monkeypatch, tmp_path):
    def patch(data):
        data["plans"]["monthly"]["gateway_plan_id"] = "plan_9900"

    use_files(monkeypatch, tmp_path, patch)
    coupons({"ONCE": {"percent_off": 10, "uses_per_user": 1, "gateway_offer_id": "offer_1"}})
    pid = profile(client, user)

    def quote(product="report", product_id="career"):
        body = {"product": product, "product_id": product_id, "platform": "web", "coupon": "ONCE"}
        return client.post("/api/v1/quotes", headers=user, json=body).json()["id"]

    second_quote, sub_quote = quote(), quote("subscription", "monthly")
    first = order(client, user, pid, coupon="ONCE")
    hook(client, "payment.failed", {"payment": {"id": "p0", "order_id": first["payment"]["gateway"]["order_id"]}})
    order(client, user, pid, quote_id=second_quote, expect=422)  # a failed payment can still succeed

    def expire():
        with db.session() as s:
            for q in s.scalars(select(m.Quote).where(m.Quote.used)):
                q.expires_at = db.now() - timedelta(seconds=1)
            s.commit()

    expire()
    second = order(client, user, pid, quote_id=second_quote)
    expire()
    third = subscribe(client, user, quote_id=sub_quote)
    captured(client, second["payment"])
    captured(client, first["payment"])
    late = row(m.Payment, id=first["payment"]["payment_id"])
    assert (late.status, late.ungranted) == ("refunded", True) and "couponOverLimit" in alerts()
    assert row(m.ReportOrder, id=first["order"]["id"]).status == "cancelled"
    charged(client, third, "pay_s", amount=8910)
    assert row(m.Payment, provider_payment_id="pay_s").status == "refunded" and count(m.Invoice) == 1
    assert cancels == [(third["payment"]["gateway"]["subscription_id"], False)]
    charged(client, third, "pay_s2", amount=8910)  # the gateway charged again: no granted payment to copy
    assert row(m.Payment, provider_payment_id="pay_s2").status == "refunded" and count(m.Invoice) == 1
    books_agree()


def test_D_a_refused_cancel_looks_at_the_gateway(client, user, plans, monkeypatch):
    live(client, user)

    def refuse(*args):
        raise gateway.Rejected("400")

    monkeypatch.setattr(gateway.Razorpay, "cancel_subscription", refuse)
    assert client.post("/api/v1/me/subscription/cancel", headers=user).status_code == 503
    assert row(m.Subscription).mandate_live
    monkeypatch.setattr(gateway.Razorpay, "subscription_status", lambda *a: "cancelled")
    assert client.post("/api/v1/me/subscription/cancel", headers=user).status_code == 200
    assert not row(m.Subscription).mandate_live


def test_E_webhooks_call_no_provider_for_what_is_owed(client, user, monkeypatch):
    called = []
    monkeypatch.setattr(gateway.Razorpay, "refund", lambda *a: called.append(1) or ("rf", "processed"))
    pid = profile(client, user)
    made = order(client, user, pid)
    client.delete(f"/api/v1/profiles/{pid}", headers=user)
    intent = made["payment"]
    body = json.dumps(
        {
            "event": "payment.captured",
            "payload": {
                "payment": {
                    "entity": {
                        "id": "pay_e",
                        "order_id": intent["gateway"]["order_id"],
                        "amount": 19900,
                        "currency": "INR",
                    }
                }
            },
        }
    ).encode()
    headers = {"x-razorpay-signature": gateway.get_gateway().sign(body)}
    assert client.post("/api/v1/webhooks/razorpay", content=body, headers=headers).status_code == 200
    assert called == [] and row(m.Refund).status == "pending"
    with db.session() as s:
        core.settle(s, limit=0)  # a bounded run does no more than its limit
    assert called == []
    stop = threading.Event()
    real = core.settle_one

    def once(session):
        done = real(session)
        stop.set()
        return done

    monkeypatch.setattr(worker.core, "settle_one", once)
    worker.run_forever(stop, idle_seconds=0.01)
    assert called == [1] and row(m.Refund).status == "done"
