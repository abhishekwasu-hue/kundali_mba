"""Module A: sign-in by phone, Google or Apple; /me, profiles, consents, export and deletion."""

import hmac
import json
from datetime import timedelta
from pathlib import Path

from fastapi import APIRouter, Header, HTTPException, Request, Response
from sqlalchemy import delete, func, select, update

from backend.app import idtoken, notices, otp, privacy, service
from backend.app.config import get_settings
from backend.app.db import (
    AlertState,
    AssistantQuestion,
    Consent,
    Device,
    Export,
    HoroscopeCache,
    Matching,
    MuhurtaSearch,
    Notification,
    Profile,
    ProfileHistory,
    SentenceSeen,
    now,
)
from backend.app.deps import DB, Me, Recent, client_of, roles_of, throttle, write_limit
from backend.app.flags import enabled, feature
from backend.app.money.models import ReportOrder
from backend.app.notify import notify
from backend.app.schemas import ConsentIn, IdTokenIn, MePatch, PhoneRequest, PhoneVerify, ProfileIn
from backend.app.security import (
    decrypt,
    decrypt_bytes,
    encrypt,
    keyed_hash,
    limiter,
    new_id,
)
from backend.app.signin import sign_in
from backend.app.sms import get_sms_sender
from backend.app.vastu import privacy as vastu_privacy
from backend.updates.compose import forget_unsent
from backend.updates.contract import ProviderError
from backend.updates.models import ProfileMember, UpdateMessage, UpdateState, WrittenQuestion
from engine import compute_chart
from engine.ephemeris import EphemerisRangeError
from engine.timezones import TimeZoneError

router = APIRouter(prefix="/api/v1", tags=["A"])
NONCE_SECONDS = 600
MAX_PROFILES = 20
MAX_HISTORY = 50  # earlier birth details kept per profile


# -- sign-in -----------------------------------------------------------------------------------------------


@router.post("/auth/phone/request", status_code=202, dependencies=[feature("signin_phone")])
def phone_request(request: Request, db: DB, body: PhoneRequest):
    throttle(request, "otp", get_settings().otp_limit_per_hour)
    digest = keyed_hash("phone:" + body.phone)
    otp.send_allowed(digest, client_of(request))
    try:
        sender = get_sms_sender()
    except RuntimeError as error:
        raise HTTPException(503, "somethingWrong") from error
    if not limiter.allow("sms-day", get_settings().sms_daily_cap, 86400):
        raise HTTPException(429, "rateLimited")
    try:
        sender.send(body.phone, otp.issue(db, digest))
    except ProviderError as error:  # the provider refused; no number or code is in it
        raise HTTPException(503, "somethingWrong") from error
    return {"sent": True}


@router.post("/auth/phone/verify", dependencies=[feature("signin_phone")])
def phone_verify(request: Request, db: DB, body: PhoneVerify, authorization: str = Header("")):
    throttle(request, "otp-verify", 30)
    digest = keyed_hash("phone:" + body.phone)
    otp.redeem(db, digest, body.code, client_of(request))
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
    unproven = None  # an address the provider names but is not the authority for
    if claims.get("email") and claims.get("email_verified") in (True, "true"):
        address = str(claims["email"]).strip().lower()
        hashed = keyed_hash("email:" + address)
        # Google speaks for gmail.com and for Workspace domains (`hd`) only
        if provider != "google" or address.endswith("@gmail.com") or claims.get("hd"):
            email = (hashed, encrypt(address))
        else:
            unproven = hashed
    digest = keyed_hash(f"{provider}:{claims['sub']}")
    return sign_in(db, authorization, f"{provider}_sub", digest, email=email, unproven=unproven, link=body.link)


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


@router.patch("/me", dependencies=[write_limit])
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


def _need_storage(db: DB, me) -> None:
    if not notices.active(db, me, "storage"):
        raise HTTPException(422, "needConsent")


def _profile(row: Profile) -> dict:
    return {
        "id": row.id, **decrypt(row.data_enc), "relation": row.relation,
        "permission_confirmed": row.permission_confirmed_at is not None, "daily_horoscope": row.daily_horoscope,
    }  # fmt: skip


def _apply(row: Profile, body: ProfileIn) -> None:
    if body.relation != "self" and not (body.permission_confirmed or row.permission_confirmed_at):
        raise HTTPException(422, "needPermission")
    service.check_person(body)
    try:  # a time or date the engine cannot read is refused now, not when the profile is first used
        compute_chart(service.birth_input(body.birth))
    except EphemerisRangeError as error:
        raise HTTPException(422, error.code) from error
    except TimeZoneError as error:
        raise HTTPException(422, "badTime") from error
    row.relation, row.daily_horoscope = body.relation, body.daily_horoscope
    if body.permission_confirmed:
        row.permission_confirmed_at = row.permission_confirmed_at or now()
    data = body.model_dump(mode="json", exclude={"relation", "permission_confirmed", "daily_horoscope"})
    if "complete" not in body.model_fields_set and row.data_enc:  # a form without it does not erase it
        data["complete"] = decrypt(row.data_enc).get("complete")
    row.data_enc = encrypt(data)


@router.get("/profiles")
def list_profiles(db: DB, me: Me):
    rows = db.scalars(select(Profile).where(Profile.user_id == me.id).order_by(Profile.created_at))
    items = [_profile(r) for r in rows]
    return {"items": items, "next_cursor": None, "profiles": items}  # `profiles`: the Phase 1 name


