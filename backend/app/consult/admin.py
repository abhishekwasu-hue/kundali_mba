"""Staff: astrologer review, moderation queue, disputes, payouts, commission and settings."""

import json
from datetime import datetime
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Query, Response
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, ValidationError, model_validator
from sqlalchemy import func, select

from backend.app.booking import service as bookings
from backend.app.booking.models import BookingRating
from backend.app.config import get_settings
from backend.app.consult import appointments, billing, chat, earnings, xlsx
from backend.app.consult.common import iso
from backend.app.consult.config import PREFIX, consult
from backend.app.consult.models import (
    OPEN_STATES,
    Appointment,
    Astrologer,
    AstrologerStrike,
    ConsultSession,
    Dispute,
    Payout,
    ReportFlag,
    Review,
)
from backend.app.consult.onboarding import application_of, status_view
from backend.app.consult.routes import done, withdraw_consents
from backend.app.db import User, UserRole, now
from backend.app.deps import DB, require, roles_of
from backend.app.money import billing as money_billing
from backend.app.money import core
from backend.app.money.routes import Key
from backend.app.notify import notify
from backend.app.partners.models import ServicePartner
from backend.app.partners.service import sync_puja_partner
from backend.app.security import decrypt, encrypt, keyed_hash, new_id
from backend.realtime.bus import publish_events

router = APIRouter(prefix="/api/v1/admin", tags=["E admin"])
Manager = Annotated[User, require("moderator", "astrologers.manage")]
Moderator = Annotated[User, require("moderator", "reviews.moderate")]
Support = Annotated[User, require("support", "disputes.review")]
Finance = Annotated[User, require("finance", "money.refund")]
Payer = Annotated[User, require("finance", "money.payout")]
Owner = Annotated[User, require("admin", "money.config")]


class ScoresIn(BaseModel):
    scores: dict[str, int] = Field(max_length=10)
    note: str = Field("", max_length=1000)


class InterviewIn(BaseModel):
    at: datetime


class DecisionIn(BaseModel):
    action: Literal["approve", "reject", "suspend", "reinstate"]
    reason: str = Field(min_length=3, max_length=300)


class CommissionIn(BaseModel):
    commission_bps: int | None = Field(None, ge=0, le=9000)  # null = by category or default


class FlagIn(BaseModel):
    action: Literal["dismiss", "strike"]


class ReviewActionIn(BaseModel):
    action: Literal["publish", "reject"]


class ResolveIn(BaseModel):
    refund_paise: int = Field(ge=0, le=10_000_000)
    note: str = Field(min_length=3, max_length=300)


class VerifyIn(BaseModel):
    version: str = Field(max_length=32)


class ReturnIn(BaseModel):
    return_reference: str = Field("", max_length=64)  # needed when a bank transfer that was paid has returned


class PaidIn(BaseModel):
    reference: str = Field(min_length=4, max_length=64)  # the bank's UTR


class FailedIn(BaseModel):
    reason: str = Field(min_length=3, max_length=300)


class CorrectIn(BaseModel):
    reference: str = Field("", max_length=64)  # empty: this payout was not the one paid
    reason: str = Field(min_length=3, max_length=300)


def whole(low: int, high: int):
    return TypeAdapter(Annotated[int, Field(ge=low, le=high)])


class Payouts(BaseModel):
    model_config = ConfigDict(extra="forbid")
    every_days: int = Field(ge=1, le=90)
    min_paise: int = Field(ge=1, le=10_000_000)
    auto_release: bool
    tds_bps: int = Field(ge=0, le=10_000)
    tcs_bps: int = Field(ge=0, le=10_000)
    tds_threshold_paise: int = Field(0, ge=0, le=1_000_000_000)  # yearly; 0 = off
    tds_no_pan_bps: int = Field(0, ge=0, le=10_000)  # 0 = off

    @model_validator(mode="after")
    def withheld_within_the_payout(self):
        if max(self.tds_bps, self.tds_no_pan_bps) + self.tcs_bps > 10_000:
            raise ValueError("more than the payout would be withheld")
        return self


