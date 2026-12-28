"""Double-entry wallet ledger in integer paise. A balance changes only while its wallet row is locked."""

from sqlalchemy import func, or_, select
from sqlalchemy.dialects import postgresql, sqlite
from sqlalchemy.orm import Session

from backend.app.money.models import CreditLot, LedgerEntry, Refund, Wallet, WalletAccount
from backend.app.security import new_id

SYSTEM = (
    "gateway", "play", "storekit", "revenue", "promo", "refund_clearing", "suspense",
    "session_hold", "astro_payable", "tax_withheld", "astro_held", "partner_payable", "bank",
)  # fmt: skip
REALTIME = {"realtime_session"}  # one-to-one, with a human
# an AI-answered chat is a digital item: never paid with session credit (PROMPT 17 E3)
DIGITAL = {"report", "subscription", "async_consultation", "live_session", "ai_session"}


PLATFORMS = ("web", "android", "ios")
CHARGEBACK = "dispute:"  # a refund row with this provider id is the gateway's dispute: the money is taken or at stake


class LedgerError(ValueError):
    pass


def insert_if_missing(db: Session, model, **values) -> None:
    dialect = postgresql if db.get_bind().dialect.name == "postgresql" else sqlite
    db.execute(dialect.insert(model).values(**values).on_conflict_do_nothing())


def system_account(db: Session, kind: str) -> str:
    if kind not in SYSTEM:
        raise LedgerError("unknown system account")
    insert_if_missing(db, WalletAccount, id=kind, kind=kind)
    return kind


def lock_wallet(db: Session, user_id: str) -> Wallet:
    """The wallet row, locked until the transaction ends. Everything that moves a person's credit starts here."""
    insert_if_missing(db, Wallet, user_id=user_id, cached_balance_paise=0)
    query = select(Wallet).where(Wallet.user_id == user_id).with_for_update().execution_options(populate_existing=True)
    return db.scalars(query).one()


def user_account(db: Session, user_id: str) -> str:
    """Only called under the wallet lock, so one person gets one account. The id does not name the person."""
    query = select(WalletAccount.id).where(WalletAccount.user_id == user_id, WalletAccount.kind == "user")
    found = db.scalar(query)
    if found is None:
        found = new_id()
        db.add(WalletAccount(id=found, user_id=user_id, kind="user"))
        db.flush()
    return found


def post(db: Session, entries: list[tuple[str, int]], kind: str, ref: str = "", txn_id: str = "",
         funding_path: str = "") -> str:  # fmt: skip
    """Append one transaction. Its amounts are integers that sum to zero."""
    if not entries or sum(amount for _, amount in entries) != 0:
        raise LedgerError("a transaction must sum to zero")
    if any(type(amount) is not int or amount == 0 for _, amount in entries):
        raise LedgerError("amounts are non-zero integer paise")
    txn_id = txn_id or new_id()
    for account, amount in entries:
        db.add(LedgerEntry(txn_id=txn_id, account_id=account, amount_paise=amount, kind=kind, ref=ref,
                           funding_path=funding_path))  # fmt: skip
    db.flush()
    return txn_id


def move_user(db: Session, user_id: str, amount: int, other: str, kind: str, **extra) -> str:
    """Credit (amount > 0) or debit a wallet against a system account. The caller holds no other wallet."""
    wallet = lock_wallet(db, user_id)
    if wallet.cached_balance_paise + amount < 0:
        raise LedgerError("walletBalanceLow")
    txn = post(db, [(user_account(db, user_id), amount), (system_account(db, other), -amount)], kind, **extra)
    wallet.cached_balance_paise += amount
    db.flush()
    return txn


def add_lot(db: Session, user_id: str, amount: int, funding_path: str, payment_id: str | None = None) -> CreditLot:
    lot = CreditLot(id=new_id(), user_id=user_id, funding_path=funding_path, payment_id=payment_id,
                    initial_paise=amount, remaining_paise=amount, promo=funding_path == "promo")  # fmt: skip
    db.add(lot)
    db.flush()
    return lot


def may_buy(funding_path: str, product_type: str, platform: str) -> bool:
    """docs/modules/money_core.md, credit lots. Anything not listed is refused."""
    if product_type in REALTIME:
        return True
    if product_type not in DIGITAL:
        return False
    if funding_path == "gateway_web":
        return platform == "web"
    return funding_path == "play" and platform in ("android", "web")


