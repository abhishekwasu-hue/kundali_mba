"""Sessions as both sides see them. Ending, history, disputes and reports are never switched off by a flag."""

from datetime import timedelta
from typing import Literal

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import or_, select, update
from sqlalchemy.exc import IntegrityError

from backend.app import heavy as load
from backend.app.consult import appointments, billing, calls, chat, earnings, preview
from backend.app.consult.common import Id, adult, blocked_between, iso, my_astrologer, participant
from backend.app.consult.config import consult
from backend.app.consult.models import (
    OPEN_STATES,
    Appointment,
    Astrologer,
    AstrologerNote,
    AstrologerRate,
    Block,
    ConsultSession,
    Dispute,
    Review,
    SessionConsent,
    SessionPreviewConsent,
    SessionSummary,
)
from backend.app.consult.onboarding import clean_public_text
from backend.app.db import Profile
from backend.app.deps import DB, Me, write_limit
from backend.app.flags import enabled
from backend.app.free import engine_call, heavy, today_ist
from backend.app.money import billing as money_billing
from backend.app.money import core
from backend.app.money.routes import Key, Platform
from backend.app.notify import notify
from backend.app.part1 import build_part1, focus_breakdown
from backend.app.partners.config import partners_config
from backend.app.schemas import BirthData, QuestionIn
from backend.app.security import decrypt, encrypt, new_id
from backend.app.service import compute
from backend.app.trust import guard
from backend.narrator import depth_section
from backend.narrator.schema import Lang
from backend.realtime.bus import publish_events

router = APIRouter(prefix="/api/v1", tags=["E"])
selling = [write_limit]  # the switch of the session's type is checked inside


class SessionIn(BaseModel):
    astrologer_id: Id
    type: Literal["chat", "voice", "video"] = "chat"
    platform: Platform
    profile_id: Id | None = None
    share_consent: bool = False
    preview_consent: str | None = Field(None, max_length=8)  # the version of the notice that was agreed to
    questions: list[QuestionIn] = Field([], max_length=10)
    rate_paise: int | None = Field(None, ge=0)  # the rate the client was shown: refused if it is no longer that
    intro: bool = False  # a first session at the intro price (PROMPT 17 A3)


class TextIn(BaseModel):
    text: str = Field(min_length=1, max_length=4000)


class MessageIn(BaseModel):
    client_id: str = Field(min_length=1, max_length=40)
    text: str = Field(min_length=1, max_length=chat.MAX_TEXT)


class ReviewIn(BaseModel):
    stars: int = Field(ge=1, le=5)
    text: str = Field("", max_length=1000)


class ReasonIn(BaseModel):
    reason: str = Field(min_length=3, max_length=500)


class BlockIn(BaseModel):
    session_id: Id | None = None
    astrologer_id: Id | None = None


def withdraw_consents(db, session_ids) -> None:
    """A block or a suspension takes back every chart and preview shared in these sessions."""
    for model in (SessionConsent, SessionPreviewConsent):
        db.execute(update(model).where(model.session_id.in_(session_ids), model.withdrawn_at.is_(None))
                   .values(withdrawn_at=billing.clock()))  # fmt: skip


def done(db) -> None:
    """Commit, then tell the connected clients."""
    db.commit()
    publish_events(billing.take_events(db))


def view(db, s: ConsultSession, side: str) -> dict:
    a = db.get(Astrologer, s.astrologer_id)
    seconds, paise = (s.billed_seconds, s.cost_paise)
    if s.state in ("active", "paused"):
        seconds, paise = billing.running_cost(s, billing.clock())
    summary = db.get(SessionSummary, s.id)
    dispute = db.scalar(select(Dispute).where(Dispute.session_id == s.id))
    review = db.scalar(select(Review).where(Review.session_id == s.id))
    consent = db.get(SessionConsent, s.id)
    previewed = db.get(SessionPreviewConsent, s.id)
    return {
        "id": s.id, "astrologer_id": s.astrologer_id, "astrologer_name": a.display_name, "ai": a.is_ai,
        "as": side, "type": s.type,
        "state": s.state, "rate_paise": s.rate_paise, "billing_unit": s.billing_unit, "hold_paise": s.hold_paise,
        "billed_seconds": seconds, "cost_paise": paise, "refunded_paise": s.refunded_paise,
        "ends_by": iso(s.end_by), "extension_minutes": s.ext_minutes if s.state in OPEN_STATES else 0,
        "intro": s.intro, "intro_minutes": partners_config()["intro"]["minutes"] if s.intro else None,
        "shared_profile": bool(consent and consent.withdrawn_at is None), "end_reason": s.end_reason or None,
        "preview_shared": bool(s.state == "requested" and previewed and previewed.withdrawn_at is None),
        "created_at": iso(s.created_at), "started_at": iso(s.started_at), "ended_at": iso(s.ended_at),
        "summary": decrypt(summary.text_enc) if summary else None,
        "dispute": {"status": dispute.status, "refund_paise": dispute.refund_paise} if dispute else None,
        "review": {"id": review.id, "stars": review.stars, "status": review.status} if review else None,
    }  # fmt: skip