class Limits(BaseModel):
    model_config = ConfigDict(extra="forbid")
    min: int = Field(ge=1, le=1_000_000)
    max: int = Field(ge=1, le=1_000_000)

    @model_validator(mode="after")
    def in_order(self):
        if self.min > self.max:
            raise ValueError("min is above max")
        return self


class Rates(BaseModel):
    model_config = ConfigDict(extra="forbid")
    chat: Limits
    voice: Limits | None = None
    video: Limits | None = None


class AppointmentRules(BaseModel):
    model_config = ConfigDict(extra="forbid")
    slot_minutes: int = Field(ge=5, le=240)
    horizon_days: int = Field(ge=1, le=90)
    min_lead_minutes: int = Field(ge=0, le=10_080)
    payment_modes: list[Literal["hold", "prepay"]] = Field(min_length=1)
    early_join_minutes: int = Field(ge=0, le=120)
    no_show_minutes: int = Field(ge=1, le=120)
    reminder_minutes: list[Annotated[int, Field(ge=1, le=10_080)]] = Field(max_length=5)
    free_cancel_hours: int = Field(ge=0, le=720)
    late_cancel_fee_bps: int = Field(ge=0, le=10_000)
    user_no_show_fee_bps: int = Field(ge=0, le=10_000)
    astrologer_no_show_strike: bool
    reschedule_min_hours: int = Field(ge=0, le=720)
    max_reschedules: int = Field(ge=0, le=20)


Share = Annotated[int, Field(ge=0, le=9000)]
SETTINGS = {
    "billing_unit": TypeAdapter(Literal["minute", "second"]),
    "min_minutes": whole(1, 60), "extend_minutes": whole(1, 60), "request_timeout_seconds": whole(10, 600),
    "grace_seconds": whole(10, 600), "low_balance_seconds": whole(10, 600), "commission_bps": whole(0, 9000),
    "max_client_paused_seconds": whole(0, 3600),
    "commission_by_skill_bps": TypeAdapter(dict[str, Share]), "dispute_window_days": whole(1, 30),
    "retention_days": whole(1, 3650), "rates_paise_per_minute": TypeAdapter(Rates),
    "payout": TypeAdapter(Payouts), "strikes_to_suspend": whole(1, 20),
    "appointments": TypeAdapter(AppointmentRules), "recording": TypeAdapter(bool),
}  # fmt: skip


class SettingsIn(BaseModel):
    key: Literal["billing_unit", "min_minutes", "extend_minutes", "request_timeout_seconds", "grace_seconds",
                 "max_client_paused_seconds",
                 "low_balance_seconds", "commission_bps", "commission_by_skill_bps", "dispute_window_days",
                 "retention_days", "rates_paise_per_minute", "payout", "strikes_to_suspend", "appointments",
                 "recording"]  # fmt: skip
    value: bool | int | str | dict


class SettlementIn(BaseModel):
    action: Literal["pay", "hold"]
    reason: str = Field(min_length=3, max_length=300)


def _astrologer(db, astrologer_id: str) -> Astrologer:
    row = db.get(Astrologer, astrologer_id, with_for_update=True, populate_existing=True)
    if row is None:
        raise HTTPException(404, "not found")
    return row


def _not_party(staff: User, *user_ids: str | None) -> None:
    """Nobody decides about their own application, session or review."""
    if staff.id in user_ids:
        raise HTTPException(403, "notYourself")


def suspend(db, a: Astrologer) -> None:
    """Off the list at once; running sessions end with the time used."""
    a.status, a.online = "suspended", False
    withdraw_consents(db, select(ConsultSession.id).where(ConsultSession.astrologer_id == a.id))
    open_ids = select(ConsultSession.id).where(ConsultSession.astrologer_id == a.id,
                                               ConsultSession.state.in_(OPEN_STATES))  # fmt: skip
    for session_id in db.scalars(open_ids).all():
        billing.end(db, billing.locked(db, session_id), "suspended", billing.clock())
    appointments.cancel_between(db, billing.clock(), "", Appointment.astrologer_id == a.id)


