"""Chat session state machine and its money (docs/modules/E_consultations.md, money_core.md).

requested -> accepted -> active <-> paused -> ended -> disputed -> resolved; requested -> declined | expired.
Time is the server's. Billing runs only while both sides are connected. Every transition is idempotent on
(session, state) and happens under a lock on the session row; locks are taken session -> wallet. Functions here never
commit (except `run_due`); what clients must be told is collected in `db.info` and taken with `take_events`."""

import logging
import math
from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import func, or_, select, update
from sqlalchemy.orm import Session

from backend.app.booking.models import IntroUse
from backend.app.consult import earnings
from backend.app.consult.config import consult
from backend.app.consult.models import (
    OPEN_STATES,
    Astrologer,
    ConsultSession,
    Message,
    SessionEvent,
    SessionSummary,
)
from backend.app.db import now
from backend.app.money import billing as money_billing
from backend.app.money import ledger
from backend.app.money.models import LedgerEntry
from backend.app.notify import notify
from backend.app.partners.config import partners_config

log = logging.getLogger(__name__)
SIDES = ("user", "astrologer")
FINISHED = ("ended", "disputed", "resolved", "declined", "expired")


WAITED = timedelta(minutes=2)
# called as hook(db, session, by, at) when a session that was accepted ends, in the same transaction
ON_END: list = []


def clock() -> datetime:
    return now()


def emit(db: Session, session_id: str, payload: dict) -> None:
    db.info.setdefault("consult_events", []).append((session_id, payload))


def take_events(db: Session) -> list[tuple[str, dict]]:
    return db.info.pop("consult_events", [])


def _record(db: Session, s: ConsultSession, kind: str, at: datetime) -> None:
    db.add(SessionEvent(session_id=s.id, kind=kind, at=at))


def _move(db: Session, s: ConsultSession, state: str, at: datetime) -> None:
    s.state = state
    _record(db, s, state, at)
    db.flush()
    emit(db, s.id, {"type": "state", "state": state})


def locked(db: Session, session_id: str) -> ConsultSession | None:
    query = select(ConsultSession).where(ConsultSession.id == session_id).with_for_update()
    return db.scalars(query.execution_options(populate_existing=True)).first()


# -- arithmetic: integer milliseconds and paise --------------------------------------------------------------


def cost_of(rate: int, unit: str, ms: int) -> tuple[int, int]:
    """(billed seconds, paise) of this much connected time: every started minute, or every started second."""
    if unit == "minute":
        minutes = math.ceil(ms / 60000)
        return minutes * 60, minutes * rate
    seconds = math.ceil(ms / 1000)
    return seconds, (seconds * rate + 59) // 60


def cover_ms(rate: int, unit: str, paise: int) -> int:
    """How long this much credit pays for."""
    return paise // rate * 60000 if unit == "minute" else paise * 60 // rate * 1000


def elapsed_ms(s: ConsultSession, at: datetime) -> int:
    if s.active_since is None:
        return s.active_ms
    return s.active_ms + max(0, int((at - s.active_since) / timedelta(milliseconds=1)))


def priced(s: ConsultSession, ms: int) -> tuple[int, int]:
    """(billed seconds, paise) of `ms` of connected time."""
    if s.intro:
        return math.ceil(ms / 1000), s.rate_paise if ms > 0 else 0
    return cost_of(s.rate_paise, s.billing_unit, ms)


def running_cost(s: ConsultSession, at: datetime) -> tuple[int, int]:
    return priced(s, min(elapsed_ms(s, at), covered(s)))


def _server_away(s: ConsultSession, cfg: dict, at: datetime) -> bool:
    return at - s.heartbeat_at > timedelta(seconds=cfg["stale_seconds"])


