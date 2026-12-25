"""Export, deletion and retention of Vastu data. The tables are covered by backend/app/privacy.py through their
personal columns; this module holds what that cannot do by itself."""

import zipfile
from datetime import datetime, timedelta

from sqlalchemy import delete, func, select, update
from sqlalchemy.orm import Session

from backend.app.config import get_settings
from backend.app.consult.config import consult
from backend.app.consult.models import OPEN_STATES, ConsultSession
from backend.app.db import now
from backend.app.money.models import ReportOrder
from backend.app.security import decrypt_bytes
from backend.app.vastu.models import VastuPlan, VastuProperty, VastuPropertyChange, VastuReading, VastuShare

CHILDREN = (VastuShare, VastuReading, VastuPlan, VastuPropertyChange)
EXTENSIONS = {"image/png": "png", "image/jpeg": "jpg", "application/pdf": "pdf"}


def delete_properties(db: Session, ids: list[str]) -> None:
    """Properties with everything under them, and the reports bought for them: an unwritten paid one is refunded.
    The caller commits."""
    from backend.app.money.core import drop_report_orders  # the money core imports the privacy module, and it this one

    drop_report_orders(db, ReportOrder.property_id.in_(ids))
    for model in CHILDREN:
        db.execute(delete(model).where(model.property_id.in_(ids)))
    db.execute(delete(VastuProperty).where(VastuProperty.id.in_(ids)))


def erase(db: Session, user_id: str) -> None:
    delete_properties(db, db.scalars(select(VastuProperty.id).where(VastuProperty.user_id == user_id)).all())


def withdraw_shares(db: Session, user_id: str) -> None:
    """With the storage consent, the views given to experts end; their notes stay. The caller commits."""
    db.execute(update(VastuShare).where(VastuShare.user_id == user_id, VastuShare.snapshot_enc.is_not(None))
               .values(snapshot_enc=None, withdrawn_at=now()))  # fmt: skip


def add_files(db: Session, user_id: str, archive: zipfile.ZipFile) -> None:
    """The uploaded plan images, as files of the export; one file is in memory at a time."""
    rows = db.execute(select(VastuPlan.id, VastuPlan.floor, VastuPlan.image_type)
                      .where(VastuPlan.user_id == user_id, VastuPlan.image.is_not(None))
                      .order_by(VastuPlan.property_id, VastuPlan.floor)).all()  # fmt: skip
    for number, (plan_id, floor, kind) in enumerate(rows, 1):
        image = db.scalar(select(VastuPlan.image).where(VastuPlan.id == plan_id))
        if image is not None:  # deleted while the export was being made
            archive.writestr(f"vastu/plan-{number}-floor{floor}.{EXTENSIONS.get(kind, 'bin')}", decrypt_bytes(image))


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
