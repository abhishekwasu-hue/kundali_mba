"""Purohit rites and in-person consultations booked through the app (PROMPT 17 A5, A5A). Money rows: kept after
account deletion without address and names. `user_id` is the customer."""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db import PERSONAL, Base
from backend.app.money.models import _id, _user, _when

KINDS = ("rite", "in_person")
MODES = ("home", "temple", "online")
# awaiting_payment -> offered -> accepted -> done -> completed; or declined -> offered / cancelled / refunded
STATUSES = ("awaiting_payment", "offered", "accepted", "done", "completed", "cancelled", "refunded", "disputed")


def _money() -> Mapped[int]:
    return mapped_column(Integer, default=0, server_default="0", info=PERSONAL)


class ServiceBooking(Base):
    __tablename__ = "service_bookings"
    id: Mapped[str] = _id()
    user_id: Mapped[str] = _user()
    kind: Mapped[str] = mapped_column(String(10), default="rite", info=PERSONAL)
    partner_id: Mapped[str] = mapped_column(String(32), index=True)  # service partner offered or accepted
    rite_key: Mapped[str] = mapped_column(String(48), default="", info=PERSONAL)
    mode: Mapped[str] = mapped_column(String(8), info=PERSONAL)
    status: Mapped[str] = mapped_column(String(16), default="awaiting_payment", index=True, info=PERSONAL)
    lang: Mapped[str] = mapped_column(String(2), info=PERSONAL)
    state: Mapped[str] = mapped_column(String(100), default="", info=PERSONAL)
    district: Mapped[str] = mapped_column(String(100), default="", info=PERSONAL)
    taluka: Mapped[str] = mapped_column(String(100), default="", info=PERSONAL)
    start_at: Mapped[datetime] = mapped_column(DateTime, index=True, info=PERSONAL)  # UTC
    payer_tz: Mapped[str] = mapped_column(String(48), default="Asia/Kolkata", info=PERSONAL)
    family_tz: Mapped[str] = mapped_column(String(48), default="Asia/Kolkata", info=PERSONAL)
    nri: Mapped[bool] = mapped_column(Boolean, default=False, info=PERSONAL)
    profile_id: Mapped[str | None] = mapped_column(String(32), info=PERSONAL)
    address_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)  # {address, phone}
    sankalp_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)  # {names, gotra}
    dakshina_paise: Mapped[int] = _money()  # for in_person: the consultation fee
    samagri_paise: Mapped[int] = _money()
    travel_paise: Mapped[int] = _money()
    fee_paise: Mapped[int] = _money()  # platform service fee, before GST
    fee_tax_paise: Mapped[int] = _money()
    commission_bps: Mapped[int] = mapped_column(Integer, default=0)  # as shown to the partner before accepting
    order_id: Mapped[str | None] = mapped_column(String(32), index=True)  # StoreOrder that carries the payment
    accept_by: Mapped[datetime | None] = mapped_column(DateTime, index=True)
    accepted_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)
    done_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)
    proof_due_at: Mapped[datetime | None] = mapped_column(DateTime, index=True)
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)
    created_at: Mapped[datetime] = _when()
    share_excluded: Mapped[str] = mapped_column(Text, default="", server_default="")  # refund ids the earning left out


class BookingOffer(Base):
    """Who was offered a booking, so it is not offered to them again."""

    __tablename__ = "booking_offers"
    booking_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    partner_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    offered_at: Mapped[datetime] = mapped_column(DateTime)
    outcome: Mapped[str] = mapped_column(String(10), default="")  # accepted | declined | timeout


class BookingProof(Base):
    __tablename__ = "booking_proofs"
    id: Mapped[str] = _id()
    booking_id: Mapped[str] = mapped_column(String(32), index=True)
    user_id: Mapped[str] = _user()  # the partner's account, who uploaded it
    kind: Mapped[str] = mapped_column(String(8), info=PERSONAL)  # photo | video
    path: Mapped[str] = mapped_column(String(300), info=PERSONAL)
    created_at: Mapped[datetime] = _when()


class BookingRating(Base):
    __tablename__ = "booking_ratings"
    booking_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = _user()
    partner_id: Mapped[str] = mapped_column(String(32), index=True)
    role: Mapped[str] = mapped_column(String(12))
    stars: Mapped[int] = mapped_column(Integer, info=PERSONAL)
    text_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)
    status: Mapped[str] = mapped_column(String(10), default="pending", server_default="pending")  # as Review.status
    created_at: Mapped[datetime] = _when()


class IntroUse(Base):
    """A customer's intro sessions: `intro_sessions` in config/partners.yaml per customer, across the platform."""

    __tablename__ = "intro_uses"
    user_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    session_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    astrologer_id: Mapped[str] = mapped_column(String(32), index=True)
    used_at: Mapped[datetime] = _when()
