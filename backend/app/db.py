"""Database tables (SQLAlchemy 2). PostgreSQL in production; SQLite is accepted for unit tests."""

from datetime import UTC, date, datetime

from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Index, Integer, String, Text, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

from backend.app.config import get_settings


def now() -> datetime:
    """UTC without tzinfo, so PostgreSQL and SQLite compare the same way."""
    return datetime.now(UTC).replace(tzinfo=None)


class Base(DeclarativeBase):
    pass


# Columns tagged PERSONAL drive the data export and the account deletion (backend/app/privacy.py).
PERSONAL = {"personal": True}


class User(Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    email_hash: Mapped[str | None] = mapped_column(String(64), unique=True)
    email_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)
    phone_hash: Mapped[str | None] = mapped_column(String(64), unique=True, index=True)
    phone_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)
    google_sub: Mapped[str | None] = mapped_column(String(64), unique=True, index=True)  # keyed hash of `sub`
    apple_sub: Mapped[str | None] = mapped_column(String(64), unique=True, index=True)  # keyed hash of `sub`
    lang: Mapped[str | None] = mapped_column(String(2), info=PERSONAL)
    horoscope_profile_id: Mapped[str | None] = mapped_column(String(32), info=PERSONAL)
    age_confirmed_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)
    delete_after: Mapped[datetime | None] = mapped_column(DateTime, index=True, info=PERSONAL)
    # true when staff, not the person, asked for the deletion: only such a request may be cancelled by staff
    delete_by_staff: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")
    token_version: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    # true once the address was proven by our own email code; a provider's claim is not enough for admin
    email_proven: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime, default=now, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, info=PERSONAL)

    @property
    def is_guest(self) -> bool:
        return not (self.email_hash or self.phone_hash or self.google_sub or self.apple_sub)


class OtpCode(Base):
    __tablename__ = "otp_codes"
    """One row per code sent, so that an earlier unexpired code still works."""

    email_hash: Mapped[str] = mapped_column(String(64), primary_key=True)  # keyed hash of the address or number
    code_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime)
    attempts: Mapped[int] = mapped_column(Integer, default=0)


class Profile(Base):
    __tablename__ = "profiles"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    data_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)
    relation: Mapped[str] = mapped_column(String(16), default="self", server_default="self", info=PERSONAL)
    permission_confirmed_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)
    daily_horoscope: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0", info=PERSONAL)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, info=PERSONAL)


class ProfileHistory(Base):
    """Earlier birth details of a profile. Rows are only added, and go when the profile or the account goes."""

    __tablename__ = "profile_history"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    profile_id: Mapped[str] = mapped_column(ForeignKey("profiles.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[str] = mapped_column(String(32), index=True)
    birth_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)
    changed_at: Mapped[datetime] = mapped_column(DateTime, default=now, info=PERSONAL)


class UserRole(Base):
    __tablename__ = "user_roles"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    role: Mapped[str] = mapped_column(String(16), primary_key=True, info=PERSONAL)
    granted_by: Mapped[str | None] = mapped_column(String(32))
    granted_at: Mapped[datetime] = mapped_column(DateTime, default=now, info=PERSONAL)


class Consent(Base):
    """No foreign key: the row is kept, under a random key, after the account is gone."""

    __tablename__ = "consents"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String(32), index=True)
    purpose: Mapped[str] = mapped_column(String(32), info=PERSONAL)
    version: Mapped[str] = mapped_column(String(32), info=PERSONAL)
    given_at: Mapped[datetime] = mapped_column(DateTime, default=now, info=PERSONAL)
    withdrawn_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)
    account_deleted_at: Mapped[datetime | None] = mapped_column(DateTime)


class Export(Base):
    __tablename__ = "exports"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    status: Mapped[str] = mapped_column(String(16), default="queued", info=PERSONAL)  # queued|running|ready|failed
    path: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, info=PERSONAL)
    locked_until: Mapped[datetime | None] = mapped_column(DateTime)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime, index=True)


class Device(Base):
    __tablename__ = "devices"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    token_enc: Mapped[str] = mapped_column(Text)
    platform: Mapped[str] = mapped_column(String(8), info=PERSONAL)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, info=PERSONAL)


