"""M6: the second sign-in step for staff, support tickets, grievances and breach records."""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db import PERSONAL, Base, now


class StaffTotp(Base):
    """One authenticator secret per staff member. Not part of a data export."""

    __tablename__ = "staff_totp"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    secret_enc: Mapped[str] = mapped_column(Text)
    confirmed: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")
    last_step: Mapped[int] = mapped_column(Integer, default=0, server_default="0")  # a code works once


class Ticket(Base):
    """Kept after account deletion under a random key, until the retention date (docs/DATA_MODEL.md)."""

    __tablename__ = "tickets"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = mapped_column(String(32), index=True)
    category: Mapped[str] = mapped_column(String(16), info=PERSONAL)
    status: Mapped[str] = mapped_column(String(8), default="open", index=True, info=PERSONAL)  # open|answered|closed
    subject_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, info=PERSONAL)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime, index=True)


class TicketMessage(Base):
    __tablename__ = "ticket_messages"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ticket_id: Mapped[str] = mapped_column(String(32), index=True)
    user_id: Mapped[str] = mapped_column(String(32), index=True)  # the ticket's owner, also on staff replies
    staff_id: Mapped[str] = mapped_column(String(32), default="", server_default="")  # empty = from the user
    body_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, info=PERSONAL)


class Grievance(Base):
    """Register of complaints. Due times come from settings; none is assumed."""

    __tablename__ = "grievances"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = mapped_column(String(32), default="", index=True)  # empty = came in outside the app
    ticket_id: Mapped[str] = mapped_column(String(32), default="", server_default="")
    source: Mapped[str] = mapped_column(String(8), default="app", info=PERSONAL)  # app|email|letter|phone|other
    status: Mapped[str] = mapped_column(String(12), default="received", index=True, info=PERSONAL)
    summary_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)
    received_at: Mapped[datetime] = mapped_column(DateTime, default=now, info=PERSONAL)
    ack_by: Mapped[datetime | None] = mapped_column(DateTime)
    resolve_by: Mapped[datetime | None] = mapped_column(DateTime)
    acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)
    resolution_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)


class Banner(Base):
    """A short notice in one language, shown in the app between two times. Plain text and an in-app link only."""

    __tablename__ = "banners"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    lang: Mapped[str] = mapped_column(String(2), index=True)
    title: Mapped[str] = mapped_column(String(80))
    body: Mapped[str] = mapped_column(String(200), default="")
    link: Mapped[str] = mapped_column(String(64), default="")
    starts_at: Mapped[datetime] = mapped_column(DateTime)
    ends_at: Mapped[datetime] = mapped_column(DateTime)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_by: Mapped[str] = mapped_column(String(32))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)


class ContentVersion(Base):
    """Edited text of a help, learn or legal page. Version 0 is the one draft; published and withdrawn rows are the
    history and are not changed. The highest version is what readers get."""

    __tablename__ = "content_versions"
    __table_args__ = (UniqueConstraint("key", "lang", "version"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    key: Mapped[str] = mapped_column(String(48))  # help | learn:<slug> | legal:<page>
    lang: Mapped[str] = mapped_column(String(2))
    version: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(10))  # draft | published | withdrawn
    revision: Mapped[int] = mapped_column(Integer, default=1)  # of the draft: what is published is what was seen
    body: Mapped[str] = mapped_column(Text)  # JSON
    updated_by: Mapped[str] = mapped_column(String(32))
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    published_by: Mapped[str] = mapped_column(String(32), default="")
    published_at: Mapped[datetime | None] = mapped_column(DateTime)


class BreachRecord(Base):
    """A data breach and what was done. Written by admins; never deleted by the app."""

    __tablename__ = "breach_records"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    detected_at: Mapped[datetime] = mapped_column(DateTime)
    occurred_at: Mapped[datetime | None] = mapped_column(DateTime)
    summary_enc: Mapped[str] = mapped_column(Text)
    data_types: Mapped[str] = mapped_column(String(200), default="")
    affected_count: Mapped[int | None] = mapped_column(Integer)
    actions_enc: Mapped[str | None] = mapped_column(Text)
    board_notified_at: Mapped[datetime | None] = mapped_column(DateTime)
    users_notified_at: Mapped[datetime | None] = mapped_column(DateTime)
    status: Mapped[str] = mapped_column(String(8), default="open", server_default="open")  # open|closed
    created_by: Mapped[str] = mapped_column(String(32))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
