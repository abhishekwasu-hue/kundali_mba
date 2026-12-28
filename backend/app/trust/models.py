"""Wellbeing quiet period, second opinion and prediction diary (PROMPT 17 parts C and D). Never the matched words."""

from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db import PERSONAL, Base
from backend.app.money.models import _id, _when


def _owner() -> Mapped[str]:
    return mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)


class WellbeingHold(Base):
    """No marketing and no paid-remedy suggestions until `quiet_until`."""

    __tablename__ = "wellbeing_holds"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    quiet_until: Mapped[datetime] = mapped_column(DateTime, info=PERSONAL)


class SecondOpinion(Base):
    __tablename__ = "second_opinions"
    id: Mapped[str] = _id()
    user_id: Mapped[str] = _owner()
    profile_id: Mapped[str] = mapped_column(String(32), index=True, info=PERSONAL)
    data_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)  # {claim, lang, results}
    review: Mapped[str] = mapped_column(String(10), default="none", info=PERSONAL)  # none | asked | done
    created_at: Mapped[datetime] = _when()


class Prediction(Base):
    __tablename__ = "predictions"
    id: Mapped[str] = _id()
    user_id: Mapped[str] = _owner()
    profile_id: Mapped[str | None] = mapped_column(String(32), index=True, info=PERSONAL)
    source: Mapped[str] = mapped_column(String(8), info=PERSONAL)  # app | other | self
    topic: Mapped[str] = mapped_column(String(24), info=PERSONAL)
    data_enc: Mapped[str] = mapped_column(Text, info=PERSONAL)  # {text, note}
    window_from: Mapped[date] = mapped_column(Date, info=PERSONAL)
    window_to: Mapped[date] = mapped_column(Date, index=True, info=PERSONAL)
    outcome: Mapped[str] = mapped_column(String(8), default="", info=PERSONAL)  # "" | yes | partly | no
    reminded_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)
    answered_at: Mapped[datetime | None] = mapped_column(DateTime, info=PERSONAL)
    aggregate_opt_in: Mapped[bool] = mapped_column(Boolean, default=False, info=PERSONAL)
    created_at: Mapped[datetime] = _when()