@router.post("/sessions", status_code=201, dependencies=selling)
def request_session(db: DB, me: Me, body: SessionIn, key: Key = None):
    adult(me)
    calls.require_type(db, body.type)
    if body.preview_consent not in (None, preview.NOTICE_VERSION):
        raise HTTPException(422, "previewNoticeOutdated")

    def work() -> dict:
        billing.require_route(db, body.platform)
        a = db.get(Astrologer, body.astrologer_id)
        rate = db.get(AstrologerRate, (body.astrologer_id, body.type))
        if a is None or rate is None or a.status != "approved" or a.user_id == me.id \
                or blocked_between(db, me.id, a.user_id):  # fmt: skip
            raise HTTPException(404, "not found")
        if not a.online:
            raise HTTPException(409, "astrologerOffline")
        if body.rate_paise not in (None, rate.paise_per_minute):
            raise HTTPException(409, "priceChanged")
        s = ConsultSession(id=new_id(), user_id=me.id, astrologer_id=a.id, type=body.type, platform=body.platform,
                           rate_paise=rate.paise_per_minute,
                           questions_enc=encrypt([q.model_dump() for q in body.questions]))  # fmt: skip
        if body.profile_id:
            profile = db.get(Profile, body.profile_id)
            if profile is None or profile.user_id != me.id:
                raise HTTPException(404, "not found")
            if not body.share_consent:
                raise HTTPException(422, "shareConsentNeeded")
        if body.intro:
            if not enabled(db, "area_marketplace"):
                raise HTTPException(404, "featureOff")
            billing.take_intro(db, s, billing.clock())
        try:
            billing.request(db, s, billing.clock())
        except IntegrityError as error:
            raise HTTPException(409, "sessionBusy") from error
        if body.profile_id:
            db.add(SessionConsent(session_id=s.id, user_id=me.id, profile_id=body.profile_id))
        if body.preview_consent:
            db.add(SessionPreviewConsent(session_id=s.id, user_id=me.id, profile_id=body.profile_id,
                                         version=body.preview_consent, given_at=billing.clock()))  # fmt: skip
        guard.screen_questions(db, me.id, [q.text for q in body.questions], s.id)
        notify(db, a.user_id, "consultations", "consultRequest", {"session_id": s.id})
        db.flush()
        return {"session_id": s.id}

    session_id = core.idempotent(db, me.id, "consult_session", key, body.model_dump(), work)["session_id"]
    return view(db, db.get(ConsultSession, session_id), "user")


@router.get("/sessions")
def sessions(db: DB, me: Me, cursor: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100)):
    mine = select(Astrologer.id).where(Astrologer.user_id == me.id)
    query = select(ConsultSession).where(or_(ConsultSession.user_id == me.id, ConsultSession.astrologer_id.in_(mine)))
    rows = db.scalars(query.order_by(ConsultSession.created_at.desc(), ConsultSession.id)
                      .offset(cursor).limit(limit + 1)).all()  # fmt: skip
    return {"items": [view(db, s, "user" if s.user_id == me.id else "astrologer") for s in rows[:limit]],
            "next_cursor": cursor + limit if len(rows) > limit else None}  # fmt: skip


@router.get("/sessions/{session_id}")
def session_detail(session_id: str, db: DB, me: Me):
    return view(db, *participant(db, session_id, me))


def _transition(db, me, session_id: str, side_needed: str | None):
    _, side = participant(db, session_id, me)
    if side_needed and side != side_needed:
        raise HTTPException(403, "forbidden")
    return billing.locked(db, session_id), side


