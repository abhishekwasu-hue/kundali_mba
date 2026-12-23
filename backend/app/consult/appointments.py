"""Booked appointments (docs/modules/E_consultations.md): slots, hold or prepay, reminders, reschedule, cancel,
no-show. Times are stored in UTC; an astrologer's hours are IST.

booked -> started -> completed; booked -> cancelled | no_show_user | no_show_astrologer | missed.
The reserved money sits in `session_hold` under the appointment's id. Starting the appointment gives it back to the
wallet and, in the same transaction, holds it for the session, which then bills as any other (billing.py). Locks:
appointment -> astrologer -> wallet. Cancelling and reading are never switched off by a flag."""

from datetime import datetime, timedelta
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Query
from pydantic import AwareDatetime, BaseModel
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.consult import billing, calls, earnings
from backend.app.consult.common import Id, adult, blocked_between, iso, my_astrologer, side_of
from backend.app.consult.config import consult
from backend.app.consult.models import (
    BUSY_SLOT,
    Appointment,
    Astrologer,
    AstrologerRate,
    AstrologerStrike,
    AvailabilitySlot,
    ConsultSession,
    SessionConsent,
)
from backend.app.db import Profile, User
from backend.app.deps import DB, Me, write_limit
from backend.app.flags import enabled, feature
from backend.app.money import core, ledger
from backend.app.money.routes import Key, Platform
from backend.app.notify import notify
from backend.app.security import new_id
from backend.realtime.bus import publish_events

router = APIRouter(prefix="/api/v1", tags=["E"])
IST = timedelta(hours=5, minutes=30)
Type = Literal["chat", "voice", "video"]


def settings(db: Session) -> dict:
    return consult(db)["appointments"]


def _minutes(text: str) -> int:
    hours, minutes = text.split(":")
    return int(hours) * 60 + int(minutes)


def slot_starts(db: Session, astrologer_id: str, at: datetime) -> list[datetime]:
    """Every bookable start (UTC) inside the astrologer's weekly hours, the lead time and the horizon."""
    cfg = settings(db)
    step = cfg["slot_minutes"]
    hours = db.scalars(select(AvailabilitySlot).where(AvailabilitySlot.astrologer_id == astrologer_id)).all()
    first, found = at + timedelta(minutes=cfg["min_lead_minutes"]), set()
    today = (at + IST).replace(hour=0, minute=0, second=0, microsecond=0)
    for offset in range(cfg["horizon_days"] + 1):
        day = today + timedelta(days=offset)
        for row in hours:
            if row.weekday != day.weekday():
                continue
            for minute in range(_minutes(row.start), _minutes(row.end) - step + 1, step):
                start = day + timedelta(minutes=minute) - IST
                if first <= start <= at + timedelta(days=cfg["horizon_days"]):
                    found.add(start)
    return sorted(found)


def _taken(db: Session, start: datetime, end: datetime, *who) -> bool:
    query = select(Appointment.id).where(or_(*who), Appointment.status.in_(BUSY_SLOT),
                                         Appointment.start_at < end, Appointment.end_at > start)  # fmt: skip
    return db.scalar(query.limit(1)) is not None


def amount_of(db: Session, rate: int, pay: str) -> int:
    minimum = consult(db)["min_minutes"]
    return rate * (max(minimum, settings(db)["slot_minutes"]) if pay == "prepay" else minimum)


def _bookable(db: Session, me: User, astrologer_id: str, session_type: str) -> tuple[Astrologer, int]:
    """The astrologer, locked so that two bookings of one calendar are one after the other, and their rate."""
    a = db.get(Astrologer, astrologer_id, with_for_update=True, populate_existing=True)
    rate = db.get(AstrologerRate, (astrologer_id, session_type))
    if a is None or rate is None or a.status != "approved" or a.user_id == me.id \
            or blocked_between(db, me.id, a.user_id):  # fmt: skip
        raise HTTPException(404, "not found")
    return a, rate.paise_per_minute


