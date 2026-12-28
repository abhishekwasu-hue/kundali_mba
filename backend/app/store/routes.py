"""Module G (store, puja booking) and the live sessions of module E. A module flag stops new orders only: order
history, cancellation, returns and refunds are always on."""

import json
from datetime import UTC, datetime, timedelta
from typing import Annotated, Literal

from fastapi import APIRouter, Header, HTTPException, Query, Request
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import select, update

from backend.app.config import get_settings
from backend.app.consult import providers
from backend.app.consult.common import adult
from backend.app.consult.models import Astrologer
from backend.app.db import User, now
from backend.app.deps import DB, Me, require, token_user, write_limit
from backend.app.flags import any_feature, enabled, feature
from backend.app.money import billing, core
from backend.app.money.gateway import NotConfigured, get_gateway
from backend.app.money.routes import Platform, buyer, page
from backend.app.security import decrypt, encrypt, new_id
from backend.app.store import content, orders, payouts, shipping
from backend.app.store.models import LiveSession, PujaPartner, PujaSlot, StoreItem, StoreOrder
from backend.app.trust import guard

router = APIRouter(prefix="/api/v1", tags=["G"])
Key = Annotated[str | None, Header(alias="Idempotency-Key")]
Lang = Literal["mr", "hi", "en"]
Id = Annotated[str, Field(max_length=32)]
SWITCH = {"physical": "store", "puja": "puja"}
LIVE_EARLY = timedelta(minutes=10)


class Line(BaseModel):
    item_id: Id
    qty: int = Field(ge=1, le=10)


class Address(BaseModel):
    """Delivery address of goods; for a puja only the name and phone number are used."""

    name: str = Field(min_length=2, max_length=80)
    phone: str = Field(pattern=r"^[6-9]\d{9}$")
    line1: str = Field("", max_length=160)
    line2: str = Field("", max_length=160)
    city: str = Field("", max_length=60)
    state: str = Field("", max_length=60)
    pincode: str = Field("", pattern=r"^(\d{6})?$")
    note: str = Field("", max_length=200)


class Cart(BaseModel):
    """Goods (`lines`) or places in one puja slot (`slot_id`, `places`)."""

    platform: Platform
    country: str = Field("IN", pattern=r"^[A-Z]{2}$")
    lang: Lang = "mr"
    lines: list[Line] = Field([], max_length=10)
    slot_id: Id | None = None
    places: int = Field(1, ge=1, le=10)


class OrderIn(Cart):
    address: Address
    expected_total_paise: int = Field(gt=0)  # what the buyer saw; a changed price is not charged silently


class Returned(BaseModel):
    reason: str = Field(min_length=3, max_length=300)


def _iso(at: datetime | None) -> str | None:
    return at.isoformat() + "Z" if at else None


def _priced(db, cart: Cart) -> tuple[str, str, list[dict]]:
    """(kind, slot, lines) with the server's prices; 404 for what is not on sale or whose module is off."""
    if bool(cart.lines) == bool(cart.slot_id):
        raise HTTPException(422, "badOrder")
    kind = "puja" if cart.slot_id else "physical"
    if not enabled(db, SWITCH[kind]):
        raise HTTPException(404, "featureOff")
    if cart.slot_id:
        slot = db.get(PujaSlot, cart.slot_id)
        if slot is None or slot.starts_at <= now():
            raise HTTPException(404, "not found")
        wanted = {slot.item_id: cart.places}
    else:
        wanted = {}
        for line in cart.lines:
            wanted[line.item_id] = wanted.get(line.item_id, 0) + line.qty
    lines = []
    for item_id, qty in wanted.items():
        item = db.get(StoreItem, item_id)
        if item is None or not item.active or item.kind != kind:
            raise HTTPException(404, "not found")
        lines.append({"item_id": item_id, "name": orders.names(item, cart.lang), "qty": qty,
                      "unit_paise": item.price_paise})  # fmt: skip
    return kind, cart.slot_id or "", lines


def item_view(db, row: StoreItem, lang: str) -> dict:
    out = {"id": row.id, "kind": row.kind, "name": orders.names(row, lang),
           "about": json.loads(row.about).get(lang, ""), "price_paise": row.price_paise, "currency": "INR"}  # fmt: skip
    if row.kind == "physical":
        return {**out, "available": row.stock > 0}
    slots = db.scalars(select(PujaSlot).where(PujaSlot.item_id == row.id, PujaSlot.starts_at > now())
                       .order_by(PujaSlot.starts_at).limit(30))  # fmt: skip
    return {**out, "slots": [{"id": s.id, "starts_at": _iso(s.starts_at), "left": s.capacity - s.booked}
                             for s in slots]}  # fmt: skip


