"""One-time codes for email and phone: several may be live, and guesses are counted atomically."""

import hmac
from datetime import timedelta

from fastapi import HTTPException
from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from backend.app.db import OtpCode, now
from backend.app.security import keyed_hash, limiter, new_otp

MINUTES = 10
# A stranger who knows an address or number must not be able to lock its owner out, so what one network address may
# try is well below what a code survives.
ATTEMPTS = 5  # tries at one code from one network address
CODE_ATTEMPTS = 20  # tries at one code from all addresses together; then it is dead
VERIFY_PER_HOUR = 10  # tries at one account from one network address, however many codes were asked for


def issue(db: Session, identity: str) -> str:
    db.execute(delete(OtpCode).where(OtpCode.email_hash == identity,
                                     (OtpCode.expires_at < now()) | (OtpCode.attempts >= CODE_ATTEMPTS)))  # fmt: skip
    code = new_otp()
    db.merge(OtpCode(email_hash=identity, code_hash=keyed_hash("otp:" + code),
                     expires_at=now() + timedelta(minutes=MINUTES), attempts=0))  # fmt: skip
    db.commit()
    return code


def redeem(db: Session, identity: str, code: str, client: str) -> None:
    """Use up a right code, or raise. The caller's commit keeps the deletion."""
    if not limiter.allow(f"otp-verify-id:{identity}:{client}", VERIFY_PER_HOUR):
        raise HTTPException(429, "rateLimited")
    live = (OtpCode.email_hash == identity) & (OtpCode.expires_at >= now())
    newest = db.scalar(select(OtpCode.code_hash).where(live).order_by(OtpCode.expires_at.desc()).limit(1))
    # past its own tries an address no longer counts against the code; a new code gives it new tries
    if not newest or not limiter.allow(f"otp-try:{identity}:{client}:{newest}", ATTEMPTS, MINUTES * 60):
        raise HTTPException(400, "badCode")
    counted = db.execute(update(OtpCode).where(live, OtpCode.attempts < CODE_ATTEMPTS)
                         .values(attempts=OtpCode.attempts + 1))  # fmt: skip
    db.commit()
    if not counted.rowcount:
        raise HTTPException(400, "badCode")
    wanted = keyed_hash("otp:" + code)
    hashes = db.scalars(select(OtpCode.code_hash).where(live)).all()
    if not any(hmac.compare_digest(h, wanted) for h in hashes):
        raise HTTPException(400, "badCode")
    used = db.execute(delete(OtpCode).where(live, OtpCode.code_hash == wanted))
    if used.rowcount != 1:  # another request used it first
        raise HTTPException(400, "badCode")
    db.execute(delete(OtpCode).where(OtpCode.email_hash == identity))