@router.get("/astrologers")
def astrologers(db: DB, staff: Manager, status: str | None = Query(None, max_length=12)):
    query = select(Astrologer).order_by(Astrologer.created_at)
    if status:
        query = query.where(Astrologer.status == status)
    money_billing.audit(db, staff.id, "astrologers_read", status or "")
    db.commit()
    return {"items": [{"id": a.id, "name": a.display_name, "status": a.status} for a in db.scalars(query)]}


@router.get("/astrologers/{astrologer_id}")
def astrologer(astrologer_id: str, db: DB, staff: Manager):
    a = _astrologer(db, astrologer_id)
    app = application_of(db, a)
    money_billing.audit(db, staff.id, "application_read", a.id)
    db.commit()
    return status_view(db, a) | {"application": decrypt(app.data_enc), "test_score": app.test_score,
                                 "rubric": consult(db)["rubric"]}  # fmt: skip


@router.post("/astrologers/{astrologer_id}/test-review")
def test_review(astrologer_id: str, db: DB, staff: Manager, body: ScoresIn):
    a = _astrologer(db, astrologer_id)
    rubric = consult(db)["rubric"]
    _not_party(staff, a.user_id)
    if a.status != "test":
        raise HTTPException(409, "wrongStatus")
    if set(body.scores) != set(rubric["criteria"]) or any(
            not 0 <= body.scores[k] <= top for k, top in rubric["criteria"].items()):  # fmt: skip
        raise HTTPException(422, "badScores")
    app = application_of(db, a)
    app.test_score = 100 * sum(body.scores.values()) // sum(rubric["criteria"].values())
    app.test_passed = app.test_score >= rubric["pass_percent"]
    app.data_enc = encrypt(decrypt(app.data_enc) | {"review": {"scores": body.scores, "note": body.note}})
    a.status = "interview" if app.test_passed else "rejected"
    money_billing.audit(db, staff.id, "test_review", a.id, after={"score": app.test_score})
    notify(db, a.user_id, "account", "astrologerStatus", {"status": a.status})
    db.commit()
    return {"status": a.status, "score": app.test_score}


@router.post("/astrologers/{astrologer_id}/interview")
def interview(astrologer_id: str, db: DB, staff: Manager, body: InterviewIn):
    a = _astrologer(db, astrologer_id)
    _not_party(staff, a.user_id)
    if a.status != "interview":
        raise HTTPException(409, "wrongStatus")
    application_of(db, a).interview_at = body.at.replace(tzinfo=None)
    money_billing.audit(db, staff.id, "interview", a.id)
    notify(db, a.user_id, "account", "interviewScheduled", {"at": iso(body.at.replace(tzinfo=None))})
    db.commit()
    return {"status": a.status}


@router.post("/astrologers/{astrologer_id}/decision")
def decision(astrologer_id: str, db: DB, staff: Manager, body: DecisionIn):
    a = _astrologer(db, astrologer_id)
    _not_party(staff, a.user_id)
    app = application_of(db, a)
    before = a.status
    if body.action == "approve":
        agreed = app.agreement_version or a.partner.agreement_version  # agreed once, for every role
        if a.status != "interview" or not (app.test_passed and app.interview_at
                                           and agreed == consult(db)["agreement_version"]):  # fmt: skip
            raise HTTPException(409, "approvalIncomplete")
        a.status, a.verified_at = "approved", now()
        if db.get(UserRole, (a.user_id, "astrologer")) is None:
            db.add(UserRole(user_id=a.user_id, role="astrologer", granted_by=staff.id))
    elif body.action == "reject":
        if a.status not in ("applied", "test", "interview"):
            raise HTTPException(409, "wrongStatus")
        a.status = "rejected"
    elif body.action == "suspend":
        if a.status != "approved":
            raise HTTPException(409, "wrongStatus")
        suspend(db, a)
    else:
        if a.status != "suspended" or not a.verified_at:
            raise HTTPException(409, "wrongStatus")
        a.status = "approved"
    money_billing.audit(db, staff.id, "astrologer_" + body.action, a.id, before, a.status)
    notify(db, a.user_id, "account", "astrologerStatus", {"status": a.status})
    done(db)
    return {"status": a.status}


