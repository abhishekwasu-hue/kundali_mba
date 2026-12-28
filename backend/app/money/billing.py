"""BillingRouter, the price lists, tax and quotes (docs/modules/billing_router.md)."""

import json
from datetime import timedelta
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

import yaml
from fastapi import HTTPException
from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from backend.app.config import get_settings
from backend.app.db import now
from backend.app.flags import enabled
from backend.app.money.models import AuditLog, Coupon, Entitlement, MoneySetting, Payment, Quote, Subscription
from backend.app.security import new_id
from backend.app.store.models import LiveSession, StoreOrder
from engine.complete.config import load as complete_config

CONFIG = Path(__file__).resolve().parents[3] / "config"
PLATFORMS = ("web", "android", "ios")
PATHS = ("gateway", "play", "storekit", "blocked")
PHYSICAL = {"physical_good", "physical_service"}
IOS_DIGITAL = {"report", "subscription", "live_session", "async_consultation"}
REFUND_TERMS = {"report": "refundTermsDigital", "subscription": "refundTermsSubscription",
                "wallet_recharge": "refundTermsWallet", "session_credit": "refundTermsWallet",
                "physical_good": "refundTermsGoods", "physical_service": "refundTermsPuja",
                "live_session": "refundTermsLive"}  # fmt: skip


class PaymentPath(NamedTuple):
    path: str
    user_choice: bool = False


@lru_cache(maxsize=8)
def _load(path: str) -> dict:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}


def _overrides(db: Session, prefix: str) -> dict[str, object]:
    rows = db.scalars(select(MoneySetting).where(MoneySetting.key.startswith(prefix)))
    return {row.key.removeprefix(prefix): json.loads(row.value) for row in rows}


def billing_config(db: Session) -> dict:
    """config/billing.yaml with the admin's overrides on top."""
    base = _load(get_settings().billing_file or str(CONFIG / "billing.yaml"))
    routes = {product: dict(row) for product, row in base.get("routes", {}).items()}
    for key, value in _overrides(db, "route:").items():
        product, platform = key.split(":")
        routes.setdefault(product, {})[platform] = value
    flags = _overrides(db, "flag:")
    choice = flags.get("play_user_choice", base.get("play_user_choice", False))
    # the owner's switch (docs/STORE_BILLING.md): one-to-one human sessions are paid at the gateway on the apps
    switch = {p: flags.get(f"session_credit_gateway_{p}", base.get("session_credit_gateway", {}).get(p, False))
              is True for p in ("android", "ios")}  # fmt: skip
    for platform, on in switch.items():
        if on and "session_credit" in routes:
            routes["session_credit"][platform] = "gateway"
    return {**base, "routes": routes, "play_user_choice": choice is True, "session_credit_gateway": switch}


def _priced(db: Session, items: dict, prefix: str) -> dict[str, dict]:
    prices = _overrides(db, prefix)
    return {key: {**item, "price_paise": prices.get(key, item.get("price_paise"))} for key, item in items.items()}


def catalogue(db: Session) -> dict[str, dict]:
    items = _load(get_settings().reports_file or str(CONFIG / "reports.yaml")).get("reports", {})
    # the complete patrika keeps its price, store ids and subscriber discount in config/report_complete.yaml
    items = {k: {**v, **complete_config()["product"]} if v.get("format") == "complete" else v for k, v in items.items()}
    return _priced(db, items, "report_price:")


