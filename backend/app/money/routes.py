"""Money, paid reports and subscriptions. A module flag stops new purchases only: webhooks, history, invoices,
cancellations and refunds are always on."""

import importlib
import logging
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy import and_, func, or_, select

from backend.app import heavy as load
from backend.app.complete.share import shareable
from backend.app.config import get_settings
from backend.app.db import Profile, User, now
from backend.app.deps import DB, Me, client_of, require, write_limit
from backend.app.flags import enabled, feature
from backend.app.money import billing, core, events, invoices, ledger, reconcile
from backend.app.money.gateway import BadSignature, NotConfigured, Rejected, get_gateway, get_store
from backend.app.money.models import (
    CreditNote,
    Entitlement,
    Invoice,
    LedgerEntry,
    Payment,
    Quote,
    Refund,
    ReportOrder,
    Subscription,
    WalletAccount,
)
from backend.app.once import once
from backend.app.pdf import pdf_filename, render_pdf
from backend.app.schemas import QuestionIn
from backend.app.security import decrypt, encrypt, new_id
from backend.app.trust import guard
from backend.app.vastu import report as vastu_report
from backend.narrator.schema import Lang
from backend.updates import subscription

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["money"])
Key = Annotated[str | None, Header(alias="Idempotency-Key")]
Platform = Literal["web", "android", "ios"]
Id = Annotated[str, Field(max_length=32)]
# only these spend wallet credit: a live ticket is paid at the gateway or a store, an appointment needs one of them
RECHARGE_FLAGS = ("consult_chat", "consult_voice", "consult_video")


class Purchase(BaseModel):
    platform: Platform
    country: str = Field("IN", pattern=r"^[A-Z]{2}$")
    coupon: str = Field("", max_length=32)
    alternative_billing: bool = False  # India user choice on Android, only when offered


class QuoteIn(Purchase):
    product: Literal["report", "subscription", "wallet_recharge", "session_credit"]
    product_id: str = Field("", max_length=32)
    amount_paise: int | None = Field(None, gt=0, le=10_000_000)  # wallet recharge and session credit only


class OrderIn(Purchase):
    report_id: str = Field(max_length=32)
    profile_ids: list[Id] = Field(min_length=1, max_length=1)
    questions: list[QuestionIn] = Field([], max_length=10)
    lang: Lang | None = None
    quote_id: Id | None = None
    pay_with: Literal["new_payment", "wallet"] = "new_payment"
    # the detailed patrika only: how its charts are drawn, and which of the two separate systems it includes
    chart_style: Literal["north", "south", "east"] = "north"
    kp: bool = True
    lalkitab: bool = True


class SubscribeIn(Purchase):
    plan_id: str = Field(max_length=32)
    quote_id: Id | None = None


class PlayVerifyIn(BaseModel):
    payment_id: Id
    purchase_token: str = Field(min_length=8, max_length=4096)


class AppleVerifyIn(BaseModel):
    payment_id: Id
    signed_transaction: str = Field(min_length=8, max_length=16000)


class Reason(BaseModel):
    reason: str = Field(min_length=3, max_length=300)


class RefundIn(Reason):
    payment_id: Id
    amount_paise: int = Field(gt=0, le=10_000_000)


class AdjustmentIn(Reason):
    user_id: Id
    amount_paise: int = Field(ge=-10_000_000, le=10_000_000)


class RouteIn(BaseModel):
    product_type: str = Field(max_length=32)
    platform: Platform
    path: Literal["gateway", "play", "storekit", "blocked", "default"]  # default: as config/billing.yaml


class PriceIn(BaseModel):
    kind: Literal["report", "plan"]
    gateway_plan_id: str | None = Field(None, max_length=64)  # plans: the gateway plan that charges this price
    id: str = Field(max_length=32)
    price_paise: int | None = Field(None, ge=100, le=10_000_000)  # null = not on sale


def buyer(me: User) -> User:
    """Purchases need an account (not a guest) whose holder confirmed being 18 or older."""
    if me.is_guest:
        raise HTTPException(403, "signInFirst")
    if me.age_confirmed_at is None:
        raise HTTPException(403, "ageNeeded")
    return me


