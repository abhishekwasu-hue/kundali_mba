"""C1: what the order form adds. Everything is optional; nothing is assumed when it is left out. The backend keeps
these inside the encrypted profile data."""

from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

EventKind = Literal["first_job", "job_change", "marriage", "move_abroad", "child_birth", "business_start", "property"]


Planet = Literal["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu"]


class _Base(BaseModel):
    model_config = ConfigDict(extra="forbid")


class LifeEvent(_Base):
    kind: EventKind
    year: int = Field(ge=1850, le=2149)
    month: int = Field(ge=1, le=12)

    @property
    def day(self) -> date:
        return date(self.year, self.month, 15)


class FamilyBusiness(_Base):
    kind: str = Field("", max_length=100)
    run_by: str = Field("", max_length=100)
    wish: Literal["join", "expand", "no"] | None = None


class Compare(_Base):
    """C4.7: values from the person's report of another provider."""

    lagna_sign: int | None = Field(None, ge=0, le=11)
    lagna_degree: float | None = Field(None, ge=0, lt=30)
    moon_nakshatra: int | None = Field(None, ge=0, le=26)
    balance_lord: Planet | None = None
    balance_years: int = Field(0, ge=0, le=20)
    balance_months: int = Field(0, ge=0, le=11)
    balance_days: int = Field(0, ge=0, le=31)


class CompleteInputs(_Base):
    education: str = Field("", max_length=100)
    profession: str = Field("", max_length=100)
    experience_years: int | None = Field(None, ge=0, le=60)
    current_role: str = Field("", max_length=100)
    employer_type: Literal["job", "business", "both"] | None = None
    family_business: FamilyBusiness | None = None
    country: str = Field("", max_length=60)
    abroad: Literal["living", "planning", "no"] | None = None
    marital_status: Literal["single", "married", "separated", "widowed"] | None = None
    spouse_profession: str = Field("", max_length=100)
    children_count: int | None = Field(None, ge=0, le=15)
    children_birth_years: list[int] = Field([], max_length=15)
    trading: Literal["none", "learning", "practising", "active"] | None = None
    trading_years: int | None = Field(None, ge=0, le=60)
    events: list[LifeEvent] = Field([], max_length=5)
    questions: list[Annotated[str, Field(max_length=300)]] = Field([], max_length=5)
    compare: Compare | None = None

    @property
    def has_children(self) -> bool:
        return bool(self.children_count or self.children_birth_years)

    @property
    def trades(self) -> bool:
        return self.trading not in (None, "none")

    def own_words(self) -> list[str]:
        """What the person typed, which the wording checks do not read."""
        business = self.family_business
        typed = [self.education, self.profession, self.current_role, self.country, self.spouse_profession,
                 business.kind if business else "", business.run_by if business else "", *self.questions]  # fmt: skip
        return [t.strip() for t in typed if len(t.strip()) > 2]
