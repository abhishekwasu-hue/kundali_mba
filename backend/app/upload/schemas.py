"""Request bodies of module upload."""

from typing import Annotated, Literal

from pydantic import BaseModel, Field

from backend.app.schemas import BirthData
from backend.narrator.schema import Lang

Sign = Annotated[int, Field(ge=0, le=11)]  # 0 = Aries


class Planets(BaseModel):
    sun: Sign
    moon: Sign
    mars: Sign
    mercury: Sign
    jupiter: Sign
    venus: Sign
    saturn: Sign
    rahu: Sign
    ketu: Sign


class Positions(BaseModel):
    lagna: Sign
    planets: Planets


class ReadingIn(BaseModel):
    upload_id: str | None = Field(None, max_length=32)
    name: str = Field(min_length=1, max_length=100)
    positions: Positions
    lang: Lang
    consent_age: bool
    consent_storage: bool


class CompareIn(BaseModel):
    birth: BirthData
    positions: Positions


Theme = Literal["light", "dark"]
