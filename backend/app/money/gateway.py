"""Payment providers. The gateway is Razorpay-shaped; "fake" behaves the same without a network. The store
adapters (Play, Apple) refuse everything until one is installed for a configured store."""

import base64
import hashlib
import hmac
import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Protocol

from backend.app.config import get_settings
from backend.app.security import new_id


class NotConfigured(RuntimeError):
    pass


class BadSignature(ValueError):
    pass


class Rejected(RuntimeError):
    """The provider answered and said no: nothing happened there."""


@dataclass
class Event:
    event_id: str
    type: str  # paid|failed|refunded|refund_failed|chargeback_*|transfer_*|sub_charged|sub_cancelled|sub_halted|ignored
    order_ref: str = ""
    payment_ref: str = ""
    subscription_ref: str = ""
    refund_ref: str = ""
    amount_paise: int = 0
    currency: str = "INR"
    period_end: int | None = None  # unix seconds
    product_id: str = ""  # store events: what the store says was bought
    token: str = ""  # store events: the purchase token, to acknowledge after the grant
    resumed: bool = False  # the store says the subscription is set to renew
    cancelling: bool = False  # the store says it will not renew, though the paid period runs
    amount_known: bool = False  # amount_paise is the price the store listed; else it is not told
    tax_inclusive: bool = True
    base_plan_id: str = ""
    offer_id: str = ""
    recurring_paise: int | None = None  # subscriptions: the price of the next periods, before tax
    recurring_currency: str = ""


@dataclass
class StorePurchase:
    transaction_id: str
    product_id: str
    account_id: str  # obfuscatedAccountId / appAccountToken: our payment id
    state: str = "purchased"  # purchased|pending|cancelled
    period_end: datetime | None = None  # subscriptions: paid up to (naive UTC)
    amount_paise: int | None = None  # the listed price; None = the store does not tell
    tax_inclusive: bool = True  # whether that price has the tax in it
    currency: str = "INR"
    base_plan_id: str = ""
    offer_id: str = ""
    recurring_paise: int | None = None
    recurring_currency: str = ""


class Store(Protocol):
    def verify(self, product_id: str, token: str, subscription: bool) -> StorePurchase: ...
    def acknowledge(self, product_id: str, token: str, consumable: bool) -> None: ...
    def parse_notification(self, headers: dict, body: bytes) -> Event: ...  # raises BadSignature
    def report_external(self, payment_id: str, amount_paise: int) -> None: ...
    def refund(self, order_id: str) -> None: ...  # give the money back and take the purchase away
    def voided(self, since: datetime) -> list[Event]: ...  # refunds and revocations recorded by the store


# Adapters put here replace the built-in ones (tests). Play is built from the environment (money/play.py);
# there is no Apple adapter yet.
STORES: dict[str, Store] = {}


def get_store(name: str) -> Store:
    if name in STORES:
        return STORES[name]
    if name == "play":
        from backend.app.money import play  # it uses this module

        return play.from_settings()
    raise NotConfigured(name)


def _https(key_id: str, secret: str, method: str, path: str, body: dict | None, idempotency: str) -> dict:
    basic = base64.b64encode(f"{key_id}:{secret}".encode()).decode()
    headers = {"Authorization": f"Basic {basic}", "Content-Type": "application/json"}
    if idempotency:
        refund = path.endswith("/refund")
        headers["X-Refund-Idempotency" if refund else "X-Transfer-Idempotency"] = idempotency
    data = None if body is None else json.dumps(body).encode()
    base = "https://api.razorpay.com" if path.startswith("/v2/") else "https://api.razorpay.com/v1"
    request = urllib.request.Request(f"{base}{path}", data, headers, method=method)  # noqa: S310
    try:
        with urllib.request.urlopen(request, timeout=20) as reply:  # noqa: S310
            return json.load(reply)
    except urllib.error.HTTPError as error:
        if 400 <= error.code < 500 and error.code not in (408, 409, 429):
            raise Rejected(str(error.code)) from error
        raise


