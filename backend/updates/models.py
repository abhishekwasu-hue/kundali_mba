"""Tables of the subscription service (change order 16, S2-S7). Migration 0021.

Rows with PERSONAL columns carry `user_id`, so that export and deletion reach them (backend/app/privacy.py).
`update_sends` and `update_renewals` have no foreign key: they stay, without their content, after the account is gone.
"""

from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db import PERSONAL, Base, now


def _id() -> Mapped[str]:
    return mapped_column(String(32), primary_key=True)


def _owner() -> Mapped[str]:
    return mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)


def _profile() -> Mapped[str]:
    return mapped_column(ForeignKey("profiles.id", ondelete="CASCADE"), index=True)


def _made() -> Mapped[datetime]:
    return mapped_column(DateTime, default=now, info=PERSONAL)


def _personal_time() -> Mapped[datetime | None]:
    return mapped_column(DateTime, info=PERSONAL)


class UpdateSettings(Base):
    """The subscription settings page (S6.1). No row = the defaults of contract.preferences()."""

    __tablename__ = "update_settings"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    topics: Mapped[str] = mapped_column(Text, default="[]", info=PERSONAL)  # JSON list of contract.TOPICS
    channels: Mapped[str] = mapped_column(Text, default='["app"]', info=PERSONAL)  # JSON list: app|email|whatsapp
    lang: Mapped[str | None] = mapped_column(String(2), info=PERSONAL)  # None = the account's language
    max_per_month: Mapped[int] = mapped_column(Integer, default=4, info=PERSONAL)
    mercury_station: Mapped[bool] = mapped_column(Boolean, default=False, info=PERSONAL)
    paused_until: Mapped[datetime | None] = _personal_time()
    updated_at: Mapped[datetime] = _made()


class ProfileMember(Base):
    """A family profile as its own data principal (S6.2). No row for another person's profile = no updates."""

    __tablename__ = "update_members"
    profile_id: Mapped[str] = mapped_column(ForeignKey("profiles.id", ondelete="CASCADE"), primary_key=True)
    user_id: Mapped[str] = _owner()  # the account holder
    is_minor: Mapped[bool] = mapped_column(Boolean, default=False, info=PERSONAL)
    status: Mapped[str] = mapped_column(String(12), default="invited", info=PERSONAL)  # contract.MEMBER_STATES
    permission_at: Mapped[datetime | None] = _personal_time()  # the holder confirmed permission
    consented_at: Mapped[datetime | None] = _personal_time()  # the member's own consent
    consent_version: Mapped[str] = mapped_column(String(32), default="", info=PERSONAL)
    parent_consent_at: Mapped[datetime | None] = _personal_time()
    parent_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)  # the consenting parent's identity
    invite_hash: Mapped[str | None] = mapped_column(String(64), unique=True, index=True)
    invite_expires_at: Mapped[datetime | None] = mapped_column(DateTime)
    contact_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)  # where the invitation went
    created_at: Mapped[datetime] = _made()


class UpdateTemplate(Base):
    """The owner's review of one template text in one language (S2.7). The text lives in the repository; a changed
    text (another hash) needs a new approval."""

    __tablename__ = "update_templates"
    template_id: Mapped[str] = mapped_column(String(80), primary_key=True)
    lang: Mapped[str] = mapped_column(String(2), primary_key=True)
    body_hash: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(16), default="review_pending")  # review_pending|approved|rejected
    reviewed_by: Mapped[str | None] = mapped_column(String(32))
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime)
    meta_status: Mapped[str] = mapped_column(String(16), default="")  # WhatsApp: Meta's own answer, by webhook
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now)


class UpdateState(Base):
    """When a profile's updates were last planned; one worker claims a profile (as AlertState)."""

    __tablename__ = "update_state"
    profile_id: Mapped[str] = mapped_column(ForeignKey("profiles.id", ondelete="CASCADE"), primary_key=True)
    user_id: Mapped[str] = _owner()
    checked_on: Mapped[date] = mapped_column(Date, index=True)
    data_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)  # planner's own memory (event keys already used)


