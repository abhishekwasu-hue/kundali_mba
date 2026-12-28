"""Subscription, settings, consents, family, questions, inbox message pages, deletion. Owner: agent D.

The routes of a module that is off answer featureOff, except those by which a person takes something back: removing
a member, a member's own answer, and deletion."""

from datetime import UTC, datetime
from typing import Annotated, Literal

from fastapi import APIRouter, Header, HTTPException, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy import and_, or_, select

from backend.app.consult.models import Astrologer
from backend.app.db import User, now
from backend.app.deps import DB, Me, Recent, client_of, require, throttle, write_limit
from backend.app.flags import feature
from backend.app.money import billing
from backend.app.security import decrypt
from backend.narrator.schema import Lang
from backend.updates import contract, subscription
from backend.updates.models import UpdateMessage, WrittenQuestion

router = APIRouter(prefix="/api/v1", tags=["updates"])
ON = [feature("subscriptions")]
WRITE = [feature("subscriptions"), write_limit]
Topic = Literal[contract.TOPICS]
Channel = Literal[contract.CHANNELS]
Key = Annotated[str | None, Header(alias="Idempotency-Key")]
SHOWN = ("queued", "sent")  # a planned or held message is not the reader's yet
Reviewer = Annotated[User, require("astrologer", "consult.serve")]
Manager = Annotated[User, require("admin", "updates.manage")]


class SettingsIn(BaseModel):
    topics: list[Topic] = []
    channels: list[Channel] = ["app"]
    lang: Lang | None = None
    max_per_month: int = Field(4, ge=1, le=4)
    mercury_station: bool = False
    paused_until: datetime | None = None


class PauseIn(BaseModel):
    days: int = Field(30, ge=0, le=30)


class MemberIn(BaseModel):
    permission: bool
    is_minor: bool
    contact: str = Field("", max_length=254)
    parent_name: str = Field("", max_length=100)
    parent_relation: Literal["", "mother", "father", "guardian"] = ""


class InviteIn(BaseModel):
    consent: bool
    version: str = Field("", max_length=32)
    code: str = Field("", max_length=6)


class AskIn(BaseModel):
    text: str = Field(min_length=3, max_length=500)
    profile_id: str | None = Field(None, max_length=32)


class AnswerIn(BaseModel):
    answer: str = Field(min_length=3, max_length=8000)


class ReviewerIn(BaseModel):
    astrologer_id: str | None = Field(None, max_length=32)


@router.get("/updates/subscription", dependencies=ON)
def get_subscription(db: DB, me: Me):
    return subscription.view(db, me)


@router.post("/updates/sample", status_code=201, dependencies=WRITE)
def sample(db: DB, me: Me):
    result = subscription.start_sample(db, me)
    db.commit()
    return result


@router.post("/updates/renewal/skip", dependencies=[write_limit])
def skip(db: DB, me: Me):
    return subscription.skip_renewal(db, me)


@router.get("/updates/settings", dependencies=ON)
def get_preferences(db: DB, me: Me):
    return subscription.settings_view(db, me.id)


@router.put("/updates/settings", dependencies=WRITE)
def put_preferences(db: DB, me: Me, body: SettingsIn):
    values = body.model_dump()
    if body.paused_until and body.paused_until.tzinfo:
        values["paused_until"] = body.paused_until.astimezone(UTC).replace(tzinfo=None)
    result = subscription.save_settings(db, me, values)
    db.commit()
    return result


@router.post("/updates/pause", dependencies=WRITE)
def pause(db: DB, me: Me, body: PauseIn):
    result = subscription.pause(db, me, body.days)
    db.commit()
    return result


@router.get("/updates/notice", dependencies=ON)
def get_notice(lang: Lang = "en"):
    return subscription.notice(lang)


@router.get("/updates/family", dependencies=ON)
def get_family(db: DB, me: Me):
    return {"items": subscription.family(db, me.id)}


@router.put("/updates/family/{profile_id}", dependencies=WRITE)
def put_member(profile_id: str, db: DB, me: Me, body: MemberIn):
    result = subscription.set_member(db, me, profile_id, **body.model_dump())
    db.commit()
    return result


@router.delete("/updates/family/{profile_id}", status_code=204, dependencies=[write_limit])
def delete_member(profile_id: str, db: DB, me: Me):
    subscription.remove_member(db, me, profile_id)
    db.commit()


@router.post("/updates/invites/{token}")
def answer_invite(token: str, request: Request, db: DB, body: InviteIn):
    """No sign-in: the member need not have an account. The link, and for consent a code sent to them, is the
    proof."""
    throttle(request, "invite", 30)
    result = subscription.answer_invite(db, token, body.consent, body.version, body.code, client_of(request))
    db.commit()
    return {"status": result["status"]}


@router.get("/updates/invites/{token}")
def get_invite(token: str, request: Request, db: DB):
    throttle(request, "invite", 30)
    return subscription.invitation(db, token)


@router.post("/updates/invites/{token}/code", status_code=202)
def invite_code(token: str, request: Request, db: DB):
    throttle(request, "invite-code", 10)
    subscription.invite_code(db, token, client_of(request))
    return {"sent": True}


