"""Messages of a session: stored encrypted, numbered per session, checked for the moderator queue."""

from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from backend.app.consult import billing, moderation
from backend.app.consult.models import Astrologer, ConsultSession, Message, ReportFlag
from backend.app.security import decrypt, encrypt, limiter, new_id

MAX_TEXT = 2000
PER_HOUR = 1200


def view(row: Message) -> dict:
    return {"type": "message", "seq": row.seq, "sender": row.sender, "client_id": row.client_id,
            "text": decrypt(row.body_enc), "at": row.created_at.isoformat() + "Z",
            "delivered": row.delivered_at is not None, "read": row.read_at is not None}  # fmt: skip


def flag(db: Session, s: ConsultSession, subject: str, text: str, seq: int | None = None,
         source: str = "auto") -> None:  # fmt: skip
    """Put text in front of a moderator when the lists or patterns find something (always, for a person's report).
    The row belongs to whoever wrote the text (`user_id`): the reporter, or the sender of what was flagged."""
    author = s.user_id
    wrote = ("astrologer" if subject == "user" else "user") if source == "report" else subject
    if wrote == "astrologer":
        author = db.scalar(select(Astrologer.user_id).where(Astrologer.id == s.astrologer_id))
    found = moderation.flags(text)
    if found or source == "report":
        db.add(ReportFlag(id=new_id(), session_id=s.id, user_id=author, subject=subject, source=source,
                          message_seq=seq, categories=",".join(found), text_enc=encrypt(text)))  # fmt: skip


def send(db: Session, session_id: str, side: str, client_id: str, text: str, at: datetime) -> dict:
    """Idempotent on (session, sender, client_id). Only an active session takes messages: nothing is free."""
    if not text.strip() or len(text) > MAX_TEXT or not 0 < len(client_id) <= 40 or "\x00" in text + client_id:
        raise HTTPException(422, "badMessage")
    s = billing.locked(db, session_id)
    found = db.scalar(select(Message).where(Message.session_id == s.id, Message.sender == side,
                                            Message.client_id == client_id))  # fmt: skip
    if found:
        return view(found)
    if s.state != "active":
        raise HTTPException(409, "sessionNotActive")
    if not limiter.allow(f"chat:{s.id}:{side}", PER_HOUR):
        raise HTTPException(429, "rateLimited")
    s.last_seq += 1
    row = Message(id=new_id(), user_id=s.user_id, session_id=s.id, seq=s.last_seq, sender=side, client_id=client_id,
                  body_enc=encrypt(text), created_at=at)  # fmt: skip
    db.add(row)
    flag(db, s, side, text, row.seq)
    db.flush()
    return view(row)


def receipt(db: Session, session_id: str, side: str, kind: str, seq: int, at: datetime) -> dict:
    """`delivered` or `read`, up to `seq`, of what the other side sent."""
    column = Message.delivered_at if kind == "delivered" else Message.read_at
    where = (Message.session_id == session_id, Message.sender != side, Message.seq <= seq)
    db.execute(update(Message).where(*where, column.is_(None)).values({column.key: at}))
    if kind == "read":
        db.execute(update(Message).where(*where, Message.delivered_at.is_(None)).values(delivered_at=at))
    return {"type": kind, "seq": seq, "from": side}


def history(db: Session, session_id: str, after: int = 0, limit: int = 100) -> list[dict]:
    query = select(Message).where(Message.session_id == session_id, Message.seq > after).order_by(Message.seq)
    return [view(row) for row in db.scalars(query.limit(limit))]