def selling(db, product: str, product_id: str = "") -> None:
    names = {"report": ("paid_reports",), "subscription": ("subscriptions",), "wallet_recharge": RECHARGE_FLAGS}
    if product == "report" and billing.catalogue(db).get(product_id, {}).get("kind") == "vastu":
        # sold by its own module: both of its switches
        on = enabled(db, "vastu") and enabled(db, "vastu_report")
    elif product == "report" and billing.catalogue(db).get(product_id, {}).get("format") == "complete":
        on = enabled(db, "paid_reports") and enabled(db, "report_complete")
    else:
        on = any(enabled(db, name) for name in names["wallet_recharge" if product == "session_credit" else product])
    if not on:
        raise HTTPException(404, "featureOff")


def _quote(db, me: User, product: str, product_id: str, body: Purchase, amount: int | None = None):
    return billing.make_quote(
        db, me.id, product, product_id, platform=body.platform, country=body.country, coupon=body.coupon,
        amount=amount, alternative_billing=body.alternative_billing,
    )  # fmt: skip


def page(db, model, me: User, column, cursor: str | None, limit: int, view) -> dict:
    """Newest first, `?cursor=&limit=`."""
    query = select(model).where(model.user_id == me.id)
    if cursor:
        last = db.get(model, cursor)
        if last is None or last.user_id != me.id:
            raise HTTPException(404, "not found")
        at = getattr(last, column.key)
        query = query.where(or_(column < at, and_(column == at, model.id < last.id)))
    rows = list(db.scalars(query.order_by(column.desc(), model.id.desc()).limit(limit + 1)))
    items = [view(r) for r in rows[:limit]]
    return {"items": items, "next_cursor": items[-1]["id"] if len(rows) > limit else None}


# -- quotes, wallet, verification ------------------------------------------------------------------------------


@router.post("/quotes", status_code=201, dependencies=[write_limit])
def create_quote(db: DB, me: Me, body: QuoteIn):
    selling(db, body.product, body.product_id)
    product_id = "" if body.product in core.CREDIT else body.product_id
    quote = _quote(db, buyer(me), body.product, product_id, body, body.amount_paise)
    db.commit()
    view = billing.quote_view(quote)
    if body.product == "wallet_recharge":
        path = core.funding_of(db, quote.path, body.platform)
        view["credit_buys"] = ledger.credit_buys(path)
    return view


class RechargeIn(BaseModel):
    quote_id: Id


@router.post("/me/wallet/recharges", status_code=201, dependencies=[write_limit])
def recharge(db: DB, me: Me, body: RechargeIn, key: Key = None):
    selling(db, "wallet_recharge")
    buyer(me)

    def work() -> dict:
        found = db.get(Quote, body.quote_id)
        product = "session_credit" if found and found.product_type == "session_credit" else "wallet_recharge"
        quote = billing.take_quote(db, me.id, body.quote_id, product, "")
        return core.create_intent(db, me, quote)[1]

    return core.idempotent(db, me.id, "recharge", key, body.model_dump(), work)


@router.get("/me/wallet")
def wallet(db: DB, me: Me):
    lots = ledger.open_lots(db, me.id)
    return {
        "currency": "INR", "balance_paise": sum(lot.remaining_paise for lot in lots), "usable": ledger.usable(lots),
        "lots": [{"funding": lot.funding_path, "remaining_paise": lot.remaining_paise, "promo": lot.promo}
                 for lot in lots],
    }  # fmt: skip


@router.get("/me/wallet/history")
def wallet_history(db: DB, me: Me, cursor: int | None = Query(None, ge=1), limit: int = Query(20, ge=1, le=100)):
    """What went in and out of the person's own wallet, newest first: one line per transaction and kind."""
    account = select(WalletAccount.id).where(WalletAccount.user_id == me.id, WalletAccount.kind == "user")
    last = func.max(LedgerEntry.id).label("id")
    query = (
        select(last, LedgerEntry.kind, func.sum(LedgerEntry.amount_paise), func.min(LedgerEntry.at))
        .where(LedgerEntry.account_id.in_(account))
        .group_by(LedgerEntry.txn_id, LedgerEntry.kind)
        .order_by(last.desc())
        .limit(limit + 1)
    )
    if cursor:
        query = query.having(func.max(LedgerEntry.id) < cursor)
    rows = db.execute(query).all()
    items = [{"id": row_id, "kind": kind, "amount_paise": int(amount), "at": at.isoformat() + "Z"}
             for row_id, kind, amount, at in rows[:limit]]  # fmt: skip
    return {"items": items, "next_cursor": items[-1]["id"] if len(rows) > limit else None}


