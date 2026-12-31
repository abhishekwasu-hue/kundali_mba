"""Money tables (docs/DATA_MODEL.md). No foreign key to users: rows stay, under a random key, after deletion."""

from datetime import datetime

from sqlalchemy import DDL, Boolean, DateTime, Float, Index, Integer, String, Text, UniqueConstraint, event, false
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db import PERSONAL, Base, now


def _id() -> Mapped[str]:
    return mapped_column(String(32), primary_key=True)


def _user() -> Mapped[str]:
    return mapped_column(String(32), index=True)


def _when() -> Mapped[datetime]:
    return mapped_column(DateTime, default=now, info=PERSONAL)


class Wallet(Base):
    __tablename__ = "wallets"
    user_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    cached_balance_paise: Mapped[int] = mapped_column(Integer, default=0, info=PERSONAL)  # derived from the ledger


class WalletAccount(Base):
    """`user:<id>` accounts hold a person's credit; the others are system accounts without a user."""

    __tablename__ = "wallet_accounts"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    user_id: Mapped[str | None] = mapped_column(String(32), index=True)
    kind: Mapped[str] = mapped_column(String(16), info=PERSONAL)


class LedgerEntry(Base):
    """Append-only. The entries of one txn_id sum to zero."""

    __tablename__ = "wallet_ledger"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    txn_id: Mapped[str] = mapped_column(String(32), index=True)
    account_id: Mapped[str] = mapped_column(String(48), index=True)
    amount_paise: Mapped[int] = mapped_column(Integer)
    kind: Mapped[str] = mapped_column(String(24))
    ref: Mapped[str] = mapped_column(String(64), default="")
    funding_path: Mapped[str] = mapped_column(String(16), default="")
    at: Mapped[datetime] = mapped_column(DateTime, default=now)


class CreditLot(Base):
    __tablename__ = "credit_lots"
    id: Mapped[str] = _id()
    user_id: Mapped[str] = _user()
    funding_path: Mapped[str] = mapped_column(String(16), info=PERSONAL)  # gateway_web|gateway_app|play|promo
    payment_id: Mapped[str | None] = mapped_column(String(32), index=True)
    initial_paise: Mapped[int] = mapped_column(Integer, info=PERSONAL)
    remaining_paise: Mapped[int] = mapped_column(Integer, info=PERSONAL)
    promo: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = _when()


class Quote(Base):
    __tablename__ = "quotes"
    id: Mapped[str] = _id()
    user_id: Mapped[str] = _user()
    product_type: Mapped[str] = mapped_column(String(24), info=PERSONAL)
    product_id: Mapped[str] = mapped_column(String(32), default="", info=PERSONAL)
    platform: Mapped[str] = mapped_column(String(8), info=PERSONAL)
    country: Mapped[str] = mapped_column(String(2), info=PERSONAL)
    path: Mapped[str] = mapped_column(String(16))
    user_choice: Mapped[bool] = mapped_column(Boolean, default=False)
    price_paise: Mapped[int] = mapped_column(Integer, info=PERSONAL)
    discount_paise: Mapped[int] = mapped_column(Integer, default=0, info=PERSONAL)
    coupon: Mapped[str] = mapped_column(String(32), default="", info=PERSONAL)
    taxable_paise: Mapped[int] = mapped_column(Integer)
    tax_rate_bps: Mapped[int] = mapped_column(Integer)
    tax_inclusive: Mapped[bool] = mapped_column(Boolean)
    tax_paise: Mapped[int] = mapped_column(Integer)
    total_paise: Mapped[int] = mapped_column(Integer, info=PERSONAL)
    currency: Mapped[str] = mapped_column(String(3), default="INR")
    refund_terms: Mapped[str] = mapped_column(String(32))
    used: Mapped[bool] = mapped_column(Boolean, default=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime)
    created_at: Mapped[datetime] = _when()


class Coupon(Base):
    """Made by an admin; no coupon exists until then. What it takes off never changes after it is made."""

    __tablename__ = "coupons"
    code: Mapped[str] = mapped_column(String(32), primary_key=True)
    percent_off: Mapped[int] = mapped_column(Integer, default=0)  # exactly one of the two is set
    paise_off: Mapped[int] = mapped_column(Integer, default=0)
    products: Mapped[str] = mapped_column(String(64))  # comma separated: report, subscription
    gateway_offer_id: Mapped[str] = mapped_column(String(64), default="")  # needed for a subscription
    starts_at: Mapped[datetime | None] = mapped_column(DateTime)
    ends_at: Mapped[datetime | None] = mapped_column(DateTime)  # no use from this moment on
    total_uses: Mapped[int | None] = mapped_column(Integer)  # null: no limit
    uses_per_user: Mapped[int | None] = mapped_column(Integer)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_by: Mapped[str] = mapped_column(String(32))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)