def _free_slot(db: Session, a: Astrologer, user_id: str, start: datetime, at: datetime) -> datetime:
    """The end of the slot at `start`, after checking that it is offered and taken by nobody."""
    if start not in slot_starts(db, a.id, at):
        raise HTTPException(409, "slotNotOffered")
    end = start + timedelta(minutes=settings(db)["slot_minutes"])
    if _taken(db, start, end, Appointment.astrologer_id == a.id, Appointment.user_id == user_id):
        raise HTTPException(409, "slotTaken")
    return end


def book(db: Session, me: User, astrologer_id: str, session_type: str, start: datetime, pay: str, platform: str,
         profile_id: str | None, at: datetime) -> Appointment:  # fmt: skip
    a, rate = _bookable(db, me, astrologer_id, session_type)
    if pay not in settings(db)["payment_modes"]:
        raise HTTPException(422, "payModeNotAllowed")
    end = _free_slot(db, a, me.id, start, at)
    row = Appointment(id=new_id(), user_id=me.id, astrologer_id=a.id, type=session_type, platform=platform,
                      start_at=start, end_at=end, pay=pay, rate_paise=rate, profile_id=profile_id,
                      held_paise=amount_of(db, rate, pay), created_at=at)  # fmt: skip
    db.add(row)
    try:
        db.flush()
    except IntegrityError as error:
        raise HTTPException(409, "slotTaken") from error
    try:
        ledger.spend(db, me.id, row.held_paise, "realtime_session", platform, txn_id=row.id, other="session_hold",
                     kind="hold")  # fmt: skip
    except ledger.LedgerError as error:
        raise HTTPException(409, str(error)) from error
    _tell(db, row, "appointmentBooked")
    return row


def _tell(db: Session, row: Appointment, code: str) -> None:
    astrologer = db.get(Astrologer, row.astrologer_id)
    for user_id in (row.user_id, astrologer.user_id):
        notify(db, user_id, "consultations", code, {"appointment_id": row.id, "at": iso(row.start_at)})


def locked(db: Session, appointment_id: str) -> Appointment | None:
    query = select(Appointment).where(Appointment.id == appointment_id).with_for_update()
    return db.scalars(query.execution_options(populate_existing=True)).first()


def _close(db: Session, row: Appointment, status: str, fee_bps: int, at: datetime) -> None:
    """End a booked appointment: the fee (if any) is earned, the rest goes back to the wallet. `row` is locked."""
    fee = row.held_paise * fee_bps // 10000
    ledger.lock_wallet(db, row.user_id)
    if fee:
        earnings.earn(db, db.get(Astrologer, row.astrologer_id), row.id, fee, at)
    if row.held_paise > fee:
        billing.release(db, row.user_id, row.id, row.held_paise - fee)
    row.status, row.fee_paise, row.held_paise = status, fee, 0
    db.flush()


def late(db: Session, row: Appointment, at: datetime) -> bool:
    return row.late_locked or row.start_at - at < timedelta(hours=settings(db)["free_cancel_hours"])


def cancel(db: Session, row: Appointment, by: str, at: datetime) -> Appointment:
    """By the user (the late fee applies at short notice, and not after the start time), by the astrologer or the
    platform (everything goes back). Repeating it changes nothing."""
    if row.status == "cancelled":
        return row
    if row.status != "booked" or (by == "user" and at >= row.start_at):
        raise HTTPException(409, "appointmentClosed")
    bps = settings(db)["late_cancel_fee_bps"] if by == "user" and late(db, row, at) else 0
    _close(db, row, "cancelled", bps, at)
    _tell(db, row, "appointmentCancelled")
    return row


def cancel_between(db: Session, at: datetime, blocker: str, *where) -> None:
    """A block or a suspension: every booked appointment matching `where` is cancelled. The fee applies only when
    the client did the blocking (`blocker` is their id); otherwise everything goes back."""
    ids = db.scalars(select(Appointment.id).where(Appointment.status == "booked", *where)).all()
    for appointment_id in ids:
        row = locked(db, appointment_id)
        if row.status != "booked":
            continue
        by = "user" if row.user_id == blocker and at < row.start_at else "system"
        cancel(db, row, by, at)


