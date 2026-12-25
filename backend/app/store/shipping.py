"""Delivery of goods. No courier is built in: "manual" (staff type the tracking number) is the default, "fake" is
for tests and development. A courier's adapter implements `ShippingProvider`; its webhook must be signed."""

import hashlib
import hmac
import json
import logging
from dataclasses import dataclass
from typing import Annotated, Protocol

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.exc import IntegrityError

from backend.app.config import get_settings
from backend.app.db import now
from backend.app.deps import DB
from backend.app.money import billing, core
from backend.app.money.events import stored_body
from backend.app.money.gateway import BadSignature, NotConfigured
from backend.app.money.models import WebhookEvent
from backend.app.money.routes import raw_body
from backend.app.security import encrypt
from backend.app.store import orders

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["G"])
MOVES = {"shipped": {"paid": ("shipped",)}, "delivered": {"paid": ("shipped", "delivered"), "shipped": ("delivered",)}}


@dataclass
class ShippingEvent:
    event_id: str
    order_id: str
    status: str  # shipped | delivered; anything else is recorded and ignored
    tracking: str = ""


class ShippingProvider(Protocol):
    def create(self, order_id: str, typed: str) -> str:
        """The tracking number of a shipment; `typed` is what staff entered."""

    def parse_webhook(self, headers: dict[str, str], body: bytes) -> ShippingEvent:
        """Checks the signature; raises BadSignature or ValueError."""


class Manual:
    def create(self, order_id: str, typed: str) -> str:
        return typed

    def parse_webhook(self, headers: dict[str, str], body: bytes) -> ShippingEvent:
        raise NotConfigured("no courier")


class Fake:
    """Signed with HMAC-SHA256 of the body in `x-shipping-signature`."""

    def create(self, order_id: str, typed: str) -> str:
        return typed or f"FAKE-{order_id[:12]}"

    def sign(self, body: bytes) -> str:
        secret = get_settings().shipping_webhook_secret
        if not secret:
            raise NotConfigured("SHIPPING_WEBHOOK_SECRET")
        return hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()

    def parse_webhook(self, headers: dict[str, str], body: bytes) -> ShippingEvent:
        if not hmac.compare_digest(self.sign(body), headers.get("x-shipping-signature", "")):
            raise BadSignature("shipping")
        data = json.loads(body)
        fields = [data.get(k, "") for k in ("event_id", "order_id", "status", "tracking")]
        if not all(isinstance(v, str) for v in fields) or not fields[0] or not fields[1]:
            raise ValueError("bad event")
        return ShippingEvent(fields[0][:128], fields[1][:32], fields[2][:20], fields[3][:120])


def get_shipping() -> ShippingProvider:
    s = get_settings()
    if s.shipping_provider == "manual":
        return Manual()
    if s.shipping_provider == "fake" and not s.production:
        return Fake()
    raise NotConfigured("SHIPPING_PROVIDER")


def apply(db: DB, event: ShippingEvent) -> None:
    """Moves a parcel forward only, by the rules staff follow. The caller commits."""
    payment, row = orders.lock(db, event.order_id)
    steps = MOVES.get(event.status, {}).get(row.status) if row and row.kind == "physical" else None
    if not steps:
        return
    if row.status == "paid" and orders.refund_blocks(db, payment):
        core.alert(db, "shippedWhileRefunding", row.id)
        return
    row.status, row.tracking = steps[-1], event.tracking or row.tracking
    if row.status == "delivered":
        row.delivered_at = now()
    billing.audit(db, "shipping", f"order_{row.status}", row.id)


@router.post("/webhooks/shipping")
def shipping_webhook(request: Request, db: DB, body: Annotated[bytes, Depends(raw_body)]):
    if len(body) > 32_000:
        raise HTTPException(413, "request too large")
    headers = {k.lower(): v for k, v in request.headers.items()}
    try:
        event = get_shipping().parse_webhook(headers, body)
    except NotConfigured as error:
        raise HTTPException(503, "shippingUnavailable") from error
    except (BadSignature, ValueError, AttributeError, TypeError) as error:
        raise HTTPException(400, "badSignature") from error
    seen = WebhookEvent(provider="shipping", event_id=event.event_id, raw_enc=encrypt(stored_body(body)),
                        processed_at=now())  # fmt: skip
    db.add(seen)
    try:
        db.flush()  # a second delivery waits here for the first and then fails
    except IntegrityError:
        db.rollback()
        return {"ok": True, "duplicate": True}
    apply(db, event)
    db.commit()
    return {"ok": True, "duplicate": False}
