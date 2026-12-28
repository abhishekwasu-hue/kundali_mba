"""Orders, stock and places. Stock and capacity are taken and given back with one conditional UPDATE each, so they
cannot be oversold. Locks are taken in the order payment -> order -> item. Nothing here commits unless said."""

import json
import logging
from contextlib import suppress
from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from backend.app import privacy
from backend.app.config import get_settings
from backend.app.consult import providers
from backend.app.consult.models import Astrologer
from backend.app.db import User, now
from backend.app.money import billing, core, ledger
from backend.app.money.gateway import NotConfigured
from backend.app.money.models import Payment, Refund
from backend.app.security import decrypt, encrypt, new_id
from backend.app.store.models import LiveSession, PujaSlot, StoreItem, StoreOrder

log = logging.getLogger(__name__)
PRODUCT = {"physical": "physical_good", "puja": "physical_service", "live": "live_session",
           "booking": "physical_service"}  # fmt: skip
OPEN = ("paid", "shipped", "return_requested")  # something is still owed to the buyer
LIVE_OPEN = ("scheduled", "live")
LIVE_OVER = ("ended", "cancelled")
CLOSED = ("delivered", "done", "cancelled", "refunded")
ROOM_PREFIX = "live-"


def lines_of(row: StoreOrder) -> list[dict]:
    return decrypt(row.lines_enc)


def names(item: StoreItem | LiveSession, lang: str) -> str:
    table = json.loads(item.names if isinstance(item, StoreItem) else item.titles)
    return table.get(lang) or table.get("en", "")


# -- stock and places ----------------------------------------------------------------------------------------


def _moved(db: Session, statement) -> bool:
    return db.execute(statement.execution_options(synchronize_session=False)).rowcount == 1


def take(db: Session, kind: str, ref_id: str, lines: list[dict]) -> bool:
    """Takes all of it or, returning False, nothing the caller may keep (roll back)."""
    if kind == "physical":
        return all(
            _moved(db, update(StoreItem).where(StoreItem.id == line["item_id"], StoreItem.stock >= line["qty"])
                   .values(stock=StoreItem.stock - line["qty"]))
            for line in sorted(lines, key=lambda x: x["item_id"])
        )  # fmt: skip
    model = PujaSlot if kind == "puja" else LiveSession
    qty = lines[0]["qty"]
    open_ = PujaSlot.starts_at > now() if kind == "puja" else LiveSession.state.in_(LIVE_OPEN)
    return _moved(db, update(model).where(model.id == ref_id, open_, model.booked + qty <= model.capacity)
                  .values(booked=model.booked + qty))  # fmt: skip


def release(db: Session, row: StoreOrder) -> None:
    """Gives back what the order holds, once. The caller has locked the order row."""
    if not row.held:
        return
    row.held = False
    lines = lines_of(row)
    if row.kind == "physical":
        for line in sorted(lines, key=lambda x: x["item_id"]):
            _moved(db, update(StoreItem).where(StoreItem.id == line["item_id"])
                   .values(stock=StoreItem.stock + line["qty"]))  # fmt: skip
    else:
        model = PujaSlot if row.kind == "puja" else LiveSession
        _moved(db, update(model).where(model.id == row.ref_id).values(booked=model.booked - lines[0]["qty"]))


def lock(db: Session, order_id: str) -> tuple[Payment | None, StoreOrder | None]:
    """The order and the payment that paid (or is to pay) it, payment first."""
    found = db.scalars(select(Payment.id).where(Payment.target_id == order_id, Payment.ungranted.is_(False))).first()
    payment = core.locked_payment(db, Payment.id == found) if found else None
    return payment, db.get(StoreOrder, order_id, with_for_update=True, populate_existing=True)


# -- creating ------------------------------------------------------------------------------------------------


def check_caps(db: Session, user_id: str, lines: list[dict]) -> None:
    """One person cannot sit on the stock with orders that are not paid. Counted under the person's lock."""
    s = get_settings()
    ledger.lock_wallet(db, user_id)
    unpaid = db.scalars(select(StoreOrder).where(StoreOrder.user_id == user_id,
                                                 StoreOrder.status == "awaiting_payment")).all()  # fmt: skip
    units = sum(line["qty"] for row in unpaid for line in lines_of(row)) + sum(line["qty"] for line in lines)
    if len(unpaid) >= s.store_max_open_orders or units > s.store_max_units:
        raise HTTPException(409, "tooManyOrders")


