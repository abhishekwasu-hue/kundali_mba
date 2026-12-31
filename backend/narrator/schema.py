"""The narrator's output contract."""

from typing import Literal

from pydantic import BaseModel, Field

from engine.complete.inputs import CompleteInputs

Lang = Literal["mr", "hi", "en"]
Category = Literal["career", "money", "education", "family", "marriage", "health_lifestyle", "business", "other"]


Topic = Literal[
    "career", "money", "trading", "education", "marriage", "children", "home", "health", "travel", "spiritual", "timing"
]


class Question(BaseModel):
    category: Category
    text: str
    topic: Topic | None = None  # chosen by the user when the words of the question do not settle it


class Person(BaseModel):
    """What the report is written for. What of it may be sent to the model is decided in llm.outgoing."""

    first_name: str
    gender: str | None = None
    activity: str = "other"
    job_title: str = ""
    hours_per_day: int = 0
    days_per_week: int = 0
    experience_years: int = 0  # years already spent in this work, as the form's user says (change order 13, C3.5)
    responsibilities: str = ""
    other_activities: list[str] = []
    goals: list[str] = []
    goals_text: str = ""
    wake_time: str = ""
    exercise: str = "none"
    meditation: str = "none"
    questions: list[Question] = []
    track: dict | None = None  # Karma.track_input(): change order 15, K3
    # what the person told of their family and work: it only decides what suits them (engine/audience.py). Never dumped,
    # so never sent or stored with a report
    life: CompleteInputs | None = Field(None, exclude=True)
    # only to be taken out of the free text before it is sent; never dumped, so never sent
    private_name: str = Field("", exclude=True)
    private_places: tuple[str, ...] = Field((), exclude=True)


# the paragraphs of an answer that read the person's own work and goal (change order 11, S9)
SITUATION = "plan"


class Paragraph(BaseModel):
    text: str
    basis_refs: list[str] = []
    # Used by the planets section: which planet the paragraph is about ("key_dates" for the dated list), and the
    # sub-heading printed above it.
    planet: str = ""
    heading: str = ""
    # "basis": the line of chart facts at the end of a section, not a reading sentence; "plan": S9, see above
    kind: str = ""
    # (sentence, condition ids, rule ids) behind each reading sentence (change order 11, S10): for the checks and
    # the review exports, never stored or sent
    links: list[tuple[str, list[str], list[str]]] = Field(default_factory=list, exclude=True)
    # change order 15: the factor cards printed directly beneath this paragraph (backend/karma/contract.py), and the
    # tempering and experience notes after them
    cards: list[dict] = []
    notes: list[str] = []


class Table(BaseModel):
    """A table of a section (change order 12: the planets that are not in focus, the key dates)."""

    id: str
    caption: str = ""
    head: list[str]
    rows: list[list[str]]
    marked: list[int] = []
    planets: list[str] = []  # the planet each row is about, where it is about one
    note: str = ""  # change order 15: the tempering conditions, printed under a table with a relabelled care reading


class Section(BaseModel):
    id: str
    title: str
    paragraphs: list[Paragraph]
    tables: list[Table] = []
    # A question's section: the topic it was answered for, and the two offered when the words did not settle it.
    topic: str = ""
    choices: list[str] = []
    qtype: str = ""  # the question type of docs/narrator/QUESTION_MAP.md whose factors answered it


class Analysis(BaseModel):
    sections: list[Section]


def section_ids(person: Person) -> list[str]:
    questions = [f"question_{i + 1}" for i in range(len(person.questions))]
    return ["personality", "career", "money", "learning", "family", "partnership",
            "health_mind", *questions,
            "plan_12m", "coming_years", "planets_now", "closing"]  # fmt: skip