@router.get("/store/items", dependencies=[any_feature("store", "puja")])
def items(request: Request, db: DB, lang: Lang = "mr", kind: Literal["physical", "puja"] = "physical"):
    if not enabled(db, SWITCH[kind]):
        raise HTTPException(404, "featureOff")
    found = token_user(db, request.headers.get("authorization", ""))
    if found and guard.remedies_suppressed(db, found[0].id):  # a quiet period: nothing is offered for sale
        return {"items": []}
    rows = db.scalars(select(StoreItem).where(StoreItem.kind == kind, StoreItem.active).order_by(StoreItem.created_at))
    return {"items": [item_view(db, row, lang) for row in rows]}


@router.post("/store/price", dependencies=[any_feature("store", "puja"), write_limit])
def price(db: DB, me: Me, body: Cart):
    kind, _, lines = _priced(db, body)
    total = sum(line["qty"] * line["unit_paise"] for line in lines)
    fee = orders.shipping_fee(kind, total)
    return {**orders.preview(db, orders.PRODUCT[kind], total + fee, body.platform, body.country),
            "shipping_paise": fee}  # fmt: skip


def order_view(db, row: StoreOrder) -> dict:
    session = db.get(PujaSlot, row.ref_id) if row.kind == "puja" else None
    live = db.get(LiveSession, row.ref_id) if row.kind == "live" else None
    at = session.starts_at if session else live.starts_at if live else None
    payment = _payment(db, row)
    owed = payment.amount_paise if orders.pay_left(payment, row) else None
    return {
        "id": row.id, "kind": row.kind, "status": row.status, "lines": orders.lines_of(row),
        "price_paise": row.total_paise, "shipping_paise": row.shipping_paise,
        "tracking": row.tracking, "starts_at": _iso(at),
        "live_id": row.ref_id if live else None, "created_at": _iso(row.created_at),
        "can_cancel": orders.may_cancel(db, payment, row) is None, "can_return": orders.return_open(row),
        "product": orders.PRODUCT[row.kind], "can_pay": owed is not None, "pay_paise": owed,
    }  # fmt: skip


def _payment(db, row: StoreOrder):
    from backend.app.money.models import Payment

    return db.scalars(select(Payment).where(Payment.target_id == row.id, Payment.ungranted.is_(False))).first()


def _buy(db, me: User, row: StoreOrder, platform: str, country: str, expected: int, wallet: bool = False) -> dict:
    """The quote and payment intent of a new order, from the server's own total."""
    quote = billing.make_quote(db, me.id, orders.PRODUCT[row.kind], row.id, platform=platform, country=country)
    if quote.total_paise != expected:
        raise HTTPException(409, "priceChanged")
    quote.used = True
    if wallet:
        payment = core.pay_from_wallet(db, me, quote, row.id)
        intent = {"payment_id": payment.id, "path": "wallet", "amount_paise": payment.amount_paise}
    else:
        intent = core.create_intent(db, me, quote, row.id)[1]
    return {"order": order_view(db, row), "quote": billing.quote_view(quote), "payment": intent}


def _still_open(db, reply: dict) -> dict:
    """Run on a first reply and on a replayed one: money is asked for only while the order waits for it, and the
    payment sheet is told how long that is."""
    intent = reply["payment"]
    if intent is None or intent["path"] == "wallet":
        return reply
    row = db.get(StoreOrder, reply["order"]["id"], populate_existing=True)
    left = int((row.hold_until - now()).total_seconds()) if row and row.status == "awaiting_payment" else 0
    if left <= 0:
        raise HTTPException(409, "orderState")
    return {**reply, "payment": {**intent, "expires_in": left}}


@router.post("/store/orders", status_code=201, dependencies=[any_feature("store", "puja"), write_limit])
def create_order(db: DB, me: Me, body: OrderIn, key: Key = None):
    buyer(me)

    def work() -> dict:
        kind, slot, lines = _priced(db, body)
        address = body.address
        if kind == "physical" and not all((address.line1, address.city, address.state, address.pincode)):
            raise HTTPException(422, "addressNeeded")
        orders.check_caps(db, me.id, lines)
        row = orders.new(db, me.id, kind, slot, lines, address.model_dump())
        reply = _buy(db, me, row, body.platform, body.country, body.expected_total_paise)
        orders.hold(db, row)  # after the gateway was asked: the stock row is locked only until the commit
        return reply

    return _still_open(db, core.idempotent(db, me.id, "store_order", key, body.model_dump(mode="json"), work))


