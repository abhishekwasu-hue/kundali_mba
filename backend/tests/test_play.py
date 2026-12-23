"""Google Play: the adapter against a fake Developer API and real signed push tokens, and the money paths through
it: verify, consume or acknowledge, notifications, renewals and voided purchases."""

# ruff: noqa: F811 - pytest fixtures imported from test_money
import base64
import io
import json
import time
import urllib.error
import urllib.parse

import pytest
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

from backend.app import config, db, idtoken
from backend.app.money import core, gateway, play, reconcile
from backend.app.money import models as m
from backend.tests.test_money import (  # noqa: F401 - fixtures
    admin,
    alerts,
    books_agree,
    client,
    count,
    order,
    profile,
    recharge,
    row,
    subscribe,
    uid,
    use_files,
    user,
    with_store_ids,
)

PACKAGE, AUDIENCE, PUSHER = "com.example.app", "https://example.com/push", "push@p.iam.gserviceaccount.com"
KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
PEM = KEY.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                        serialization.NoEncryption()).decode()  # fmt: skip
ACCOUNT = {"client_email": "api@p.iam.gserviceaccount.com", "private_key": PEM}


def b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def jwks() -> str:
    numbers = KEY.public_key().public_numbers()
    return json.dumps({"keys": [{"kid": "k1", "n": b64(numbers.n.to_bytes(256, "big")),
                                 "e": b64(numbers.e.to_bytes(3, "big"))}]})  # fmt: skip


def jwt(alg="RS256", kid="k1", **changes) -> str:
    claims = {"iss": "https://accounts.google.com", "aud": AUDIENCE, "email": PUSHER, "email_verified": True,
              "exp": time.time() + 600} | changes  # fmt: skip
    head = b64(json.dumps({"alg": alg, "kid": kid}).encode())
    signing = f"{head}.{b64(json.dumps(claims).encode())}"
    return f"{signing}.{b64(KEY.sign(signing.encode(), padding.PKCS1v15(), hashes.SHA256()))}"


class Google:
    """The parts of the Developer API the adapter calls, with Google's field names."""

    def __init__(self):
        self.products, self.subscriptions, self.voids, self.calls = {}, {}, [], []
        self.down = False

    def buy(self, token, product, account, order_id, state="PURCHASED", **extra):
        self.products[token] = {
            "orderId": order_id, "obfuscatedExternalAccountId": account,
            "purchaseStateContext": {"purchaseState": state}, "acknowledgementState": "ACKNOWLEDGEMENT_STATE_PENDING",
            "productLineItem": [{"productId": product, "productOfferDetails": {
                "quantity": 1, "consumptionState": "CONSUMPTION_STATE_YET_TO_BE_CONSUMED"}}],
        } | extra  # fmt: skip

    def sub(self, token, product, account, order_id, state="ACTIVE", days=30, **extra):
        end = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + days * 86400))
        self.subscriptions[token] = {
            "subscriptionState": f"SUBSCRIPTION_STATE_{state}",
            "acknowledgementState": "ACKNOWLEDGEMENT_STATE_PENDING",
            "externalAccountIdentifiers": {"obfuscatedExternalAccountId": account},
            "lineItems": [{"productId": product, "latestSuccessfulOrderId": order_id, "expiryTime": end}],
        } | extra  # fmt: skip

    def __call__(self, method, url, headers, data):
        if url == play.TOKEN_URL:
            self.calls.append("token")
            assertion = urllib.parse.parse_qs(data.decode())["assertion"][0]
            head, claims, signature = assertion.split(".")
            KEY.public_key().verify(base64.urlsafe_b64decode(signature + "=="), f"{head}.{claims}".encode(),
                                    padding.PKCS1v15(), hashes.SHA256())  # fmt: skip
            return {"access_token": "access", "expires_in": 3600}
        assert headers["Authorization"] == "Bearer access"
        if self.down:
            raise OSError("down")
        path = url.removeprefix(f"{play.API}{PACKAGE}/purchases/")
        self.calls.append(f"{method} {path}")
        kind, _, rest = path.partition("/")
        if path.startswith("voidedpurchases"):
            query = urllib.parse.parse_qs(path.partition("?")[2])
            assert query["type"] == ["1"]
            page = int(query.get("token", ["0"])[0])
            more = {"tokenPagination": {"nextPageToken": str(page + 1)}} if page + 1 < len(self.voids) else {}
            return ({"voidedPurchases": self.voids[page]} if self.voids else {}) | more
        if method == "GET":
            store = self.products if kind == "productsv2" else self.subscriptions
            token = rest.removeprefix("tokens/")
            if token not in store:
                raise gateway.Rejected("404")
            return store[token]
        token, _, action = rest.split("/tokens/")[1].partition(":")
        if action == "consume":
            detail = self.products[token]["productLineItem"][0]["productOfferDetails"]
            detail["consumptionState"] = "CONSUMPTION_STATE_CONSUMED"
        else:
            self.subscriptions[token]["acknowledgementState"] = "ACKNOWLEDGEMENT_STATE_ACKNOWLEDGED"
        return {}

    def did(self, suffix: str) -> int:
        return sum(1 for c in self.calls if c.endswith(suffix))


