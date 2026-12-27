"""Service partners (PROMPT 17, parts A and A5A). Like the consultation tables: no foreign key to users.

One `ServicePartner` per account holds the identity and payout details, done once for every role; `PartnerRole` holds
what is decided per role. `Astrologer` (consult.models) reads and writes these through proxy attributes."""

from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Float, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db import PERSONAL, Base, now
from backend.app.money.models import _id, _user, _when

ROLES = ("astrologer", "purohit")
ROLE_STATUSES = ("applied", "test", "checks", "interview", "approved", "rejected", "suspended")


class ServicePartner(Base):
    __tablename__ = "service_partners"
    id: Mapped[str] = _id()
    user_id: Mapped[str] = mapped_column(String(32), unique=True)
    display_name: Mapped[str] = mapped_column(String(80), default="", server_default="", info=PERSONAL)
    photo_url: Mapped[str] = mapped_column(String(300), default="", server_default="", info=PERSONAL)
    languages: Mapped[str] = mapped_column(String(64), default="", server_default="", info=PERSONAL)  # ",mr,hi,"
    experience_years: Mapped[int] = mapped_column(Integer, default=0, server_default="0", info=PERSONAL)
    bio_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)  # {"mr": ..., "hi": ..., "en": ...}
    kyc_status: Mapped[str] = mapped_column(String(12), default="none", server_default="none", info=PERSONAL)
    linked_account_id: Mapped[str | None] = mapped_column(String(64), info=PERSONAL)
    bank_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)
    pan_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)
    agreement_version: Mapped[str] = mapped_column(String(8), default="", server_default="", info=PERSONAL)
    agreed_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)
    public_listing: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0", info=PERSONAL)
    progress_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)  # the /join form, saved to resume
    referral_code: Mapped[str | None] = mapped_column(String(12), unique=True, index=True, info=PERSONAL)
    referred_by: Mapped[str | None] = mapped_column(String(32), index=True, info=PERSONAL)  # a partner's id
    created_at: Mapped[datetime] = _when()

    roles: Mapped[list["PartnerRole"]] = relationship(
        primaryjoin="ServicePartner.id == foreign(PartnerRole.partner_id)",
        lazy="selectin",
        cascade="all, delete-orphan",
    )

    def role(self, name: str) -> "PartnerRole | None":
        return next((r for r in self.roles if r.role == name), None)


class PartnerRole(Base):
    __tablename__ = "partner_roles"
    partner_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    role: Mapped[str] = mapped_column(String(12), primary_key=True)  # astrologer | purohit
    user_id: Mapped[str] = _user()
    status: Mapped[str] = mapped_column(String(12), default="applied", server_default="applied", info=PERSONAL)
    verified_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)
    commission_bps: Mapped[int | None] = mapped_column(Integer, info=PERSONAL)
    rating_sum: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    rating_count: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    created_at: Mapped[datetime] = _when()


class PurohitProfile(Base):
    __tablename__ = "purohit_profiles"
    partner_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = _user()
    traditions: Mapped[str] = mapped_column(String(200), default="", info=PERSONAL)  # ",rigvedi,"
    home_radius_km: Mapped[int] = mapped_column(Integer, default=0, info=PERSONAL)  # 0 = no home visits
    latitude: Mapped[float | None] = mapped_column(Float, info=PERSONAL)  # base for distance
    longitude: Mapped[float | None] = mapped_column(Float, info=PERSONAL)
    online_sankalp: Mapped[bool] = mapped_column(Boolean, default=False, info=PERSONAL)
    accepting: Mapped[bool] = mapped_column(Boolean, default=True, info=PERSONAL)
    updated_at: Mapped[datetime] = _when()


class PartnerArea(Base):
    """A district, or a taluka of it, a partner serves in one role. `taluka` empty = the whole district."""

    __tablename__ = "partner_areas"
    partner_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    role: Mapped[str] = mapped_column(String(12), primary_key=True)
    state: Mapped[str] = mapped_column(String(100), primary_key=True)
    district: Mapped[str] = mapped_column(String(100), primary_key=True, index=True)
    taluka: Mapped[str] = mapped_column(String(100), primary_key=True, default="")
    user_id: Mapped[str] = _user()
    created_at: Mapped[datetime] = _when()


