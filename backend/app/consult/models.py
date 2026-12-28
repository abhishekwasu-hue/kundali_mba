"""Consultation tables (docs/DATA_MODEL.md, module E). No foreign key to users: rows that must stay, stay under a
random key after deletion. `user_id` on a session, message or dispute is the client; on an astrologer, earning or
payout it is the astrologer's account."""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Index, Integer, String, Text, UniqueConstraint, event, text
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from backend.app.db import PERSONAL, Base, now
from backend.app.money.models import APPEND_ONLY, _id, _install, _user, _when
from backend.app.partners.models import PartnerRole, ServicePartner
from backend.app.partners.proxy import IDENTITY, PER_ROLE, ROLE, identity, per_role
from backend.app.security import new_id

OPEN_STATES = ("requested", "accepted", "active", "paused")


def _money() -> Mapped[int]:
    return mapped_column(Integer, default=0, server_default="0", info=PERSONAL)


class Astrologer(Base):
    """The astrologer role of a service partner. Identity, payout details, status and rating are stored on
    `ServicePartner` / `PartnerRole` (partners.proxy); the rest is here."""

    __tablename__ = "astrologers"
    id: Mapped[str] = _id()
    user_id: Mapped[str] = mapped_column(String(32), unique=True)
    partner_id: Mapped[str] = mapped_column(String(32), unique=True)
    skills: Mapped[str] = mapped_column(String(200), info=PERSONAL)  # ",vedic,kp,"
    online: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0", info=PERSONAL)
    # PROMPT 17: AI-answered chats are labelled; the astrologer's opt-in to intro sessions and in-person visits
    is_ai: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")
    intro_opt_in: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0", info=PERSONAL)
    inperson_paise: Mapped[int | None] = mapped_column(Integer, info=PERSONAL)  # null = not offered
    office_address_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)  # shown only after a booking
    created_at: Mapped[datetime] = _when()

    partner: Mapped[ServicePartner] = relationship(
        primaryjoin="foreign(Astrologer.partner_id) == ServicePartner.id",
        lazy="selectin",
        cascade="save-update, merge",
    )
    display_name = identity("display_name")
    photo_url = identity("photo_url")
    languages = identity("languages")
    experience_years = identity("experience_years")
    bio_enc = identity("bio_enc")
    kyc_status = identity("kyc_status")
    linked_account_id = identity("linked_account_id")
    bank_enc = identity("bank_enc")
    pan_enc = identity("pan_enc")
    public_listing = identity("public_listing")
    status = per_role("status")
    verified_at = per_role("verified_at")
    commission_bps = per_role("commission_bps")
    rating_sum = per_role("rating_sum")
    rating_count = per_role("rating_count")

    def __init__(self, partner: ServicePartner | None = None, **values):
        """`partner`: the account's existing partner row; without it a new one is made."""
        later = {name: values.pop(name) for name in (*IDENTITY, *PER_ROLE) if name in values}
        for name, value in values.items():
            setattr(self, name, value)
        if partner is None:
            partner = ServicePartner(id=new_id(), user_id=self.user_id, display_name="", photo_url="", languages="",
                                     experience_years=0, kyc_status="none", public_listing=False)  # fmt: skip
        if partner.role(ROLE) is None:
            partner.roles.append(PartnerRole(partner_id=partner.id, role=ROLE, user_id=partner.user_id,
                                             status="applied", rating_sum=0, rating_count=0))  # fmt: skip
        self.partner, self.partner_id = partner, partner.id
        for name, value in later.items():
            setattr(self, name, value)

    @validates("user_id")
    def _same_account(self, _, value):
        if self.partner is not None:
            self.partner.user_id = value
            for row in self.partner.roles:
                row.user_id = value
        return value


class AstrologerApplication(Base):
    __tablename__ = "astrologer_applications"
    id: Mapped[str] = _id()
    user_id: Mapped[str] = _user()
    astrologer_id: Mapped[str] = mapped_column(String(32), unique=True)
    data_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)  # application, test answers, review notes
    test_score: Mapped[int | None] = mapped_column(Integer, info=PERSONAL)
    test_passed: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")
    interview_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)
    agreement_version: Mapped[str] = mapped_column(String(8), default="", info=PERSONAL)
    agreed_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)
    created_at: Mapped[datetime] = _when()


class AstrologerRate(Base):
    __tablename__ = "astrologer_rates"
    astrologer_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    type: Mapped[str] = mapped_column(String(8), primary_key=True)
    paise_per_minute: Mapped[int] = mapped_column(Integer)