@router.post("/astrologers/{astrologer_id}/settlement", status_code=201)
def settlement(astrologer_id: str, db: DB, staff: Payer, body: SettlementIn, key: Key = None):
    """What is still owed to an astrologer who is leaving: paid out at once, or held on the books. Either way the
    account can then be deleted."""

    def work() -> dict:
        a = _astrologer(db, astrologer_id)
        if a.user_id == staff.id:
            raise HTTPException(403, "notYourself")
        payout = earnings.settle_final(db, a, body.action, billing.clock())
        money_billing.audit(db, staff.id, "settlement_" + body.action, payout.id, after={"reason": body.reason},
                            amount=payout.amount_paise)  # fmt: skip
        return {"payout_id": payout.id}

    payout_id = core.idempotent(db, staff.id, "settlement", key, {"id": astrologer_id, **body.model_dump()},
                                work)["payout_id"]  # fmt: skip
    return _payout_view(db, db.get(Payout, payout_id, populate_existing=True))


@router.put("/astrologers/{astrologer_id}/commission")
def commission(astrologer_id: str, db: DB, staff: Owner, body: CommissionIn):
    a = _astrologer(db, astrologer_id)
    money_billing.audit(db, staff.id, "commission", a.id, a.commission_bps, body.commission_bps)
    a.commission_bps = body.commission_bps
    db.commit()
    return {"commission_bps": a.commission_bps}


class AIIn(BaseModel):
    is_ai: bool


@router.put("/astrologers/{astrologer_id}/ai")
def ai_label(astrologer_id: str, db: DB, staff: Manager, body: AIIn):
    """An AI-answered listing is labelled "AI" everywhere and never takes intro or in-person bookings."""
    a = _astrologer(db, astrologer_id)
    money_billing.audit(db, staff.id, "astrologer_ai", a.id, a.is_ai, body.is_ai)
    a.is_ai = body.is_ai
    db.commit()
    return {"is_ai": a.is_ai}


@router.get("/moderation")
def queue(db: DB, staff: Moderator, status: str = Query("open", max_length=10), limit: int = Query(50, ge=1, le=100)):
    rows = db.scalars(select(ReportFlag).where(ReportFlag.status == status)
                      .order_by(ReportFlag.created_at).limit(limit)).all()  # fmt: skip
    money_billing.audit(db, staff.id, "moderation_read", status)
    db.commit()
    return {"items": [{"id": f.id, "session_id": f.session_id, "source": f.source, "subject": f.subject,
                       "categories": [c for c in f.categories.split(",") if c], "message_seq": f.message_seq,
                       "text": decrypt(f.text_enc) if f.text_enc else "",
                       "at": iso(f.created_at)} for f in rows]}  # fmt: skip


@router.post("/moderation/{flag_id}")
def moderate(flag_id: str, db: DB, staff: Moderator, body: FlagIn):
    flag = db.get(ReportFlag, flag_id, with_for_update=True, populate_existing=True)
    if flag is None:
        raise HTTPException(404, "not found")
    s = db.get(ConsultSession, flag.session_id)
    theirs = db.get(Astrologer, s.astrologer_id) if s else None
    _not_party(staff, flag.user_id, s and s.user_id, theirs and theirs.user_id)
    wanted = "dismissed" if body.action == "dismiss" else "struck"
    if flag.status not in ("open", wanted):
        raise HTTPException(409, "alreadyProcessed")
    strikes, released = 0, None
    if flag.status == "open":
        flag.status = wanted
        counted = db.scalar(select(AstrologerStrike).where(AstrologerStrike.flag_id == flag.id))
        if wanted == "dismissed":
            if counted:  # the automatic strike of a repeat held message is taken back
                db.delete(counted)
            released = chat.release(db, flag)
        elif flag.subject == "astrologer":
            a = _astrologer(db, s.astrologer_id)
            if not counted:
                db.add(AstrologerStrike(id=new_id(), user_id=a.user_id, astrologer_id=a.id, flag_id=flag.id))
                db.flush()
            strikes = db.scalar(select(func.count()).select_from(AstrologerStrike)
                                .where(AstrologerStrike.astrologer_id == a.id))  # fmt: skip
            if strikes >= consult(db)["strikes_to_suspend"] and a.status == "approved":
                suspend(db, a)
        money_billing.audit(db, staff.id, "moderation", flag.id, after=wanted)
    done(db)
    if released:
        publish_events([(released.session_id, chat.view(released))])
    return {"status": flag.status, "strikes": strikes}