@router.post("/sessions/{session_id}/accept", dependencies=selling)
def accept(session_id: str, db: DB, me: Me):
    s, side = _transition(db, adult(me), session_id, "astrologer")
    a = db.get(Astrologer, s.astrologer_id)
    if a.status != "approved" or a.kyc_status != "verified":
        raise HTTPException(409, "notApproved")
    calls.require_type(db, s.type)
    billing.accept(db, s, billing.clock())
    done(db)
    return view(db, s, side)


@router.post("/sessions/{session_id}/decline", dependencies=[write_limit])
def decline(session_id: str, db: DB, me: Me):
    s, side = _transition(db, me, session_id, "astrologer")
    billing.decline(db, s, billing.clock())
    done(db)
    return view(db, s, side)


@router.post("/sessions/{session_id}/end")
def end(session_id: str, db: DB, me: Me):
    s, side = _transition(db, me, session_id, None)
    reason = "cancelled" if s.state == "requested" else f"{side}Ended"
    billing.end(db, s, reason, billing.clock(), by=side)
    done(db)
    return view(db, s, side)


@router.delete("/sessions/{session_id}/consent", status_code=204)
def withdraw_consent(session_id: str, db: DB, me: Me):
    s, side = participant(db, session_id, me)
    row = db.get(SessionConsent, s.id)
    if side != "user" or row is None:
        raise HTTPException(404, "not found")
    row.withdrawn_at = row.withdrawn_at or billing.clock()
    db.commit()


@router.delete("/sessions/{session_id}/preview-consent", status_code=204)
def withdraw_preview_consent(session_id: str, db: DB, me: Me):
    s, side = participant(db, session_id, me)
    row = db.get(SessionPreviewConsent, s.id)
    if side != "user" or row is None:
        raise HTTPException(404, "not found")
    row.withdrawn_at = row.withdrawn_at or billing.clock()
    db.commit()


@router.get("/sessions/{session_id}/preview")
def request_preview(session_id: str, db: DB, me: Me):
    """For the requested astrologer while the request waits: the question and a kundli summary, under consent."""
    s, side = participant(db, session_id, me)
    a = db.get(Astrologer, s.astrologer_id)
    waited = billing.clock() - s.created_at
    if side != "astrologer" or s.state != "requested" or a.status != "approved" \
            or waited > timedelta(seconds=consult(db)["request_timeout_seconds"]) \
            or blocked_between(db, s.user_id, me.id):  # fmt: skip
        raise HTTPException(403, "forbidden")
    row = db.get(SessionPreviewConsent, s.id)
    if row is None or row.withdrawn_at is not None:
        return {"shared": False, "questions": [], "summary": None}
    # the words to hide come from every profile of the client, whether or not a chart is shared
    words, shared = [], {}
    for profile in db.scalars(select(Profile).where(Profile.user_id == s.user_id)):
        data = shared[profile.id] = decrypt(profile.data_enc)
        words += data["name"].split()
        words += [w for part in data["birth"].get("place_name", "").split(",") for w in (part.strip(), *part.split())]
    summary = None
    chart_consent = db.get(SessionConsent, s.id)
    data = shared.get(row.profile_id)
    if data and chart_consent and chart_consent.withdrawn_at is None:
        heavy(me.id)
        with load.calculation(db):
            chart, transits, report = engine_call(compute, BirthData(**data["birth"]), today_ist())
        summary = preview.summary(build_part1(chart, transits, report, "en")["header"])
    asked = decrypt(s.questions_enc) if s.questions_enc else []
    money_billing.audit(db, me.id, "preview_read", s.id)
    db.commit()
    return {"shared": True, "summary": summary,
            "questions": [preview.question(q["text"], q.get("category", "other"), tuple(words)) for q in asked]}


@router.get("/sessions/{session_id}/messages")
def messages(session_id: str, db: DB, me: Me, cursor: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=100)):
    s, side = participant(db, session_id, me)
    items = chat.history(db, s.id, cursor, limit, side=side)
    return {"items": items, "next_cursor": items[-1]["seq"] if len(items) == limit else None}


@router.post("/sessions/{session_id}/messages", status_code=201)
def post_message(session_id: str, db: DB, me: Me, body: MessageIn):
    """The same as sending over the WebSocket, for a client whose socket is down."""
    _, side = participant(db, session_id, me)
    at = billing.clock()
    billing.presence(db, billing.locked(db, session_id), side, True, at)  # a message is a sign of life
    message = chat.send(db, session_id, side, body.client_id, body.text, at)
    done(db)
    publish_events([(session_id, message)])
    return message


