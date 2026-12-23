"""Payments: intent, verified capture, grants, refunds and adjustments. Functions here never commit unless said;
locks are taken in the order payment -> wallet -> invoice counter."""

import json
import logging
from collections.abc import Callable
from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app import privacy
from backend.app.db import User, now
from backend.app.money import billing, invoices, ledger
from backend.app.money.gateway import NotConfigured, Rejected, get_gateway, get_store
from backend.app.money.models import (
    AuditLog,
    CreditLot,
    Entitlement,
    IdempotencyKey,
    LedgerEntry,
    Payment,
    PaymentEvent,
    Quote,
    ReconciliationAlert,
    Refund,
    ReportOrder,
    Subscription,
)
from backend.app.notify import notify
from backend.app.security import decrypt, encrypt, keyed_hash, new_id

log = logging.getLogger(__name__)
PAID = ("paid", "partially_refunded", "refunded")
MOVES = {
    "created": {"paid", "failed"}, "failed": {"paid"}, "paid": {"partially_refunded", "refunded"},
    "partially_refunded": {"partially_refunded", "refunded"}, "refunded": set(),
}  # fmt: skip
SOURCE = {"razorpay": "gateway", "play": "play", "apple": "storekit"}


class Retry(Exception):
    """The event cannot be applied yet; the provider must send it again."""


def idempotent(db: Session, user_id: str, scope: str, key: str | None, body, work: Callable[[], dict]) -> dict:
    """Run `work` once per key and commit. The key row is written first, so a second caller waits for the first."""
    if not key or len(key) > 64:
        raise HTTPException(400, "idempotencyKeyNeeded")
    digest = keyed_hash("body:" + json.dumps(body, sort_keys=True, default=str))

    def earlier() -> dict | None:
        row = db.get(IdempotencyKey, (user_id, scope, key), populate_existing=True)
        if row is None:
            return None
        if row.body_hash != digest:
            raise HTTPException(422, "idempotencyKeyReused")
        return decrypt(row.response_enc)

    if (found := earlier()) is not None:
        return found
    row = IdempotencyKey(user_id=user_id, scope=scope, key=key, body_hash=digest)
    db.add(row)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        if (found := earlier()) is not None:
            return found
        raise
    try:
        reply = work()
        row.response_enc = encrypt(reply)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return reply


def alert(db: Session, code: str, ref: str = "", run_id: str | None = None) -> None:
    log.warning("reconciliation alert: %s", code)
    db.add(ReconciliationAlert(code=code, ref=ref, run_id=run_id))


def locked_payment(db: Session, *where) -> Payment | None:
    query = select(Payment).where(*where).with_for_update().execution_options(populate_existing=True)
    return db.scalars(query).first()


def set_status(db: Session, payment: Payment, status: str) -> None:
    if status not in MOVES[payment.status]:
        raise ValueError(f"a payment cannot go from {payment.status} to {status}")
    db.add(PaymentEvent(payment_id=payment.id, from_status=payment.status, to_status=status))
    payment.status = status


def description_key(db: Session, payment: Payment) -> str:
    if payment.product_type == "wallet_recharge":
        return "walletRecharge"
    items = billing.catalogue(db) if payment.product_type == "report" else billing.plans(db)
    return items.get(payment.product_id, {}).get("name_key", "walletRecharge")


# -- purchase ------------------------------------------------------------------------------------------------


