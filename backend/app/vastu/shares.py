"""A property shown to a Vastu expert inside a consultation session, under the client's consent for that session,
and what the expert writes back. Billing, moderation and refunds are those of the session."""

from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException

from backend.app import notices
from backend.app.consult import billing, chat, moderation
from backend.app.consult.common import adult, blocked_between, participant
from backend.app.consult.config import consult
from backend.app.consult.models import OPEN_STATES, Astrologer, ConsultSession
from backend.app.db import User, now
from backend.app.deps import DB, Me, write_limit
from backend.app.flags import any_feature, feature
from backend.app.notify import notify
from backend.app.security import decrypt, encrypt
from backend.app.vastu import content, routes
from backend.app.vastu.models import VastuShare
from backend.app.vastu.schemas import NotesIn, ShareIn
from backend.narrator.schema import Lang
from backend.narrator.validator import vastu_problems

SKILL = "vastu"
MAX_NOTES = 20
SHARED_FIELDS = ("type", "name", "place_name", "year", "floor", "entrance_facing")  # no address, no coordinates
selling = [feature("vastu"), feature("vastu_experts"), any_feature("consult_chat", "consult_voice", "consult_video")]

router = APIRouter(prefix="/api/v1/vastu", tags=["V"], dependencies=[Depends(routes.account)])


@router.post("/properties/{property_id}/share", status_code=201, dependencies=[*selling, write_limit])
def share(property_id: str, db: DB, me: Me, body: ShareIn):
    adult(me)
    row = routes.writable(db, me, property_id)
    s = db.get(ConsultSession, body.session_id)
    if s is None or s.user_id != me.id:
        raise HTTPException(404, "not found")
    if s.state not in OPEN_STATES:
        raise HTTPException(409, "vastuSessionClosed")
    expert = db.get(Astrologer, s.astrologer_id)
    if f",{SKILL}," not in expert.skills or expert.status != "approved" or blocked_between(db, me.id, expert.user_id):
        raise HTTPException(409, "vastuExpertNeeded")
    if not body.consent:
        raise HTTPException(422, "needConsent")
    held = db.get(VastuShare, s.id)
    if held is not None and held.property_id != row.id:
        raise HTTPException(409, "vastuAlreadyShared")
    floor, plan = routes.chosen_plan(db, row, None)
    found, summary = routes.evaluation(db, plan)
    data = decrypt(row.data_enc)
    snapshot = {
        "property": {k: data.get(k) for k in SHARED_FIELDS}, "floor": floor, "plan": plan, "checks": found,
        "summary": summary, "compass": routes.latest_compass(db, row),
    }  # fmt: skip
    if held is None:
        held = VastuShare(session_id=s.id, property_id=row.id, user_id=me.id, astrologer_id=expert.id)
        db.add(held)
    held.snapshot_enc, held.consented_at, held.withdrawn_at = encrypt(snapshot), now(), None
    db.commit()
    return {"session_id": s.id, "property_id": row.id, "consented_at": held.consented_at.isoformat() + "Z"}


def _window_open(db, s: ConsultSession) -> bool:
    if s.state in OPEN_STATES:
        return True
    minutes = consult(db)["summary_window_minutes"]
    return bool(s.started_at and s.ended_at and billing.clock() - s.ended_at <= timedelta(minutes=minutes))


def _share(db, session_id: str, me) -> tuple[ConsultSession, str, VastuShare]:
    s, side = participant(db, session_id, me)
    held = db.get(VastuShare, s.id)
    if held is None:
        raise HTTPException(404, "not found")
    if side == "astrologer":
        _expert_may_see(db, s, me, held)
    return s, side, held


def _expert_may_see(db, s: ConsultSession, me, held: VastuShare) -> None:
    """Only the expert who took the session, while the consent stands and the client's account stays."""
    expert, client = db.get(Astrologer, s.astrologer_id), db.get(User, s.user_id, populate_existing=True)
    if (held.snapshot_enc is None or s.accepted_at is None or not _window_open(db, s) or expert.status != "approved"
            or client is None or client.delete_after is not None
            or blocked_between(db, s.user_id, me.id)):  # fmt: skip
        raise HTTPException(403, "forbidden")


def _notes(held: VastuShare) -> list[dict]:
    return decrypt(held.notes_enc) if held.notes_enc else []


@router.get("/shares/{session_id}", dependencies=selling)
def get_share(session_id: str, db: DB, me: Me, lang: Lang = "en"):
    """`property`, `plan` and `checks` are the snapshot, absent once the consent is withdrawn."""
    s, side, held = _share(db, session_id, me)
    reply = {
        "session_id": s.id, "as": side, "shared": held.snapshot_enc is not None, "notes": _notes(held),
        "consented_at": held.consented_at.isoformat() + "Z", "disclaimer": content.disclaimer(lang),
    }  # fmt: skip
    if held.snapshot_enc:
        snapshot = decrypt(held.snapshot_enc)
        checks = snapshot["checks"] | {"summary": snapshot["summary"]}
        reply |= {k: snapshot[k] for k in ("property", "floor", "plan", "compass")}
        reply["checks"] = content.resolve(checks, lang)
    return reply


@router.post("/shares/{session_id}/notes", status_code=201, dependencies=[*selling, write_limit])
def add_note(session_id: str, db: DB, me: Me, body: NotesIn):
    """A note of the expert for the client. No wording of fear, cure or guarantee."""
    s, side, held = _share(db, session_id, me)
    if side != "astrologer":
        raise HTTPException(403, "forbidden")
    refused = moderation.PROFILE_REFUSED & set(moderation.flags(body.text))
    if refused or any(vastu_problems(body.text, lang) for lang in ("mr", "hi", "en")):
        raise HTTPException(422, "contentNotAllowed")
    # the client may have withdrawn since the first look: consent and share are read again, locked
    if not notices.holds(db, s.user_id, "storage"):
        raise HTTPException(403, "forbidden")
    db.refresh(held, with_for_update=True)
    db.refresh(s)
    _expert_may_see(db, s, me, held)
    notes = _notes(held)
    if len(notes) >= MAX_NOTES:
        raise HTTPException(409, "vastuLimit")
    held.notes_enc = encrypt([*notes, {"text": body.text, "at": now().isoformat() + "Z"}])
    chat.flag(db, s, "astrologer", body.text)
    notify(db, s.user_id, "consultations", "summaryReady", {"session_id": s.id})
    db.commit()
    return {"ok": True}


@router.delete("/shares/{session_id}", status_code=204, dependencies=[write_limit])
def withdraw(session_id: str, db: DB, me: Me):
    """The client's consent ends: the snapshot is deleted at once; the expert's notes stay with the client."""
    held = db.get(VastuShare, session_id)
    if held is None or held.user_id != me.id:
        raise HTTPException(404, "not found")
    held.snapshot_enc, held.withdrawn_at = None, held.withdrawn_at or now()
    db.commit()