def billable_until(s: ConsultSession, cfg: dict, at: datetime) -> datetime:
    """The one instant an open session is billed to: now, or earlier the server's last heartbeat if it was away, or
    a silent side's last sign of life."""
    until = at
    if seen := _stale_side(s, cfg, at):
        until = min(until, seen)
    if _server_away(s, cfg, at):
        until = min(until, s.heartbeat_at)
    if s.end_by:
        until = min(until, s.end_by)
    return until


def require_route(db: Session, platform: str) -> None:
    """A new real-time session or appointment needs a payment path for this platform (billing_router.md)."""
    path = money_billing.route(platform, "IN", "realtime_session", money_billing.billing_config(db))
    if path.path == "blocked":
        raise HTTPException(409, "paymentPathBlocked")


def balance(db: Session, user_id: str, product: str = "realtime_session", platform: str = "web") -> int:
    """Credit that may pay for a consultation: every lot may, except that an AI-answered one is a digital item."""
    return sum(lot.remaining_paise for lot in ledger.open_lots(db, user_id)
               if ledger.may_buy(lot.funding_path, product, platform))  # fmt: skip


def product_of(db: Session, astrologer_id: str) -> str:
    ai = db.scalar(select(Astrologer.is_ai).where(Astrologer.id == astrologer_id))
    return "ai_session" if ai else "realtime_session"


# -- intro sessions: one fixed price for a few minutes; the astrologer earns nothing --------------------------


def intros_left(db: Session, user_id: str) -> int:
    """Intro sessions this customer may still open, across the platform. One that never billed does not count."""
    used = select(func.count()).select_from(IntroUse).join(
        ConsultSession, ConsultSession.id == IntroUse.session_id).where(
        IntroUse.user_id == user_id,
        or_(ConsultSession.state.in_(OPEN_STATES), ConsultSession.cost_paise > 0))  # fmt: skip
    return max(0, partners_config()["intro"]["sessions_per_customer"] - db.scalar(used))


def take_intro(db: Session, s: ConsultSession, at: datetime) -> None:
    """Makes `s` (not yet added) an intro session, or refuses. The wallet lock makes this one at a time."""
    ledger.lock_wallet(db, s.user_id)
    a = db.get(Astrologer, s.astrologer_id)
    if not a.intro_opt_in or a.is_ai:  # an AI-answered chat is a digital item and has no intro
        raise HTTPException(409, "introNotOffered")
    if not intros_left(db, s.user_id):
        raise HTTPException(409, "introUsed")
    s.intro, s.rate_paise = True, partners_config()["intro"]["price_paise"]
    db.add(IntroUse(user_id=s.user_id, session_id=s.id, astrologer_id=s.astrologer_id, used_at=at))


def minimum(db: Session, s: ConsultSession) -> int:
    """What must be held to start."""
    return s.rate_paise if s.intro else s.rate_paise * consult(db)["min_minutes"]


def covered(s: ConsultSession, paise: int | None = None) -> int:
    """How much connected time the hold (or `paise`) pays for."""
    if s.intro:
        return partners_config()["intro"]["minutes"] * 60000
    return cover_ms(s.rate_paise, s.billing_unit, s.hold_paise if paise is None else paise)


# -- request, accept, decline ---------------------------------------------------------------------------------


def request(db: Session, s: ConsultSession, at: datetime, hold: int | None = None) -> ConsultSession:
    """A new row in `requested`. Nothing is held yet, but the person must be able to pay the minimum (`hold`: the
    amount an appointment already reserved, which stands even if the minimum was raised since)."""
    cfg = consult(db)
    if balance(db, s.user_id, product_of(db, s.astrologer_id), s.platform) < (hold or minimum(db, s)):
        raise HTTPException(409, "walletBalanceLow")
    s.state, s.created_at, s.billing_unit = "requested", at, cfg["billing_unit"]
    db.add(s)
    db.flush()
    _record(db, s, "requested", at)
    return s