def _left(db: Session, kind: str, ref_id: str, lines: list[dict]) -> bool:
    """A look without a lock, so that nothing is asked of the gateway for what is plainly gone."""
    if kind == "physical":
        return all(db.scalar(select(StoreItem.stock).where(StoreItem.id == x["item_id"])) >= x["qty"] for x in lines)
    model = PujaSlot if kind == "puja" else LiveSession
    return db.scalar(select(model.capacity - model.booked).where(model.id == ref_id)) >= lines[0]["qty"]


def _full(kind: str) -> HTTPException:
    return HTTPException(409, "outOfStock" if kind == "physical" else "slotFull")


def shipping_fee(kind: str, goods: int) -> int:
    s = get_settings()
    free = s.shipping_free_above_paise is not None and goods >= s.shipping_free_above_paise
    return s.shipping_fee_paise if kind == "physical" and not free else 0


def new(db: Session, user_id: str, kind: str, ref_id: str, lines: list[dict], address: dict | None) -> StoreOrder:
    """An order that holds nothing yet: `hold` takes the stock, last, so that its row lock is never kept while
    the gateway is asked."""
    if not _left(db, kind, ref_id, lines):
        raise _full(kind)
    goods = sum(line["qty"] * line["unit_paise"] for line in lines)
    fee = shipping_fee(kind, goods)
    row = StoreOrder(
        id=new_id(), user_id=user_id, kind=kind, ref_id=ref_id, lines_enc=encrypt(lines),
        address_enc=encrypt(address) if address else None,
        total_paise=goods + fee, shipping_paise=fee,
        status="awaiting_payment", held=False, hold_until=now() + timedelta(minutes=get_settings().quote_minutes),
    )  # fmt: skip
    db.add(row)
    db.flush()
    return row


def hold(db: Session, row: StoreOrder) -> None:
    if not take(db, row.kind, row.ref_id, lines_of(row)):
        raise _full(row.kind)
    row.held = True
    db.flush()


def create(db: Session, user_id: str, kind: str, ref_id: str, lines: list[dict], address: dict | None) -> StoreOrder:
    """An order with its stock taken, where no gateway is involved."""
    row = new(db, user_id, kind, ref_id, lines, address)
    hold(db, row)
    return row


def pay_left(payment: Payment | None, row: StoreOrder) -> int:
    """Seconds in which the order's own gateway order can still be paid; 0 when it cannot."""
    if row.status != "awaiting_payment" or payment is None or payment.provider != "razorpay" \
            or payment.status not in ("created", "failed") or not payment.provider_ref:  # fmt: skip
        return 0
    return max(0, int((row.hold_until - now()).total_seconds()))


# -- hooks of the money core ---------------------------------------------------------------------------------


def paid(db: Session, payment: Payment) -> str | None:
    """Why the money has to go back, or None."""
    row = db.get(StoreOrder, payment.target_id, with_for_update=True, populate_existing=True)
    if row is None or row.status != "awaiting_payment":
        return "cancelledOrder"
    row.status = "paid"
    if row.kind == "booking":
        return _booking().on_paid(db, row)
    return None


def _booking():
    from backend.app.booking import service  # it uses this module

    return service


def refunded(db: Session, payment: Payment) -> None:
    """A full refund was made. What has not left us yet is given back to the shelf."""
    row = db.get(StoreOrder, payment.target_id, with_for_update=True, populate_existing=True)
    if row is None:
        return
    if row.status in ("awaiting_payment", "paid"):
        release(db, row)
    row.status = "refunded"
    if row.kind == "booking":
        _booking().on_refunded(db, row.id)


def refund_failed(db: Session, payment: Payment) -> bool:
    """A refund did not happen on an order we had cancelled or taken back: it stays cancelled, and what is still
    owed goes back by itself. False when the order was not cancelled."""
    row = db.get(StoreOrder, payment.target_id, with_for_update=True, populate_existing=True)
    if row is None or row.cancelled_at is None:
        return False
    row.status = "cancelled"
    core.auto_refund(db, payment, "refundFailed")
    return True