@router.get("/store/orders")
def list_orders(db: DB, me: Me, cursor: str | None = None, limit: int = Query(30, ge=1, le=100)):
    return page(db, StoreOrder, me, StoreOrder.created_at, cursor, limit, lambda r: order_view(db, r))


def _mine(db, me: User, order_id: str):
    payment, row = orders.lock(db, order_id)
    if row is None or row.user_id != me.id:
        raise HTTPException(404, "not found")
    return payment, row


@router.get("/store/orders/{order_id}")
def get_order(order_id: str, db: DB, me: Me):
    row = db.get(StoreOrder, order_id)
    if row is None or row.user_id != me.id:
        raise HTTPException(404, "not found")
    return {**order_view(db, row), "address": decrypt(row.address_enc) if row.address_enc else None}


@router.post("/store/orders/{order_id}/pay",
             dependencies=[any_feature("store", "puja", "live_sessions"), write_limit])  # fmt: skip
def pay_order(order_id: str, db: DB, me: Me):
    """The unpaid order's own gateway order again, after a sheet that closed without paying. Nothing new is made."""
    buyer(me)
    payment, row = _mine(db, me, order_id)
    left = orders.pay_left(payment, row)
    if not left:
        raise HTTPException(409, "orderState")
    try:
        gateway = get_gateway()
    except NotConfigured as error:
        raise HTTPException(503, "paymentsUnavailable") from error
    intent = {"payment_id": payment.id, "path": "gateway", "amount_paise": payment.amount_paise,
              "currency": payment.currency, "expires_in": left,
              "gateway": {"key_id": gateway.key_id, "order_id": payment.provider_ref}}  # fmt: skip
    return {"order": order_view(db, row), "payment": intent}


@router.post("/store/orders/{order_id}/cancel", dependencies=[write_limit])
def cancel_order(order_id: str, db: DB, me: Me):
    payment, row = _mine(db, me, order_id)
    if row.status in ("cancelled", "refunded"):
        return order_view(db, row)
    if why := orders.may_cancel(db, payment, row):
        raise HTTPException(409, why)
    orders.cancel_locked(db, payment, row, "userCancelled")
    db.commit()
    core.settle(db, limit=5)
    return order_view(db, db.get(StoreOrder, order_id, populate_existing=True))


@router.post("/store/orders/{order_id}/return", dependencies=[write_limit])
def return_order(order_id: str, db: DB, me: Me, body: Returned):
    _, row = _mine(db, me, order_id)
    if row.status != "return_requested":
        if not orders.return_open(row):
            raise HTTPException(409, "returnTooLate")
        row.status, row.return_reason_enc = "return_requested", encrypt(body.reason)
        billing.audit(db, me.id, "return_request", row.id)  # the words are personal: they stay on the order
        db.commit()
    return order_view(db, row)


# -- live sessions -------------------------------------------------------------------------------------------


class Ticket(BaseModel):
    platform: Platform
    country: str = Field("IN", pattern=r"^[A-Z]{2}$")
    lang: Lang = "mr"
    expected_total_paise: int = Field(0, ge=0)
    pay_with: Literal["new_payment", "wallet"] = "new_payment"


def _host(db, me: User, live: LiveSession) -> bool:
    row = db.get(Astrologer, live.host_astrologer_id)
    return row is not None and row.user_id == me.id and row.status == "approved"


def live_view(db, row: LiveSession, lang: str, platform: str = "web") -> dict:
    out = {"id": row.id, "title": orders.names(row, lang), "about": json.loads(row.about).get(lang, ""),
           "starts_at": _iso(row.starts_at), "duration_minutes": row.duration_minutes, "state": row.state,
           "left": row.capacity - row.booked, "free": row.price_paise == 0}  # fmt: skip
    host = db.get(Astrologer, row.host_astrologer_id)
    out["host"] = host.display_name if host else ""
    if row.price_paise:
        out["quote"] = orders.preview(db, "live_session", row.price_paise, platform, "IN")
    return out