def _window_open(db, s: ConsultSession) -> bool:
    if s.state in ("accepted", "active", "paused"):
        return True
    minutes = consult(db)["summary_window_minutes"]
    return bool(s.started_at and s.ended_at and billing.clock() - s.ended_at <= timedelta(minutes=minutes))


@router.get("/sessions/{session_id}/workspace")
def workspace(session_id: str, db: DB, me: Me, lang: Lang = "en"):
    """The shared chart with the engine's findings, for the astrologer of the session, while consent stands."""
    s, side = participant(db, session_id, me)
    consent = db.get(SessionConsent, s.id)
    a = db.get(Astrologer, s.astrologer_id)
    if side != "astrologer" or not _window_open(db, s) or a.status != "approved" \
            or blocked_between(db, s.user_id, me.id):  # fmt: skip
        raise HTTPException(403, "forbidden")
    questions = decrypt(s.questions_enc) if s.questions_enc else []
    if consent is None or consent.withdrawn_at is not None:
        return {"shared": False, "questions": questions}
    profile = db.get(Profile, consent.profile_id)
    if profile is None or profile.user_id != s.user_id:
        return {"shared": False, "questions": questions}
    heavy(me.id)
    data = decrypt(profile.data_enc)
    with load.calculation(db):
        chart, transits, report = engine_call(compute, BirthData(**data["birth"]), today_ist())
    return {
        "shared": True, "name": data["name"], "gender": data.get("gender"), "birth": data["birth"],
        "karma": data.get("karma"), "questions": questions + data.get("questions", []),
        "chart": build_part1(chart, transits, report, lang), "findings": report.model_dump(mode="json"),
        "focus_scores": focus_breakdown(report, lang),
        "strength_factors": depth_section.strength_factors(chart, lang),
        "jaimini_unverified": depth_section.unverified_jaimini(chart, today_ist(), lang),
    }  # fmt: skip


@router.put("/sessions/{session_id}/notes", dependencies=[write_limit])
def put_notes(session_id: str, db: DB, me: Me, body: TextIn):
    """Private to the astrologer."""
    s, side = participant(db, session_id, me)
    if side != "astrologer":
        raise HTTPException(403, "forbidden")
    row = db.get(AstrologerNote, s.id)
    if row is None:
        row = AstrologerNote(session_id=s.id, user_id=me.id, client_id=s.user_id)
        db.add(row)
    row.text_enc, row.updated_at = encrypt(body.text), billing.clock()
    row.delete_after = billing.clock() + timedelta(days=consult(db)["retention_days"])
    db.commit()
    return {"ok": True}


@router.get("/sessions/{session_id}/notes")
def get_notes(session_id: str, db: DB, me: Me):
    s, side = participant(db, session_id, me)
    if side != "astrologer":
        raise HTTPException(403, "forbidden")
    row = db.get(AstrologerNote, s.id)
    return {"text": decrypt(row.text_enc) if row else ""}


@router.post("/sessions/{session_id}/summary", status_code=201, dependencies=[write_limit])
def summary(session_id: str, db: DB, me: Me, body: TextIn):
    s, side = participant(db, session_id, me)
    if side != "astrologer":
        raise HTTPException(403, "forbidden")
    if s.state in OPEN_STATES or not _window_open(db, s):
        raise HTTPException(409, "summaryNotAllowed")
    if guard.screen_partner_text(db, s.id, body.text).hold:
        raise HTTPException(422, "contentNotAllowed")
    row = db.get(SessionSummary, s.id)
    if row is None:
        row = SessionSummary(session_id=s.id, user_id=s.user_id)
        db.add(row)
    row.text_enc = encrypt(body.text)
    row.delete_after = s.ended_at + timedelta(days=consult(db)["retention_days"])
    chat.flag(db, s, "astrologer", body.text)
    notify(db, s.user_id, "consultations", "summaryReady", {"session_id": s.id})
    db.commit()
    return {"ok": True}


@router.post("/sessions/{session_id}/review", status_code=201, dependencies=[write_limit])
def review(session_id: str, db: DB, me: Me, body: ReviewIn):
    """One per paid session, shown after a moderator has read it."""
    s, side = participant(db, session_id, me)
    if side != "user" or s.state in OPEN_STATES or not s.cost_paise:
        raise HTTPException(409, "reviewNotAllowed")
    row = Review(id=new_id(), session_id=s.id, user_id=me.id, astrologer_id=s.astrologer_id, stars=body.stars,
                 text_enc=encrypt(body.text))  # fmt: skip
    db.add(row)
    try:
        db.flush()
    except IntegrityError as error:
        raise HTTPException(409, "alreadyReviewed") from error
    chat.flag(db, s, "user", body.text)
    db.commit()
    return {"id": row.id, "status": row.status}


