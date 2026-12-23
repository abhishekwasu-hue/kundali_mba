"""Orders, stock and places. Stock and capacity are taken and given back with one conditional UPDATE each, so they
cannot be oversold. Locks are taken in the order payment -> order -> item. Nothing here commits unless said."""

import json
import logging
from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from backend.app import privacy
from backend.app.config import get_settings
from backend.app.db import User, now
from backend.app.money import billing, core
from backend.app.money.models import Payment
from backend.app.security import decrypt, encrypt, new_id
from backend.app.store.models import LiveSession, PujaSlot, StoreItem, StoreOrder

log = logging.getLogger(__name__)
PRODUCT = {"physical": "physical_good", "puja": "physical_service", "live": "live_session"}
OPEN = ("paid", "shipped", "return_requested")  # something is still owed to the buyer
LIVE_OPEN = ("scheduled", "live")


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


def create(db: Session, user_id: str, kind: str, ref_id: str, lines: list[dict], address: dict | None) -> StoreOrder:
    if not take(db, kind, ref_id, lines):
        raise HTTPException(409, "outOfStock" if kind == "physical" else "slotFull")
    row = StoreOrder(
        id=new_id(), user_id=user_id, kind=kind, ref_id=ref_id, lines_enc=encrypt(lines),
        address_enc=encrypt(address) if address else None,
        total_paise=sum(line["qty"] * line["unit_paise"] for line in lines),
        status="awaiting_payment", held=True, hold_until=now() + timedelta(minutes=get_settings().quote_minutes),
    )  # fmt: skip
    db.add(row)
    db.flush()
    return row


# -- hooks of the money core ---------------------------------------------------------------------------------


def paid(db: Session, payment: Payment) -> str | None:
    """Why the money has to go back, or None."""
    row = db.get(StoreOrder, payment.target_id, with_for_update=True, populate_existing=True)
    if row is None or row.status != "awaiting_payment":
        return "cancelledOrder"
    row.status = "paid"
    return None


def refunded(db: Session, payment: Payment) -> None:
    """A full refund was made. What has not left us yet is given back to the shelf."""
    row = db.get(StoreOrder, payment.target_id, with_for_update=True, populate_existing=True)
    if row is None:
        return
    if row.status in ("awaiting_payment", "paid"):
        release(db, row)
    row.status = "refunded"


def unrefunded(db: Session, payment: Payment) -> None:
    """The provider says a refund of staff's did not happen after all: the order stands again."""
    row = db.get(StoreOrder, payment.target_id, with_for_update=True, populate_existing=True)
    if row is None or row.status != "refunded":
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
    row.status = "cancelled"
    if payment and payment.status in core.PAID:
        core.auto_refund(db, payment, reason)


def may_cancel(db: Session, payment: Payment | None, row: StoreOrder) -> str | None:
    """Why the buyer may not cancel, or None."""
    if row.status == "awaiting_payment":
        return None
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
        if live is None or live.state != "scheduled" or live.starts_at <= now():
            return "cancelTooLate"
    return None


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
    """Ends or cancels a live session; the caller holds no order lock and commits afterwards."""
    live.state = state
    db.commit()
    ids = db.scalars(select(StoreOrder.id).where(StoreOrder.kind == "live", StoreOrder.ref_id == live.id,
                                                 StoreOrder.status.in_(("awaiting_payment", "paid")))
                     ).all()  # fmt: skip
    for order_id in ids:
        payment, row = lock(db, order_id)
        if row and row.status == "paid" and state == "ended":
            row.status = "done"
        elif row and row.status in ("awaiting_payment", "paid"):
            cancel_locked(db, payment, row, "sessionCancelled")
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
        row.status = "cancelled"
    db.flush()


privacy.DELETE_BLOCKERS.append(delete_blocker)


def preview(db: Session, product_type: str, price: int, platform: str, country: str) -> dict:
    """Price, tax, total and refund terms before anything is ordered. Nothing is written."""
    s = get_settings()
    rate, _, _ = billing.tax_setup(product_type, s)
    taxable, tax, total = billing.tax_of(price, rate, s.tax_inclusive)
    path = billing.route(platform, country, product_type, billing.billing_config(db))
    return {"price_paise": price, "discount_paise": 0, "tax_rate_bps": rate, "tax_inclusive": s.tax_inclusive,
            "tax_paise": tax, "total_paise": total, "currency": "INR", "path": path.path,
            "refund_terms": billing.REFUND_TERMS[product_type]}  # fmt: skip
