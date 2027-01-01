"""Muhurta finder: ranked daytime windows for an undertaking over a range of dates.

A window passes every hard rule of its kind; the score then adds up the favouring and disfavouring reasons. Only reason
ids leave this module. `basis` strings name the source only; they are not for user-facing reports.

The lunar months of marriage and house entry come from config/muhurta.yaml.

The building kinds (BUILDING_KINDS) take their stars, months, tithis and weekdays from content/vastu/muhurta.yaml.
"""

from datetime import UTC, datetime, timedelta
from datetime import date as Date
from functools import lru_cache
from pathlib import Path
from typing import Literal, NamedTuple, get_args

import yaml
from pydantic import BaseModel

from engine.constants import NAKSHATRAS
from engine.daily import TITHIS, DayPanchang, day_panchang
from engine.ephemeris import get_ephemeris
from engine.lunar import MONTHS, tithi_span
from engine.matching import MoonPosition
from engine.models import EngineSettings
from engine.positions import is_combust

Kind = Literal["marriage", "griha_pravesh", "vehicle", "business_start", "naming", "travel", "property"]
BuildingKind = Literal["bhoomi_puja", "door_fixing", "griha_pravesh_renovation"]
BUILDING_KINDS: tuple[str, ...] = get_args(BuildingKind)
BUILDING_DATA = Path(__file__).resolve().parents[1] / "content/vastu/muhurta.yaml"
MONTHS_DATA = Path(__file__).resolve().parents[1] / "config/muhurta.yaml"

CHINTAMANI = "Muhurta Chintamani tradition, widely published list"
STANDARD = "Widely published standard method"
MAX_DAYS = 400
MINIMUM = timedelta(minutes=30)


def _set(text: str) -> frozenset[str]:
    return frozenset(text.split())


class KindRule(NamedTuple):
    nakshatras: frozenset[str]
    good_weekdays: frozenset[str]
    bad_weekdays: frozenset[str]
    seasonal: bool = False  # also needs Guru and Shukra visible, no adhik month, no Kharmas, no Chaturmas
    months: frozenset[str] | None = None  # only these lunar months
    tithis: frozenset[int] | None = None  # only these tithis (1-30)
    avoid_sun_signs: frozenset[int] = frozenset()  # 0 = Aries
    open_months: frozenset[str] = frozenset()  # months that Chaturmas does not close
    combustion_allowed: bool = False  # Guru or Shukra may be combust


_FIXED = "rohini uttara_phalguni uttara_ashadha uttara_bhadrapada"
RULES: dict[str, KindRule] = {
    "marriage": KindRule(
        _set(f"{_FIXED} mrigashira magha hasta swati anuradha mula revati"),
        _set("monday wednesday thursday friday"),
        _set("tuesday saturday"),
        seasonal=True,
    ),
    "griha_pravesh": KindRule(
        _set(f"{_FIXED} mrigashira chitra anuradha revati"),
        _set("monday wednesday thursday friday"),
        _set("tuesday sunday"),
        seasonal=True,
    ),
    "vehicle": KindRule(
        _set(
            "ashwini rohini mrigashira punarvasu pushya hasta chitra swati anuradha shravana dhanishta "
            "shatabhisha revati"
        ),
        _set("monday wednesday thursday friday"),
        _set("tuesday"),
    ),
    "business_start": KindRule(
        _set(f"{_FIXED} ashwini mrigashira pushya hasta chitra anuradha revati"),
        _set("wednesday thursday friday"),
        _set("tuesday"),
    ),
    "naming": KindRule(
        _set(
            f"{_FIXED} ashwini mrigashira punarvasu pushya hasta chitra swati anuradha shravana dhanishta "
            "shatabhisha revati"
        ),
        _set("monday wednesday thursday friday"),
        _set("tuesday saturday"),
    ),
    "travel": KindRule(
        _set("ashwini mrigashira punarvasu pushya hasta anuradha shravana dhanishta revati"),
        _set("monday wednesday thursday friday"),
        _set(""),
    ),
    "property": KindRule(
        _set(
            "mrigashira punarvasu ashlesha magha purva_phalguni vishakha anuradha mula purva_ashadha "
            "purva_bhadrapada revati"
        ),
        _set("thursday friday"),
        _set("tuesday"),
    ),
}

SIGNS = (
    "aries", "taurus", "gemini", "cancer", "leo", "virgo",
    "libra", "scorpio", "sagittarius", "capricorn", "aquarius", "pisces",
)  # fmt: skip