@router.get("/live/sessions", dependencies=[feature("live_sessions")])
def live_list(db: DB, lang: Lang = "mr", platform: Platform = "web"):
    rows = db.scalars(select(LiveSession).where(LiveSession.state.in_(orders.LIVE_OPEN))
                      .order_by(LiveSession.starts_at).limit(50))  # fmt: skip
    return {"items": [live_view(db, row, lang, platform) for row in rows if orders.host_approved(db, row)]}


@router.post("/live/sessions/{live_id}/orders", status_code=201, dependencies=[feature("live_sessions"), write_limit])
def live_ticket(live_id: str, db: DB, me: Me, body: Ticket, key: Key = None):
    buyer(me)

    def work() -> dict:
        live = db.get(LiveSession, live_id)
        line = {"item_id": live_id, "qty": 1}
        orders.check_caps(db, me.id, [line] if live and live.price_paise else [])  # also: one ticket at a time
        if live is None or live.state not in orders.LIVE_OPEN or not orders.host_approved(db, live):
            raise HTTPException(404, "not found")
        held = select(StoreOrder.id).where(StoreOrder.user_id == me.id, StoreOrder.ref_id == live_id,
                                           StoreOrder.status.in_(("awaiting_payment", "paid")))  # fmt: skip
        if db.scalar(held.limit(1)):
            raise HTTPException(409, "alreadyBooked")
        line |= {"name": orders.names(live, body.lang), "unit_paise": live.price_paise}
        row = orders.new(db, me.id, "live", live_id, [line], None)
        if not live.price_paise:
            row.status = "paid"
            orders.hold(db, row)
            return {"order": order_view(db, row), "quote": None, "payment": None}
        reply = _buy(db, me, row, body.platform, body.country, body.expected_total_paise, body.pay_with == "wallet")
        orders.hold(db, row)
        return reply

    reply = core.idempotent(db, me.id, "live_ticket", key, {"live": live_id, **body.model_dump()}, work)
    return _still_open(db, reply)


@router.post("/live/sessions/{live_id}/join", dependencies=[write_limit])
def live_join(live_id: str, db: DB, me: Me):
    """A token for the room. Holders of a paid or free ticket and the host only; nothing is ever recorded."""
    adult(me)
    live = db.get(LiveSession, live_id)
    if live is None:
        raise HTTPException(404, "not found")
    host = _host(db, me, live)
    held = select(StoreOrder.id).where(StoreOrder.user_id == me.id, StoreOrder.kind == "live",
                                       StoreOrder.ref_id == live_id,
                                       StoreOrder.status.in_(("paid", "done")))  # fmt: skip
    ticket = db.scalars(held.limit(1)).first()
    if not host and not ticket:
        raise HTTPException(403, "ticketNeeded")
    early = live.state == "scheduled" and live.starts_at - now() <= LIVE_EARLY
    if not (live.state == "live" or (host and early)) or not orders.host_approved(db, live):
        raise HTTPException(409, "sessionNotLive")
    try:
        provider = providers.get_calls()
    except NotConfigured as error:
        raise HTTPException(503, "callsUnavailable") from error
    room, identity = orders.ROOM_PREFIX + live.id, "host" if host else f"v-{ticket}"
    try:
        provider.create_room(room, live.capacity + 1)
    except OSError as error:
        raise HTTPException(503, "callsUnavailable") from error
    token = provider.token(room, identity, True) if host else provider.listen_token(room, identity)
    return {"url": provider.url, "room": room, "identity": identity, "token": token, "video": host, "host": host,
            "recording": False, "ice_servers": providers.ice_servers(f"{live.id}-{identity}")}  # fmt: skip


def _move_live(db, live_id: str, action: str) -> LiveSession:
    live = db.get(LiveSession, live_id, with_for_update=True, populate_existing=True)
    if live is None:
        raise HTTPException(404, "not found")
    # ending or cancelling again finishes the orders an earlier, interrupted run left
    wanted = {"start": ("scheduled",), "end": ("live", "ended"),
              "cancel": ("scheduled", "live", "cancelled")}[action]  # fmt: skip
    if live.state not in wanted:
        raise HTTPException(409, "sessionNotLive")
    if action == "start":
        grace = timedelta(minutes=get_settings().live_no_show_grace_minutes)
        late = now() - live.starts_at
        if late < -LIVE_EARLY or late > grace or not orders.host_approved(db, live):
            raise HTTPException(409, "sessionNotLive")
        live.state = "live"
        db.commit()
    else:
        ran = now() - live.starts_at
        if action == "end" and live.state == "live" and ran < timedelta(minutes=live.duration_minutes) / 4:
            core.alert(db, "liveEndedEarly", live.id)  # its tickets count as used: staff should look
        orders.end_live(db, live, "ended" if action == "end" else "cancelled")
        orders.close_room(live_id)
        core.settle(db, limit=20)
    return db.get(LiveSession, live_id, populate_existing=True)


