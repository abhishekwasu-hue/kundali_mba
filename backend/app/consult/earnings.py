"""Settlement, commission, disputes and payouts. Money moves only as ledger entries; refunds and reversals are new
entries, never edits. Locks: session -> astrologer -> earning -> wallet."""

import logging
from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from backend.app.consult.config import consult
from backend.app.consult.models import (
    OPEN_STATES,
    Astrologer,
    ConsultSession,
    Dispute,
    Earning,
    Payout,
    PayoutItem,
)
from backend.app.db import User, now
from backend.app.money import billing as money_billing
from backend.app.money import ledger
from backend.app.money.gateway import NotConfigured, Rejected, get_gateway
from backend.app.money.models import CreditLot, LedgerEntry, PaymentEvent
from backend.app.notify import notify
from backend.app.security import encrypt, new_id

log = logging.getLogger(__name__)


def _post(db: Session, entries: list[tuple[str, int]], kind: str, ref: str, txn_id: str = "") -> str:
    """A transaction between system accounts; zero lines are left out."""
    lines = [(ledger.system_account(db, account), amount) for account, amount in entries if amount]
    return ledger.post(db, lines, kind, ref=ref, txn_id=txn_id) if lines else ""


def credit_lot(db: Session, user_id: str, lot_id: str, amount: int, source: str, kind: str, txn_id: str) -> None:
    """Put credit back into the lot it was taken from, so that it keeps its spending rules."""
    lot = db.get(CreditLot, lot_id, populate_existing=True)
    lot.remaining_paise += amount
    ledger.move_user(db, user_id, amount, source, kind, ref=lot.id, txn_id=txn_id, funding_path=lot.funding_path)


def commission_bps(db: Session, astrologer: Astrologer) -> int:
    """The astrologer's own rate, else the first of their categories that has one, else the default."""
    if astrologer.commission_bps is not None:
        return astrologer.commission_bps
    cfg = consult(db)
    by_skill = cfg["commission_by_skill_bps"]
    return next((by_skill[k] for k in astrologer.skills.split(",") if k in by_skill), cfg["commission_bps"])


def settle(db: Session, s: ConsultSession) -> None:
    """Held money of an ended session becomes the platform's commission and the astrologer's earning."""
    if not s.cost_paise:
        return
    astrologer = db.get(Astrologer, s.astrologer_id)
    commission = (s.cost_paise * commission_bps(db, astrologer) + 5000) // 10000
    net = s.cost_paise - commission
    _post(db, [("session_hold", -s.cost_paise), ("astro_payable", net), ("revenue", commission)],
          "session_settle", s.id)  # fmt: skip
    window = timedelta(days=consult(db)["dispute_window_days"])
    db.add(Earning(id=new_id(), session_id=s.id, user_id=astrologer.user_id, astrologer_id=astrologer.id,
                   gross_paise=s.cost_paise, commission_paise=commission, net_paise=net,
                   available_at=s.ended_at + window, created_at=s.ended_at))  # fmt: skip
    db.flush()


# -- disputes -------------------------------------------------------------------------------------------------


def open_dispute(db: Session, s: ConsultSession, reason: str, at: datetime) -> Dispute:
    """Once per paid session, within the window. `s` is locked; repeating it returns the same dispute."""
    found = db.scalar(select(Dispute).where(Dispute.session_id == s.id))
    if found:
        return found
    window = timedelta(days=consult(db)["dispute_window_days"])
    if s.state != "ended" or not s.cost_paise or at - s.ended_at > window:
        raise HTTPException(409, "disputeNotAllowed")
    row = Dispute(id=new_id(), session_id=s.id, user_id=s.user_id, astrologer_id=s.astrologer_id,
                  reason_enc=encrypt(reason), status="open", created_at=at)  # fmt: skip
    db.add(row)
    s.state = "disputed"
    db.flush()
    return row


def _taken_by_lot(db: Session, s: ConsultSession) -> list[tuple[str, int]]:
    """What the session finally took from each lot, last used lot first."""
    query = select(LedgerEntry).where(LedgerEntry.txn_id == s.id, LedgerEntry.account_id != "session_hold")
    taken: dict[str, int] = {}
    for entry in db.scalars(query.order_by(LedgerEntry.id)):
        taken[entry.ref] = taken.get(entry.ref, 0) - entry.amount_paise
    return [(lot, amount) for lot, amount in reversed(taken.items()) if amount > 0]