class UpdateMessage(Base):
    """One composed message: the in-app page (contract.Message), and what email and WhatsApp are made from."""

    __tablename__ = "update_messages"
    __table_args__ = (UniqueConstraint("profile_id", "dedup_key"),)
    id: Mapped[str] = _id()
    user_id: Mapped[str] = _owner()
    profile_id: Mapped[str] = _profile()
    kind: Mapped[str] = mapped_column(String(24), info=PERSONAL)
    dedup_key: Mapped[str] = mapped_column(String(64))  # contract.Message.dedup_key
    send_on: Mapped[date] = mapped_column(Date, index=True, info=PERSONAL)
    importance: Mapped[float] = mapped_column(Float, default=0.0)
    lang: Mapped[str] = mapped_column(String(2), info=PERSONAL)
    data_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)  # contract.Message as JSON
    status: Mapped[str] = mapped_column(String(12), default="planned", index=True)  # contract.MESSAGE_STATES
    created_at: Mapped[datetime] = _made()
    read_at: Mapped[datetime | None] = _personal_time()


class UpdateSend(Base):
    """The send queue and the send log in one (kept a year). A queued row waits for `send_after`."""

    __tablename__ = "update_sends"
    __table_args__ = (Index("ix_update_sends_due", "status", "send_after"),
                      Index("ix_update_sends_user_channel", "user_id", "channel", "created_at"))  # fmt: skip
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String(32), index=True)
    message_id: Mapped[str | None] = mapped_column(String(32), index=True)  # None for notices and replies
    dedup_key: Mapped[str | None] = mapped_column(String(80), unique=True)  # contract.send_key()
    channel: Mapped[str] = mapped_column(String(8))  # app|email|whatsapp|push
    category: Mapped[str] = mapped_column(String(16))  # contract.CATEGORIES
    code: Mapped[str] = mapped_column(String(80), default="")  # template id or notice code
    lang: Mapped[str] = mapped_column(String(2), default="mr")
    params_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)
    status: Mapped[str] = mapped_column(String(10), default="queued")  # contract.SEND_STATES
    error: Mapped[str] = mapped_column(String(32), default="")  # a code, never an address or a text
    provider_ref: Mapped[str | None] = mapped_column(String(128), index=True)
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    send_after: Mapped[datetime] = mapped_column(DateTime, default=now)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, index=True)


class ChannelState(Base):
    """The kill switch of a channel (S7.4) and, for WhatsApp, what Meta says about the number."""

    __tablename__ = "update_channels"
    channel: Mapped[str] = mapped_column(String(8), primary_key=True)
    killed: Mapped[bool] = mapped_column(Boolean, default=False)
    marketing_paused: Mapped[bool] = mapped_column(Boolean, default=False)
    quality: Mapped[str] = mapped_column(String(8), default="")  # green|yellow|red
    daily_limit: Mapped[int | None] = mapped_column(Integer)  # unique users a day; None = the configured one
    updated_by: Mapped[str | None] = mapped_column(String(32))
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now)


class WhatsAppContact(Base):
    """One number that has consented or written to us."""

    __tablename__ = "update_contacts"
    phone_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str] = _owner()
    last_inbound_at: Mapped[datetime | None] = _personal_time()  # the 24-hour window
    stopped_at: Mapped[datetime | None] = _personal_time()  # STOP
    marketing_retry_after: Mapped[datetime | None] = mapped_column(DateTime)  # after error 131049
    pending_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)  # {text, key}: a question not yet confirmed
    pending_at: Mapped[datetime | None] = _personal_time()


class WhatsAppUsage(Base):
    """Service replies of one number in a month, for the free allowance and the admin's count."""

    __tablename__ = "update_wa_usage"
    phone_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    month: Mapped[str] = mapped_column(String(7), primary_key=True)
    service_replies: Mapped[int] = mapped_column(Integer, default=0)
    charged_replies: Mapped[int] = mapped_column(Integer, default=0)


