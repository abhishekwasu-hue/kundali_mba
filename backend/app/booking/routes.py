"""Purohit and in-person bookings, for the customer and the partner. Only new bookings are switched off by the flag;
everything about an existing booking and its money stays on."""

from datetime import date, datetime, timedelta
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import Response
from pydantic import AwareDatetime, BaseModel, Field
from sqlalchemy import func, select

from backend.app.booking import service
from backend.app.booking.models import STATUSES, BookingOffer, BookingProof, ServiceBooking
from backend.app.config import get_settings
from backend.app.consult import billing as consult_billing
from backend.app.consult.common import adult, blocked_between, iso
from backend.app.db import User, now
from backend.app.deps import DB, Me, require, write_limit
from backend.app.flags import feature
from backend.app.free import muhurta_search
from backend.app.money import billing, core
from backend.app.money.gateway import NotConfigured, get_gateway
from backend.app.money.models import Payment
from backend.app.money.routes import Key, Platform, buyer
from backend.app.partners import service as partners
from backend.app.partners.config import partners_config
from backend.app.store import orders
from backend.app.trust import guard

router = APIRouter(prefix="/api/v1/bookings", tags=["P17"])
intro_router = APIRouter(prefix="/api/v1/intro", tags=["P17"], dependencies=[feature("area_marketplace")])
admin = APIRouter(prefix="/api/v1/admin/bookings", tags=["P17"])
Manager = Annotated[User, require("admin", "store.manage")]
Finance = Annotated[User, require("finance", "money.refund")]
selling = [feature("purohit_booking")]
Mode = Literal["home", "temple", "online"]
Text100 = Annotated[str, Field(max_length=100)]


