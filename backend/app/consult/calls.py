"""Voice and video sessions: joining a room, and the provider's word on who is in it.

For a call, presence comes from the provider alone (signed webhooks, and the room's participant list asked every few
seconds as the sign of life); the app's socket does not count. Everything else, the money included, is the state
machine of billing.py, unchanged: a side that the provider does not confirm is treated as disconnected, so nothing
is billed. A session that is over has its room deleted, so nobody keeps talking unbilled."""

import asyncio
import logging
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from functools import partial

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app import db as database
from backend.app.consult import billing, providers
from backend.app.consult.common import adult, participant
from backend.app.consult.config import consult
from backend.app.consult.models import OPEN_STATES, ConsultSession, SessionEvent
from backend.app.deps import DB, Me, write_limit
from backend.app.flags import enabled
from backend.app.money.gateway import NotConfigured
from backend.app.money.models import WebhookEvent
from backend.app.security import encrypt
from backend.realtime.bus import publish_events

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["E"])
CALL_TYPES = ("voice", "video")
JOINABLE = ("accepted", "active", "paused")
POOL = 8
_polled: dict[str, datetime] = {}  # session -> when its room was last asked


def require_type(db: Session, session_type: str) -> None:
    """The module switch of this kind of consultation, and for a call a provider that can carry it."""
    if not enabled(db, f"consult_{session_type}"):
        raise HTTPException(404, "featureOff")
    if session_type in CALL_TYPES and not providers.calls_ready():
        raise HTTPException(503, "callsUnavailable")


def _consent(db: Session, s: ConsultSession, side: str, agreed: bool) -> None:
    """Only when recording is switched on: a side gets no token until it has agreed on screen."""
    kind = f"rec_ok_{side[:5]}"
    if db.scalar(select(SessionEvent.id).where(SessionEvent.session_id == s.id, SessionEvent.kind == kind).limit(1)):
        return
    if not agreed:
        raise HTTPException(409, "recordingConsentNeeded")
    db.add(SessionEvent(session_id=s.id, kind=kind, at=billing.clock()))


def _down(db: Session, session_id: str) -> None:
    """Noted once per session: nobody is blamed for not being seen while the provider did not answer."""
    query = select(SessionEvent.id).where(SessionEvent.session_id == session_id, SessionEvent.kind == "provider_down")
    if db.scalar(query.limit(1)) is None:
        db.add(SessionEvent(session_id=session_id, kind="provider_down", at=billing.clock()))


class TokenIn(BaseModel):
    recording_consent: bool = False


@router.post("/sessions/{session_id}/rtc-token", dependencies=[write_limit])
def rtc_token(session_id: str, db: DB, me: Me, body: TokenIn):
    _, side = participant(db, session_id, adult(me))
    s = billing.locked(db, session_id)
    if s.type not in CALL_TYPES:
        raise HTTPException(409, "notACall")
    require_type(db, s.type)
    if s.state not in JOINABLE:
        raise HTTPException(409, "sessionNotActive")
    recording = bool(consult(db)["recording"])
    if recording:
        _consent(db, s, side, body.recording_consent)
    provider = providers.get_calls()
    s.room_open = True
    db.commit()  # the row is free before the provider is asked
    try:
        provider.create_room(session_id)
    except OSError as error:
        _down(db, session_id)
        db.commit()
        raise HTTPException(503, "callsUnavailable") from error
    s = billing.locked(db, session_id)
    s.room_open = True  # again: a sweep may have deleted an earlier room meanwhile
    db.commit()
    if s.state not in JOINABLE:  # it ended while the room was made: the sweep deletes it
        raise HTTPException(409, "sessionNotActive")
    return {"url": provider.url, "room": s.id, "identity": side, "token": provider.token(s.id, side, s.type == "video"),
            "video": s.type == "video", "recording": recording,
            "ice_servers": providers.ice_servers(f"{s.id}-{side}")}  # fmt: skip


def _event_time(event: dict, seen: datetime | None, at: datetime) -> datetime:
    """The provider's time of a departure when it is plausible: never after now, never before the last sign."""
    try:
        said = datetime.fromtimestamp(int(event["createdAt"]), UTC).replace(tzinfo=None)
    except (KeyError, TypeError, ValueError, OverflowError, OSError):
        return at
    return said if seen and seen <= said <= at else at