@router.get("/reviews")
def reviews(db: DB, staff: Moderator, status: str = Query("pending", max_length=10)):
    rows = db.scalars(select(Review).where(Review.status == status).order_by(Review.created_at).limit(100)).all()
    money_billing.audit(db, staff.id, "reviews_read", status)
    db.commit()
    rated = db.scalars(select(BookingRating).where(BookingRating.status == status)
                       .order_by(BookingRating.created_at).limit(100)).all()  # fmt: skip
    return {"items": [{"id": r.id, "stars": r.stars, "text": decrypt(r.text_enc) if r.text_enc else ""}
                      for r in rows]
            + [{"id": r.booking_id, "stars": r.stars, "text": decrypt(r.text_enc) if r.text_enc else ""}
               for r in rated]}  # fmt: skip


@router.post("/reviews/{review_id}")
def moderate_review(review_id: str, db: DB, staff: Moderator, body: ReviewActionIn):
    row = db.get(Review, review_id, with_for_update=True, populate_existing=True)
    if row is None:
        return _moderate_rating(db, review_id, staff, "published" if body.action == "publish" else "rejected")
    a = _astrologer(db, row.astrologer_id)
    _not_party(staff, row.user_id, a.user_id)
    status = "published" if body.action == "publish" else "rejected"
    if row.status != status:
        change = 1 if status == "published" else -1 if row.status == "published" else 0
        a.rating_sum, a.rating_count = a.rating_sum + change * row.stars, a.rating_count + change
        row.status = status
        money_billing.audit(db, staff.id, "review", row.id, after=status)
        db.commit()
    return {"status": row.status}


def _moderate_rating(db, booking_id: str, staff: User, status: str) -> dict:
    """The rating of a purohit or in-person booking, under its booking's id."""
    rating = db.get(BookingRating, booking_id, with_for_update=True, populate_existing=True)
    if rating is None:
        raise HTTPException(404, "not found")
    owner = db.scalar(select(ServicePartner.user_id).where(ServicePartner.id == rating.partner_id))
    _not_party(staff, rating.user_id, owner)
    if rating.status != status:
        bookings.moderate_rating(db, rating, status)
        money_billing.audit(db, staff.id, "review", booking_id, after=status)
        db.commit()
    return {"status": rating.status}


@router.get("/disputes")
def disputes(db: DB, staff: Support, status: str = Query("open", max_length=10)):
    rows = db.scalars(select(Dispute).where(Dispute.status == status).order_by(Dispute.created_at).limit(100)).all()
    money_billing.audit(db, staff.id, "disputes_read", status)
    db.commit()
    return {"items": [{"id": d.id, "session_id": d.session_id, "refund_paise": d.refund_paise,
                       "reason": decrypt(d.reason_enc) if d.reason_enc else "", "at": iso(d.created_at)}
                      for d in rows]}  # fmt: skip


def _dispute(db, dispute_id: str) -> Dispute:
    row = db.get(Dispute, dispute_id, populate_existing=True)
    if row is None:
        raise HTTPException(404, "not found")
    return row


@router.get("/disputes/{dispute_id}/transcript")
def transcript(dispute_id: str, db: DB, staff: Support):
    """Reading a transcript is written to the audit log."""
    row = _dispute(db, dispute_id)
    s = db.get(ConsultSession, row.session_id)
    money_billing.audit(db, staff.id, "transcript_read", row.id)
    db.commit()
    if s is None:  # a fee on an appointment: there was no session to read
        a = db.get(Appointment, row.session_id)
        return {"session_id": a.id, "billed_seconds": 0, "cost_paise": a.fee_paise, "items": [],
                "appointment": appointments.view(db, a, "user")}  # fmt: skip
    return {"session_id": s.id, "billed_seconds": s.billed_seconds, "cost_paise": s.cost_paise,
            "items": chat.history(db, s.id, 0, 5000, held=True)}  # fmt: skip