class EmailSuppression(Base):
    """An address nothing but account mail goes to: a hard bounce, a complaint. Holds only its keyed hash."""

    __tablename__ = "update_suppressions"
    email_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    reason: Mapped[str] = mapped_column(String(12))  # bounce|complaint
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)


class ProviderEvent(Base):
    """A provider's webhook already handled. No content."""

    __tablename__ = "update_provider_events"
    provider: Mapped[str] = mapped_column(String(8), primary_key=True)
    event_id: Mapped[str] = mapped_column(String(160), primary_key=True)
    received_at: Mapped[datetime] = mapped_column(DateTime, default=now, index=True)
    user_id: Mapped[str | None] = mapped_column(String(32), index=True)  # so that account deletion removes it


class RenewalCycle(Base):
    """One coming debit (or the end of a yearly plan): notices, the skip and the receipt (S4.2, S4.3)."""

    __tablename__ = "update_renewals"
    __table_args__ = (UniqueConstraint("subscription_id", "debit_at"),)
    id: Mapped[str] = _id()
    user_id: Mapped[str] = mapped_column(String(32), index=True)
    subscription_id: Mapped[str] = mapped_column(String(32), index=True)
    plan_id: Mapped[str] = mapped_column(String(32), info=PERSONAL)
    debit_at: Mapped[datetime] = mapped_column(DateTime, index=True, info=PERSONAL)
    amount_paise: Mapped[int] = mapped_column(Integer, info=PERSONAL)
    reminder_at: Mapped[datetime | None] = _personal_time()  # 7 days before a yearly end
    notice_at: Mapped[datetime | None] = _personal_time()  # pre-debit notice, 24 h or more before
    skip_requested_at: Mapped[datetime | None] = _personal_time()
    skipped_at: Mapped[datetime | None] = _personal_time()  # the gateway accepted it
    receipt_at: Mapped[datetime | None] = _personal_time()
    payment_id: Mapped[str | None] = mapped_column(String(32), index=True)


class FreeSample(Base):
    """The free month, once per account (S4.4). Its entitlements carry `id` as subscription_id."""

    __tablename__ = "update_samples"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    id: Mapped[str] = mapped_column(String(32), unique=True)
    started_at: Mapped[datetime] = _made()
    ends_at: Mapped[datetime] = mapped_column(DateTime, index=True, info=PERSONAL)
    asked_at: Mapped[datetime | None] = _personal_time()  # asked at the end; never converted by itself


class SampleClaim(Base):
    """A sign-in address that has had the free month: only its keyed hash, kept after the account is deleted."""

    __tablename__ = "update_sample_claims"
    contact_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)


class WrittenQuestion(Base):
    """A written question inside the plan (S5). The rows of a plan year are the quota used."""

    __tablename__ = "update_questions"
    id: Mapped[str] = _id()
    user_id: Mapped[str] = _owner()
    profile_id: Mapped[str | None] = mapped_column(String(32), index=True)
    plan_year_start: Mapped[date] = mapped_column(Date, info=PERSONAL)
    idempotency_key: Mapped[str] = mapped_column(String(80), unique=True)  # per user: "<user_id>:<key>"
    source_channel: Mapped[str] = mapped_column(String(8), default="app", info=PERSONAL)  # app|whatsapp
    data_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)  # {question, answer, lang}
    status: Mapped[str] = mapped_column(String(16), default="answered", info=PERSONAL)  # contract.QUESTION_STATES
    answered_by: Mapped[str] = mapped_column(String(12), default="engine", info=PERSONAL)  # engine|astrologer
    astrologer_id: Mapped[str | None] = mapped_column(String(32))
    created_at: Mapped[datetime] = _made()
    answered_at: Mapped[datetime | None] = _personal_time()


class DeletionRequest(Base):
    """ "Delete my data" after a subscription ended: done 48 hours after the notice (S6.4)."""

    __tablename__ = "update_deletions"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    requested_at: Mapped[datetime] = _made()
    delete_after: Mapped[datetime] = mapped_column(DateTime, index=True, info=PERSONAL)
    notice_at: Mapped[datetime | None] = _personal_time()
