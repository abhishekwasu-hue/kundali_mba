"""Store, puja and live-session tables (docs/DATA_MODEL.md). The catalogue is written by staff only."""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db import PERSONAL, Base, now


def _id() -> Mapped[str]:
    return mapped_column(String(32), primary_key=True)


class StoreItem(Base):
    __tablename__ = "store_items"
    id: Mapped[str] = _id()
    kind: Mapped[str] = mapped_column(String(8))  # physical | puja
    names: Mapped[str] = mapped_column(Text)  # {"mr": ..., "hi": ..., "en": ...}
    about: Mapped[str] = mapped_column(Text)
    price_paise: Mapped[int] = mapped_column(Integer)
    stock: Mapped[int] = mapped_column(Integer, default=0)  # physical items; never below zero
    active: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)


class PujaSlot(Base):
    __tablename__ = "puja_slots"
    id: Mapped[str] = _id()
    item_id: Mapped[str] = mapped_column(String(32), index=True)
    starts_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    capacity: Mapped[int] = mapped_column(Integer)
    booked: Mapped[int] = mapped_column(Integer, default=0)


class LiveSession(Base):
    """One-to-many over the call provider. Never recorded."""

    __tablename__ = "live_sessions"
    id: Mapped[str] = _id()
    titles: Mapped[str] = mapped_column(Text)
    about: Mapped[str] = mapped_column(Text)
    host_astrologer_id: Mapped[str] = mapped_column(String(32), index=True)
    starts_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    duration_minutes: Mapped[int] = mapped_column(Integer)
    capacity: Mapped[int] = mapped_column(Integer)
    booked: Mapped[int] = mapped_column(Integer, default=0)
    price_paise: Mapped[int] = mapped_column(Integer, default=0)  # 0 = free
    play_product_id: Mapped[str] = mapped_column(String(64), default="")
    apple_product_id: Mapped[str] = mapped_column(String(64), default="")
    state: Mapped[str] = mapped_column(String(10), default="scheduled")  # scheduled|live|ended|cancelled
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)


class StoreOrder(Base):
    """A goods order, a puja booking or a live-session ticket. Kept, without the address, after account deletion."""

    __tablename__ = "store_orders"
    id: Mapped[str] = _id()
    user_id: Mapped[str] = mapped_column(String(32), index=True)
    kind: Mapped[str] = mapped_column(String(8), info=PERSONAL)  # physical | puja | live
    ref_id: Mapped[str] = mapped_column(String(32), default="", index=True, info=PERSONAL)  # puja slot or live session
    lines_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)  # [{item_id, name, qty, unit_paise}]
    address_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)  # delivery address or names for the puja
    total_paise: Mapped[int] = mapped_column(Integer, info=PERSONAL)  # price before any tax added on top
    status: Mapped[str] = mapped_column(String(20), default="awaiting_payment", info=PERSONAL)
    held: Mapped[bool] = mapped_column(Boolean, default=True)  # stock or a place is taken for this order
    hold_until: Mapped[datetime] = mapped_column(DateTime, index=True)
    tracking: Mapped[str] = mapped_column(String(120), default="", info=PERSONAL)
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)
    # set when we (or the buyer) cancelled or took it back: it stays so even if the refund then fails
    cancelled_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)  # nothing more to fulfil since
    return_reason_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, info=PERSONAL)