class Payment(Base):
    __tablename__ = "payments"
    __table_args__ = (
        UniqueConstraint("provider", "provider_ref"),
        UniqueConstraint("provider", "provider_payment_id"),  # one store transaction grants once
    )
    id: Mapped[str] = _id()
    user_id: Mapped[str] = _user()
    quote_id: Mapped[str] = mapped_column(String(32), index=True)
    provider: Mapped[str] = mapped_column(String(16))  # razorpay|play|apple|wallet
    provider_ref: Mapped[str | None] = mapped_column(String(128))  # gateway order or subscription id
    provider_payment_id: Mapped[str | None] = mapped_column(String(128))  # gateway payment or store transaction
    product_type: Mapped[str] = mapped_column(String(24), info=PERSONAL)
    product_id: Mapped[str] = mapped_column(String(32), default="", info=PERSONAL)
    target_id: Mapped[str] = mapped_column(String(32), default="", index=True)  # report order or subscription
    amount_paise: Mapped[int] = mapped_column(Integer, info=PERSONAL)
    currency: Mapped[str] = mapped_column(String(3), default="INR")
    status: Mapped[str] = mapped_column(String(20), default="created", info=PERSONAL)
    platform: Mapped[str] = mapped_column(String(8), info=PERSONAL)  # as the client said
    path: Mapped[str] = mapped_column(String(16), info=PERSONAL)
    # money that arrived but bought nothing (a second or wrong-amount charge): kept so that it can be refunded
    ungranted: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")
    period_end: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)  # subscription charge: paid up to
    # store purchases: what must have been bought, as set when the order was made
    store_product_id: Mapped[str] = mapped_column(String(128), default="", server_default="", info=PERSONAL)
    store_base_plan: Mapped[str] = mapped_column(String(64), default="", server_default="", info=PERSONAL)
    # it cannot be delivered: never consumed or acknowledged, and the money goes back
    withheld: Mapped[bool] = mapped_column(Boolean, default=False, server_default=false())
    created_at: Mapped[datetime] = _when()


class PaymentEvent(Base):
    """Every status change of a payment or a refund. Append-only."""

    __tablename__ = "payment_events"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    payment_id: Mapped[str] = mapped_column(String(32), index=True)
    refund_id: Mapped[str | None] = mapped_column(String(32))
    from_status: Mapped[str] = mapped_column(String(20))
    to_status: Mapped[str] = mapped_column(String(20))
    at: Mapped[datetime] = mapped_column(DateTime, default=now)


class Refund(Base):
    __tablename__ = "refunds"
    __table_args__ = (UniqueConstraint("provider_refund_id"),)
    id: Mapped[str] = _id()
    user_id: Mapped[str] = _user()
    payment_id: Mapped[str] = mapped_column(String(32), index=True)
    amount_paise: Mapped[int] = mapped_column(Integer, info=PERSONAL)
    status: Mapped[str] = mapped_column(String(12), default="pending", info=PERSONAL)  # pending|done|failed
    provider_refund_id: Mapped[str | None] = mapped_column(String(128))
    ledger_txn_id: Mapped[str] = mapped_column(String(32), default="")
    lot_id: Mapped[str | None] = mapped_column(String(32))
    auto: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")  # the worker sends it
    rejections: Mapped[int] = mapped_column(Integer, default=0, server_default="0")  # an owed one stays pending
    next_attempt_at: Mapped[datetime | None] = mapped_column(DateTime)
    claimed_until: Mapped[datetime | None] = mapped_column(DateTime)  # a call to the provider is running
    answer_unknown: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")  # asked, no answer yet
    reason_enc: Mapped[str | None] = mapped_column(Text)  # staff note, not part of the user's export
    created_at: Mapped[datetime] = _when()


