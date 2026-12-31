"""What reviews cost in a month, for the cap. The review itself is kept in its order (`report_orders.review_*`), so it
is erased with it."""

from sqlalchemy import Float, String
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db import Base


class AiReviewSpend(Base):
    __tablename__ = "ai_review_spend"
    month: Mapped[str] = mapped_column(String(7), primary_key=True)
    cost_inr: Mapped[float] = mapped_column(Float, default=0.0)
