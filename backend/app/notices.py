"""Published consent notices, and the consent records."""

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from backend.app.db import Consent, User, now

# Published versions of each notice, oldest first; the last one is current. A new text gets a new version here.
NOTICES: dict[str, tuple[str, ...]] = {
    "age": ("1",), "terms": ("1",), "privacy": ("1",), "storage": ("1",), "improve": ("1",), "marketing": ("1",),
    "ai_assistant": ("1",), "whatsapp": ("1",), "email_updates": ("1",), "whatsapp_updates": ("1",),
}  # fmt: skip
# offered only while the module is on
NOTICE_FLAG = {"ai_assistant": "assistant", "whatsapp": "whatsapp", "whatsapp_updates": "whatsapp",
               "email_updates": "email_notices"}
MAX_RECORDS = 100  # per account; the oldest withdrawn records go first


def published(purpose: str, version: str) -> bool:
    return version in NOTICES.get(purpose, ())


def active(db: Session, user: User, purpose: str) -> list[Consent]:
    return list(db.scalars(select(Consent).where(
        Consent.user_id == user.id, Consent.purpose == purpose, Consent.withdrawn_at.is_(None))))  # fmt: skip


def holds(db: Session, user_id: str, purpose: str) -> bool:
    """Whether the consent stands, locked until the caller commits: a withdrawal waits for the write made under it,
    and a write that comes after a withdrawal sees it."""
    query = select(Consent.id).where(Consent.user_id == user_id, Consent.purpose == purpose,
                                     Consent.withdrawn_at.is_(None)).with_for_update(read=True)  # fmt: skip
    return bool(db.scalars(query).all())


def give(db: Session, user: User, purpose: str, version: str) -> None:
    rows = active(db, user, purpose)
    if any(r.version == version for r in rows):
        return
    for row in rows:
        row.withdrawn_at = now()
    db.add(Consent(user_id=user.id, purpose=purpose, version=version))
    db.flush()
    old = db.scalars(select(Consent.id).where(Consent.user_id == user.id, Consent.withdrawn_at.is_not(None))
                     .order_by(Consent.id.desc()).offset(MAX_RECORDS)).all()  # fmt: skip
    if old:
        db.execute(delete(Consent).where(Consent.id.in_(old)))


def record_kundli(db: Session, user: User, body) -> None:
    """The boxes ticked on the kundli form are consents to the current notices."""
    ticked = {"age": body.consent_age, "storage": body.consent_storage, "improve": body.consent_improve}
    for purpose, given in ticked.items():
        if given:
            give(db, user, purpose, NOTICES[purpose][-1])
