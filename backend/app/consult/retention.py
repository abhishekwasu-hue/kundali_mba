"""Transcripts, summaries and notes are deleted after the retention period; an open dispute keeps them."""

from datetime import datetime, timedelta

from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from backend.app.consult.config import consult
from backend.app.consult.models import (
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
    db.execute(update(ReportFlag).where(ReportFlag.created_at < old, ReportFlag.status != "open")
               .values(text_enc=None))  # fmt: skip
    db.commit()
