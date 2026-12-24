"""Export, deletion and retention of Vastu data. The tables are covered by backend/app/privacy.py through their
personal columns; this module holds what that cannot do by itself."""

import zipfile
from datetime import datetime, timedelta

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from backend.app.config import get_settings
from backend.app.consult.config import consult
from backend.app.consult.models import OPEN_STATES, ConsultSession
from backend.app.security import decrypt_bytes
from backend.app.vastu.models import VastuPlan, VastuProperty, VastuPropertyChange, VastuReading, VastuShare

CHILDREN = (VastuShare, VastuReading, VastuPlan, VastuPropertyChange)
EXTENSIONS = {"image/png": "png", "image/jpeg": "jpg", "application/pdf": "pdf"}


def delete_properties(db: Session, ids: list[str]) -> None:
    """Properties with everything under them. The caller commits."""
    for model in CHILDREN:
        db.execute(delete(model).where(model.property_id.in_(ids)))
    db.execute(delete(VastuProperty).where(VastuProperty.id.in_(ids)))


def erase(db: Session, user_id: str) -> None:
    delete_properties(db, db.scalars(select(VastuProperty.id).where(VastuProperty.user_id == user_id)).all())


def add_files(db: Session, user_id: str, archive: zipfile.ZipFile) -> None:
    """The uploaded plan images, as files of the export."""
    rows = db.scalars(select(VastuPlan).where(VastuPlan.user_id == user_id, VastuPlan.image.is_not(None)))
    for number, plan in enumerate(rows, 1):
        name = f"vastu/plan-{number}-floor{plan.floor}.{EXTENSIONS.get(plan.image_type, 'bin')}"
        archive.writestr(name, decrypt_bytes(plan.image))


def purge(db: Session, at: datetime) -> None:
    """Snapshots given to experts go with the transcripts of their sessions; properties untouched for the
    retention period go when the owner has set one (0 = kept while the account lives)."""
    old = at - timedelta(days=consult(db)["retention_days"])
    over = func.coalesce(ConsultSession.ended_at, ConsultSession.created_at) < old
    ended = select(ConsultSession.id).where(over, ConsultSession.state.not_in((*OPEN_STATES, "disputed")))
    db.execute(delete(VastuShare).where(VastuShare.session_id.in_(ended)))
    days = get_settings().vastu_retention_days
    if days > 0:
        limit = at - timedelta(days=days)
        delete_properties(db, db.scalars(select(VastuProperty.id).where(VastuProperty.updated_at < limit)).all())
    db.commit()
