"""S4-S6 of change order 16: the free sample month, renewal notices, skip and receipts, written questions, settings,
family members and deletion. Owner: agent D. The routes are in routes.py.

`run_one` is the worker's step: each call does at most one thing and commits it, and every step leaves a mark (a
`RenewalCycle`, `FreeSample.asked_at` or a removed `DeletionRequest`) so that nothing is done twice. It runs whatever
the `subscriptions` flag says: money already taken or promised is always followed up."""

import json
import logging
import secrets
from datetime import date, datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import delete, func, select, update
from sqlalchemy.orm import Session

from backend import i18n
from backend.app import notices, privacy
from backend.app.assistant import in_distress
from backend.app.consult.models import Astrologer
from backend.app.consult.moderation import plain_text
from backend.app.db import Consent, Profile, User, now
from backend.app.flags import enabled
from backend.app.money import billing, core
from backend.app.money.gateway import Rejected, get_gateway
from backend.app.money.ledger import insert_if_missing
from backend.app.money.models import Entitlement, Invoice, MoneySetting, Payment, Subscription
from backend.app.schemas import BirthData, Karma
from backend.app.security import decrypt, encrypt, keyed_hash, new_id
from backend.app.service import compute
from backend.narrator.composer import RulesNarrator
from backend.narrator.questions import classify
from backend.narrator.schema import Person, Question
from backend.updates import contract
from backend.updates.models import (
    DeletionRequest,
    FreeSample,
    ProfileMember,
    RenewalCycle,
    UpdateMessage,
    UpdateSend,
    UpdateSettings,
    UpdateState,
    WhatsAppContact,
    WrittenQuestion,
)

log = logging.getLogger(__name__)
NOTICE_VERSION = "1"  # of texts/subscription.yaml notice_*; a changed text gets a new version
NOTICE_SECTIONS = ("data", "purpose", "consent", "retention", "family", "rights")
MAX_MEMBERS = 3  # beside the holder (S4.1: four profiles)
REVIEWER_KEY = "updates_reviewer"  # MoneySetting: the astrologer who reviews written questions
ADULT = 18
RETRY = timedelta(hours=1)
RECEIPT_WINDOW = timedelta(days=7)
MAX_PARAM_KEY = 47  # "<32 hex>:<key>" must fit WrittenQuestion.idempotency_key (80)
QUEUED = "in_review"  # stored for "queued_review" (13 characters): WrittenQuestion.status holds 12


def _t(key: str, lang: str) -> str:
    return contract.text("subscription", key, lang)


def _iso(at: datetime | None) -> str | None:
    return at.isoformat() + "Z" if at else None


def _ist(at: datetime) -> date:
    return (at + timedelta(minutes=330)).date()


def _lock_user(db: Session, user_id: str) -> User:
    """One change of one account at a time (PostgreSQL)."""
    return db.scalars(select(User).where(User.id == user_id).with_for_update()
                      .execution_options(populate_existing=True)).one()  # fmt: skip


# -- people and age ----------------------------------------------------------------------------------------


def age_of(profile: Profile, on: date) -> int:
    born = date.fromisoformat(decrypt(profile.data_enc)["birth"]["birth_date"])
    return on.year - born.year - ((on.month, on.day) < (born.month, born.day))


def minor_self(db: Session, user_id: str) -> bool:
    """Whether the account's own profile says its holder is under 18 (S6.2)."""
    rows = db.scalars(select(Profile).where(Profile.user_id == user_id, Profile.relation == "self"))
    return any(age_of(r, _ist(now())) < ADULT for r in rows)


def need_adult(db: Session, user: User) -> None:
    """Plans, the free month and the settings belong to an adult's own account."""
    if user.is_guest:
        raise HTTPException(403, "signInFirst")
    if user.age_confirmed_at is None or minor_self(db, user.id):
        raise HTTPException(403, "ageNeeded")


# -- plans -------------------------------------------------------------------------------------------------


def running(db: Session, user_id: str, at: datetime | None = None) -> Subscription | None:
    query = select(Subscription).where(Subscription.user_id == user_id, Subscription.status == "active",
                                       Subscription.period_end > (at or now()))  # fmt: skip
    return db.scalars(query.order_by(Subscription.period_end.desc())).first()


def _plan(db: Session, plan_id: str) -> dict:
    return billing.plans(db).get(plan_id, {})


def quota_of(db: Session, user_id: str) -> int:
    sub = running(db, user_id)
    if sub is None or "written_questions" not in contract.grants(db, user_id):
        return 0
    return _plan(db, sub.plan_id).get("questions_per_year", 0)


