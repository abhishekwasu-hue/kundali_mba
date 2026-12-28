"""Purohit rites and in-person consultations: booking, payment hooks, offers, completion, refunds and the partner's
earnings (PROMPT 17 A5, A5A). Money moves only as ledger entries. Locks: payment -> order -> booking -> earning.

awaiting_payment -> offered -> accepted -> done -> completed; offered -> next purohit or refunded; any open state ->
cancelled / refunded / disputed. Functions here never commit, except `run_due` and `purge`."""

import logging
from contextlib import suppress
from datetime import UTC, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend import i18n
from backend.app import privacy
from backend.app.booking.models import BookingOffer, BookingProof, BookingRating, ServiceBooking
from backend.app.config import get_settings
from backend.app.consult.common import blocked_between
from backend.app.consult.config import consult
from backend.app.consult.models import BUSY_SLOT, Appointment, Astrologer, AvailabilitySlot, Earning, Payout
from backend.app.consult.onboarding import clean_public_text
from backend.app.db import User, now
from backend.app.money import billing, core, ledger
from backend.app.money.models import Payment, Refund
from backend.app.notify import notify
from backend.app.partners import service as partners
from backend.app.partners.config import partners_config, rites_file
from backend.app.partners.models import PartnerBlockedDate, PartnerRite, PartnerRole, ServicePartner
from backend.app.security import decrypt, decrypt_bytes, encrypt, encrypt_bytes, new_id
from backend.app.store import orders, payouts
from backend.app.store.models import PartnerEarning, PartnerPayout, PujaPartner, StoreOrder

log = logging.getLogger(__name__)
ORDER_KIND = "booking"  # StoreOrder.kind of both booking kinds
HOLDS = ("awaiting_payment", "offered", "accepted")  # the partner's time is taken
OPEN = ("offered", "accepted", "done", "disputed")  # something is still owed to somebody
CLOSED = ("completed", "cancelled", "refunded")
HOME_PARTS = ("line1", "city", "pincode")
IST_NAME = "Asia/Kolkata"
MAX_AHEAD = timedelta(days=180)


# -- what the partner code (part 1) provides ------------------------------------------------------------------


def _matches(db: Session, rite_key: str, **where) -> list[dict]:
    """Approved purohits for a rite, area, time and language; each item names its `partner_id`."""
    find = getattr(partners, "match_purohits", None)
    return find(db, rite_key, **where) if find else []


def commission_of(db: Session, partner_id: str, kind: str) -> int:
    found = getattr(partners, "commission_bps", None)
    if found:
        return found(db, partner_id, kind)
    return partners_config()["commission_bps"][kind]


def rite_of(db: Session, key: str) -> dict:
    from backend.app.partners.rites import rite

    found = rite(db, key)
    if not found or not found["active"]:
        raise HTTPException(404, "not found")
    return found


# -- prices and terms -----------------------------------------------------------------------------------------


def terms() -> dict:
    cfg = partners_config()
    return {**cfg["cancellation"], "accept_hours": cfg["accept_hours"], "proof_hours": cfg["proof_hours"]}


def parts_of(db: Session, kind: str, partner_id: str, rite_key: str, mode: str) -> dict:
    """What the partner asks, from the server's own rows: {dakshina_paise, samagri_paise, travel_paise}."""
    if kind == "in_person":
        a = db.scalar(select(Astrologer).where(Astrologer.partner_id == partner_id))
        if a is None or a.status != "approved" or a.is_ai or not a.inperson_paise or not a.office_address_enc:
            raise HTTPException(404, "not found")
        return {"dakshina_paise": a.inperson_paise, "samagri_paise": 0, "travel_paise": 0}
    offer = db.get(PartnerRite, (partner_id, rite_key))
    if offer is None or not offer.active:
        raise HTTPException(404, "not found")
    return {"dakshina_paise": offer.dakshina_paise,
            "samagri_paise": 0 if offer.samagri_included else offer.samagri_paise,
            "travel_paise": offer.travel_paise if mode == "home" else 0}  # fmt: skip


def priced(parts: dict) -> dict:
    """The platform fee is worked out on the dakshina; GST is added on the fee only."""
    fee = (parts["dakshina_paise"] * partners_config()["platform_fee_bps"] + 5000) // 10000
    rate = billing.tax_setup("physical_service", get_settings())[0]
    tax = billing.tax_of(fee, rate, False)[1]
    base = parts["dakshina_paise"] + parts["samagri_paise"] + parts["travel_paise"]
    return {**parts, "fee_paise": fee, "fee_tax_paise": tax, "total_paise": base + fee + tax}


def price_of(row: ServiceBooking) -> dict:
    parts = {k: getattr(row, k) for k in ("dakshina_paise", "samagri_paise", "travel_paise", "fee_paise",
                                          "fee_tax_paise")}  # fmt: skip
    return {**parts, "total_paise": sum(parts.values())}


# -- time -----------------------------------------------------------------------------------------------------


def duration(db: Session, kind: str, rite_key: str) -> timedelta:
    if kind == "in_person":
        return timedelta(minutes=consult(db)["appointments"]["slot_minutes"])
    rite = rites_file().get(rite_key, {})
    return timedelta(minutes=rite.get("duration_minutes", 60))


def end_of(db: Session, row: ServiceBooking) -> datetime:
    return row.start_at + duration(db, row.kind, row.rite_key)


