"""Module A: sign-in by phone, Google or Apple; /me, profiles, consents, export and deletion."""

import hmac
import json
from datetime import timedelta
from pathlib import Path

from fastapi import APIRouter, Header, HTTPException, Request, Response
from sqlalchemy import delete, func, select

from backend.app import idtoken, privacy
from backend.app.config import get_settings
from backend.app.db import Consent, Device, Export, OtpCode, Profile, ProfileHistory, now
from backend.app.deps import DB, Me, Recent, roles_of, throttle
from backend.app.flags import feature
from backend.app.notify import notify
from backend.app.schemas import ConsentIn, IdTokenIn, MePatch, PhoneRequest, PhoneVerify, ProfileIn
from backend.app.security import (
    decrypt,
    decrypt_bytes,
    encrypt,
    keyed_hash,
    limiter,
    new_id,
    new_otp,
)
from backend.app.signin import sign_in
from backend.app.sms import get_sms_sender

router = APIRouter(prefix="/api/v1", tags=["A"])
OTP_MINUTES, OTP_ATTEMPTS = 10, 5
NONCE_SECONDS = 600
MAX_PROFILES = 20


# -- sign-in -----------------------------------------------------------------------------------------------


@router.post("/auth/phone/request", status_code=202, dependencies=[feature("signin_phone")])
def phone_request(request: Request, db: DB, body: PhoneRequest):
    limit = get_settings().otp_limit_per_hour
    throttle(request, "otp", limit)
    digest = keyed_hash("phone:" + body.phone)
    if not limiter.allow(f"otp-address:{digest}", limit):
        raise HTTPException(429, "rateLimited")
    try:
        sender = get_sms_sender()
    except RuntimeError as error:
        raise HTTPException(503, "somethingWrong") from error
    code = new_otp()
    db.merge(OtpCode(email_hash=digest, code_hash=keyed_hash("otp:" + code),
                     expires_at=now() + timedelta(minutes=OTP_MINUTES), attempts=0))  # fmt: skip
    db.commit()
    sender.send(body.phone, code)
    return {"sent": True}


@router.post("/auth/phone/verify", dependencies=[feature("signin_phone")])
def phone_verify(request: Request, db: DB, body: PhoneVerify, authorization: str = Header("")):
    throttle(request, "otp-verify", 30)
    digest = keyed_hash("phone:" + body.phone)
    row = db.get(OtpCode, digest)
    if row is None or row.expires_at < now() or row.attempts >= OTP_ATTEMPTS:
        raise HTTPException(400, "badCode")
    if not hmac.compare_digest(row.code_hash, keyed_hash("otp:" + body.code)):
        row.attempts += 1
        db.commit()
        raise HTTPException(400, "badCode")
    db.delete(row)
    return sign_in(db, authorization, "phone_hash", digest, encrypted=encrypt(body.phone), link=body.link)


@router.post("/auth/nonce")
def nonce(request: Request):
    """A server-made, short-lived, single-use value for the Google or Apple token."""
    throttle(request, "nonce", 60)
    body = f"{new_id()}-{int(now().timestamp()) + NONCE_SECONDS}"
    return {"nonce": f"{body}-{keyed_hash('nonce:' + body)}"}


def _use_nonce(value: str) -> bool:
    body, _, signature = value.rpartition("-")
    expires = body.rpartition("-")[2]
    if not hmac.compare_digest(signature.encode(), keyed_hash("nonce:" + body).encode()):
        return False
    return int(expires) >= now().timestamp() and limiter.allow(f"nonce:{signature}", 1, NONCE_SECONDS)


def _provider_sign_in(provider: str, request: Request, db: DB, body: IdTokenIn, authorization: str) -> dict:
    throttle(request, "idtoken", 30)
    try:
        claims = idtoken.verify(provider, body.id_token, body.nonce)
    except idtoken.Unavailable as error:
        raise HTTPException(503, "somethingWrong") from error
    except idtoken.BadToken as error:
        raise HTTPException(401, "badIdToken") from error
    if not _use_nonce(body.nonce):
        raise HTTPException(401, "badIdToken")
    email = None
    if claims.get("email") and claims.get("email_verified") in (True, "true"):
        address = str(claims["email"]).strip().lower()
        email = (keyed_hash("email:" + address), encrypt(address))
    digest = keyed_hash(f"{provider}:{claims['sub']}")
    return sign_in(db, authorization, f"{provider}_sub", digest, email=email, link=body.link)