def create_intent(db: Session, user: User, quote: Quote, target_id: str = "") -> tuple[Payment, dict]:
    """A payment waiting for money, and what the app needs to take it. Nothing is granted here."""
    amount = quote.price_paise if quote.product_type == "wallet_recharge" else None
    _, item = billing.product(db, quote.product_type, quote.product_id, amount)
    payment = Payment(
        id=new_id(), user_id=user.id, quote_id=quote.id, product_type=quote.product_type,
        product_id=quote.product_id, target_id=target_id, amount_paise=quote.total_paise, currency=quote.currency,
        status="created", platform=quote.platform, path=quote.path,
    )  # fmt: skip
    reply = {"payment_id": payment.id, "path": quote.path, "user_choice": quote.user_choice,
             "amount_paise": quote.total_paise, "currency": quote.currency}  # fmt: skip
    if quote.path == "blocked":
        raise HTTPException(409, "paymentPathBlocked")
    try:
        if quote.path == "gateway":
            gateway = get_gateway()
            payment.provider = "razorpay"
            if quote.product_type == "subscription":
                if not item.get("gateway_plan_id"):
                    raise HTTPException(409, "planUnavailable")
                count = max(1, 3650 // item["period_days"])
                payment.provider_ref = gateway.create_subscription(item["gateway_plan_id"], count)
                reply["gateway"] = {"key_id": gateway.key_id, "subscription_id": payment.provider_ref}
            else:
                payment.provider_ref = gateway.create_order(payment.amount_paise, payment.currency, payment.id)
                reply["gateway"] = {"key_id": gateway.key_id, "order_id": payment.provider_ref}
        else:
            payment.provider = "play" if quote.path == "play" else "apple"
            get_store(payment.provider)
            product_id = item.get(f"{payment.provider}_product_id")
            if not product_id or quote.discount_paise:  # a store sells at its own price: no server coupon there
                raise HTTPException(409, "priceUnavailable")
            payment.provider_ref = payment.id
            reply["store"] = {"product_id": product_id, "account_id": payment.id}
    except NotConfigured as error:
        raise HTTPException(503, "paymentsUnavailable") from error
    db.add(payment)
    db.flush()
    return payment, reply


def pay_from_wallet(db: Session, user: User, quote: Quote, target_id: str) -> Payment:
    """Digital goods bought with wallet credit, within the lot rules. The tax invoice was issued at recharge."""
    payment = Payment(
        id=new_id(), user_id=user.id, quote_id=quote.id, provider="wallet", provider_ref=None,
        product_type=quote.product_type, product_id=quote.product_id, target_id=target_id,
        amount_paise=quote.total_paise, currency=quote.currency, status="created", platform=quote.platform,
        path="wallet",
    )  # fmt: skip
    db.add(payment)
    db.flush()
    try:
        ledger.spend(db, user.id, payment.amount_paise, quote.product_type, quote.platform, txn_id=payment.id)
    except ledger.LedgerError as error:
        raise HTTPException(409, str(error)) from error
    set_status(db, payment, "paid")
    _grant(db, payment)
    return payment


def capture(db: Session, provider: str, order_ref: str, payment_ref: str, amount: int, currency: str,
            period_end: datetime | None = None) -> Payment | None:  # fmt: skip
    """A verified server event says the money arrived. Safe to call any number of times."""
    payment = locked_payment(db, Payment.provider == provider, Payment.provider_ref == order_ref)
    if payment is None:
        alert(db, "unknownOrder", order_ref)
        return None
    if payment.status in PAID:
        if payment.provider_payment_id != payment_ref:
            alert(db, "duplicatePayment", payment_ref)
        return payment
    if amount != payment.amount_paise or currency != payment.currency or not payment_ref:
        alert(db, "amountMismatch", order_ref)
        return None
    payment.provider_payment_id = payment_ref
    set_status(db, payment, "paid")
    db.flush()
    _grant(db, payment, period_end)
    invoices.issue(db, payment, description_key(db, payment))
    quote = db.get(Quote, payment.quote_id)
    if quote.user_choice and payment.provider == "razorpay":
        try:
            get_store("play").report_external(payment.id, payment.amount_paise)
        except Exception as error:  # the purchase stands; the report to Google is followed up from the alert
            log.warning("external transaction not reported: %s", type(error).__name__)
            alert(db, "externalNotReported", payment.id)
    return payment


def failed(db: Session, provider: str, order_ref: str) -> None:
    payment = locked_payment(db, Payment.provider == provider, Payment.provider_ref == order_ref)
    if payment and payment.status == "created":
        set_status(db, payment, "failed")


def funding_path(payment: Payment) -> str:
    if payment.path == "play":
        return "play"
    return "gateway_web" if payment.path == "gateway" and payment.platform == "web" else "gateway_app"


def _grant(db: Session, payment: Payment, period_end: datetime | None = None) -> None:
    user_exists = db.get(User, payment.user_id) is not None
    if not user_exists:
        alert(db, "paidAfterDeletion", payment.id)
    if payment.product_type == "wallet_recharge":
        path = funding_path(payment)
        ledger.add_lot(db, payment.user_id, payment.amount_paise, path, payment.id)
        ledger.move_user(db, payment.user_id, payment.amount_paise, SOURCE[payment.provider], "recharge",
                         ref=payment.id, funding_path=path)  # fmt: skip
    else:
        if payment.provider != "wallet":
            source = ledger.system_account(db, SOURCE[payment.provider])
            revenue = ledger.system_account(db, "revenue")
            ledger.post(db, [(source, -payment.amount_paise), (revenue, payment.amount_paise)], "sale",
                        ref=payment.id)  # fmt: skip
        if payment.product_type == "report":
            order = db.get(ReportOrder, payment.target_id)
            if order and order.status == "awaiting_payment":
                order.status = "queued"
        else:  # subscription
            activate(db, payment, period_end)
    if user_exists:
        notify(db, payment.user_id, "account", "paymentReceived", {"payment_id": payment.id})


def activate(db: Session, payment: Payment, period_end: datetime | None = None) -> None:
    sub = db.get(Subscription, payment.target_id, with_for_update=True)
    if sub is None:
        return
    plan = billing.plans(db).get(sub.plan_id, {})
    start = max(now(), sub.period_end or now())
    sub.period_end = period_end or start + timedelta(days=plan.get("period_days", 30))
    sub.status = "active"
    for key in plan.get("grants", []):
        row = db.scalars(select(Entitlement).where(Entitlement.subscription_id == sub.id,
                                                   Entitlement.key == key)).first()  # fmt: skip
        if row is None:
            row = Entitlement(id=new_id(), user_id=sub.user_id, key=key, subscription_id=sub.id,
                              expires_at=sub.period_end)  # fmt: skip
            db.add(row)
        row.expires_at, row.revoked_at = sub.period_end, None
    db.flush()


def end_subscription(db: Session, sub: Subscription, status: str, revoke: bool) -> None:
    sub.status = status
    if revoke:
        for row in db.scalars(select(Entitlement).where(Entitlement.subscription_id == sub.id)):
            row.revoked_at = row.revoked_at or now()


# -- refunds -------------------------------------------------------------------------------------------------


def refunded_total(db: Session, payment_id: str) -> int:
    query = select(func.coalesce(func.sum(Refund.amount_paise), 0)).where(
        Refund.payment_id == payment_id, Refund.status != "failed"
    )
    return int(db.scalar(query))


def reserve_refund(db: Session, payment: Payment, amount: int, reason: str, external: bool = False) -> Refund:
    """A pending refund. It counts against the cap at once, and wallet credit is set aside so it cannot be spent.
    `external` is a refund the provider already made: it is recorded even if the credit is gone."""
    if payment.status not in PAID or amount <= 0 or amount > payment.amount_paise - refunded_total(db, payment.id):
        raise HTTPException(409, "refundTooLarge")
    row = Refund(id=new_id(), user_id=payment.user_id, payment_id=payment.id, amount_paise=amount,
                 status="pending", reason_enc=encrypt(reason))  # fmt: skip
    if payment.product_type == "wallet_recharge":
        ledger.lock_wallet(db, payment.user_id)
        lot = db.scalars(select(CreditLot).where(CreditLot.payment_id == payment.id)
                         .execution_options(populate_existing=True)).one()  # fmt: skip
        take = min(amount, lot.remaining_paise)
        if take < amount:
            if not external:
                raise HTTPException(409, "refundTooLarge")
            alert(db, "refundExceedsCredit", payment.id)
        if take:
            lot.remaining_paise -= take
            row.lot_id = lot.id
            row.ledger_txn_id = ledger.move_user(db, payment.user_id, -take, "refund_clearing", "refund_hold",
                                                 ref=row.id, funding_path=lot.funding_path)  # fmt: skip
    db.add(row)
    db.flush()
    return row


def _held(db: Session, refund: Refund) -> int:
    query = select(func.coalesce(func.sum(LedgerEntry.amount_paise), 0)).where(
        LedgerEntry.txn_id == refund.ledger_txn_id, LedgerEntry.account_id == "refund_clearing"
    )
    return int(db.scalar(query))


def complete_refund(db: Session, payment: Payment, refund: Refund, provider_ref: str | None) -> None:
    if refund.status == "done":
        return
    refund.status, refund.provider_refund_id = "done", provider_ref or refund.provider_refund_id
    amount = refund.amount_paise
    if payment.product_type == "wallet_recharge":
        held = _held(db, refund)
        if held:
            clearing, source = ledger.system_account(db, "refund_clearing"), ledger.system_account(
                db, SOURCE[payment.provider])  # fmt: skip
            ledger.post(db, [(clearing, -held), (source, held)], "refund", ref=refund.id)
    elif payment.provider == "wallet":
        _return_to_lots(db, payment, refund)
    else:
        revenue, source = ledger.system_account(db, "revenue"), ledger.system_account(db, SOURCE[payment.provider])
        ledger.post(db, [(revenue, -amount), (source, amount)], "refund", ref=refund.id)
    db.flush()
    full = refunded_done(db, payment.id) >= payment.amount_paise
    db.add(PaymentEvent(payment_id=payment.id, refund_id=refund.id, from_status="pending", to_status="done"))
    set_status(db, payment, "refunded" if full else "partially_refunded")
    invoices.credit_note(db, payment, refund)
    if full and payment.product_type == "report":
        order = db.get(ReportOrder, payment.target_id)
        if order:
            order.status = "refunded"
    if full and payment.product_type == "subscription":
        sub = db.get(Subscription, payment.target_id)
        if sub:
            end_subscription(db, sub, "refunded", revoke=True)
    if db.get(User, payment.user_id):
        notify(db, payment.user_id, "account", "refundDone", {"payment_id": payment.id})


def refunded_done(db: Session, payment_id: str) -> int:
    query = select(func.coalesce(func.sum(Refund.amount_paise), 0)).where(
        Refund.payment_id == payment_id, Refund.status == "done"
    )
    return int(db.scalar(query))


def _return_to_lots(db: Session, payment: Payment, refund: Refund) -> None:
    """Credit goes back to the lots it came from, so it keeps its spending rules."""
    ledger.lock_wallet(db, payment.user_id)
    spent = db.scalars(select(LedgerEntry).where(LedgerEntry.txn_id == payment.id, LedgerEntry.kind == "spend",
                                                 LedgerEntry.account_id != "revenue").order_by(LedgerEntry.id.desc())
                       )  # fmt: skip
    left = refund.amount_paise
    for entry in spent.all():
        lot = db.get(CreditLot, entry.ref, populate_existing=True)
        part = min(left, -entry.amount_paise, lot.initial_paise - lot.remaining_paise)
        if part > 0:
            lot.remaining_paise += part
            ledger.move_user(db, payment.user_id, part, "revenue", "refund", ref=lot.id, txn_id=refund.id,
                             funding_path=lot.funding_path)  # fmt: skip
            left -= part


def fail_refund(db: Session, payment: Payment, refund: Refund) -> None:
    refund.status = "failed"
    db.add(PaymentEvent(payment_id=payment.id, refund_id=refund.id, from_status="pending", to_status="failed"))
    if payment.product_type == "wallet_recharge" and (held := _held(db, refund)):
        lot = db.get(CreditLot, refund.lot_id, populate_existing=True)
        ledger.move_user(db, payment.user_id, held, "refund_clearing", "refund_release", ref=refund.id,
                         funding_path=lot.funding_path)  # fmt: skip
        lot.remaining_paise += held


def send_refund(db: Session, refund_id: str) -> Refund:
    """Ask the provider for a reserved refund, and commit. The refund id is the provider's idempotency key, so a
    retry after a lost answer never refunds twice."""
    refund = db.get(Refund, refund_id, populate_existing=True)
    payment = db.get(Payment, refund.payment_id)
    if refund.status != "pending" or refund.provider_refund_id:
        return refund
    provider_ref, status = None, "processed"
    if payment.provider != "wallet":
        try:
            provider_ref, status = get_gateway().refund(payment.provider_payment_id, refund.amount_paise, refund.id)
        except Rejected:
            status = "failed"
        except Exception as error:  # the answer is unknown: it stays pending, and reconciliation reports it
            log.warning("refund not confirmed: %s", type(error).__name__)
            return refund
    payment = locked_payment(db, Payment.id == payment.id)
    refund = db.get(Refund, refund_id, populate_existing=True)
    if refund.status == "pending":
        if status == "failed":
            fail_refund(db, payment, refund)
        elif status == "processed":
            complete_refund(db, payment, refund, provider_ref)
        else:
            refund.provider_refund_id = provider_ref
    db.commit()
    return refund


def provider_refunded(db: Session, provider: str, payment_ref: str, refund_ref: str, amount: int) -> None:
    """The provider says money went back: ours, or one made in its dashboard or store."""
    payment = locked_payment(db, Payment.provider == provider, Payment.provider_payment_id == payment_ref)
    if payment is None or payment.status not in PAID:
        raise Retry("refund before its payment")
    known = db.scalars(select(Refund).where(Refund.provider_refund_id == refund_ref)
                       .execution_options(populate_existing=True)).first()  # fmt: skip
    if known is None:  # our own call whose answer was lost, else a refund made outside
        known = db.scalars(select(Refund).where(
            Refund.payment_id == payment.id, Refund.status == "pending", Refund.provider_refund_id.is_(None),
            Refund.amount_paise == amount)).first()  # fmt: skip
    if known is None:
        if not 0 < amount <= payment.amount_paise - refunded_total(db, payment.id):
            alert(db, "refundTooLarge", payment.id)
            return
        known = reserve_refund(db, payment, amount, "provider", external=True)
    if known.status != "failed":
        complete_refund(db, payment, known, refund_ref)


def adjust(db: Session, actor_id: str, user_id: str, amount: int, reason: str) -> str:
    """A staff credit (promo) or debit of a wallet, within the caps, with an audit entry."""
    caps = billing.billing_config(db).get("caps", {})
    since = now() - timedelta(days=1)
    today = db.scalar(select(func.coalesce(func.sum(func.abs(AuditLog.amount_paise)), 0)).where(
        AuditLog.actor_id == actor_id, AuditLog.action == "adjustment", AuditLog.at >= since))  # fmt: skip
    if amount == 0 or abs(amount) > caps.get("adjustment_paise", 0) \
            or today + abs(amount) > caps.get("adjustment_day_paise", 0):  # fmt: skip
        raise HTTPException(409, "adjustmentTooLarge")
    target = db.get(User, user_id)
    if target is None or target.is_guest:  # a guest's rows move on sign-in; a wallet cannot
        raise HTTPException(404, "not found")
    txn = new_id()
    try:
        if amount > 0:
            ledger.lock_wallet(db, user_id)
            lot = ledger.add_lot(db, user_id, amount, "promo")
            ledger.move_user(db, user_id, amount, "promo", "adjustment", ref=lot.id, txn_id=txn,
                             funding_path="promo")  # fmt: skip
        else:
            ledger.spend(db, user_id, -amount, "realtime_session", "web", txn_id=txn, other="promo",
                         kind="adjustment")  # fmt: skip
    except ledger.LedgerError as error:
        raise HTTPException(409, str(error)) from error
    billing.audit(db, actor_id, "adjustment", user_id, after={"txn": txn, "reason": reason}, amount=amount)
    return txn


# -- account deletion ----------------------------------------------------------------------------------------


def delete_blocker(db: Session, user: User) -> str | None:
    paid = select(func.coalesce(func.sum(CreditLot.remaining_paise), 0)).where(
        CreditLot.user_id == user.id, CreditLot.promo.is_(False)
    )
    if db.scalar(paid) > 0:
        return "walletBalance"
    if db.scalar(select(Refund.id).where(Refund.user_id == user.id, Refund.status == "pending").limit(1)):
        return "refundPending"
    renewing = select(Subscription.id).where(
        Subscription.user_id == user.id, Subscription.status == "active", Subscription.cancel_at_period_end.is_(False),
        Subscription.path == "gateway", Subscription.period_end > now(),
    )  # fmt: skip
    return "activeSubscription" if db.scalar(renewing.limit(1)) else None


privacy.DELETE_BLOCKERS.append(delete_blocker)