def _verify(db, me: User, provider: str, payment_id: str, token: str) -> dict:
    buyer(me)
    try:
        store = get_store(provider)
    except NotConfigured as error:
        raise HTTPException(503, "paymentsUnavailable") from error
    payment = db.get(Payment, payment_id)
    if payment is None or payment.user_id != me.id or payment.provider != provider:
        raise HTTPException(404, "not found")
    subscription = payment.product_type == "subscription"
    product_id = payment.store_product_id  # as saved with the order, whatever the settings say now
    try:
        purchase = store.verify(product_id, token, subscription)
    except BadSignature as error:
        raise HTTPException(422, "purchaseNotVerified") from error
    except Exception as error:  # the store did not answer: nothing is known, the app asks again
        raise HTTPException(503, "somethingWrong") from error
    if purchase.account_id != payment.id:
        raise HTTPException(422, "purchaseNotVerified")
    if purchase.state == "pending":  # cash or a slow bank: granted by the store's notification when it completes
        raise HTTPException(409, "paymentPending")
    if purchase.state != "purchased" or not purchase.transaction_id:
        raise HTTPException(422, "purchaseNotVerified")
    # a later renewal of a subscription is booked from the store's notification, not from the app
    renewal = subscription and payment.status in core.PAID and payment.provider_payment_id != purchase.transaction_id
    wrong = core.store_mismatch(payment, purchase) if provider == "play" else None
    if wrong or (provider != "play" and purchase.product_id != product_id):
        if wrong and not core.by_transaction(db, provider, purchase.transaction_id):
            core.alert(db, wrong, payment.id)
            _give_back(db, store, payment.id, purchase.transaction_id)
        raise HTTPException(422, "purchaseNotVerified")
    if not renewal:
        amount = payment.amount_paise
        if purchase.amount_paise is not None:
            amount = core.store_amount(purchase.amount_paise, purchase.tax_inclusive, payment.amount_paise)
        captured = core.capture(db, provider, payment.provider_ref, purchase.transaction_id, amount,
                                purchase.currency if purchase.amount_paise is not None else payment.currency,
                                period_end=purchase.period_end)  # fmt: skip
        db.commit()
        # delivered only if this is the transaction recorded for the order; else the store returns the money
        if captured is None or captured.provider_payment_id != purchase.transaction_id:
            row = core.by_transaction(db, provider, purchase.transaction_id)
            if row and not _deliver(db, store, row, product_id, token):
                raise HTTPException(409, "purchaseRefunded")
            raise HTTPException(409, "alreadyProcessed")
    bought = core.by_transaction(db, provider, purchase.transaction_id) or payment
    if not _deliver(db, store, bought, product_id, token):
        raise HTTPException(409, "purchaseRefunded")
    return {"payment_id": payment.id, "status": payment.status}


def _deliver(db, store, payment: Payment, product_id: str, token: str) -> bool:
    """Consumes or acknowledges a purchase that was granted. One that could not be, or bought nothing, is never
    acknowledged and is given back: False. A failure to acknowledge is retried by verifying again, or by the store
    sending its notification again."""
    if payment.withheld or payment.ungranted:
        if payment.provider == "play" and payment.status == "paid":
            _give_back(db, store, payment.id, payment.provider_payment_id)
        return False
    try:
        store.acknowledge(product_id, token, payment.product_type != "subscription")
    except Exception as error:
        core.alert(db, "notAcknowledged", payment.id)
        db.commit()
        raise HTTPException(503, "somethingWrong") from error
    return True


def _give_back(db, store, payment_id: str, order_id: str) -> None:
    """Refund and revoke at once. The store's voided purchase then records it. A refusal is left to staff. A
    failure that may pass answers 503, so that the app or Pub/Sub comes again; reconciliation retries too, and the
    store itself returns a purchase that is never acknowledged after three days."""
    again = False
    try:
        store.refund(order_id)
    except Exception as error:
        log.warning("a store purchase was not refunded: %s", type(error).__name__)
        core.alert(db, "refundInStore", payment_id)
        again = not isinstance(error, Rejected)
    db.commit()
    if again:
        raise HTTPException(503, "somethingWrong")


