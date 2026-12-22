"""Database tables (SQLAlchemy 2). PostgreSQL in production; SQLite is accepted for unit tests."""

from datetime import UTC, datetime

from sqlalchemy import DateTime, Float, ForeignKey, Index, Integer, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

from backend.app.config import get_settings


def now() -> datetime:
    """UTC without tzinfo, so PostgreSQL and SQLite compare the same way."""
    return datetime.now(UTC).replace(tzinfo=None)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    email_hash: Mapped[str | None] = mapped_column(String(64), unique=True)
    email_enc: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

    @property
    def is_guest(self) -> bool:
        return self.email_hash is None


class OtpCode(Base):
    __tablename__ = "otp_codes"
    email_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    code_hash: Mapped[str] = mapped_column(String(64))
    expires_at: Mapped[datetime] = mapped_column(DateTime)
    attempts: Mapped[int] = mapped_column(Integer, default=0)


class Profile(Base):
    __tablename__ = "profiles"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    data_enc: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)


class Kundli(Base):
    __tablename__ = "kundlis"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    lang: Mapped[str] = mapped_column(String(2))
    status: Mapped[str] = mapped_column(String(16), default="queued")  # queued | ready | delayed
    input_enc: Mapped[str] = mapped_column(Text)
    result_enc: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    ready_at: Mapped[datetime | None] = mapped_column(DateTime)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime, index=True)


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
    args = {"connect_args": {"check_same_thread": False}} if url.startswith("sqlite") else {"pool_pre_ping": True}
    _factory = sessionmaker(create_engine(url, **args), expire_on_commit=False)
    return _factory


def session() -> Session:
    return (_factory or init_engine())()