@router.post("/disputes/{dispute_id}/resolve")
def resolve(dispute_id: str, db: DB, staff: Support, body: ResolveIn, key: Key = None):
    """Support may refuse a dispute; giving money back needs the finance permission."""
    if body.refund_paise and not roles_of(db, staff) & {"finance", "admin"}:
        raise HTTPException(403, "forbidden")

    def work() -> dict:
        row = _dispute(db, dispute_id)
        s = billing.locked(db, row.session_id)
        a = None if s else appointments.locked(db, row.session_id)
        row = db.get(Dispute, dispute_id, with_for_update=True, populate_existing=True)
        if s:
            earnings.resolve_dispute(db, s, row, body.refund_paise, staff.id, billing.clock())
        else:
            earnings.resolve_fee_dispute(db, a, row, body.refund_paise, staff.id, billing.clock())
        money_billing.audit(db, staff.id, "dispute_note", row.id, after={"note": body.note})
        return {"status": row.status, "refund_paise": row.refund_paise}

    return core.idempotent(db, staff.id, "dispute", key, {"id": dispute_id, **body.model_dump()}, work)


def masked(bank: dict) -> str:
    """Enough to tell accounts apart; never the whole number."""
    if bank["account_number"]:
        return f"XXXX{bank['account_number'][-4:]} {bank['ifsc']}"
    name, _, handle = bank["upi"].partition("@")
    return f"{name[:2]}***@{handle}"


def _payout_view(db, p: Payout) -> dict:
    a = db.get(Astrologer, p.astrologer_id)
    details = p.export_enc or (a and a.bank_enc) if p.method == "bank" else None
    return {"id": p.id, "astrologer_id": p.astrologer_id, "name": a.display_name if a else "",
            "account": masked(decrypt(details)) if details else "", "amount_paise": p.amount_paise,
            "tds_paise": p.tds_paise, "tcs_paise": p.tcs_paise, "net_paise": earnings.net_paise(p),
            "status": p.status, "changed": p.status == "pending" and earnings.bank_changed(db, p), "method": p.method,
            "utr": (p.provider_ref or "") if p.method == "bank" else "", "return_reference": p.return_reference,
            "at": iso(p.created_at)}  # fmt: skip


@router.get("/payouts")
def payouts(db: DB, staff: Payer, status: str | None = Query(None, max_length=10), offset: int = Query(0, ge=0)):
    query = select(Payout)
    if status:
        query = query.where(Payout.status == status)
    total = db.scalar(select(func.count()).select_from(query.subquery()))
    money_billing.audit(db, staff.id, "payouts_read", status or "")
    db.commit()
    rows = db.scalars(query.order_by(Payout.created_at.desc(), Payout.id).offset(offset).limit(100))
    return {"items": [_payout_view(db, p) for p in rows], "total": total}


@router.post("/payouts/run", status_code=201)
def run_payouts(db: DB, staff: Payer, key: Key = None):
    def work() -> dict:
        made = earnings.create_payouts(db, billing.clock())
        money_billing.audit(db, staff.id, "payout_run", "", after=[p.id for p in made],
                            amount=sum(p.amount_paise for p in made))  # fmt: skip
        return {"payout_ids": [p.id for p in made]}

    return core.idempotent(db, staff.id, "payout_run", key, {}, work)


def _own_payout(db, staff: User, payout_id: str) -> Payout:
    row = db.get(Payout, payout_id, populate_existing=True)
    if row is None:
        raise HTTPException(404, "not found")
    if row.user_id == staff.id:
        raise HTTPException(403, "notYourself")
    return row