@router.post("/live/sessions/{live_id}/{action}", dependencies=[write_limit])
def host_live(live_id: str, action: Literal["start", "end"], db: DB, me: Me, lang: Lang = "mr"):
    adult(me)
    live = db.get(LiveSession, live_id)
    if live is None or not _host(db, me, live):
        raise HTTPException(404, "not found")
    return live_view(db, _move_live(db, live_id, action), lang)


@router.get("/me/live/hosting")
def hosting(db: DB, me: Me, lang: Lang = "mr"):
    rows = db.scalars(select(LiveSession).join(Astrologer, Astrologer.id == LiveSession.host_astrologer_id)
                      .where(Astrologer.user_id == me.id, LiveSession.state.in_(orders.LIVE_OPEN))
                      .order_by(LiveSession.starts_at))  # fmt: skip
    return {"items": [live_view(db, row, lang) for row in rows]}


# -- admin ---------------------------------------------------------------------------------------------------

Manager = Annotated[User, require("admin", "store.manage")]
Refunder = Annotated[User, require("finance", "money.refund")]
Text3 = dict[Lang, Annotated[str, Field(max_length=2000)]]


def _words(value: dict) -> dict:
    if set(value) != {"mr", "hi", "en"} or not all(v.strip() for v in value.values()):
        raise ValueError("all three languages are needed")
    return value


class ItemIn(BaseModel):
    kind: Literal["physical", "puja"]
    names: Text3
    about: Text3
    price_paise: int = Field(ge=100, le=10_000_000)
    stock: int = Field(0, ge=0, le=100_000)
    active: bool = False

    _all = field_validator("names", "about")(_words)


class SlotIn(BaseModel):
    starts_at: datetime
    capacity: int = Field(ge=1, le=500)


class LiveIn(BaseModel):
    titles: Text3
    about: Text3
    host_astrologer_id: Id
    starts_at: datetime
    duration_minutes: int = Field(ge=10, le=240)
    capacity: int = Field(ge=1, le=500)
    price_paise: int = Field(0, ge=0, le=10_000_000)
    play_product_id: str = Field("", max_length=64)
    apple_product_id: str = Field("", max_length=64)

    _all = field_validator("titles", "about")(_words)


class Ship(BaseModel):
    tracking: str = Field("", max_length=120)


class OrderRefundIn(BaseModel):
    reason: str = Field(min_length=3, max_length=300)
    restock: bool = True  # a returned item goes back on the shelf


class StockIn(BaseModel):
    delta: int = Field(ge=-100_000, le=100_000)
    reason: str = Field(min_length=3, max_length=300)


def _checked(*tables: dict) -> None:
    if content.problems(*(text for table in tables for text in table.values())):
        raise HTTPException(422, "claimNotAllowed")


def _utc(at: datetime) -> datetime:
    at = at.astimezone(UTC).replace(tzinfo=None) if at.tzinfo else at
    if at <= now():
        raise HTTPException(422, "pastTime")
    return at


@router.get("/admin/store/items", dependencies=[require("admin", "store.manage")])
def admin_items(db: DB):
    rows = db.scalars(select(StoreItem).order_by(StoreItem.created_at))
    return {"items": [{"id": r.id, "kind": r.kind, "name": orders.names(r, "en"), "names": json.loads(r.names),
                       "about": json.loads(r.about), "price_paise": r.price_paise, "stock": r.stock,
                       "active": r.active, "partner_id": r.partner_id} for r in rows]}  # fmt: skip


def _save_item(db, staff: User, row: StoreItem, body: ItemIn) -> dict:
    _checked(body.names, body.about)
    before = {"price_paise": row.price_paise, "stock": row.stock, "active": row.active} if row.kind else ""
    if not row.kind:  # later changes of stock are adjustments: a form filled earlier must not undo sales
        row.kind, row.stock = body.kind, body.stock
    row.price_paise, row.active = body.price_paise, body.active
    row.names, row.about = (json.dumps(t, ensure_ascii=False) for t in (body.names, body.about))
    db.add(row)
    billing.audit(db, staff.id, "store_item", row.id, before,
                  {"price_paise": row.price_paise, "stock": row.stock, "active": row.active})  # fmt: skip
    db.commit()
    return {"id": row.id}