class WebhookEvent(Base):
    """Events as received, without the payer's details (encrypted). Append-only except for `processed_at`, and the
    body may be blanked after the retention period; the row stays, so a repeat is still recognised."""

    __tablename__ = "webhook_events"
    __table_args__ = (UniqueConstraint("provider", "event_id"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    provider: Mapped[str] = mapped_column(String(16))
    event_id: Mapped[str] = mapped_column(String(128))
    raw_enc: Mapped[str] = mapped_column(Text)
    received_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    processed_at: Mapped[datetime | None] = mapped_column(DateTime)


class InvoiceCounter(Base):
    __tablename__ = "invoice_counters"
    fy: Mapped[str] = mapped_column(String(12), primary_key=True)  # series and financial year
    last_number: Mapped[int] = mapped_column(Integer, default=0)


class Invoice(Base):
    """Append-only; deletion of an account may only replace user_id and clear the buyer."""

    __tablename__ = "invoices"
    id: Mapped[str] = _id()
    user_id: Mapped[str] = _user()
    payment_id: Mapped[str] = mapped_column(String(32), unique=True)
    number: Mapped[str] = mapped_column(String(16), unique=True, info=PERSONAL)
    taxable_paise: Mapped[int] = mapped_column(Integer, info=PERSONAL)
    rate_bps: Mapped[int] = mapped_column(Integer, info=PERSONAL)
    inclusive: Mapped[bool] = mapped_column(Boolean)
    tax_paise: Mapped[int] = mapped_column(Integer, info=PERSONAL)
    total_paise: Mapped[int] = mapped_column(Integer, info=PERSONAL)
    description_key: Mapped[str] = mapped_column(String(48), info=PERSONAL)
    sac: Mapped[str] = mapped_column(String(16), default="")
    gstin: Mapped[str] = mapped_column(String(20), default="")
    seller_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)
    buyer_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)
    issued_at: Mapped[datetime] = _when()


class CreditNote(Base):
    __tablename__ = "credit_notes"
    id: Mapped[str] = _id()
    user_id: Mapped[str] = _user()
    invoice_id: Mapped[str] = mapped_column(String(32), index=True)
    refund_id: Mapped[str] = mapped_column(String(32), unique=True)
    number: Mapped[str] = mapped_column(String(16), unique=True, info=PERSONAL)
    taxable_paise: Mapped[int] = mapped_column(Integer, info=PERSONAL)
    tax_paise: Mapped[int] = mapped_column(Integer, info=PERSONAL)
    total_paise: Mapped[int] = mapped_column(Integer, info=PERSONAL)
    issued_at: Mapped[datetime] = _when()


class ReportOrder(Base):
    __tablename__ = "report_orders"
    id: Mapped[str] = _id()
    user_id: Mapped[str] = _user()
    report_id: Mapped[str] = mapped_column(String(32), info=PERSONAL)
    profile_id: Mapped[str | None] = mapped_column(String(32), index=True)
    property_id: Mapped[str | None] = mapped_column(String(32), index=True)  # a Vastu report's property
    lang: Mapped[str] = mapped_column(String(2), info=PERSONAL)
    status: Mapped[str] = mapped_column(String(20), default="awaiting_payment", info=PERSONAL)
    data_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)  # what the report is made from
    document_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)  # the composed report
    attempts: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    locked_until: Mapped[datetime | None] = mapped_column(DateTime)
    # the check of a premium report by Claude (backend/app/ai_review): its state, start, result and cost
    review_state: Mapped[str] = mapped_column(String(8), default="", server_default="")
    review_at: Mapped[datetime | None] = mapped_column(DateTime)
    review_enc: Mapped[str | None] = mapped_column(Text)
    review_cost_inr: Mapped[float] = mapped_column(Float, default=0.0, server_default="0")
    created_at: Mapped[datetime] = _when()


class Subscription(Base):
    __tablename__ = "subscriptions"
    id: Mapped[str] = _id()
    user_id: Mapped[str] = _user()
    plan_id: Mapped[str] = mapped_column(String(32), info=PERSONAL)
    path: Mapped[str] = mapped_column(String(16), info=PERSONAL)
    provider_ref: Mapped[str | None] = mapped_column(String(128), index=True)
    status: Mapped[str] = mapped_column(String(12), default="pending", info=PERSONAL)
    cancel_at_period_end: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0", info=PERSONAL)
    period_end: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)
    # the gateway may still charge: true until the gateway has accepted a cancellation, whatever `status` says
    mandate_live: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")
    mandate_cancel: Mapped[str] = mapped_column(String(12), default="", server_default="")  # now|cycle_end, wanted
    mandate_retry_at: Mapped[datetime | None] = mapped_column(DateTime)
    plan_amount_paise: Mapped[int] = mapped_column(Integer, default=0, server_default="0")  # without any coupon
    refunded_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = _when()


class Entitlement(Base):
    __tablename__ = "entitlements"
    __table_args__ = (UniqueConstraint("subscription_id", "key"),)
    id: Mapped[str] = _id()
    user_id: Mapped[str] = _user()
    key: Mapped[str] = mapped_column(String(32), info=PERSONAL)
    subscription_id: Mapped[str] = mapped_column(String(32))
    expires_at: Mapped[datetime] = mapped_column(DateTime, info=PERSONAL)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)