def usable(lots: list[CreditLot]) -> dict[str, dict[str, int]]:
    """{product_type: {platform: paise}} of the credit that may pay for it (may_buy), for the client to show."""
    return {
        product: {platform: sum(x.remaining_paise for x in lots if may_buy(x.funding_path, product, platform))
                  for platform in PLATFORMS}
        for product in sorted(REALTIME | DIGITAL)
    }  # fmt: skip


def credit_buys(funding_path: str) -> str:
    """Which sentence says what new credit of this kind pays for: "play", "web" or "realtime" (only)."""
    if may_buy(funding_path, "report", "android"):
        return "play"
    return "web" if may_buy(funding_path, "report", "web") else "realtime"


def open_lots(db: Session, user_id: str) -> list[CreditLot]:
    """Lots with credit left, in spend order: promo first, then oldest."""
    query = (
        select(CreditLot)
        .where(CreditLot.user_id == user_id, CreditLot.remaining_paise > 0)
        .order_by(CreditLot.promo.desc(), CreditLot.created_at, CreditLot.id)
        .execution_options(populate_existing=True)
    )
    return list(db.scalars(query))


def spend(db: Session, user_id: str, amount: int, product_type: str, platform: str, txn_id: str,
          other: str = "revenue", kind: str = "spend", promo_only: bool = False) -> None:  # fmt: skip
    """Take `amount` from the lots that may pay for this. One ledger transaction per lot, `ref` = lot."""
    if amount <= 0:
        raise LedgerError("amounts are non-zero integer paise")
    lock_wallet(db, user_id)
    usable = [lot for lot in open_lots(db, user_id)
              if may_buy(lot.funding_path, product_type, platform) and (lot.promo or not promo_only)]  # fmt: skip
    if sum(lot.remaining_paise for lot in usable) < amount:
        raise LedgerError("walletBalanceLow")
    for lot in usable:
        if part := min(amount, lot.remaining_paise):
            lot.remaining_paise -= part
            move_user(db, user_id, -part, other, kind, ref=lot.id, txn_id=txn_id, funding_path=lot.funding_path)
            amount -= part


def owed_back(db: Session, lot: CreditLot) -> int:
    """Money of this lot's payment that the provider has returned (or holds for a dispute) while the credit was held
    or spent, less what has since been taken back. Negative: more was taken than is now owed."""
    if lot.payment_id is None:
        return 0
    refunds = db.scalars(select(Refund).where(Refund.payment_id == lot.payment_id, or_(
        Refund.status == "done",
        (Refund.status == "pending") & Refund.provider_refund_id.startswith(CHARGEBACK)))).all()  # fmt: skip
    shortfall = 0
    for refund in refunds:
        held = db.scalar(select(func.coalesce(func.sum(LedgerEntry.amount_paise), 0)).where(
            LedgerEntry.txn_id == refund.ledger_txn_id, LedgerEntry.account_id == "refund_clearing"))  # fmt: skip
        shortfall += refund.amount_paise - held
    taken = db.scalar(select(func.coalesce(func.sum(LedgerEntry.amount_paise), 0)).where(
        LedgerEntry.account_id == "suspense", LedgerEntry.kind == "clawback", LedgerEntry.ref == lot.id))  # fmt: skip
    return shortfall - taken


def claw_back(db: Session, user_id: str, lot: CreditLot) -> None:
    """Call after credit returns to a lot: what the provider already returned never becomes spendable again."""
    lock_wallet(db, user_id)
    db.flush()
    part = min(owed_back(db, lot), lot.remaining_paise)
    if part:
        lot.remaining_paise -= part
        move_user(db, user_id, -part, "suspense", "clawback", ref=lot.id, funding_path=lot.funding_path)


def returned_of(db: Session, txn_id: str) -> int:
    """How much of what is held under `txn_id` is money the provider has already returned."""
    lots: dict[str, int] = {}
    for entry in db.scalars(select(LedgerEntry).where(
            LedgerEntry.txn_id == txn_id, LedgerEntry.kind.in_(("hold", "release")),
            LedgerEntry.account_id != "session_hold")):  # fmt: skip
        lots[entry.ref] = lots.get(entry.ref, 0) - entry.amount_paise
    total = 0
    for lot_id, amount in lots.items():
        lot = db.get(CreditLot, lot_id, populate_existing=True)
        total += max(0, min(amount, owed_back(db, lot)))
    return total