@router.post("/profiles", status_code=201, dependencies=[write_limit])
def create_profile(db: DB, me: Me, body: ProfileIn):
    if db.scalar(select(func.count()).select_from(Profile).where(Profile.user_id == me.id)) >= MAX_PROFILES:
        raise HTTPException(409, "too many profiles")
    _need_storage(db, me)
    row = Profile(id=new_id(), user_id=me.id)
    _apply(row, body)
    db.add(row)
    db.commit()
    return {"id": row.id}


def _drop_derived(db: DB, profile_id: str, edited: bool = False) -> None:
    """What was made from a profile's birth details."""
    models = (HoroscopeCache, SentenceSeen, AlertState, ProfileMember)
    if edited:  # the sent messages and the planner's memory stay: the month's cap holds
        forget_unsent(db, profile_id)
    else:
        models += (UpdateState, UpdateMessage)
    for model in models:
        db.execute(delete(model).where(model.profile_id == profile_id))


@router.put("/profiles/{profile_id}", dependencies=[write_limit])
def update_profile(profile_id: str, db: DB, me: Me, body: ProfileIn):
    row = _owned(db, profile_id, me)
    _need_storage(db, me)
    before = decrypt(row.data_enc)["birth"]
    _apply(row, body)
    if before != body.birth.model_dump(mode="json"):
        _drop_derived(db, row.id, edited=True)
        db.add(ProfileHistory(profile_id=row.id, user_id=me.id, birth_enc=encrypt(before)))
        db.flush()
        old = db.scalars(select(ProfileHistory.id).where(ProfileHistory.profile_id == row.id)
                         .order_by(ProfileHistory.id.desc()).offset(MAX_HISTORY)).all()  # fmt: skip
        if old:
            db.execute(delete(ProfileHistory).where(ProfileHistory.id.in_(old)))
    db.commit()
    return {"id": profile_id}


@router.delete("/profiles/{profile_id}", status_code=204, dependencies=[write_limit])
def delete_profile(profile_id: str, db: DB, me: Me):
    row = _owned(db, profile_id, me)
    db.execute(delete(ProfileHistory).where(ProfileHistory.profile_id == row.id))
    _drop_derived(db, row.id)
    privacy.wipe_report_orders(db, ReportOrder.profile_id == row.id)
    db.execute(update(WrittenQuestion).where(WrittenQuestion.profile_id == row.id)
               .values(data_enc=None, profile_id=None))
    db.execute(update(AssistantQuestion).where(AssistantQuestion.profile_id == row.id)
               .values(data_enc=None, profile_id=None))
    db.execute(delete(Matching).where((Matching.a_profile_id == row.id) | (Matching.b_profile_id == row.id)))
    for search in db.scalars(select(MuhurtaSearch).where(MuhurtaSearch.user_id == me.id)):
        if row.id in decrypt(search.data_enc)["request"].get("profile_ids", []):
            db.delete(search)
    for note in db.scalars(select(Notification).where(Notification.user_id == me.id, Notification.kind == "alerts")):
        if decrypt(note.payload_enc)["params"].get("profile_id") == row.id:
            db.delete(note)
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


@router.get("/notices")
def list_notices(db: DB):
    """The current version of each consent notice; only published versions are accepted."""
    return {"items": [{"purpose": p, "version": v[-1]} for p, v in notices.NOTICES.items()
                      if notices.NOTICE_FLAG.get(p) is None or enabled(db, notices.NOTICE_FLAG[p])],
            "next_cursor": None}


@router.post("/me/consents", status_code=201, dependencies=[write_limit])
def give_consent(db: DB, me: Me, body: ConsentIn):
    if not notices.published(body.purpose, body.version):
        raise HTTPException(422, "unknownNotice")
    notices.give(db, me, body.purpose, body.version)
    db.commit()
    return {"purpose": body.purpose, "version": body.version}


@router.delete("/me/consents/{purpose}", status_code=204, dependencies=[write_limit])
def withdraw_consent(purpose: str, db: DB, me: Me, erase: bool = False):
    """Withdrawing `storage` stops new storage; `erase=true` also removes the saved profiles and kundlis."""
    rows = notices.active(db, me, purpose)
    erasing = erase and purpose == "storage"
    if not rows and not erasing:
        raise HTTPException(404, "not found")
    for row in rows:
        row.withdrawn_at = now()
    if purpose == "storage":
        vastu_privacy.withdraw_shares(db, me.id)
    if erasing:
        privacy.erase_stored(db, me)
    elif purpose == "storage":
        notify(db, me.id, "account", "storageWithdrawn")  # the app offers erasure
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


def schedule_deletion(db: DB, me, by_staff: bool = False) -> dict:
    if code := privacy.blocker(db, me):
        raise HTTPException(409, code)
    if me.delete_after is not None and me.delete_by_staff and not by_staff:
        me.delete_by_staff = False  # the person asked too: the request is now theirs
    if me.delete_after is None:
        me.delete_by_staff = by_staff
        me.delete_after = now() + timedelta(days=get_settings().account_delete_after_days)
        notify(db, me.id, "account", "deletionScheduled", {"delete_after": me.delete_after.isoformat() + "Z"})
    db.commit()  # also keeps the caller's audit row when nothing else changed
    return {"delete_after": me.delete_after.isoformat() + "Z"}


@router.post("/me/delete", status_code=202)
def request_deletion(db: DB, me: Recent):
    return schedule_deletion(db, me)


@router.delete("/me/delete", status_code=204, dependencies=[write_limit])
def cancel_deletion(db: DB, me: Me):
    me.delete_after, me.delete_by_staff = None, False
    db.commit()
