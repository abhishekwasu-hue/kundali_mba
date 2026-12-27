"""B5: Mangal dosha and Kalsarpa statements. Facts only; the wording belongs to the narrator."""

from typing import Literal

from pydantic import BaseModel

from engine.constants import SEVEN
from engine.manglik import ManglikReference, manglik_from_signs
from engine.models import Chart
from engine.partb.day import positions_over, stable, unknown_time
from engine.partb.settings import PartBSettings, load_settings

Status = Literal["not_present", "present", "present_cancelled"]
_STATUS = {"absent": "not_present", "present": "present", "cancelled": "present_cancelled"}


class MangalStatement(BaseModel):
    status: Status | None  # None: depends on the birth time, which is not known
    references: list[ManglikReference]
    references_checked: list[str]
    sources: dict[str, str]  # cancellation id -> source, for those that apply


class KalsarpaStatement(BaseModel):
    status: Literal["not_present", "full", "partial"] | None
    direction: Literal["rahu_to_ketu", "ketu_to_rahu"] | None = None
    outside: list[str] = []  # the planets on the other side, for a partial one
    basis: str
    later_tradition: bool = True  # not found in BPHS or the other early texts


def mangal_dosha(chart: Chart, settings: PartBSettings | None = None) -> MangalStatement:
    cfg = (settings or load_settings()).manglik
    lagna = None if unknown_time(chart) else chart.lagna.sign
    results = []
    for positions in positions_over(chart):
        signs = {p: int(positions[p].longitude // 30) for p in ("mars", "moon", "venus", "jupiter")}
        results.append(manglik_from_signs(signs, lagna, cfg.houses, cfg.references, tuple(cfg.cancellations)))
    status = stable([r.status for r in results])
    references = [ref for ref in results[0].references if all(ref in r.references for r in results)]
    used = [c for ref in references for c in ref.cancelled_by]
    return MangalStatement(
        status=_STATUS[status] if status else None,
        references=references,
        references_checked=[r for r in cfg.references if r != "lagna" or lagna is not None],
        sources={c: cfg.cancellations[c] for c in used},
    )


def kalsarpa_from_longitudes(longitudes: dict[str, float], settings: PartBSettings | None = None) -> KalsarpaStatement:
    """`longitudes` needs the seven planets and rahu."""
    cfg = (settings or load_settings()).kalsarpa
    rahu = longitudes["rahu"]
    sides: dict[str, list[str]] = {}  # direction -> planets outside it
    for direction, start in (("rahu_to_ketu", rahu), ("ketu_to_rahu", rahu + 180)):
        if direction == "ketu_to_rahu" and not cfg.both_directions:
            continue
        if cfg.basis == "degree":
            sides[direction] = [p for p in SEVEN if (longitudes[p] - start) % 360 > 180]
        else:
            first = int(start % 360 // 30)
            sides[direction] = [p for p in SEVEN if (int(longitudes[p] // 30) - first) % 12 > 6]
    direction, outside = min(sides.items(), key=lambda kv: len(kv[1]))
    if not outside:
        return KalsarpaStatement(status="full", direction=direction, basis=cfg.basis)
    if len(outside) <= cfg.partial_max_outside:
        return KalsarpaStatement(status="partial", direction=direction, outside=outside, basis=cfg.basis)
    return KalsarpaStatement(status="not_present", basis=cfg.basis)


def kalsarpa(chart: Chart, settings: PartBSettings | None = None) -> KalsarpaStatement:
    settings = settings or load_settings()
    results = [
        kalsarpa_from_longitudes({k: v.longitude for k, v in p.items()}, settings) for p in positions_over(chart)
    ]
    same = stable([(r.status, r.direction, r.outside) for r in results])
    return results[0] if same else KalsarpaStatement(status=None, basis=settings.kalsarpa.basis)


# the weakening factor ids this module can emit, for the guidance coverage check (tools/list_factor_ids.py)
FACTOR_IDS = ("c.mangal.present", "c.mangal.present_cancelled", "c.kalsarpa.full", "c.kalsarpa.partial")
