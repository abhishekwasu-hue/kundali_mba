"""Family services (PROMPT 17 part B). Names, dates and choices are encrypted."""

from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db import PERSONAL, Base
from backend.app.money.models import _id, _when


def _owner() -> Mapped[str]:
    return mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)


class Ancestor(Base):
    __tablename__ = "ancestors"
    id: Mapped[str] = _id()
    user_id: Mapped[str] = _owner()
    # {name, relation, death: {date, time, place...} | tithi: {tithi, paksha, month}, month_system, city, tz}
    data_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)
    created_at: Mapped[datetime] = _when()


class FamilyPreference(Base):
    """One family member (a profile): chosen vrats and festivals, tithi birthday, city and time zone, reminders."""

    __tablename__ = "family_preferences"
    profile_id: Mapped[str] = mapped_column(ForeignKey("profiles.id", ondelete="CASCADE"), primary_key=True)
    user_id: Mapped[str] = _owner()
    data_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)
    updated_at: Mapped[datetime] = _when()


class FamilyReminder(Base):
    """A reminder already sent, so that it is not sent twice. `subject_id`: an ancestor or a profile."""

    __tablename__ = "family_reminders"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    subject_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    kind: Mapped[str] = mapped_column(String(48), primary_key=True, info=PERSONAL)  # e.g. shraddha:7
    on_date: Mapped[date] = mapped_column(Date, primary_key=True, info=PERSONAL)


class NameShortlist(Base):
    __tablename__ = "name_shortlists"
    id: Mapped[str] = _id()
    user_id: Mapped[str] = _owner()
    data_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)  # {profile_id, names: [id]}
    share_hash: Mapped[str | None] = mapped_column(String(64), unique=True, index=True)
    share_expires_at: Mapped[datetime | None] = mapped_column(DateTime, index=True)
    created_at: Mapped[datetime] = _when()
