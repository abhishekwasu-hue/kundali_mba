"""Google Play: purchase verification, consume and acknowledge, real-time developer notifications and voided
purchases, over the Play Developer API (androidpublisher v3). Nothing works until all PLAY_* settings are set."""

import base64
import binascii
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from functools import lru_cache

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

from backend.app import idtoken
from backend.app.config import get_settings
from backend.app.money.gateway import BadSignature, Event, NotConfigured, Rejected, StorePurchase

SCOPE = "https://www.googleapis.com/auth/androidpublisher"
TOKEN_URL = "https://oauth2.googleapis.com/token"  # noqa: S105 - an address
API = "https://androidpublisher.googleapis.com/androidpublisher/v3/applications/"
# subscriptionsv2 states in which the period paid for is the user's
OWNED = ("SUBSCRIPTION_STATE_ACTIVE", "SUBSCRIPTION_STATE_IN_GRACE_PERIOD", "SUBSCRIPTION_STATE_CANCELED")
# subscriptionsv2 state -> our event. A notification only says "look again": its type is not trusted to be current.
STATES = {"SUBSCRIPTION_STATE_ACTIVE": "sub_charged", "SUBSCRIPTION_STATE_IN_GRACE_PERIOD": "sub_charged",
          "SUBSCRIPTION_STATE_CANCELED": "sub_charged", "SUBSCRIPTION_STATE_ON_HOLD": "sub_halted",
          "SUBSCRIPTION_STATE_PAUSED": "sub_halted", "SUBSCRIPTION_STATE_EXPIRED": "sub_cancelled"}  # fmt: skip


def _http(method: str, url: str, headers: dict, data: bytes | None) -> dict:
    request = urllib.request.Request(url, data, headers, method=method)  # noqa: S310 - fixed https URLs
    try:
        with urllib.request.urlopen(request, timeout=20) as reply:  # noqa: S310
            body = reply.read()
    except urllib.error.HTTPError as error:
        if error.code in (400, 404, 410):  # no such purchase; 401/403 are our own fault and are not "no"
            raise Rejected(str(error.code)) from error
        raise
    return json.loads(body) if body else {}


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _paise(money: dict | None) -> tuple[int, str] | None:
    """google.type.Money: whole units (a string) and billionths; a zero part is left out. None when there is no
    amount to read: that is "not known", never a wrong price."""
    if not money or not money.get("currencyCode"):
        return None
    return int(money.get("units", 0)) * 100 + int(money.get("nanos", 0)) // 10_000_000, money["currencyCode"]


def _when(value: str | None) -> datetime | None:
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(UTC).replace(tzinfo=None)


