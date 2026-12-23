"""Request bodies, with size limits on every free-text field."""

from datetime import date, time
from typing import Annotated, Literal

from pydantic import BaseModel, Field, field_validator

from backend.narrator.schema import Category, Lang, Topic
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
    utc_offset_minutes: float | None = Field(None, ge=-840, le=900)
    time_standard: str | None = Field(None, max_length=32)

    @field_validator("birth_date")
    @classmethod
    def not_in_future(cls, value: date) -> date:
        # years outside the ephemeris range pass here, so the engine answers with its translatable code
        if date.today() < value and value.year <= 2149:
            raise ValueError("birth date is in the future")
        return value


class Karma(BaseModel):
    activity: Activity = "other"
    job_title: str = Field("", max_length=100)
    hours_per_day: int = Field(8, ge=0, le=16)
    days_per_week: int = Field(6, ge=1, le=7)
    responsibilities: str = Field("", max_length=300)
    other_activities: list[Short] = Field([], max_length=12)
    goals: list[Short] = Field([], max_length=12)
    goals_text: str = Field("", max_length=300)
    wake_time: str = Field("", max_length=5)
    exercise: Habit = "none"
    meditation: Habit = "none"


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


class KundliRequest(ProfileData):
    lang: Lang
    report_date: date | None = None  # the day the report is written for; today when left out
    consent_age: bool
    consent_storage: bool
    consent_improve: bool = False


class PreviewRequest(BaseModel):
    birth: BirthData


class OtpRequest(BaseModel):
    email: str = Field(pattern=r"^[^@\s]{1,64}@[^@\s]{1,190}\.[^@\s]{2,}$")


class OtpVerify(OtpRequest):
    code: str = Field(pattern=r"^\d{6}$")


class TopicChoice(BaseModel):
    topic: Topic