@pytest.fixture
def google(monkeypatch, tmp_path):
    fake = Google()
    monkeypatch.setenv("GOOGLE_JWKS", jwks())
    config.get_settings.cache_clear()
    adapter = play.Play(PACKAGE, ACCOUNT, AUDIENCE, PUSHER, False, fake)
    monkeypatch.setitem(gateway.STORES, "play", adapter)
    with_store_ids(monkeypatch, tmp_path)
    fake.adapter = adapter
    return fake


def verify(client, user, payment, token, expect=200):
    body = {"payment_id": payment, "purchase_token": token}
    reply = client.post("/api/v1/payments/play/verify", json=body, headers=user)
    assert reply.status_code == expect, reply.text
    return reply.json()


def push(client, data, message_id="m1", expect=200, token=None):
    note = {"version": "1.0", "packageName": PACKAGE} | data
    body = {"message": {"data": base64.b64encode(json.dumps(note).encode()).decode(), "messageId": message_id}}
    headers = {"Authorization": f"Bearer {token or jwt()}"}
    reply = client.post("/api/v1/webhooks/play", content=json.dumps(body), headers=headers)
    assert reply.status_code == expect, reply.text
    return reply.json()


def bought(token, kind=1):
    return {"oneTimeProductNotification": {"notificationType": kind, "purchaseToken": token, "sku": "x"}}


def subscribed(token, kind=4):
    return {"subscriptionNotification": {"notificationType": kind, "purchaseToken": token}}


def voided(order_id, refund_type=1):
    return {"voidedPurchaseNotification": {"orderId": order_id, "purchaseToken": "t", "refundType": refund_type}}


def paid_report(client, user):
    return order(client, user, profile(client, user), platform="android")["payment"]["payment_id"]


# -- verification ------------------------------------------------------------------------------------------


def test_a_purchase_is_verified_with_google_granted_once_and_consumed(client, user, google):
    payment = paid_report(client, user)
    verify(client, user, payment, "nothing-such", 422)  # a token Google does not know
    google.buy("other-product", "cheaper", payment, "GPA.0")
    verify(client, user, payment, "other-product", 422)
    google.buy("someone-else", "career_play", "another-payment", "GPA.0")
    verify(client, user, payment, "someone-else", 422)
    google.buy("waiting0", "career_play", payment, "GPA.1", "PENDING")
    assert verify(client, user, payment, "waiting0", 409)["detail"] == "paymentPending"
    google.buy("cancelled", "career_play", payment, "GPA.1", "CANCELLED")
    verify(client, user, payment, "cancelled", 422)
    google.buy("test-buy", "career_play", payment, "GPA.1", testPurchaseContext={"fopType": "TEST"})
    google.buy("token-ok", "career_play", payment, "GPA.1")
    assert row(m.Payment, id=payment).status == "created" and count(m.Invoice) == 0

    google.down = True
    verify(client, user, payment, "token-ok", 503)  # no answer grants nothing
    google.down = False
    assert verify(client, user, payment, "token-ok")["status"] == "paid"
    assert verify(client, user, payment, "token-ok")["status"] == "paid"
    assert count(m.Invoice) == 1 and google.did(":consume") == 1 and google.did("token") == 1
    books_agree()


