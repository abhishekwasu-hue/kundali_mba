"""Payments: intent, verified capture, grants, refunds and adjustments. Functions here never commit unless said;
locks are taken in the order payment -> wallet -> invoice counter."""

import json
import logging
from collections.abc import Callable
from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import func, or_, select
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
from backend.app.store.models import StoreOrder
from backend.updates.models import RenewalCycle

log = logging.getLogger(__name__)
PAID = ("paid", "partially_refunded", "refunded")
MOVES = {
    "created": {"paid", "failed"}, "failed": {"paid"}, "paid": {"partially_refunded", "refunded"},
    "partially_refunded": {"partially_refunded", "refunded"}, "refunded": set(),
}  # fmt: skip
CREDIT = ("wallet_recharge", "session_credit")  # money that becomes wallet credit
STORE_NAMES = {"physical_good": "storeGoods", "physical_service": "pujaBooking", "live_session": "liveSession"}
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


def set_status(db: Session, payment: Payment, status: str, correction: bool = False) -> None:
    """`correction` is for a refund the provider later reports as failed: the money is still with us."""
    back = correction and status in ("paid", "partially_refunded") and payment.status in PAID
    if not back and status not in MOVES[payment.status]:
        raise ValueError(f"a payment cannot go from {payment.status} to {status}")
    db.add(PaymentEvent(payment_id=payment.id, from_status=payment.status, to_status=status))
    payment.status = status


def store_mismatch(payment: Payment, bought) -> str | None:
    """Why a store purchase (a StorePurchase or a notification) is not what the order was for. The buyer's app
    chooses the product, the plan and the offer, so each is held against what was saved with the order."""
    subscription = payment.product_type == "subscription"
    if bought.product_id != payment.store_product_id or bought.offer_id:
        return "productMismatch"
    if subscription and bought.base_plan_id != payment.store_base_plan:
        return "productMismatch"
    if bought.recurring_paise is not None and (  # the price before tax can never be above what was shown
        bought.recurring_currency != payment.currency or bought.recurring_paise > payment.amount_paise
    ):
        return "priceMismatch"
    return None


def store_amount(listed: int, tax_inclusive: bool, expected: int) -> int:
    """What to book, and hold against the order, for a store sale listed at `listed`. A price before tax cannot be
    compared exactly (the tax charged follows the discounts), so there only a higher one than shown is wrong."""
    return expected if not tax_inclusive and listed < expected else listed


def description_key(db: Session, payment: Payment) -> str:
    if payment.product_type in CREDIT:
        return "sessionCredit" if payment.product_type == "session_credit" else "walletRecharge"
    if payment.product_type in STORE_NAMES:
        order = db.get(StoreOrder, payment.target_id)
        return "serviceBooking" if order and order.kind == "booking" else STORE_NAMES[payment.product_type]
    items = billing.catalogue(db) if payment.product_type == "report" else billing.plans(db)
    return items.get(payment.product_id, {}).get("name_key", "walletRecharge")


# -- purchase ------------------------------------------------------------------------------------------------


