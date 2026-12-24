"""What account deletion means for consultations (docs/DATA_MODEL.md)."""

from sqlalchemy import delete, func, or_, select, update
from sqlalchemy.orm import Session

from backend.app.consult.earnings import outstanding
from backend.app.consult.models import (
    OPEN_STATES,
    Appointment,
    Astrologer,
    AstrologerNote,
    Block,
    ConsultSession,
    Dispute,
    Earning,
    Payout,
)
from backend.app.db import User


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
    db.execute(update(Astrologer).where(Astrologer.user_id == user_id, Astrologer.id.not_in(withheld))
               .values(pan_enc=None))  # fmt: skip
    db.execute(delete(AstrologerNote).where(AstrologerNote.client_id == user_id))
    db.execute(delete(Block).where(Block.blocked_user_id == user_id))