def resolve_dispute(db: Session, s: ConsultSession, dispute: Dispute, refund: int, actor_id: str, at: datetime) -> None:
    """Full, part or no refund to the wallet; the astrologer's share of it is reversed. `s` is locked."""
    if dispute.status != "open":
        raise HTTPException(409, "disputeResolved")
    if not 0 <= refund <= s.cost_paise:
        raise HTTPException(409, "refundTooLarge")
    if actor_id in (s.user_id, db.get(Astrologer, s.astrologer_id).user_id):
        raise HTTPException(403, "notYourself")
    if refund:
        earning = db.scalars(select(Earning).where(Earning.session_id == s.id).with_for_update()
                             .execution_options(populate_existing=True)).one()  # fmt: skip
        share = (refund * earning.net_paise + earning.gross_paise // 2) // earning.gross_paise
        _post(db, [("astro_payable", -share), ("revenue", share - refund), ("session_hold", refund)],
              "session_refund", s.id, dispute.id)  # fmt: skip
        ledger.lock_wallet(db, s.user_id)
        left = refund
        for lot_id, amount in _taken_by_lot(db, s):
            if part := min(left, amount):
                credit_lot(db, s.user_id, lot_id, part, "session_hold", "session_refund", dispute.id)
                left -= part
        earning.reversed_paise += share
        s.refunded_paise = refund
    dispute.status, dispute.refund_paise, dispute.resolved_at = "refunded" if refund else "rejected", refund, at
    s.state = "resolved"
    money_billing.audit(db, actor_id, "dispute", dispute.id, after={"session": s.id}, amount=refund)
    if db.get(User, s.user_id):
        notify(db, s.user_id, "consultations", "disputeResolved", {"session_id": s.id})
    db.flush()


# -- payouts --------------------------------------------------------------------------------------------------


def outstanding(e: Earning) -> int:
    return e.net_paise - e.reversed_paise - e.paid_paise


def _set_status(db: Session, payout: Payout, status: str) -> None:
    db.add(PaymentEvent(payment_id=payout.id, from_status=payout.status, to_status=status))
    payout.status = status
    db.flush()


def create_payouts(db: Session, at: datetime) -> list[Payout]:
    """One pending payout per approved, verified astrologer with enough money past the dispute window."""
    cfg = consult(db)["payout"]
    made = []
    query = select(Astrologer.id).where(Astrologer.status == "approved", Astrologer.kyc_status == "verified")
    for astrologer_id in db.scalars(query.order_by(Astrologer.id)).all():
        astrologer = db.get(Astrologer, astrologer_id, with_for_update=True, populate_existing=True)
        disputed = select(ConsultSession.id).where(ConsultSession.state == "disputed")
        owed = select(Earning).where(
            Earning.astrologer_id == astrologer.id, Earning.session_id.not_in(disputed),
            Earning.net_paise - Earning.reversed_paise != Earning.paid_paise,
            or_(Earning.available_at <= at, Earning.net_paise - Earning.reversed_paise < Earning.paid_paise))
        rows = db.scalars(owed.with_for_update().execution_options(populate_existing=True)).all()
        total = sum(outstanding(e) for e in rows)
        if total <= 0 or total < cfg["min_paise"]:
            continue
        payout = Payout(id=new_id(), user_id=astrologer.user_id, astrologer_id=astrologer.id, amount_paise=total,
                        tds_paise=total * cfg["tds_bps"] // 10000, tcs_paise=total * cfg["tcs_bps"] // 10000,
                        status="pending", created_at=at)  # fmt: skip
        db.add(payout)
        for earning in rows:
            db.add(PayoutItem(payout_id=payout.id, earning_id=earning.id, amount_paise=outstanding(earning)))
            earning.paid_paise += outstanding(earning)
        db.flush()
        made.append(payout)
    return made


def _locked_payout(db: Session, payout_id: str) -> Payout:
    row = db.get(Payout, payout_id, with_for_update=True, populate_existing=True)
    if row is None:
        raise HTTPException(404, "not found")
    return row


def _give_back(db: Session, payout: Payout) -> None:
    """The earnings of a payout that did not happen are owed again."""
    for item in db.scalars(select(PayoutItem).where(PayoutItem.payout_id == payout.id)):
        earning = db.get(Earning, item.earning_id, with_for_update=True, populate_existing=True)
        earning.paid_paise -= item.amount_paise


def _lines(payout: Payout, sign: int) -> list[tuple[str, int]]:
    withheld = payout.tds_paise + payout.tcs_paise
    return [("astro_payable", -sign * payout.amount_paise), ("gateway", sign * (payout.amount_paise - withheld)),
            ("tax_withheld", sign * withheld)]  # fmt: skip


def release_payout(db: Session, payout_id: str) -> Payout:
    """Send a payout through the gateway and commit. The payout id is the provider's idempotency key, so asking
    again after a lost answer never pays twice."""
    payout = _locked_payout(db, payout_id)
    if payout.status == "paid":
        return payout
    if payout.status not in ("pending", "processing"):
        raise HTTPException(409, "payoutNotPending")
    astrologer = db.get(Astrologer, payout.astrologer_id, populate_existing=True)
    if astrologer.status != "approved" or astrologer.kyc_status != "verified":
        raise HTTPException(409, "payoutNotReady")
    try:
        gateway = get_gateway()
    except NotConfigured as error:
        raise HTTPException(503, "paymentsUnavailable") from error
    if payout.status == "pending":
        _set_status(db, payout, "processing")
    net = payout.amount_paise - payout.tds_paise - payout.tcs_paise
    account = astrologer.linked_account_id
    db.commit()
    try:
        reference = gateway.transfer(account, net, payout_id)
    except Rejected:
        payout = _locked_payout(db, payout_id)
        if payout.status == "processing":
            _give_back(db, payout)
            _set_status(db, payout, "failed")
        db.commit()
        return payout
    except Exception as error:  # the answer is unknown: it stays processing, and reconciliation reports it
        log.warning("payout not confirmed: %s", type(error).__name__)
        return _locked_payout(db, payout_id)
    payout = _locked_payout(db, payout_id)
    if payout.status == "processing":
        payout.provider_ref = reference
        payout.ledger_txn_id = _post(db, _lines(payout, 1), "payout", payout.id)
        _set_status(db, payout, "paid")
        notify(db, payout.user_id, "consultations", "payoutPaid", {"payout_id": payout.id})
    db.commit()
    return payout


def reverse_payout(db: Session, payout_id: str) -> Payout:
    """Take a sent payout back, and commit. A pending one is only cancelled."""
    payout = _locked_payout(db, payout_id)
    if payout.status == "reversed":
        return payout
    if payout.status not in ("pending", "paid"):
        raise HTTPException(409, "payoutNotPending")
    if payout.status == "paid":
        try:
            get_gateway().reverse_transfer(payout.provider_ref, payout.id)
        except Exception as error:
            db.rollback()
            log.warning("payout not reversed: %s", type(error).__name__)
            raise HTTPException(503, "paymentsUnavailable") from error
        _post(db, _lines(payout, -1), "payout_reversal", payout.id)
    _give_back(db, payout)
    _set_status(db, payout, "reversed")
    db.commit()
    return payout


def scheduled(db: Session, at: datetime) -> None:
    """Called by the worker: create payouts on schedule, and send them when the owner chose automatic release."""
    cfg = consult(db)["payout"]
    last = db.scalar(select(func.max(Payout.created_at)))
    if not last or at - last >= timedelta(days=cfg["every_days"]):
        create_payouts(db, at)
        db.commit()
    if cfg["auto_release"]:
        for payout_id in db.scalars(select(Payout.id).where(Payout.status.in_(("pending", "processing")))).all():
            try:
                release_payout(db, payout_id)
            except HTTPException as error:
                db.rollback()
                log.warning("a payout was not sent: %s", error.detail)


# -- reconciliation -------------------------------------------------------------------------------------------


def problems(db: Session, current: datetime | None = None):
    """Sessions, earnings and payouts against the ledger."""
    current = current or now()
    total = func.sum(LedgerEntry.amount_paise)
    held: dict[str, int] = {}
    for column, extra in ((LedgerEntry.txn_id, LedgerEntry.kind.in_(("hold", "release"))),
                          (LedgerEntry.ref, LedgerEntry.kind == "session_settle")):  # fmt: skip
        query = select(column, total).where(LedgerEntry.account_id == "session_hold", extra).group_by(column)
        for session_id, amount in db.execute(query):
            held[session_id] = held.get(session_id, 0) + amount
    for s in db.scalars(select(ConsultSession).execution_options(populate_existing=True)).all():
        if held.pop(s.id, 0) != (s.hold_paise if s.state in OPEN_STATES else 0):
            yield "sessionHoldMismatch", s.id
        if s.cost_paise and s.state not in OPEN_STATES:
            gross = db.scalar(select(Earning.gross_paise).where(Earning.session_id == s.id))
            if gross != s.cost_paise:
                yield "sessionEarningMismatch", s.id
    for session_id, amount in held.items():
        if amount:
            yield "sessionHoldMismatch", session_id
    owed = db.scalar(select(func.coalesce(total, 0)).where(LedgerEntry.account_id == "astro_payable"))
    unpaid = db.scalar(select(func.coalesce(func.sum(Earning.net_paise - Earning.reversed_paise), 0)))
    sent = db.scalar(select(func.coalesce(func.sum(Payout.amount_paise), 0)).where(Payout.status == "paid"))
    if owed != unpaid - sent:
        yield "earningsMismatch", ""
    stuck = select(Payout.id).where(Payout.status == "processing", Payout.created_at < current - timedelta(days=1))
    for payout_id in db.scalars(stuck):
        yield "payoutStuck", payout_id