def test_test_purchases_are_refused_in_production_unless_allowed(google, monkeypatch):
    google.buy("test-buy", "career_play", "p", "GPA.1", testPurchaseContext={})
    google.sub("test-sub", "m_play", "p", "GPA.2", testPurchase={})
    production = config.get_settings().model_copy(update={"app_env": "production"})
    monkeypatch.setattr(play, "get_settings", lambda: production)
    for token, subscription in (("test-buy", False), ("test-sub", True)):
        with pytest.raises(gateway.BadSignature):
            google.adapter.verify("", token, subscription)
    google.adapter.allow_test = True
    assert google.adapter.verify("", "test-buy", False).state == "purchased"


def test_only_one_item_of_one_is_sold(google):
    google.buy("two-lines", "career_play", "p", "GPA.1")
    google.products["two-lines"]["productLineItem"] *= 2
    google.buy("two-units", "career_play", "p", "GPA.1")
    google.products["two-units"]["productLineItem"][0]["productOfferDetails"]["quantity"] = 2
    for token in ("two-lines", "two-units"):
        with pytest.raises(gateway.BadSignature):
            google.adapter.verify("career_play", token, False)


def test_subscription_states(google):
    for token, state, days, expected in (
        ("a", "ACTIVE", 30, "purchased"), ("b", "IN_GRACE_PERIOD", 3, "purchased"),
        ("c", "CANCELED", 3, "purchased"), ("d", "CANCELED", -1, "cancelled"), ("e", "PENDING", 3, "pending"),
        ("f", "ON_HOLD", 3, "cancelled"), ("g", "EXPIRED", -1, "cancelled"),
    ):  # fmt: skip
        google.sub(token, "m_play", "p", "GPA.1", state, days)
        assert google.adapter.verify("m_play", token, True).state == expected, token
    del google.subscriptions["a"]["lineItems"][0]["expiryTime"]
    assert google.adapter.verify("m_play", "a", True).state == "cancelled"


def test_nothing_is_acknowledged_twice_and_a_failure_is_retried(client, user, google, monkeypatch):
    payment = paid_report(client, user)
    google.buy("token-ok", "career_play", payment, "GPA.1")
    real = google.adapter.acknowledge
    monkeypatch.setattr(google.adapter, "acknowledge", lambda *a: (_ for _ in ()).throw(OSError("down")))
    verify(client, user, payment, "token-ok", 503)
    assert "notAcknowledged" in alerts() and row(m.Payment, id=payment).status == "paid"
    monkeypatch.setattr(google.adapter, "acknowledge", real)
    verify(client, user, payment, "token-ok")
    real("career_play", "token-ok", True)
    assert google.did(":consume") == 1 and count(m.Invoice) == 1


def test_a_product_without_a_store_id_cannot_be_verified(client, user, google, monkeypatch, tmp_path):
    payment = paid_report(client, user)

    def none(data):
        data["reports"]["career"].pop("play_product_id", None)

    use_files(monkeypatch, tmp_path, reports_patch=none)
    assert verify(client, user, payment, "token-ok", 409)["detail"] == "priceUnavailable"


# -- notifications -----------------------------------------------------------------------------------------


def test_a_push_without_googles_signature_is_refused(client, google):
    for token in (jwt(aud="x"), jwt(email="x@y"), jwt(email_verified=False), jwt(iss="x"), jwt(exp=1),
                  jwt()[:-8] + "AAAAAAAA", "a.b", jwt(alg="HS256"), jwt(kid="k2")):  # fmt: skip
        push(client, {"testNotification": {}}, expect=400, token=token)
    for headers in ({}, {"Authorization": "Basic x"}):
        assert client.post("/api/v1/webhooks/play", content=b"{}", headers=headers).status_code == 400
    headers = {"Authorization": f"Bearer {jwt()}"}
    for body in (b"{}", b"[]", b'{"message": {"data": "!"}}'):
        assert client.post("/api/v1/webhooks/play", content=body, headers=headers).status_code == 400
    push(client, {"testNotification": {}, "packageName": "another"}, expect=400)
    assert count(m.WebhookEvent) == 0


def test_without_googles_keys_a_push_is_not_read(client, google, monkeypatch):
    def unavailable(*a):
        raise idtoken.Unavailable

    monkeypatch.setattr(idtoken, "verify_service", unavailable)
    push(client, {"testNotification": {}}, expect=503)


