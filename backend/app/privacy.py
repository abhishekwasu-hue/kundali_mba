"""Data export and account deletion, both driven by the `personal` tag on database columns."""

import io
import json
import logging
import time
import zipfile
from collections.abc import Callable
from datetime import date, datetime, timedelta
from pathlib import Path

from sqlalchemy import delete, func, select, update
from sqlalchemy.orm import Session

from backend.app.booking.models import ServiceBooking
from backend.app.config import get_settings
from backend.app.consult.models import (
    Appointment,
    Astrologer,
    AstrologerStrike,
    ConsultSession,
    Dispute,
    Earning,
    Message,
    Payout,
    ReportFlag,
    Review,
    SessionConsent,
    SessionPreviewConsent,
    SessionSummary,
)
from backend.app.db import (
    AlertState,
    AssistantQuestion,
    Base,
    Consent,
    Export,
    HoroscopeCache,
    Job,
    Kundli,
    Matching,
    MuhurtaSearch,
    Notification,
    OtpCode,
    PastPeriodAnswers,
    Profile,
    ProfileHistory,
    Referral,
    ReportCost,
    SentenceSeen,
    User,
    now,
)
from backend.app.family.models import Ancestor, FamilyPreference, FamilyReminder, NameShortlist
from backend.app.money.models import (
    CreditLot,
    CreditNote,
    Entitlement,
    IdempotencyKey,
    Invoice,
    LedgerEntry,
    Payment,
    Quote,
    Refund,
    ReportOrder,
    Subscription,
    Wallet,
    WalletAccount,
    WebhookEvent,
)
from backend.app.notify import notify
from backend.app.partners.models import PartnerRole, ServicePartner
from backend.app.partners.service import forget as forget_partner
from backend.app.partners.service import sweep_files as sweep_partner_files
from backend.app.pdf import pdf_filename, render_pdf
from backend.app.security import decrypt, decrypt_bytes, encrypt_bytes, new_id
from backend.app.staff.models import Grievance, StaffTotp, Ticket, TicketMessage
from backend.app.store.models import StoreOrder
from backend.app.trust.models import Prediction, SecondOpinion
from backend.app.upload.files import EXTENSIONS
from backend.app.upload.models import KundliUpload
from backend.app.vastu import privacy as vastu
from backend.updates.contract import config as updates_config
from backend.updates.models import (
    FreeSample,
    ProfileMember,
    ProviderEvent,
    RenewalCycle,
    UpdateMessage,
    UpdateSend,
    UpdateState,
    WhatsAppContact,
    WhatsAppUsage,
    WrittenQuestion,
)

log = logging.getLogger(__name__)
ORPHAN_SECONDS = 3600

# Later modules append checks that return a message code while an account must not be deleted
# (an active session, an open dispute, a wallet balance).
DELETE_BLOCKERS: list[Callable[[Session, User], str | None]] = []

# Money rows stay after deletion, under a random key, without their personal content (docs/DATA_MODEL.md).
ANONYMISE: dict[type, dict] = {
    Wallet: {}, WalletAccount: {}, CreditLot: {}, Quote: {}, Payment: {}, Refund: {}, CreditNote: {},
    Invoice: {"buyer_enc": None}, ReportOrder: {},
    Subscription: {}, Entitlement: {},
    # consultations: earnings and sessions are kept without their words; transcripts until their retention date
    Astrologer: {"online": False, "office_address_enc": None},
    ServicePartner: {"bio_enc": None, "display_name": "", "photo_url": "", "linked_account_id": None,
                     "public_listing": False, "bank_enc": None, "kyc_status": "none", "progress_enc": None,
                     "referral_code": None},
    PartnerRole: {"status": "suspended"},
    # bookings are kept like store orders, without the address and the family's names
    ServiceBooking: {"address_enc": None, "sankalp_enc": None, "profile_id": None},
    ConsultSession: {"questions_enc": None}, Message: {}, SessionSummary: {}, Review: {"text_enc": None},
    ReportFlag: {}, AstrologerStrike: {}, Dispute: {}, Earning: {}, Payout: {"export_enc": None},
    Appointment: {"profile_id": None},
    # the consents given for single sessions are kept like the account's consents, without the profile
    SessionConsent: {"profile_id": ""}, SessionPreviewConsent: {"profile_id": None},
    Ticket: {}, TicketMessage: {}, Grievance: {},
    StoreOrder: {"address_enc": None, "tracking": "", "return_reason_enc": None},
    # the send log is kept a year and the debit records like the money rows, both without content
    UpdateSend: {"params_enc": None, "provider_ref": None}, RenewalCycle: {},
}  # fmt: skip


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