class PartnerRite(Base):
    __tablename__ = "partner_rites"
    partner_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    rite_key: Mapped[str] = mapped_column(String(48), primary_key=True, index=True)
    user_id: Mapped[str] = _user()
    dakshina_paise: Mapped[int] = mapped_column(Integer, info=PERSONAL)
    samagri_included: Mapped[bool] = mapped_column(Boolean, default=False, info=PERSONAL)
    samagri_paise: Mapped[int] = mapped_column(Integer, default=0, info=PERSONAL)  # 0 when included or family brings
    travel_paise: Mapped[int] = mapped_column(Integer, default=0, info=PERSONAL)
    temple_id: Mapped[str | None] = mapped_column(String(32), info=PERSONAL)  # TempleAuthorisation, verified
    active: Mapped[bool] = mapped_column(Boolean, default=True, info=PERSONAL)


class PartnerHours(Base):
    __tablename__ = "partner_hours"
    id: Mapped[str] = _id()
    partner_id: Mapped[str] = mapped_column(String(32), index=True)
    user_id: Mapped[str] = _user()
    weekday: Mapped[int] = mapped_column(Integer, info=PERSONAL)  # 0 = Monday, IST
    start: Mapped[str] = mapped_column(String(5), info=PERSONAL)
    end: Mapped[str] = mapped_column(String(5), info=PERSONAL)


class PartnerBlockedDate(Base):
    __tablename__ = "partner_blocked_dates"
    partner_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    day: Mapped[date] = mapped_column(Date, primary_key=True, info=PERSONAL)
    user_id: Mapped[str] = _user()


class PartnerReference(Base):
    """A person the applicant names. Their details are personal; the staff notes are not exported."""

    __tablename__ = "partner_references"
    id: Mapped[str] = _id()
    partner_id: Mapped[str] = mapped_column(String(32), index=True)
    user_id: Mapped[str] = _user()
    data_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)  # {name, phone, relation}
    outcome: Mapped[str] = mapped_column(String(8), default="pending")  # pending | positive | negative
    notes_enc: Mapped[str | None] = mapped_column(Text)
    checked_by: Mapped[str | None] = mapped_column(String(32))
    checked_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = _when()


class TempleAuthorisation(Base):
    """A temple's name is shown only while a row for it is `verified`."""

    __tablename__ = "temple_authorisations"
    id: Mapped[str] = _id()
    partner_id: Mapped[str] = mapped_column(String(32), index=True)
    user_id: Mapped[str] = _user()
    temple_name: Mapped[str] = mapped_column(String(160), info=PERSONAL)
    file_path: Mapped[str] = mapped_column(String(300), info=PERSONAL)
    status: Mapped[str] = mapped_column(String(10), default="pending", info=PERSONAL)  # pending|verified|rejected
    decided_by: Mapped[str | None] = mapped_column(String(32))
    decided_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = _when()


class RiteSetting(Base):
    """The admin's changes to one rite of config/rites.yaml."""

    __tablename__ = "rite_settings"
    rite_key: Mapped[str] = mapped_column(String(48), primary_key=True)
    min_paise: Mapped[int] = mapped_column(Integer)
    max_paise: Mapped[int] = mapped_column(Integer)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    data: Mapped[str | None] = mapped_column(Text)  # JSON that replaces the file's names / description / samagri
    updated_by: Mapped[str | None] = mapped_column(String(32))
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now)  # staff's, not personal


class MarketplaceEvent(Base):
    """Area searches and profile views, without who: unserved districts and view-to-booking conversion."""

    __tablename__ = "marketplace_events"
    __table_args__ = (UniqueConstraint("day", "kind", "state", "district", "role", "partner_id"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    day: Mapped[date] = mapped_column(Date, index=True)
    kind: Mapped[str] = mapped_column(String(12))  # search | empty | view
    state: Mapped[str] = mapped_column(String(100), default="")
    district: Mapped[str] = mapped_column(String(100), default="")
    role: Mapped[str] = mapped_column(String(12), default="")
    partner_id: Mapped[str] = mapped_column(String(32), default="")
    count: Mapped[int] = mapped_column(Integer, default=0)
