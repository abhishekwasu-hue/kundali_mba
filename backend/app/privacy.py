"""Data export and account deletion, both driven by the `personal` tag on database columns."""

import io
import json
import logging
import zipfile
from collections.abc import Callable
from datetime import date, datetime, timedelta
from pathlib import Path

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from backend.app.config import get_settings
from backend.app.db import Base, Consent, Export, Job, Kundli, OtpCode, ReportCost, User, now
from backend.app.notify import notify
from backend.app.pdf import pdf_filename, render_pdf
from backend.app.security import decrypt, encrypt_bytes, new_id

log = logging.getLogger(__name__)

# Later modules append checks that return a message code while an account must not be deleted
# (an active session, an open dispute, a wallet balance).
DELETE_BLOCKERS: list[Callable[[Session, User], str | None]] = []


def personal_models() -> list[type]:
    """Every model with a personal column, users last. Each must have `user_id` (tests check it)."""
    models = [m.class_ for m in Base.registry.mappers if any(c.info.get("personal") for c in m.local_table.columns)]
    return sorted(models, key=lambda m: [t.name for t in Base.metadata.sorted_tables].index(m.__tablename__),
                  reverse=True)  # fmt: skip


def owned(db: Session, model: type, user_id: str) -> list:
    column = model.id if model is User else model.user_id
    return list(db.scalars(select(model).where(column == user_id)))


def _values(row) -> dict:
    out = {}
    for column in row.__table__.columns:
        if not column.info.get("personal"):
            continue
        value = getattr(row, column.key)
        if column.key.endswith("_enc"):
            out[column.key.removesuffix("_enc")] = decrypt(value) if value else None
        else:
            out[column.key] = value.isoformat() if isinstance(value, date | datetime) else value
    return out


def document(row: Kundli) -> dict:
    """A kundli as the app shows it and the PDF prints it."""
    data, result = decrypt(row.input_enc), decrypt(row.result_enc)
    birth = data["birth"]
    return {
        "id": row.id, "status": row.status, "lang": row.lang, "name": data["name"],
        "birth": {k: birth[k] for k in ("birth_date", "birth_time", "time_accuracy", "place_name")},
        "part1": result["part1"],
        "sections": (result["analysis"] or {}).get("sections"),
    }  # fmt: skip


def build_zip(db: Session, user_id: str) -> bytes:
    data = {m.__tablename__: [_values(r) for r in owned(db, m, user_id)] for m in personal_models()}
    user = db.get(User, user_id)
    data["sign_in_methods"] = [n for n, v in (("email", user.email_hash), ("phone", user.phone_hash),
                               ("google", user.google_sub), ("apple", user.apple_sub)) if v]  # fmt: skip
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        failed = []
        for number, row in enumerate(owned(db, Kundli, user_id), 1):
            if row.status != "ready":
                continue
            try:
                doc = document(row)
                archive.writestr(f"reports/{number}-{pdf_filename(doc['name'], row.lang)}",
                                 render_pdf(doc, row.lang, "light"))  # fmt: skip
            except Exception as error:  # the data must reach the user even without a browser
                log.warning("export: a PDF could not be made: %s", type(error).__name__)
                failed.append(row.id)
        data["pdf_failed"] = failed
        archive.writestr("data.json", json.dumps(data, ensure_ascii=False, indent=2))
    return buffer.getvalue()


def run_one_export(db: Session, at: datetime | None = None) -> bool:
    current = at or now()
    query = (
        select(Export)
        .where((Export.status == "queued") | ((Export.status == "running") & (Export.locked_until < current)))
        .order_by(Export.created_at)
        .limit(1)
    )
    if db.bind.dialect.name == "postgresql":
        query = query.with_for_update(skip_locked=True)
    export = db.scalars(query).first()
    if export is None:
        db.rollback()
        return False
    export.status, export.locked_until = "running", current + timedelta(minutes=30)
    db.commit()
    export_id = export.id
    try:
        folder = Path(get_settings().export_dir)
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{export_id}-{new_id()[:8]}.bin"
        path.write_bytes(encrypt_bytes(build_zip(db, export.user_id)))  # encrypted on disk
        export.path, export.status = str(path), "ready"
        export.expires_at = current + timedelta(days=get_settings().export_keep_days)
        notify(db, export.user_id, "account", "exportReady", {"export_id": export_id})
        db.commit()
    except Exception as error:
        db.rollback()
        log.error("export failed: %s", type(error).__name__)
        export = db.get(Export, export_id)
        if export:
            export.status = "failed"
            export.expires_at = current + timedelta(days=get_settings().export_keep_days)
            db.commit()
    return True


def _remove_file(path: str | None) -> None:
    if path:
        Path(path).unlink(missing_ok=True)


def delete_account(db: Session, user: User) -> int:
    """Delete everything now. Consents stay under a random key for the legal period; costs lose their link."""
    user_id = user.id
    ids = db.scalars(select(Kundli.id).where(Kundli.user_id == user_id)).all()
    if ids:
        db.execute(delete(Job).where(Job.kundli_id.in_(ids)))
        for row in db.scalars(select(ReportCost).where(ReportCost.kundli_id.in_(ids))):
            row.kundli_id = None
    for export in owned(db, Export, user_id):
        _remove_file(export.path)
    for address in (user.email_hash, user.phone_hash):
        if address:
            db.execute(delete(OtpCode).where(OtpCode.email_hash == address))
    anonymous = new_id()
    for consent in owned(db, Consent, user_id):
        consent.user_id = anonymous
    db.flush()
    for model in personal_models():
        if model not in (User, Consent):
            db.execute(delete(model).where(model.user_id == user_id))
    db.execute(delete(User).where(User.id == user_id))
    db.commit()
    return len(ids)


def blocker(db: Session, user: User) -> str | None:
    return next((code for check in DELETE_BLOCKERS if (code := check(db, user))), None)


def purge(db: Session, at: datetime | None = None) -> None:
    """Accounts past their cooling-off, expired exports and consents past the retention period."""
    current = at or now()
    for user in db.scalars(select(User).where(User.delete_after <= current)).all():
        if not blocker(db, user):
            delete_account(db, user)
    for export in db.scalars(select(Export).where(Export.expires_at < current)).all():
        _remove_file(export.path)
        db.delete(export)
    limit = current - timedelta(days=get_settings().consent_retention_days)
    db.execute(delete(Consent).where(Consent.given_at < limit, Consent.user_id.not_in(select(User.id))))
    db.commit()