class Razorpay:
    def __init__(self, key_id: str, secret: str, webhook_secret: str, call=_https) -> None:
        self.key_id, self._secret, self._webhook_secret, self._call = key_id, secret, webhook_secret, call

    def _send(self, method: str, path: str, body: dict | None = None, idempotency: str = "") -> dict:
        return self._call(self.key_id, self._secret, method, path, body, idempotency)

    def create_order(self, amount_paise: int, currency: str, receipt: str) -> str:
        return self._send("POST", "/orders", {"amount": amount_paise, "currency": currency, "receipt": receipt})["id"]

    def plan_amount(self, plan_ref: str) -> int:
        """What the gateway will charge for one period of this plan."""
        return int(self._send("GET", f"/plans/{plan_ref}")["item"]["amount"])

    def create_subscription(self, plan_ref: str, total_count: int, offer_id: str = "") -> str:
        body = {"plan_id": plan_ref, "total_count": total_count} | ({"offer_id": offer_id} if offer_id else {})
        return self._send("POST", "/subscriptions", body)["id"]

    def cancel_subscription(self, subscription_id: str, at_cycle_end: bool = True) -> None:
        body = {"cancel_at_cycle_end": int(at_cycle_end)}
        self._send("POST", f"/subscriptions/{subscription_id}/cancel", body)

    def pause_subscription(self, subscription_id: str) -> None:
        """No debit is made while paused (a skipped renewal)."""
        self._send("POST", f"/subscriptions/{subscription_id}/pause", {"pause_at": "now"})

    def resume_subscription(self, subscription_id: str) -> None:
        self._send("POST", f"/subscriptions/{subscription_id}/resume", {"resume_at": "now"})

    def subscription_status(self, subscription_id: str) -> str:
        return self._send("GET", f"/subscriptions/{subscription_id}").get("status", "")

    def refund(self, payment_id: str, amount_paise: int, idempotency: str) -> tuple[str, str]:
        body = {"amount": amount_paise, "receipt": idempotency}
        reply = self._send("POST", f"/payments/{payment_id}/refund", body, idempotency)
        return reply["id"], reply.get("status", "pending")

    def refund_status(self, refund_id: str) -> str:
        return self._send("GET", f"/refunds/{refund_id}").get("status", "")

    def order_status(self, order_id: str) -> str:
        return self._send("GET", f"/orders/{order_id}").get("status", "")

    def captured_payments(self, order_id: str) -> list[tuple[str, int, str]]:
        """(payment id, amount, currency) of every payment of this order that the gateway has captured."""
        items = self._send("GET", f"/orders/{order_id}/payments").get("items", [])
        return [(p["id"], int(p["amount"]), p.get("currency") or "INR") for p in items if p.get("status") == "captured"]

    # -- payouts to astrologers (Route). The bank and identity details stay with the gateway's KYC.

    def create_linked_account(self, reference: str, name: str, email: str, phone: str) -> str:
        body = {"type": "route", "reference_id": reference, "legal_business_name": name, "contact_name": name,
                "business_type": "individual", "email": email, "phone": phone}  # fmt: skip
        return self._send("POST", "/v2/accounts", body)["id"]

    def linked_account_status(self, account_id: str) -> str:
        return self._send("GET", f"/v2/accounts/{account_id}").get("status", "")

    def transfer(self, account_id: str, amount_paise: int, idempotency: str) -> tuple[str, str]:
        """(transfer id, status). Only "processed" means the money went."""
        body = {"account": account_id, "amount": amount_paise, "currency": "INR", "notes": {"payout": idempotency}}
        reply = self._send("POST", "/transfers", body, idempotency)
        return reply["id"], reply.get("status") or ""

    def transfer_status(self, transfer_id: str) -> str:
        return self._send("GET", f"/transfers/{transfer_id}").get("status") or ""

    def find_transfer(self, reference: str, since: datetime) -> tuple[str, str] | None:
        """The transfer whose note names this payout. None only when all transfers since then were looked through."""
        start = int(since.replace(tzinfo=UTC).timestamp()) - 3600
        for skip in range(0, 2000, 100):
            items = self._send("GET", f"/transfers?from={start}&count=100&skip={skip}")["items"]
            for item in items:
                notes = item.get("notes")
                if isinstance(notes, dict) and notes.get("payout") == reference:
                    return item["id"], item.get("status") or ""
            if len(items) < 100:
                return None
        raise RuntimeError("too many transfers to search")

    def reverse_transfer(self, transfer_id: str, idempotency: str) -> None:
        """Take back what is still with the astrologer. Razorpay does not deduplicate reversals, so the transfer is
        read first: a repeat after a lost reply finds nothing left and does nothing."""
        transfer = self._send("GET", f"/transfers/{transfer_id}")
        amount, reversed_ = int(transfer.get("amount") or 0), int(transfer.get("amount_reversed") or 0)
        if transfer.get("status") == "reversed" or (amount and reversed_ >= amount):
            return
        body = {"amount": amount - reversed_} if reversed_ else {}
        self._send("POST", f"/transfers/{transfer_id}/reversals", body, idempotency)

    def sign(self, body: bytes) -> str:
        return hmac.new(self._webhook_secret.encode(), body, hashlib.sha256).hexdigest()

    def parse_webhook(self, headers: dict, body: bytes) -> Event:
        given = headers.get("x-razorpay-signature", "")
        if not hmac.compare_digest(given.encode(), self.sign(body).encode()):
            raise BadSignature("razorpay")
        data = json.loads(body)
        name, payload = data.get("event", ""), data.get("payload", {})

        def entity(kind: str) -> dict:
            return payload.get(kind, {}).get("entity", {})

        payment, refund, sub = entity("payment"), entity("refund"), entity("subscription")
        event = Event(headers.get("x-razorpay-event-id") or hashlib.sha256(body).hexdigest(), "ignored")
        event.order_ref, event.payment_ref = payment.get("order_id") or "", payment.get("id") or ""
        event.amount_paise, event.currency = int(payment.get("amount") or 0), payment.get("currency") or "INR"
        # a subscription's charge has its own order and invoice; it is handled by subscription.charged alone
        if name in ("payment.captured", "order.paid") and not payment.get("invoice_id"):
            event.type = "paid"
        elif name == "payment.failed":
            event.type = "failed"
        elif name in ("refund.processed", "refund.failed"):
            event.type = "refunded" if name == "refund.processed" else "refund_failed"
            event.refund_ref = refund.get("id") or ""
            event.payment_ref, event.amount_paise = refund.get("payment_id") or "", int(refund.get("amount") or 0)
        elif name.startswith("payment.dispute."):
            dispute, stage = entity("dispute"), name.rsplit(".", 1)[1]
            event.type = "chargeback_" + {"lost": "lost", "won": "won", "closed": "won"}.get(stage, "open")
            event.refund_ref = dispute.get("id") or ""
            event.payment_ref = dispute.get("payment_id") or event.payment_ref
            event.amount_paise = int(dispute.get("amount") or 0)
        elif name in ("transfer.processed", "transfer.failed"):
            transfer, notes = entity("transfer"), entity("transfer").get("notes")
            event.type = "transfer_" + name.rsplit(".", 1)[1]
            event.payment_ref = transfer.get("id") or ""
            event.order_ref = (notes.get("payout") or "") if isinstance(notes, dict) else ""
        elif name.startswith("subscription."):
            event.subscription_ref, event.period_end = sub.get("id") or "", sub.get("current_end")
            kinds = {"charged": "sub_charged", "cancelled": "sub_cancelled", "completed": "sub_cancelled",
                     "halted": "sub_halted"}  # fmt: skip
            event.type = kinds.get(name.split(".")[1], "ignored")
        return event


