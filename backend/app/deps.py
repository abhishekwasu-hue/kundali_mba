"""Shared route dependencies: database, signed-in user, roles and throttling."""

import hmac
import time
from datetime import timedelta
from typing import Annotated

from fastapi import Depends, Header, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.config import get_settings
from backend.app.db import User, UserRole, now
from backend.app.flags import database
from backend.app.security import TOKEN_DAYS, keyed_hash, limiter, make_token, read_token

RECENT_SECONDS = 600
STAFF_SESSION_SECONDS = 2 * 3600  # how long one second-step code opens the admin routes
STAFF_SECONDS = 8 * 3600
STAFF_ROLES = {"support", "moderator", "finance", "admin"}
# least privilege: a role lists only what it may do; later modules add their permissions here
ROLE_PERMISSIONS: dict[str, set[str]] = {
    "astrologer": {"consult.serve"},
    "support": {"tickets.handle", "disputes.review", "users.view", "users.support", "grievances.handle",
                "updates.view"},
    "moderator": {"reviews.moderate", "astrologers.manage"},
    "finance": {"money.view", "money.refund", "money.adjust", "money.payout", "disputes.review"},
    "admin": {"stats.view", "roles.grant", "content.edit", "tickets.handle", "reviews.moderate", "money.view",
              "money.refund", "money.adjust", "money.config", "money.payout", "disputes.review",
              "astrologers.manage", "users.view", "users.support", "grievances.handle", "audit.view", "flags.edit",
              "site.edit", "privacy.records", "store.manage", "updates.view", "updates.manage"},
}

DB = Annotated[Session, Depends(database)]


def admin_hashes() -> set[str]:
    return {keyed_hash("email:" + a.strip().lower()) for a in get_settings().admin_emails.split(",") if a.strip()}


def roles_of(db: Session, user: User) -> set[str]:
    found = set(db.scalars(select(UserRole.role).where(UserRole.user_id == user.id)))
    if user.email_proven and user.email_hash in admin_hashes():
        found.add("admin")
    return found | {"guest" if user.is_guest else "user"}


def issue_token(db: Session, user: User) -> str:
    staff = roles_of(db, user) & STAFF_ROLES
    return make_token(user.id, user.token_version or 0, STAFF_SECONDS if staff else TOKEN_DAYS * 86400)


def token_user(db: Session, authorization: str) -> tuple[User, int] | None:
    """The user of a bearer token that is genuine and not revoked, with the time of that sign-in."""
    claims = read_token(authorization.removeprefix("Bearer ").strip())
    if claims is None:
        return None
    user_id, issued, version = claims
    user = db.get(User, user_id)
    if user is None or (user.token_version or 0) != version:
        return None
    if time.time() - issued > STAFF_SECONDS and roles_of(db, user) & STAFF_ROLES:
        return None
    if user.last_seen_at is None or now() - user.last_seen_at > timedelta(hours=1):
        user.last_seen_at = now()  # guests are removed after a period without use
        db.commit()
    return user, issued


def current_user(db: DB, authorization: str = Header("")) -> User:
    found = token_user(db, authorization)
    if found is None:
        raise HTTPException(401, "not signed in")
    return found[0]


Me = Annotated[User, Depends(current_user)]


def recent_user(db: DB, authorization: str = Header("")) -> User:
    """For export and deletion: a signed-in account must have signed in within 10 minutes. A guest cannot."""
    found = token_user(db, authorization)
    if found is None:
        raise HTTPException(401, "not signed in")
    user, issued = found
    if not user.is_guest and time.time() - issued > RECENT_SECONDS:
        raise HTTPException(403, "recentSignInNeeded")
    return user


Recent = Annotated[User, Depends(recent_user)]


def _write_limit(me: Me) -> None:
    if not limiter.allow(f"write:{me.id}", get_settings().write_limit_per_hour):
        raise HTTPException(429, "rateLimited")


write_limit = Depends(_write_limit)


def staff_session(user: User) -> str:
    """Proof that the second step was passed; it dies with the sign-in tokens (token_version)."""
    body = f"{user.id}.{user.token_version or 0}.{int(time.time()) + STAFF_SESSION_SECONDS}"
    return f"{body}.{keyed_hash('staff:' + body)}"


def need_second_step(user: User, value: str) -> None:
    settings = get_settings()
    if not (settings.staff_totp or settings.production):  # production cannot switch it off
        return
    body, _, signature = value.rpartition(".")
    parts = body.split(".")
    if not (hmac.compare_digest(signature.encode(), keyed_hash("staff:" + body).encode()) and len(parts) == 3
            and parts[0] == user.id and parts[1] == str(user.token_version or 0) and parts[2].isdigit()
            and int(parts[2]) > time.time()):  # fmt: skip
        raise HTTPException(403, "secondStepNeeded")


def require(role: str, permission: str):
    """Dependency for staff routes: the user holds `role` (or is admin) and that role allows `permission`."""

    def check(db: DB, me: Me, x_admin_session: str = Header("")) -> User:
        held = roles_of(db, me)
        acting = role if role in held else "admin" if "admin" in held else None
        if acting is None or permission not in ROLE_PERMISSIONS.get(acting, set()):
            raise HTTPException(403, "admin only" if role == "admin" else "forbidden")
        need_second_step(me, x_admin_session)
        return me

    return Depends(check)


def client_of(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def throttle(request: Request, name: str, limit: int) -> None:
    if not limiter.allow(f"{name}:{client_of(request)}", limit):
        raise HTTPException(429, "rateLimited")