def _payout_action(db, staff: User, key, action: str, payout_id: str, run, request: dict | None = None) -> dict:
    """For actions that commit by themselves (they talk to the gateway): audited once something was done."""
    row = _own_payout(db, staff, payout_id)
    core.idempotent(db, staff.id, action, key, {"id": payout_id, **(request or {})}, dict)
    before = row.status
    payout = run(db, payout_id)
    if payout.status != before or payout.status == "processing":
        money_billing.audit(db, staff.id, action, payout_id, before, {"status": payout.status, **(request or {})},
                            amount=payout.amount_paise)  # fmt: skip
        db.commit()
    return _payout_view(db, payout)


def _bank_action(db, staff: User, key, action: str, payout_id: str, request: dict, run) -> dict:
    """The change and its audit line are one transaction: a refused action leaves neither."""

    def work() -> dict:
        row = _own_payout(db, staff, payout_id)
        before = {"status": row.status, "utr": row.provider_ref or ""}
        payout = run(db, payout_id)
        after = {"status": payout.status, "utr": payout.provider_ref or ""}
        if after != before:
            money_billing.audit(db, staff.id, action, payout_id, before, after | request, amount=payout.amount_paise)
        return {}

    core.idempotent(db, staff.id, action, key, {"id": payout_id, **request}, work)
    return _payout_view(db, db.get(Payout, payout_id, populate_existing=True))


@router.post("/payouts/{payout_id}/release")
def release(payout_id: str, db: DB, staff: Payer, key: Key = None):
    return _payout_action(db, staff, key, "payout_release", payout_id, earnings.release_payout)


@router.post("/payouts/{payout_id}/reverse")
def reverse(payout_id: str, db: DB, staff: Payer, body: ReturnIn | None = None, key: Key = None):
    back = body.return_reference if body else ""
    return _payout_action(db, staff, key, "payout_reverse", payout_id,
                          lambda db, ident: earnings.reverse_payout(db, ident, back),
                          {"return_reference": back} if back else None)  # fmt: skip


# -- bank transfers made by hand ------------------------------------------------------------------------------


@router.post("/payouts/{payout_id}/paid")
def paid(payout_id: str, db: DB, staff: Payer, body: PaidIn, key: Key = None):
    return _bank_action(db, staff, key, "payout_bank_paid", payout_id, body.model_dump(),
                        lambda db, ident: earnings.mark_bank_paid(db, ident, body.reference))  # fmt: skip


@router.post("/payouts/{payout_id}/failed")
def failed(payout_id: str, db: DB, staff: Payer, body: FailedIn, key: Key = None):
    return _bank_action(db, staff, key, "payout_bank_failed", payout_id, body.model_dump(),
                        lambda db, ident: earnings.mark_bank_failed(db, ident))  # fmt: skip


@router.post("/payouts/{payout_id}/correct")
def correct(payout_id: str, db: DB, staff: Payer, body: CorrectIn, key: Key = None):
    """A wrong UTR (give the right one), or the wrong row marked as paid (leave it empty)."""
    return _bank_action(db, staff, key, "payout_bank_correct", payout_id, body.model_dump(),
                        lambda db, ident: earnings.correct_bank_reference(db, ident, body.reference))  # fmt: skip


def _bank_file(db, staff: User, rows: list[Payout]) -> Response:
    """An XLSX with every cell but the amount typed as text: account numbers keep their zeros and all their digits,
    and nothing a person typed can run as a formula. Never an empty file."""
    found = earnings.bank_file_rows(db, rows)
    if not found:
        booked = any(p.status == "paid" and not earnings.net_paise(p) for p in rows)
        raise HTTPException(409, "onlyTaxBooked" if booked else "nothingToExport")
    sheet = [["payout_id", "account_name", "account_number", "ifsc", "upi", "amount_rupees"]]
    for p, bank in found:
        money_billing.audit(db, staff.id, "astrologer_bank_read", p.astrologer_id)
        net = earnings.net_paise(p)
        sheet.append([p.id, bank["account_name"], bank["account_number"], bank["ifsc"], bank["upi"],
                      xlsx.Amount(f"{net // 100}.{net % 100:02d}")])  # fmt: skip
    db.commit()
    return Response(xlsx.book(sheet), media_type=xlsx.MEDIA_TYPE,
                    headers={"Content-Disposition": "attachment; filename=bank-payouts.xlsx"})  # fmt: skip