@router.post("/admin/store/items", status_code=201)
def admin_add_item(db: DB, staff: Manager, body: ItemIn):
    return _save_item(db, staff, StoreItem(id=new_id()), body)


@router.put("/admin/store/items/{item_id}")
def admin_put_item(item_id: str, db: DB, staff: Manager, body: ItemIn):
    row = db.get(StoreItem, item_id, with_for_update=True, populate_existing=True)
    if row is None or row.kind != body.kind:
        raise HTTPException(404, "not found")
    return _save_item(db, staff, row, body)


@router.post("/admin/store/items/{item_id}/stock")
def admin_adjust_stock(item_id: str, db: DB, staff: Manager, body: StockIn, key: Key = None):
    def work() -> dict:
        moved = db.execute(update(StoreItem).where(StoreItem.id == item_id, StoreItem.kind == "physical",
                                                   StoreItem.stock + body.delta >= 0)
                           .values(stock=StoreItem.stock + body.delta)
                           .execution_options(synchronize_session=False))  # fmt: skip
        if moved.rowcount != 1:
            raise HTTPException(409, "outOfStock")
        stock = db.scalar(select(StoreItem.stock).where(StoreItem.id == item_id))
        billing.audit(db, staff.id, "store_stock", item_id,
                      after={"delta": body.delta, "stock": stock, "reason": body.reason})  # fmt: skip
        return {"id": item_id, "stock": stock}

    return core.idempotent(db, staff.id, "store_stock", key, {"id": item_id, **body.model_dump()}, work)


class Assign(BaseModel):
    partner_id: str = Field("", max_length=32)  # empty = no partner


@router.put("/admin/store/items/{item_id}/partner")
def admin_assign_partner(item_id: str, db: DB, staff: Manager, body: Assign):
    """Who performs this puja. An order keeps the partner that was assigned when it was marked done."""
    row = db.get(StoreItem, item_id, with_for_update=True, populate_existing=True)
    if row is None or row.kind != "puja":
        raise HTTPException(404, "not found")
    if body.partner_id:
        partner = db.get(PujaPartner, body.partner_id)
        if partner is None or not partner.active:
            raise HTTPException(422, "badPartner")
    billing.audit(db, staff.id, "puja_assign", row.id, row.partner_id, body.partner_id)
    row.partner_id = body.partner_id
    db.commit()
    return {"id": row.id, "partner_id": row.partner_id}


@router.post("/admin/store/items/{item_id}/slots", status_code=201)
def admin_add_slot(item_id: str, db: DB, staff: Manager, body: SlotIn):
    item = db.get(StoreItem, item_id)
    if item is None or item.kind != "puja":
        raise HTTPException(404, "not found")
    row = PujaSlot(id=new_id(), item_id=item_id, starts_at=_utc(body.starts_at), capacity=body.capacity)
    db.add(row)
    billing.audit(db, staff.id, "puja_slot", row.id, after={"item": item_id, "capacity": body.capacity})
    db.commit()
    return {"id": row.id}


@router.get("/admin/store/orders")
def admin_orders(db: DB, staff: Manager, status: str = Query("paid", max_length=20)):
    """Addresses are given out only for orders still to be fulfilled, and each look is recorded."""
    rows = db.scalars(select(StoreOrder).where(StoreOrder.status == status)
                      .order_by(StoreOrder.created_at).limit(200)).all()  # fmt: skip
    items, seen = [], []
    for r in rows:
        show = r.status in orders.OPEN and r.address_enc
        if show:
            seen.append(r.id)
        items.append({**order_view(db, r), "address": decrypt(r.address_enc) if show else None,
                      "return_reason": decrypt(r.return_reason_enc) if r.return_reason_enc else None,
                      "lines": ", ".join(f"{x['name']} x{x['qty']}" for x in orders.lines_of(r))})  # fmt: skip
    if seen:
        billing.audit(db, staff.id, "address_view", status, after=seen)
        db.commit()
    return {"items": items}


FULFIL = {"ship": ("physical", "paid", "shipped"), "deliver": ("physical", "shipped", "delivered"),
          "done": ("puja", "paid", "done"), "return_reject": ("physical", "return_requested", "delivered")}  # fmt: skip