@router.post("/payments/play/verify", dependencies=[write_limit])
def play_verify(db: DB, me: Me, body: PlayVerifyIn):
    return _verify(db, me, "play", body.payment_id, body.purchase_token)


@router.post("/payments/apple/verify", dependencies=[write_limit])
def apple_verify(db: DB, me: Me, body: AppleVerifyIn):
    return _verify(db, me, "apple", body.payment_id, body.signed_transaction)


async def raw_body(request: Request) -> bytes:
    return await request.body()


@router.post("/webhooks/{provider}")
def webhook(provider: Literal["razorpay", "play", "apple"], request: Request, db: DB,
            body: Annotated[bytes, Depends(raw_body)]):  # fmt: skip
    if len(body) > 32_000:
        raise HTTPException(413, "request too large")
    headers = {k.lower(): v for k, v in request.headers.items()}
    try:
        if provider == "razorpay":
            event = get_gateway().parse_webhook(headers, body)
        else:
            event = get_store(provider).parse_notification(headers, body)
    except NotConfigured as error:
        raise HTTPException(503, "paymentsUnavailable") from error
    except (BadSignature, ValueError, AttributeError, TypeError) as error:
        raise HTTPException(400, "badSignature") from error
    except Exception as error:  # the store's API did not answer while reading the notification: send it again
        log.warning("notification not read: %s", type(error).__name__)
        raise HTTPException(503, "somethingWrong") from error
    try:
        fresh = events.receive(db, provider, event, body)
    except core.Retry as error:
        raise HTTPException(409, "tryAgain") from error
    # a purchase the app never came back for is consumed or acknowledged from here, or Google takes it back
    if provider == "play" and event.type in ("paid", "sub_charged"):
        _delivered_from_notification(db, event)
    return {"ok": True, "duplicate": not fresh}


def _delivered_from_notification(db, event) -> None:
    store, bought = get_store("play"), core.by_transaction(db, "play", event.payment_ref)
    if bought:
        if bought.status == "paid":  # a refunded one needs nothing more
            _deliver(db, store, bought, event.product_id, event.token)
        return
    ordered = select(Payment).where(Payment.provider == "play", Payment.provider_ref == event.order_ref)
    order = db.scalars(ordered).first()
    if order and core.store_mismatch(order, event):  # nothing was recorded, and the money goes back
        _give_back(db, store, order.id, event.payment_ref)


# -- invoices ----------------------------------------------------------------------------------------------


@router.get("/me/invoices")
def list_invoices(db: DB, me: Me, cursor: str | None = None, limit: int = Query(30, ge=1, le=100)):
    return page(db, Invoice, me, Invoice.issued_at, cursor, limit, lambda r: invoices.view(db, r))


@router.get("/me/invoices/{invoice_id}")
def get_invoice(invoice_id: str, db: DB, me: Me):
    row = db.get(Invoice, invoice_id)
    if row is None or row.user_id != me.id:
        raise HTTPException(404, "not found")
    return invoices.view(db, row)


# -- paid reports ------------------------------------------------------------------------------------------


@router.get("/reports/catalogue", dependencies=[feature("paid_reports")])
def report_catalogue(db: DB):
    return {"items": [
        {"id": key, "name": item["name_key"], "about": item["desc_key"], "price_paise": item["price_paise"],
         "currency": "INR", "max_questions": item.get("max_questions", 0), "on_sale": bool(item["price_paise"])}
        for key, item in billing.catalogue(db).items() if not item.get("kind")  # other kinds have their own page
        and (item.get("format") != "complete" or enabled(db, "report_complete"))
    ]}  # fmt: skip


def order_view(row: ReportOrder) -> dict:
    return {"id": row.id, "report_id": row.report_id, "status": row.status, "lang": row.lang,
            "property_id": row.property_id,
            "created_at": row.created_at.isoformat() + "Z"}  # fmt: skip