class Notification(Base):
    __tablename__ = "notifications"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    kind: Mapped[str] = mapped_column(String(32), info=PERSONAL)  # category
    payload_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)  # {"code": ..., "params": ...}
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, info=PERSONAL)
    read_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)


class Outbox(Base):
    """A message to send once the change that caused it is committed, or when quiet hours end."""

    __tablename__ = "outbox"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    channel: Mapped[str] = mapped_column(String(8))  # push | email | whatsapp
    category: Mapped[str] = mapped_column(String(32), info=PERSONAL)
    code: Mapped[str] = mapped_column(String(32), info=PERSONAL)
    params_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)
    send_after: Mapped[datetime] = mapped_column(DateTime, default=now, index=True)
    attempts: Mapped[int] = mapped_column(Integer, default=0, server_default="0")


class NotificationSettings(Base):
    __tablename__ = "notification_settings"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    categories: Mapped[str] = mapped_column(Text, default="{}", info=PERSONAL)  # JSON {category: bool}
    quiet_from: Mapped[str | None] = mapped_column(String(5), info=PERSONAL)
    quiet_to: Mapped[str | None] = mapped_column(String(5), info=PERSONAL)
    utc_offset_minutes: Mapped[int] = mapped_column(Integer, default=330, info=PERSONAL)


class HoroscopeCache(Base):
    """A composed horoscope. Rows of a moon sign have no owner; rows of a profile are personal."""

    __tablename__ = "horoscope_cache"
    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str | None] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    profile_id: Mapped[str | None] = mapped_column(String(32), index=True)
    data_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)
    expires_at: Mapped[datetime] = mapped_column(DateTime, index=True)


class SentenceSeen(Base):
    """Sentences already shown for a profile, so that none comes back soon."""

    __tablename__ = "horoscope_sentences_seen"
    profile_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    sentence_hash: Mapped[str] = mapped_column(String(64), primary_key=True, info=PERSONAL)
    seen_on: Mapped[date] = mapped_column(Date, primary_key=True, info=PERSONAL)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)


class Matching(Base):
    __tablename__ = "matchings"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    a_profile_id: Mapped[str | None] = mapped_column(String(32), index=True)
    b_profile_id: Mapped[str | None] = mapped_column(String(32), index=True)
    data_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, info=PERSONAL)


class MuhurtaSearch(Base):
    __tablename__ = "muhurta_searches"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    data_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, info=PERSONAL)


class AlertState(Base):
    """When a profile's transit alerts were last looked at, and which events were already sent."""

    __tablename__ = "alert_states"
    profile_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    checked_on: Mapped[date] = mapped_column(Date, index=True)
    sent_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)


class AssistantQuestion(Base):
    """One question to the assistant. The row counts towards the daily limit; its text may be cleared."""

    __tablename__ = "assistant_questions"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    profile_id: Mapped[str | None] = mapped_column(String(32), index=True)
    data_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)  # {question, topic, answer, source, lang}
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, index=True, info=PERSONAL)


class AssistantSpend(Base):
    """What the AI assistant has cost in a month, for the spend cap. Holds nothing about any user."""

    __tablename__ = "assistant_spend"
    month: Mapped[str] = mapped_column(String(7), primary_key=True)
    cost_inr: Mapped[float] = mapped_column(Float, default=0.0)


class ReferralCode(Base):
    __tablename__ = "referral_codes"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    code: Mapped[str] = mapped_column(String(12), unique=True, index=True, info=PERSONAL)


class Referral(Base):
    """`user_id` is the person who joined with a code; one referral each."""

    __tablename__ = "referrals"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    referrer_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, info=PERSONAL)


class FeatureFlag(Base):
    __tablename__ = "feature_flags"
    name: Mapped[str] = mapped_column(String(64), primary_key=True)
    enabled: Mapped[bool] = mapped_column(Boolean)
    updated_by: Mapped[str | None] = mapped_column(String(32))
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now)


class Kundli(Base):
    __tablename__ = "kundlis"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    lang: Mapped[str] = mapped_column(String(2))
    status: Mapped[str] = mapped_column(String(16), default="queued")  # queued | ready | delayed
    input_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)
    result_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, info=PERSONAL)
    ready_at: Mapped[datetime | None] = mapped_column(DateTime)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime, index=True)