class Address(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    phone: str = Field(pattern=r"^\+?\d{8,15}$")
    line1: str = Field("", max_length=160)
    line2: str = Field("", max_length=160)
    city: str = Field("", max_length=60)
    state: str = Field("", max_length=60)
    pincode: str = Field("", max_length=12)


class Sankalp(BaseModel):
    names: str = Field(min_length=2, max_length=300)
    gotra: str = Field("", max_length=80)


class BookIn(BaseModel):
    kind: Literal["rite", "in_person"] = "rite"
    partner_id: str = Field(max_length=32)
    rite_key: str = Field("", max_length=48)
    mode: Mode = "home"
    start_at: AwareDatetime
    platform: Platform
    country: str = Field("IN", pattern=r"^[A-Z]{2}$")
    lang: Literal["mr", "hi", "en"] = "mr"
    state: Text100 = ""
    district: Text100 = ""
    taluka: Text100 = ""
    payer_tz: str = Field("Asia/Kolkata", max_length=48)
    family_tz: str = Field("Asia/Kolkata", max_length=48)
    nri: bool = False
    profile_id: str | None = Field(None, max_length=32)
    expected_total_paise: int = Field(ge=0)
    address: Address
    sankalp: Sankalp | None = None


class ConfirmIn(BaseModel):
    ok: bool = True


class RatingIn(BaseModel):
    stars: int = Field(ge=1, le=5)
    text: str = Field("", max_length=1000)


class RefundIn(BaseModel):
    reason: str = Field(min_length=3, max_length=300)
    amount_paise: int | None = Field(None, gt=0)


class Reason(BaseModel):
    reason: str = Field(min_length=3, max_length=300)


def utc(value: datetime) -> datetime:
    return (value - value.utcoffset()).replace(tzinfo=None)


def _side(db, row: ServiceBooking | None, me: User) -> str:
    if row and row.user_id == me.id:
        return "user"
    mine = partners.partner_of(db, me.id)
    if row and mine and row.partner_id == mine.id and row.status != "awaiting_payment":
        return "partner"
    raise HTTPException(404, "not found")


def _mine(db, booking_id: str, me: User, side: str | None = None) -> tuple[ServiceBooking, str]:
    row = db.get(ServiceBooking, booking_id)
    found = _side(db, row, me)
    if side and found != side:
        raise HTTPException(403, "forbidden")
    return row, found


def _view(db, booking_id: str, side: str) -> dict:
    return service.view(db, db.get(ServiceBooking, booking_id, populate_existing=True), side, now())


def _done(db, booking_id: str, side: str) -> dict:
    """Commit, then send any refund that is now owed."""
    db.commit()
    core.settle(db, limit=5)
    return _view(db, booking_id, side)


def _price(db, kind: str, partner_id: str, rite_key: str, mode: str) -> dict:
    return service.priced(service.parts_of(db, kind, partner_id, rite_key, mode))


FromDay = Annotated[date | None, Query(alias="from")]
ToDay = Annotated[date | None, Query(alias="to")]


@router.get("/dates", dependencies=selling)
def dates(db: DB, me: Me, rite_key: str = Query(max_length=48), latitude: float = Query(ge=-66.5, le=66.5),
          longitude: float = Query(ge=-180, le=180), start: FromDay = None, end: ToDay = None):  # fmt: skip
    rite = service.rite_of(db, rite_key)
    if not (rite["needs_muhurta"] and rite["muhurta_activity"]):
        return {"needs_muhurta": bool(rite["needs_muhurta"]), "items": []}
    start = start or (now() + timedelta(hours=29, minutes=30)).date()  # tomorrow in India
    end = end or start + timedelta(days=min(60, get_settings().muhurta_max_days - 1))
    result = muhurta_search(me, rite["muhurta_activity"], start, end, latitude, longitude, [], None)
    items = [{"date": w.date.isoformat(), "start": w.start.isoformat(), "end": w.end.isoformat(), "score": w.score}
             for w in result.windows]  # fmt: skip
    return {"needs_muhurta": True, "items": items}


@router.get("/matches", dependencies=selling)
def matches(db: DB, me: Me, rite_key: str = Query(max_length=48), state: str = Query(max_length=100),
            district: str = Query(max_length=100), taluka: str = Query("", max_length=100),
            lang: Literal["mr", "hi", "en"] = "mr", start_at: AwareDatetime | None = None,
            mode: Mode = "home", session_id: str | None = Query(None, max_length=32)):  # fmt: skip
    service.rite_of(db, rite_key)
    if guard.remedies_suppressed(db, me.id, session_id):  # a quiet period: no puja is suggested
        return {"items": [], "terms": service.terms()}
    found = service._matches(db, rite_key, state=state, district=district, taluka=taluka, lang=lang,
                             start_at=utc(start_at) if start_at else None, mode=mode)  # fmt: skip
    items = []
    for match in found:
        if blocked_between(db, me.id, service._partner_user(db, match["partner_id"])):
            continue
        try:
            items.append({**match, "price": _price(db, "rite", match["partner_id"], rite_key, mode)})
        except HTTPException:
            continue
    return {"items": items, "terms": service.terms()}


@router.get("/price", dependencies=selling)
def price(db: DB, me: Me, partner_id: str = Query(max_length=32), kind: Literal["rite", "in_person"] = "rite",
          rite_key: str = Query("", max_length=48), mode: Mode = "home"):  # fmt: skip
    return {"price": _price(db, kind, partner_id, rite_key, mode), "terms": service.terms()}


def _still_open(db, reply: dict) -> dict:
    order = db.get(orders.StoreOrder, reply["order_id"], populate_existing=True)
    left = int((order.hold_until - now()).total_seconds()) if order.status == "awaiting_payment" else 0
    if left <= 0:
        raise HTTPException(409, "orderState")
    return {"booking": _view(db, reply["booking_id"], "user"), "payment": {**reply["payment"], "expires_in": left}}


@router.post("", status_code=201, dependencies=[*selling, write_limit])
def book(db: DB, me: Me, body: BookIn, key: Key = None):
    buyer(me)

    def work() -> dict:
        data = body.model_dump()
        data["start_at"] = utc(body.start_at)
        row, order, intent = service.book(db, me, data, now())
        return {"booking_id": row.id, "order_id": order.id, "payment": intent}

    return _still_open(db, core.idempotent(db, me.id, "booking", key, body.model_dump(mode="json"), work))


@router.post("/{booking_id}/pay", dependencies=[write_limit])
def pay(booking_id: str, db: DB, me: Me):
    """The unpaid booking's own gateway order again, after a sheet that closed without paying."""
    buyer(me)
    row, _ = _mine(db, booking_id, me, "user")
    payment, order = orders.lock(db, row.order_id)
    left = orders.pay_left(payment, order)
    if not left:
        raise HTTPException(409, "orderState")
    try:
        gateway = get_gateway()
    except NotConfigured as error:
        raise HTTPException(503, "paymentsUnavailable") from error
    intent = {"payment_id": payment.id, "path": "gateway", "amount_paise": payment.amount_paise,
              "currency": payment.currency, "expires_in": left,
              "gateway": {"key_id": gateway.key_id, "order_id": payment.provider_ref}}  # fmt: skip
    return {"booking": _view(db, booking_id, "user"), "payment": intent}


@router.get("")
def my_bookings(db: DB, me: Me, role: Literal["user", "partner"] = Query("user", alias="as")):
    if role == "partner":
        mine = partners.partner_of(db, me.id)
        return {"items": service.bookings_of_partner(db, mine.id) if mine else []}
    rows = db.scalars(select(ServiceBooking).where(ServiceBooking.user_id == me.id)
                      .order_by(ServiceBooking.start_at.desc(), ServiceBooking.id).limit(200))  # fmt: skip
    return {"items": [service.view(db, r, "user", now()) for r in rows]}


@router.get("/{booking_id}")
def booking(booking_id: str, db: DB, me: Me):
    row, side = _mine(db, booking_id, me)
    return service.view(db, row, side, now())


@router.post("/{booking_id}/accept", dependencies=[write_limit])
def accept(booking_id: str, db: DB, me: Me):
    _mine(db, booking_id, adult(me), "partner")
    service.accept(db, booking_id, now())
    return _done(db, booking_id, "partner")


@router.post("/{booking_id}/decline", dependencies=[write_limit])
def decline(booking_id: str, db: DB, me: Me):
    _mine(db, booking_id, me, "partner")
    service.decline(db, booking_id, now())
    db.commit()
    core.settle(db, limit=5)
    return {"ok": True}  # the booking is no longer theirs


@router.post("/{booking_id}/done", dependencies=[write_limit])
def done(booking_id: str, db: DB, me: Me):
    _mine(db, booking_id, me, "partner")
    service.done(db, booking_id, now())
    return _done(db, booking_id, "partner")


async def raw_body(request: Request) -> bytes:
    return await request.body()


@router.post("/{booking_id}/proof", dependencies=[write_limit])
def proof(booking_id: str, request: Request, db: DB, me: Me, data: Annotated[bytes, Depends(raw_body)]):
    _mine(db, booking_id, me, "partner")
    kind = request.headers.get("content-type", "").split(";")[0].strip().lower()
    service.add_proof(db, me, booking_id, kind, data, now())
    return _done(db, booking_id, "partner")


@router.get("/{booking_id}/proof/{proof_id}")
def proof_file(booking_id: str, proof_id: str, db: DB, me: Me):
    _mine(db, booking_id, me)
    row = db.get(BookingProof, proof_id)
    if row is None or row.booking_id != booking_id:
        raise HTTPException(404, "not found")
    data, kind = service.read_proof(row)
    return Response(data, media_type=kind, headers={"Cache-Control": "private, no-store"})


@router.post("/{booking_id}/confirm", dependencies=[write_limit])
def confirm(booking_id: str, db: DB, me: Me, body: ConfirmIn):
    _mine(db, booking_id, me, "user")
    service.confirm(db, booking_id, body.ok, now())
    return _done(db, booking_id, "user")


@router.post("/{booking_id}/cancel", dependencies=[write_limit])
def cancel(booking_id: str, db: DB, me: Me):
    _, side = _mine(db, booking_id, me)
    service.cancel(db, me, booking_id, side, now())
    db.commit()
    core.settle(db, limit=5)
    row = db.get(ServiceBooking, booking_id, populate_existing=True)
    mine = partners.partner_of(db, me.id)
    if side == "partner" and row.partner_id != mine.id:
        return {"ok": True}
    return service.view(db, row, side, now())


@router.post("/{booking_id}/rating", dependencies=[write_limit])
def rate(booking_id: str, db: DB, me: Me, body: RatingIn):
    _mine(db, booking_id, me, "user")
    service.rate(db, me, booking_id, body.stars, body.text, now())
    return _done(db, booking_id, "user")


@intro_router.get("")
def intro_left(db: DB, me: Me):
    cfg = partners_config()["intro"]
    return {"left": consult_billing.intros_left(db, me.id), "price_paise": cfg["price_paise"],
            "minutes": cfg["minutes"]}  # fmt: skip


def _admin_view(db, row: ServiceBooking) -> dict:
    offers = db.scalars(select(BookingOffer).where(BookingOffer.booking_id == row.id)
                        .order_by(BookingOffer.offered_at))  # fmt: skip
    paid = db.scalar(select(Payment).where(Payment.target_id == row.order_id, Payment.ungranted.is_(False)))
    user_view = service.view(db, row, "user", now())
    user_view.pop("contact")
    proof_missing = bool(row.proof_due_at and row.proof_due_at < now() and not service.has_proof(db, row.id))
    return {**user_view, "as": "admin", "commission_bps": row.commission_bps, "created_at": iso(row.created_at),
            "offers": [{"partner_id": o.partner_id, "outcome": o.outcome, "offered_at": iso(o.offered_at)}
                       for o in offers],
            "refunded_paise": core.refunded_total(db, paid.id) if paid else 0,
            "proof_overdue": proof_missing}  # fmt: skip


@admin.get("")
def monitor(db: DB, staff: Manager, status: str | None = Query(None, max_length=16)):
    if status and status not in STATUSES:
        raise HTTPException(422, "badSetting")
    query = select(ServiceBooking).order_by(ServiceBooking.created_at.desc(), ServiceBooking.id).limit(200)
    if status:
        query = query.where(ServiceBooking.status == status)
    counts = dict(db.execute(select(ServiceBooking.status, func.count()).group_by(ServiceBooking.status)).all())
    return {"items": [_admin_view(db, r) for r in db.scalars(query)], "counts": counts}


@admin.post("/{booking_id}/refund", dependencies=[write_limit])
def refund(booking_id: str, db: DB, staff: Finance, body: RefundIn, key: Key = None):
    def work() -> dict:
        row = db.get(ServiceBooking, booking_id)
        if row is None:
            raise HTTPException(404, "not found")
        partner = partners.partner_of(db, staff.id)
        if row.user_id == staff.id or (partner and row.partner_id == partner.id):
            raise HTTPException(403, "notYourself")
        _, amount = service.staff_refund(db, booking_id, body.reason, body.amount_paise)
        billing.audit(db, staff.id, "booking_refund", booking_id, after={"reason": body.reason}, amount=amount)
        return {"id": booking_id}

    core.idempotent(db, staff.id, "booking_refund", key, {"id": booking_id, **body.model_dump()}, work)
    core.settle(db, limit=5)
    return _admin_view(db, db.get(ServiceBooking, booking_id, populate_existing=True))


@admin.post("/{booking_id}/complete", dependencies=[write_limit])
def complete(booking_id: str, db: DB, staff: Manager, body: Reason):
    row = db.get(ServiceBooking, booking_id)
    partner = partners.partner_of(db, staff.id)
    if row is None:
        raise HTTPException(404, "not found")
    if row.user_id == staff.id or (partner and row.partner_id == partner.id):
        raise HTTPException(403, "notYourself")
    service.staff_complete(db, booking_id, now())
    billing.audit(db, staff.id, "booking_complete", booking_id, after={"reason": body.reason})
    db.commit()
    return _admin_view(db, db.get(ServiceBooking, booking_id, populate_existing=True))
