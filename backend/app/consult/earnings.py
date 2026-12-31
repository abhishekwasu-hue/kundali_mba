"""Settlement, commission, disputes and payouts. Money moves only as ledger entries; refunds and reversals are new
entries, never edits. Locks: session -> astrologer -> earning -> wallet."""

import logging
from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import and_, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.booking.models import ServiceBooking
from backend.app.config import get_settings
from backend.app.consult.config import consult
from backend.app.consult.models import (
    OPEN_STATES,
    Appointment,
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
from backend.app.money.models import CreditLot, LedgerEntry, PaymentEvent, ReconciliationAlert
from backend.app.notify import notify
from backend.app.partners.models import ServicePartner
from backend.app.security import decrypt, encrypt, new_id
from backend.app.store.payouts import claim_reference, normalised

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
    ledger.claw_back(db, user_id, lot)


def commission_bps(db: Session, astrologer: Astrologer) -> int:
    """The astrologer's own rate, else the first of their categories that has one, else the default."""
    if astrologer.commission_bps is not None:
        return astrologer.commission_bps
    cfg = consult(db)
    by_skill = cfg["commission_by_skill_bps"]
    return next((by_skill[k] for k in astrologer.skills.split(",") if k in by_skill), cfg["commission_bps"])


def settle(db: Session, s: ConsultSession) -> None:
    """Held money of an ended session becomes the platform's commission and the astrologer's earning."""
    if s.cost_paise:
        earn(db, db.get(Astrologer, s.astrologer_id), s.id, s.cost_paise, s.ended_at,
             0 if not s.intro else 10000)


def earn(db: Session, astrologer: Astrologer, ref: str, gross: int, at: datetime, all_bps: int = 0) -> None:
    """`gross` held under `ref` (a session, or an appointment with a fee) is split and recorded."""
    # `all_bps`: an intro session, where the astrologer earns nothing
    commission = (gross * (all_bps or commission_bps(db, astrologer)) + 5000) // 10000
    net = gross - commission
    _post(db, [("session_hold", -gross), ("astro_payable", net), ("revenue", commission)], "session_settle", ref)
    window = timedelta(days=consult(db)["dispute_window_days"])
    db.add(Earning(id=new_id(), session_id=ref, user_id=astrologer.user_id, astrologer_id=astrologer.id,
                   gross_paise=gross, commission_paise=commission, net_paise=net, available_at=at + window,
                   created_at=at))  # fmt: skip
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


def open_fee_dispute(db: Session, row: Appointment, reason: str, at: datetime) -> Dispute:
    """The same for a late-cancel or no-show fee; the dispute carries the appointment's id. `row` is locked."""
    found = db.scalar(select(Dispute).where(Dispute.session_id == row.id))
    if found:
        return found
    window = timedelta(days=consult(db)["dispute_window_days"])
    if not row.fee_paise or at - row.fee_at > window:
        raise HTTPException(409, "disputeNotAllowed")
    dispute = Dispute(id=new_id(), session_id=row.id, user_id=row.user_id, astrologer_id=row.astrologer_id,
                      reason_enc=encrypt(reason), status="open", created_at=at)  # fmt: skip
    db.add(dispute)
    db.flush()
    return dispute


def _taken_by_lot(db: Session, ref: str) -> list[tuple[str, int]]:
    """What the session or appointment finally took from each lot, last used lot first."""
    query = select(LedgerEntry).where(LedgerEntry.txn_id == ref, LedgerEntry.account_id != "session_hold")
    taken: dict[str, int] = {}
    for entry in db.scalars(query.order_by(LedgerEntry.id)):
        taken[entry.ref] = taken.get(entry.ref, 0) - entry.amount_paise
    return [(lot, amount) for lot, amount in reversed(taken.items()) if amount > 0]


def _refund(db: Session, ref: str, client_id: str, refund: int, dispute_id: str) -> None:
    """Part of what was earned under `ref` goes back to the client's lots; the astrologer's share is reversed."""
    earning = db.scalars(select(Earning).where(Earning.session_id == ref).with_for_update()
                         .execution_options(populate_existing=True)).one()  # fmt: skip
    share = (refund * earning.net_paise + earning.gross_paise // 2) // earning.gross_paise
    _post(db, [("astro_payable", -share), ("revenue", share - refund), ("session_hold", refund)],
          "session_refund", ref, dispute_id)  # fmt: skip
    ledger.lock_wallet(db, client_id)
    left = refund
    for lot_id, amount in _taken_by_lot(db, ref):
        if part := min(left, amount):
            credit_lot(db, client_id, lot_id, part, "session_hold", "session_refund", dispute_id)
            left -= part
    earning.reversed_paise += share


def _decide(db: Session, dispute: Dispute, refund: int, charged: int, actor_id: str, client_id: str,
            astrologer_id: str, at: datetime) -> None:  # fmt: skip
    if dispute.status != "open":
        raise HTTPException(409, "disputeResolved")
    if not 0 <= refund <= charged:
        raise HTTPException(409, "refundTooLarge")
    if actor_id in (client_id, db.get(Astrologer, astrologer_id).user_id):
        raise HTTPException(403, "notYourself")
    if refund:
        _refund(db, dispute.session_id, client_id, refund, dispute.id)
    dispute.status, dispute.refund_paise, dispute.resolved_at = "refunded" if refund else "rejected", refund, at
    money_billing.audit(db, actor_id, "dispute", dispute.id, after={"session": dispute.session_id}, amount=refund)


def resolve_dispute(db: Session, s: ConsultSession, dispute: Dispute, refund: int, actor_id: str, at: datetime) -> None:
    """Full, part or no refund to the wallet; the astrologer's share of it is reversed. `s` is locked."""
    _decide(db, dispute, refund, s.cost_paise, actor_id, s.user_id, s.astrologer_id, at)
    s.refunded_paise = refund
    s.state = "resolved"
    if db.get(User, s.user_id):
        notify(db, s.user_id, "consultations", "disputeResolved", {"session_id": s.id})
    db.flush()


def resolve_fee_dispute(db: Session, row: Appointment, dispute: Dispute, refund: int, actor_id: str,
                        at: datetime) -> None:  # fmt: skip
    """The same for an appointment fee. `row` is locked."""
    _decide(db, dispute, refund, row.fee_paise, actor_id, row.user_id, row.astrologer_id, at)
    row.refunded_paise = refund
    # an open dispute keeps the account from being deleted, so the person is there
    notify(db, row.user_id, "consultations", "disputeResolved", {"appointment_id": row.id})
    db.flush()


# -- payouts --------------------------------------------------------------------------------------------------


def outstanding(e: Earning) -> int:
    return e.net_paise - e.reversed_paise - e.paid_paise


def _set_status(db: Session, payout: Payout, status: str) -> None:
    db.add(PaymentEvent(payment_id=payout.id, from_status=payout.status, to_status=status))
    payout.status = status
    db.flush()


def financial_year_start(at: datetime) -> datetime:
    """1 April, 00:00 IST, of the Indian financial year `at` (UTC) falls in, as UTC."""
    ist = timedelta(minutes=330)
    local = at + ist
    return datetime(local.year - (local.month < 4), 4, 1) - ist


def _tds(db: Session, astrologer: Astrologer, method: str, total: int, cfg: dict, at: datetime) -> int:
    """TDS to withhold from an astrologer's payout of `total` (`astrologer` is locked). With Route the gateway holds
    the PAN."""
    return tds_for(db, astrologer.partner_id, method == "bank", total, cfg, at, astrologer.pan_enc)


def tds_for(db: Session, service_partner_id: str, by_bank: bool, total: int, cfg: dict, at: datetime,
            pan: str | None = None) -> int:  # fmt: skip
    """TDS of one person's payout. A bank payout without a PAN is taxed at the higher rate from the first rupee. With
    a PAN, nothing is withheld until the year's payouts (of both kinds) pass the threshold, then what was not withheld
    on the earlier ones is caught up."""
    rate = cfg["tds_bps"]
    pan = pan or db.scalar(select(ServicePartner.pan_enc).where(ServicePartner.id == service_partner_id))
    no_pan = by_bank and not pan
    if no_pan:
        rate = max(rate, cfg.get("tds_no_pan_bps", 0))
    threshold = cfg.get("tds_threshold_paise", 0)
    if not threshold or (no_pan and cfg.get("tds_no_pan_bps", 0)):
        return total * rate // 10000
    from backend.app.booking.service import payout_total  # it uses this module

    before, withheld = payout_total(db, service_partner_id, financial_year_start(at))
    if before + total <= threshold:
        return 0
    return max(0, (before + total) * rate // 10000 - withheld)


def _was_paid_by_bank(db: Session, astrologer: Astrologer) -> bool:
    """True also once account deletion has cleared the bank details."""
    query = select(Payout.id).where(Payout.astrologer_id == astrologer.id, Payout.method == "bank")
    return not astrologer.linked_account_id and db.scalar(query.limit(1)) is not None


def deleted(db: Session, payout_or_astrologer) -> bool:
    """The account is gone; its money rows stay under a random key."""
    return db.get(User, payout_or_astrologer.user_id) is None


def net_paise(payout: Payout) -> int:
    return payout.amount_paise - payout.tds_paise - payout.tcs_paise


def _make_payout(db: Session, astrologer: Astrologer, rows: list[Earning], status: str, at: datetime,
                 final: bool = False) -> Payout:  # fmt: skip
    cfg = consult(db)["payout"]
    total = sum(outstanding(e) for e in rows)
    held = status == "held"  # nothing is sent, so nothing is withheld yet
    method = "bank" if astrologer.bank_enc or _was_paid_by_bank(db, astrologer) else "route"
    tcs = 0 if held else total * cfg["tcs_bps"] // 10000
    tds = 0 if held else min(_tds(db, astrologer, method, total, cfg, at), total - tcs)
    payout = Payout(id=new_id(), user_id=astrologer.user_id, astrologer_id=astrologer.id, amount_paise=total,
                    tds_paise=tds, tcs_paise=tcs, method=method, status=status, final=final, created_at=at)  # fmt: skip
    db.add(payout)
    for earning in rows:
        amount = outstanding(earning)
        db.add(PayoutItem(payout_id=payout.id, earning_id=earning.id, amount_paise=amount))
        earning.paid_paise += amount
    db.flush()
    return payout


def _owed(db: Session, astrologer_id: str, *where) -> list[Earning]:
    query = select(Earning).where(Earning.astrologer_id == astrologer_id,
                                  Earning.net_paise - Earning.reversed_paise != Earning.paid_paise, *where)
    return list(db.scalars(query.with_for_update().execution_options(populate_existing=True)))


def create_payouts(db: Session, at: datetime) -> list[Payout]:
    """One pending payout per approved, verified astrologer with enough money past the dispute window."""
    cfg = consult(db)["payout"]
    made = []
    query = select(Astrologer.id).where(Astrologer.status == "approved", Astrologer.kyc_status == "verified")
    if not get_settings().bank_payouts_enabled:  # money owed to them waits for the switch
        query = query.where(Astrologer.bank_enc.is_(None))
    for astrologer_id in db.scalars(query.order_by(Astrologer.id)).all():
        astrologer = db.get(Astrologer, astrologer_id, with_for_update=True, populate_existing=True)
        if astrologer.kyc_status != "verified":  # the bank details changed just now
            continue
        disputed = select(Dispute.session_id).where(Dispute.status == "open")
        bookings = select(ServiceBooking.id).where(ServiceBooking.status == "disputed")  # in-person consultations
        rows = _owed(db, astrologer.id, Earning.session_id.not_in(disputed), Earning.session_id.not_in(bookings),
                     or_(Earning.available_at <= at, Earning.net_paise - Earning.reversed_paise < Earning.paid_paise))
        total = sum(outstanding(e) for e in rows)
        if total > 0 and total >= cfg["min_paise"]:
            made.append(_make_payout(db, astrologer, rows, "pending", at))
    return made


def settle_final(db: Session, astrologer: Astrologer, action: str, at: datetime) -> Payout:
    """Finance closes the account of a leaving astrologer (`astrologer` is locked): a payout of everything owed,
    whatever the minimum or status ("pay", once no dispute can be opened any more), or the same amount moved aside
    on the books ("hold")."""
    open_now = select(ConsultSession.state).where(ConsultSession.astrologer_id == astrologer.id,
                                                  ConsultSession.state.in_((*OPEN_STATES, "disputed")))  # fmt: skip
    if state := db.scalar(open_now.limit(1)):
        raise HTTPException(409, "disputeOpen" if state == "disputed" else "sessionOpen")
    open_dispute_ = select(Dispute.id).where(Dispute.astrologer_id == astrologer.id, Dispute.status == "open")
    if db.scalar(open_dispute_.limit(1)):
        raise HTTPException(409, "disputeOpen")
    rows = _owed(db, astrologer.id)
    if sum(outstanding(e) for e in rows) <= 0:
        raise HTTPException(409, "nothingToSettle")
    if action == "pay" and deleted(db, astrologer):
        raise HTTPException(409, "accountDeleted")
    if action == "pay" and astrologer.kyc_status != "verified":
        raise HTTPException(409, "payoutNotReady")
    if action == "pay" and astrologer.bank_enc and not get_settings().bank_payouts_enabled:
        raise HTTPException(409, "bankPayoutsOff")
    if action == "pay" and any(outstanding(e) > 0 and e.available_at > at for e in rows):
        raise HTTPException(409, "disputeWindowOpen")
    payout = _make_payout(db, astrologer, rows, "pending" if action == "pay" else "held", at, final=True)
    if action == "hold":
        payout.ledger_txn_id = _post(db, [("astro_payable", -payout.amount_paise),
                                          ("astro_held", payout.amount_paise)], "payout_hold", payout.id)  # fmt: skip
    return payout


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
    paid_from = "bank" if payout.method == "bank" else "gateway"
    return [("astro_payable", -sign * payout.amount_paise), (paid_from, sign * (payout.amount_paise - withheld)),
            ("tax_withheld", sign * withheld)]  # fmt: skip


def _take_again(db: Session, payout: Payout) -> None:
    for item in db.scalars(select(PayoutItem).where(PayoutItem.payout_id == payout.id)):
        earning = db.get(Earning, item.earning_id, with_for_update=True, populate_existing=True)
        earning.paid_paise += item.amount_paise


def _book_transfer(db: Session, payout: Payout, reference: str, status: str) -> None:
    """What the gateway says of a payout's transfer (`payout` is locked). Only "processed" is paid; "failed" and
    "reversed" owe the earnings again, also when it was booked as paid; anything else is still on its way."""
    if status == "processed":
        if payout.status in ("processing", "failed"):  # "failed": another attempt had given the earnings back
            if payout.status == "failed":
                _take_again(db, payout)
            payout.provider_ref = reference
            payout.ledger_txn_id = _post(db, _lines(payout, 1), "payout", payout.id)
            _set_status(db, payout, "paid")
            notify(db, payout.user_id, "consultations", "payoutPaid", {"payout_id": payout.id})
    elif status == "partially_reversed":  # an amount we cannot book by ourselves: finance decides
        seen = select(ReconciliationAlert.id).where(
            ReconciliationAlert.code == "payoutPartlyReversed", ReconciliationAlert.ref == payout.id)  # fmt: skip
        if db.scalar(seen.limit(1)) is None:
            db.add(ReconciliationAlert(code="payoutPartlyReversed", ref=payout.id))
        payout.provider_ref = reference
    elif status in ("failed", "reversed"):  # "reversed": the money came back from the astrologer's account
        if payout.status == "paid" and payout.provider_ref == reference:
            _post(db, _lines(payout, -1), "payout_reversal", payout.id)
        elif payout.status != "processing":
            return
        payout.provider_ref = reference
        _give_back(db, payout)
        _set_status(db, payout, "failed")
        db.add(ReconciliationAlert(code="payoutFailed", ref=payout.id))
    elif payout.status == "processing":
        payout.provider_ref = reference
    db.flush()


def transfer_event(db: Session, payout_id: str, transfer_id: str, status: str) -> bool:
    """A transfer webhook, found by the payout named in its note, else by its id. False: no payout of ours."""
    query = select(Payout.id).where(Payout.method == "route",
                                    or_(Payout.id == payout_id, Payout.provider_ref == transfer_id))  # fmt: skip
    found = db.scalar(query.limit(1))
    if found is None:
        return False
    _book_transfer(db, _locked_payout(db, found), transfer_id, status)
    return True


def _sent(db: Session, payout_id: str, reference: str, status: str) -> Payout:
    """The gateway has the transfer: book what it says of it, and commit."""
    payout = _locked_payout(db, payout_id)
    _book_transfer(db, payout, reference, status)
    db.commit()
    return payout


def release_payout(db: Session, payout_id: str) -> Payout:
    """Send a payout through the gateway and commit. A payout left `processing` is first looked up at the gateway
    by the note that names it, and its earnings are not given back unless that lookup finds no transfer."""
    payout = _locked_payout(db, payout_id)
    if payout.status == "paid":
        return payout
    if payout.method == "bank":  # finance exports it and marks it paid; no gateway is involved
        raise HTTPException(409, "bankPayout")
    if payout.status not in ("pending", "processing"):
        raise HTTPException(409, "payoutNotPending")
    astrologer = db.get(Astrologer, payout.astrologer_id, populate_existing=True)
    if astrologer.kyc_status != "verified" or (astrologer.status != "approved" and not payout.final):
        raise HTTPException(409, "payoutNotReady")
    if payout.status == "pending" and not net_paise(payout):  # all of it is tax: nothing to send
        _set_status(db, payout, "processing")
        _book_tax_only(db, payout)
        db.commit()
        return payout
    if get_settings().payment_gateway == "razorpay" and not get_settings().razorpay_payouts_live:
        raise HTTPException(503, "paymentsUnavailable")  # not verified against the gateway's test mode yet
    try:
        gateway = get_gateway()
    except NotConfigured as error:
        raise HTTPException(503, "paymentsUnavailable") from error
    retry = payout.status == "processing"
    if retry and (known := payout.provider_ref):  # the gateway has it: only ask what became of it
        db.commit()
        try:
            status = gateway.transfer_status(known)
        except Exception as error:
            log.warning("payout not confirmed: %s", type(error).__name__)
            return _locked_payout(db, payout_id)
        return _sent(db, payout_id, known, status)
    if retry:  # the first attempt may still be on its way, and the gateway may not list its transfer yet
        began = db.scalar(select(func.max(PaymentEvent.at)).where(
            PaymentEvent.payment_id == payout.id, PaymentEvent.to_status == "processing"))  # fmt: skip
        if began and now() - began < timedelta(seconds=consult(db)["payout_retry_seconds"]):
            db.commit()
            return payout
    else:
        _set_status(db, payout, "processing")
    net = payout.amount_paise - payout.tds_paise - payout.tcs_paise
    account, since = astrologer.linked_account_id, payout.created_at
    db.commit()
    try:
        if retry and (found := gateway.find_transfer(payout_id, since)):
            return _sent(db, payout_id, *found)
        try:
            reference, status = gateway.transfer(account, net, payout_id)
        except Rejected:
            if retry and (found := gateway.find_transfer(payout_id, since)):
                return _sent(db, payout_id, *found)
            payout = _locked_payout(db, payout_id)
            if payout.status == "processing":
                _give_back(db, payout)
                _set_status(db, payout, "failed")
            db.commit()
            return payout
    except Exception as error:  # the answer is unknown: it stays processing, and reconciliation reports it
        log.warning("payout not confirmed: %s", type(error).__name__)
        return _locked_payout(db, payout_id)
    return _sent(db, payout_id, reference, status)


def _book_tax_only(db: Session, payout: Payout) -> None:
    payout.ledger_txn_id = _post(db, _lines(payout, 1), "payout", payout.id)
    _set_status(db, payout, "paid")


def reverse_payout(db: Session, payout_id: str, return_reference: str = "") -> Payout:
    """Take a sent or held payout back, and commit. A pending one is only cancelled. A paid bank transfer is only
    booked back, once it has returned, under the bank's reference of the return."""
    payout = _locked_payout(db, payout_id)
    if payout.status == "reversed":
        return payout
    if payout.status not in ("pending", "paid", "held"):
        raise HTTPException(409, "payoutNotPending")
    if payout.status == "paid":
        if payout.method == "bank":
            payout.return_reference = normalised(return_reference)
            if net_paise(payout) and len(payout.return_reference) < 4:
                raise HTTPException(422, "returnReferenceNeeded")
        elif net_paise(payout):
            try:
                get_gateway().reverse_transfer(payout.provider_ref, payout.id)
            except Exception as error:
                db.rollback()
                log.warning("payout not reversed: %s", type(error).__name__)
                raise HTTPException(503, "paymentsUnavailable") from error
        _post(db, _lines(payout, -1), "payout_reversal", payout.id)
    if payout.status == "held":
        _post(db, [("astro_held", -payout.amount_paise), ("astro_payable", payout.amount_paise)],
              "payout_reversal", payout.id)  # fmt: skip
    _give_back(db, payout)
    _set_status(db, payout, "reversed")
    if payout.method == "bank" and deleted(db, payout):
        db.add(ReconciliationAlert(code="payoutOwedToDeletedAccount", ref=payout.id))
    db.commit()
    return payout


# -- bank transfers made by hand ------------------------------------------------------------------------------


def bank_changed(db: Session, payout: Payout, lock: bool = False) -> bool:
    """Whether a refund, made or under way, touched what an unsent payout covers since it was created (as
    `store.payouts.changed`). With `lock`, the earnings are locked, so that none can be made meanwhile."""
    query = select(PayoutItem.amount_paise, PayoutItem.earning_id).where(PayoutItem.payout_id == payout.id)
    found = False
    for amount, earning_id in db.execute(query.order_by(PayoutItem.earning_id)).all():
        earning = db.get(Earning, earning_id, with_for_update=lock, populate_existing=True)
        disputed = select(Dispute.id).where(Dispute.session_id == earning.session_id, Dispute.status == "open")
        found |= outstanding(earning) < 0 or (amount > 0 and db.scalar(disputed.limit(1)) is not None)
    return found


def export_bank(db: Session, staff_id: str) -> list[Payout]:
    """Every pending bank payout that may be paid now moves to `processing`, from where it can be neither cancelled
    nor exported again, and keeps the account it was exported for. One that is all tax is booked at once. One whose
    bank details await verification, that a refund or dispute touched, or the exporter's own, stays pending."""
    if not get_settings().bank_payouts_enabled:
        raise HTTPException(409, "bankPayoutsOff")
    query = select(Payout).where(Payout.method == "bank", Payout.status == "pending", Payout.user_id != staff_id)
    moved = []
    for payout in db.scalars(query.order_by(Payout.id).with_for_update().execution_options(populate_existing=True)):
        astrologer = db.get(Astrologer, payout.astrologer_id, with_for_update=True, populate_existing=True)
        if astrologer.kyc_status != "verified" or (astrologer.status != "approved" and not payout.final):
            continue
        if bank_changed(db, payout, lock=True):
            continue
        payout.export_enc = astrologer.bank_enc
        _set_status(db, payout, "processing")
        if not net_paise(payout):
            _book_tax_only(db, payout)
        moved.append(payout)
    return moved


def _bank_payout(db: Session, payout_id: str) -> Payout:
    payout = _locked_payout(db, payout_id)
    if payout.method != "bank":
        raise HTTPException(409, "notBankPayout")
    return payout


def _utr(reference: str) -> str:
    reference = normalised(reference)
    if len(reference) < 4:
        raise HTTPException(422, "badReference")
    return reference


def _set_utr(db: Session, payout: Payout, reference: str) -> None:
    claim_reference(db, reference, partner=False)
    payout.provider_ref = reference
    try:
        db.flush()
    except IntegrityError as error:
        raise HTTPException(409, "duplicateReference") from error


def _take_back(db: Session, payout: Payout) -> None:
    """A payout marked as refused had been paid after all: its earnings are covered again. A payout made since then
    for the same earnings is cancelled if it was not sent; otherwise finance is told."""
    db.get(Astrologer, payout.astrologer_id, with_for_update=True)  # no payout run meanwhile
    earning_ids = select(PayoutItem.earning_id).where(PayoutItem.payout_id == payout.id)
    query = select(Payout).where(
        Payout.id != payout.id, Payout.status.in_(("pending", "processing", "paid")),
        Payout.id.in_(select(PayoutItem.payout_id).where(PayoutItem.earning_id.in_(earning_ids))))  # fmt: skip
    for later in db.scalars(query.order_by(Payout.id).with_for_update().execution_options(populate_existing=True)):
        if later.status == "pending":
            _give_back(db, later)
            _set_status(db, later, "reversed")
        else:
            db.add(ReconciliationAlert(code="payoutPaidTwice", ref=later.id))
    _take_again(db, payout)


def mark_bank_paid(db: Session, payout_id: str, reference: str) -> Payout:
    """The bank has made an exported transfer: book it under its UTR, also one marked as refused by mistake.
    Repeating changes nothing. The caller commits."""
    payout, reference = _bank_payout(db, payout_id), _utr(reference)
    if payout.status == "paid" and payout.provider_ref == reference:
        return payout
    if payout.status not in ("processing", "failed"):
        raise HTTPException(409, "payoutNotExported")
    _set_utr(db, payout, reference)
    if payout.status == "failed":
        _take_back(db, payout)
    payout.ledger_txn_id = _post(db, _lines(payout, 1), "payout", payout.id)
    _set_status(db, payout, "paid")
    if not deleted(db, payout):
        notify(db, payout.user_id, "consultations", "payoutPaid", {"payout_id": payout.id})
    return payout


def correct_bank_reference(db: Session, payout_id: str, reference: str) -> Payout:
    """A paid bank payout was booked wrongly: give it the right UTR, or, with none, take it back to `processing`
    because this was not the transfer that was made. The caller commits."""
    payout = _bank_payout(db, payout_id)
    if payout.status != "paid" or not payout.provider_ref:
        raise HTTPException(409, "payoutNotPaid")
    if reference:
        _set_utr(db, payout, _utr(reference))
        return payout
    if deleted(db, payout):
        raise HTTPException(409, "accountDeleted")
    payout.provider_ref = None
    _post(db, _lines(payout, -1), "payout_reversal", payout.id)
    _set_status(db, payout, "processing")
    return payout


def mark_bank_failed(db: Session, payout_id: str) -> Payout:
    """The bank refused an exported transfer: the earnings are owed again. The caller commits."""
    payout = _bank_payout(db, payout_id)
    if payout.status == "failed":
        return payout
    if payout.status != "processing":
        raise HTTPException(409, "payoutNotExported")
    _give_back(db, payout)
    _set_status(db, payout, "failed")
    if deleted(db, payout):
        db.add(ReconciliationAlert(code="payoutOwedToDeletedAccount", ref=payout.id))
    return payout


def bank_file_rows(db: Session, payouts: list[Payout]) -> list[tuple[Payout, dict]]:
    """What goes into the bank file: exported transfers not yet settled, with the account they were exported for."""
    return [(p, decrypt(p.export_enc)) for p in payouts if p.status == "processing" and net_paise(p)]


def scheduled(db: Session, at: datetime) -> None:
    """Called by the worker: create payouts on schedule, and send them when the owner chose automatic release."""
    cfg = consult(db)["payout"]
    # the final settlement of one leaving astrologer is not a run for everybody
    last = db.scalar(select(func.max(Payout.created_at)).where(Payout.final.is_(False)))
    if not last or at - last >= timedelta(days=cfg["every_days"]):
        create_payouts(db, at)
        db.commit()
    if cfg["auto_release"]:
        query = select(Payout.id).where(Payout.method == "route", Payout.status.in_(("pending", "processing")))
        for payout_id in db.scalars(query).all():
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
    for row in db.scalars(select(Appointment).execution_options(populate_existing=True)).all():
        if held.pop(row.id, 0) != row.held_paise or (row.held_paise and row.status != "booked"):
            yield "sessionHoldMismatch", row.id
        earned = select(Earning.gross_paise).where(Earning.session_id == row.id)
        if row.fee_paise and db.scalar(earned) != row.fee_paise:
            yield "sessionEarningMismatch", row.id
    for session_id, amount in held.items():
        if amount:
            yield "sessionHoldMismatch", session_id
    owed = db.scalar(select(func.coalesce(total, 0)).where(LedgerEntry.account_id == "astro_payable"))
    unpaid = db.scalar(select(func.coalesce(func.sum(Earning.net_paise - Earning.reversed_paise), 0)))
    sent = db.scalar(select(func.coalesce(func.sum(Payout.amount_paise), 0)).where(Payout.status.in_(("paid", "held"))))
    if owed != unpaid - sent:
        yield "earningsMismatch", ""
    cut = current - timedelta(days=1)
    exported = select(PaymentEvent.payment_id).where(PaymentEvent.to_status == "processing", PaymentEvent.at >= cut)
    stuck = select(Payout.id).where(Payout.status == "processing", or_(
        and_(Payout.method == "route", Payout.created_at < cut),
        and_(Payout.method == "bank", Payout.id.not_in(exported))))  # fmt: skip
    for payout_id in db.scalars(stuck):
        yield "payoutStuck", payout_id
