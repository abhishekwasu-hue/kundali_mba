"""Verified provider events (webhooks and store notifications), stored raw and applied once."""

from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.db import now
from backend.app.money import core
from backend.app.money.gateway import Event
from backend.app.money.ledger import insert_if_missing
from backend.app.money.models import Payment, Subscription, WebhookEvent
from backend.app.security import encrypt, new_id

ORPHAN_AFTER = timedelta(hours=12)  # a refund still without its payment by now is reported, not asked for again


def receive(db: Session, provider: str, event: Event, raw: bytes) -> bool:
    """False when the event was applied before. The raw body is committed first, then the effect with its mark."""
    insert_if_missing(db, WebhookEvent, provider=provider, event_id=event.event_id[:128],
                      raw_enc=encrypt(raw.decode("utf-8", "replace")), received_at=now())  # fmt: skip
    db.commit()
    query = select(WebhookEvent).where(WebhookEvent.provider == provider,
                                       WebhookEvent.event_id == event.event_id[:128])  # fmt: skip
    row = db.scalars(query.with_for_update().execution_options(populate_existing=True)).one()
    if row.processed_at:
        db.rollback()
        return False
    try:
        apply(db, provider, event, aged=now() - row.received_at > ORPHAN_AFTER)
        row.processed_at = now()
        db.commit()
    except Exception:
        db.rollback()
        raise
    return True


def right_product(db: Session, payment: Payment, e: Event) -> bool:
    """A store sale must be of the product the order was for: the buyer chooses both the product and the order id
    it carries. A cheaper product bought against a dearer order buys nothing (the store returns the money when it
    is not acknowledged)."""
    if payment.provider != "play" or e.product_id == core.store_product_id(db, payment):
        return True
    core.alert(db, "productMismatch", payment.id)
    return False


def apply(db: Session, provider: str, e: Event, aged: bool = False) -> None:
    if e.type == "paid":
        amount, currency = e.amount_paise, e.currency
        if provider != "razorpay":  # a store notification carries no price: the order's own
            order = core.locked_payment(db, Payment.provider == provider, Payment.provider_ref == e.order_ref)
            if order:
                if not right_product(db, order, e):
                    return
                amount, currency = amount or order.amount_paise, currency or order.currency
        core.capture(db, provider, e.order_ref, e.payment_ref, amount, currency)
    elif e.type == "failed":
        core.failed(db, provider, e.order_ref)
    elif e.type == "refunded":
        core.provider_refunded(db, provider, e.payment_ref, e.refund_ref, e.amount_paise, aged)
    elif e.type == "refund_failed":
        core.provider_refund_failed(db, provider, e.payment_ref, e.refund_ref, e.amount_paise)
    elif e.type.startswith("sub_"):
        _subscription(db, provider, e)


def _subscription(db: Session, provider: str, e: Event) -> None:
    sub = db.scalars(select(Subscription).where(Subscription.provider_ref == e.subscription_ref)
                     .with_for_update()).first()  # fmt: skip
    if sub is None or (provider == "play" and sub.path != "play"):  # a store names only its own subscriptions
        core.alert(db, "unknownSubscription", e.subscription_ref)
        return
    if e.type == "sub_cancelled":
        sub.cancel_at_period_end, sub.mandate_live, sub.mandate_cancel = True, False, ""
        if sub.period_end is None or sub.period_end <= now():
            core.end_subscription(db, sub, "cancelled", revoke=False)
        return
    if e.type == "sub_halted":
        core.end_subscription(db, sub, "halted", revoke=False)
        return
    end = datetime.fromtimestamp(e.period_end, UTC).replace(tzinfo=None) if e.period_end else None
    if db.scalars(select(Payment).where(Payment.provider == provider,
                                        Payment.provider_payment_id == e.payment_ref)).first():  # fmt: skip
        if e.resumed and sub.status == "active":
            sub.cancel_at_period_end = False
        return
    any_charge = db.scalars(select(Payment).where(Payment.target_id == sub.id)).first()
    if any_charge and not right_product(db, any_charge, e):
        return
    first = core.locked_payment(db, Payment.target_id == sub.id, Payment.status.in_(("created", "failed")))
    if first is None:  # a renewal: a new payment on the terms of the last one
        last = db.scalars(select(Payment).where(Payment.target_id == sub.id, Payment.ungranted.is_(False))
                          .order_by(Payment.created_at.desc())).first()  # fmt: skip
        if last is None:  # every earlier charge was refused: refuse this one the same way
            refused = db.scalars(select(Payment).where(Payment.target_id == sub.id)).first()
            core.subscription_mismatch(db, refused, e.payment_ref, e.amount_paise or refused.amount_paise, e.currency)
            return
        amount = e.amount_paise or last.amount_paise  # store notifications carry no price
        # the plan's own price (a first-charge coupon has ended), or what was charged last (it goes on)
        if amount not in (sub.plan_amount_paise, last.amount_paise) or e.currency != last.currency:
            core.subscription_mismatch(db, last, e.payment_ref, amount, e.currency)
            return
        first = Payment(
            id=new_id(), user_id=sub.user_id, quote_id=last.quote_id, provider=provider, provider_ref=e.payment_ref,
            product_type="subscription", product_id=last.product_id, target_id=sub.id,
            amount_paise=amount, currency=last.currency, status="created", platform=last.platform,
            path=last.path,
        )  # fmt: skip
        db.add(first)
        db.flush()
    amount = e.amount_paise or first.amount_paise  # store notifications carry no price
    core.capture(db, provider, first.provider_ref, e.payment_ref, amount, e.currency, period_end=end)