class IdempotencyKey(Base):
    __tablename__ = "idempotency_keys"
    user_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    scope: Mapped[str] = mapped_column(String(32), primary_key=True)
    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    body_hash: Mapped[str] = mapped_column(String(64))
    response_enc: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, index=True)


class MoneySetting(Base):
    """Owner's overrides of config/billing.yaml and config/reports.yaml (prices, routes)."""

    __tablename__ = "settings"
    key: Mapped[str] = mapped_column(String(80), primary_key=True)
    value: Mapped[str] = mapped_column(Text)
    updated_by: Mapped[str] = mapped_column(String(32))
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now)


class AuditLog(Base):
    __tablename__ = "audit_log"
    __table_args__ = (Index("ix_audit_log_actor_at", "actor_id", "at"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    actor_id: Mapped[str] = mapped_column(String(32))
    action: Mapped[str] = mapped_column(String(32))
    target: Mapped[str] = mapped_column(String(80), default="")
    before: Mapped[str] = mapped_column(Text, default="")
    after: Mapped[str] = mapped_column(Text, default="")
    amount_paise: Mapped[int] = mapped_column(Integer, default=0)
    at: Mapped[datetime] = mapped_column(DateTime, default=now)


class ReconciliationRun(Base):
    __tablename__ = "reconciliation_runs"
    id: Mapped[str] = _id()
    at: Mapped[datetime] = mapped_column(DateTime, default=now, index=True)
    checked: Mapped[int] = mapped_column(Integer, default=0)
    alerts: Mapped[int] = mapped_column(Integer, default=0)


class ReconciliationAlert(Base):
    __tablename__ = "reconciliation_alerts"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[str | None] = mapped_column(String(32), index=True)
    code: Mapped[str] = mapped_column(String(32))
    ref: Mapped[str] = mapped_column(String(128), default="")
    at: Mapped[datetime] = mapped_column(DateTime, default=now)


# -- append-only tables are protected by the database itself -------------------------------------------------

# table -> columns that may be emptied, and nothing else (data retention)
BLANKABLE = {"webhook_events": ("raw_enc",)}
# table -> columns that may still change
APPEND_ONLY = {
    "wallet_ledger": (), "payment_events": (), "audit_log": (), "webhook_events": ("processed_at",),
    "invoices": ("user_id", "buyer_enc"), "credit_notes": ("user_id",),
}  # fmt: skip


def guard_statements(dialect: str, table: str) -> list[str]:
    allowed = APPEND_ONLY[table]
    blankable = BLANKABLE.get(table, ())
    fixed = [c.name for c in Base.metadata.tables[table].columns if c.name not in (*allowed, *blankable)]
    if dialect == "postgresql":
        changed = " OR ".join([f'OLD."{c}" IS DISTINCT FROM NEW."{c}"' for c in fixed] + [
            f"""(OLD."{c}" IS DISTINCT FROM NEW."{c}" AND NEW."{c}" IS DISTINCT FROM '')""" for c in blankable])
        return [
            "CREATE OR REPLACE FUNCTION append_only() RETURNS trigger AS "
            "$$ BEGIN RAISE EXCEPTION 'append-only table'; END $$ LANGUAGE plpgsql",
            f"CREATE TRIGGER {table}_no_delete BEFORE DELETE ON {table} FOR EACH ROW EXECUTE FUNCTION append_only()",
            f"CREATE TRIGGER {table}_no_update BEFORE UPDATE ON {table} FOR EACH ROW WHEN ({changed}) "
            "EXECUTE FUNCTION append_only()",
        ]
    changed = " OR ".join([f'OLD."{c}" IS NOT NEW."{c}"' for c in fixed] + [
        f"""(OLD."{c}" IS NOT NEW."{c}" AND NEW."{c}" IS NOT '')""" for c in blankable])
    fail = "BEGIN SELECT RAISE(ABORT, 'append-only table'); END"
    return [
        f"CREATE TRIGGER {table}_no_delete BEFORE DELETE ON {table} {fail}",
        f"CREATE TRIGGER {table}_no_update BEFORE UPDATE ON {table} WHEN {changed} {fail}",
    ]


def _install(table, connection, **_kw):
    for statement in guard_statements(connection.dialect.name, table.name):
        connection.execute(DDL(statement))


for _name in APPEND_ONLY:
    event.listen(Base.metadata.tables[_name], "after_create", _install)