@router.post("/reports/orders", status_code=201, dependencies=[feature("paid_reports"), write_limit])
def create_order(db: DB, me: Me, body: OrderIn, key: Key = None):
    buyer(me)

    def work() -> dict:
        item = billing.catalogue(db).get(body.report_id)
        if item is None or item.get("kind"):
            raise HTTPException(404, "not found")
        if item.get("format") == "complete" and not enabled(db, "report_complete"):
            raise HTTPException(404, "featureOff")
        profile = db.get(Profile, body.profile_ids[0])
        if profile is None or profile.user_id != me.id:
            raise HTTPException(404, "not found")
        limit = item.get("max_questions", 0)
        if len(body.questions) > limit:
            raise HTTPException(422, "tooManyQuestions")
        if "questions" in item["sections"] and not body.questions:
            raise HTTPException(422, "questionNeeded")
        data = decrypt(profile.data_enc)
        data["questions"] = [q.model_dump() for q in body.questions]
        guard.screen_questions(db, me.id, [q.text for q in body.questions])
        made_from = {"profile": data, "as_of": str(now().date())}
        if item.get("format") in ("detailed", "complete"):
            made_from["detailed"] = {"chart_style": body.chart_style, "kp": body.kp, "lalkitab": body.lalkitab}
        if body.quote_id:
            quote = billing.take_quote(db, me.id, body.quote_id, "report", body.report_id)
        else:
            quote = _quote(db, me, "report", body.report_id, body)
            quote.used = True
        order = ReportOrder(
            id=new_id(), user_id=me.id, report_id=body.report_id, profile_id=profile.id,
            lang=body.lang or me.lang or "mr", status="awaiting_payment",
            data_enc=encrypt(made_from),
        )  # fmt: skip
        db.add(order)
        db.flush()
        if body.pay_with == "wallet":
            payment = core.pay_from_wallet(db, me, quote, order.id)
            intent = {"payment_id": payment.id, "path": "wallet", "amount_paise": payment.amount_paise}
        else:
            intent = core.create_intent(db, me, quote, order.id)[1]
        return {"order": order_view(order), "quote": billing.quote_view(quote), "payment": intent}

    return core.idempotent(db, me.id, "report_order", key, body.model_dump(mode="json"), work)


def _order(db, me: User, order_id: str) -> ReportOrder:
    row = db.get(ReportOrder, order_id)
    if row is None or row.user_id != me.id:
        raise HTTPException(404, "not found")
    return row


@router.get("/reports/orders")
def list_orders(db: DB, me: Me, cursor: str | None = None, limit: int = Query(30, ge=1, le=100)):
    return page(db, ReportOrder, me, ReportOrder.created_at, cursor, limit, order_view)


@router.get("/reports/orders/{order_id}")
def get_order(order_id: str, db: DB, me: Me):
    return order_view(_order(db, me, order_id))


def _document(db, me: User, order_id: str) -> tuple[ReportOrder, dict]:
    row = _order(db, me, order_id)
    if row.status != "ready" or not row.document_enc:
        raise HTTPException(409, "reportNotReady")
    return row, decrypt(row.document_enc)


@router.get("/reports/orders/{order_id}/document")
def order_document(order_id: str, db: DB, me: Me):
    """The detailed or complete patrika as data, for the app to draw. Other reports are read as PDF."""
    document = _document(db, me, order_id)[1]
    if document.get("kind") not in PATRIKAS:
        raise HTTPException(404, "not found")
    return once(document)


PATRIKAS = ("detailed", "complete")  # the documents drawn from typed blocks


def without_private(document: dict) -> dict:
    def kept(blocks: list) -> list:
        return [b | {"blocks": kept(b["blocks"])} if "blocks" in b else b for b in blocks if b.get("id") != "private"]

    document = document | {"sections": [s | {"blocks": kept(s["blocks"])} for s in document["sections"]]}
    return shareable(document) if document.get("kind") == "complete" else document


def _detailed_pdf():
    """The detailed patrika's PDF writer. Guarded until the template is merged."""
    try:
        return importlib.import_module("backend.app.detailed.render").render_pdf
    except ModuleNotFoundError as error:
        if error.name != "backend.app.detailed.render":
            raise
        raise HTTPException(503, "somethingWrong") from None