class AvailabilitySlot(Base):
    __tablename__ = "availability_slots"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    astrologer_id: Mapped[str] = mapped_column(String(32), index=True)
    weekday: Mapped[int] = mapped_column(Integer)  # 0 = Monday, times in IST
    start: Mapped[str] = mapped_column(String(5))
    end: Mapped[str] = mapped_column(String(5))


class Favourite(Base):
    __tablename__ = "favourites"
    user_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    astrologer_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    created_at: Mapped[datetime] = _when()


class ConsultSession(Base):
    __tablename__ = "sessions"
    __table_args__ = tuple(
        Index(f"ux_sessions_open_{column}", column, unique=True,
              sqlite_where=text(f"state IN {OPEN_STATES}"), postgresql_where=text(f"state IN {OPEN_STATES}"))
        for column in ("user_id", "astrologer_id")
    )  # fmt: skip
    id: Mapped[str] = _id()
    user_id: Mapped[str] = _user()
    astrologer_id: Mapped[str] = mapped_column(String(32), index=True)
    type: Mapped[str] = mapped_column(String(8), default="chat", info=PERSONAL)
    platform: Mapped[str] = mapped_column(String(8), default="web", info=PERSONAL)
    state: Mapped[str] = mapped_column(String(10), default="requested", index=True, info=PERSONAL)
    rate_paise: Mapped[int] = _money()  # per minute, as shown when requested
    billing_unit: Mapped[str] = mapped_column(String(6), default="minute")
    hold_paise: Mapped[int] = _money()
    cost_paise: Mapped[int] = _money()
    refunded_paise: Mapped[int] = _money()
    active_ms: Mapped[int] = _money()  # connected time of finished stretches
    billed_seconds: Mapped[int] = _money()
    active_since: Mapped[datetime | None] = mapped_column(DateTime)
    paused_at: Mapped[datetime | None] = mapped_column(DateTime)
    accepted_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)
    started_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime, index=True, info=PERSONAL)
    end_reason: Mapped[str] = mapped_column(String(20), default="", info=PERSONAL)
    heartbeat_at: Mapped[datetime | None] = mapped_column(DateTime)
    user_present: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")
    intro: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")  # a paise-priced first session
    wellbeing_at: Mapped[datetime | None] = mapped_column(DateTime)  # a distress phrase: no remedy suggestions
    astrologer_present: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")
    user_seen_at: Mapped[datetime | None] = mapped_column(DateTime)
    astrologer_seen_at: Mapped[datetime | None] = mapped_column(DateTime)
    low_warned: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")
    last_seq: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    # a call room of this session exists at the provider and must be deleted when the session is over
    room_open: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")
    # the provider's id of each side's current connection: a departure of an older one says nothing
    user_sid: Mapped[str] = mapped_column(String(64), default="", server_default="")
    astrologer_sid: Mapped[str] = mapped_column(String(64), default="", server_default="")
    # a prepaid appointment: the most it may hold and when it stops, until the client extends it (0 / null: no limit)
    cap_paise: Mapped[int] = _money()
    end_by: Mapped[datetime | None] = mapped_column(DateTime)
    wait_until: Mapped[datetime | None] = mapped_column(DateTime)  # an appointment: nobody is given up on before this
    user_since: Mapped[datetime | None] = mapped_column(DateTime)  # since when the client has been connected
    ext_minutes: Mapped[int] = mapped_column(Integer, default=0, server_default="0")  # asked for, not yet accepted
    questions_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)
    created_at: Mapped[datetime] = _when()


class SessionEvent(Base):
    """Append-only history of a session."""

    __tablename__ = "session_events"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[str] = mapped_column(String(32), index=True)
    kind: Mapped[str] = mapped_column(String(20))
    at: Mapped[datetime] = mapped_column(DateTime, default=now)


class SessionConsent(Base):
    __tablename__ = "session_consents"
    session_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = _user()
    profile_id: Mapped[str] = mapped_column(String(32), info=PERSONAL)
    given_at: Mapped[datetime] = _when()
    withdrawn_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)


class SessionPreviewConsent(Base):
    """The client's consent, per request, to show the question and a kundli summary before the astrologer accepts.
    `version` is the notice shown (preview.NOTICE_VERSION)."""

    __tablename__ = "session_preview_consents"
    session_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = _user()
    profile_id: Mapped[str | None] = mapped_column(String(32), info=PERSONAL)
    version: Mapped[str] = mapped_column(String(8), info=PERSONAL)
    given_at: Mapped[datetime] = _when()
    withdrawn_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)


