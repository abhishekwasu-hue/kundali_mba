"""Module B, the profile's own pages: annual chart, alerts, dashas, divisional charts, chalit and KP."""

from datetime import date, datetime
from typing import Literal

from fastapi import APIRouter, HTTPException, Query

from backend.app import alerts, free_narrator
from backend.app.db import Profile, now
from backend.app.deps import DB, Me
from backend.app.flags import feature
from backend.app.free import chart_of, engine_call, heavy, owned, public_data, today_ist
from backend.app.part1 import _chart_data
from backend.app.schemas import BirthData
from backend.app.security import decrypt
from backend.app.service import birth_input
from backend.narrator.schema import Lang
from engine import compute_chart
from engine.constants import PLANETS
from engine.dashas_other import char_dasha, running, yogini_dasha
from engine.models import EngineSettings
from engine.vargas import VARGAS
from engine.varshaphal import varshaphal

router = APIRouter(prefix="/api/v1/profiles/{profile_id}", tags=["B"])


def _birth(db: DB, profile_id: str, me) -> dict:
    birth = decrypt(owned(db, Profile, profile_id, me).data_enc)["birth"]
    heavy(me.id)
    return birth


def _running_year(chart):
    """The annual chart whose solar return is the latest one: a calendar year's return may still be ahead."""
    today = today_ist()
    current = (now() - datetime(2000, 1, 1, 12)).total_seconds() / 86400 + 2451545.0
    born = chart.birth.birth_date.year
    result = engine_call(varshaphal, chart, max(today.year, born))
    if result.start_jd > current and result.year > born:
        return engine_call(varshaphal, chart, result.year - 1)
    if result.end_jd <= current:  # births early in January: the next return falls in December
        return engine_call(varshaphal, chart, result.year + 1)
    return result


@router.get("/varshaphal", dependencies=[feature("varshaphal")])
def annual(profile_id: str, db: DB, me: Me, year: int | None = Query(None, ge=1850, le=2148), lang: Lang = "en"):
    chart = chart_of(_birth(db, profile_id, me))
    if chart.time_dependent:  # the solar return chart and its dated periods need the birth time
        raise HTTPException(422, "birthTimeNeeded")
    if year is None:
        result = _running_year(chart)
    else:
        if year < chart.birth.birth_date.year:
            raise HTTPException(422, "dateRange")
        result = engine_call(varshaphal, chart, year)
    data = public_data(result.model_dump(mode="json", exclude={"chart"}))
    annual_chart = result.chart
    data["chart"] = _chart_data(annual_chart, annual_chart.lagna.sign,
                                {p: annual_chart.planets[p].sign for p in PLANETS})  # fmt: skip
    return {"varshaphal": data, "text": free_narrator.text("varshaphal", lang, result)}


@router.get("/alerts", dependencies=[feature("alerts")])
def upcoming_alerts(profile_id: str, db: DB, me: Me, lang: Lang = "en"):
    chart = chart_of(_birth(db, profile_id, me))
    events = engine_call(alerts.upcoming, chart, today_ist(), alerts.SHOW_DAYS)
    return {"events": events, "text": free_narrator.text("alerts", lang, events)}


def _tree(periods, depth: int) -> list[dict]:
    return [
        {"lord": p.lord, "start": p.start.isoformat(), "end": p.end.isoformat(),
         **({"children": _tree(p.children, depth - 1)} if depth > 1 and p.children else {})}
        for p in periods
    ]  # fmt: skip


@router.get("/dasha", dependencies=[feature("dasha_explorer")])
def dasha(
    profile_id: str, db: DB, me: Me, system: Literal["vimshottari", "yogini", "char"] = "vimshottari",
    level: int = Query(2, ge=1, le=3), at: date | None = None,
):  # fmt: skip
    chart = chart_of(_birth(db, profile_id, me))
    day = at or today_ist()
    if chart.time_dependent:  # every dasha system starts from the Moon's degree or the lagna at birth
        raise HTTPException(422, "birthTimeNeeded")
    if system == "vimshottari":
        periods, current = chart.timeline, chart.running_dasha(day)
    else:
        periods = yogini_dasha(chart) if system == "yogini" else char_dasha(chart)
        current = running(periods, day)
    return {
        "system": system, "at": day.isoformat(), "time_unknown": False,
        "periods": _tree(periods, level),
        "running": [{"lord": p.lord, "start": p.start.isoformat(), "end": p.end.isoformat()} for p in current[:level]],
    }  # fmt: skip


@router.get("/vargas/{division}", dependencies=[feature("vargas")])
def varga(profile_id: str, division: int, db: DB, me: Me):
    if division not in VARGAS:
        raise HTTPException(404, "not found")
    chart = chart_of(_birth(db, profile_id, me))
    if chart.time_dependent and division != 1:  # a divisional placement changes with the hour of birth
        raise HTTPException(422, "birthTimeNeeded")
    signs = chart.vargas[f"D{division}"]
    # no birth time: no noon lagna is given out
    lagna = None if chart.time_dependent else signs["lagna"]
    return {"division": division, "time_unknown": chart.time_dependent,
            **_chart_data(chart, lagna, signs)}  # fmt: skip


@router.get("/chalit", dependencies=[feature("vargas")])
def chalit(profile_id: str, db: DB, me: Me):
    chart = chart_of(_birth(db, profile_id, me))
    if chart.time_dependent:
        raise HTTPException(422, "birthTimeNeeded")
    return {"lagna_sign": chart.lagna.sign, **chart.chalit.model_dump(mode="json")}


@router.get("/kp", dependencies=[feature("kp")])
def kp(profile_id: str, db: DB, me: Me):
    """Positions under the KP ayanamsa. Sub-lords and Placidus cusps are not in the engine yet."""
    birth = _birth(db, profile_id, me)
    chart = engine_call(lambda: compute_chart(birth_input(BirthData(**birth)), EngineSettings(ayanamsa="kp")))
    return {
        "time_unknown": chart.time_dependent,
        "lagna_sign": None if chart.time_dependent else chart.lagna.sign,
        "planets": [{"id": p.id, "sign": p.sign, "degree": round(p.degree, 2), "nakshatra": p.nakshatra,
                     "pada": p.pada} for p in chart.planets.values()],
    }  # fmt: skip
