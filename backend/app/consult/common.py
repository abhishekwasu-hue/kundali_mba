"""What the consultation routes share."""

from typing import Annotated

from fastapi import HTTPException
from pydantic import Field
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from backend.app.consult.models import Astrologer, Block, ConsultSession
from backend.app.db import User

Id = Annotated[str, Field(max_length=32)]


def iso(value) -> str | None:
    return value.isoformat() + "Z" if value else None


def adult(me: User) -> User:
    """Consultations, on both sides, need an account whose holder confirmed being 18 or older."""
    if me.is_guest:
        raise HTTPException(403, "signInFirst")
    if me.age_confirmed_at is None:
        raise HTTPException(403, "ageNeeded")
    return me


def my_astrologer(db: Session, me: User, lock: bool = False) -> Astrologer:
    query = select(Astrologer).where(Astrologer.user_id == me.id)
    if lock:
        query = query.with_for_update().execution_options(populate_existing=True)
    row = db.scalar(query)
    if row is None:
        raise HTTPException(404, "notAstrologer")
    return row


def side_of(db: Session, s: ConsultSession, me: User) -> str | None:
    if s.user_id == me.id:
        return "user"
    owner = db.scalar(select(Astrologer.user_id).where(Astrologer.id == s.astrologer_id))
    return "astrologer" if owner == me.id else None


def participant(db: Session, session_id: str, me: User) -> tuple[ConsultSession, str]:
    s = db.get(ConsultSession, session_id, populate_existing=True)
    side = side_of(db, s, me) if s else None
    if side is None:
        raise HTTPException(404, "not found")
    return s, side


def blocked_between(db: Session, a: str, b: str) -> bool:
    query = select(Block.user_id).where(or_((Block.user_id == a) & (Block.blocked_user_id == b),
                                            (Block.user_id == b) & (Block.blocked_user_id == a)))  # fmt: skip
    return db.scalar(query.limit(1)) is not None