@router.post("/auth/google", dependencies=[feature("signin_google")])
def google(request: Request, db: DB, body: IdTokenIn, authorization: str = Header("")):
    return _provider_sign_in("google", request, db, body, authorization)


@router.post("/auth/apple", dependencies=[feature("signin_apple")])
def apple(request: Request, db: DB, body: IdTokenIn, authorization: str = Header("")):
    return _provider_sign_in("apple", request, db, body, authorization)


@router.post("/auth/logout", status_code=204)
def logout(db: DB, me: Me):
    """Every token of the account stops working, and its devices stop receiving pushes."""
    me.token_version = (me.token_version or 0) + 1
    db.execute(delete(Device).where(Device.user_id == me.id))
    db.commit()


# -- me ----------------------------------------------------------------------------------------------------


def _me(db: DB, me) -> dict:
    return {
        "id": me.id, "guest": me.is_guest, "lang": me.lang, "age_confirmed": me.age_confirmed_at is not None,
        "horoscope_profile_id": me.horoscope_profile_id, "roles": sorted(roles_of(db, me)),
        "email": decrypt(me.email_enc) if me.email_enc else None,
        "phone": decrypt(me.phone_enc) if me.phone_enc else None,
        "google": me.google_sub is not None, "apple": me.apple_sub is not None,
        "delete_after": me.delete_after.isoformat() + "Z" if me.delete_after else None,
    }  # fmt: skip


@router.get("/me")
def get_me(db: DB, me: Me):
    return _me(db, me)


@router.patch("/me")
def patch_me(db: DB, me: Me, body: MePatch):
    given = body.model_fields_set
    if "lang" in given:
        me.lang = body.lang
    if "age_confirmed" in given and body.age_confirmed is not None:
        me.age_confirmed_at = (me.age_confirmed_at or now()) if body.age_confirmed else None
    if "horoscope_profile_id" in given:
        if body.horoscope_profile_id:
            _owned(db, body.horoscope_profile_id, me)
        me.horoscope_profile_id = body.horoscope_profile_id
    db.commit()
    return _me(db, me)


# -- profiles ----------------------------------------------------------------------------------------------


def _owned(db: DB, profile_id: str, me) -> Profile:
    row = db.get(Profile, profile_id)
    if row is None or row.user_id != me.id:
        raise HTTPException(404, "not found")
    return row


def _profile(row: Profile) -> dict:
    return {
        "id": row.id, **decrypt(row.data_enc), "relation": row.relation,
        "permission_confirmed": row.permission_confirmed_at is not None, "daily_horoscope": row.daily_horoscope,
    }  # fmt: skip


def _apply(row: Profile, body: ProfileIn) -> None:
    if body.relation != "self" and not (body.permission_confirmed or row.permission_confirmed_at):
        raise HTTPException(422, "needPermission")
    row.relation, row.daily_horoscope = body.relation, body.daily_horoscope
    if body.permission_confirmed:
        row.permission_confirmed_at = row.permission_confirmed_at or now()
    data = body.model_dump(mode="json", exclude={"relation", "permission_confirmed", "daily_horoscope"})
    row.data_enc = encrypt(data)


@router.get("/profiles")
def list_profiles(db: DB, me: Me):
    rows = db.scalars(select(Profile).where(Profile.user_id == me.id).order_by(Profile.created_at))
    items = [_profile(r) for r in rows]
    return {"items": items, "next_cursor": None, "profiles": items}  # `profiles`: the Phase 1 name


@router.post("/profiles", status_code=201)
def create_profile(db: DB, me: Me, body: ProfileIn):
    if db.scalar(select(func.count()).select_from(Profile).where(Profile.user_id == me.id)) >= MAX_PROFILES:
        raise HTTPException(409, "too many profiles")
    row = Profile(id=new_id(), user_id=me.id)
    _apply(row, body)
    db.add(row)
    db.commit()
    return {"id": row.id}


@router.put("/profiles/{profile_id}")
def update_profile(profile_id: str, db: DB, me: Me, body: ProfileIn):
    row = _owned(db, profile_id, me)
    before = decrypt(row.data_enc)["birth"]
    _apply(row, body)
    if before != body.birth.model_dump(mode="json"):
        db.add(ProfileHistory(profile_id=row.id, user_id=me.id, birth_enc=encrypt(before)))
    db.commit()
    return {"id": profile_id}