def _theirs(row) -> bool:
    """A partner's message held for moderation never reached this person, so it is not in their export."""
    return not (isinstance(row, Message) and row.held and row.sender != "user")


def build_zip(db: Session, user_id: str) -> bytes:
    data = {m.__tablename__: [_values(r) for r in owned(db, m, user_id) if _theirs(r)] for m in personal_models()}
    user = db.get(User, user_id)
    mine = select(WalletAccount.id).where(WalletAccount.user_id == user_id)
    entries = db.scalars(select(LedgerEntry).where(LedgerEntry.account_id.in_(mine)).order_by(LedgerEntry.id))
    data["wallet_ledger"] = [
        {"amount_paise": e.amount_paise, "kind": e.kind, "funding": e.funding_path, "at": e.at.isoformat()}
        for e in entries
    ]
    data["sign_in_methods"] = [n for n, v in (("email", user.email_hash), ("phone", user.phone_hash),
                               ("google", user.google_sub), ("apple", user.apple_sub)) if v]  # fmt: skip
    from backend.app.consult.privacy import astrologer_export  # it reads the money models through this module

    if work := astrologer_export(db, user_id):
        data["astrologer_work"] = work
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
        vastu.add_files(db, user_id, archive)
        _add_uploads(db, user_id, archive)
        archive.writestr("data.json", json.dumps(data, ensure_ascii=False, indent=2))
    return buffer.getvalue()


def _add_uploads(db: Session, user_id: str, archive: zipfile.ZipFile) -> None:
    """The uploaded kundlis, as files of the export; one file is in memory at a time."""
    rows = db.execute(select(KundliUpload.id, KundliUpload.file_type)
                      .where(KundliUpload.user_id == user_id, KundliUpload.file.is_not(None))
                      .order_by(KundliUpload.created_at, KundliUpload.id)).all()  # fmt: skip
    for number, (upload_id, kind) in enumerate(rows, 1):
        data = db.scalar(select(KundliUpload.file).where(KundliUpload.id == upload_id))
        if data is not None:  # deleted while the export was being made
            archive.writestr(f"uploads/kundli-{number}.{EXTENSIONS.get(kind, 'bin')}", decrypt_bytes(data))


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
    path = None
    try:
        folder = Path(get_settings().export_dir)
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{export_id}-{new_id()[:8]}.bin"
        data = encrypt_bytes(build_zip(db, export.user_id))  # encrypted on disk
        # building takes a while: the account or the job may be gone by now
        if not db.scalar(select(Export.id).join(User, User.id == Export.user_id).where(Export.id == export_id)):
            db.rollback()
            return True
        path.write_bytes(data)
        export.path, export.status = str(path), "ready"
        export.expires_at = current + timedelta(days=get_settings().export_keep_days)
        notify(db, export.user_id, "account", "exportReady", {"export_id": export_id})
        db.commit()
    except Exception as error:
        db.rollback()
        log.error("export failed: %s", type(error).__name__)
        _remove_file(path)
        export = db.get(Export, export_id)
        if export:
            export.status = "failed"
            export.expires_at = current + timedelta(days=get_settings().export_keep_days)
            db.commit()
    return True


def _remove_file(path: str | None) -> None:
    if path:
        Path(path).unlink(missing_ok=True)


def _drop_reports(db: Session, user_id: str) -> int:
    """Jobs and export files of an account; report costs lose their link."""
    ids = db.scalars(select(Kundli.id).where(Kundli.user_id == user_id)).all()
    if ids:
        db.execute(delete(Job).where(Job.kundli_id.in_(ids)))
        for row in db.scalars(select(ReportCost).where(ReportCost.kundli_id.in_(ids))):
            row.kundli_id = None
    for export in owned(db, Export, user_id):
        _remove_file(export.path)
    return len(ids)