def reschedule(db: Session, me: User, row: Appointment, start: datetime, at: datetime) -> Appointment:
    cfg = settings(db)
    if row.status != "booked":
        raise HTTPException(409, "appointmentClosed")
    if row.start_at - at < timedelta(hours=cfg["reschedule_min_hours"]) or row.reschedules >= cfg["max_reschedules"]:
        raise HTTPException(409, "rescheduleNotAllowed")
    if start == row.start_at:
        return row
    a, _ = _bookable(db, me, row.astrologer_id, row.type)
    was_late = late(db, row, at)
    row.status = "moving"  # never committed: out of the way of its own overlap check
    db.flush()
    end = _free_slot(db, a, me.id, start, at)
    row.status, row.start_at, row.end_at = "booked", start, end
    row.reschedules, row.reminders, row.late_locked = row.reschedules + 1, 0, was_late
    row.user_joined_at = row.astrologer_joined_at = None
    try:
        db.flush()
    except IntegrityError as error:
        raise HTTPException(409, "slotTaken") from error
    _tell(db, row, "appointmentMoved")
    return row


def _window(db: Session, row: Appointment, at: datetime) -> bool:
    cfg = settings(db)
    return (row.start_at - timedelta(minutes=cfg["early_join_minutes"]) <= at
            <= row.start_at + timedelta(minutes=cfg["no_show_minutes"]))  # fmt: skip


def join(db: Session, row: Appointment, side: str, at: datetime) -> None:
    """A side says it is here; this is what the no-show rules go by."""
    if row.status != "booked" or not _window(db, row, at):
        raise HTTPException(409, "appointmentNotNow")
    if side == "user":
        row.user_joined_at = row.user_joined_at or at
    else:
        row.astrologer_joined_at = row.astrologer_joined_at or at
    db.flush()


def start(db: Session, row: Appointment, at: datetime) -> ConsultSession:
    """The astrologer opens the booked session once the client is here. `row` is locked."""
    if row.status == "started":
        return db.get(ConsultSession, row.session_id)
    if row.status != "booked" or not _window(db, row, at):
        raise HTTPException(409, "appointmentNotNow")
    if row.user_joined_at is None:
        raise HTTPException(409, "userNotHere")
    a = db.get(Astrologer, row.astrologer_id)
    if a.status != "approved" or a.kyc_status != "verified":
        raise HTTPException(409, "notApproved")
    if blocked_between(db, row.user_id, a.user_id):
        raise HTTPException(404, "not found")
    reserved = row.held_paise
    ledger.lock_wallet(db, row.user_id)
    billing.release(db, row.user_id, row.id, reserved)
    s = ConsultSession(id=new_id(), user_id=row.user_id, astrologer_id=a.id, type=row.type, platform=row.platform,
                       rate_paise=row.rate_paise)  # fmt: skip
    try:
        billing.request(db, s, at)
    except IntegrityError as error:
        raise HTTPException(409, "sessionBusy") from error
    profile = db.get(Profile, row.profile_id) if row.profile_id else None
    if profile and profile.user_id == row.user_id:
        db.add(SessionConsent(session_id=s.id, user_id=row.user_id, profile_id=profile.id))
    billing.accept(db, s, at)
    # what was reserved stays reserved for this session
    billing._extend(db, s, billing.cover_ms(s.rate_paise, s.billing_unit, reserved))
    row.status, row.session_id, row.held_paise = "started", s.id, 0
    row.astrologer_joined_at = row.astrologer_joined_at or at
    db.flush()
    return s


def _missed(db: Session, row: Appointment, at: datetime) -> None:
    """Nobody started it in time. The client pays the no-show fee only if the astrologer was here and they were not."""
    cfg = settings(db)
    if not enabled(db, "appointments") or not enabled(db, f"consult_{row.type}"):
        status, bps = "missed", 0
    elif row.user_joined_at:
        status, bps = "no_show_astrologer", 0
    elif row.astrologer_joined_at:
        status, bps = "no_show_user", cfg["user_no_show_fee_bps"]
    else:
        status, bps = "missed", 0
    _close(db, row, status, bps, at)
    if status == "no_show_astrologer" and cfg["astrologer_no_show_strike"]:
        a = db.get(Astrologer, row.astrologer_id)
        db.add(AstrologerStrike(id=new_id(), user_id=a.user_id, astrologer_id=a.id, reason="noShow"))
    _tell(db, row, "appointmentNoShow")