@router.post("/payouts/bank-export")
def bank_export(db: DB, staff: Payer, key: Key = None):
    """The transfers to make; the payouts move to `processing`. The same request key gives the same list."""

    def work() -> dict:
        made = earnings.export_bank(db, staff.id)
        if not made:
            raise HTTPException(409, "nothingToExport")
        ids = [p.id for p in made]
        money_billing.audit(db, staff.id, "payout_bank_export", "", after=ids,
                            amount=sum(p.amount_paise for p in made))  # fmt: skip
        return {"payout_ids": ids}

    ids = core.idempotent(db, staff.id, "payout_bank_export", key, {}, work)["payout_ids"]
    return _bank_file(db, staff, [db.get(Payout, i, populate_existing=True) for i in ids])


@router.post("/payouts/bank-export/again")
def bank_export_again(db: DB, staff: Payer):
    """The file again, for every exported transfer not yet marked paid or refused (a lost download)."""
    query = select(Payout).where(Payout.method == "bank", Payout.status == "processing", Payout.user_id != staff.id)
    rows = list(db.scalars(query.order_by(Payout.id)))
    money_billing.audit(db, staff.id, "payout_bank_export_again", "", after=[p.id for p in rows])
    return _bank_file(db, staff, rows)


def _details_version(a: Astrologer) -> str:
    """Changes with every change of the bank details or PAN."""
    return keyed_hash("bank:" + json.dumps([a.bank_enc, a.pan_enc]))[:32]


@router.get("/bank-accounts")
def bank_accounts(db: DB, staff: Payer):
    query = select(Astrologer).where(Astrologer.bank_enc.is_not(None)).order_by(Astrologer.kyc_status, Astrologer.id)
    money_billing.audit(db, staff.id, "bank_accounts_read", "")
    db.commit()
    return {"enabled": get_settings().bank_payouts_enabled,
            "items": [{"astrologer_id": a.id, "name": a.display_name, "kyc_status": a.kyc_status}
                      for a in db.scalars(query)]}  # fmt: skip


@router.get("/bank-accounts/{astrologer_id}")
def bank_account(astrologer_id: str, db: DB, staff: Payer):
    a = _astrologer(db, astrologer_id)
    if not a.bank_enc:
        raise HTTPException(404, "not found")
    money_billing.audit(db, staff.id, "astrologer_bank_read", a.id)
    db.commit()
    return {**decrypt(a.bank_enc), "pan": decrypt(a.pan_enc) if a.pan_enc else "", "kyc_status": a.kyc_status,
            "version": _details_version(a)}  # fmt: skip


@router.post("/bank-accounts/{astrologer_id}/verify")
def verify_bank(astrologer_id: str, db: DB, staff: Payer, body: VerifyIn):
    """`version` names the details that were looked at: a change since then is not verified by this."""
    a = _astrologer(db, astrologer_id)
    _not_party(staff, a.user_id)
    if not a.bank_enc:
        raise HTTPException(404, "not found")
    if body.version != _details_version(a):
        raise HTTPException(409, "bankChanged")
    if a.kyc_status != "verified":
        a.kyc_status = "verified"
        sync_puja_partner(db, a.partner)
        money_billing.audit(db, staff.id, "astrologer_bank_verify", a.id, after=body.version)
        db.commit()
    return {"kyc_status": a.kyc_status}


@router.put("/consult/settings")
def put_settings(db: DB, staff: Owner, body: SettingsIn):
    try:
        value = SETTINGS[body.key].validate_python(body.value, strict=True)
    except ValidationError as error:
        raise HTTPException(422, "badSetting") from error
    if isinstance(value, BaseModel):
        value = value.model_dump(exclude_none=True)
    money_billing.set_setting(db, staff.id, PREFIX + body.key, value)
    db.commit()
    return {body.key: consult(db)[body.key]}
