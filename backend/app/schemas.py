"""Request bodies, with size limits on every free-text field."""

from datetime import UTC, date, datetime, time, timedelta
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool, field_validator, model_validator

from backend.narrator.schema import Category, Lang, Topic
from engine.complete.inputs import CompleteInputs
from engine.models import TimeAccuracy

Short = Annotated[str, Field(max_length=60)]
Activity = Literal[
    "job_government", "job_private", "business", "farming", "profession", "student", "homemaker", "retired",
    "looking", "other",
]  # fmt: skip
Habit = Literal["none", "sometimes", "daily"]


class BirthData(BaseModel):
    birth_date: date
    birth_time: time = time(12, 0)
    time_accuracy: TimeAccuracy = "exact"
    place_name: str = Field("", max_length=200)
    latitude: float = Field(ge=-66.5, le=66.5)
    longitude: float = Field(ge=-180, le=180)
    country: str = Field("", pattern="^([A-Z]{2})?$")
    utc_offset_minutes: float | None = Field(None, ge=-840, le=900)
    time_standard: str | None = Field(None, max_length=32)

    @field_validator("birth_date")
    @classmethod
    def not_in_future(cls, value: date) -> date:
        # years outside the ephemeris range pass here, so the engine answers with its translatable code
        # "today" where the day begins first, so that a baby born after midnight in India is not refused
        if (datetime.now(UTC) + timedelta(hours=14)).date() < value and value.year <= 2149:
            raise ValueError("birth date is in the future")
        return value


TrackSystem = Literal["savings", "written_records", "fixed_routine", "risk_limit", "mentor"]


class TrackRecord(BaseModel):
    """Change order 15, K3.1: the user's own account of their past. All optional; nothing is assumed."""

    years_in_field: int | None = Field(None, ge=0, le=60)  # experience_years when left out
    past_results: Literal["good", "mixed", "poor"] | None = None
    systems: list[TrackSystem] = Field([], max_length=5)
    hard_times: Literal["recovered_stronger", "recovered", "still_recovering", "none_yet"] | None = None
    hard_times_note: str = Field("", max_length=300)  # free text: never sent to the model


class Karma(BaseModel):
    activity: Activity = "other"
    job_title: str = Field("", max_length=100)
    hours_per_day: int = Field(8, ge=0, le=16)
    days_per_week: int = Field(6, ge=1, le=7)
    experience_years: int = Field(0, ge=0, le=60)
    responsibilities: str = Field("", max_length=300)
    other_activities: list[Short] = Field([], max_length=12)
    goals: list[Short] = Field([], max_length=12)
    goals_text: str = Field("", max_length=300)
    wake_time: str = Field("", max_length=5)
    exercise: Habit = "none"
    meditation: Habit = "none"
    track: TrackRecord | None = None

    def track_input(self) -> dict | None:
        """The track record for engine.karma.capacity: years_in_field falls back to experience_years (above 0).
        None when the user gave nothing."""
        data = self.track.model_dump() if self.track else {}
        if data.get("years_in_field") is None and self.experience_years:
            data["years_in_field"] = self.experience_years
        return data if any(v not in (None, "", []) for v in data.values()) else None


class QuestionIn(BaseModel):
    category: Category = "other"
    text: str = Field(min_length=3, max_length=300)
    topic: Topic | None = None


class ProfileData(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    gender: Literal["male", "female"] | None = None
    birth: BirthData
    karma: Karma = Karma()
    questions: list[QuestionIn] = Field([], max_length=10)
    # the order form of the complete patrika (change order 18, C1): all optional, kept with the profile
    complete: CompleteInputs | None = None


class KundliRequest(ProfileData):
    lang: Lang
    report_date: date | None = None  # the day the report is written for; today when left out
    consent_age: bool
    consent_storage: bool
    consent_improve: bool = False


class PreviewRequest(BaseModel):
    birth: BirthData


class ReturnSpan(BaseModel):
    """The user's own return for a stretch of months; `end` is not part of it."""

    start: date
    end: date
    monthly_return: float = Field(ge=-1, le=1, allow_inf_nan=False)

    @model_validator(mode="after")
    def _ordered(self):
        if self.end <= self.start:
            raise ValueError("end must be after start")
        return self


class IncomePlanRequest(BaseModel):
    """C4.3: the user's own numbers, returns and shares as fractions (0.02 = 2%). Nothing is stored."""

    capital: float = Field(ge=0, le=1e12, allow_inf_nan=False)
    monthly_return: float = Field(ge=-1, le=1, allow_inf_nan=False)
    reinvest_share: float = Field(ge=0, le=1, allow_inf_nan=False)
    monthly_topup: float = Field(0, ge=0, le=1e10, allow_inf_nan=False)
    months: int = Field(36, ge=1, le=120)
    start: date = Field(ge=date(1900, 1, 1), le=date(2200, 1, 1))  # months are counted forward from it
    scenarios: list[ReturnSpan] = Field([], max_length=12)


class OtpRequest(BaseModel):
    email: str = Field(pattern=r"^[^@\s]{1,64}@[^@\s]{1,190}\.[^@\s]{2,}$")


class EmailVerify(OtpRequest):
    code: str = Field(pattern=r"^[0-9]{6}$")
    link: bool = False  # add this address to the account that is signed in


class TopicChoice(BaseModel):
    topic: Topic


class PastAnswers(BaseModel):
    """Period id to yes or no; null takes an answer back."""

    answers: dict[Annotated[str, Field(max_length=60)], StrictBool | None] = Field(min_length=1, max_length=24)


Phone = Annotated[str, Field(pattern=r"^\+[1-9][0-9]{7,14}$")]  # E.164


class PhoneRequest(BaseModel):
    phone: Phone


class PhoneVerify(PhoneRequest):
    code: str = Field(pattern=r"^[0-9]{6}$")
    link: bool = False  # add this number to the account that is signed in


class IdTokenIn(BaseModel):
    id_token: str = Field(min_length=20, max_length=8000)
    nonce: str = Field(min_length=20, max_length=200)
    link: bool = False


class MePatch(BaseModel):
    lang: Lang | None = None
    age_confirmed: bool | None = None
    horoscope_profile_id: str | None = Field(None, max_length=32)


class ProfileIn(ProfileData):
    relation: Literal["self", "spouse", "child", "parent", "sibling", "relative", "friend", "other"] = "self"
    permission_confirmed: bool = False  # the person has agreed that their details are kept here
    daily_horoscope: bool = False


class ConsentIn(BaseModel):
    purpose: Literal["age", "terms", "privacy", "storage", "improve", "marketing", "ai_assistant", "whatsapp",
                     "email_updates", "whatsapp_updates"]
    version: str = Field(pattern=r"^[A-Za-z0-9._-]{1,32}$")


class DeviceIn(BaseModel):
    token: str = Field(min_length=8, max_length=4096)
    platform: Literal["android", "ios", "web"]


Clock = Annotated[str, Field(pattern=r"^([01][0-9]|2[0-3]):[0-5][0-9]$")]


class QuietHours(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    start: Clock = Field(alias="from")
    end: Clock = Field(alias="to")


class NotificationSettingsIn(BaseModel):
    categories: dict[Literal["account", "reports", "horoscope", "alerts", "consultations", "offers"], bool] = {}
    quiet_hours: QuietHours | None = None
    utc_offset_minutes: int = Field(330, ge=-840, le=900)


class ReferralClaim(BaseModel):
    code: str = Field(min_length=6, max_length=12)
