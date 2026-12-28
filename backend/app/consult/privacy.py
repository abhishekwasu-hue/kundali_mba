"""What account deletion means for consultations (docs/DATA_MODEL.md)."""

from sqlalchemy import delete, func, or_, select, update
from sqlalchemy.orm import Session

from backend.app.consult.earnings import outstanding
from backend.app.consult.models import (
    OPEN_STATES,
    Appointment,
    Astrologer,
    AstrologerNote,
    AstrologerRate,
    AvailabilitySlot,
    Block,
    ConsultSession,
    Dispute,
    Earning,
    Message,
    Payout,
    PayoutItem,
    Review,
    SessionSummary,
)
from backend.app.db import User
from backend.app.partners.models import ServicePartner
from backend.app.security import decrypt


def delete_blocker(db: Session, user: User) -> str | None:
    mine = select(Astrologer.id).where(Astrologer.user_id == user.id)
    either = or_(ConsultSession.user_id == user.id, ConsultSession.astrologer_id.in_(mine))
    if db.scalar(select(ConsultSession.id).where(either, ConsultSession.state.in_(OPEN_STATES)).limit(1)):
        return "sessionOpen"
    booked = or_(Appointment.user_id == user.id, Appointment.astrologer_id.in_(mine))
    if db.scalar(select(Appointment.id).where(booked, Appointment.status == "booked").limit(1)):
        return "appointmentOpen"
    disputed = or_(Dispute.user_id == user.id, Dispute.astrologer_id.in_(mine))
    if db.scalar(select(func.count()).select_from(Dispute).where(disputed, Dispute.status == "open")):
        return "disputeOpen"
    owed = sum(outstanding(e) for e in db.scalars(select(Earning).where(Earning.user_id == user.id)))
    sending = select(Payout.id).where(Payout.user_id == user.id, Payout.status.in_(("pending", "processing")))
    return "earningsPending" if owed > 0 or db.scalar(sending.limit(1)) else None


def forget(db: Session, user_id: str) -> None:
    """Rows about this person that their own `user_id` does not reach."""
    # the PAN stays only where tax was withheld from a transfer made: the TDS returns name it
    withheld = select(Payout.astrologer_id).where(Payout.user_id == user_id, Payout.status == "paid",
                                                  Payout.tds_paise > 0)  # fmt: skip
    kept = select(Astrologer.partner_id).where(Astrologer.id.in_(withheld))
    db.execute(update(ServicePartner).where(ServicePartner.user_id == user_id, ServicePartner.id.not_in(kept))
               .values(pan_enc=None))  # fmt: skip
    db.execute(delete(AstrologerNote).where(AstrologerNote.client_id == user_id))
    db.execute(delete(Block).where(Block.blocked_user_id == user_id))


def astrologer_export(db: Session, user_id: str) -> dict | None:
    """What an astrologer wrote or set that sits in rows without their `user_id`: rates, hours, the sessions they
    took (without who the client was), their own messages, summaries and replies, and what each payout covered.
    The client's words are the client's and are not here."""
    a = db.scalar(select(Astrologer).where(Astrologer.user_id == user_id))
    if a is None:
        return None
    taken = select(ConsultSession.id).where(ConsultSession.astrologer_id == a.id)
    at = lambda value: value.isoformat() if value else None  # noqa: E731
    rows = lambda query: db.scalars(query).all()  # noqa: E731
    messages = rows(select(Message).where(Message.session_id.in_(taken), Message.sender == "astrologer")
                    .order_by(Message.session_id, Message.seq))  # fmt: skip
    summaries = rows(select(SessionSummary).where(SessionSummary.session_id.in_(taken)))
    replies = rows(select(Review).where(Review.astrologer_id == a.id, Review.reply_enc.is_not(None)))
    mine = select(Payout.id).where(Payout.user_id == user_id)
    return {
        "rates_paise_per_minute": {r.type: r.paise_per_minute for r in
                                   rows(select(AstrologerRate).where(AstrologerRate.astrologer_id == a.id))},
        "availability": [{"weekday": s.weekday, "start": s.start, "end": s.end} for s in
                         rows(select(AvailabilitySlot).where(AvailabilitySlot.astrologer_id == a.id)
                              .order_by(AvailabilitySlot.weekday, AvailabilitySlot.start))],
        "sessions": [{"id": s.id, "type": s.type, "state": s.state, "rate_paise": s.rate_paise,
                      "started_at": at(s.started_at), "ended_at": at(s.ended_at)} for s in
                     rows(select(ConsultSession).where(ConsultSession.astrologer_id == a.id)
                          .order_by(ConsultSession.created_at))],
        "messages_written": [{"session_id": m.session_id, "text": decrypt(m.body_enc), "at": at(m.created_at)}
                             for m in messages],
        "summaries_written": [{"session_id": s.session_id, "text": decrypt(s.text_enc), "at": at(s.created_at)}
                              for s in summaries],
        "review_replies": [{"review_id": r.id, "text": decrypt(r.reply_enc)} for r in replies],
        "payout_items": [{"payout_id": i.payout_id, "earning_id": i.earning_id, "amount_paise": i.amount_paise}
                         for i in rows(select(PayoutItem).where(PayoutItem.payout_id.in_(mine)))],
    }  # fmt: skip