class PastPeriodAnswers(Base):
    """What a person said about the past periods of one report (S8); goes with the report."""

    __tablename__ = "past_period_answers"
    kundli_id: Mapped[str] = mapped_column(
        ForeignKey("kundlis.id", ondelete="CASCADE"), primary_key=True, info=PERSONAL
    )
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    answers_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)  # {period id: true | false}
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now, info=PERSONAL)


class Job(Base):
    __tablename__ = "jobs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    kundli_id: Mapped[str] = mapped_column(ForeignKey("kundlis.id", ondelete="CASCADE"), index=True)
    run_after: Mapped[datetime] = mapped_column(DateTime, default=now, index=True)
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    locked_until: Mapped[datetime | None] = mapped_column(DateTime)


class ReportCost(Base):
    __tablename__ = "report_costs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # no foreign key: costs stay after the personal data is deleted
    kundli_id: Mapped[str | None] = mapped_column(String(32), index=True)
    model: Mapped[str] = mapped_column(String(64))
    input_tokens: Mapped[int] = mapped_column(Integer)
    output_tokens: Mapped[int] = mapped_column(Integer)
    cached_tokens: Mapped[int] = mapped_column(Integer)
    cost_inr: Mapped[float] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)


class Place(Base):
    __tablename__ = "places"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)  # GeoNames id
    name: Mapped[str] = mapped_column(String(200))
    name_mr: Mapped[str | None] = mapped_column(String(200))
    name_hi: Mapped[str | None] = mapped_column(String(200))
    district: Mapped[str] = mapped_column(String(200), default="")
    state: Mapped[str] = mapped_column(String(200), default="")
    country: Mapped[str] = mapped_column(String(2))
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    population: Mapped[int] = mapped_column(Integer, default=0)


class PlaceName(Base):
    __tablename__ = "place_names"
    # pattern_ops: prefix LIKE uses the index under any database collation
    __table_args__ = (
        Index("ix_place_names_prefix", "name_norm", postgresql_ops={"name_norm": "varchar_pattern_ops"}),
        Index("ix_place_names_place_id", "place_id"),  # without it, deleting places scans every name each time
    )
    name_norm: Mapped[str] = mapped_column(String(200), primary_key=True)
    place_id: Mapped[int] = mapped_column(ForeignKey("places.id", ondelete="CASCADE"), primary_key=True)


_factory: sessionmaker[Session] | None = None


def init_engine(url: str | None = None) -> sessionmaker[Session]:
    global _factory
    url = url or get_settings().database_url
    if url.startswith("sqlite"):
        args = {"connect_args": {"check_same_thread": False}}
    else:  # more connections than request threads, or threads waiting for one starve those that hold one
        size = get_settings().db_pool_size
        args = {"pool_pre_ping": True, "pool_size": size, "max_overflow": 2 * size}
    engine = create_engine(url, **args)
    if engine.dialect.name == "postgresql":

        @event.listens_for(engine, "connect")
        def limits(connection, _):  # a stuck transaction ends by itself instead of blocking everyone after it
            cursor = connection.cursor()
            cursor.execute("SET lock_timeout = '30s'")
            cursor.execute("SET idle_in_transaction_session_timeout = '10min'")
            cursor.close()
            connection.commit()

    _factory = sessionmaker(engine, expire_on_commit=False)
    return _factory


def session() -> Session:
    return (_factory or init_engine())()


from backend.app.booking import models as _booking  # noqa: E402, F401 - purohit and in-person bookings
from backend.app.consult import models as _consult  # noqa: E402, F401 - the consultation tables too
from backend.app.family import models as _family  # noqa: E402, F401 - family services
from backend.app.money import models as _money  # noqa: E402, F401 - the money tables share this metadata
from backend.app.partners import models as _partners  # noqa: E402, F401 - service partners
from backend.app.staff import models as _staff  # noqa: E402, F401 - support and staff tables too
from backend.app.store import models as _store  # noqa: E402, F401 - store, puja and live-session tables
from backend.app.trust import models as _trust  # noqa: E402, F401 - wellbeing, second opinion, diary
from backend.updates import models as _updates  # noqa: E402, F401 - the subscription service's tables