def erase_stored(db: Session, user: User) -> None:
    """After storage consent is withdrawn: saved profiles, kundlis and exports go. The caller commits."""
    _drop_reports(db, user.id)
    vastu.erase(db, user.id)
    saved = (HoroscopeCache, SentenceSeen, Matching, MuhurtaSearch, AlertState)
    saved += (UpdateState, UpdateMessage, ProfileMember)  # made from the stored birth details
    # the words of written questions go; the rows stay, so that the plan year's quota does not start again
    db.execute(update(WrittenQuestion).where(WrittenQuestion.user_id == user.id)
               .values(data_enc=None, profile_id=None))  # fmt: skip
    db.execute(update(UpdateSend).where(UpdateSend.user_id == user.id, UpdateSend.status == "queued")
               .values(status="skipped", error="erased"))  # fmt: skip
    db.execute(update(UpdateSend).where(UpdateSend.user_id == user.id).values(params_enc=None))
    for model in (*saved, ProfileHistory, Profile, PastPeriodAnswers, Kundli, KundliUpload, Export):
        db.execute(delete(model).where(model.user_id == user.id))
    for model in (Ancestor, FamilyPreference, FamilyReminder, NameShortlist, SecondOpinion, Prediction):
        db.execute(delete(model).where(model.user_id == user.id))
    db.execute(delete(Notification).where(Notification.user_id == user.id, Notification.kind == "alerts"))
    user.horoscope_profile_id = None
    # the words go; the row stays, so that the day's question limit does not start again
    db.execute(update(AssistantQuestion).where(AssistantQuestion.user_id == user.id)
               .values(data_enc=None, profile_id=None))  # fmt: skip
    wipe_report_orders(db, ReportOrder.user_id == user.id)


def wipe_report_orders(db: Session, *where) -> None:
    from backend.app.money.core import drop_report_orders  # the money core imports this module

    drop_report_orders(db, *where)


def _forget_updates(db: Session, user: User) -> None:
    """Phone hashes and provider message ids go. What stays, as a keyed hash, is that the free month was taken."""
    from backend.updates.subscription import claim_sample  # it uses this module

    if db.get(FreeSample, user.id):
        claim_sample(db, user)
    numbers = set(db.scalars(select(WhatsAppContact.phone_hash).where(WhatsAppContact.user_id == user.id)))
    numbers |= {user.phone_hash} - {None}
    db.execute(delete(WhatsAppUsage).where(WhatsAppUsage.phone_hash.in_(numbers)))
    db.execute(delete(ProviderEvent).where(ProviderEvent.user_id == user.id))


def delete_account(db: Session, user: User) -> int:
    """Delete everything now. Consents stay under a random key for the legal period; costs lose their link."""
    user_id = user.id
    reports = _drop_reports(db, user_id)
    for address in (user.email_hash, user.phone_hash):
        if address:
            db.execute(delete(OtpCode).where(OtpCode.email_hash == address))
    anonymous = new_id()
    from backend.app.consult.privacy import forget  # it reads the money models through this module

    forget(db, user_id)
    forget_partner(db, user_id)
    _forget_updates(db, user)
    from backend.app.staff.support import close_all_of

    close_all_of(db, user_id)
    for consent in owned(db, Consent, user_id):
        consent.user_id, consent.account_deleted_at = anonymous, now()
    for model in (SessionConsent, SessionPreviewConsent):  # ended now: that starts their retention period
        db.execute(update(model).where(model.user_id == user_id, model.withdrawn_at.is_(None))
                   .values(withdrawn_at=now()))
    wipe_report_orders(db, ReportOrder.user_id == user_id)
    from backend.app.store.orders import forget as forget_orders  # it uses this module

    forget_orders(db, user_id)
    db.execute(update(Subscription).where(Subscription.user_id == user_id, Subscription.mandate_live)
               .values(mandate_cancel="now"))  # fmt: skip
    for model, wipe in ANONYMISE.items():
        db.execute(update(model).where(model.user_id == user_id).values(user_id=anonymous, **wipe))
    db.execute(delete(IdempotencyKey).where(IdempotencyKey.user_id == user_id))
    db.execute(delete(StaffTotp).where(StaffTotp.user_id == user_id))
    db.flush()
    for model in personal_models():
        if model not in (User, Consent, *ANONYMISE):
            db.execute(delete(model).where(model.user_id == user_id))
    db.execute(delete(Referral).where(Referral.referrer_id == user_id))  # the ones this person invited
    db.execute(delete(User).where(User.id == user_id))
    db.commit()
    return reports