def test_a_purchase_the_app_never_reported_is_granted_and_consumed(client, user, google):
    payment = paid_report(client, user)
    google.buy("token-ok", "career_play", payment, "GPA.1")
    google.down = True
    push(client, bought("token-ok"), expect=503)  # Pub/Sub sends it again
    google.down = False
    assert push(client, bought("token-ok"))["duplicate"] is False
    assert push(client, bought("token-ok"))["duplicate"] is True
    assert push(client, bought("token-ok"), "m2")["duplicate"] is False
    assert row(m.Payment, id=payment).status == "paid" and count(m.Invoice) == 1 and google.did(":consume") == 1
    verify(client, user, payment, "token-ok")  # the app comes late: the same answer
    books_agree()


def test_notifications_that_grant_nothing(client, user, google):
    payment = paid_report(client, user)
    google.buy("waiting0", "career_play", payment, "GPA.1", "PENDING")
    google.buy("cheap", "cheaper", payment, "GPA.2")
    google.buy("stranger", "career_play", "no-such-payment", "GPA.3")
    for n, data in enumerate((
        bought("waiting0"), bought("cheap"), bought("unknown0"), bought("waiting0", 2), bought("stranger"),
        {"testNotification": {}}, subscribed("unknown0"), subscribed("x", 9), voided("GPA.9", 2),
    )):  # fmt: skip
        push(client, data, f"m{n}")
    assert row(m.Payment, id=payment).status == "created" and google.did(":consume") == 0
    assert {"productMismatch", "unknownOrder"} <= alerts()


def test_a_voided_purchase_is_refunded_once_by_either_way(client, user, google):
    payment = recharge(client, user, 20000, platform="android", pay=False)["payment_id"]
    google.buy("token-wallet", "w200", payment, "GPA.W")
    verify(client, user, payment, "token-wallet")
    push(client, voided("GPA.W"))
    assert row(m.Payment, id=payment).status == "refunded"
    assert client.get("/api/v1/me/wallet", headers=user).json()["balance_paise"] == 0
    google.voids = [[{"orderId": "GPA.W"}], [{"orderId": "GPA.later"}, {}]]
    with db.session() as s:
        reconcile.run(s)
        reconcile.run(s)
    push(client, voided("GPA.W"), "again")
    with db.session() as s:  # the same order named by another reference: nothing is left to take back
        core.provider_refunded(s, "play", "GPA.W", "void:other", 0)
        s.commit()
    assert count(m.Refund) == 1 and count(m.CreditNote) == 1
    books_agree()


def test_reconciliation_finds_a_refund_whose_notification_was_lost(client, user, google):
    payment = paid_report(client, user)
    google.buy("token-ok", "career_play", payment, "GPA.1")
    verify(client, user, payment, "token-ok")
    google.down = True
    with db.session() as s:
        reconcile.run(s)
    assert "storeUnreachable" in alerts()
    google.down = False
    google.voids = [[{"orderId": "GPA.1"}]]
    with db.session() as s:
        reconcile.run(s)
    assert row(m.Payment, id=payment).status == "refunded"
    books_agree()


# -- subscriptions -----------------------------------------------------------------------------------------


@pytest.fixture
def plans(monkeypatch, tmp_path, google):
    def both(data):
        data["plans"]["monthly"] |= {"play_product_id": "m_play", "price_paise": 9900,
                                     "gateway_plan_id": "plan_9900"}  # fmt: skip

    use_files(monkeypatch, tmp_path, both)
    return google


def subscription(row_id):
    with db.session() as s:
        return s.get(m.Subscription, row_id)


def test_play_subscription_life(client, user, plans):
    google = plans
    made = subscribe(client, user, platform="android")
    account, sub_id = made["payment"]["store"]["account_id"], made["subscription_id"]
    google.sub("sub-token", "m_play", account, "GPA.S")
    verify(client, user, account, "sub-token")
    assert google.did(":acknowledge") == 1
    first_end = subscription(sub_id).period_end
    push(client, subscribed("sub-token"), "s1")
    assert count(m.Invoice) == 1 and google.did(":acknowledge") == 1

    google.sub("sub-token", "m_play", account, "GPA.S..0", days=60)  # renewed
    push(client, subscribed("sub-token", 2), "s2")
    assert count(m.Invoice) == 2 and subscription(sub_id).period_end > first_end
    verify(client, user, account, "sub-token")  # the app restores the renewed purchase: no second charge
    assert count(m.Payment) == 2

    push(client, subscribed("sub-token", 3), "s3")
    assert subscription(sub_id).cancel_at_period_end
    push(client, subscribed("sub-token", 7), "s4")
    assert not subscription(sub_id).cancel_at_period_end
    google.sub("sub-token", "other", account, "GPA.S..1", days=90)
    push(client, subscribed("sub-token", 2), "s5")
    assert "productMismatch" in alerts() and count(m.Payment) == 2
    google.sub("sub-token", "m_play", account, "GPA.S..0", "ON_HOLD", days=-1)
    push(client, subscribed("sub-token", 5), "s6")
    assert subscription(sub_id).status == "halted"
    push(client, voided("GPA.S..0"), "v1")
    assert row(m.Payment, provider_payment_id="GPA.S..0").status == "refunded"
    books_agree()


