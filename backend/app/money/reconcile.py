"""Daily check that the books agree (docs/modules/money_core.md). It reports differences; the only things it
changes are refunds and cancellations already asked for."""

import logging
from contextlib import suppress
from datetime import datetime, timedelta

from sqlalchemy import and_, func, or_, select, update
from sqlalchemy.orm import Session

from backend.app.consult import earnings, retention
from backend.app.db import now
from backend.app.money import events, ledger
from backend.app.money.core import PAID, Retry, alert, by_transaction, capture, poll_refund, settle
from backend.app.money.gateway import NotConfigured, get_gateway, get_store
from backend.app.money.models import (
    CreditLot,
    Invoice,
    LedgerEntry,
    Payment,
    ReconciliationAlert,
    ReconciliationRun,
    Refund,
    ReportOrder,
    Subscription,
    Wallet,
    WalletAccount,
)
from backend.app.security import new_id
from backend.app.store import payouts
from backend.app.store.models import LiveSession, StoreOrder
from backend.updates.models import RenewalCycle

log = logging.getLogger(__name__)


def _problems(db: Session, current: datetime):
    total = func.sum(LedgerEntry.amount_paise)
    for txn in db.scalars(select(LedgerEntry.txn_id).group_by(LedgerEntry.txn_id).having(total != 0)):
        yield "unbalancedTxn", txn
    for wallet in db.scalars(select(Wallet).execution_options(populate_existing=True)).all():
        mine = select(WalletAccount.id).where(WalletAccount.user_id == wallet.user_id)
        booked = db.scalar(select(func.coalesce(total, 0)).where(LedgerEntry.account_id.in_(mine)))
        lots = db.scalar(select(func.coalesce(func.sum(CreditLot.remaining_paise), 0))
                         .where(CreditLot.user_id == wallet.user_id))  # fmt: skip
        if booked != wallet.cached_balance_paise:
            yield "walletMismatch", ""
        if lots != booked:
            yield "lotMismatch", ""
    yield from earnings.problems(db, current)
    yield from retention.problems(db, current)
    yield from payouts.problems(db)
    for refund in db.scalars(select(Refund).where(Refund.status == "done")).all():
        booked = db.scalar(select(func.coalesce(total, 0)).where(
            LedgerEntry.kind == "refund", LedgerEntry.amount_paise > 0,
            or_(LedgerEntry.ref == refund.id, LedgerEntry.txn_id == refund.id)))  # fmt: skip
        if booked != refund.amount_paise:
            yield "refundMismatch", refund.id
    unsettled = select(StoreOrder.id).join(LiveSession, LiveSession.id == StoreOrder.ref_id).where(
        StoreOrder.kind == "live", StoreOrder.status.in_(("awaiting_payment", "paid")),
        LiveSession.state.in_(("ended", "cancelled")))  # fmt: skip
    for order_id in db.scalars(unsettled):
        yield "liveOrderUnsettled", order_id
    for sub_id in db.scalars(select(Subscription.id).where(Subscription.mandate_live,
                                                           Subscription.mandate_cancel != "")):  # fmt: skip
        yield "mandateNotCancelled", sub_id
    uninvoiced = select(Payment.id).where(Payment.status.in_(PAID), Payment.provider != "wallet",
                                          Payment.ungranted.is_(False),
                                          Payment.id.not_in(select(Invoice.payment_id)))  # fmt: skip
    for payment_id in db.scalars(uninvoiced):
        yield "missingInvoice", payment_id
    for refund_id in db.scalars(select(Refund.id).where(Refund.auto, Refund.status == "pending",
                                                        Refund.rejections > 0)):  # fmt: skip
        yield "autoRefundFailed", refund_id
    old = select(Refund).where(Refund.status == "pending", Refund.created_at < current - timedelta(days=1))
    for refund in db.scalars(old).all():
        disputed = (refund.provider_refund_id or "").startswith(ledger.CHARGEBACK)
        yield "chargebackOpen" if disputed else "refundPending", refund.id
    stuck = select(ReportOrder.id).where(
        ReportOrder.status == "queued", ReportOrder.created_at < current - timedelta(days=1)
    )
    for order_id in db.scalars(stuck):
        yield "reportStuck", order_id
    waiting = _uncaptured(db, current)
    try:
        gateway = get_gateway()
    except NotConfigured:
        return
    for payment in waiting:
        try:
            if gateway.order_status(payment.provider_ref) == "paid" and _unbooked(db, gateway, payment):
                yield "missedCapture", payment.id
        except Exception:
            yield "gatewayUnreachable", payment.id


def _uncaptured(db: Session, current: datetime) -> list[Payment]:
    """Gateway orders old enough that the webhook should have come. A failed attempt does not end an order: a
    later one on the same order may have been paid."""
    return db.scalars(select(Payment).where(
        Payment.provider == "razorpay", Payment.status.in_(("created", "failed")),
        Payment.provider_ref.startswith("order_"),
        Payment.created_at.between(current - timedelta(days=7), current - timedelta(hours=1)))).all()  # fmt: skip


def _unbooked(db: Session, gateway, payment: Payment) -> bool:
    """Whether the gateway's "paid" order holds money that has no row here. Money booked aside (a wrong amount,
    held for refund) leaves its order's own payment waiting for good: that is not a missed capture."""
    found = gateway.captured_payments(payment.provider_ref)
    return not found or any(by_transaction(db, "razorpay", ref) is None for ref, _, _ in found)


