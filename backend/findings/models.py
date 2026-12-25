"""Dated stretches, shared by the findings and the window rules."""

from datetime import date
from typing import Literal

from pydantic import BaseModel

Tone = Literal["support", "prepare"]


class Timing(BaseModel):
    start: date
    end: date
    dasha: list[str]
    tone: Tone
    # month plan only: what changes inside the month, each from its own date
    changes: list["Timing"] = []