def create_intent(db: Session, user: User, quote: Quote, target_id: str = "") -> tuple[Payment, dict]:
    """A payment waiting for money, and what the app needs to take it. Nothing is granted here."""
    amount = quote.price_paise if quote.product_type in CREDIT else None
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
    if quote.coupon:  # before the provider is asked, without a lock
        billing.check_coupon_uses(db, user.id, quote.coupon)
    try:
        if quote.path == "gateway":
            gateway = get_gateway()
            payment.provider = "razorpay"
            if quote.product_type == "subscription":
                if not item.get("gateway_plan_id"):
                    raise HTTPException(409, "planUnavailable")
                count = max(1, 3650 // item["period_days"])
                full = billing.tax_of(quote.price_paise, quote.tax_rate_bps, quote.tax_inclusive)[2]
                try:
                    plan_amount = gateway.plan_amount(item["gateway_plan_id"])
                except Exception as error:
                    raise HTTPException(503, "paymentsUnavailable") from error
                if plan_amount != full:  # the gateway would charge something else than the price shown
                    log.error("a gateway plan does not match its price")
                    raise HTTPException(409, "planUnavailable")
                offer = billing.coupon_rule(db, quote.coupon).gateway_offer_id if quote.coupon else ""
                payment.provider_ref = gateway.create_subscription(item["gateway_plan_id"], count, offer)
                reply["gateway"] = {"key_id": gateway.key_id, "subscription_id": payment.provider_ref}
            else:
                payment.provider_ref = gateway.create_order(payment.amount_paise, payment.currency, payment.id)
                reply["gateway"] = {"key_id": gateway.key_id, "order_id": payment.provider_ref}
        else:
            payment.provider = "play" if quote.path == "play" else "apple"
            get_store(payment.provider)
            product_id = item.get(f"{payment.provider}_product_id")
            planned = quote.path == "play" and quote.product_type == "subscription"
            plan = (item.get("play_base_plan_id") or "") if planned else ""
            # a store sells at its own price: no server coupon there
            if not product_id or quote.discount_paise or (planned and not plan):
                raise HTTPException(409, "priceUnavailable")
            payment.provider_ref = payment.id
            payment.store_product_id, payment.store_base_plan = product_id, plan
            reply["store"] = {"product_id": product_id, "account_id": payment.id}
            if plan:
                reply["store"]["base_plan_id"] = plan
    except NotConfigured as error:
        raise HTTPException(503, "paymentsUnavailable") from error
    if quote.coupon:  # decided under the locks, now that no call is waiting; a refusal leaves an unused gateway order
        ledger.lock_wallet(db, user.id)
        billing.check_coupon_uses(db, user.id, quote.coupon, lock=True)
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
    if quote.coupon:
        ledger.lock_wallet(db, user.id)
        billing.check_coupon_uses(db, user.id, quote.coupon, lock=True)
    db.add(payment)
    db.flush()
    try:
        ledger.spend(db, user.id, payment.amount_paise, quote.product_type, quote.platform, txn_id=payment.id)
    except ledger.LedgerError as error:
        raise HTTPException(409, str(error)) from error
    set_status(db, payment, "paid")
    _grant(db, payment)
    return payment


def by_transaction(db: Session, provider: str, payment_ref: str) -> Payment | None:
    query = select(Payment).where(Payment.provider == provider, Payment.provider_payment_id == payment_ref)
    return db.scalars(query).first()


def stray(db: Session, order: Payment, payment_ref: str, amount: int, currency: str, code: str) -> Payment | None:
    """Money that arrived for an order but cannot buy it: its own paid row, so that it can be refunded."""
    if not payment_ref or amount <= 0:
        alert(db, code, order.provider_ref)
        return None
    if by_transaction(db, order.provider, payment_ref):
        return None
    row = Payment(
        id=new_id(), user_id=order.user_id, quote_id=order.quote_id, provider=order.provider,
        provider_ref=f"stray:{payment_ref}", provider_payment_id=payment_ref, product_type=order.product_type,
        product_id=order.product_id, amount_paise=amount, currency=currency, status="created",
        platform=order.platform, path=order.path, ungranted=True, store_product_id=order.store_product_id,
        store_base_plan=order.store_base_plan,
    )  # fmt: skip
    db.add(row)
    db.flush()
    _hold(db, row, code)
    return row


def _hold(db: Session, payment: Payment, code: str) -> None:
    """Book a paid payment that buys nothing."""
    set_status(db, payment, "paid")
    source, held = ledger.system_account(db, SOURCE[payment.provider]), ledger.system_account(db, "suspense")
    ledger.post(db, [(source, -payment.amount_paise), (held, payment.amount_paise)], "stray", ref=payment.id)
    alert(db, code, payment.id)


def stop_mandate(db: Session, subscription_id: str) -> None:
    sub = db.get(Subscription, subscription_id, with_for_update=True, populate_existing=True)
    if sub and sub.mandate_live:
        sub.mandate_cancel = "now"


def subscription_mismatch(db: Session, order: Payment, payment_ref: str, amount: int, currency: str) -> None:
    """A mandate that charges something we did not sell: the money goes back and no more is to be charged."""
    row = stray(db, order, payment_ref, amount, currency, "amountMismatch")
    if row:
        auto_refund(db, row, "amountMismatch")
    stop_mandate(db, order.target_id)


def over_coupon_limit(db: Session, payment: Payment, quote: Quote) -> bool:
    """Checked again when the money arrives, under the person's lock. Renewals of a granted charge are not uses."""
    if not quote.coupon:
        return False
    ledger.lock_wallet(db, payment.user_id)
    earlier = select(Payment.id).where(Payment.quote_id == quote.id, Payment.id != payment.id,
                                       Payment.status.in_(PAID), Payment.ungranted.is_(False))  # fmt: skip
    if db.scalar(earlier.limit(1)):
        return False
    rule = billing.coupon_rule(db, quote.coupon, lock=True)
    return billing.coupon_used_up(db, rule, payment.user_id, but_quote=quote.id, held=False)


def capture(db: Session, provider: str, order_ref: str, payment_ref: str, amount: int, currency: str,
            period_end: datetime | None = None) -> Payment | None:  # fmt: skip
    """A verified server event says the money arrived. Safe to call any number of times."""
    payment = locked_payment(db, Payment.provider == provider, Payment.provider_ref == order_ref)
    if payment is None:
        alert(db, "unknownOrder", order_ref)
        return None
    if payment.status in PAID:
        if payment.provider_payment_id != payment_ref:
            stray(db, payment, payment_ref, amount, currency, "duplicatePayment")
        return payment
    if amount != payment.amount_paise or currency != payment.currency or not payment_ref:
        if payment.product_type == "subscription":
            subscription_mismatch(db, payment, payment_ref, amount, currency)
        else:
            row = stray(db, payment, payment_ref, amount, currency, "amountMismatch")
            if row and provider == "play":  # the store took a price we did not show: it is not delivered
                auto_refund(db, row, "amountMismatch")
        return None
    if by_transaction(db, provider, payment_ref):
        alert(db, "duplicatePayment", payment.id)
        return None
    payment.provider_payment_id = payment_ref
    quote = db.get(Quote, payment.quote_id)
    if over_coupon_limit(db, payment, quote):
        payment.ungranted = True
        _hold(db, payment, "couponOverLimit")
        if payment.product_type == "subscription":
            stop_mandate(db, payment.target_id)
        else:  # a report: coupons apply to nothing else
            db.get(ReportOrder, payment.target_id).status = "cancelled"
        auto_refund(db, payment, "couponOverLimit")
        return payment
    set_status(db, payment, "paid")
    db.flush()
    unwanted = _grant(db, payment, period_end)
    invoices.issue(db, payment, description_key(db, payment))
    if unwanted:
        auto_refund(db, payment, unwanted)
    if quote.user_choice and payment.provider == "razorpay":
        try:
            get_store("play").report_external(payment.id, payment.amount_paise)
        except Exception as error:  # the purchase stands; the report to Google is followed up from the alert
            log.warning("external transaction not reported: %s", type(error).__name__)
            alert(db, "externalNotReported", payment.id)
    return payment


def auto_refund(db: Session, payment: Payment, reason: str) -> None:
    """Money that bought nothing goes back without waiting for staff. `settle` sends it after the commit."""
    if payment.provider in ("play", "apple"):
        payment.withheld = True
        alert(db, "refundInStore", payment.id)
        return
    left = payment.amount_paise - refunded_total(db, payment.id)
    if left > 0:
        reserve_refund(db, payment, left, f"auto: {reason}").auto = True
        db.flush()


def failed(db: Session, provider: str, order_ref: str) -> None:
    payment = locked_payment(db, Payment.provider == provider, Payment.provider_ref == order_ref)
    if payment and payment.status == "created":
        set_status(db, payment, "failed")


def funding_path(db: Session, payment: Payment) -> str:
    return funding_of(db, payment.path, payment.platform)


def funding_of(db: Session, path: str, platform: str) -> str:
    """The client names its platform, so a gateway recharge may buy digital goods on web only if the owner says
    the claim is to be trusted (`trust_web_platform`, off by default)."""
    if path == "play":
        return "play"
    trusted = billing.billing_config(db).get("trust_web_platform") is True
    return "gateway_web" if trusted and path == "gateway" and platform == "web" else "gateway_app"


def _grant(db: Session, payment: Payment, period_end: datetime | None = None) -> str | None:
    """What was paid for. Returns why nothing can be given, when the money has to go back."""
    user_exists = db.get(User, payment.user_id) is not None
    unwanted = None if user_exists else "paidAfterDeletion"
    if unwanted:
        alert(db, unwanted, payment.id)
    if payment.product_type in CREDIT:
        path = "session_credit" if payment.product_type == "session_credit" else funding_path(db, payment)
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
            order = db.get(ReportOrder, payment.target_id, with_for_update=True, populate_existing=True)
            if order and order.status == "awaiting_payment" and user_exists:
                order.status = "queued"
            elif order is None or order.status == "cancelled":
                unwanted = unwanted or "cancelledOrder"
                alert(db, unwanted, payment.id)
        elif user_exists and payment.product_type in STORE_NAMES:
            from backend.app.store import orders  # it uses this module

            unwanted = orders.paid(db, payment)
            if unwanted:
                alert(db, unwanted, payment.id)
        elif user_exists:  # subscription
            unwanted = activate(db, payment, period_end)
    # an update plan sends its own receipt with the invoice (updates/subscription.py)
    receipted = (payment.product_type == "subscription" and not unwanted
                 and "updates" in billing.plans(db).get(payment.product_id, {}).get("grants", []))  # fmt: skip
    if user_exists and not receipted:
        notify(db, payment.user_id, "account", "paymentReceived", {"payment_id": payment.id})
    return unwanted


def running_subscription(db: Session, user_id: str, other_than: str = "") -> bool:
    query = select(Subscription.id).where(
        Subscription.user_id == user_id, Subscription.id != other_than, Subscription.status == "active",
        Subscription.period_end > now(),
    )  # fmt: skip
    return db.scalar(query.limit(1)) is not None


def activate(db: Session, payment: Payment, period_end: datetime | None = None) -> str | None:
    sub = db.get(Subscription, payment.target_id, with_for_update=True, populate_existing=True)
    if sub is None:
        return None
    ledger.lock_wallet(db, sub.user_id)  # one live subscription per person
    reason = None
    if sub.refunded_at:
        reason = "chargeAfterRefund"
    elif sub.period_end is None and sub.status in ("cancelled", "refunded"):
        reason = "replacedSubscription"  # given up before it was paid
    elif running_subscription(db, sub.user_id, sub.id):
        reason = "secondSubscription"
    if reason:
        alert(db, reason, payment.id)
        if payment.provider == "razorpay":
            if sub.mandate_live:
                sub.mandate_cancel = "now"
            return reason
        # a store charge cannot be returned from here, so what was paid for is given
    plan = billing.plans(db).get(sub.plan_id, {})
    start = max(now(), sub.period_end or now())
    payment.period_end = period_end or start + timedelta(days=plan.get("period_days", 30))
    sub.period_end = max(payment.period_end, sub.period_end or payment.period_end)  # charges arrive in any order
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
    return None


ENDED = ("cancelled", "completed", "expired")
RETRY_CLAIM = timedelta(minutes=15)


def cancel_mandate(db: Session, sub: Subscription, at_cycle_end: bool) -> None:
    """Tell the gateway to charge no more. Raises when it has not accepted that and the mandate still stands."""
    gateway = get_gateway()
    # a mandate paused to skip a renewal cannot end "at the cycle's end": the paid period is ours and stays
    paused = db.scalar(select(RenewalCycle.id).where(
        RenewalCycle.subscription_id == sub.id, RenewalCycle.skip_requested_at.is_not(None),
        RenewalCycle.receipt_at.is_(None)).limit(1))  # fmt: skip
    at_cycle_end = at_cycle_end and paused is None
    try:
        gateway.cancel_subscription(sub.provider_ref, at_cycle_end)
    except Rejected:
        if gateway.subscription_status(sub.provider_ref) not in ENDED:
            raise
    sub.mandate_live, sub.mandate_cancel, sub.cancel_at_period_end = False, "", True
    if sub.status == "pending":
        sub.status = "cancelled"


def settle_one(db: Session) -> bool:
    """Carry out one thing owed to the provider: an automatic refund or a mandate cancellation that is due.
    Commits. False when nothing is due; what fails is due again later."""
    current = now()
    refund = db.scalars(
        select(Refund).where(Refund.auto, Refund.status == "pending", Refund.provider_refund_id.is_(None),
                             or_(Refund.next_attempt_at.is_(None), Refund.next_attempt_at <= current))
        .order_by(Refund.created_at).limit(1).with_for_update(skip_locked=True)
        .execution_options(populate_existing=True)
    ).first()  # fmt: skip
    if refund:
        refund.next_attempt_at = current + RETRY_CLAIM  # claimed before the call
        db.commit()
        send_refund(db, refund.id)
        return True
    sub = db.scalars(
        select(Subscription).where(Subscription.mandate_live, Subscription.mandate_cancel != "",
                                   or_(Subscription.mandate_retry_at.is_(None),
                                       Subscription.mandate_retry_at <= current))
        .limit(1).with_for_update(skip_locked=True).execution_options(populate_existing=True)
    ).first()  # fmt: skip
    if sub is None:
        db.commit()
        return False
    try:
        cancel_mandate(db, sub, sub.mandate_cancel == "cycle_end")
    except Exception as error:
        log.warning("a mandate was not cancelled: %s", type(error).__name__)
        sub.mandate_retry_at = current + timedelta(hours=1)
    db.commit()
    return True


def settle(db: Session, limit: int = 100) -> None:
    """A bounded run of `settle_one`. Webhooks and store verification leave this to the worker."""
    for _ in range(limit):
        if not settle_one(db):
            return


# -- report orders whose data is being erased ------------------------------------------------------------------


def drop_report_orders(db: Session, *where) -> None:
    """Orders about to lose their data: unpaid ones are cancelled, paid and unwritten ones are refunded."""
    query = select(ReportOrder).where(*where).with_for_update().execution_options(populate_existing=True)
    for order in db.scalars(query).all():
        if order.status == "awaiting_payment":
            order.status = "cancelled"
        elif order.status in ("queued", "failed"):
            order.status = "cancelled"
            paid = locked_payment(db, Payment.target_id == order.id, Payment.status.in_(PAID))
            if paid:
                auto_refund(db, paid, "cancelledOrder")
        order.data_enc = order.document_enc = order.profile_id = order.property_id = order.review_enc = None
    db.flush()


def abandon_report_order(db: Session, order_id: str) -> None:
    """A paid order there is nothing to write for: cancelled, and the money goes back. Locks the payment first, as
    a capture does."""
    paid = locked_payment(db, Payment.target_id == order_id, Payment.status.in_(PAID))
    order = db.get(ReportOrder, order_id, with_for_update=True, populate_existing=True)
    if order and order.status == "queued":  # a refund may have arrived meanwhile
        order.status = "cancelled"
        if paid:
            auto_refund(db, paid, "nothingToReport")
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
    if payment.product_type in CREDIT and not payment.ungranted:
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

    def pay_back(account: str, part: int) -> None:
        source = ledger.system_account(db, SOURCE[payment.provider])
        ledger.post(db, [(ledger.system_account(db, account), -part), (source, part)], "refund", ref=refund.id)

    if payment.ungranted:
        pay_back("suspense", amount)
    elif payment.product_type in CREDIT:
        held = _held(db, refund)
        if held:
            pay_back("refund_clearing", held)
        if amount > held:  # refunded by the provider after the credit was spent: a loss, booked as such
            pay_back("suspense", amount - held)
    elif payment.provider == "wallet":
        _return_to_lots(db, payment, refund)
    else:
        pay_back("revenue", amount)
    db.flush()
    full = refunded_done(db, payment.id) >= payment.amount_paise
    db.add(PaymentEvent(payment_id=payment.id, refund_id=refund.id, from_status="pending", to_status="done"))
    set_status(db, payment, "refunded" if full else "partially_refunded")
    if not payment.ungranted:
        invoices.credit_note(db, payment, refund)
    if full and not payment.ungranted and payment.product_type == "report":
        order = db.get(ReportOrder, payment.target_id)
        if order:
            order.status = "refunded"
    if full and not payment.ungranted and payment.product_type == "subscription":
        _refunded_subscription(db, payment)
    if full and not payment.ungranted and payment.product_type in STORE_NAMES:
        from backend.app.store import orders

        orders.refunded(db, payment)
    if not payment.ungranted and payment.product_type == "physical_service":
        from backend.app.store import payouts

        payouts.sync(db, payment)
    if db.get(User, payment.user_id):
        notify(db, payment.user_id, "account", "refundDone", {"payment_id": payment.id})


def _refunded_subscription(db: Session, payment: Payment) -> None:
    """Access ends only if the refunded charge paid for the current period. The mandate is cancelled either way:
    at once in that case, else at the end of the running cycle."""
    sub = db.get(Subscription, payment.target_id)
    if sub is None:
        return
    if payment.period_end is None:  # a charge that never started anything
        if sub.period_end is None:
            sub.status = "refunded"
        return
    sub.refunded_at = now()
    covering = payment.period_end >= sub.period_end and payment.period_end > now()
    if covering:
        end_subscription(db, sub, "refunded", revoke=True)
    if sub.mandate_live:
        sub.mandate_cancel = "now" if covering else "cycle_end"


def refunded_done(db: Session, payment_id: str) -> int:
    query = select(func.coalesce(func.sum(Refund.amount_paise), 0)).where(
        Refund.payment_id == payment_id, Refund.status == "done"
    )
    return int(db.scalar(query))


def _return_to_lots(db: Session, payment: Payment, refund: Refund) -> None:
    """Credit goes back to the lots it came from, so it keeps its spending rules. What earlier refunds of this
    payment already returned to a lot is taken off what that lot can still get."""
    ledger.lock_wallet(db, payment.user_id)
    spent = db.scalars(select(LedgerEntry).where(LedgerEntry.txn_id == payment.id, LedgerEntry.kind == "spend",
                                                 LedgerEntry.account_id != "revenue").order_by(LedgerEntry.id.desc())
                       ).all()  # fmt: skip
    earlier = select(Refund.id).where(Refund.payment_id == payment.id, Refund.id != refund.id)
    left = refund.amount_paise
    for entry in spent:
        returned = db.scalar(select(func.coalesce(func.sum(LedgerEntry.amount_paise), 0)).where(
            LedgerEntry.txn_id.in_(earlier), LedgerEntry.kind == "refund", LedgerEntry.ref == entry.ref,
            LedgerEntry.account_id != "revenue"))  # fmt: skip
        part = min(left, -entry.amount_paise - returned)
        if part > 0:
            lot = db.get(CreditLot, entry.ref, populate_existing=True)
            lot.remaining_paise += part
            ledger.move_user(db, payment.user_id, part, "revenue", "refund", ref=lot.id, txn_id=refund.id,
                             funding_path=lot.funding_path)  # fmt: skip
            ledger.claw_back(db, payment.user_id, lot)
            left -= part
    if left:
        raise ledger.LedgerError("a refund is more than was spent")


def fail_refund(db: Session, payment: Payment, refund: Refund) -> None:
    """The provider did not make this refund. One that is owed by itself (`auto`) stays pending, with what it
    holds, and is tried again later; any other is closed and staff may ask anew."""
    if refund.auto:
        refund.rejections += 1
        refund.provider_refund_id = None
        refund.next_attempt_at = now() + min(timedelta(days=1), RETRY_CLAIM * 4 ** min(refund.rejections - 1, 4))
        alert(db, "autoRefundFailed", refund.id)
        return
    refund.status = "failed"
    db.add(PaymentEvent(payment_id=payment.id, refund_id=refund.id, from_status="pending", to_status="failed"))
    if payment.product_type in CREDIT and (held := _held(db, refund)):
        lot = db.get(CreditLot, refund.lot_id, populate_existing=True)
        ledger.move_user(db, payment.user_id, held, "refund_clearing", "refund_release", ref=refund.id,
                         funding_path=lot.funding_path)  # fmt: skip
        lot.remaining_paise += held
    if payment.product_type in CREDIT and not payment.ungranted:
        _claw_back(db, payment)
    if payment.product_type in STORE_NAMES and not payment.ungranted:
        from backend.app.store import orders

        db.flush()
        orders.refund_failed(db, payment)


def _claw_back(db: Session, payment: Payment) -> None:
    """After a refund of a recharge is undone: settle again what its lot owes, or is owed."""
    db.flush()
    lot = db.scalars(select(CreditLot).where(CreditLot.payment_id == payment.id)
                     .execution_options(populate_existing=True)).one()  # fmt: skip
    ledger.claw_back(db, payment.user_id, lot)


def send_refund(db: Session, refund_id: str) -> Refund:
    """Ask the provider for a reserved refund, and commit. The refund id is the provider's idempotency key, so a
    retry after a lost answer never refunds twice."""
    refund = db.get(Refund, refund_id, populate_existing=True)
    payment = db.get(Payment, refund.payment_id)
    if refund.status != "pending" or refund.provider_refund_id:
        return refund
    provider_ref, status = None, "processed"
    if payment.provider != "wallet":
        # claimed before every call, first or retry: nobody closes or repeats it while the call runs
        locked_payment(db, Payment.id == payment.id)
        refund = db.get(Refund, refund_id, with_for_update=True, populate_existing=True)
        claimed = refund.claimed_until and refund.claimed_until > now()
        if claimed or refund.status != "pending" or refund.provider_refund_id:
            db.commit()
            return refund
        refund.claimed_until, refund.answer_unknown = now() + RETRY_CLAIM, True
        db.commit()
        try:
            # the same key for a lost answer, a new one after a definite refusal
            attempt = f"{refund.id}-{refund.rejections}" if refund.rejections else refund.id
            provider_ref, status = get_gateway().refund(payment.provider_payment_id, refund.amount_paise, attempt)
        except Rejected:
            status = "failed"
        except Exception as error:  # the answer is unknown: it stays pending, and reconciliation reports it
            log.warning("refund not confirmed: %s", type(error).__name__)
            locked_payment(db, Payment.id == payment.id)
            refund = db.get(Refund, refund_id, with_for_update=True, populate_existing=True)
            refund.claimed_until = None
            db.commit()
            return refund
    payment = locked_payment(db, Payment.id == payment.id)
    refund = db.get(Refund, refund_id, populate_existing=True)
    refund.claimed_until, refund.answer_unknown = None, False
    if refund.status != "pending":  # a late answer: keep the provider's id and tell finance
        if provider_ref and provider_ref != refund.provider_refund_id:
            if not db.scalar(select(Refund.id).where(Refund.provider_refund_id == provider_ref)):
                refund.provider_refund_id = provider_ref
            alert(db, "lateRefundAnswer", refund.id)
    elif status == "failed":
        fail_refund(db, payment, refund)
    elif status == "processed":
        complete_refund(db, payment, refund, provider_ref)
    else:
        refund.provider_refund_id = provider_ref
    db.commit()
    return refund


def poll_refund(db: Session, refund_id: str) -> Refund:
    """Ask what became of a refund the provider accepted as pending, and apply it. Commits."""
    refund = db.get(Refund, refund_id, populate_existing=True)
    if refund.provider_refund_id.startswith(ledger.CHARGEBACK):  # decided by the dispute's own events
        return refund
    try:
        status = get_gateway().refund_status(refund.provider_refund_id)
    except Exception as error:
        log.warning("a refund could not be looked up: %s", type(error).__name__)
        return refund
    payment = locked_payment(db, Payment.id == refund.payment_id)
    refund = db.get(Refund, refund_id, populate_existing=True)
    if refund.status == "pending" and status == "processed":
        complete_refund(db, payment, refund, None)
    elif refund.status == "pending" and status == "failed":
        fail_refund(db, payment, refund)
    db.commit()
    return refund


def retry_refund(db: Session, refund_id: str) -> Refund:
    refund = db.get(Refund, refund_id, populate_existing=True)
    return poll_refund(db, refund_id) if refund.provider_refund_id else send_refund(db, refund_id)


def _find_refund(db: Session, payment: Payment | None, refund_ref: str, amount: int) -> Refund | None:
    """By the provider's id; else our own call whose answer was lost."""
    known = db.scalars(select(Refund).where(Refund.provider_refund_id == refund_ref)
                       .execution_options(populate_existing=True)).first()  # fmt: skip
    if known is None and payment:
        known = db.scalars(select(Refund).where(
            Refund.payment_id == payment.id, Refund.status == "pending", Refund.provider_refund_id.is_(None),
            Refund.amount_paise == amount)).first()  # fmt: skip
    return known


def chargeback(db: Session, provider: str, payment_ref: str, dispute_id: str, amount: int, stage: str,
               aged: bool = False) -> None:  # fmt: skip
    """The gateway's dispute of a payment. "open": the money is at stake, so the credit (or the purchase's money) is
    set aside; "lost": it is gone, booked like a refund; "won": it is ours, everything is put back. The dispute id
    makes each step happen once, whatever order or how often the events arrive."""
    payment = locked_payment(db, Payment.provider == provider, Payment.provider_payment_id == payment_ref)
    if payment is None or payment.status not in PAID:
        if aged:
            alert(db, "orphanChargeback", dispute_id)
            return
        raise Retry("dispute before its payment")
    ref = ledger.CHARGEBACK + dispute_id
    known = db.scalars(select(Refund).where(Refund.provider_refund_id == ref)
                       .execution_options(populate_existing=True)).first()  # fmt: skip
    if known is None:
        alert(db, "chargeback", payment.id)
        if stage == "won":  # remembered as closed, so that a late "created" does not freeze the credit
            db.add(Refund(id=new_id(), user_id=payment.user_id, payment_id=payment.id, provider_refund_id=ref,
                          amount_paise=min(amount or payment.amount_paise, payment.amount_paise), status="failed",
                          reason_enc=encrypt("chargeback")))  # fmt: skip
            return
        left = payment.amount_paise - refunded_total(db, payment.id)
        amount = min(amount or left, left)
        if amount <= 0:  # already returned in full: finance checks that it was not returned twice
            alert(db, "refundTooLarge", payment.id)
            return
        known = reserve_refund(db, payment, amount, "chargeback", external=True)
        known.provider_refund_id = ref
        db.flush()
    if stage == "lost" and known.status == "pending":
        alert(db, "chargebackLost", payment.id)
        complete_refund(db, payment, known, ref)
    elif stage == "lost" and known.status == "failed":  # lost after it was closed for us: finance looks at it
        alert(db, "chargebackLost", payment.id)
    elif stage == "won" and known.status != "failed":
        alert(db, "chargebackWon", payment.id)
        if known.status == "pending":
            fail_refund(db, payment, known)
        else:
            _correct_refund(db, payment, known)


def provider_refunded(db: Session, provider: str, payment_ref: str, refund_ref: str, amount: int,
                      aged: bool = False) -> None:  # fmt: skip
    """The provider says money went back: ours, or one made in its dashboard or store. A refund whose payment we
    never saw is asked for again, until it is one we know or it has waited long enough; then it is reported."""
    payment = locked_payment(db, Payment.provider == provider, Payment.provider_payment_id == payment_ref)
    if payment is None or payment.status not in PAID:
        if aged or _find_refund(db, None, refund_ref, amount):
            alert(db, "orphanRefund", refund_ref)
            return
        raise Retry("refund before its payment")
    known = _find_refund(db, payment, refund_ref, amount)
    if known is None:
        if not amount and provider != "razorpay":  # a store takes a whole purchase back and names no amount
            amount = payment.amount_paise - refunded_total(db, payment.id)
            if not amount:
                return
        if not 0 < amount <= payment.amount_paise - refunded_total(db, payment.id):
            alert(db, "refundTooLarge", payment.id)
            return
        known = reserve_refund(db, payment, amount, "provider", external=True)
    if known.status == "failed":
        alert(db, "refundAfterFailure", known.id)
    else:
        complete_refund(db, payment, known, refund_ref)


def provider_refund_failed(db: Session, provider: str, payment_ref: str, refund_ref: str, amount: int) -> None:
    payment = locked_payment(db, Payment.provider == provider, Payment.provider_payment_id == payment_ref)
    known = _find_refund(db, payment, refund_ref, amount) if payment else None
    if known is None:
        alert(db, "orphanRefund", refund_ref)
    elif known.status == "pending":
        fail_refund(db, payment, known)
        alert(db, "refundFailed", known.id)
    elif known.status == "done":
        _correct_refund(db, payment, known)


def _correct_refund(db: Session, payment: Payment, refund: Refund) -> None:
    """A refund booked as done that the provider now says failed: the books and the grant are put back."""
    amount, source = refund.amount_paise, ledger.system_account(db, SOURCE[payment.provider])

    def take_back(account: str, part: int) -> None:
        ledger.post(db, [(source, -part), (ledger.system_account(db, account), part)], "refund_reversal",
                    ref=refund.id)  # fmt: skip

    was_full = payment.status == "refunded"
    if payment.ungranted:
        take_back("suspense", amount)
    elif payment.product_type in CREDIT:
        if held := _held(db, refund):
            take_back("refund_clearing", held)
            lot = db.get(CreditLot, refund.lot_id, populate_existing=True)
            ledger.move_user(db, payment.user_id, held, "refund_clearing", "refund_release", ref=refund.id,
                             funding_path=lot.funding_path)  # fmt: skip
            lot.remaining_paise += held
        if amount > held:
            take_back("suspense", amount - held)
    else:
        take_back("revenue", amount)
    refund.status = "failed"
    db.add(PaymentEvent(payment_id=payment.id, refund_id=refund.id, from_status="done", to_status="failed"))
    db.flush()
    if payment.product_type in CREDIT and not payment.ungranted:
        _claw_back(db, payment)
    set_status(db, payment, "partially_refunded" if refunded_done(db, payment.id) else "paid", correction=True)
    alert(db, "refundFailed", refund.id)
    if refund.auto:  # still owed; nothing was to be given for this money
        auto_refund(db, payment, "refundFailed")
    if payment.ungranted:
        return
    alert(db, "creditNoteToReverse", refund.id)  # credit notes are append-only: the accountant issues a debit note
    if payment.product_type in STORE_NAMES:
        from backend.app.store import orders

        if not orders.refund_failed(db, payment) and was_full and not refund.auto:
            orders.unrefunded(db, payment)
    if payment.product_type == "physical_service":
        from backend.app.store import payouts

        payouts.sync(db, payment)
    if refund.auto:
        return
    if was_full and payment.product_type == "report":
        order = db.get(ReportOrder, payment.target_id)
        if order and order.status == "refunded":
            order.status = "ready" if order.document_enc else "queued" if order.data_enc else "cancelled"
    if was_full and payment.product_type == "subscription":
        sub = db.get(Subscription, payment.target_id)
        if sub and sub.status == "refunded" and sub.period_end and sub.period_end > now():
            sub.status, sub.refunded_at = "active", None
            for row in db.scalars(select(Entitlement).where(Entitlement.subscription_id == sub.id)):
                row.revoked_at = None


def adjust(db: Session, actor_id: str, user_id: str, amount: int, reason: str) -> str:
    """A staff credit (promo) or debit of a wallet, within the caps, with an audit entry."""
    if user_id == actor_id:
        raise HTTPException(403, "notYourself")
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
                         kind="adjustment", promo_only=True)  # fmt: skip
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
    unwritten = select(ReportOrder.id).where(ReportOrder.user_id == user.id,
                                             ReportOrder.status.in_(("queued", "failed")))  # fmt: skip
    if db.scalar(unwritten.limit(1)):
        return "reportPending"
    charging = select(Subscription.id).where(
        Subscription.user_id == user.id, Subscription.mandate_live, Subscription.mandate_cancel == "",
        Subscription.status != "pending",
    )  # fmt: skip
    return "activeSubscription" if db.scalar(charging.limit(1)) else None


privacy.DELETE_BLOCKERS.append(delete_blocker)