@lru_cache
def _season_months() -> dict[str, frozenset[str]]:
    data = yaml.safe_load(MONTHS_DATA.read_text(encoding="utf-8"))["months"]
    if unknown := {m for names in data.values() for m in names} - set(MONTHS):
        raise ValueError(f"{MONTHS_DATA}: unknown months {sorted(unknown)}")
    return {kind: frozenset(names) for kind, names in data.items()}


def _with_months(kind: str) -> KindRule:
    months = _season_months().get(kind)
    return RULES[kind]._replace(months=months) if months else RULES[kind]


@lru_cache
def _building() -> dict[str, KindRule]:
    kinds = yaml.safe_load(BUILDING_DATA.read_text(encoding="utf-8"))["kinds"]
    start = kinds["bhoomi_puja"]
    first = KindRule(
        frozenset(start["nakshatras"]),
        frozenset(start["good_weekdays"]),
        frozenset(start["bad_weekdays"]),
        months=frozenset(start["months"]),
        # the shukla half is tithi 1-15
        tithis=frozenset(t if start["paksha"] == "shukla" else t + 15 for t in start["tithis"]),
        avoid_sun_signs=frozenset(SIGNS.index(s) for s in start["avoid_sun_signs"]),
    )
    if kinds["door_fixing"]["same_as"] != "bhoomi_puja" or kinds["griha_pravesh_renovation"]["same_as"] != (
        "griha_pravesh"
    ):
        raise ValueError(f"{BUILDING_DATA}: unexpected same_as")
    entry = _with_months("griha_pravesh")
    extra = frozenset(kinds["griha_pravesh_renovation"]["extra_months"])
    renovation = entry._replace(
        nakshatras=entry.nakshatras | frozenset(kinds["griha_pravesh_renovation"]["extra_nakshatras"]),
        open_months=extra,
        months=entry.months | extra if entry.months else None,
        combustion_allowed=kinds["griha_pravesh_renovation"]["combustion_allowed"],
    )
    return {"bhoomi_puja": first, "door_fixing": first, "griha_pravesh_renovation": renovation}


def kind_rule(kind: str) -> KindRule:
    if kind in RULES:
        return _with_months(kind)
    if kind in BUILDING_KINDS:
        return _building()[kind]
    raise ValueError(f"unknown muhurta kind {kind!r}")


# Rikta tithis (4, 9, 14 of either half) and amavasya are left out for every kind.
BAD_TITHIS = frozenset({4, 9, 14, 19, 24, 29, 30})
GOOD_TITHIS = frozenset({2, 3, 5, 7, 10, 11, 13, 17, 18, 20, 22, 25, 26, 28})
BAD_YOGAS = _set("vishkambha atiganda shula ganda vyaghata vajra vyatipata parigha vaidhriti")
BAD_TARA = {3: "vipat", 5: "pratyak", 7: "naidhana"}
GOOD_CHANDRA = {1, 3, 6, 7, 10, 11}

BASIS = {
    "nakshatra": f"{CHINTAMANI} of nakshatras for the undertaking",
    "weekday": f"{CHINTAMANI} of weekdays",
    "tithi": f"{CHINTAMANI}: rikta tithis and amavasya are avoided",
    "yoga": f"{CHINTAMANI}: inauspicious yogas",
    "karana": "Muhurta Chintamani: Vishti (Bhadra) is avoided",
    "rahu_kalam": STANDARD,
    "yamaganda": STANDARD,
    "gulika": STANDARD,
    "abhijit": "Muhurta Chintamani: Abhijit muhurta",
    "choghadiya": STANDARD,
    "guru_shukra_asta": "Muhurta Chintamani: no marriage or house entry while Jupiter or Venus is combust",
    "adhik_maas": f"{STANDARD}: no marriage or house entry in an adhik month",
    "kharmas": f"{STANDARD}: the Sun in Sagittarius or Pisces",
    "chaturmas": f"{STANDARD}: Ashadha Shukla 11 to Kartika Shukla 11",
    "tara_bala": "BPHS tradition and Muhurta Chintamani: count from the birth nakshatra in nines",
    "chandra_bala": "Muhurta Chintamani: the Moon's sign counted from the birth Moon sign",
    "month": "Samarangana Sutradhara 26.1-7: months for beginning a building",
    "paksha_tithi": "Samarangana Sutradhara 26.1-7: tithis of the bright half for beginning a building",
    "sun_sign": "Traditional guideline: the Sun's sign for beginning a building",
}


class Reason(BaseModel):
    id: str
    points: int
    basis: str


class Window(BaseModel):
    date: Date
    start: datetime
    end: datetime
    score: int
    tithi: str
    nakshatra: str
    reasons: list[Reason]