class Message(Base):
    __tablename__ = "messages"
    __table_args__ = (UniqueConstraint("session_id", "seq"), UniqueConstraint("session_id", "sender", "client_id"))
    id: Mapped[str] = _id()
    user_id: Mapped[str] = _user()
    session_id: Mapped[str] = mapped_column(String(32), index=True)
    seq: Mapped[int] = mapped_column(Integer)
    sender: Mapped[str] = mapped_column(String(12), info=PERSONAL)  # user|astrologer
    client_id: Mapped[str] = mapped_column(String(40))
    body_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)
    held: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")  # for moderation, not delivered
    created_at: Mapped[datetime] = _when()
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime)
    read_at: Mapped[datetime | None] = mapped_column(DateTime)
    delete_after: Mapped[datetime | None] = mapped_column(DateTime, index=True)


class SessionSummary(Base):
    __tablename__ = "session_summaries"
    session_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = _user()
    text_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)
    created_at: Mapped[datetime] = _when()
    delete_after: Mapped[datetime | None] = mapped_column(DateTime, index=True)


class AstrologerNote(Base):
    """Private to the astrologer (`user_id`); `client_id` lets them be dropped with the client's account."""

    __tablename__ = "astrologer_notes"
    session_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = _user()
    client_id: Mapped[str] = mapped_column(String(32), index=True)
    text_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)
    updated_at: Mapped[datetime] = _when()
    delete_after: Mapped[datetime | None] = mapped_column(DateTime, index=True)


class Review(Base):
    __tablename__ = "reviews"
    id: Mapped[str] = _id()
    session_id: Mapped[str] = mapped_column(String(32), unique=True)
    user_id: Mapped[str] = _user()
    astrologer_id: Mapped[str] = mapped_column(String(32), index=True)
    stars: Mapped[int] = mapped_column(Integer, info=PERSONAL)
    text_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)
    reply_enc: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(10), default="pending", info=PERSONAL)  # pending|published|rejected
    created_at: Mapped[datetime] = _when()


class ReportFlag(Base):
    """The moderator queue: reports by people and flags raised automatically."""

    __tablename__ = "reports_flags"
    id: Mapped[str] = _id()
    session_id: Mapped[str] = mapped_column(String(32), index=True)
    user_id: Mapped[str] = _user()  # who wrote the text: the reporter, or the sender of what was flagged
    subject: Mapped[str] = mapped_column(String(12))  # who is complained about: user|astrologer
    source: Mapped[str] = mapped_column(String(8))  # auto|report
    message_seq: Mapped[int | None] = mapped_column(Integer)
    categories: Mapped[str] = mapped_column(String(80), default="", info=PERSONAL)
    text_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)
    status: Mapped[str] = mapped_column(String(10), default="open", index=True)  # open|dismissed|struck
    created_at: Mapped[datetime] = _when()


class AstrologerStrike(Base):
    __tablename__ = "astrologer_strikes"
    id: Mapped[str] = _id()
    user_id: Mapped[str] = _user()  # the astrologer's account
    astrologer_id: Mapped[str] = mapped_column(String(32), index=True)
    flag_id: Mapped[str] = mapped_column(String(32), unique=True)
    created_at: Mapped[datetime] = _when()


class Block(Base):
    __tablename__ = "blocks"
    user_id: Mapped[str] = mapped_column(String(32), primary_key=True)  # who blocked
    blocked_user_id: Mapped[str] = mapped_column(String(32), primary_key=True, index=True)
    created_at: Mapped[datetime] = _when()


class Dispute(Base):
    __tablename__ = "disputes"
    id: Mapped[str] = _id()
    session_id: Mapped[str] = mapped_column(String(32), unique=True)
    user_id: Mapped[str] = _user()
    astrologer_id: Mapped[str] = mapped_column(String(32), index=True)
    reason_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)
    status: Mapped[str] = mapped_column(String(10), default="open", info=PERSONAL)  # open|refunded|rejected
    refund_paise: Mapped[int] = _money()
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)
    created_at: Mapped[datetime] = _when()