@router.get("/updates/questions", dependencies=ON)
def list_questions(db: DB, me: Me):
    rows = db.scalars(select(WrittenQuestion).where(WrittenQuestion.user_id == me.id)
                      .order_by(WrittenQuestion.created_at.desc()).limit(50))  # fmt: skip
    return {"quota": subscription.quota_of(db, me.id), "used": subscription.used_questions(db, me.id),
            "items": [subscription.question_view(r) for r in rows]}  # fmt: skip


@router.post("/updates/questions", dependencies=WRITE)
def ask(db: DB, me: Me, body: AskIn, key: Key = None):
    if not key or len(key) > 64:
        raise HTTPException(400, "idempotencyKeyNeeded")
    user_id = me.id
    outcome, reply, row = subscription.answer_question(db, user_id, body.text, profile_id=body.profile_id, key=key,
                                                       channel="app")  # fmt: skip
    errors = {"noPlan": (403, "noPlan"), "noConsent": (422, "needConsent"), "noProfile": (404, "not found"),
              "quota": (429, "questionQuota")}  # fmt: skip
    if outcome in errors:
        raise HTTPException(*errors[outcome])
    item = subscription.question_view(row) if row else {
        "id": None, "question": body.text, "answer": reply, "status": outcome, "answered_by": "engine",
        "created_at": None}  # fmt: skip
    return {**item, "reply": reply, "quota": subscription.quota_of(db, user_id),
            "used": subscription.used_questions(db, user_id)}  # fmt: skip


def _message(row: UpdateMessage) -> dict:
    data = decrypt(row.data_enc)
    return {"id": row.id, "profile_id": row.profile_id, "kind": row.kind, "title": data["title"],
            "send_on": row.send_on.isoformat(), "read_at": row.read_at.isoformat() + "Z" if row.read_at else None}


@router.get("/updates/messages", dependencies=ON)
def list_messages(db: DB, me: Me, cursor: str | None = Query(None, max_length=32),
                  limit: int = Query(30, ge=1, le=100)):  # fmt: skip
    m = UpdateMessage
    query = select(m).where(m.user_id == me.id, m.status.in_(SHOWN))
    if cursor:
        last = db.get(m, cursor)
        if last is None or last.user_id != me.id:
            raise HTTPException(404, "not found")
        query = query.where(or_(m.send_on < last.send_on, and_(m.send_on == last.send_on, m.id < last.id)))
    rows = list(db.scalars(query.order_by(m.send_on.desc(), m.id.desc()).limit(limit + 1)))
    return {"items": [_message(r) for r in rows[:limit]],
            "next_cursor": rows[limit - 1].id if len(rows) > limit else None}  # fmt: skip


@router.get("/updates/messages/{message_id}", dependencies=ON)
def get_message(message_id: str, db: DB, me: Me):
    row = db.get(UpdateMessage, message_id)
    if row is None or row.user_id != me.id or row.status not in SHOWN:
        raise HTTPException(404, "not found")
    row.read_at = row.read_at or now()
    db.commit()
    return {**decrypt(row.data_enc), "id": row.id, "profile_id": row.profile_id}


@router.post("/updates/delete-data", status_code=202, dependencies=[write_limit])
def delete_data(db: DB, me: Recent):
    result = subscription.request_deletion(db, me)
    db.commit()
    return result


@router.delete("/updates/delete-data", status_code=204, dependencies=[write_limit])
def keep_data(db: DB, me: Me):
    subscription.cancel_deletion(db, me)
    db.commit()


# -- the astrologer's review (S5.2) ------------------------------------------------------------------------


def _astrologer(db: DB, me) -> Astrologer:
    row = db.scalars(select(Astrologer).where(Astrologer.user_id == me.id, Astrologer.status == "approved")).first()
    if row is None:
        raise HTTPException(403, "forbidden")
    return row


@router.get("/astrologer/updates/questions")
def review_queue(db: DB, me: Reviewer):
    rows = db.scalars(select(WrittenQuestion).where(
        WrittenQuestion.astrologer_id == _astrologer(db, me).id, WrittenQuestion.status == "queued_review",
        WrittenQuestion.data_enc.is_not(None)).order_by(WrittenQuestion.created_at).limit(50))  # fmt: skip
    return {"items": [subscription.question_view(r) for r in rows]}


@router.post("/astrologer/updates/questions/{question_id}", dependencies=[write_limit])
def review(question_id: str, db: DB, body: AnswerIn, me: Reviewer):
    result = subscription.review_answer(db, _astrologer(db, me).id, question_id, body.answer)
    db.commit()
    return result


@router.put("/admin/updates/reviewer")
def set_reviewer(db: DB, body: ReviewerIn, staff: Manager):
    if body.astrologer_id:
        row = db.get(Astrologer, body.astrologer_id)
        if row is None or row.status != "approved":
            raise HTTPException(404, "not found")
        billing.set_setting(db, staff.id, subscription.REVIEWER_KEY, body.astrologer_id)
    else:
        billing.clear_setting(db, staff.id, subscription.REVIEWER_KEY)
    db.commit()
    return {"astrologer_id": body.astrologer_id}