def apply(db: Session, event: dict) -> None:
    """A participant joined or left a room. Commits nothing."""
    kind = event.get("event")
    if kind not in ("participant_joined", "participant_left"):
        return
    who = event.get("participant") or {}
    side, sid = who.get("identity"), str(who.get("sid", ""))[:64]
    s = billing.locked(db, str((event.get("room") or {}).get("name", ""))[:32])
    if s is None or s.type not in CALL_TYPES or side not in billing.SIDES:
        return
    at, joined = billing.clock(), kind == "participant_joined"
    known = getattr(s, f"{side}_sid")
    if joined:
        setattr(s, f"{side}_sid", sid)
    elif sid and known and sid != known:
        return  # an older connection of a side that has connected again
    if not joined:
        at = _event_time(event, getattr(s, f"{side}_seen_at"), at)
    billing.presence(db, s, side, joined, at, media=True)


def _receive(body: bytes, authorization: str) -> list:
    try:
        event = providers.get_calls().event(body, authorization)
        event_id = str(event["id"])[:128]
    except NotConfigured as error:
        raise HTTPException(503, "callsUnavailable") from error
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        raise HTTPException(401, "badSignature") from error
    with database.session() as db:
        db.add(WebhookEvent(provider="livekit", event_id=event_id, raw_enc=encrypt({"event": event.get("event")}),
                            processed_at=billing.clock()))  # fmt: skip
        try:
            db.flush()
        except IntegrityError:
            return []  # seen before
        apply(db, event)
        db.commit()
        return billing.take_events(db)


@router.post("/calls/webhook")
async def webhook(request: Request):
    body = await request.body()
    publish_events(await asyncio.to_thread(_receive, body, request.headers.get("authorization", "")))
    return {"ok": True}


def _ask(job, session_id: str):
    """One provider request in a worker thread: (session, answer, error). No database here."""
    try:
        return session_id, job(session_id), None
    except Exception as error:
        return session_id, None, error


def sync(db: Session) -> list:
    """Delete the rooms of finished sessions first, then ask the provider who is in each open call. The provider is
    asked from a few threads and never under a row lock. Returns what clients must be told. A provider that does
    not answer confirms nobody: the sides fall silent and billing stops."""
    query = select(ConsultSession.id, ConsultSession.state).where(
        ConsultSession.type.in_(CALL_TYPES), ConsultSession.room_open,
        or_(ConsultSession.state.in_(JOINABLE), ConsultSession.state.not_in(OPEN_STATES)))  # fmt: skip
    rows = db.execute(query).all()
    every = consult(db)["call_poll_seconds"]
    db.commit()
    if not rows or not providers.calls_ready():
        return []
    provider, out = providers.get_calls(), []
    at = billing.clock()
    over = [i for i, state in rows if state not in OPEN_STATES]
    asked = [i for i, state in rows if state in OPEN_STATES
             and not (i in _polled and (at - _polled[i]).total_seconds() < every)]  # fmt: skip
    with ThreadPoolExecutor(max_workers=POOL) as pool:
        for session_id, _, error in pool.map(partial(_ask, provider.close_room), over):
            if error:
                log.error("a call room could not be deleted: %s", type(error).__name__)
                continue
            billing.locked(db, session_id).room_open = False
            db.commit()
            _polled.pop(session_id, None)
        for session_id, inside, error in pool.map(partial(_ask, provider.participants), asked):
            _polled[session_id] = at
            try:
                if error:
                    log.error("a call room could not be checked: %s", type(error).__name__)
                    _down(db, session_id)
                    db.commit()
                    continue
                for side in billing.SIDES:
                    if side in inside:
                        s = billing.locked(db, session_id)
                        setattr(s, f"{side}_sid", inside[side][:64])
                        billing.presence(db, s, side, True, billing.clock(), media=True)
                        db.commit()
                        out += billing.take_events(db)
            except Exception as failure:  # one bad session must not stop the others
                db.rollback()
                billing.take_events(db)
                log.error("a call could not be recorded: %s", type(failure).__name__)
    return out
