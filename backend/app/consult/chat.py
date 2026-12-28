"""Messages of a session: stored encrypted, numbered per session, checked for the moderator queue."""

from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import func, or_, select, true, update
from sqlalchemy.orm import Session

from backend.app.consult import billing, moderation
from backend.app.consult.models import Astrologer, AstrologerStrike, ConsultSession, Message, ReportFlag
from backend.app.security import decrypt, encrypt, limiter, new_id
from backend.app.trust import guard

MAX_TEXT = 2000
PER_HOUR = 1200


def view(row: Message) -> dict:
    """`held` (only when true): a partner's message kept for moderation, which the other side never gets."""
    held = {"held": True} if row.held else {}
    return {"type": "message", "seq": row.seq, "sender": row.sender, "client_id": row.client_id,
            "text": decrypt(row.body_enc), "at": row.created_at.isoformat() + "Z",
            "delivered": row.delivered_at is not None, "read": row.read_at is not None} | held  # fmt: skip


def flag(db: Session, s: ConsultSession, subject: str, text: str, seq: int | None = None,
         source: str = "auto", also: tuple[str, ...] = ()) -> ReportFlag | None:  # fmt: skip
    """Put text in front of a moderator when the lists or patterns find something (always, for a person's report).
    The row belongs to whoever wrote the text (`user_id`): the reporter, or the sender of what was flagged."""
    author = s.user_id
    wrote = ("astrologer" if subject == "user" else "user") if source == "report" else subject
    if wrote == "astrologer":
        author = db.scalar(select(Astrologer.user_id).where(Astrologer.id == s.astrologer_id))
    found = sorted({*moderation.flags(text), *also})
    if not found and source != "report":
        return None
    row = ReportFlag(id=new_id(), session_id=s.id, user_id=author, subject=subject, source=source,
                     message_seq=seq, categories=",".join(found)[:80], text_enc=encrypt(text))  # fmt: skip
    db.add(row)
    return row


def _repeat_strike(db: Session, s: ConsultSession, flagged: ReportFlag) -> None:
    """A second held message and each later session with one adds a strike, at most one per session; at
    `strikes_to_suspend` the astrologer is suspended (docs/OPEN_QUESTIONS.md B954). The first only goes to the
    moderator."""
    from backend.app.consult.admin import suspend  # that module imports this one
    from backend.app.consult.config import consult

    earlier = db.scalar(select(func.count()).select_from(Message)
                        .join(ConsultSession, ConsultSession.id == Message.session_id)
                        .where(ConsultSession.astrologer_id == s.astrologer_id, Message.held))  # fmt: skip
    struck_here = db.scalar(select(AstrologerStrike.id)
                            .join(ReportFlag, ReportFlag.id == AstrologerStrike.flag_id)
                            .where(ReportFlag.session_id == s.id))  # fmt: skip
    if earlier < 2 or struck_here:
        return
    a = db.get(Astrologer, s.astrologer_id)
    db.add(AstrologerStrike(id=new_id(), user_id=a.user_id, astrologer_id=a.id, flag_id=flagged.id))
    db.flush()
    mine = AstrologerStrike.astrologer_id == a.id
    strikes = db.scalar(select(func.count()).select_from(AstrologerStrike).where(mine))
    if strikes >= consult(db)["strikes_to_suspend"] and a.status == "approved":
        suspend(db, a)


def release(db: Session, flagged: ReportFlag) -> Message | None:
    """A moderator found nothing wrong: the held message goes to the other side."""
    if flagged.subject != "astrologer" or flagged.message_seq is None:
        return None
    row = db.scalar(select(Message).where(Message.session_id == flagged.session_id, Message.held,
                                          Message.seq == flagged.message_seq))  # fmt: skip
    if row:
        row.held = False
    return row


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
    care, held = False, ()
    if side == "user":
        care = guard.screen_user_text(db, s.user_id, text, s.id).distress
    else:
        held = guard.screen_partner_text(db, s.id, text).hold
        row.held = bool(held)
    flagged = flag(db, s, side, text, row.seq, also=held)
    db.flush()
    if held:
        _repeat_strike(db, s, flagged)
        db.flush()
    return view(row) | ({"care": True} if care else {})


def receipt(db: Session, session_id: str, side: str, kind: str, seq: int, at: datetime) -> dict:
    """`delivered` or `read`, up to `seq`, of what the other side sent."""
    column = Message.delivered_at if kind == "delivered" else Message.read_at
    where = (Message.session_id == session_id, Message.sender != side, Message.seq <= seq)
    db.execute(update(Message).where(*where, column.is_(None)).values({column.key: at}))
    if kind == "read":
        db.execute(update(Message).where(*where, Message.delivered_at.is_(None)).values(delivered_at=at))
    return {"type": kind, "seq": seq, "from": side}


def history(db: Session, session_id: str, after: int = 0, limit: int = 100, side: str | None = None,
            held: bool = False) -> list[dict]:  # fmt: skip
    """Held messages are only in the history of the side that wrote them, and of staff (`held`)."""
    seen = ~Message.held if side is None else or_(~Message.held, Message.sender == side)
    if held:
        seen = true()
    query = select(Message).where(Message.session_id == session_id, Message.seq > after, seen).order_by(Message.seq)
    return [view(row) for row in db.scalars(query.limit(limit))]