def run_due(db: Session, at: datetime | None = None) -> None:
    """Reminders, no-shows and finished sessions; one commit per appointment."""
    at = at or billing.clock()
    cfg = settings(db)
    offsets = cfg["reminder_minutes"]
    horizon = at + timedelta(minutes=max(offsets, default=0))
    grace = timedelta(minutes=cfg["no_show_minutes"])
    query = select(Appointment.id, Appointment.start_at, Appointment.reminders, Appointment.status).where(
        Appointment.status.in_(BUSY_SLOT), Appointment.start_at <= horizon)  # fmt: skip
    rows = db.execute(query).all()
    db.commit()
    for appointment_id, start_at, sent, status in rows:
        due = sum(1 << i for i, m in enumerate(offsets) if at >= start_at - timedelta(minutes=m))
        if status == "booked" and not (due & ~sent or at > start_at + grace):
            continue
        row = locked(db, appointment_id)
        if row.status == "started":
            if db.get(ConsultSession, row.session_id).state in billing.FINISHED:
                row.status = "completed"
        elif row.status == "booked":
            if at > row.start_at + grace:
                _missed(db, row, at)
            elif due & ~row.reminders and at < row.start_at:
                row.reminders |= due
                _tell(db, row, "appointmentReminder")
        db.commit()


# -- routes ---------------------------------------------------------------------------------------------------


def view(db: Session, row: Appointment, side: str) -> dict:
    a = db.get(Astrologer, row.astrologer_id)
    return {
        "id": row.id, "as": side, "astrologer_id": a.id, "astrologer_name": a.display_name, "type": row.type,
        "start_at": iso(row.start_at), "end_at": iso(row.end_at), "status": row.status, "pay": row.pay,
        "rate_paise": row.rate_paise, "held_paise": row.held_paise, "fee_paise": row.fee_paise,
        "session_id": row.session_id, "user_joined": row.user_joined_at is not None,
        "astrologer_joined": row.astrologer_joined_at is not None, "reschedules": row.reschedules,
        "late_cancel_fee_paise": row.held_paise * settings(db)["late_cancel_fee_bps"] // 10000
        if row.status == "booked" and late(db, row, billing.clock()) else 0,
    }  # fmt: skip


def terms(db: Session) -> dict:
    """Shown before anything is reserved."""
    cfg = settings(db)
    keys = ("free_cancel_hours", "late_cancel_fee_bps", "user_no_show_fee_bps", "no_show_minutes",
            "early_join_minutes", "reschedule_min_hours", "max_reschedules")  # fmt: skip
    return {k: cfg[k] for k in keys}


def utc(value: datetime) -> datetime:
    return (value - value.utcoffset()).replace(tzinfo=None)


@router.get("/appointments/slots", dependencies=[feature("appointments")])
def slots(db: DB, me: Me, astrologer_id: Annotated[str, Query(max_length=32)], type: Type = "chat"):
    a = db.get(Astrologer, astrologer_id)
    rate = db.get(AstrologerRate, (astrologer_id, type))
    if a is None or rate is None or a.status != "approved" or blocked_between(db, me.id, a.user_id):
        raise HTTPException(404, "not found")
    calls.require_type(db, type)
    at = billing.clock()
    taken = db.execute(select(Appointment.start_at, Appointment.end_at).where(
        or_(Appointment.astrologer_id == a.id, Appointment.user_id == me.id), Appointment.status.in_(BUSY_SLOT),
        Appointment.end_at > at)).all()  # fmt: skip
    length = timedelta(minutes=settings(db)["slot_minutes"])
    free = [s for s in slot_starts(db, a.id, at) if not any(b < s + length and e > s for b, e in taken)]
    return {
        "astrologer_id": a.id, "astrologer_name": a.display_name, "type": type, "rate_paise": rate.paise_per_minute,
        "slot_minutes": settings(db)["slot_minutes"], "slots": [iso(s) for s in free],
        "pay": {mode: amount_of(db, rate.paise_per_minute, mode) for mode in settings(db)["payment_modes"]},
        "terms": terms(db),
    }  # fmt: skip


