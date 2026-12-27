"""Births the text calls inauspicious, as plain facts (BPHS ch. 85-94, change order 14, D1.8). The text's remedy
rites and its statements about relatives are not carried: the report states the factor and its own action line.

Not judged, because the chart alone cannot tell: the nakshatra of a parent or sibling (ch. 89), the order of sons and
daughters (ch. 95), the manner of delivery (ch. 96), and Yamaghant, Dagdha yoga and Pata, which ch. 85 names without
defining them."""

from datetime import timedelta

import numpy as np

from engine.ephemeris import get_ephemeris
from engine.lunar import tithi_span
from engine.models import Chart
from engine.panchang import sun_times
from engine.positions import body_positions
from engine.timezones import jd_to_datetime

GHATI = 1 / 60  # of a day: 24 minutes
NAK = 360 / 27
# Geocentric limits for an eclipse somewhere on the Earth: the apparent distance of the Moon from the Sun (solar), or
# from the point opposite the Sun (lunar, umbral), in degrees, with mean parallax and radii.
SOLAR_LIMIT, LUNAR_LIMIT = 1.48, 0.96
NOT_CHECKED = ("family_nakshatra", "sibling_order", "delivery", "yamaghant", "dagdha_yoga", "pata")
_YOGAS = {17: "vyatipata", 19: "paridha", 15: "vajra"}


def _flag(name: str, present: bool, chapter: int, **detail) -> dict:
    return {"id": name, "present": bool(present), "chapter": chapter, "detail": detail}


def _boundary(value, jd: float, step: float) -> float | None:
    """The nearest moment within `step` days (signed) of `jd` at which `value` changes, to a few seconds."""
    here = value(jd)
    hi = jd + step
    if value(hi) == here:
        return None
    lo = jd
    for _ in range(20):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if value(mid) == here else (lo, mid)
    return hi


def _gandanta(value, jd: float, width: float, ends: tuple[int, ...], starts: tuple[int, ...]) -> str | None:
    """"end" if `jd` is within `width` days before a change out of a value in `ends`, "start" if within `width` after
    the change into a value in `starts`."""
    here = value(jd)
    if here in ends and _boundary(value, jd, width) is not None:
        return "end"
    if here in starts and _boundary(value, jd, -width) is not None:
        return "start"
    return None


def _eclipse(jd: float, settings) -> str | None:
    """Whether the Moon overlaps the Sun's disc (solar) or the Earth's shadow (lunar) at the birth moment."""
    p = body_positions(jd, settings)
    for kind, offset, limit, sign in (("solar", 0.0, SOLAR_LIMIT, -1), ("lunar", 180.0, LUNAR_LIMIT, 1)):
        along = (p["moon"].longitude - p["sun"].longitude - offset + 180) % 360 - 180
        if np.hypot(along, p["moon"].latitude + sign * p["sun"].latitude) <= limit:
            return kind
    return None


def birth_flags(chart: Chart) -> dict:
    """{"flags": [{id, present, chapter (BPHS), detail}], "not_checked": [ids]}. The lagna Gandanta is left out
    without a birth time; with an approximate one every result holds for the stated time only."""
    eph = get_ephemeris()
    jd, settings, birth = chart.time.jd_ut, chart.settings, chart.birth
    ayanamsa = settings.ayanamsa
    p = chart.panchang

    def moon(moment: float) -> float:
        return eph.longitudes([moment], "moon", ayanamsa)[0]

    def sun_sign(moment: float) -> int:
        return int(eph.longitudes([moment], "sun", ayanamsa)[0] // 30)

    def tithi(moment: float) -> int:
        return int(((moon(moment) - eph.longitudes([moment], "sun", ayanamsa)[0]) % 360) // 12) + 1

    def nakshatra(moment: float) -> int:
        return min(int(moon(moment) // NAK), 26)

    span = next(t for t in tithi_span(jd - 1.5, jd + 1.5, ayanamsa) if t.start <= jd < t.end)
    rise, _, following = sun_times(jd, birth.latitude, birth.longitude)
    kshaya = rise is not None and following is not None and span.start > rise and span.end < following
    part = int((jd - span.start) / (span.end - span.start) * 6) + 1
    day = timedelta(minutes=chart.time.utc_offset_minutes)
    local = (jd_to_datetime(jd) + day).date()
    ingress = None
    for step in (-1.0, 1.0):
        edge = _boundary(sun_sign, jd, step)
        if edge is not None and (jd_to_datetime(edge) + day).date() == local:
            ingress = edge
    tithi_side = _gandanta(tithi, jd, 2 * GHATI, (5, 10, 15, 20, 25, 30), (1, 6, 11, 16, 21, 26))
    nak_side = _gandanta(nakshatra, jd, 2 * GHATI, (26, 8, 17), (0, 9, 18))
    abhukta = _gandanta(nakshatra, jd, 6 * GHATI, (17,), ()) or _gandanta(nakshatra, jd, 8 * GHATI, (), (18,))

    flags = [
        _flag("amavasya", p.tithi == 30, 86),
        _flag("krishna_chaturdashi", p.tithi == 29, 87, part=part if p.tithi == 29 else None),
        _flag("bhadra", p.karana == "vishti", 88),
        _flag("tithi_kshaya", kshaya, 88),
        *[_flag(name, p.yoga == number, 88) for number, name in _YOGAS.items()],
        _flag("sankranti", ingress is not None, 90),
        _flag("eclipse", (kind := _eclipse(jd, settings)) is not None, 91, kind=kind),
        _flag("tithi_gandanta", tithi_side is not None, 92, side=tithi_side),
        _flag("nakshatra_gandanta", nak_side is not None, 92, side=nak_side),
        _flag("abhukta_mula", abhukta is not None, 93, side=abhukta),
    ]
    if not chart.time_dependent:

        def lagna(moment: float) -> int:
            return int(eph.angles(moment, birth.latitude, birth.longitude, ayanamsa)[0] // 30)

        side = _gandanta(lagna, jd, GHATI / 2, (11, 3, 7), (0, 4, 8))
        flags.append(_flag("lagna_gandanta", side is not None, 92, side=side))
    return {"flags": flags, "not_checked": list(NOT_CHECKED)}


# the weakening factor ids this module can emit, for the guidance coverage check (tools/list_factor_ids.py)
FACTOR_IDS = tuple(f"c.birth.{n}" for n in (
    "amavasya", "krishna_chaturdashi", "bhadra", "tithi_kshaya", *_YOGAS.values(), "sankranti", "eclipse",
    "tithi_gandanta", "nakshatra_gandanta", "abhukta_mula", "lagna_gandanta"))  # fmt: skip