class MuhurtaResult(BaseModel):
    kind: Kind | BuildingKind
    start: Date
    end: Date
    windows: list[Window]  # best first
    rejected_days: dict[str, int]  # reason id -> days ruled out entirely by it


def _reason(id_: str, points: int, key: str | None = None) -> Reason:
    return Reason(id=id_, points=points, basis=BASIS[key or id_])


def day_blocks(kind: Kind | BuildingKind, p: DayPanchang, settings: EngineSettings, months: list) -> list[str]:
    """Reasons that rule out the whole day."""
    rule = kind_rule(kind)
    out = ["weekday"] if p.vara in rule.bad_weekdays else []
    if not (rule.seasonal or rule.months or rule.avoid_sun_signs):
        return out
    eph = get_ephemeris()
    jd = p.sunrise.timestamp() / 86400 + 2440587.5
    sun = eph.position(jd, "sun", settings.ayanamsa).longitude
    dusk = p.sunset.timestamp() / 86400 + 2440587.5
    # the sign at sunrise and at sunset: a day on which the Sun enters a barred sign is barred
    signs = {int(sun // 30), int(eph.position(dusk, "sun", settings.ayanamsa).longitude // 30)}
    tithi = next(t for t in months if t.start <= jd < t.end)
    month = MONTHS[tithi.month]
    if rule.seasonal:
        for planet in () if rule.combustion_allowed else ("jupiter", "venus"):
            body = eph.position(jd, planet, settings.ayanamsa)
            if is_combust(planet, body.longitude, sun, body.speed < 0):
                out.append("guru_shukra_asta")
                break
        if signs & {8, 11}:
            out.append("kharmas")
    if signs & set(rule.avoid_sun_signs):
        out.append("sun_sign")
    # a kshaya month carries two names: either will do
    names = {month} if tithi.also is None else {month, MONTHS[tithi.also]}
    if rule.months and not names & rule.months:
        out.append("month")
    if tithi.adhik:
        out.append("adhik_maas")
    if rule.seasonal and month not in rule.open_months and (
        (month == "ashadha" and tithi.number >= 11)
        or month in ("shravana", "bhadrapada", "ashwina")
        or (month == "kartika" and tithi.number < 11)
    ):
        out.append("chaturmas")
    return out


def _running(limbs, moment: datetime):
    return next(limb for limb in limbs if moment < limb.ends)


def judge(
    kind: Kind | BuildingKind, p: DayPanchang, moment: datetime, birth: list[MoonPosition], ayanamsa: str = "lahiri"
) -> tuple[list[str], list[Reason]]:
    """(hard rules broken, scored reasons) at one moment of the daytime."""
    rule = kind_rule(kind)
    tithi = _running(p.tithi, moment).number
    star = _running(p.nakshatra, moment).number - 1
    blocks = []
    if NAKSHATRAS[star] not in rule.nakshatras:
        blocks.append("nakshatra")
    if tithi in BAD_TITHIS or (rule.tithis is not None and tithi not in rule.tithis):
        blocks.append("tithi")
    if _running(p.yoga, moment).id in BAD_YOGAS:
        blocks.append("yoga")
    if _running(p.karana, moment).id == "vishti":
        blocks.append("karana")
    blocks += [x.id for x in (p.rahu_kalam, p.yamaganda, p.gulika) if x.start <= moment < x.end]

    reasons = [_reason("good_nakshatra", 10, "nakshatra")]
    if p.vara in rule.good_weekdays:
        reasons.append(_reason("good_weekday", 10, "weekday"))
    if tithi in GOOD_TITHIS:
        reasons.append(_reason("good_tithi", 10, "paksha_tithi" if rule.tithis else "tithi"))
    if p.abhijit.usable and p.abhijit.start <= moment < p.abhijit.end:
        reasons.append(_reason("abhijit", 10))
    quality = next(c.quality for c in p.choghadiya if c.start <= moment < c.end)
    if quality != "neutral":
        reasons.append(_reason(f"{quality}_choghadiya", 10 if quality == "good" else -10, "choghadiya"))
    jd = moment.timestamp() / 86400 + 2440587.5
    moon_sign = int(get_ephemeris().longitudes([jd], "moon", ayanamsa)[0] // 30) if birth else 0
    for i, person in enumerate(birth):
        suffix = "" if len(birth) == 1 else f"_{i + 1}"
        tara = (star - person.nakshatra) % 27 % 9 + 1
        if tara in BAD_TARA:
            reasons.append(_reason(f"tara_{BAD_TARA[tara]}{suffix}", -15, "tara_bala"))
        else:
            reasons.append(_reason(f"tara_bala{suffix}", 5, "tara_bala"))
        place = (moon_sign - person.sign) % 12 + 1
        if place in GOOD_CHANDRA:
            reasons.append(_reason(f"chandra_bala{suffix}", 10, "chandra_bala"))
        elif place == 8:
            reasons.append(_reason(f"chandra_ashtama{suffix}", -15, "chandra_bala"))
    return blocks, reasons


def _edges(p: DayPanchang) -> list[datetime]:
    """Every moment of the daytime at which something changes, in UTC so that a clock change cannot bend the order."""
    moments = [limb.ends for group in (p.tithi, p.nakshatra, p.yoga, p.karana) for limb in group]
    for x in [p.rahu_kalam, p.yamaganda, p.gulika, p.abhijit, *p.choghadiya[:8]]:
        moments += [x.start, x.end]
    first, last = p.sunrise.astimezone(UTC), p.sunset.astimezone(UTC)
    inside = {m.astimezone(UTC).replace(microsecond=0) for m in moments}
    return sorted({first, last} | {m for m in inside if first < m < last})


def day_windows(
    kind: Kind | BuildingKind, p: DayPanchang, birth: list[MoonPosition], ayanamsa: str = "lahiri"
) -> tuple[list[Window], set[str]]:
    """Passing stretches of one day (equal neighbours joined) and the hard rules met on the way."""
    tz = p.sunrise.tzinfo
    out: list[Window] = []
    met: set[str] = set()
    for a, b in zip(edges := _edges(p), edges[1:], strict=False):
        middle = (a + (b - a) / 2).astimezone(tz)
        blocks, reasons = judge(kind, p, middle, birth, ayanamsa)
        if blocks:
            met.update(blocks)
            continue
        score = 50 + sum(r.points for r in reasons)
        last = out[-1] if out else None
        adjoins = last is not None and last.end.astimezone(UTC) == a
        same = adjoins and [r.id for r in last.reasons] == [r.id for r in reasons]
        # Noon, where one Choghadiya hands over to the next, is the middle of Abhijit: left apart, its two halves are
        # each shorter than the shortest window. They are one window, told with the weaker half's reasons.
        abhijit = adjoins and all(any(r.id == "abhijit" for r in rs) for rs in (last.reasons, reasons))
        if same or (abhijit and score >= last.score):
            last.end = b.astimezone(tz)
            continue
        first = a
        if abhijit:
            first = out.pop().start
        out.append(
            Window(
                date=p.date,
                start=first.astimezone(tz),
                end=b.astimezone(tz),
                score=score,
                tithi=TITHIS[_running(p.tithi, middle).number - 1],
                nakshatra=_running(p.nakshatra, middle).id,
                reasons=reasons,
            )
        )
    return [w for w in out if w.end.astimezone(UTC) - w.start.astimezone(UTC) >= MINIMUM], met


def find_muhurta(
    kind: Kind | BuildingKind,
    start: Date,
    end: Date,
    lat: float,
    lon: float,
    birth_moons: list[MoonPosition] | None = None,
    utc_offset_minutes: float | None = None,
    settings: EngineSettings | None = None,
    limit: int = 20,
) -> MuhurtaResult:
    """Daytime windows only. `birth_moons` adds Tara bala and Chandra bala for each person."""
    kind_rule(kind)  # raises on an unknown kind
    if not 0 <= (end - start).days < MAX_DAYS:
        raise ValueError(f"the range must run forward and cover at most {MAX_DAYS} days")
    settings = settings or EngineSettings()
    midnight = datetime(start.year, start.month, start.day, tzinfo=UTC).timestamp() / 86400 + 2440587.5
    months = tithi_span(midnight - 2, midnight + (end - start).days + 3, settings.ayanamsa)
    windows: list[Window] = []
    rejected: dict[str, int] = {}
    for offset in range((end - start).days + 1):
        p = day_panchang(start + timedelta(days=offset), lat, lon, utc_offset_minutes, settings)
        blocks = day_blocks(kind, p, settings, months)
        found: list[Window] = []
        if not blocks:
            found, met = day_windows(kind, p, birth_moons or [], settings.ayanamsa)
            if not found:
                blocks = sorted(met - {"rahu_kalam", "yamaganda", "gulika"}) or sorted(met)
        for block in blocks:
            rejected[block] = rejected.get(block, 0) + 1
        windows += found
    windows.sort(key=lambda w: (-w.score, w.start))
    return MuhurtaResult(kind=kind, start=start, end=end, windows=windows[:limit], rejected_days=rejected)
