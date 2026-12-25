"""Computations behind the Part B report sections (PROMPT 10). API: docs/modules/report_part_b.md."""

from datetime import date

from pydantic import BaseModel

from engine.models import Chart
from engine.partb.dasha_table import DashaTable, dasha_table
from engine.partb.divisional import Divisional, divisional
from engine.partb.doshas import KalsarpaStatement, MangalStatement, kalsarpa, mangal_dosha
from engine.partb.panchang import BirthPanchang, birth_panchang
from engine.partb.sensitivity import Sensitivity, sensitivity
from engine.partb.settings import PartBSettings, load_settings
from engine.partb.yogas import RatedYoga, rated_yogas


class PartB(BaseModel):
    panchang: BirthPanchang
    dashas: DashaTable
    divisional: Divisional
    mangal: MangalStatement
    kalsarpa: KalsarpaStatement
    yogas: list[RatedYoga]
    sensitivity: Sensitivity


def compute_part_b(chart: Chart, as_of: date, settings: PartBSettings | None = None) -> PartB:
    settings = settings or load_settings()
    return PartB(
        panchang=birth_panchang(chart, settings),
        dashas=dasha_table(chart, as_of, settings),
        divisional=divisional(chart),
        mangal=mangal_dosha(chart, settings),
        kalsarpa=kalsarpa(chart, settings),
        yogas=rated_yogas(chart, settings),
        sensitivity=sensitivity(chart, settings),
    )


__all__ = [
    "BirthPanchang", "DashaTable", "Divisional", "KalsarpaStatement", "MangalStatement", "PartB", "PartBSettings",
    "RatedYoga", "Sensitivity", "birth_panchang", "compute_part_b", "dasha_table", "divisional", "kalsarpa",
    "load_settings", "mangal_dosha", "rated_yogas", "sensitivity",
]  # fmt: skip