def zone(name: str) -> ZoneInfo:
    try:
        return ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError) as error:
        raise HTTPException(422, "badTime") from error


def local_iso(at: datetime, tz: str) -> str:
    return at.replace(tzinfo=UTC).astimezone(zone(tz)).isoformat()


def is_nri(payer_tz: str, at: datetime) -> bool:
    return zone(payer_tz).utcoffset(at) != zone(IST_NAME).utcoffset(at)


def proof_needed(row: ServiceBooking) -> bool:
    return row.kind == "rite" and (row.mode == "online" or row.nri)


def booked(db: Session, partner_id: str, start: datetime, end: datetime, but: str = "") -> bool:
    """Whether a rite or in-person booking takes the partner's time in [start, end)."""
    query = select(ServiceBooking).where(
        ServiceBooking.partner_id == partner_id, ServiceBooking.status.in_(HOLDS), ServiceBooking.id != but,
        ServiceBooking.start_at < end, ServiceBooking.start_at > start - timedelta(days=1))  # fmt: skip
    return any(end_of(db, row) > start for row in db.scalars(query))


def busy_partner_ids(db: Session, start_at: datetime, end_at: datetime) -> set[str]:
    """Service partners already booked in [start_at, end_at) (UTC), for matching and the marketplace."""
    query = select(ServiceBooking).where(
        ServiceBooking.status.in_(HOLDS), ServiceBooking.start_at < end_at,
        ServiceBooking.start_at > start_at - timedelta(days=1))  # fmt: skip
    found = {row.partner_id for row in db.scalars(query) if end_of(db, row) > start_at}
    found |= set(db.scalars(select(Astrologer.partner_id).join(
        Appointment, Appointment.astrologer_id == Astrologer.id).where(
        Appointment.status.in_(BUSY_SLOT), Appointment.start_at < end_at, Appointment.end_at > start_at)))  # fmt: skip
    return found