def blocker(db: Session, user: User) -> str | None:
    return next((code for check in DELETE_BLOCKERS if (code := check(db, user))), None)


def _delete_each(db: Session, ids: list[str]) -> None:
    """One account at a time, so that one that fails does not hold back the rest."""
    for user_id in ids:
        try:
            user = db.get(User, user_id)
            if user and not blocker(db, user):
                delete_account(db, user)
        except Exception as error:
            db.rollback()
            log.error("an account could not be purged: %s", type(error).__name__)


def _sweep_files(db: Session) -> None:
    """Export files that no row points to. New files are left alone: their row may not be committed yet."""
    sweep_partner_files(db, ORPHAN_SECONDS)
    folder = Path(get_settings().export_dir)
    if not folder.is_dir():
        return
    kept = {Path(p).name for p in db.scalars(select(Export.path).where(Export.path.is_not(None)))}
    for path in folder.glob("*.bin"):
        if path.name not in kept and time.time() - path.stat().st_mtime > ORPHAN_SECONDS:
            path.unlink(missing_ok=True)


def purge(db: Session, at: datetime | None = None) -> None:
    """Accounts past their cooling-off, unused guests, and whatever is past its retention period. Invoices, credit
    notes, the ledger and payments are not touched."""
    current = at or now()
    settings = get_settings()
    due = db.scalars(select(User.id).where(User.delete_after <= current)).all()
    idle = db.scalars(select(User.id).where(
        User.email_hash.is_(None), User.phone_hash.is_(None), User.google_sub.is_(None), User.apple_sub.is_(None),
        func.coalesce(User.last_seen_at, User.created_at) < current - timedelta(days=settings.guest_retention_days),
    )).all()  # fmt: skip
    _delete_each(db, [*due, *idle])
    from backend.updates.subscription import lapse_minors  # it uses this module

    lapse_minors(db, current)
    for export in db.scalars(select(Export).where(Export.expires_at < current)).all():
        _remove_file(export.path)
        db.delete(export)
    db.execute(delete(HoroscopeCache).where(HoroscopeCache.expires_at < current))
    log_limit = current - timedelta(days=updates_config()["retention"]["send_log_days"])
    db.execute(delete(UpdateSend).where(UpdateSend.created_at < log_limit, UpdateSend.status != "queued"))
    db.execute(delete(ProviderEvent).where(ProviderEvent.received_at < log_limit))
    db.execute(delete(KundliUpload).where(KundliUpload.expires_at < current))  # guests
    old = current.date() - timedelta(days=settings.horoscope_seen_keep_days)
    db.execute(delete(SentenceSeen).where(SentenceSeen.seen_on < old))
    db.execute(delete(OtpCode).where(OtpCode.expires_at < current))
    db.execute(delete(IdempotencyKey).where(
        IdempotencyKey.created_at < current - timedelta(days=settings.idempotency_retention_days)))  # fmt: skip
    db.execute(update(WebhookEvent).where(
        WebhookEvent.received_at < current - timedelta(days=settings.webhook_retention_days),
        WebhookEvent.raw_enc != "").values(raw_enc=""))  # fmt: skip
    limit = current - timedelta(days=settings.consent_retention_days)
    db.execute(delete(Consent).where((Consent.withdrawn_at < limit) | (Consent.account_deleted_at < limit)))
    for model in (SessionConsent, SessionPreviewConsent):  # those of accounts that are gone
        db.execute(delete(model).where(model.withdrawn_at < limit, model.user_id.not_in(select(User.id))))
    from backend.app.staff.support import (
        purge as purge_tickets,  # support reads the settings through this module's users
    )

    purge_tickets(db, current)
    db.commit()
    _sweep_files(db)
