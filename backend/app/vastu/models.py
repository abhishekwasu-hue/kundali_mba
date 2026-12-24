"""Vastu tables (docs/modules/vastu.md). Addresses, plans, images and coordinates are personal data."""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, LargeBinary, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db import PERSONAL, Base, now


def _id() -> Mapped[str]:
    return mapped_column(String(32), primary_key=True)


def _user() -> Mapped[str]:
    return mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)


def _property() -> Mapped[str]:
    return mapped_column(ForeignKey("vastu_properties.id", ondelete="CASCADE"), index=True)


class VastuProperty(Base):
    __tablename__ = "vastu_properties"
    id: Mapped[str] = _id()
    user_id: Mapped[str] = _user()
    data_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)  # the profile fields of the property
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, info=PERSONAL)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now, index=True, info=PERSONAL)


class VastuPropertyChange(Base):
    """Which fields were changed and when; the earlier values are not kept."""

    __tablename__ = "vastu_property_changes"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    property_id: Mapped[str] = _property()
    user_id: Mapped[str] = _user()
    fields: Mapped[str] = mapped_column(String(300), info=PERSONAL)  # comma separated
    changed_at: Mapped[datetime] = mapped_column(DateTime, default=now, info=PERSONAL)


class VastuPlan(Base):
    __tablename__ = "vastu_plans"
    __table_args__ = (UniqueConstraint("property_id", "floor"),)
    id: Mapped[str] = _id()
    property_id: Mapped[str] = _property()
    user_id: Mapped[str] = _user()
    floor: Mapped[int] = mapped_column(Integer, info=PERSONAL)
    version: Mapped[int] = mapped_column(Integer, default=0, server_default="0")  # 0: an image but no drawing
    data_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)
    # encrypted; goes into the export as a file. Deferred: listing plans never loads the files.
    image: Mapped[bytes | None] = mapped_column(LargeBinary, deferred=True)
    image_type: Mapped[str | None] = mapped_column(String(20), info=PERSONAL)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now, info=PERSONAL)


class VastuReading(Base):
    __tablename__ = "vastu_readings"
    id: Mapped[str] = _id()
    property_id: Mapped[str] = _property()
    user_id: Mapped[str] = _user()
    data_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)  # the readings and what came of them
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, info=PERSONAL)


class VastuShare(Base):
    """A snapshot of one property, shown to the expert of one session while the client's consent stands."""

    __tablename__ = "vastu_shares"
    session_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    property_id: Mapped[str] = _property()
    user_id: Mapped[str] = _user()  # the client
    astrologer_id: Mapped[str] = mapped_column(String(32), index=True)
    snapshot_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)  # None once the consent is withdrawn
    notes_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)  # what the expert wrote for the client
    consented_at: Mapped[datetime] = mapped_column(DateTime, default=now, info=PERSONAL)
    withdrawn_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)