@router.delete("/profiles/{profile_id}", status_code=204)
def delete_profile(profile_id: str, db: DB, me: Me):
    row = _owned(db, profile_id, me)
    db.execute(delete(ProfileHistory).where(ProfileHistory.profile_id == row.id))
    if me.horoscope_profile_id == row.id:
        me.horoscope_profile_id = None
    db.delete(row)
    db.commit()


@router.get("/profiles/{profile_id}/history")
def profile_history(profile_id: str, db: DB, me: Me):
    _owned(db, profile_id, me)
    rows = db.scalars(select(ProfileHistory).where(ProfileHistory.profile_id == profile_id)
                      .order_by(ProfileHistory.id.desc()).limit(100))  # fmt: skip
    items = [{"birth": decrypt(r.birth_enc), "changed_at": r.changed_at.isoformat() + "Z"} for r in rows]
    return {"items": items, "next_cursor": None}


# -- consents ----------------------------------------------------------------------------------------------


@router.get("/me/consents")
def list_consents(db: DB, me: Me):
    rows = db.scalars(select(Consent).where(Consent.user_id == me.id).order_by(Consent.id))
    items = [
        {"purpose": r.purpose, "version": r.version, "given_at": r.given_at.isoformat() + "Z",
         "withdrawn_at": r.withdrawn_at.isoformat() + "Z" if r.withdrawn_at else None}
        for r in rows
    ]  # fmt: skip
    return {"items": items, "next_cursor": None}


def _active(db: DB, me, purpose: str) -> list[Consent]:
    return list(db.scalars(select(Consent).where(
        Consent.user_id == me.id, Consent.purpose == purpose, Consent.withdrawn_at.is_(None))))  # fmt: skip


@router.post("/me/consents", status_code=201)
def give_consent(db: DB, me: Me, body: ConsentIn):
    active = _active(db, me, body.purpose)
    if not any(r.version == body.version for r in active):
        for row in active:
            row.withdrawn_at = now()
        db.add(Consent(user_id=me.id, purpose=body.purpose, version=body.version))
        db.commit()
    return {"purpose": body.purpose, "version": body.version}


@router.delete("/me/consents/{purpose}", status_code=204)
def withdraw_consent(purpose: str, db: DB, me: Me):
    rows = _active(db, me, purpose)
    if not rows:
        raise HTTPException(404, "not found")
    for row in rows:
        row.withdrawn_at = now()
    db.commit()


# -- export and deletion -----------------------------------------------------------------------------------


@router.post("/me/export", status_code=202)
def request_export(request: Request, db: DB, me: Recent):
    open_jobs = select(Export).where(Export.user_id == me.id, Export.status.in_(("queued", "running")))
    pending = db.scalars(open_jobs).first()
    if pending is None:
        throttle(request, "export", 5)
        pending = Export(id=new_id(), user_id=me.id)
        db.add(pending)
        db.commit()
    return {"id": pending.id, "status": pending.status}


@router.get("/me/export/{export_id}")
def get_export(export_id: str, db: DB, me: Recent):
    """The zip when it is ready; before that, the job's status."""
    row = db.get(Export, export_id)
    if row is None or row.user_id != me.id or (row.expires_at and row.expires_at < now()):
        raise HTTPException(404, "not found")
    if row.status != "ready" or not Path(row.path).is_file():
        status = "failed" if row.status in ("failed", "ready") else row.status
        return Response(json.dumps({"id": row.id, "status": status}), 200, media_type="application/json")
    return Response(decrypt_bytes(Path(row.path).read_bytes()), media_type="application/zip",
                    headers={"Content-Disposition": 'attachment; filename="my-data.zip"'})  # fmt: skip


def schedule_deletion(db: DB, me) -> dict:
    if code := privacy.blocker(db, me):
        raise HTTPException(409, code)
    if me.delete_after is None:
        me.delete_after = now() + timedelta(days=get_settings().account_delete_after_days)
        notify(db, me.id, "account", "deletionScheduled", {"delete_after": me.delete_after.isoformat() + "Z"})
        db.commit()
    return {"delete_after": me.delete_after.isoformat() + "Z"}


@router.post("/me/delete", status_code=202)
def request_deletion(db: DB, me: Recent):
    return schedule_deletion(db, me)


@router.delete("/me/delete", status_code=204)
def cancel_deletion(db: DB, me: Me):
    me.delete_after = None
    db.commit()