def unrefunded(db: Session, payment: Payment) -> None:
    """The provider says a refund of staff's did not happen after all: the order stands again."""
    row = db.get(StoreOrder, payment.target_id, with_for_update=True, populate_existing=True)
    if row is None or row.status != "refunded":
        return
    if row.kind == "booking":  # nothing to take back; what was to happen is for staff to decide
        row.status = "paid"
        _booking().on_unrefunded(db, row.id)
        return
    if row.held:  # never given back: it had already left the shelf, or the service was over
        row.status = "done" if row.kind != "physical" else "delivered" if row.delivered_at else "shipped"
        return
    if take(db, row.kind, row.ref_id, lines_of(row)):
        row.held = True
    else:
        core.alert(db, "stockShort", row.id)
    row.status = "paid"


# -- cancelling ----------------------------------------------------------------------------------------------


def cancel_locked(db: Session, payment: Payment | None, row: StoreOrder, reason: str) -> None:
    """Cancels an unpaid or a paid order, refunding what was paid. `core.settle` sends it after the commit."""
    release(db, row)
    row.status, row.cancelled_at = "cancelled", now()
    if row.kind == "booking":
        _booking().on_order_cancelled(db, row.id)
    if payment and payment.status in core.PAID:
        core.auto_refund(db, payment, reason)


def may_cancel(db: Session, payment: Payment | None, row: StoreOrder) -> str | None:
    """Why the buyer may not cancel, or None."""
    if row.status == "awaiting_payment":
        return None
    if row.kind == "booking":  # its own rules: booking/service.py
        return "cancelInBookings"
    if row.status != "paid":
        return "orderState"
    if payment and payment.provider in ("play", "apple"):
        return "cancelOrderInStore"
    if row.kind == "puja":
        slot = db.get(PujaSlot, row.ref_id)
        if slot is None or slot.starts_at - now() < timedelta(hours=get_settings().puja_cancel_hours):
            return "cancelTooLate"
    if row.kind == "live":
        live = db.get(LiveSession, row.ref_id)
        if live is None or live.state != "scheduled":
            return "cancelTooLate"
        late = now() - live.starts_at
        no_show = late >= timedelta(minutes=get_settings().live_no_show_cancel_minutes)
        if late >= timedelta(0) and not no_show and host_approved(db, live):
            return "cancelTooLate"
    return None


def host_approved(db: Session, live: LiveSession) -> bool:
    return db.scalar(select(Astrologer.status).where(Astrologer.id == live.host_astrologer_id)) == "approved"


def refund_blocks(db: Session, payment: Payment | None) -> bool:
    """Money of this order is going back, or has: it is not to be shipped or performed."""
    if payment is None or payment.status not in core.PAID:
        return False
    pending = select(Refund.id).where(Refund.payment_id == payment.id, Refund.status == "pending").limit(1)
    return payment.status == "refunded" or db.scalar(pending) is not None \
        or core.refunded_total(db, payment.id) >= payment.amount_paise  # fmt: skip


def return_open(row: StoreOrder) -> bool:
    days = timedelta(days=get_settings().store_return_days)
    return (row.kind == "physical" and row.status == "delivered" and row.delivered_at is not None
            and now() - row.delivered_at <= days)  # fmt: skip


def expire(db: Session, at: datetime | None = None) -> int:
    """Unpaid orders past their hold give back what they took. One order per transaction."""
    due = db.scalars(select(StoreOrder.id).where(StoreOrder.status == "awaiting_payment",
                                                 StoreOrder.hold_until < (at or now())).limit(200)).all()  # fmt: skip
    done = 0
    for order_id in due:
        payment, row = lock(db, order_id)
        if row and row.status == "awaiting_payment" and not (payment and payment.status in core.PAID):
            cancel_locked(db, payment, row, "expired")
            done += 1
        db.commit()
    return done


def end_live(db: Session, live: LiveSession, state: str) -> None:
    """Ends or cancels a live session and commits. Safe to run again: it finishes what was left."""
    live.state = state
    db.commit()
    settle_live(db, live.id)


def settle_live(db: Session, live_id: str) -> None:
    """The orders of a session that is over: ended ones are done, cancelled ones refunded. One transaction each,
    so one that fails leaves the rest done and is tried again by the worker."""
    state = db.scalar(select(LiveSession.state).where(LiveSession.id == live_id))
    ids = db.scalars(select(StoreOrder.id).where(StoreOrder.kind == "live", StoreOrder.ref_id == live_id,
                                                 StoreOrder.status.in_(("awaiting_payment", "paid")))
                     ).all()  # fmt: skip
    for order_id in ids:
        try:
            payment, row = lock(db, order_id)
            if row and row.status == "paid" and state == "ended":
                row.status = "done"
            elif row and row.status in ("awaiting_payment", "paid"):
                cancel_locked(db, payment, row, "sessionCancelled")
            db.commit()
        except Exception as error:
            db.rollback()
            log.error("a live order was not settled: %s", type(error).__name__)