@router.get("/reports/orders/{order_id}/pdf")
def order_pdf(
    request: Request, order_id: str, db: DB, me: Me, theme: str = Query("light", pattern="^(light|dark)$"),
    share: bool = False,
):  # fmt: skip
    """`share`: a patrika to hand to others, without the blocks marked private. Of the complete patrika it is a short
    copy without health, marriage, children and the person's questions (backend/app/complete/share.py)."""
    row, document = _document(db, me, order_id)
    if share and document.get("kind") in PATRIKAS:
        document = without_private(document)
    vastu = document.get("kind") == "vastu"
    filename = (vastu_report.filename if vastu else pdf_filename)(document["name"], row.lang)
    detailed = _detailed_pdf() if document.get("kind") in PATRIKAS else None
    with load.pdf_slot(me.id, client_of(request)):
        if vastu:
            content = vastu_report.bought_pdf(document)
        else:
            content = detailed(document) if detailed else render_pdf(document, row.lang, theme)
    return Response(content, media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="{filename}"'})  # fmt: skip


# -- subscriptions -----------------------------------------------------------------------------------------


@router.get("/plans", dependencies=[feature("subscriptions")])
def list_plans(db: DB):
    s = get_settings()
    rate, _, _ = billing.tax_setup("subscription", s)
    # config/billing.yaml lists the yearly plan of each tier first (change order 16, S4.6); `total_paise` has the GST
    return {"items": [
        {"id": key, "name": plan["name_key"], "price_paise": plan["price_paise"], "currency": "INR",
         "period_days": plan["period_days"], "on_sale": bool(plan["price_paise"]), "tier": plan.get("tier"),
         "period": plan.get("period"), "grants": plan.get("grants", []), "max_profiles": plan.get("max_profiles", 1),
         "questions_per_year": plan.get("questions_per_year", 0), "tax_rate_bps": rate,
         "total_paise": billing.tax_of(plan["price_paise"], rate, s.tax_inclusive)[2] if plan["price_paise"] else None}
        for key, plan in billing.plans(db).items()
    ]}  # fmt: skip


@router.post("/subscriptions", status_code=201, dependencies=[feature("subscriptions"), write_limit])
def subscribe(db: DB, me: Me, body: SubscribeIn, key: Key = None):
    buyer(me)
    if "updates" in billing.plans(db).get(body.plan_id, {}).get("grants", []) and subscription.minor_self(db, me.id):
        raise HTTPException(403, "ageNeeded")

    def work() -> dict:
        ledger.lock_wallet(db, me.id)  # one pending or live subscription per person
        if core.running_subscription(db, me.id):
            raise HTTPException(409, "activeSubscription")
        # none is running: whatever else the gateway could still charge (also one that lapsed) is given up
        given_up = or_(Subscription.status.in_(("pending", "halted")), Subscription.mandate_live)
        for old in db.scalars(select(Subscription).where(Subscription.user_id == me.id, given_up)):
            if old.status in ("pending", "halted"):
                old.status = "cancelled"
            if old.mandate_live:
                old.mandate_cancel = "now"
        if body.quote_id:
            quote = billing.take_quote(db, me.id, body.quote_id, "subscription", body.plan_id)
        else:
            quote = _quote(db, me, "subscription", body.plan_id, body)
            quote.used = True
        sub = Subscription(id=new_id(), user_id=me.id, plan_id=body.plan_id, path=quote.path, status="pending")
        db.add(sub)
        db.flush()
        payment, intent = core.create_intent(db, me, quote, sub.id)
        sub.provider_ref, sub.mandate_live = payment.provider_ref, quote.path == "gateway"
        sub.plan_amount_paise = billing.tax_of(quote.price_paise, quote.tax_rate_bps, quote.tax_inclusive)[2]
        return {"subscription_id": sub.id, "quote": billing.quote_view(quote), "payment": intent}

    reply = core.idempotent(db, me.id, "subscribe", key, body.model_dump(), work)
    core.settle(db, limit=5)  # a subscription given up for this one must not be charged
    return reply


def _current(db, me: User) -> Subscription | None:
    query = select(Subscription).where(Subscription.user_id == me.id, Subscription.status != "pending")
    return db.scalars(query.order_by((Subscription.status == "active").desc(), Subscription.created_at.desc())).first()


def _subscription_view(db, me: User) -> dict:
    sub = _current(db, me)
    keys = db.scalars(select(Entitlement.key).where(
        Entitlement.user_id == me.id, Entitlement.revoked_at.is_(None), Entitlement.expires_at > now()))  # fmt: skip
    plan = billing.plans(db).get(sub.plan_id, {}) if sub else {}
    return {
        "subscription": None if sub is None else {
            "name": plan.get("name_key"), "period_days": plan.get("period_days"),
            "id": sub.id, "plan_id": sub.plan_id, "status": sub.status, "path": sub.path,
            "cancel_at_period_end": sub.cancel_at_period_end,
            "period_end": sub.period_end.isoformat() + "Z" if sub.period_end else None,
        },
        "entitlements": sorted(set(keys)),
    }  # fmt: skip


@router.get("/me/subscription")
def my_subscription(db: DB, me: Me):
    return _subscription_view(db, me)


@router.post("/me/subscription/cancel", dependencies=[write_limit])
def cancel_subscription(db: DB, me: Me, subscription_id: str | None = Query(None, max_length=32)):
    """Stops the renewal; the paid period stays. Without an id: whatever can still be charged, else the current."""
    if subscription_id:
        sub = db.get(Subscription, subscription_id)
        sub = sub if sub and sub.user_id == me.id else None
    else:
        charging = select(Subscription).where(Subscription.user_id == me.id, Subscription.mandate_live)
        sub = db.scalars(charging.order_by(Subscription.created_at.desc())).first() or _current(db, me)
    if sub is None:
        raise HTTPException(404, "not found")
    if sub.mandate_live:
        running = sub.status == "active" and sub.period_end is not None and sub.period_end > now()
        try:
            core.cancel_mandate(db, sub, at_cycle_end=running)
        except Exception as error:
            raise HTTPException(503, "somethingWrong") from error
        db.commit()
    elif sub.status != "active":
        raise HTTPException(404, "not found")
    elif sub.path != "gateway":
        raise HTTPException(409, "cancelInStore")
    return _subscription_view(db, me)


# -- admin -------------------------------------------------------------------------------------------------

Refunder = Annotated[User, require("finance", "money.refund")]
Adjuster = Annotated[User, require("finance", "money.adjust")]
Owner = Annotated[User, require("admin", "money.config")]


@router.post("/admin/payments/{payment_id}/check")
def admin_check_payment(payment_id: str, db: DB, staff: Refunder):
    """For money the buyer says they paid and we did not get told of: the gateway is asked, and what it has captured
    is applied exactly as its webhook would have. Safe to repeat."""
    payment = db.get(Payment, payment_id)
    if payment is None:
        raise HTTPException(404, "not found")
    if payment.user_id == staff.id:
        raise HTTPException(403, "notYourself")
    if payment.provider != "razorpay" or not (payment.provider_ref or "").startswith("order_"):
        raise HTTPException(409, "notGatewayOrder")
    billing.audit(db, staff.id, "payment_check", payment.id)
    db.commit()
    try:
        found = reconcile.recover(db, payment_id)
    except Exception as error:
        db.rollback()
        raise HTTPException(503, "paymentsUnavailable") from error
    core.settle(db, limit=5)
    return {"payment_id": payment_id, "captured": found, "status": db.get(Payment, payment_id).status}


@router.post("/admin/refunds", status_code=201)
def admin_refund(db: DB, staff: Refunder, body: RefundIn, key: Key = None):
    def work() -> dict:
        payment = core.locked_payment(db, Payment.id == body.payment_id)
        if payment is None:
            raise HTTPException(404, "not found")
        if payment.user_id == staff.id:
            raise HTTPException(403, "notYourself")
        if payment.provider in ("play", "apple"):
            raise HTTPException(409, "storeRefundOnly")
        refund = core.reserve_refund(db, payment, body.amount_paise, body.reason)
        billing.audit(db, staff.id, "refund", payment.id, after={"refund": refund.id, "reason": body.reason},
                      amount=body.amount_paise)  # fmt: skip
        return {"refund_id": refund.id}

    refund_id = core.idempotent(db, staff.id, "refund", key, body.model_dump(), work)["refund_id"]
    refund = core.send_refund(db, refund_id)
    core.settle(db, limit=5)
    return _refund_view(db, refund)


def _refund_view(db, refund: Refund) -> dict:
    note = db.scalars(select(CreditNote).where(CreditNote.refund_id == refund.id)).first()
    return {"refund_id": refund.id, "status": refund.status, "credit_note": note.number if note else None}


@router.post("/admin/refunds/{refund_id}/retry")
def admin_refund_retry(refund_id: str, db: DB, staff: Refunder, key: Key = None):
    """For a refund left pending: asked again under the same provider key, or looked up."""

    def work() -> dict:
        refund = db.get(Refund, refund_id)
        if refund is None:
            raise HTTPException(404, "not found")
        if refund.user_id == staff.id:
            raise HTTPException(403, "notYourself")
        if refund.status != "pending":
            raise HTTPException(409, "refundNotPending")
        billing.audit(db, staff.id, "refund_retry", refund.payment_id, after={"refund": refund.id})
        return {"refund_id": refund.id}

    core.idempotent(db, staff.id, "refund_retry", key, {"refund_id": refund_id}, work)
    refund = core.retry_refund(db, refund_id)
    core.settle(db, limit=5)
    return _refund_view(db, refund)


@router.post("/admin/adjustments", status_code=201)
def admin_adjustment(db: DB, staff: Adjuster, body: AdjustmentIn, key: Key = None):
    def work() -> dict:
        ledger.lock_wallet(db, staff.id)  # one at a time per staff member, so the daily cap holds
        return {"txn_id": core.adjust(db, staff.id, body.user_id, body.amount_paise, body.reason)}

    return core.idempotent(db, staff.id, "adjustment", key, body.model_dump(), work)


@router.get("/admin/reconciliation")
def reconciliation(db: DB, staff: Annotated[User, require("finance", "money.view")]):
    billing.audit(db, staff.id, "money_read", "reconciliation")
    db.commit()
    return reconcile.report(db)


@router.get("/admin/billing", dependencies=[require("admin", "money.config")])
def billing_table(db: DB):
    config = billing.billing_config(db)
    return {"routes": config["routes"], "play_user_choice": config["play_user_choice"],
            "session_credit_gateway": config["session_credit_gateway"]}


@router.put("/admin/billing/routes")
def put_route(db: DB, staff: Owner, body: RouteIn):
    known = billing.billing_config(db)["routes"]
    key = f"route:{body.product_type}:{body.platform}"
    if body.product_type not in known:
        raise HTTPException(422, "paymentPathBlocked")
    if body.path == "default":
        billing.clear_setting(db, staff.id, key)
    elif not billing.allowed_path(body.platform, body.product_type, body.path):
        raise HTTPException(422, "paymentPathBlocked")
    else:
        billing.set_setting(db, staff.id, key, body.path)
    db.commit()
    return billing_table(db)


class ChoiceIn(BaseModel):
    play_user_choice: bool


@router.put("/admin/billing/user-choice")
def put_user_choice(db: DB, staff: Owner, body: ChoiceIn):
    billing.set_setting(db, staff.id, "flag:play_user_choice", body.play_user_choice)
    db.commit()
    return billing_table(db)


class SwitchIn(BaseModel):
    platform: Literal["android", "ios"]
    gateway: bool


@router.put("/admin/billing/session-credit")
def put_session_credit(db: DB, staff: Owner, body: SwitchIn):
    """Off at once if a store asks (docs/STORE_BILLING.md)."""
    billing.set_setting(db, staff.id, f"flag:session_credit_gateway_{body.platform}", body.gateway)
    db.commit()
    return billing_table(db)


@router.put("/admin/billing/prices")
def put_price(db: DB, staff: Owner, body: PriceIn):
    items = billing.catalogue(db) if body.kind == "report" else billing.plans(db)
    if body.id not in items:
        raise HTTPException(404, "not found")
    billing.set_setting(db, staff.id, f"{body.kind}_price:{body.id}", body.price_paise)
    if body.kind == "plan" and body.gateway_plan_id is not None:
        billing.set_setting(db, staff.id, f"plan_gateway:{body.id}", body.gateway_plan_id)
    db.commit()
    return {"kind": body.kind, "id": body.id, "price_paise": body.price_paise}
