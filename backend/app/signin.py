"""One rule for every way of signing in: find the account, link it, or make it; bring the guest's data along."""

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app import privacy
from backend.app.db import Kundli, NotificationSettings, User
from backend.app.deps import STAFF_ROLES, admin_hashes, issue_token, recent_user, roles_of, token_user
from backend.app.security import new_id
from backend.app.upload.models import KundliUpload

# identity column -> the encrypted column that goes with it
ENCRYPTED = {"email_hash": "email_enc", "phone_hash": "phone_enc", "google_sub": None, "apple_sub": None}


def _set(user: User, values: dict) -> None:
    for name, value in values.items():
        setattr(user, name, value)


def _adopt(db: Session, guest: User, user: User) -> None:
    """Move what a guest made to the account, then remove the guest."""
    for model in privacy.personal_models():
        if model is User:
            continue
        for row in privacy.owned(db, model, guest.id):
            if model is NotificationSettings and db.get(NotificationSettings, user.id):
                db.delete(row)
            else:
                row.user_id = user.id
    for name in ("lang", "age_confirmed_at", "horoscope_profile_id"):
        setattr(user, name, getattr(user, name) or getattr(guest, name))
    db.flush()
    db.delete(guest)


def _protected(db: Session, user: User, email_hash: str) -> bool:
    return email_hash in admin_hashes() or bool(roles_of(db, user) & STAFF_ROLES)


def sign_in(db: Session, authorization: str, key: str, digest: str, *, encrypted: str | None = None,
            email: tuple[str, str] | None = None, unproven: str | None = None, link: bool = False,
            proven: bool = False) -> dict:  # fmt: skip
    """`key` is the identity column, `digest` its keyed hash. `email` is a (hash, ciphertext) from a provider that is
    the authority for it, `unproven` the hash of one it is not; `proven` means our own emailed code was right."""
    values = {key: digest}
    if ENCRYPTED[key]:
        values[ENCRYPTED[key]] = encrypted
    found = token_user(db, authorization)
    session_user = found[0] if found else None
    user = db.scalars(select(User).where(getattr(User, key) == digest)).first()
    if link:  # explicit linking to the signed-in account
        me = recent_user(db, authorization)
        if me.is_guest:
            raise HTTPException(409, "signInFirst")
        if user and user.id != me.id:
            raise HTTPException(409, "identityInUse")
        if getattr(me, key) not in (None, digest):
            raise HTTPException(409, "identityAlreadySet")
        _set(me, values)
        user = me
    elif user is None and (email or unproven):
        # accounts are joined on an identical email only when the provider is the authority for it
        user = db.scalars(select(User).where(User.email_hash == (email[0] if email else unproven))).first()
        if user:
            if not email or _protected(db, user, user.email_hash):
                raise HTTPException(409, "emailSignInNeeded")  # sign in with the emailed code, then link
            if getattr(user, key):
                raise HTTPException(409, "identityAlreadySet")
            _set(user, values)
    guest = session_user if session_user and session_user.is_guest else None
    if email and email[0] in admin_hashes():
        email = None  # an admin address is taken from our own email code only
    upgraded = guest is not None and (user is None or user.id == guest.id)
    if user is None:
        user = guest or User(id=new_id())
        _set(user, values)
        db.add(user)
    if email and not user.email_hash and not db.scalars(select(User).where(User.email_hash == email[0])).first():
        user.email_hash, user.email_enc = email
    if proven:
        user.email_proven = True
    if upgraded:  # the guest's token must not open the account
        user.token_version = (user.token_version or 0) + 1
    db.flush()
    if guest and guest.id != user.id:
        _adopt(db, guest, user)
    for model in (Kundli, KundliUpload):
        for item in db.scalars(select(model).where(model.user_id == user.id)):
            item.expires_at = None
    db.commit()
    return {"token": issue_token(db, user), "guest": False}