def accept(db: Session, s: ConsultSession, at: datetime, hold: int | None = None) -> ConsultSession:
    """Hold the minimum and start as soon as both sides are connected. Repeating it changes nothing."""
    if s.state in ("accepted", "active", "paused"):
        return s
    cfg = consult(db)
    if s.state != "requested" or at - s.created_at > timedelta(seconds=cfg["request_timeout_seconds"]):
        raise HTTPException(409, "sessionNotRequested")
    hold = hold or minimum(db, s)
    try:
        ledger.spend(db, s.user_id, hold, product_of(db, s.astrologer_id), s.platform, txn_id=s.id,
                     other="session_hold", kind="hold")  # fmt: skip
    except ledger.LedgerError as error:
        raise HTTPException(409, str(error)) from error
    s.hold_paise, s.accepted_at, s.heartbeat_at = hold, at, at
    _move(db, s, "accepted", at)
    notify(db, s.user_id, "consultations", "sessionAccepted", {"session_id": s.id})
    _start_if_both(db, s, at)
    return s


def decline(db: Session, s: ConsultSession, at: datetime) -> ConsultSession:
    if s.state == "declined":
        return s
    if s.state != "requested":
        raise HTTPException(409, "sessionNotRequested")
    _move(db, s, "declined", at)
    notify(db, s.user_id, "consultations", "sessionDeclined", {"session_id": s.id})
    return s


def _expire(db: Session, s: ConsultSession, reason: str, at: datetime) -> None:
    s.end_reason, s.ended_at = reason, at
    _move(db, s, "expired", at)
    notify(db, s.user_id, "consultations", "sessionExpired", {"session_id": s.id})


# -- connection, pause and resume -----------------------------------------------------------------------------


def _start_if_both(db: Session, s: ConsultSession, at: datetime) -> None:
    if s.state not in ("accepted", "paused") or not (s.user_present and s.astrologer_present):
        return
    if s.end_by and at >= s.end_by:  # the booked time is over: the clock ends the session, it does not start
        return
    s.active_since, s.paused_at, s.started_at = at, None, s.started_at or at
    _move(db, s, "active", at)


def _note_waiting(db: Session, s: ConsultSession, at: datetime) -> None:
    """An appointment's client who stayed `WAITED` without the astrologer was there, whatever happens later."""
    if s.wait_until is None or s.astrologer_present or at - s.user_since < WAITED:
        return
    query = select(SessionEvent.id).where(SessionEvent.session_id == s.id, SessionEvent.kind == "client_waited")
    if db.scalar(query.limit(1)) is None:
        _record(db, s, "client_waited", at)


def _pause(db: Session, s: ConsultSession, until: datetime) -> None:
    used = elapsed_ms(s, until)
    s.active_ms = min(used, _extend(db, s, used))
    s.paused_at = max(until, s.active_since)
    s.active_since = None
    _move(db, s, "paused", s.paused_at)


def _client_paused(db: Session, s: ConsultSession, at: datetime) -> tuple[timedelta, bool]:
    """(unbilled time the client's own disconnects have caused so far, whether the client is still away from one).
    Time the astrologer keeps a session paused after the client is back is not the client's."""
    query = select(SessionEvent).where(SessionEvent.session_id == s.id,
                                       SessionEvent.kind.in_(("client_left", "client_back")))  # fmt: skip
    total, left = timedelta(), None
    for event in db.scalars(query.order_by(SessionEvent.id)):
        if event.kind == "client_left":
            left = event.at
        else:  # "client_back" is only recorded for a client who had left
            total, left = total + (event.at - left), None
    return (total + (at - left), True) if left else (total, False)


def _client_overdrawn(db: Session, s: ConsultSession, cfg: dict, at: datetime) -> bool:
    """The client is away, and the session has had all the unbilled time their disconnects may cause."""
    if s.state != "paused":
        return False
    used, away = _client_paused(db, s, at)
    return away and used > timedelta(seconds=cfg["max_client_paused_seconds"])


