"""What puja partners earn, and finance's manual payouts to them (docs/modules/money_core.md). Money moves only as
ledger entries. Locks: payment -> order -> earning; payouts: partner or payout -> earning."""

from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.booking.models import ServiceBooking
from backend.app.config import get_settings
from backend.app.consult.config import consult
from backend.app.consult.models import Payout
from backend.app.db import now
from backend.app.money import core, ledger
from backend.app.money.models import LedgerEntry, Payment, PaymentEvent, Quote, Refund
from backend.app.security import new_id
from backend.app.store.models import PartnerEarning, PartnerPayout, PartnerPayoutItem, PujaPartner, StoreOrder


def _post(db: Session, entries: list[tuple[str, int]], kind: str, ref: str) -> None:
    lines = [(ledger.system_account(db, account), amount) for account, amount in entries if amount]
    if lines:
        ledger.post(db, lines, kind, ref=ref)


def commission_bps(partner: PujaPartner) -> int | None:
    return partner.commission_bps if partner.commission_bps is not None else get_settings().puja_commission_bps


def outstanding(e: PartnerEarning) -> int:
    return e.net_paise - e.reversed_paise - e.paid_paise


# -- earnings -------------------------------------------------------------------------------------------------


def accrue(db: Session, payment: Payment | None, row: StoreOrder) -> PartnerEarning | None:
    """The partner's share of a performed puja, once. Nothing while there is no partner or no commission: the
    next payout run tries again. The caller has locked the payment and the order."""
    if row.kind != "puja" or row.status != "done" or payment is None or payment.status not in core.PAID:
        return None
    partner = db.get(PujaPartner, row.partner_id) if row.partner_id else None
    rate = commission_bps(partner) if partner else None
    if rate is None or db.scalar(select(PartnerEarning.id).where(PartnerEarning.order_id == row.id)):
        return None
    gross = db.get(Quote, payment.quote_id).taxable_paise
    commission = (gross * rate + 5000) // 10000
    earning = PartnerEarning(
        id=new_id(), order_id=row.id, partner_id=partner.id, gross_paise=gross, commission_paise=commission,
        net_paise=gross - commission, reversed_paise=0, paid_paise=0,
        available_at=now() + timedelta(days=consult(db)["dispute_window_days"]))  # fmt: skip
    db.add(earning)
    _post(db, [("partner_payable", earning.net_paise), ("revenue", -earning.net_paise)], "partner_earning", row.id)
    db.flush()
    sync(db, payment)  # part of it may have been refunded before the puja was performed
    return earning