class BookIn(BaseModel):
    astrologer_id: Id
    type: Type = "chat"
    start: AwareDatetime
    pay: Literal["hold", "prepay"] = "hold"
    platform: Platform
    profile_id: Id | None = None
    share_consent: bool = False


class MoveIn(BaseModel):
    start: AwareDatetime


@router.post("/appointments", status_code=201, dependencies=[feature("appointments"), write_limit])
def post_appointment(db: DB, me: Me, body: BookIn, key: Key = None):
    adult(me)
    calls.require_type(db, body.type)
    if body.profile_id:
        profile = db.get(Profile, body.profile_id)
        if profile is None or profile.user_id != me.id:
            raise HTTPException(404, "not found")
        if not body.share_consent:
            raise HTTPException(422, "shareConsentNeeded")

    def work() -> dict:
        row = book(db, me, body.astrologer_id, body.type, utc(body.start), body.pay, body.platform, body.profile_id,
                   billing.clock())  # fmt: skip
        return {"appointment_id": row.id}

    found = core.idempotent(db, me.id, "appointment", key, body.model_dump(mode="json"), work)["appointment_id"]
    return view(db, db.get(Appointment, found), "user")


@router.get("/appointments")
def my_appointments(db: DB, me: Me, role: Literal["user", "astrologer"] = Query("user", alias="as"),
                    cursor: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100)):  # fmt: skip
    if role == "astrologer":
        # the calendar: earliest first, from a day ago
        query = select(Appointment).where(
            Appointment.astrologer_id == my_astrologer(db, me).id,
            Appointment.start_at >= billing.clock() - timedelta(days=1)).order_by(Appointment.start_at)  # fmt: skip
    else:
        query = select(Appointment).where(Appointment.user_id == me.id).order_by(Appointment.start_at.desc())
    rows = db.scalars(query.order_by(Appointment.id).offset(cursor).limit(limit + 1)).all()
    return {"items": [view(db, r, role) for r in rows[:limit]],
            "next_cursor": cursor + limit if len(rows) > limit else None}  # fmt: skip


def _mine(db: Session, appointment_id: str, me: User) -> tuple[Appointment, str]:
    """The appointment, locked, and which side of it `me` is."""
    row = locked(db, appointment_id)
    side = side_of(db, row, me) if row else None
    if side is None:
        raise HTTPException(404, "not found")
    return row, side


@router.get("/appointments/{appointment_id}")
def appointment(appointment_id: str, db: DB, me: Me):
    return view(db, *_mine(db, appointment_id, me))


@router.post("/appointments/{appointment_id}/reschedule", dependencies=[feature("appointments"), write_limit])
def post_reschedule(appointment_id: str, db: DB, me: Me, body: MoveIn):
    row, side = _mine(db, appointment_id, adult(me))
    if side != "user":
        raise HTTPException(403, "forbidden")
    calls.require_type(db, row.type)
    reschedule(db, me, row, utc(body.start), billing.clock())
    db.commit()
    return view(db, row, side)


@router.post("/appointments/{appointment_id}/cancel")
def post_cancel(appointment_id: str, db: DB, me: Me):
    row, side = _mine(db, appointment_id, me)
    cancel(db, row, side, billing.clock())
    db.commit()
    return view(db, row, side)


@router.post("/appointments/{appointment_id}/join", dependencies=[write_limit])
def post_join(appointment_id: str, db: DB, me: Me):
    row, side = _mine(db, appointment_id, adult(me))
    join(db, row, side, billing.clock())
    db.commit()
    return view(db, row, side)


@router.post("/appointments/{appointment_id}/start", dependencies=[feature("appointments"), write_limit])
def post_start(appointment_id: str, db: DB, me: Me):
    row, side = _mine(db, appointment_id, adult(me))
    if side != "astrologer":
        raise HTTPException(403, "forbidden")
    calls.require_type(db, row.type)
    start(db, row, billing.clock())
    db.commit()
    publish_events(billing.take_events(db))
    return view(db, row, side)