def _silence(db: Session, s: ConsultSession, cfg: dict, at: datetime) -> None:
    """A side stopped showing life: it counts as disconnected from the billable instant. Each silence gives the
    other side's messages of the last seconds for free, so their number in one session is limited."""
    until = billable_until(s, cfg, at)
    seen = _stale_side(s, cfg, at)
    for side in SIDES:
        if getattr(s, f"{side}_present") and getattr(s, f"{side}_seen_at") <= seen:
            setattr(s, f"{side}_present", False)
    if s.state != "active":
        return
    silences = db.scalar(select(func.count()).select_from(SessionEvent).where(
        SessionEvent.session_id == s.id, SessionEvent.kind == "silent"))  # fmt: skip
    _record(db, s, "silent", at)
    if silences < cfg["max_silent_pauses"]:
        _pause(db, s, until)
    else:
        end(db, s, "graceExpired", until)


def presence(db: Session, s: ConsultSession, side: str, present: bool, at: datetime,
             media: bool = False) -> ConsultSession:  # fmt: skip
    """A side connected, sent anything (every frame and message counts) or disconnected. In a voice or video session
    only the call provider says so (`media`, calls.py): the app's socket is not a sign of being on the call."""
    assert side in SIDES  # noqa: S101
    if s.state not in OPEN_STATES or (s.type != "chat") != media:
        return s
    cfg = consult(db)
    if present:
        if s.state != "requested":
            if _server_away(s, cfg, at):
                return end(db, s, "recovered", s.heartbeat_at)
            if _stale_side(s, cfg, at):  # settle the silence before this sign of life hides it
                _silence(db, s, cfg, at)
                if s.state not in OPEN_STATES:
                    return s
        if side == "user" and not s.user_present:
            s.user_since = at
            if _client_paused(db, s, at)[1]:
                if _client_overdrawn(db, s, cfg, at):
                    return end(db, s, "graceExpired", at)
                _record(db, s, "client_back", at)
        setattr(s, f"{side}_present", True)
        setattr(s, f"{side}_seen_at", at)
        if side == "user":
            _note_waiting(db, s, at)
        _start_if_both(db, s, at)
    else:
        # a connection closed after a silence is that silence: counted before the side is marked absent
        if s.state == "active" and not _server_away(s, cfg, at) and _stale_side(s, cfg, at):
            _silence(db, s, cfg, at)
            if s.state not in OPEN_STATES:
                return s
        until = billable_until(s, cfg, at) if s.state == "active" else at
        setattr(s, f"{side}_present", False)
        if s.state == "active":
            _pause(db, s, until)
            if side == "user":  # nothing is billed while they are away, so there is only so much of it
                if _client_paused(db, s, at)[0] >= timedelta(seconds=cfg["max_client_paused_seconds"]):
                    return end(db, s, "graceExpired", at)
                _record(db, s, "client_left", at)
    db.flush()
    return s


# -- hold and end ---------------------------------------------------------------------------------------------


def _extend(db: Session, s: ConsultSession, needed_ms: int) -> int:
    """Grow the hold from the balance until it pays for `needed_ms`, as far as the balance goes. Returns the time
    the hold now pays for."""
    if s.intro:  # a fixed price for a fixed time: the hold never grows
        return covered(s)
    have = cover_ms(s.rate_paise, s.billing_unit, s.hold_paise)
    if s.cap_paise:
        needed_ms = min(needed_ms, cover_ms(s.rate_paise, s.billing_unit, s.cap_paise))
    if have >= needed_ms:
        return have
    ledger.lock_wallet(db, s.user_id)
    product = product_of(db, s.astrologer_id)
    step = s.rate_paise * consult(db)["extend_minutes"]
    while have < needed_ms:
        part = min(balance(db, s.user_id, product, s.platform), step)
        if s.cap_paise:
            part = min(part, s.cap_paise - s.hold_paise)
        longer = cover_ms(s.rate_paise, s.billing_unit, s.hold_paise + part)
        if longer <= have:
            break
        ledger.spend(db, s.user_id, part, product, s.platform, txn_id=s.id, other="session_hold",
                     kind="hold")  # fmt: skip
        s.hold_paise += part
        have = longer
    db.flush()
    return have


