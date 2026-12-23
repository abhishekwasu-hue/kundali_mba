"""Transcripts, summaries and notes are deleted after the retention period; an open dispute keeps them."""

from datetime import datetime, timedelta

from sqlalchemy import delete, func, or_, select, update
from sqlalchemy.orm import Session

from backend.app.consult.config import consult
from backend.app.consult.models import (
    OPEN_STATES,
    AstrologerNote,
    ConsultSession,
    Dispute,
    Message,
    ReportFlag,
    SessionSummary,
)


def purge(db: Session, at: datetime) -> None:
    disputed = select(ConsultSession.id).where(ConsultSession.state == "disputed")
    for model in (Message, SessionSummary, AstrologerNote):
        db.execute(delete(model).where(model.delete_after < at, model.session_id.not_in(disputed)))
    old = at - timedelta(days=consult(db)["retention_days"])
    db.execute(update(Dispute).where(Dispute.resolved_at < old).values(reason_enc=None))
    # a flag nobody decided keeps its text twice as long, not for ever
    older = old - timedelta(days=consult(db)["retention_days"])
    closed = (ReportFlag.status != "open") & (ReportFlag.created_at < old)
    db.execute(update(ReportFlag).where(or_(closed, ReportFlag.created_at < older)).values(text_enc=None))
    over = func.coalesce(ConsultSession.ended_at, ConsultSession.created_at) < old
    db.execute(update(ConsultSession).where(over, ConsultSession.state.not_in((*OPEN_STATES, "disputed")))
               .values(questions_enc=None))  # fmt: skip
    db.commit()


def problems(db: Session, current: datetime):
    """Flags nobody has looked at, for the daily reconciliation."""
    old = current - timedelta(days=consult(db)["flag_max_age_days"])
    for flag_id in db.scalars(select(ReportFlag.id).where(ReportFlag.status == "open", ReportFlag.created_at < old)):
        yield "flagOverdue", flag_id