@router.post("/admin/store/orders/{order_id}/{action}")
def admin_fulfil(order_id: str, action: Literal["ship", "deliver", "done", "return_reject"], db: DB,
                 staff: Manager, body: Ship):  # fmt: skip
    payment, row = orders.lock(db, order_id)
    kind, was, becomes = FULFIL[action]
    if row is None:
        raise HTTPException(404, "not found")
    if row.kind != kind or row.status != was:
        raise HTTPException(409, "orderState")
    if action in ("ship", "done") and orders.refund_blocks(db, payment):
        raise HTTPException(409, "refundPending")
    if action == "ship":
        try:
            row.tracking = shipping.get_shipping().create(row.id, body.tracking) or row.tracking
        except NotConfigured as error:
            raise HTTPException(503, "shippingUnavailable") from error
    else:
        row.tracking = body.tracking or row.tracking
    row.status = becomes
    if action == "deliver":
        row.delivered_at = now()
    if action == "done":
        item = db.get(StoreItem, orders.lines_of(row)[0]["item_id"])
        row.partner_id = item.partner_id
        payouts.accrue(db, payment, row)
    billing.audit(db, staff.id, f"order_{action}", row.id)
    db.commit()
    return order_view(db, row)


@router.post("/admin/store/refunds/{order_id}/{action}")
def admin_refund_order(order_id: str, action: Literal["cancel", "return_accept"], db: DB, staff: Refunder,
                       body: OrderRefundIn, key: Key = None):  # fmt: skip
    """Staff cancels an order not yet fulfilled, or accepts a return; the whole payment goes back."""

    def work() -> dict:
        payment, row = orders.lock(db, order_id)
        if row is None:
            raise HTTPException(404, "not found")
        if row.user_id == staff.id:
            raise HTTPException(403, "notYourself")
        wanted = ("awaiting_payment", "paid") if action == "cancel" else ("return_requested",)
        if row.status not in wanted:
            raise HTTPException(409, "orderState")
        if action == "return_accept" and not body.restock:
            row.held = False  # written off: it does not go back on the shelf
        orders.cancel_locked(db, payment, row, f"{action}: {body.reason}")
        billing.audit(db, staff.id, f"order_{action}", row.id, after={"reason": body.reason},
                      amount=payment.amount_paise if payment else 0)  # fmt: skip
        return {"id": row.id}

    core.idempotent(db, staff.id, "store_refund", key,
                    {"id": order_id, "action": action, **body.model_dump()}, work)  # fmt: skip
    core.settle(db, limit=5)
    return order_view(db, db.get(StoreOrder, order_id, populate_existing=True))


@router.get("/admin/live", dependencies=[require("admin", "store.manage")])
def admin_live(db: DB):
    rows = db.scalars(select(LiveSession).order_by(LiveSession.starts_at.desc()).limit(200))
    return {"items": [{"id": r.id, "title": orders.names(r, "en"), "starts_at": _iso(r.starts_at), "state": r.state,
                       "booked": r.booked, "capacity": r.capacity, "price_paise": r.price_paise}
                      for r in rows]}  # fmt: skip


@router.post("/admin/live", status_code=201)
def admin_add_live(db: DB, staff: Manager, body: LiveIn):
    _checked(body.titles, body.about)
    host = db.get(Astrologer, body.host_astrologer_id)
    if host is None or host.status != "approved":
        raise HTTPException(422, "badHost")
    if body.price_paise and body.price_paise < 100:
        raise HTTPException(422, "badAmount")
    data = body.model_dump(exclude={"titles", "about", "starts_at"})
    row = LiveSession(id=new_id(), starts_at=_utc(body.starts_at), titles=json.dumps(body.titles, ensure_ascii=False),
                      about=json.dumps(body.about, ensure_ascii=False), **data)  # fmt: skip
    db.add(row)
    billing.audit(db, staff.id, "live_add", row.id, after={"capacity": body.capacity, "price": body.price_paise})
    db.commit()
    return {"id": row.id}


@router.post("/admin/live/{live_id}/{action}")
def admin_move_live(live_id: str, action: Literal["start", "end", "cancel"], db: DB, staff: Manager):
    billing.audit(db, staff.id, f"live_{action}", live_id)
    row = _move_live(db, live_id, action)
    db.commit()
    return {"id": row.id, "state": row.state}