def release(db: Session, user_id: str, txn_id: str, amount: int) -> None:
    """Unused credit held under `txn_id` goes back to the lots it came from, last held first."""
    query = select(LedgerEntry).where(
        LedgerEntry.txn_id == txn_id, LedgerEntry.kind == "hold", LedgerEntry.account_id != "session_hold")
    for entry in db.scalars(query.order_by(LedgerEntry.id.desc())).all():
        part = min(amount, -entry.amount_paise)
        if part:
            earnings.credit_lot(db, user_id, entry.ref, part, "session_hold", "release", txn_id)
            amount -= part


def end(db: Session, s: ConsultSession, reason: str, at: datetime, by: str | None = None) -> ConsultSession:
    """Stop the clock, charge the billed time, release the rest. A session that is over is left as it is. When one
    side ends it (`by`) and the other has said nothing for `end_silence_seconds`, it is billed to that last sign."""
    if s.state in FINISHED:
        return s
    if s.state == "requested":
        _expire(db, s, reason, at)
        return s
    if s.end_by:
        at = min(at, s.end_by)
    elapsed = s.active_ms
    if s.state == "active":
        cfg = consult(db)
        until = billable_until(s, cfg, at)
        if by:
            other = SIDES[1 - SIDES.index(by)]
            seen = getattr(s, f"{other}_seen_at")
            if at - seen > timedelta(seconds=cfg["end_silence_seconds"]):
                until = min(until, seen)
        elapsed = elapsed_ms(s, until)
        elapsed = min(elapsed, _extend(db, s, elapsed))
    s.active_ms, s.active_since, s.paused_at = elapsed, None, None
    s.billed_seconds, s.cost_paise = priced(s, elapsed)
    ledger.lock_wallet(db, s.user_id)
    release(db, s.user_id, s.id, s.hold_paise - s.cost_paise)
    s.ended_at, s.end_reason = at, reason
    _move(db, s, "ended", at)
    earnings.settle(db, s)
    delete_after = at + timedelta(days=consult(db)["retention_days"])
    for model in (Message, SessionSummary):
        db.execute(update(model).where(model.session_id == s.id).values(delete_after=delete_after))
    astrologer = db.get(Astrologer, s.astrologer_id)
    notify(db, s.user_id, "consultations", "sessionEnded", {"session_id": s.id})
    notify(db, astrologer.user_id, "consultations", "sessionEnded", {"session_id": s.id})
    emit(db, s.id, {"type": "ended", "reason": reason, "billed_seconds": s.billed_seconds,
                    "cost_paise": s.cost_paise})  # fmt: skip
    for hook in ON_END:
        hook(db, s, by, at)
    return s


# -- the clock ------------------------------------------------------------------------------------------------


def _stale_side(s: ConsultSession, cfg: dict, at: datetime) -> datetime | None:
    """When a side that stopped showing life was last seen."""
    limit = at - timedelta(seconds=cfg["presence_seconds"])
    seen = [getattr(s, f"{side}_seen_at") for side in SIDES if getattr(s, f"{side}_present")]
    return min((t for t in seen if t < limit), default=None)


def _awaited(s: ConsultSession, at: datetime) -> bool:
    """An appointment nobody has talked in yet is kept open until its no-show time."""
    return s.wait_until is not None and at < s.wait_until