class Play:
    def __init__(self, package: str, account: dict, audience: str, push_account: str, allow_test: bool,
                 call=_http) -> None:  # fmt: skip
        self.package, self.audience, self.push_account = package, audience, push_account
        self.allow_test, self._call = allow_test, call
        self._email = account["client_email"]
        self._key = serialization.load_pem_private_key(account["private_key"].encode(), password=None)
        self._access = ("", 0.0)

    # -- the Developer API -----------------------------------------------------------------------------------

    def _token(self) -> str:
        token, until = self._access
        if time.time() < until:
            return token
        at = int(time.time())
        claims = {"iss": self._email, "scope": SCOPE, "aud": TOKEN_URL, "iat": at, "exp": at + 3600}
        unsigned = ".".join(_b64url(json.dumps(p).encode()) for p in ({"alg": "RS256", "typ": "JWT"}, claims))
        signature = self._key.sign(unsigned.encode(), padding.PKCS1v15(), hashes.SHA256())
        form = urllib.parse.urlencode({"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
                                       "assertion": f"{unsigned}.{_b64url(signature)}"}).encode()  # fmt: skip
        reply = self._call("POST", TOKEN_URL, {"Content-Type": "application/x-www-form-urlencoded"}, form)
        self._access = (reply["access_token"], time.time() + int(reply.get("expires_in", 3600)) - 60)
        return self._access[0]

    def _api(self, method: str, path: str, body: dict | None = None) -> dict:
        headers = {"Authorization": f"Bearer {self._token()}", "Content-Type": "application/json"}
        data = None if body is None else json.dumps(body).encode()
        return self._call(method, f"{API}{urllib.parse.quote(self.package, safe='')}/{path}", headers, data)

    def _product(self, token: str) -> dict:
        return self._api("GET", f"purchases/productsv2/tokens/{urllib.parse.quote(token, safe='')}")

    def _subscription(self, token: str) -> dict:
        return self._api("GET", f"purchases/subscriptionsv2/tokens/{urllib.parse.quote(token, safe='')}")

    def _purchase(self, token: str, subscription: bool) -> tuple[StorePurchase, str]:
        """What Google says about a token, and the subscription's state. Raises BadSignature when it is not a
        purchase we can act on."""
        try:
            data = self._subscription(token) if subscription else self._product(token)
        except Rejected as error:
            raise BadSignature("unknown purchase") from error
        test = "testPurchase" if subscription else "testPurchaseContext"
        if test in data and not self.allow_test and get_settings().production:
            raise BadSignature("test purchase")
        items = data.get("lineItems" if subscription else "productLineItem") or []
        if len(items) != 1:  # we sell one thing at a time
            raise BadSignature("line items")
        item = items[0]
        if subscription:
            end = _when(item.get("expiryTime"))
            state = data.get("subscriptionState", "")
            owned = state in OWNED and end is not None and end > datetime.now(UTC).replace(tzinfo=None)
            offer = item.get("offerDetails") or {}
            plan = item.get("autoRenewingPlan")
            recurring, currency = _paise((plan or {}).get("recurringPrice")) or (None, "")
            bought = StorePurchase(
                item.get("latestSuccessfulOrderId", ""), item.get("productId", ""),
                (data.get("externalAccountIdentifiers") or {}).get("obfuscatedExternalAccountId", ""),
                "purchased" if owned else "pending" if state == "SUBSCRIPTION_STATE_PENDING" else "cancelled", end,
                base_plan_id=offer.get("basePlanId", ""), offer_id=offer.get("offerId", ""),
                recurring_paise=recurring, recurring_currency=currency,
            )  # fmt: skip
        else:
            details = item.get("productOfferDetails") or {}
            if details.get("quantity", 1) != 1:
                raise BadSignature("quantity")
            state = (data.get("purchaseStateContext") or {}).get("purchaseState", "")
            bought = StorePurchase(
                data.get("orderId", ""), item.get("productId", ""), data.get("obfuscatedExternalAccountId", ""),
                {"PURCHASED": "purchased", "PENDING": "pending"}.get(state, "cancelled"),
                offer_id=details.get("offerId", ""),
            )  # fmt: skip
        if bought.state == "purchased" and bought.transaction_id:
            if not bought.product_id or (subscription and not bought.base_plan_id):
                raise RuntimeError("what was bought is not readable")
            self._price(bought)
        return bought, state

    def _price(self, bought: StorePurchase) -> None:
        """The price the item was listed at, from the order. Not what the buyer paid (`total`): Google takes its own
        discounts and Play Points off that and still pays us the listed price."""
        try:
            order = self._api("GET", f"orders/{urllib.parse.quote(bought.transaction_id, safe='')}")
        except Rejected as error:  # not readable yet: ask again later, never assume the price
            raise RuntimeError("order not readable") from error
        lines = [x for x in order.get("lineItems") or [] if x.get("productId") == bought.product_id]
        price = _paise(lines[0].get("listingPrice")) if lines else None
        if price is None:
            raise RuntimeError("listed price not readable")
        bought.amount_paise, bought.currency = price
        bought.tax_inclusive = (order.get("orderDetails") or {}).get("taxInclusive") is True

    def refund(self, order_id: str) -> None:
        self._api("POST", f"orders/{urllib.parse.quote(order_id, safe='')}:refund?revoke=true")

    def verify(self, product_id: str, token: str, subscription: bool) -> StorePurchase:
        return self._purchase(token, subscription)[0]

    def acknowledge(self, product_id: str, token: str, consumable: bool) -> None:
        """Consumes a one-time product (which also acknowledges it) or acknowledges a subscription. Safe to
        repeat: what is already done is left alone."""
        path = f"{urllib.parse.quote(product_id, safe='')}/tokens/{urllib.parse.quote(token, safe='')}"
        if consumable:
            details = self._product(token)["productLineItem"][0].get("productOfferDetails") or {}
            if details.get("consumptionState") != "CONSUMPTION_STATE_CONSUMED":
                self._api("POST", f"purchases/products/{path}:consume")
        elif self._subscription(token).get("acknowledgementState") != "ACKNOWLEDGEMENT_STATE_ACKNOWLEDGED":
            self._api("POST", f"purchases/subscriptions/{path}:acknowledge", {})

    def report_external(self, payment_id: str, amount_paise: int) -> None:
        """User choice billing needs the externalTransactionToken from the app, which the app does not collect:
        keep `play_user_choice` off. The caller records that this purchase was not reported."""
        raise NotConfigured("user choice billing")

    # -- what Google tells us -------------------------------------------------------------------------------

    def voided(self, since: datetime) -> list[Event]:
        """Refunds, revocations and chargebacks of the last 30 days (the API keeps no more)."""
        query = {"type": 1, "startTime": int(since.replace(tzinfo=UTC).timestamp() * 1000)}
        events = []
        while True:
            reply = self._api("GET", f"purchases/voidedpurchases?{urllib.parse.urlencode(query)}")
            events += [_void(row["orderId"]) for row in reply.get("voidedPurchases", []) if row.get("orderId")]
            query["token"] = (reply.get("tokenPagination") or {}).get("nextPageToken")
            if not query["token"]:
                return events

    def parse_notification(self, headers: dict, body: bytes) -> Event:
        """A real-time developer notification pushed by Pub/Sub. The push is authenticated by Google's signed
        token; what was bought is then asked of the Developer API, never taken from the message."""
        scheme, _, bearer = headers.get("authorization", "").partition(" ")
        try:
            if scheme != "Bearer":
                raise BadSignature("play push")
            idtoken.verify_service(bearer, self.audience, self.push_account)
        except idtoken.BadToken as error:
            raise BadSignature("play push") from error
        except idtoken.Unavailable as error:
            raise NotConfigured("google keys") from error
        try:
            message = json.loads(body)["message"]
            data = json.loads(base64.b64decode(message["data"]))
            if data["packageName"] != self.package:
                raise BadSignature("another app")
            event = self._event(data)
            event.event_id = str(message["messageId"])
        except (KeyError, TypeError, binascii.Error) as error:
            raise BadSignature("play message") from error
        return event

    def _event(self, data: dict) -> Event:
        ignored = Event("", "ignored")
        if note := data.get("voidedPurchaseNotification"):
            # a partial refund of a quantity cannot happen: one is sold at a time
            return _void(note["orderId"]) if note.get("refundType", 1) == 1 else ignored
        subscription = "subscriptionNotification" in data
        note = data.get("subscriptionNotification" if subscription else "oneTimeProductNotification")
        if not note or (not subscription and note["notificationType"] != 1):
            return ignored
        token = note["purchaseToken"]
        try:
            bought, state = self._purchase(token, subscription)
        except BadSignature:
            return ignored
        kind = STATES.get(state) if subscription else "paid"
        # a cancelled subscription whose period is over has ended
        if kind == "sub_charged" and state == "SUBSCRIPTION_STATE_CANCELED" and bought.state != "purchased":
            kind = "sub_cancelled"
        if kind is None or (kind in ("paid", "sub_charged") and (bought.state != "purchased"
                                                                 or not bought.transaction_id)):  # fmt: skip
            return ignored
        end = bought.period_end
        cancelling = kind == "sub_charged" and state == "SUBSCRIPTION_STATE_CANCELED"
        return Event(
            "", kind, order_ref=bought.account_id, subscription_ref=bought.account_id,
            payment_ref=bought.transaction_id, product_id=bought.product_id, token=token,
            resumed=kind == "sub_charged" and not cancelling, cancelling=cancelling,
            amount_paise=bought.amount_paise or 0, amount_known=bought.amount_paise is not None,
            currency=bought.currency, tax_inclusive=bought.tax_inclusive, base_plan_id=bought.base_plan_id,
            offer_id=bought.offer_id, recurring_paise=bought.recurring_paise,
            recurring_currency=bought.recurring_currency,
            period_end=int(end.replace(tzinfo=UTC).timestamp()) if end else None,
        )  # fmt: skip


def _void(order_id: str) -> Event:
    """A whole purchase taken back. No amount: it is whatever of the payment is not refunded yet."""
    return Event(f"void:{order_id}", "refunded", payment_ref=order_id, refund_ref=f"void:{order_id}")


@lru_cache(maxsize=2)
def _build(package: str, encoded: str, audience: str, push_account: str, allow_test: bool) -> Play:
    account = json.loads(base64.b64decode(encoded, validate=True))
    return Play(package, account, audience, push_account, allow_test)


def from_settings() -> Play:
    s = get_settings()
    needed = (s.play_package_name, s.play_service_account_b64, s.play_push_audience, s.play_push_service_account)
    if not all(needed):
        raise NotConfigured("play")
    try:
        return _build(*needed, s.play_allow_test_purchases)
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        raise NotConfigured("play credentials") from error