def recover(db: Session, payment_id: str) -> bool:
    """Ask the gateway (our own authenticated call) what was captured for a payment's order, and apply it as the
    webhook would have. True when something was captured. Commits."""
    payment = db.get(Payment, payment_id, populate_existing=True)
    gateway, before = get_gateway(), payment.status
    if gateway.order_status(payment.provider_ref) != "paid":
        return False
    found = gateway.captured_payments(payment.provider_ref)
    if found and all(by_transaction(db, "razorpay", ref) for ref, _, _ in found) and before not in PAID:
        return False  # all of it is already booked, aside from this payment
    for payment_ref, amount, currency in found:
        capture(db, "razorpay", payment.provider_ref, payment_ref, amount, currency)
    if found and before not in PAID:
        alert(db, "captureRecovered", payment_id)
    db.commit()
    return bool(found)


def missed_captures(db: Session, current: datetime) -> None:
    try:
        get_gateway()
    except NotConfigured:
        return
    for payment_id in [p.id for p in _uncaptured(db, current)]:
        try:
            recover(db, payment_id)
        except Exception as error:  # still reported as missedCapture or gatewayUnreachable below
            db.rollback()
            log.warning("a capture was not recovered: %s", type(error).__name__)


def voided_purchases(db: Session, current: datetime) -> None:
    """Store refunds whose notification never arrived. Each is applied once, whichever way it came."""
    try:
        found = get_store("play").voided(current - timedelta(days=29))
    except NotConfigured:
        return
    except Exception as error:
        log.warning("voided purchases not read: %s", type(error).__name__)
        alert(db, "storeUnreachable", "play")
        db.commit()
        return
    for event in found:
        with suppress(Retry):  # its payment is not known yet: asked again tomorrow, reported after a while
            events.receive(db, "play", event, b"")


def store_refunds(db: Session) -> None:
    """Play purchases that bought nothing and are still paid: the refund is asked for again. The voided purchase
    then records it, so this runs after `voided_purchases`."""
    owed = select(Payment).where(Payment.provider == "play", Payment.status == "paid",
                                 or_(Payment.withheld, Payment.ungranted))  # fmt: skip
    for payment in db.scalars(owed).all():
        try:
            get_store("play").refund(payment.provider_payment_id)
        except NotConfigured:
            return
        except Exception as error:
            log.warning("a store purchase was not refunded: %s", type(error).__name__)
            alert(db, "refundInStore", payment.id)
            db.commit()


def _look(db: Session, current: datetime) -> list[tuple[str, str]]:
    """The checks read balances and the rows behind them one after the other. On PostgreSQL they read one snapshot,
    so that money moving meanwhile is not reported as a difference."""
    db.commit()
    bind = db.get_bind()
    if bind.dialect.name != "postgresql":
        return list(_problems(db, current))
    with Session(bind.execution_options(isolation_level="REPEATABLE READ")) as snapshot:
        return list(_problems(snapshot, current))


def run(db: Session, at: datetime | None = None) -> ReconciliationRun:
    """One reconciliation, committed. Pending refunds are looked up and owed cancellations tried first."""
    current = at or now()
    waiting = select(Refund.id).where(Refund.status == "pending", Refund.provider_refund_id.is_not(None))
    missed_captures(db, current)
    for refund_id in db.scalars(waiting).all():
        poll_refund(db, refund_id)
    voided_purchases(db, current)
    store_refunds(db)
    settle(db)
    found = _look(db, current)
    record = ReconciliationRun(id=new_id(), at=current, alerts=len(found),
                               checked=db.scalar(select(func.count()).select_from(Payment)))  # fmt: skip
    db.add(record)
    for code, ref in found:
        alert(db, code, ref, record.id)
    db.commit()
    return record


def daily(db: Session, at: datetime | None = None) -> bool:
    """Called by the worker: once a day, also closing subscriptions that ran out."""
    current = at or now()
    last = db.scalar(select(func.max(ReconciliationRun.at)))
    if last and current - last < timedelta(days=1):
        return False
    ended = current - timedelta(days=3)
    # after a skipped renewal the paid period is over, but the mandate will charge again: that plan is not finished
    coming = select(RenewalCycle.id).where(RenewalCycle.subscription_id == Subscription.id, or_(
        RenewalCycle.debit_at > ended,
        and_(RenewalCycle.skip_requested_at.is_not(None), RenewalCycle.receipt_at.is_(None))))  # fmt: skip
    db.execute(update(Subscription).where(
        Subscription.status == "active", Subscription.period_end < ended,
        ~and_(Subscription.path == "gateway", Subscription.mandate_live, Subscription.mandate_cancel == "",
              Subscription.cancel_at_period_end.is_(False), coming.exists()))
        .values(status="expired").execution_options(synchronize_session=False))  # fmt: skip
    run(db, current)
    return True


def report(db: Session) -> dict:
    runs = db.scalars(select(ReconciliationRun).order_by(ReconciliationRun.at.desc()).limit(10)).all()
    alerts = db.scalars(select(ReconciliationAlert).order_by(ReconciliationAlert.id.desc()).limit(100)).all()
    return {
        "runs": [{"id": r.id, "at": r.at.isoformat() + "Z", "payments": r.checked, "alerts": r.alerts} for r in runs],
        "alerts": [{"code": a.code, "ref": a.ref, "at": a.at.isoformat() + "Z"} for a in alerts],
    }