def test_a_first_subscription_charge_known_only_from_the_notification(client, user, plans):
    google = plans
    made = subscribe(client, user, platform="android")
    google.sub("sub-token", "m_play", made["payment"]["store"]["account_id"], "GPA.S")
    push(client, subscribed("sub-token"))
    assert subscription(made["subscription_id"]).status == "active" and google.did(":acknowledge") == 1


def test_play_cannot_name_a_gateway_subscription(client, user, plans):
    made = subscribe(client, user, platform="web")
    ref = made["payment"]["gateway"]["subscription_id"]
    plans.sub("sub-token", "m_play", ref, "GPA.S")
    push(client, subscribed("sub-token"))
    assert "unknownSubscription" in alerts() and subscription(made["subscription_id"]).status == "pending"


# -- configuration and transport ---------------------------------------------------------------------------


def settings(monkeypatch, **values):
    for name in ("PLAY_PACKAGE_NAME", "PLAY_SERVICE_ACCOUNT_B64", "PLAY_PUSH_AUDIENCE", "PLAY_PUSH_SERVICE_ACCOUNT",
                 "PAYMENT_GATEWAY"):  # fmt: skip
        monkeypatch.setenv(name, values.get(name, ""))
    config.get_settings.cache_clear()


def test_play_is_off_until_every_setting_is_there(client, monkeypatch):
    good = {"PLAY_PACKAGE_NAME": PACKAGE, "PLAY_PUSH_AUDIENCE": AUDIENCE, "PLAY_PUSH_SERVICE_ACCOUNT": PUSHER,
            "PLAY_SERVICE_ACCOUNT_B64": base64.b64encode(json.dumps(ACCOUNT).encode()).decode()}  # fmt: skip
    for missing in good:
        settings(monkeypatch, **{k: v for k, v in good.items() if k != missing})
        with pytest.raises(gateway.NotConfigured):
            gateway.get_store("play")
        assert client.get("/api/v1/meta").json()["payments"] == {"gateway": False, "play": False}
        assert client.post("/api/v1/webhooks/play", content=b"{}").status_code == 503
    for broken in ("not base64!", base64.b64encode(b"{}").decode(), base64.b64encode(b"[]").decode()):
        settings(monkeypatch, **good | {"PLAY_SERVICE_ACCOUNT_B64": broken})
        with pytest.raises(gateway.NotConfigured):
            gateway.get_store("play")
    settings(monkeypatch, **good | {"PAYMENT_GATEWAY": "fake"})
    assert gateway.get_store("play").package == PACKAGE
    assert client.get("/api/v1/meta").json()["payments"] == {"gateway": True, "play": True}
    with pytest.raises(gateway.NotConfigured):
        gateway.get_store("apple")
    with pytest.raises(gateway.NotConfigured):
        gateway.get_store("play").report_external("p", 1)


def test_the_http_call(monkeypatch):
    def answer(body):
        return lambda request, timeout: io.BytesIO(body)

    monkeypatch.setattr(play.urllib.request, "urlopen", answer(b'{"a": 1}'))
    assert play._http("GET", "https://example.com", {}, None) == {"a": 1}
    monkeypatch.setattr(play.urllib.request, "urlopen", answer(b""))
    assert play._http("POST", "https://example.com", {}, b"") == {}
    for code, raised in ((404, gateway.Rejected), (401, urllib.error.HTTPError), (503, urllib.error.HTTPError)):

        def fail(request, timeout, code=code):
            raise urllib.error.HTTPError(request.full_url, code, "no", {}, None)

        monkeypatch.setattr(play.urllib.request, "urlopen", fail)
        with pytest.raises(raised):
            play._http("GET", "https://example.com", {}, None)