def subscriber_discount(db: Session, user_id: str, item: dict, price: int) -> int:
    """Paise off a report for a subscriber, by the tier of a plan now running (`discount_percent` of the item)."""
    percent = item.get("discount_percent") or {}
    if not any(percent.values()):
        return 0
    query = select(Subscription.plan_id).join(Entitlement, Entitlement.subscription_id == Subscription.id).where(
        Subscription.user_id == user_id, Entitlement.revoked_at.is_(None), Entitlement.expires_at > now())  # fmt: skip
    listed = plans(db)
    best = max((percent.get((listed.get(x) or {}).get("tier"), 0) for x in db.scalars(query)), default=0)
    return max(0, min(price * best // 100, price - 100))  # a payment is at least one rupee


def plans(db: Session) -> dict[str, dict]:
    refs = _overrides(db, "plan_gateway:")
    items = _priced(db, billing_config(db).get("plans", {}), "plan_price:")
    return {k: {**v, "gateway_plan_id": refs.get(k, v.get("gateway_plan_id", ""))} for k, v in items.items()}


def allowed_path(platform: str, product_type: str, path: str) -> bool:
    """What no configuration can change: physical never through a store, iOS digital never through the gateway."""
    if product_type in PHYSICAL and path in ("play", "storekit"):
        return False
    if platform == "ios" and product_type in IOS_DIGITAL and path == "gateway":
        return False
    if path == "play":
        return platform == "android"
    return path != "storekit" or platform == "ios"


def route(platform: str, country: str, product_type: str, settings: dict) -> PaymentPath:
    """How a purchase is paid. `platform` is what the client says; unknown combinations are blocked."""
    routes = settings.get("routes", {})
    path = routes.get(product_type, {}).get(platform)
    row = product_type
    if path == "wallet_recharge" and product_type == "realtime_session":
        row = "wallet_recharge"
        path = routes.get(row, {}).get(platform)
    if platform not in PLATFORMS or path not in PATHS or not allowed_path(platform, row, path):
        return PaymentPath("blocked")
    choice = path == "play" and country == "IN" and settings.get("play_user_choice") is True
    return PaymentPath(path, choice)


def tax_of(amount: int, rate_bps: int, inclusive: bool) -> tuple[int, int, int]:
    """(taxable, tax, total) in paise, rounded half up."""
    if inclusive:
        taxable = (amount * 10000 + (10000 + rate_bps) // 2) // (10000 + rate_bps)
        return taxable, amount - taxable, amount
    tax = (amount * rate_bps + 5000) // 10000
    return amount, tax, amount + tax


def product(db: Session, product_type: str, product_id: str, amount: int | None) -> tuple[int, dict]:
    """The server's price of a product, and its catalogue entry. The client never sets a price."""
    if product_type in ("wallet_recharge", "session_credit"):
        wallet = billing_config(db).get("wallet", {})
        if amount is None or not wallet.get("min_recharge_paise", 1) <= amount <= wallet.get("max_recharge_paise", 0):
            raise HTTPException(422, "badAmount")
        name = "sessionCredit" if product_type == "session_credit" else "walletRecharge"
        return amount, {"name_key": name, **wallet.get("store_products", {}).get(str(amount), {})}
    if product_type in PHYSICAL or product_type == "live_session":
        return _ordered(db, product_type, product_id)
    items = catalogue(db) if product_type == "report" else plans(db) if product_type == "subscription" else {}
    item = items.get(product_id)
    if item is None:
        raise HTTPException(404, "not found")
    if not item.get("price_paise"):
        raise HTTPException(409, "priceUnavailable")
    return item["price_paise"], item


def _ordered(db: Session, product_type: str, order_id: str) -> tuple[int, dict]:
    """A store order, puja booking or live ticket: the price the server put on the order when it took the stock."""
    order = db.get(StoreOrder, order_id)
    if order is None or order.status != "awaiting_payment":
        raise HTTPException(404, "not found")
    live = db.get(LiveSession, order.ref_id) if product_type == "live_session" else None
    item = {"play_product_id": live.play_product_id, "apple_product_id": live.apple_product_id} if live else {}
    return order.total_paise, item


def tax_setup(product_type: str, s) -> tuple[int, str, bool]:
    """(rate in basis points, HSN or SAC code, whether a tax invoice can be issued in production)."""
    seller = all(v.strip() for v in (s.seller_name, s.seller_address, s.seller_gstin))
    if product_type in PHYSICAL:  # the store's own settings must be filled, whatever the rate
        code = s.store_hsn_code if product_type == "physical_good" else s.puja_sac_code
        ready = seller and s.store_tax_rate_bps is not None and bool(code.strip())
        return s.store_tax_rate_bps or 0, code, ready
    return s.tax_rate_bps, s.sac_code, s.tax_rate_bps <= 0 or (seller and bool(s.sac_code.strip()))


def coupon_rule(db: Session, code: str, lock: bool = False) -> Coupon | None:
    """With `lock` the coupon's row is held until commit: uses are then counted by one buyer at a time."""
    query = select(Coupon).where(Coupon.code == code)
    if lock:
        query = query.with_for_update().execution_options(populate_existing=True)
    return db.scalars(query).first()


def coupon_uses(db: Session, user_id: str | None, code: str, but_quote: str = "", held: bool = True) -> int:
    """Quotes that used the code (of one person, or of everyone): paid ones and, with `held`, those whose payment can
    still arrive (waiting or failed, quote still open). Renewals share a quote, so they are one use."""
    counted = Payment.status.in_(("paid", "partially_refunded", "refunded"))
    if held:
        counted = or_(counted, and_(Payment.status.in_(("created", "failed")), Quote.expires_at > now()))
    query = (
        select(func.count(func.distinct(Quote.id))).select_from(Payment).join(Quote, Quote.id == Payment.quote_id)
        .where(Quote.coupon == code, Quote.id != but_quote, Payment.ungranted.is_(False), counted)
    )  # fmt: skip
    return db.scalar(query if user_id is None else query.where(Payment.user_id == user_id))


def coupon_used_up(db: Session, rule: Coupon, user_id: str, but_quote: str = "", held: bool = True) -> bool:
    return any(
        limit is not None and coupon_uses(db, who, rule.code, but_quote, held) >= limit
        for who, limit in ((user_id, rule.uses_per_user), (None, rule.total_uses))
    )


def check_coupon_uses(db: Session, user_id: str, code: str, lock: bool = False) -> None:
    """The coupon is still on, and has a use left: one counts once it is paid, and is held while an order's quote is
    still open. With `lock` (when the order is written; never across a call to a provider) a limited coupon's row is
    held until commit."""
    rule = coupon_rule(db, code)
    limited = rule is not None and (rule.total_uses, rule.uses_per_user) != (None, None)
    if lock and limited:
        rule = coupon_rule(db, code, lock=True)
    if not enabled(db, "coupons") or rule is None or not rule.active or (limited and coupon_used_up(db, rule, user_id)):
        raise HTTPException(422, "badCoupon")


def _discount(db: Session, user_id: str, code: str, product_type: str, path: str, price: int) -> int:
    rule = coupon_rule(db, code)
    at = now()
    if (
        not enabled(db, "coupons")
        or rule is None
        or not rule.active
        or product_type not in rule.products.split(",")
        or (rule.starts_at and at < rule.starts_at)
        or (rule.ends_at and at >= rule.ends_at)
        # a subscription is charged by the gateway from its plan: a discount exists there only as a gateway offer
        or (product_type == "subscription" and not rule.gateway_offer_id)
    ):
        raise HTTPException(422, "badCoupon")
    if path in ("play", "storekit"):  # a store sells at its own price
        raise HTTPException(422, "couponNotHere")
    check_coupon_uses(db, user_id, code)
    off = rule.paise_off or price * rule.percent_off // 100
    return max(0, min(off, price - 100))  # a payment is at least one rupee


def make_quote(db: Session, user_id: str, product_type: str, product_id: str = "", *, platform: str,
               country: str = "IN", coupon: str = "", amount: int | None = None,
               alternative_billing: bool = False) -> Quote:  # fmt: skip
    s = get_settings()
    rate, _, ready = tax_setup(product_type, s)
    if s.production and not ready:
        raise HTTPException(503, "paymentsUnavailable")  # a tax invoice could not be issued
    price, item = product(db, product_type, product_id, amount)
    chosen = route(platform, country, product_type, billing_config(db))
    path = "gateway" if chosen.user_choice and alternative_billing else chosen.path
    coupon = coupon.strip().upper()
    discount = _discount(db, user_id, coupon, product_type, path, price) if coupon else 0
    if product_type == "report" and path not in ("play", "storekit"):  # a store sells at its own price
        own = subscriber_discount(db, user_id, item, price)
        if own > discount:  # one discount: the larger; the coupon is then not used up
            discount, coupon = own, ""
    # a wallet is credited with exactly what was asked for, so its tax is always inside the amount
    inclusive = s.tax_inclusive or product_type in ("wallet_recharge", "session_credit")
    taxable, tax, total = tax_of(price - discount, rate, inclusive)
    quote = Quote(
        id=new_id(), user_id=user_id, product_type=product_type, product_id=product_id, platform=platform,
        country=country, path=path, user_choice=chosen.user_choice, price_paise=price, discount_paise=discount,
        coupon=coupon, taxable_paise=taxable, tax_rate_bps=rate, tax_inclusive=inclusive,
        tax_paise=tax, total_paise=total, currency="INR", refund_terms=REFUND_TERMS[product_type],
        expires_at=now() + timedelta(minutes=s.quote_minutes),
    )  # fmt: skip
    db.add(quote)
    db.flush()
    return quote


def booking_quote(db: Session, user_id: str, order_id: str, *, platform: str, country: str, total: int,
                  taxable: int, tax: int) -> Quote:  # fmt: skip
    """The quote of a service booking: GST is on the platform fee only (`taxable`, `tax`); the rest of the total is
    passed on to the partner and carries none."""
    s = get_settings()
    rate, _, ready = tax_setup("physical_service", s)
    if s.production and tax and not ready:
        raise HTTPException(503, "paymentsUnavailable")
    chosen = route(platform, country, "physical_service", billing_config(db))
    quote = Quote(
        id=new_id(), user_id=user_id, product_type="physical_service", product_id=order_id, platform=platform,
        country=country, path=chosen.path, user_choice=False, price_paise=total - tax, discount_paise=0, coupon="",
        taxable_paise=taxable, tax_rate_bps=rate, tax_inclusive=False, tax_paise=tax, total_paise=total,
        currency="INR", refund_terms=REFUND_TERMS["physical_service"], used=True,
        expires_at=now() + timedelta(minutes=s.quote_minutes),
    )  # fmt: skip
    db.add(quote)
    db.flush()
    return quote


def quote_view(q: Quote) -> dict:
    return {
        "id": q.id, "product": q.product_type, "product_id": q.product_id, "path": q.path,
        "user_choice": q.user_choice, "price_paise": q.price_paise, "discount_paise": q.discount_paise,
        "coupon": q.coupon or None, "tax_rate_bps": q.tax_rate_bps, "tax_inclusive": q.tax_inclusive,
        "tax_paise": q.tax_paise, "total_paise": q.total_paise, "currency": q.currency,
        "refund_terms": q.refund_terms, "expires_at": q.expires_at.isoformat() + "Z",
    }  # fmt: skip


def take_quote(db: Session, user_id: str, quote_id: str, product_type: str, product_id: str) -> Quote:
    """A quote pays for one thing once; its row is locked while that is decided."""
    query = select(Quote).where(Quote.id == quote_id).with_for_update().execution_options(populate_existing=True)
    quote = db.scalars(query).first()
    if (
        quote is None
        or quote.user_id != user_id
        or (quote.product_type, quote.product_id) != (product_type, product_id)
    ):
        raise HTTPException(404, "not found")
    if quote.used or quote.expires_at < now():
        raise HTTPException(409, "quoteExpired")
    quote.used = True
    return quote


def audit(db: Session, actor_id: str, action: str, target: str, before="", after="", amount: int = 0) -> None:
    db.add(AuditLog(actor_id=actor_id, action=action, target=target, before=json.dumps(before),
                    after=json.dumps(after), amount_paise=amount))  # fmt: skip


def set_setting(db: Session, actor_id: str, key: str, value) -> None:
    row = db.get(MoneySetting, key)
    before = json.loads(row.value) if row else None
    if row is None:
        row = MoneySetting(key=key)
        db.add(row)
    row.value, row.updated_by, row.updated_at = json.dumps(value), actor_id, now()
    audit(db, actor_id, "setting", key, before, value)


def clear_setting(db: Session, actor_id: str, key: str) -> None:
    """Back to what the configuration file says."""
    if row := db.get(MoneySetting, key):
        audit(db, actor_id, "setting", key, json.loads(row.value), None)
        db.delete(row)
        db.flush()