@router.post("/reviews/{review_id}/reply", dependencies=[write_limit])
def reply(review_id: str, db: DB, me: Me, body: TextIn):
    a = my_astrologer(db, me)
    row = db.get(Review, review_id, with_for_update=True, populate_existing=True)
    if row is None or row.astrologer_id != a.id or row.status != "published":
        raise HTTPException(404, "not found")
    if row.reply_enc:
        raise HTTPException(409, "alreadyReplied")
    if len(body.text) > 1000:
        raise HTTPException(422, "contentNotAllowed")
    clean_public_text(body.text)
    s = db.get(ConsultSession, row.session_id)
    if guard.screen_partner_text(db, s.id, body.text).hold:
        raise HTTPException(422, "contentNotAllowed")
    chat.flag(db, s, "astrologer", body.text)
    row.reply_enc = encrypt(body.text)
    db.commit()
    return {"ok": True}


@router.post("/sessions/{session_id}/report", status_code=201, dependencies=[write_limit])
def report(session_id: str, db: DB, me: Me, body: ReasonIn):
    s, side = participant(db, session_id, me)
    chat.flag(db, s, "astrologer" if side == "user" else "user", body.reason, source="report")
    db.commit()
    return {"ok": True}


@router.post("/sessions/{session_id}/dispute", status_code=201, dependencies=[write_limit])
def dispute(session_id: str, db: DB, me: Me, body: ReasonIn):
    s, _ = _transition(db, adult(me), session_id, "user")
    row = earnings.open_dispute(db, s, body.reason, billing.clock())
    db.commit()
    return {"id": row.id, "status": row.status}


def _block_target(db, me, body: BlockIn) -> str:
    if body.session_id:
        s, side = participant(db, body.session_id, me)
        return db.get(Astrologer, s.astrologer_id).user_id if side == "user" else s.user_id
    a = db.get(Astrologer, body.astrologer_id or "")
    if a is None:
        raise HTTPException(404, "not found")
    return a.user_id


@router.post("/blocks", status_code=201, dependencies=[write_limit])
def block(db: DB, me: Me, body: BlockIn):
    """Neither side finds or reaches the other afterwards; a running session between them ends."""
    other = _block_target(db, me, body)
    if other == me.id:
        raise HTTPException(409, "notYourself")
    if db.get(Block, (me.id, other)) is None:
        db.add(Block(user_id=me.id, blocked_user_id=other))
    theirs = select(Astrologer.id).where(Astrologer.user_id.in_((me.id, other)))
    appointments.cancel_between(db, billing.clock(), me.id, Appointment.user_id.in_((me.id, other)),
                                Appointment.astrologer_id.in_(theirs))  # fmt: skip
    between = select(ConsultSession.id).join(Astrologer, Astrologer.id == ConsultSession.astrologer_id).where(
        or_((ConsultSession.user_id == me.id) & (Astrologer.user_id == other),
            (ConsultSession.user_id == other) & (Astrologer.user_id == me.id)))  # fmt: skip
    withdraw_consents(db, between)
    pairs = select(ConsultSession.id).join(Astrologer, Astrologer.id == ConsultSession.astrologer_id).where(
        ConsultSession.state.in_(OPEN_STATES),
        or_((ConsultSession.user_id == me.id) & (Astrologer.user_id == other),
            (ConsultSession.user_id == other) & (Astrologer.user_id == me.id)))  # fmt: skip
    for session_id in db.scalars(pairs).all():
        s = billing.locked(db, session_id)
        billing.end(db, s, "blocked", billing.clock(), by="user" if s.user_id == me.id else "astrologer")
    done(db)
    return {"ok": True}


@router.delete("/blocks", status_code=204)
def unblock(db: DB, me: Me, session_id: str | None = Query(None, max_length=32),
            astrologer_id: str | None = Query(None, max_length=32)):  # fmt: skip
    row = db.get(Block, (me.id, _block_target(db, me, BlockIn(session_id=session_id, astrologer_id=astrologer_id))))
    if row:
        db.delete(row)
        db.commit()