def plan_year_start(db: Session, user_id: str, today: date) -> date:
    """Plan years run from the first paid subscription charge ever, so that cancelling and buying again does not
    bring a new quota."""
    first = db.scalar(select(func.min(Payment.created_at)).where(
        Payment.user_id == user_id, Payment.product_type == "subscription", Payment.status.in_(core.PAID),
        Payment.ungranted.is_(False)))  # fmt: skip
    anchor = _ist(first) if first else today
    return anchor + timedelta(days=365 * max(0, (today - anchor).days // 365))


def used_questions(db: Session, user_id: str) -> int:
    start = plan_year_start(db, user_id, _ist(now()))
    return db.scalar(select(func.count()).select_from(WrittenQuestion).where(
        WrittenQuestion.user_id == user_id, WrittenQuestion.plan_year_start == start))  # fmt: skip


def _cycle(db: Session, sub: Subscription, debit_at: datetime, plan_id: str, amount: int) -> RenewalCycle:
    """The row of one coming debit, made if missing, locked until commit."""
    insert_if_missing(db, RenewalCycle, id=new_id(), user_id=sub.user_id, subscription_id=sub.id, plan_id=plan_id,
                      debit_at=debit_at, amount_paise=amount)  # fmt: skip
    return db.scalars(select(RenewalCycle).where(
        RenewalCycle.subscription_id == sub.id, RenewalCycle.debit_at == debit_at).with_for_update()
        .execution_options(populate_existing=True)).one()  # fmt: skip


def debit_amount(db: Session, sub: Subscription) -> int:
    """What the gateway will take: the plan's price, or the lower price the last renewal was charged."""
    full = sub.plan_amount_paise or _plan(db, sub.plan_id).get("price_paise") or 0
    charges = db.scalars(select(Payment.amount_paise).where(
        Payment.target_id == sub.id, Payment.status.in_(core.PAID), Payment.ungranted.is_(False))
        .order_by(Payment.created_at.desc(), Payment.id.desc()).limit(2)).all()  # fmt: skip
    return charges[0] if len(charges) > 1 and charges[0] < full else full


def _debits(sub: Subscription) -> bool:
    """Whether the gateway will charge this mandate again (stores send their own notices)."""
    return sub.path == "gateway" and sub.mandate_live and not sub.mandate_cancel and not sub.cancel_at_period_end


def view(db: Session, user: User) -> dict:
    at = now()
    sub = running(db, user.id, at)
    sample = db.get(FreeSample, user.id)
    sampling = sample is not None and sample.ends_at > at
    plan_id, status, end, cancels, next_debit = None, "none", None, False, None
    if sub:
        plan_id, status, end, cancels = sub.plan_id, sub.status, sub.period_end, sub.cancel_at_period_end
        if _debits(sub):
            skip = db.scalar(select(RenewalCycle.id).where(
                RenewalCycle.subscription_id == sub.id, RenewalCycle.debit_at == sub.period_end,
                RenewalCycle.skip_requested_at.is_not(None)))  # fmt: skip
            next_debit = {"at": _iso(sub.period_end), "amount_paise": debit_amount(db, sub),
                          "skip_requested": skip is not None}  # fmt: skip
    elif sampling:
        plan_id, status, end = f"{contract.config()['billing']['sample_plan']}_monthly", "sample", sample.ends_at
    return {
        "plan_id": plan_id, "tier": _plan(db, plan_id).get("tier") if plan_id else None, "status": status,
        "period_end": _iso(end), "cancel_at_period_end": cancels, "grants": sorted(contract.grants(db, user.id, at)),
        "next_debit": next_debit,
        "sample": {"available": sample is None and sub is None, "ends_at": _iso(sample.ends_at) if sample else None},
        "questions": {"quota": quota_of(db, user.id), "used": used_questions(db, user.id)},
    }  # fmt: skip


def start_sample(db: Session, user: User) -> dict:
    """The free month: our own entitlements, no payment method, once per account (S4.4). Asking again while it runs
    changes nothing. The caller commits."""
    need_adult(db, user)
    _lock_user(db, user.id)
    sample = db.get(FreeSample, user.id)
    if sample:
        if sample.ends_at > now():
            return view(db, user)
        raise HTTPException(409, "sampleUsed")
    if running(db, user.id):
        raise HTTPException(409, "activeSubscription")
    conf = contract.config()["billing"]
    sample = FreeSample(user_id=user.id, id=new_id(), ends_at=now() + timedelta(days=conf["sample_days"]))
    db.add(sample)
    for key in _plan(db, f"{conf['sample_plan']}_monthly").get("grants", []):
        db.add(Entitlement(id=new_id(), user_id=user.id, key=key, subscription_id=sample.id,
                           expires_at=sample.ends_at))  # fmt: skip
    db.flush()
    return view(db, user)


# -- skip one renewal (S4.2) -------------------------------------------------------------------------------


def _pause(sub: Subscription) -> None:
    """Raises when the gateway has not accepted it."""
    gateway = get_gateway()
    try:
        gateway.pause_subscription(sub.provider_ref)
    except Rejected:
        if gateway.subscription_status(sub.provider_ref) != "paused":  # a repeat finds it paused already
            raise


def _resume(sub: Subscription) -> None:
    gateway = get_gateway()
    try:
        gateway.resume_subscription(sub.provider_ref)
    except Rejected:
        if gateway.subscription_status(sub.provider_ref) == "paused":
            raise


def _confirm_skip(db: Session, cycle: RenewalCycle, at: datetime) -> None:
    cycle.skipped_at = at
    contract.service_notice(db, cycle.user_id, "renewalSkipped", {"at": _iso(cycle.debit_at)})


def skip_renewal(db: Session, user: User) -> dict:
    """Skip the next debit of the running mandate. The wish is committed before the gateway is told, so that a
    mandate the gateway paused is always known and resumed."""
    sub = running(db, user.id)
    if sub is None:
        raise HTTPException(404, "not found")
    sub = db.get(Subscription, sub.id, with_for_update=True, populate_existing=True)
    if sub.path != "gateway":
        raise HTTPException(409, "skipInStore")
    if not _debits(sub):
        raise HTTPException(409, "nothingToSkip")
    cycle = _cycle(db, sub, sub.period_end, sub.plan_id, debit_amount(db, sub))
    cycle_id = cycle.id
    if cycle.skipped_at is None:
        cycle.skip_requested_at = cycle.skip_requested_at or now()
        db.commit()
        cycle = db.get(RenewalCycle, cycle_id, with_for_update=True, populate_existing=True)
        sub = db.get(Subscription, cycle.subscription_id)
        if cycle.skipped_at is None:
            try:
                _pause(sub)
                _confirm_skip(db, cycle, now())
            except Rejected as error:
                cycle.skip_requested_at = None
                db.commit()
                raise HTTPException(409, "skipRefused") from error
            except Exception as error:  # no answer: the worker tries again
                log.warning("a renewal was not skipped yet: %s", type(error).__name__)
                sub.mandate_retry_at = now() + RETRY
    db.commit()
    return {"at": _iso(cycle.debit_at), "skip_requested": True, "confirmed": cycle.skipped_at is not None}


# -- the worker's steps ------------------------------------------------------------------------------------


def _not_before(column, at: datetime):
    return (column.is_(None)) | (column <= at)


def _pre_debit(db: Session, at: datetime) -> bool:
    hours = contract.config()["billing"]["pre_debit_notice_hours"]
    done = select(RenewalCycle.id).where(
        RenewalCycle.subscription_id == Subscription.id, RenewalCycle.debit_at == Subscription.period_end,
        (RenewalCycle.notice_at.is_not(None)) | (RenewalCycle.skip_requested_at.is_not(None)))  # fmt: skip
    sub = db.scalars(select(Subscription).where(
        Subscription.status == "active", Subscription.path == "gateway", Subscription.mandate_live,
        Subscription.mandate_cancel == "", Subscription.cancel_at_period_end.is_(False),
        Subscription.period_end > at, Subscription.period_end <= at + timedelta(hours=hours), ~done.exists())
        .order_by(Subscription.period_end).limit(1).with_for_update(skip_locked=True)
        .execution_options(populate_existing=True)).first()  # fmt: skip
    if sub is None:
        return False
    amount = debit_amount(db, sub)
    cycle = _cycle(db, sub, sub.period_end, sub.plan_id, amount)
    if cycle.notice_at is None:
        if sub.period_end - at < timedelta(hours=24):  # later than the e-mandate rules allow: staff should know
            core.alert(db, "latePreDebitNotice", sub.id)
        contract.service_notice(db, sub.user_id, "preDebitNotice", {
            "at": _iso(sub.period_end), "amount_paise": amount, "plan_id": sub.plan_id,
            "plan": _plan(db, sub.plan_id).get("name_key", "")})  # fmt: skip
        cycle.notice_at = at
    db.commit()
    return True


def _reminder(db: Session, at: datetime) -> bool:
    days = contract.config()["billing"]["renewal_reminder_days"]
    yearly = [k for k, p in billing.plans(db).items() if p.get("period_days", 0) >= 365]
    done = select(RenewalCycle.id).where(
        RenewalCycle.subscription_id == Subscription.id, RenewalCycle.debit_at == Subscription.period_end,
        RenewalCycle.reminder_at.is_not(None))  # fmt: skip
    sub = db.scalars(select(Subscription).where(
        Subscription.status == "active", Subscription.plan_id.in_(yearly), Subscription.period_end > at,
        Subscription.period_end <= at + timedelta(days=days), ~done.exists())
        .order_by(Subscription.period_end).limit(1).with_for_update(skip_locked=True)
        .execution_options(populate_existing=True)).first()  # fmt: skip
    if sub is None:
        return False
    cycle = _cycle(db, sub, sub.period_end, sub.plan_id, debit_amount(db, sub))
    if cycle.reminder_at is None:
        contract.service_notice(db, sub.user_id, "renewalReminder", {
            "at": _iso(sub.period_end), "plan_id": sub.plan_id, "plan": _plan(db, sub.plan_id).get("name_key", ""),
            "renews": not sub.cancel_at_period_end})  # fmt: skip
        cycle.reminder_at = at
    db.commit()
    return True


def _skips(db: Session, at: datetime) -> bool:
    """A skip the gateway has not confirmed is sent again; a day after the skipped date the mandate is resumed.
    `receipt_at` of a skipped cycle (which never has a receipt) marks that this is done."""
    pending = (RenewalCycle.skip_requested_at.is_not(None), RenewalCycle.receipt_at.is_(None))
    query = (select(RenewalCycle).join(Subscription, Subscription.id == RenewalCycle.subscription_id)
             .where(*pending, _not_before(Subscription.mandate_retry_at, at),
                    ((RenewalCycle.skipped_at.is_(None)) & (RenewalCycle.debit_at > at))
                    | (RenewalCycle.debit_at <= at - timedelta(days=1)))
             .order_by(RenewalCycle.debit_at).limit(1)
             .with_for_update(skip_locked=True, of=RenewalCycle)
             .execution_options(populate_existing=True))  # fmt: skip
    cycle = db.scalars(query).first()
    if cycle is None:
        return False
    sub = db.get(Subscription, cycle.subscription_id, with_for_update=True, populate_existing=True)
    over = cycle.debit_at <= at - timedelta(days=1)
    try:
        if not sub.mandate_live:  # cancelled meanwhile: nothing is left to resume
            cycle.receipt_at = at
        elif over:
            _resume(sub)
            cycle.receipt_at = at
        else:
            _pause(sub)
            _confirm_skip(db, cycle, at)
    except Exception as error:
        log.warning("a mandate was not %s: %s", "resumed" if over else "paused", type(error).__name__)
        sub.mandate_retry_at = at + RETRY
    db.commit()
    return True


def _receipt(db: Session, at: datetime) -> bool:
    done = select(RenewalCycle.id).where(RenewalCycle.payment_id == Payment.id)
    payment = db.scalars(select(Payment).join(Invoice, Invoice.payment_id == Payment.id)
                         .join(User, User.id == Payment.user_id)
                         .join(Subscription, Subscription.id == Payment.target_id)
                         .where(Payment.product_type == "subscription", Payment.status == "paid",
                                Payment.ungranted.is_(False), Payment.created_at > at - RECEIPT_WINDOW,
                                ~done.exists())
                         .order_by(Payment.created_at).limit(1).with_for_update(skip_locked=True, of=Payment)
                         .execution_options(populate_existing=True)).first()  # fmt: skip
    if payment is None:
        return False
    sub = db.get(Subscription, payment.target_id)
    invoice = db.scalars(select(Invoice).where(Invoice.payment_id == payment.id)).one()
    if db.scalar(select(RenewalCycle.id).where(RenewalCycle.payment_id == payment.id)) is None:
        window = timedelta(days=3)  # the charge of an announced debit closes that debit's row
        cycle = db.scalars(select(RenewalCycle).where(
            RenewalCycle.subscription_id == sub.id, RenewalCycle.payment_id.is_(None),
            RenewalCycle.skip_requested_at.is_(None), RenewalCycle.debit_at >= payment.created_at - window,
            RenewalCycle.debit_at <= payment.created_at + window).with_for_update()).first()  # fmt: skip
        cycle = cycle or _cycle(db, sub, payment.created_at, payment.product_id, payment.amount_paise)
        contract.service_notice(db, payment.user_id, "paymentReceipt", {
            "at": _iso(invoice.issued_at), "amount_paise": payment.amount_paise, "invoice_id": invoice.id,
            "invoice_number": invoice.number, "payment_id": payment.id,
            "plan": _plan(db, payment.product_id).get("name_key", "")})  # fmt: skip
        cycle.payment_id, cycle.receipt_at = payment.id, at
    db.commit()
    return True


def _sample_end(db: Session, at: datetime) -> bool:
    """Ask before the free month ends. Nothing converts by itself (S4.4)."""
    ask = timedelta(days=contract.config()["billing"]["sample_ask_days"])
    sample = db.scalars(select(FreeSample).where(FreeSample.asked_at.is_(None), FreeSample.ends_at <= at + ask)
                        .order_by(FreeSample.ends_at).limit(1).with_for_update(skip_locked=True)
                        .execution_options(populate_existing=True)).first()  # fmt: skip
    if sample is None:
        return False
    if running(db, sample.user_id, at) is None:  # someone who has bought a plan is not asked
        contract.service_notice(db, sample.user_id, "sampleEnding", {"at": _iso(sample.ends_at)})
    sample.asked_at = at
    db.commit()
    return True


# -- deletion (S6.4) ---------------------------------------------------------------------------------------


def _still_paying(db: Session, user_id: str, at: datetime) -> bool:
    live = select(Subscription.id).where(Subscription.user_id == user_id, Subscription.mandate_live,
                                         Subscription.mandate_cancel == "", Subscription.status != "pending",
                                         Subscription.cancel_at_period_end.is_(False))  # fmt: skip
    return running(db, user_id, at) is not None or db.scalar(live.limit(1)) is not None


def request_deletion(db: Session, user: User) -> dict:
    """The notice goes at once and the data 48 hours after it. Asking again changes nothing. The caller commits."""
    if user.is_guest:
        raise HTTPException(403, "signInFirst")
    _lock_user(db, user.id)
    row = db.get(DeletionRequest, user.id)
    if row is None:
        at = now()
        if _still_paying(db, user.id, at):
            raise HTTPException(409, "activeSubscription")
        after = at + timedelta(hours=contract.config()["billing"]["deletion_notice_hours"])
        row = DeletionRequest(user_id=user.id, delete_after=after, notice_at=at)
        db.add(row)
        contract.service_notice(db, user.id, "dataDeletionNotice", {"delete_after": _iso(after)})
        db.flush()
    return {"delete_after": _iso(row.delete_after)}


def cancel_deletion(db: Session, user: User) -> None:
    db.execute(delete(DeletionRequest).where(DeletionRequest.user_id == user.id))


def _delete(db: Session, at: datetime) -> bool:
    row = db.scalars(select(DeletionRequest).where(DeletionRequest.delete_after <= at)
                     .order_by(DeletionRequest.delete_after).limit(1).with_for_update(skip_locked=True)
                     .execution_options(populate_existing=True)).first()  # fmt: skip
    if row is None:
        return False
    user = db.get(User, row.user_id)
    if not _still_paying(db, row.user_id, at):  # bought again since: the request is dropped
        privacy.erase_stored(db, user)
        for model in (UpdateSettings, WhatsAppContact):
            db.execute(delete(model).where(model.user_id == user.id))
        db.execute(update(Consent).where(
            Consent.user_id == user.id, Consent.withdrawn_at.is_(None),
            Consent.purpose.in_(("storage", "email_updates", "whatsapp_updates"))).values(withdrawn_at=at))  # fmt: skip
        sample = db.get(FreeSample, user.id)  # the free month ends too; its row stays: once per account
        if sample:
            db.execute(update(Entitlement).where(Entitlement.subscription_id == sample.id,
                                                 Entitlement.revoked_at.is_(None)).values(revoked_at=at))  # fmt: skip
    db.delete(row)
    db.commit()
    return True


STEPS = (_pre_debit, _reminder, _skips, _receipt, _sample_end, _delete)


def run_one(db: Session, at: datetime | None = None) -> bool:
    current = at or now()
    if any(step(db, current) for step in STEPS):
        return True
    db.rollback()
    return False


# -- settings (S6.1) ---------------------------------------------------------------------------------------


def settings_view(db: Session, user_id: str) -> dict:
    prefs = contract.preferences(db, user_id)
    return {**prefs.model_dump(exclude={"paused_until"}), "paused_until": _iso(prefs.paused_until)}


def _settings_row(db: Session, user_id: str) -> UpdateSettings:
    _lock_user(db, user_id)
    row = db.get(UpdateSettings, user_id)
    if row is None:
        row = UpdateSettings(user_id=user_id, max_per_month=contract.config()["messages"]["max_per_month"])
        db.add(row)
    row.updated_at = now()
    return row


def save_settings(db: Session, user: User, values: dict) -> dict:
    """Replaces every setting. The caller commits."""
    need_adult(db, user)
    row = _settings_row(db, user.id)
    row.topics = json.dumps([t for t in contract.TOPICS if t in values["topics"]])
    row.channels = json.dumps([c for c in contract.CHANNELS if c in values["channels"]])
    row.lang, row.max_per_month = values["lang"], values["max_per_month"]
    row.mercury_station, row.paused_until = values["mercury_station"], values["paused_until"]
    db.flush()
    return settings_view(db, user.id)


def pause(db: Session, user: User, days: int) -> dict:
    """0 resumes."""
    need_adult(db, user)
    _settings_row(db, user.id).paused_until = now() + timedelta(days=days) if days else None
    db.flush()
    return settings_view(db, user.id)


def notice(lang: str) -> dict:
    return {"version": NOTICE_VERSION,
            "sections": [{"heading": _t(f"notice_{s}_h", lang), "text": _t(f"notice_{s}", lang)}
                         for s in NOTICE_SECTIONS]}  # fmt: skip


# -- family members (S6.2) ---------------------------------------------------------------------------------


def _member_view(row: ProfileMember) -> dict:
    return {"profile_id": row.profile_id, "status": row.status, "is_minor": row.is_minor}


def family(db: Session, user_id: str) -> list[dict]:
    rows = db.scalars(select(ProfileMember).where(ProfileMember.user_id == user_id)
                      .order_by(ProfileMember.created_at, ProfileMember.profile_id))  # fmt: skip
    return [_member_view(r) for r in rows]


def set_member(db: Session, user: User, profile_id: str, *, permission: bool, is_minor: bool, contact: str,
               parent_name: str, parent_relation: str) -> dict:  # fmt: skip
    """The holder adds a family profile: an adult gets a link to give their own consent, for a minor the holder's
    consent as parent is recorded. The caller commits."""
    need_adult(db, user)
    _lock_user(db, user.id)
    profile = db.get(Profile, profile_id)
    if profile is None or profile.user_id != user.id:
        raise HTTPException(404, "not found")
    if "family" not in contract.grants(db, user.id):
        raise HTTPException(403, "noFamilyPlan")
    if profile.relation == "self":
        raise HTTPException(409, "ownProfile")
    if not permission:
        raise HTTPException(422, "needPermission")
    if not notices.holds(db, user.id, "storage"):
        raise HTTPException(422, "needConsent")
    if (age_of(profile, _ist(now())) < ADULT) != is_minor:  # the birth date on the profile decides
        raise HTTPException(422, "ageMismatch")
    if is_minor and not (parent_name and parent_relation):
        raise HTTPException(422, "parentNeeded")
    taken = db.scalar(select(func.count()).select_from(ProfileMember).where(
        ProfileMember.user_id == user.id, ProfileMember.profile_id != profile_id,
        ProfileMember.status.in_(("invited", "active"))))  # fmt: skip
    if taken >= MAX_MEMBERS:
        raise HTTPException(409, "familyFull")
    row = db.get(ProfileMember, profile_id)
    if row is None:
        row = ProfileMember(profile_id=profile_id, user_id=user.id)
        db.add(row)
    elif row.status == "active" and row.is_minor == is_minor:
        return _member_view(row)
    at = now()
    row.is_minor, row.permission_at = is_minor, at
    row.consented_at = row.parent_consent_at = row.parent_enc = None
    row.invite_hash = row.invite_expires_at = None
    row.contact_enc = encrypt(contact) if contact else None
    if is_minor:
        row.status, row.parent_consent_at, row.consent_version = "active", at, NOTICE_VERSION
        row.parent_enc = encrypt({"name": parent_name, "relation": parent_relation, "user_id": user.id})
        db.flush()
        return _member_view(row)
    token = secrets.token_urlsafe(24)
    row.status, row.consent_version = "invited", ""
    row.invite_hash = keyed_hash("invite:" + token)
    row.invite_expires_at = at + timedelta(days=contract.config()["family"]["invite_days"])
    db.flush()
    link = invite_url(token)
    if contact and "@" in contact:  # a member who already has an account also sees it in their inbox
        invited = db.scalar(select(User.id).where(User.email_hash == keyed_hash("email:" + contact.lower())))
        if invited and invited != user.id:
            contract.service_notice(db, invited, "memberInvite", {"invite_url": link})
    return {**_member_view(row), "invite_url": link}


def invite_url(token: str) -> str:
    from backend.app.config import get_settings

    s = get_settings()
    base = (s.app_url or s.public_base_url).rstrip("/")
    return f"{base}/updates/invite/{token}"


def _drop_member_data(db: Session, row: ProfileMember) -> None:
    ids = db.scalars(select(UpdateMessage.id).where(UpdateMessage.profile_id == row.profile_id)).all()
    db.execute(update(UpdateSend).where(UpdateSend.message_id.in_(ids), UpdateSend.status == "queued")
               .values(status="skipped", error="withdrawn", params_enc=None))  # fmt: skip
    for model in (UpdateMessage, UpdateState):
        db.execute(delete(model).where(model.profile_id == row.profile_id))


def _end_member(db: Session, row: ProfileMember, status: str) -> None:
    row.status, row.consented_at, row.parent_consent_at = status, None, None
    _drop_member_data(db, row)


def remove_member(db: Session, user: User, profile_id: str) -> None:
    row = db.get(ProfileMember, profile_id)
    if row is None or row.user_id != user.id:
        raise HTTPException(404, "not found")
    row.invite_hash = row.invite_expires_at = row.contact_enc = None
    _end_member(db, row, "withdrawn")


def answer_invite(db: Session, token: str, consent: bool, version: str) -> dict:
    """The member's own answer. Consent can be given while the link is fresh, and withdrawn with it at any time.
    The caller commits."""
    row = db.scalars(select(ProfileMember).where(ProfileMember.invite_hash == keyed_hash("invite:" + token))
                     .with_for_update()).first()  # fmt: skip
    if row is None:
        raise HTTPException(404, "not found")
    if not consent:
        if row.status != "declined":
            _end_member(db, row, "withdrawn" if row.status in ("active", "withdrawn") else "declined")
        return _member_view(row)
    if version != NOTICE_VERSION:
        raise HTTPException(422, "unknownNotice")
    if row.status == "active":
        return _member_view(row)
    if row.invite_expires_at <= now():
        raise HTTPException(410, "inviteExpired")
    row.status, row.consented_at, row.consent_version = "active", now(), version
    return _member_view(row)


def lapse_minors(db: Session, at: datetime) -> int:
    """A member who has turned 18 is their own data principal: the parent's consent ends and they are asked
    themselves. Called from the hourly purge. The caller commits."""
    rows = db.scalars(select(ProfileMember).where(ProfileMember.is_minor, ProfileMember.status == "active")).all()
    grown = [r for r in rows if age_of(db.get(Profile, r.profile_id), _ist(at)) >= ADULT]
    for row in grown:
        row.is_minor = False
        _end_member(db, row, "withdrawn")
    return len(grown)


# -- written questions (S5) --------------------------------------------------------------------------------


def assigned_reviewer(db: Session) -> str | None:
    """The astrologer who reviews written answers, while consultations are on (S5.2)."""
    if not enabled(db, "consult_chat"):
        return None
    setting = db.get(MoneySetting, REVIEWER_KEY)
    astrologer = db.get(Astrologer, json.loads(setting.value)) if setting else None
    return astrologer.id if astrologer and astrologer.status == "approved" else None


def _card_text(card: dict) -> str:
    parts = [card.get("what"), card.get("daily"), card.get("reduces"), *card.get("actions", []), card.get("practice"),
             card.get("improves"), card.get("closing")]  # fmt: skip
    body = " ".join(p for p in parts if p)
    return f"{body} ({card['source']})" if body and card.get("source") else body


def engine_answer(profile: dict, topic: str, lang: str) -> str:
    """The rules narrator's answer (change orders 11, 13 and 15): each factor's guidance directly beneath it."""
    chart, _, report = compute(BirthData(**profile["birth"]))
    person = Person(first_name=profile["name"].split()[0],
                    questions=[Question(category="other", text="", topic=topic)],
                    track=Karma(**profile.get("karma") or {}).track_input())  # fmt: skip
    section = RulesNarrator().narrate(chart, report, person, lang, only=["question_1"]).sections[0]
    out = []
    for p in section.paragraphs:
        out += [p.text, *(_card_text(c) for c in p.cards), *p.notes]
    return "\n\n".join(dict.fromkeys(t for t in out if t))


def _reply(data: dict, status: str, lang: str) -> str:
    label = {"queued_review": "q_pending_label", "reviewed": "q_reviewed_label"}.get(status, "q_engine_label")
    return f"{data['answer']}\n\n{_t(label, lang)}\n{i18n.t('disclaimer', lang)}"


def _state(row: WrittenQuestion) -> str:
    return "queued_review" if row.status == QUEUED else row.status


def question_view(row: WrittenQuestion) -> dict:
    data = decrypt(row.data_enc) if row.data_enc else {}
    return {"id": row.id, "question": data.get("question"), "answer": data.get("answer"), "status": _state(row),
            "answered_by": row.answered_by, "created_at": _iso(row.created_at)}  # fmt: skip


def question_key(user_id: str, key: str) -> str:
    return f"{user_id}:{key if len(key) <= MAX_PARAM_KEY else keyed_hash(key)[:40]}"


def answer_question(db: Session, user_id: str, text: str, *, profile_id: str | None, key: str,
                    channel: str) -> tuple[str, str, WrittenQuestion | None]:  # fmt: skip
    """(outcome, reply, row). Only an answered question is stored and counted; `key` makes a repeat return the same
    reply. Commits."""
    lang = contract.preferences(db, user_id).lang
    text = " ".join(text.split())[:1000]
    if in_distress(text):  # before anything else: not counted, not stored, never sent anywhere
        return "care", i18n.t("careMessage", lang), None
    user = db.get(User, user_id)
    if user is None or user.delete_after is not None:
        return "noPlan", _t("q_noPlan", lang), None
    _lock_user(db, user_id)
    stored_key = question_key(user_id, key)
    earlier = db.scalars(select(WrittenQuestion).where(WrittenQuestion.idempotency_key == stored_key)).first()
    if earlier:
        db.commit()
        if not earlier.data_enc:  # erased since
            return "noProfile", _t("q_noProfile", lang), earlier
        data = decrypt(earlier.data_enc)
        return _state(earlier), _reply(data, _state(earlier), data["lang"]), earlier
    outcome = None
    quota = quota_of(db, user_id)
    if not quota:
        outcome = "noPlan"
    elif not notices.holds(db, user_id, "storage"):
        outcome = "noConsent"
    else:
        allowed = contract.eligible_profiles(db, user_id)
        chosen = profile_id or next(iter(allowed), None)
        # the question may be typed in another language than the settings say
        topic = next(filter(None, (classify(text, x) for x in (lang, *contract.LANGS))), None)
        if chosen not in allowed:
            outcome = "noProfile"
        elif used_questions(db, user_id) >= quota:
            outcome = "quota"
        elif topic is None:
            outcome = "unclear"
    if outcome:
        db.commit()
        return outcome, _t(f"q_{outcome}", lang), None
    answer = engine_answer(decrypt(db.get(Profile, chosen).data_enc), topic, lang)
    reviewer = assigned_reviewer(db)
    row = WrittenQuestion(
        id=new_id(), user_id=user_id, profile_id=chosen, plan_year_start=plan_year_start(db, user_id, _ist(now())),
        idempotency_key=stored_key, source_channel=channel, astrologer_id=reviewer,
        status=QUEUED if reviewer else "answered", answered_by="engine", answered_at=now(),
        data_enc=encrypt({"question": text, "answer": answer, "lang": lang}))  # fmt: skip
    db.add(row)
    if channel == "app":  # on WhatsApp the reply is the answer itself
        contract.service_notice(db, user_id, "questionAnswered", {"question_id": row.id})
    db.commit()
    return _state(row), _reply({"answer": answer}, _state(row), lang), row


def ask_question(db: Session, user_id: str, text: str, *, profile_id: str | None = None, key: str,
                 channel: str = "app") -> str:  # fmt: skip
    return answer_question(db, user_id, text, profile_id=profile_id, key=key, channel=channel)[1]


def review_answer(db: Session, astrologer_id: str, question_id: str, answer: str) -> dict:
    """The assigned astrologer confirms or rewrites the engine's draft. The caller commits."""
    row = db.get(WrittenQuestion, question_id, with_for_update=True, populate_existing=True)
    if row is None or row.astrologer_id != astrologer_id or not row.data_enc:
        raise HTTPException(404, "not found")
    answer = plain_text(answer).strip()
    if not answer:
        raise HTTPException(422, "badContent")
    data = decrypt(row.data_enc)
    if row.status == "reviewed":
        if data["answer"] != answer:
            raise HTTPException(409, "alreadyProcessed")
        return question_view(row)
    row.data_enc = encrypt({**data, "answer": answer})
    row.status, row.answered_by, row.answered_at = "reviewed", "astrologer", now()
    contract.service_notice(db, row.user_id, "questionAnswered", {"question_id": row.id})
    return question_view(row)