def due(s: ConsultSession, cfg: dict, at: datetime) -> bool:
    """Whether the clock has anything to do for this session; reading only."""
    if s.state == "requested":
        return at - s.created_at > timedelta(seconds=cfg["request_timeout_seconds"])
    if _server_away(s, cfg, at) or _stale_side(s, cfg, at) or (s.end_by and at >= s.end_by):
        return True
    grace = timedelta(seconds=cfg["grace_seconds"])
    if s.state == "accepted":
        return at - s.accepted_at > grace and not _awaited(s, at)
    if s.state == "paused":
        return at - s.paused_at > grace
    left = covered(s) - elapsed_ms(s, at)
    if s.end_by:
        left = min(left, int((s.end_by - at) / timedelta(milliseconds=1)))
    return left < cfg["low_balance_seconds"] * 1000


def tick(db: Session, s: ConsultSession, at: datetime) -> ConsultSession:
    """One look of the server clock at a locked, open session."""
    cfg = consult(db)
    if s.state == "requested":
        if due(s, cfg, at):
            _expire(db, s, "noAnswer", at)
        return s
    if _server_away(s, cfg, at):  # the server was away: bill to its last beat
        return end(db, s, "recovered", s.heartbeat_at)
    s.heartbeat_at = at
    if _stale_side(s, cfg, at):
        _silence(db, s, cfg, at)
        if s.state not in OPEN_STATES:
            return s
    if s.end_by and at >= s.end_by:
        return end(db, s, "slotEnded", s.end_by)
    grace = timedelta(seconds=cfg["grace_seconds"])
    if s.state in ("accepted", "paused"):
        if _client_overdrawn(db, s, cfg, at):
            return end(db, s, "graceExpired", at)
        if at - (s.paused_at or s.accepted_at) > grace and not (s.state == "accepted" and _awaited(s, at)):
            return end(db, s, "graceExpired", at)
    else:
        used = elapsed_ms(s, at)
        wanted = used + cfg["low_balance_seconds"] * 1000
        paid_for = _extend(db, s, wanted)
        reserved = bool(s.cap_paise) and paid_for >= cover_ms(s.rate_paise, s.billing_unit, s.cap_paise)
        if used >= paid_for:
            reason = "introEnded" if s.intro else "reservedUsed" if reserved else "balanceExhausted"
            return end(db, s, reason, at)
        left = paid_for - used
        if s.end_by and (slot := int((s.end_by - at) / timedelta(milliseconds=1))) < left:
            left, reserved = slot, True
        low = left < cfg["low_balance_seconds"] * 1000
        if low and not s.low_warned:
            emit(db, s.id, {"type": "low_balance", "seconds_left": left // 1000, "reserved": reserved})
        s.low_warned = low
    db.flush()
    return s


def run_due(db: Session, at: datetime | None = None) -> list[tuple[str, dict]]:
    """The clock for every open session: act where needed (one commit each), mark the others alive, and return what
    clients must be told, a running total for each active session included."""
    at = at or clock()
    cfg = consult(db)
    query = select(ConsultSession).where(ConsultSession.state.in_(OPEN_STATES))
    rows = db.scalars(query.execution_options(populate_existing=True)).all()
    waiting = [s.id for s in rows if due(s, cfg, at) or _client_overdrawn(db, s, cfg, at)]
    fine = [s.id for s in rows if s.id not in waiting and s.state != "requested"]
    out = []
    for s in rows:
        if s.state == "active" and s.id not in waiting:
            seconds, paise = running_cost(s, at)
            out.append((s.id, {"type": "tick", "billed_seconds": seconds, "cost_paise": paise}))
    if fine:
        db.execute(update(ConsultSession).where(ConsultSession.id.in_(fine), ConsultSession.state.in_(OPEN_STATES))
                   .values(heartbeat_at=at))  # fmt: skip
    db.commit()
    for session_id in waiting:
        try:
            row = locked(db, session_id)
            if row.state in OPEN_STATES:
                tick(db, row, at)
            db.commit()
            out += take_events(db)
        except Exception as error:  # one bad session must not stop the clock of the others
            db.rollback()
            take_events(db)
            log.error("a session could not be billed: %s", type(error).__name__)
    return out