def sync(db: Session, payment: Payment) -> None:
    """The partner's share of the refunds made is taken back, or given again when a refund turns out not to have
    happened. Safe to run any number of times. The caller has locked the payment."""
    if db.scalar(select(StoreOrder.kind).where(StoreOrder.id == payment.target_id)) == "booking":
        from backend.app.booking import service  # it uses this module

        service.sync(db, payment, payment.target_id)
        return
    earning = db.scalars(select(PartnerEarning).where(PartnerEarning.order_id == payment.target_id)
                         .with_for_update().execution_options(populate_existing=True)).first()  # fmt: skip
    if earning is None:
        return
    refunded = min(core.refunded_done(db, payment.id), payment.amount_paise)
    target = (earning.net_paise * refunded + payment.amount_paise // 2) // payment.amount_paise
    delta = target - earning.reversed_paise
    _post(db, [("partner_payable", -delta), ("revenue", delta)], "partner_reversal", earning.order_id)
    earning.reversed_paise = target
    db.flush()


def accrue_due(db: Session) -> None:
    """Performed pujas that waited for a commission."""
    missing = select(StoreOrder.id, StoreOrder.partner_id).outerjoin(
        PartnerEarning, PartnerEarning.order_id == StoreOrder.id
    ).where(StoreOrder.status == "done", StoreOrder.partner_id != "", PartnerEarning.id.is_(None))  # fmt: skip
    from backend.app.store import orders

    for order_id, _ in db.execute(missing.order_by(StoreOrder.id)).all():
        accrue(db, *orders.lock(db, order_id))


def refund_pending(db: Session, order_id: str) -> bool:
    query = select(Refund.id).join(Payment, Payment.id == Refund.payment_id).where(
        Payment.target_id == order_id, Payment.ungranted.is_(False), Refund.status == "pending")  # fmt: skip
    return db.scalar(query.limit(1)) is not None


def changed(db: Session, payout: PartnerPayout, lock: bool = False) -> bool:
    """Whether a refund, made or under way, touched what a pending payout covers since it was created. With
    `lock`, the payments are locked first and then the earnings, so that none can start meanwhile."""
    query = select(PartnerPayoutItem.amount_paise, PartnerEarning.id, PartnerEarning.order_id).join(
        PartnerEarning, PartnerEarning.id == PartnerPayoutItem.earning_id
    ).where(PartnerPayoutItem.payout_id == payout.id).order_by(PartnerEarning.order_id)  # fmt: skip
    items = db.execute(query).all()
    if lock:
        for _, _, order_id in items:
            core.locked_payment(db, Payment.target_id == order_id, Payment.ungranted.is_(False))
    found = False
    for amount, earning_id, order_id in items:
        earning = db.get(PartnerEarning, earning_id, with_for_update=lock, populate_existing=True)
        found |= outstanding(earning) < 0 or (amount > 0 and refund_pending(db, order_id))
    return found


# -- payouts --------------------------------------------------------------------------------------------------


def _set_status(db: Session, payout: PartnerPayout, status: str) -> None:
    db.add(PaymentEvent(payment_id=payout.id, from_status=payout.status, to_status=status))
    payout.status = status
    db.flush()


def _tds(db: Session, partner_id: str, total: int, cfg: dict, at: datetime) -> int:
    """A partner who registered themselves is taxed as the individual they are (threshold with a PAN, higher rate
    without); a partner staff added keeps the flat rate."""
    owner = db.get(PujaPartner, partner_id).service_partner_id
    if not owner:
        return total * cfg["tds_bps"] // 10000
    from backend.app.consult import earnings  # it uses this module

    return earnings.tds_for(db, owner, True, total, cfg, at)


def create_payouts(db: Session, at: datetime) -> list[PartnerPayout]:
    """One pending payout per partner with bank details and enough money past the window. TDS and TCS are the
    rates of the astrologer payout settings. The caller commits."""
    accrue_due(db)
    cfg = consult(db)["payout"]
    made = []
    disputed = set(db.scalars(select(ServiceBooking.order_id).where(ServiceBooking.status == "disputed")))
    for partner_id in db.scalars(select(PujaPartner.id).where(PujaPartner.bank_enc != "").order_by(PujaPartner.id)):
        db.get(PujaPartner, partner_id, with_for_update=True, populate_existing=True)
        query = select(PartnerEarning).where(
            PartnerEarning.partner_id == partner_id,
            PartnerEarning.net_paise - PartnerEarning.reversed_paise != PartnerEarning.paid_paise)  # fmt: skip
        rows = [e for e in db.scalars(query.with_for_update().execution_options(populate_existing=True))
                if outstanding(e) < 0 or (e.available_at <= at and e.order_id not in disputed
                                          and not refund_pending(db, e.order_id))]  # fmt: skip
        total = sum(outstanding(e) for e in rows)
        if total <= 0 or total < cfg["min_paise"]:
            continue
        payout = PartnerPayout(id=new_id(), partner_id=partner_id, amount_paise=total,
                               tds_paise=_tds(db, partner_id, total, cfg, at),
                               tcs_paise=total * cfg["tcs_bps"] // 10000, status="pending")  # fmt: skip
        db.add(payout)
        for earning in rows:
            db.add(PartnerPayoutItem(payout_id=payout.id, earning_id=earning.id, amount_paise=outstanding(earning)))
            earning.paid_paise += outstanding(earning)
        db.flush()
        made.append(payout)
    return made


def _locked(db: Session, payout_id: str) -> PartnerPayout:
    row = db.get(PartnerPayout, payout_id, with_for_update=True, populate_existing=True)
    if row is None:
        raise HTTPException(404, "not found")
    return row


def _lines(payout: PartnerPayout, sign: int) -> list[tuple[str, int]]:
    withheld = payout.tds_paise + payout.tcs_paise
    return [("partner_payable", -sign * payout.amount_paise), ("bank", sign * (payout.amount_paise - withheld)),
            ("tax_withheld", sign * withheld)]  # fmt: skip


def normalised(reference: str) -> str:
    """Banks' references are compared without spaces, punctuation or case."""
    return "".join(c for c in reference.upper() if c.isalnum())


def claim_reference(db: Session, reference: str, partner: bool) -> None:
    """One bank transfer pays one payout, of either kind: each table's unique index sees only its own, so the other
    one is looked in here. `partner` says which kind is being paid. The lock holds until commit, so that two
    releases of the same reference are decided one after the other."""
    if db.get_bind().dialect.name == "postgresql":  # SQLite has one writer at a time
        db.execute(select(func.pg_advisory_xact_lock(func.hashtext("bank-reference:" + reference))))
    if partner:
        other = select(Payout.id).where(Payout.method == "bank", Payout.provider_ref == reference)
    else:
        other = select(PartnerPayout.id).where(PartnerPayout.status == "paid", PartnerPayout.reference == reference)
    if db.scalar(other.limit(1)):
        raise HTTPException(409, "duplicateReference")


def release(db: Session, payout_id: str, reference: str) -> tuple[PartnerPayout, str]:
    """Finance has made the bank transfer: book it under the bank's reference. Returns the payout and the status it
    had; repeating changes nothing."""
    payout = _locked(db, payout_id)
    was, reference = payout.status, normalised(reference)
    if len(reference) < 4:
        raise HTTPException(422, "badReference")
    if was == "paid" and payout.reference == reference:
        return payout, was
    if was != "pending":
        raise HTTPException(409, "payoutNotPending")
    if changed(db, payout, lock=True):
        raise HTTPException(409, "payoutChanged")  # cancel it and run payouts again
    claim_reference(db, reference, partner=True)
    payout.reference = reference
    try:
        _set_status(db, payout, "paid")
    except IntegrityError as error:
        raise HTTPException(409, "duplicateReference") from error
    _post(db, _lines(payout, 1), "partner_payout", payout.id)
    return payout, was


def reverse(db: Session, payout_id: str, return_reference: str = "") -> tuple[PartnerPayout, str]:
    """Cancel a pending payout, or book back a transfer that returned (under the bank's reference of the return);
    the earnings are owed again. Returns the payout and the status it had."""
    payout = _locked(db, payout_id)
    was = payout.status
    if was == "reversed":
        return payout, was
    if was == "paid":
        back = normalised(return_reference)
        if len(back) < 4:
            raise HTTPException(422, "returnReferenceNeeded")
        payout.return_reference = back
        _post(db, _lines(payout, -1), "partner_payout_reversal", payout.id)
    for item in db.scalars(select(PartnerPayoutItem).where(PartnerPayoutItem.payout_id == payout.id)):
        earning = db.get(PartnerEarning, item.earning_id, with_for_update=True, populate_existing=True)
        earning.paid_paise -= item.amount_paise
    _set_status(db, payout, "reversed")
    return payout, was


def problems(db: Session):
    """The ledger against the earnings and the payouts made."""
    owed = db.scalar(select(func.coalesce(func.sum(LedgerEntry.amount_paise), 0))
                     .where(LedgerEntry.account_id == "partner_payable"))  # fmt: skip
    earned = db.scalar(select(func.coalesce(func.sum(PartnerEarning.net_paise - PartnerEarning.reversed_paise), 0)))
    sent = db.scalar(select(func.coalesce(func.sum(PartnerPayout.amount_paise), 0))
                     .where(PartnerPayout.status == "paid"))  # fmt: skip
    if owed != earned - sent:
        yield "partnerEarningsMismatch", ""