def _fake_call(key_id, secret, method, path, body, idempotency) -> dict:
    if path == "/v2/accounts":
        return {"id": "acc_" + new_id()[:14]}
    if path.startswith("/v2/accounts/"):
        return {"status": "activated"}
    if method == "GET" and path.startswith("/transfers?"):
        return {"items": []}
    if path == "/transfers":
        return {"id": "trf_" + idempotency[:14], "status": "processed"}
    if method == "GET" and path.startswith("/transfers/"):
        return {"status": "processed"}
    if path.startswith("/transfers/"):
        return {"id": "rvrsl_" + idempotency[:14]}
    if path.startswith("/orders/") and path.endswith("/payments"):
        return {"items": []}
    if path == "/orders":
        return {"id": "order_" + new_id()[:14]}
    if path == "/subscriptions":
        return {"id": "sub_" + new_id()[:14]}
    if path.startswith("/plans/"):  # a fake plan is named after its amount: plan_9900
        return {"item": {"amount": int(path.rsplit("_", 1)[-1])}}
    if method == "GET" and path.startswith("/subscriptions/"):
        return {"status": "active"}
    if path.startswith("/refunds/"):
        return {"status": "pending"}
    if path.endswith("/refund"):
        return {"id": "rfnd_" + idempotency[:14], "status": "processed"}
    return {"status": "created"}


def get_gateway() -> Razorpay:
    s = get_settings()
    if s.payment_gateway == "fake" and not s.production:
        return Razorpay("rzp_test_fake", "", s.razorpay_webhook_secret or "fake-webhook-secret", _fake_call)
    if s.payment_gateway == "razorpay" and s.razorpay_key_id and s.razorpay_key_secret and s.razorpay_webhook_secret:
        return Razorpay(s.razorpay_key_id, s.razorpay_key_secret, s.razorpay_webhook_secret)
    raise NotConfigured("gateway")
