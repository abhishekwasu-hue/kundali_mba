"""The narrator's output contract."""

from typing import Literal

from pydantic import BaseModel

Lang = Literal["mr", "hi", "en"]
Category = Literal["career", "money", "education", "family", "marriage", "health_lifestyle", "business", "other"]


class Question(BaseModel):
    category: Category
    text: str


class Person(BaseModel):
    """What the narrator may know: first name only, never contact details, birth place or exact time."""

    first_name: str
    gender: str | None = None
    activity: str = "other"
    job_title: str = ""
    hours_per_day: int = 0
    days_per_week: int = 0
    responsibilities: str = ""
    other_activities: list[str] = []
    goals: list[str] = []
    goals_text: str = ""
    wake_time: str = ""
    exercise: str = "none"
    meditation: str = "none"
    questions: list[Question] = []


class Paragraph(BaseModel):
    text: str
    basis_refs: list[str] = []
    # Used by the planets section: which planet the paragraph is about ("key_dates" for the dated list), and the
    # sub-heading printed above it.
    planet: str = ""
    heading: str = ""


class Section(BaseModel):
    id: str
    title: str
    paragraphs: list[Paragraph]


class Analysis(BaseModel):
    sections: list[Section]


def section_ids(person: Person) -> list[str]:
    questions = [f"question_{i + 1}" for i in range(len(person.questions))]
    return ["personality", "career", "money", "learning", "family", "health_mind", *questions,
            "plan_12m", "coming_years", "planets_now", "closing"]  # fmt: skip
