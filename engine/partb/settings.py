"""Settings of the Part B computations, read from config/report_b.yaml."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel

PATH = Path(__file__).parents[2] / "config" / "report_b.yaml"


class PanchangSettings(BaseModel):
    paya_method: Literal["moon_house", "off"] = "moon_house"


class DashaTableSettings(BaseModel):
    years: int = 120


class ManglikSettings(BaseModel):
    houses: tuple[int, ...]
    references: tuple[Literal["lagna", "moon", "venus"], ...]
    cancellations: dict[str, str]


class KalsarpaSettings(BaseModel):
    basis: Literal["degree", "sign"]
    partial_max_outside: int
    both_directions: bool


class YogaSettings(BaseModel):
    adhi_min_benefics: int
    dasha_age_from: int
    dasha_age_to: int
    shadbala_strong_ratio: float
    points: dict[str, float]
    strong_from: float
    weak_below: float


class SensitivitySettings(BaseModel):
    minutes: float
    approximate_minutes: float
    dasha_shift_days: int
    near_sun_event_minutes: float
    lagna_edge_degrees: float


class PartBSettings(BaseModel):
    panchang: PanchangSettings
    dasha_table: DashaTableSettings
    manglik: ManglikSettings
    kalsarpa: KalsarpaSettings
    yogas: YogaSettings
    sensitivity: SensitivitySettings


@lru_cache(maxsize=1)
def load_settings() -> PartBSettings:
    return PartBSettings(**yaml.safe_load(PATH.read_text(encoding="utf-8")))