def consulting_at(db: Session, partner_id: str, start: datetime) -> bool:
    """Whether an in-person visit at `start` (UTC) is inside the astrologer's weekly hours and on no blocked date."""
    hours = db.scalars(select(AvailabilitySlot).join(Astrologer, Astrologer.id == AvailabilitySlot.astrologer_id)
                       .where(Astrologer.partner_id == partner_id)).all()  # fmt: skip
    day = (start + partners.IST).date()
    blocked = {day} if db.get(PartnerBlockedDate, (partner_id, day)) else set()
    return partners.open_at(hours, blocked, start, int(duration(db, "in_person", "").total_seconds() // 60))


# -- booking and payment --------------------------------------------------------------------------------------


def book(db: Session, me: User, body: dict, at: datetime) -> tuple[ServiceBooking, StoreOrder, dict]:
    """A booking, its order and the payment intent. Nothing is offered to anyone until the money arrives."""
    kind, partner_id, start = body["kind"], body["partner_id"], body["start_at"]
    rite_key = body["rite_key"] if kind == "rite" else ""
    mode = body["mode"] if kind == "rite" else "temple"
    if not at < start <= at + MAX_AHEAD:
        raise HTTPException(422, "badTime")
    zone(body["family_tz"])
    nri = bool(body["nri"]) or is_nri(body["payer_tz"], start)
    names = {"mr": "", "hi": "", "en": ""}
    if kind == "rite":
        rite = rite_of(db, rite_key)
        if {"online": "online-sankalp"}.get(mode, mode) not in rite["places"]:
            raise HTTPException(422, "modeNotOffered")
        names = rite["names"]
    address = body["address"]  # name and phone are required by the request model
    if mode == "home" and not all(address.get(k) for k in HOME_PARTS):
        raise HTTPException(422, "addressNeeded")
    # one person's bookings, and one partner's calendar, are made one after the other
    ledger.lock_wallet(db, me.id)
    partner = db.get(ServicePartner, partner_id, with_for_update=True, populate_existing=True)
    if partner is None or partner.user_id == me.id or blocked_between(db, me.id, partner.user_id):
        raise HTTPException(404, "not found")
    if kind == "rite":
        found = _matches(db, rite_key, state=body["state"], district=body["district"], taluka=body["taluka"],
                         lang=body["lang"], start_at=start, mode=mode)  # fmt: skip
        if partner_id not in {m["partner_id"] for m in found}:
            raise HTTPException(409, "partnerNotAvailable")
    price = priced(parts_of(db, kind, partner_id, rite_key, mode))
    if kind == "in_person" and not consulting_at(db, partner_id, start):
        raise HTTPException(409, "partnerNotAvailable")
    if price["total_paise"] != body["expected_total_paise"]:
        raise HTTPException(409, "priceChanged")
    if booked(db, partner_id, start, start + duration(db, kind, rite_key)) or (
            partner_id in busy_partner_ids(db, start, start + duration(db, kind, rite_key))):  # fmt: skip
        raise HTTPException(409, "partnerNotAvailable")
    unpaid = select(func.count()).select_from(ServiceBooking).where(
        ServiceBooking.user_id == me.id, ServiceBooking.status == "awaiting_payment")  # fmt: skip
    if db.scalar(unpaid) >= get_settings().store_max_open_orders:
        raise HTTPException(409, "tooManyOrders")
    row = ServiceBooking(
        id=new_id(), user_id=me.id, kind=kind, partner_id=partner_id, rite_key=rite_key, mode=mode,
        status="awaiting_payment", lang=body["lang"], state=body["state"], district=body["district"],
        taluka=body["taluka"], start_at=start, payer_tz=body["payer_tz"], family_tz=body["family_tz"], nri=nri,
        profile_id=body.get("profile_id"), address_enc=encrypt(address),
        sankalp_enc=encrypt(body["sankalp"]) if body.get("sankalp") else None,
        commission_bps=commission_of(db, partner_id, kind), created_at=at,
        **{k: price[k] for k in ("dakshina_paise", "samagri_paise", "travel_paise", "fee_paise", "fee_tax_paise")},
    )  # fmt: skip
    label = names.get(body["lang"]) or i18n.t("bookingInPerson", body["lang"])
    total, tax = price["total_paise"], price["fee_tax_paise"]
    order = StoreOrder(
        id=new_id(), user_id=me.id, kind=ORDER_KIND, ref_id=row.id,
        lines_enc=encrypt([{"item_id": row.id, "name": label, "qty": 1, "unit_paise": total - tax}]),
        total_paise=total - tax, status="awaiting_payment", held=False,
        hold_until=at + timedelta(minutes=get_settings().quote_minutes),
    )  # fmt: skip
    row.order_id = order.id
    db.add_all([row, order])
    db.flush()
    quote = billing.booking_quote(db, me.id, order.id, platform=body["platform"], country=body["country"],
                                  total=total, taxable=price["fee_paise"], tax=tax)  # fmt: skip
    intent = core.create_intent(db, me, quote, order.id)[1]
    return row, order, intent


def locked(db: Session, booking_id: str) -> tuple[Payment | None, StoreOrder | None, ServiceBooking]:
    """The booking with its order and payment, locked in that order (payment first)."""
    order_id = db.scalar(select(ServiceBooking.order_id).where(ServiceBooking.id == booking_id))
    if order_id is None:
        raise HTTPException(404, "not found")
    payment, order = orders.lock(db, order_id)
    return payment, order, db.get(ServiceBooking, booking_id, with_for_update=True, populate_existing=True)


def _of_order(db: Session, order_id: str) -> ServiceBooking | None:
    query = select(ServiceBooking).where(ServiceBooking.order_id == order_id).with_for_update()
    return db.scalars(query.execution_options(populate_existing=True)).first()


def _tell(db: Session, user_id: str, code: str, row: ServiceBooking) -> None:
    if db.get(User, user_id):
        notify(db, user_id, "consultations", code, {"booking_id": row.id, "at": row.start_at.isoformat() + "Z"})


def _partner_user(db: Session, partner_id: str) -> str:
    return db.scalar(select(ServicePartner.user_id).where(ServicePartner.id == partner_id)) or ""


def _offer(db: Session, row: ServiceBooking, at: datetime) -> None:
    row.status = "offered"
    row.accept_by = min(at + timedelta(hours=partners_config()["accept_hours"]), row.start_at)
    db.add(BookingOffer(booking_id=row.id, partner_id=row.partner_id, offered_at=at, outcome=""))
    _tell(db, _partner_user(db, row.partner_id), "bookingOffered", row)
    db.flush()


# -- hooks of the money core ----------------------------------------------------------------------------------


def on_paid(db: Session, order: StoreOrder) -> str | None:
    """The money arrived: offer the booking to the chosen partner. Returns why it has to go back, if it has to."""
    row = _of_order(db, order.id)
    if row is None or row.status != "awaiting_payment":
        return "cancelledOrder"
    _offer(db, row, now())
    return None


def on_order_cancelled(db: Session, order_id: str) -> None:
    """The order was cancelled or expired before it was paid, or by staff in the store panel."""
    row = _of_order(db, order_id)
    if row and row.status not in CLOSED:
        row.status = "cancelled"
        db.flush()


def on_refunded(db: Session, order_id: str) -> None:
    """The whole payment went back."""
    row = _of_order(db, order_id)
    if row and row.status not in ("cancelled", "refunded"):
        row.status = "refunded"
        db.flush()


def on_unrefunded(db: Session, order_id: str) -> None:
    """A full refund did not happen after all."""
    row = _of_order(db, order_id)
    if row and row.status == "refunded":
        row.status = "disputed"
        db.flush()


# -- earnings -------------------------------------------------------------------------------------------------


def _puja_partner(db: Session, partner_id: str) -> PujaPartner | None:
    return db.scalar(select(PujaPartner).where(PujaPartner.service_partner_id == partner_id))


def earning_of(db: Session, row: ServiceBooking) -> PartnerEarning | Earning | None:
    """A rite earns like a puja (partner_earnings); an in-person consultation like a session (earnings)."""
    model, column = (PartnerEarning, PartnerEarning.order_id) if row.kind == "rite" else (Earning, Earning.session_id)
    key = row.order_id if row.kind == "rite" else row.id
    return db.scalars(select(model).where(column == key).with_for_update()
                      .execution_options(populate_existing=True)).first()  # fmt: skip


def accrue(db: Session, row: ServiceBooking, at: datetime, gross: int | None = None,
           commissioned: int | None = None) -> bool:  # fmt: skip
    """The partner's share, once. Commission is on the dakshina; samagri and travel pass through (B900); the platform
    fee and its GST stay with the platform. False while the partner has no payout identity yet."""
    if earning_of(db, row) is not None:
        return True
    payment = db.scalars(select(Payment).where(Payment.target_id == row.order_id, Payment.ungranted.is_(False))).first()
    if payment is None:
        return False
    refunds = db.scalars(select(Refund).where(Refund.payment_id == payment.id, Refund.status != "failed")).all()
    if gross is None:
        gross = row.dakshina_paise + row.samagri_paise + row.travel_paise
        commissioned = row.dakshina_paise
        # the difference returned for a cheaper purohit is already left out of the price
        refunds = [r for r in refunds if r.reason_enc and decrypt(r.reason_enc) == "auto: lowerRate"]
    # else: `gross` is what was kept of the payment, after every refund asked so far
    row.share_excluded = ",".join(r.id for r in refunds)
    commission = ((gross if commissioned is None else commissioned) * row.commission_bps + 5000) // 10000
    net = gross - commission
    available = at + timedelta(days=consult(db)["dispute_window_days"])
    if row.kind == "rite":
        partner = _puja_partner(db, row.partner_id)
        if partner is None:
            return False
        db.add(PartnerEarning(id=new_id(), order_id=row.order_id, partner_id=partner.id, gross_paise=gross,
                              commission_paise=commission, net_paise=net, reversed_paise=0, paid_paise=0,
                              available_at=available, created_at=at))  # fmt: skip
        payouts._post(db, [("partner_payable", net), ("revenue", -net)], "partner_earning", row.order_id)
    else:
        a = db.scalar(select(Astrologer).where(Astrologer.partner_id == row.partner_id))
        if a is None:
            return False
        db.add(Earning(id=new_id(), session_id=row.id, user_id=a.user_id, astrologer_id=a.id, gross_paise=gross,
                       commission_paise=commission, net_paise=net, available_at=available, created_at=at))  # fmt: skip
        payouts._post(db, [("astro_payable", net), ("revenue", -net)], "partner_earning", row.id)
    db.flush()
    sync(db, payment, row.order_id)  # part of it may have been refunded before the work was done
    return True


def sync(db: Session, payment: Payment, order_id: str) -> None:
    """The partner's share of the refunds that the earning did not already leave out is taken back (or given again
    when a refund turns out not to have happened)."""
    row = _of_order(db, order_id)
    earning = earning_of(db, row) if row else None
    if earning is None:
        return
    excluded = set(row.share_excluded.split(","))
    refunds = db.scalars(select(Refund).where(Refund.payment_id == payment.id, Refund.status != "failed")).all()
    kept = payment.amount_paise - sum(r.amount_paise for r in refunds if r.id in excluded)
    later = min(sum(r.amount_paise for r in refunds if r.status == "done" and r.id not in excluded), kept)
    target = (earning.net_paise * later + kept // 2) // kept if kept > 0 else 0
    delta = target - earning.reversed_paise
    account = "partner_payable" if row.kind == "rite" else "astro_payable"
    payouts._post(db, [(account, -delta), ("revenue", delta)], "partner_reversal", order_id)
    earning.reversed_paise = target
    db.flush()


def _completed(db: Session, payment: Payment | None, order: StoreOrder, row: ServiceBooking, at: datetime) -> None:
    row.status, row.confirmed_at, order.status = "completed", at, "done"
    db.flush()
    if payment and payment.status in core.PAID and not payouts.refund_pending(db, order.id):
        accrue(db, row, at)  # otherwise the worker does it later
    _tell(db, row.user_id, "bookingCompleted", row)
    _tell(db, _partner_user(db, row.partner_id), "bookingCompleted", row)


# -- refunds and cancellation ---------------------------------------------------------------------------------


def _left(db: Session, payment: Payment | None) -> int:
    if payment is None or payment.status not in core.PAID:
        return 0
    return payment.amount_paise - core.refunded_total(db, payment.id)


def refund_part(db: Session, payment: Payment, amount: int, reason: str) -> None:
    """Part of the payment goes back by itself; `core.settle` sends it after the commit."""
    if payment.provider in ("play", "apple"):
        raise HTTPException(409, "cancelOrderInStore")
    core.reserve_refund(db, payment, amount, f"auto: {reason}").auto = True
    db.flush()


def _refund_all(db: Session, payment: Payment | None, order: StoreOrder, row: ServiceBooking, reason: str,
                status: str = "refunded") -> None:  # fmt: skip
    row.status, order.status, order.cancelled_at = status, "cancelled", now()
    core.auto_refund(db, payment, reason)  # every caller holds a paid booking
    db.flush()
    _tell(db, row.user_id, "bookingRefunded", row)


def late_fee(row: ServiceBooking, at: datetime) -> int:
    """The charge for cancelling an accepted booking late, as shown before payment."""
    cfg = partners_config()["cancellation"]
    if row.status != "accepted" or row.start_at - at >= timedelta(hours=cfg["free_hours"]):
        return 0
    return row.dakshina_paise * cfg["late_fee_bps"] // 10000


def cancel(db: Session, me: User, booking_id: str, side: str, at: datetime) -> ServiceBooking:
    """By the customer (the late fee applies, and goes to the partner) or by the partner (everything goes back, and
    the platform adds the same charge as promotional credit). Repeating it changes nothing."""
    payment, order, row = locked(db, booking_id)
    if row.status == "cancelled":
        return row
    if row.status == "awaiting_payment":
        orders.cancel_locked(db, payment, order, "cancelled")
        return row
    if row.status not in ("offered", "accepted") or (side == "user" and at >= row.start_at):  # then: a dispute
        raise HTTPException(409, "bookingState")
    fee = late_fee(row, at)
    other = _partner_user(db, row.partner_id) if side == "user" else row.user_id
    if side == "partner" and row.status == "offered":
        return decline(db, booking_id, at)
    if side == "user" and fee:
        left = _left(db, payment)
        keep = min(fee, left)
        row.status, order.status, order.cancelled_at = "cancelled", "cancelled", now()
        if left > keep:
            refund_part(db, payment, left - keep, "cancelledOrder")
        accrue(db, row, now(), gross=keep)
    else:
        _refund_all(db, payment, order, row, "cancelledOrder", "cancelled")
        fee = min(fee, partners_config()["cancellation"]["credit_cap_paise"])  # the platform pays this
        if side == "partner" and fee and db.get(User, row.user_id):
            ledger.add_lot(db, row.user_id, fee, "promo")
            ledger.move_user(db, row.user_id, fee, "promo", "promo_grant", ref=row.id, funding_path="promo")
    db.flush()
    _tell(db, other, "bookingCancelled", row)
    return row


def staff_refund(db: Session, booking_id: str, reason: str, amount: int | None) -> tuple[ServiceBooking, int]:
    """Finance gives back the whole payment (the rite was not performed, proof is missing, a dispute) or a part."""
    payment, order, row = locked(db, booking_id)
    left = _left(db, payment)
    if amount is None:
        amount = left
    if not 0 < amount <= left:
        raise HTTPException(409, "refundTooLarge")
    if amount < left:
        refund_part(db, payment, amount, reason)
    elif row.status in ("completed", "cancelled"):
        row.status, order.status, order.cancelled_at = "refunded", "cancelled", now()
        core.auto_refund(db, payment, reason)
        _tell(db, row.user_id, "bookingRefunded", row)
    else:
        _refund_all(db, payment, order, row, reason)
    db.flush()
    return row, amount


def staff_complete(db: Session, booking_id: str, at: datetime) -> ServiceBooking:
    """Staff decides a disputed booking, or one nobody closed, in the partner's favour."""
    payment, order, row = locked(db, booking_id)
    if row.status not in ("accepted", "done", "disputed") or at < row.start_at or not _left(db, payment):
        raise HTTPException(409, "bookingState")
    _completed(db, payment, order, row, at)
    return row


# -- offers ---------------------------------------------------------------------------------------------------


def _outcome(db: Session, row: ServiceBooking, outcome: str) -> None:
    offer = db.get(BookingOffer, (row.id, row.partner_id))
    if offer:
        offer.outcome = outcome
    db.flush()


def _next(db: Session, payment: Payment | None, order: StoreOrder, row: ServiceBooking, at: datetime) -> None:
    """The next matching purohit who asks no more than was paid (the difference goes back), else a full refund."""
    asked = set(db.scalars(select(BookingOffer.partner_id).where(BookingOffer.booking_id == row.id)))
    paid = row.dakshina_paise + row.samagri_paise + row.travel_paise
    if row.kind == "rite" and row.start_at > at and _left(db, payment):
        found = _matches(db, row.rite_key, state=row.state, district=row.district, taluka=row.taluka, lang=row.lang,
                         start_at=row.start_at, mode=row.mode)  # fmt: skip
        for match in found:
            ident = match["partner_id"]
            if ident in asked or _partner_user(db, ident) in ("", row.user_id) \
                    or blocked_between(db, row.user_id, _partner_user(db, ident)) \
                    or booked(db, ident, row.start_at, end_of(db, row), but=row.id):  # fmt: skip
                continue
            try:
                parts = parts_of(db, row.kind, ident, row.rite_key, row.mode)
            except HTTPException:
                continue
            less = paid - sum(parts.values())
            if less < 0 or (less and payment.provider in ("play", "apple")):
                continue
            if less:
                refund_part(db, payment, min(less, _left(db, payment)), "lowerRate")
            for name, value in parts.items():
                setattr(row, name, value)
            row.partner_id, row.commission_bps = ident, commission_of(db, ident, row.kind)
            _offer(db, row, at)
            return
    _refund_all(db, payment, order, row, "noPurohit")


def suspended(db: Session, row: ServiceBooking) -> bool:
    """Whether the role this booking needs has been suspended since it was made."""
    if row.kind == "in_person":
        query = select(Astrologer.status).where(Astrologer.partner_id == row.partner_id)
    else:
        query = select(PartnerRole.status).where(PartnerRole.partner_id == row.partner_id,
                                                 PartnerRole.role == "purohit")  # fmt: skip
    return db.scalar(query) == "suspended"


def decline(db: Session, booking_id: str, at: datetime, outcome: str = "declined") -> ServiceBooking:
    payment, order, row = locked(db, booking_id)
    if row.status != "offered":
        raise HTTPException(409, "bookingState")
    _outcome(db, row, outcome)
    _next(db, payment, order, row, at)
    return row


def accept(db: Session, booking_id: str, at: datetime) -> ServiceBooking:
    _, order, row = locked(db, booking_id)
    if row.status == "accepted":
        return row
    if row.status != "offered" or at > row.accept_by or order.status != "paid" or suspended(db, row):
        raise HTTPException(409, "bookingState")
    row.status, row.accepted_at = "accepted", at
    _outcome(db, row, "accepted")
    _tell(db, row.user_id, "bookingAccepted", row)
    return row


# -- completion -----------------------------------------------------------------------------------------------


def done(db: Session, booking_id: str, at: datetime) -> ServiceBooking:
    """The partner says the rite or consultation took place."""
    payment, order, row = locked(db, booking_id)
    if row.status in ("done", "completed"):
        return row
    if row.status != "accepted" or at < row.start_at or orders.refund_blocks(db, payment):
        raise HTTPException(409, "bookingState")
    row.status, row.done_at = "done", at
    if proof_needed(row):
        row.proof_due_at = at + timedelta(hours=partners_config()["proof_hours"])
        if has_proof(db, row.id):
            _completed(db, payment, order, row, at)
            return row
    db.flush()
    _tell(db, row.user_id, "bookingDone", row)
    return row


def has_proof(db: Session, booking_id: str) -> bool:
    return db.scalar(select(BookingProof.id).where(BookingProof.booking_id == booking_id).limit(1)) is not None


def proof_root() -> Path:
    return Path(get_settings().export_dir).parent / "booking_proofs"


PROOF_TYPES = {"image/jpeg": ("photo", "jpg", b"\xff\xd8\xff", 0), "image/png": ("photo", "png", b"\x89PNG", 0),
               "video/mp4": ("video", "mp4", b"ftyp", 4)}  # fmt: skip
MAX_PROOFS = 5


def add_proof(db: Session, me: User, booking_id: str, content_type: str, data: bytes, at: datetime) -> ServiceBooking:
    payment, order, row = locked(db, booking_id)
    if row.status not in ("accepted", "done", "disputed") or at < row.start_at:
        raise HTTPException(409, "bookingState")
    found = PROOF_TYPES.get(content_type)
    if found is None or data[found[3]:found[3] + len(found[2])] != found[2]:
        raise HTTPException(415, "proofBadFile")
    count = select(func.count()).select_from(BookingProof).where(BookingProof.booking_id == row.id)
    if db.scalar(count) >= MAX_PROOFS:
        raise HTTPException(409, "proofBadFile")
    ident = new_id()
    path = proof_root() / f"{ident}-{found[1]}.bin"  # encrypted; the type stays in the name for the download
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encrypt_bytes(data))
    db.add(BookingProof(id=ident, booking_id=row.id, user_id=me.id, kind=found[0], path=str(path), created_at=at))
    db.flush()
    if row.status == "done" and proof_needed(row):
        _completed(db, payment, order, row, at)
    return row


def read_proof(row: BookingProof) -> tuple[bytes, str]:
    """The proof file in the clear, with its content type."""
    path = Path(row.path)
    ext = path.stem.rpartition("-")[2]
    return decrypt_bytes(path.read_bytes()), next(kind for kind, v in PROOF_TYPES.items() if v[1] == ext)


def confirm(db: Session, booking_id: str, ok: bool, at: datetime) -> ServiceBooking:
    """The customer confirms completion, or disputes it (staff then decides)."""
    payment, order, row = locked(db, booking_id)
    if row.status == ("completed" if ok else "disputed"):
        return row
    window = timedelta(days=consult(db)["dispute_window_days"])
    if row.status == "done" or (row.status == "accepted" and at >= (end_of(db, row) if ok else row.start_at)):
        if not ok:
            row.status = "disputed"
        elif proof_needed(row) and not has_proof(db, row.id):
            raise HTTPException(409, "proofNeeded")
        elif orders.refund_blocks(db, payment):
            raise HTTPException(409, "refundPending")
        else:
            _completed(db, payment, order, row, at)
    elif row.status == "completed" and not ok and at - row.confirmed_at <= window:
        row.status = "disputed"
    else:
        raise HTTPException(409, "bookingState")
    db.flush()
    return row


def rate(db: Session, me: User, booking_id: str, stars: int, text: str, at: datetime) -> None:
    """Once per completed booking; counted and shown after a moderator has read it."""
    if text:
        clean_public_text(text)
    _, _, row = locked(db, booking_id)
    if row.status != "completed" or db.get(BookingRating, row.id):
        raise HTTPException(409, "reviewNotAllowed")
    role = "purohit" if row.kind == "rite" else "astrologer"
    db.add(BookingRating(booking_id=row.id, user_id=me.id, partner_id=row.partner_id, role=role, stars=stars,
                         text_enc=encrypt(text) if text else None, status="pending", created_at=at))  # fmt: skip
    db.flush()


def moderate_rating(db: Session, rating: BookingRating, status: str) -> None:
    """published | rejected. The partner's rating counts published ones only."""
    if rating.status == status:
        return
    change = 1 if status == "published" else -1 if rating.status == "published" else 0
    partner = db.get(ServicePartner, rating.partner_id, with_for_update=True, populate_existing=True)
    if partner and (mine := partner.role(rating.role)):
        mine.rating_sum += change * rating.stars
        mine.rating_count += change
    rating.status = status
    db.flush()


# -- what each side sees --------------------------------------------------------------------------------------


def view(db: Session, row: ServiceBooking, side: str, at: datetime) -> dict:
    partner = db.get(ServicePartner, row.partner_id)
    partner_side = side == "partner"
    accepted = row.accepted_at is not None and row.status in ("accepted", "done", "disputed")
    contact: dict = {}
    if partner_side and accepted and row.address_enc:
        contact["address"] = decrypt(row.address_enc)
        contact["phone"] = contact["address"].get("phone")
        if row.sankalp_enc:
            contact["sankalp"] = decrypt(row.sankalp_enc)
    if not partner_side:
        user = db.get(User, partner.user_id) if partner else None
        if accepted and user and user.phone_enc:
            contact["phone"] = decrypt(user.phone_enc)
        if row.kind == "in_person" and row.status in ("offered", "accepted", "done", "completed", "disputed"):
            a = db.scalar(select(Astrologer).where(Astrologer.partner_id == row.partner_id))
            if a and a.office_address_enc:
                contact["address"] = decrypt(a.office_address_enc)
    rating = db.get(BookingRating, row.id)
    proofs = db.scalars(select(BookingProof).where(BookingProof.booking_id == row.id)
                        .order_by(BookingProof.created_at))  # fmt: skip
    iso = lambda v: v.isoformat() + "Z" if v else None  # noqa: E731
    out = {
        "id": row.id, "as": side, "kind": row.kind, "rite_key": row.rite_key, "mode": row.mode, "status": row.status,
        "start_at": iso(row.start_at), "start_payer": local_iso(row.start_at, row.payer_tz),
        "start_family": local_iso(row.start_at, row.family_tz), "payer_tz": row.payer_tz,
        "family_tz": row.family_tz, "nri": row.nri, "lang": row.lang, "state": row.state, "district": row.district,
        "taluka": row.taluka, "partner_id": row.partner_id, "partner_name": partner.display_name if partner else "",
        "price": price_of(row), "accept_by": iso(row.accept_by), "accepted_at": iso(row.accepted_at),
        "done_at": iso(row.done_at), "proof_needed": proof_needed(row), "proof_due_at": iso(row.proof_due_at),
        "proofs": [{"id": p.id, "kind": p.kind, "created_at": iso(p.created_at)} for p in proofs],
        "confirmed_at": iso(row.confirmed_at), "contact": contact, "terms": terms(),
        "rating": {"stars": rating.stars, "status": rating.status, "text": decrypt(rating.text_enc)
                   if rating.text_enc and (not partner_side or rating.status == "published") else ""}
        if rating else None,
    }  # fmt: skip
    if partner_side:
        base = row.dakshina_paise + row.samagri_paise + row.travel_paise
        out["commission_bps"] = row.commission_bps
        out["partner_payout_paise"] = base - (row.dakshina_paise * row.commission_bps + 5000) // 10000
    else:
        total = price_of(row)["total_paise"]
        open_ = row.status in ("offered", "accepted") and at < row.start_at
        out["cancel_refund_paise"] = total - late_fee(row, at) if open_ else 0
    return out


# -- what other parts ask (contract: plan.md) -----------------------------------------------------------------


def bookings_of_partner(db: Session, partner_id: str) -> list[dict]:
    """For the partner dashboard: newest first; address and phone only once accepted."""
    rows = db.scalars(select(ServiceBooking).where(
        ServiceBooking.partner_id == partner_id, ServiceBooking.status != "awaiting_payment")
        .order_by(ServiceBooking.start_at.desc(), ServiceBooking.id).limit(200))  # fmt: skip
    return [view(db, row, "partner", now()) for row in rows]


def earnings_of_partner(db: Session, partner_id: str) -> dict:
    """{outstanding_paise, paid_paise, payouts} of rite and in-person bookings."""
    outstanding = paid = 0
    sent: list[dict] = []
    partner = _puja_partner(db, partner_id)
    if partner:
        for e in db.scalars(select(PartnerEarning).join(
                ServiceBooking, ServiceBooking.order_id == PartnerEarning.order_id).where(
                PartnerEarning.partner_id == partner.id)):  # fmt: skip
            outstanding += payouts.outstanding(e)
            paid += e.paid_paise
        sent = [{"id": p.id, "amount_paise": p.amount_paise, "tds_paise": p.tds_paise, "tcs_paise": p.tcs_paise,
                 "status": p.status, "created_at": p.created_at.isoformat() + "Z"}
                for p in db.scalars(select(PartnerPayout).where(PartnerPayout.partner_id == partner.id)
                                    .order_by(PartnerPayout.created_at.desc()))]  # fmt: skip
    mine = select(ServiceBooking.id).where(ServiceBooking.partner_id == partner_id)
    for e in db.scalars(select(Earning).where(Earning.session_id.in_(mine))):
        outstanding += e.net_paise - e.reversed_paise - e.paid_paise
        paid += e.paid_paise
    return {"outstanding_paise": outstanding, "paid_paise": paid, "payouts": sent}


def delete_blocker(db: Session, user: User) -> str | None:
    """A message code while the account (customer or partner) has an open booking or money owed."""
    partner = partners.partner_of(db, user.id)
    mine = ServiceBooking.user_id == user.id
    if partner:
        mine = mine | (ServiceBooking.partner_id == partner.id)
    if db.scalar(select(ServiceBooking.id).where(mine, ServiceBooking.status.in_(OPEN)).limit(1)):
        return "bookingOpen"
    if partner and (payee := _puja_partner(db, partner.id)):
        owed = select(PartnerEarning.id).where(
            PartnerEarning.partner_id == payee.id,
            PartnerEarning.net_paise - PartnerEarning.reversed_paise > PartnerEarning.paid_paise)  # fmt: skip
        if db.scalar(owed.limit(1)):
            return "partnerMoneyOwed"
    return None


privacy.DELETE_BLOCKERS.append(delete_blocker)


# -- the clock ------------------------------------------------------------------------------------------------


def _step(db: Session, booking_id: str, at: datetime) -> None:
    payment, order, row = locked(db, booking_id)
    grace = timedelta(hours=partners_config()["proof_hours"])
    window = timedelta(days=consult(db)["dispute_window_days"])
    if row.status in ("offered", "accepted") and at < row.start_at and suspended(db, row):
        if row.status == "offered":  # the next purohit, else everything goes back
            _outcome(db, row, "suspended")
            _next(db, payment, order, row, at)
        else:
            _refund_all(db, payment, order, row, "cancelledOrder", "cancelled")
    elif row.status == "offered" and at > row.accept_by:
        _outcome(db, row, "timeout")
        _next(db, payment, order, row, at)
    elif row.status == "accepted" and at > end_of(db, row) + grace:
        if proof_needed(row) and not has_proof(db, row.id):  # not marked done, nothing shown: not performed
            _refund_all(db, payment, order, row, "notPerformed")
        else:
            row.status = "disputed"  # staff asks both sides, and looks at any proof
    elif row.status == "done" and proof_needed(row):
        if at > row.proof_due_at and not has_proof(db, row.id):
            _refund_all(db, payment, order, row, "proofMissing")
    elif row.status == "done" and at > row.done_at + window and not orders.refund_blocks(db, payment):
        _completed(db, payment, order, row, at)  # a home visit the customer neither confirmed nor disputed
    elif row.status == "completed" and payment and payment.status in core.PAID \
            and not payouts.refund_pending(db, order.id):  # fmt: skip
        accrue(db, row, at)


def run_due(db: Session, at: datetime | None = None) -> None:
    """Offer timeouts, missing proof, unconfirmed visits and earnings that waited; one commit per booking."""
    at = at or now()
    stopped = select(PartnerRole.partner_id).where(PartnerRole.status == "suspended")
    due = select(ServiceBooking.id).where(
        (ServiceBooking.status.in_(("offered", "accepted")) & ServiceBooking.partner_id.in_(stopped))
        | ((ServiceBooking.status == "offered") & (ServiceBooking.accept_by < at))
        | ((ServiceBooking.status == "accepted") & (ServiceBooking.start_at < at))
        | (ServiceBooking.status == "done"))  # fmt: skip
    rite = select(PartnerEarning.order_id)
    seen = select(Earning.session_id)
    waiting = select(ServiceBooking.id).where(
        ServiceBooking.status == "completed",
        ((ServiceBooking.kind == "rite") & ServiceBooking.order_id.not_in(rite))
        | ((ServiceBooking.kind == "in_person") & ServiceBooking.id.not_in(seen)))  # fmt: skip
    ids = [*db.scalars(due.limit(500)), *db.scalars(waiting.limit(500))]
    db.commit()
    for booking_id in ids:
        try:
            _step(db, booking_id, at)
            db.commit()
        except Exception as error:  # one bad booking must not stop the others
            db.rollback()
            log.error("a booking could not be processed: %s", type(error).__name__)


def purge(db: Session, at: datetime | None = None) -> None:
    """Addresses, names and proof files are kept `store_address_days` after a booking is over."""
    at = at or now()
    old = at - timedelta(days=get_settings().store_address_days)
    over = select(ServiceBooking.id).where(ServiceBooking.status.in_(CLOSED), ServiceBooking.start_at < old)
    for row in db.scalars(select(ServiceBooking).where(ServiceBooking.id.in_(over))):
        row.address_enc = row.sankalp_enc = None
    for proof in db.scalars(select(BookingProof).where(BookingProof.booking_id.in_(over))).all():
        with suppress(OSError):
            Path(proof.path).unlink(missing_ok=True)
        db.delete(proof)
    db.commit()
    # files whose row is gone (account deletion) go too
    kept = {Path(p).name for p in db.scalars(select(BookingProof.path))}
    root = proof_root()
    for path in root.iterdir() if root.is_dir() else ():
        if path.name not in kept and path.stat().st_mtime < (datetime.now(UTC) - timedelta(hours=1)).timestamp():
            path.unlink(missing_ok=True)


def payout_total(db: Session, service_partner_id: str, since: datetime) -> tuple[int, int]:
    """(paid out, TDS withheld) since `since`, of one person's payouts of both kinds."""
    total = withheld = 0
    a = db.scalar(select(Astrologer.id).where(Astrologer.partner_id == service_partner_id))
    if a:
        row = db.execute(select(func.coalesce(func.sum(Payout.amount_paise), 0),
                                func.coalesce(func.sum(Payout.tds_paise), 0)).where(
            Payout.astrologer_id == a, Payout.created_at >= since,
            Payout.status.in_(("pending", "processing", "paid")))).one()  # fmt: skip
        total, withheld = row[0], row[1]
    if payee := _puja_partner(db, service_partner_id):
        row = db.execute(select(func.coalesce(func.sum(PartnerPayout.amount_paise), 0),
                                func.coalesce(func.sum(PartnerPayout.tds_paise), 0)).where(
            PartnerPayout.partner_id == payee.id, PartnerPayout.created_at >= since,
            PartnerPayout.status.in_(("pending", "paid")))).one()  # fmt: skip
        total, withheld = total + row[0], withheld + row[1]
    return total, withheld