def close_room(live_id: str) -> None:
    with suppress(NotConfigured, OSError):  # an empty room is dropped by the provider on its own
        providers.get_calls().close_room(ROOM_PREFIX + live_id)


def overdue(db: Session, live: LiveSession, current: datetime) -> str | None:
    """The state a session left open should take now: not started (or its host may no longer host) is called off,
    still running well past its length is ended."""
    grace = timedelta(minutes=get_settings().live_no_show_grace_minutes)
    if live.state == "scheduled" and live.starts_at < current - grace:
        return "cancelled"
    if live.state == "live" and live.starts_at + timedelta(minutes=live.duration_minutes) + grace < current:
        return "ended"
    return "cancelled" if live.state in LIVE_OPEN and not host_approved(db, live) else None


def sweep_live(db: Session, at: datetime | None = None) -> None:
    """Closes sessions that are overdue, then finishes the orders of every session that is over."""
    current = at or now()
    for live_id in db.scalars(select(LiveSession.id).where(LiveSession.state.in_(LIVE_OPEN))).all():
        if overdue(db, db.get(LiveSession, live_id), current) is None:
            continue
        live = db.get(LiveSession, live_id, with_for_update=True, populate_existing=True)
        state = overdue(db, live, current)  # looked at again under the lock: the host may have acted meanwhile
        if state:
            live.state = state
            db.commit()
            close_room(live_id)
        db.commit()
    unsettled = select(StoreOrder.ref_id).join(LiveSession, LiveSession.id == StoreOrder.ref_id).where(
        StoreOrder.kind == "live", StoreOrder.status.in_(("awaiting_payment", "paid")),
        LiveSession.state.in_(LIVE_OVER)).distinct()  # fmt: skip
    for live_id in db.scalars(unsettled).all():
        settle_live(db, live_id)


def clear_addresses(db: Session, at: datetime | None = None) -> None:
    """An address is kept while the order is to be fulfilled, then for `store_address_days`."""
    current, s = at or now(), get_settings()
    keep = timedelta(days=max(s.store_address_days, s.store_return_days))  # a return still needs it
    db.execute(update(StoreOrder).where(StoreOrder.status.not_in(CLOSED)).values(closed_at=None))
    db.execute(update(StoreOrder).where(StoreOrder.status.in_(CLOSED), StoreOrder.closed_at.is_(None))
               .values(closed_at=current))  # fmt: skip
    db.execute(update(StoreOrder).where(StoreOrder.closed_at < current - keep)
               .values(address_enc=None, return_reason_enc=None))  # fmt: skip
    db.commit()


# -- account deletion ----------------------------------------------------------------------------------------


def delete_blocker(db: Session, user: User) -> str | None:
    open_ = select(StoreOrder.id).where(StoreOrder.user_id == user.id, StoreOrder.status.in_(OPEN))
    return "orderPending" if db.scalar(open_.limit(1)) else None


def forget(db: Session, user_id: str) -> None:
    """Unpaid orders are cancelled; a late payment for one is refunded as usual."""
    unpaid = select(StoreOrder).where(StoreOrder.user_id == user_id, StoreOrder.status == "awaiting_payment")
    for row in db.scalars(unpaid.with_for_update()):
        release(db, row)
        row.status, row.cancelled_at = "cancelled", now()
        if row.kind == "booking":
            _booking().on_order_cancelled(db, row.id)
    db.flush()


privacy.DELETE_BLOCKERS.append(delete_blocker)


def preview(db: Session, product_type: str, price: int, platform: str, country: str) -> dict:
    """Price, tax, total and refund terms before anything is ordered. Nothing is written."""
    s = get_settings()
    rate, _, _ = billing.tax_setup(product_type, s)
    taxable, tax, total = billing.tax_of(price, rate, s.tax_inclusive)
    path = billing.route(platform, country, product_type, billing.billing_config(db))
    return {"product": product_type, "price_paise": price, "discount_paise": 0, "tax_rate_bps": rate,
            "tax_inclusive": s.tax_inclusive, "tax_paise": tax, "total_paise": total, "currency": "INR",
            "path": path.path,
            "refund_terms": billing.REFUND_TERMS[product_type]}  # fmt: skip