class Earning(Base):
    """One per paid session. Outstanding = net - reversed - paid; it is negative after a refund of paid money."""

    __tablename__ = "earnings"
    id: Mapped[str] = _id()
    session_id: Mapped[str] = mapped_column(String(32), unique=True)
    user_id: Mapped[str] = _user()
    astrologer_id: Mapped[str] = mapped_column(String(32), index=True)
    gross_paise: Mapped[int] = _money()
    commission_paise: Mapped[int] = _money()
    net_paise: Mapped[int] = _money()
    reversed_paise: Mapped[int] = _money()
    paid_paise: Mapped[int] = _money()
    available_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    created_at: Mapped[datetime] = _when()


class Payout(Base):
    __tablename__ = "payouts"
    __table_args__ = (Index("ux_payouts_bank_utr", "provider_ref", unique=True, sqlite_where=text("method = 'bank'"),
                            postgresql_where=text("method = 'bank'")),)  # fmt: skip
    id: Mapped[str] = _id()
    user_id: Mapped[str] = _user()
    astrologer_id: Mapped[str] = mapped_column(String(32), index=True)
    amount_paise: Mapped[int] = _money()  # earnings covered
    tds_paise: Mapped[int] = _money()
    tcs_paise: Mapped[int] = _money()
    status: Mapped[str] = mapped_column(String(10), default="pending", index=True, info=PERSONAL)
    method: Mapped[str] = mapped_column(String(5), default="route", server_default="route")  # route|bank
    provider_ref: Mapped[str | None] = mapped_column(String(128))  # the gateway's transfer id, or the bank's UTR
    return_reference: Mapped[str] = mapped_column(String(64), default="", server_default="")  # of a returned transfer
    # the account a bank payout was exported for: the file can be downloaded again exactly as it was
    export_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)
    ledger_txn_id: Mapped[str] = mapped_column(String(32), default="")
    final: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")  # finance closing an account
    created_at: Mapped[datetime] = _when()


class PayoutItem(Base):
    __tablename__ = "payout_items"
    payout_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    earning_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    amount_paise: Mapped[int] = mapped_column(Integer)


BUSY_SLOT = ("booked", "started")


class Appointment(Base):
    """A booked slot. `held_paise` is set aside in the ledger (txn = id) while `booked`, and 0 afterwards. The two
    partial unique indexes make a double booking impossible, whatever the code does."""

    __tablename__ = "appointments"
    __table_args__ = tuple(
        Index(f"ux_appointments_slot_{column}", column, "start_at", unique=True,
              sqlite_where=text(f"status IN {BUSY_SLOT}"), postgresql_where=text(f"status IN {BUSY_SLOT}"))
        for column in ("astrologer_id", "user_id")
    )  # fmt: skip
    id: Mapped[str] = _id()
    user_id: Mapped[str] = _user()
    astrologer_id: Mapped[str] = mapped_column(String(32), index=True)
    type: Mapped[str] = mapped_column(String(8), info=PERSONAL)
    platform: Mapped[str] = mapped_column(String(8), info=PERSONAL)
    start_at: Mapped[datetime] = mapped_column(DateTime, index=True, info=PERSONAL)  # UTC
    end_at: Mapped[datetime] = mapped_column(DateTime)
    pay: Mapped[str] = mapped_column(String(8), info=PERSONAL)  # hold|prepay
    rate_paise: Mapped[int] = _money()
    held_paise: Mapped[int] = _money()
    fee_paise: Mapped[int] = _money()
    status: Mapped[str] = mapped_column(String(20), default="booked", index=True, info=PERSONAL)
    # the rules as they were shown when booking: a later change of the settings does not touch this appointment
    late_fee_bps: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    no_show_fee_bps: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    free_cancel_hours: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    no_show_minutes: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    start_failed: Mapped[str] = mapped_column(String(16), default="", server_default="")  # why a start did not work
    fee_at: Mapped[datetime | None] = mapped_column(DateTime)
    refunded_paise: Mapped[int] = _money()
    session_id: Mapped[str | None] = mapped_column(String(32), index=True)
    profile_id: Mapped[str | None] = mapped_column(String(32), info=PERSONAL)
    user_joined_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)
    astrologer_joined_at: Mapped[datetime | None] = mapped_column(DateTime)
    reminders: Mapped[int] = mapped_column(Integer, default=0, server_default="0")  # bit per reminder sent
    reschedules: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    # moved at short notice: a later cancellation still costs the late fee
    late_locked: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")
    created_at: Mapped[datetime] = _when()


APPEND_ONLY["session_events"] = ()
event.listen(SessionEvent.__table__, "after_create", _install)
