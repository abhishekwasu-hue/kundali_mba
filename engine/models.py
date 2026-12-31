"""Typed inputs and outputs of the engine."""

from datetime import date, datetime, time, timedelta
from typing import Literal

from pydantic import BaseModel, Field

Ayanamsa = Literal["lahiri", "kp", "raman", "true_chitra"]
TimeAccuracy = Literal["exact", "approximate_15min", "unknown"]


class EngineSettings(BaseModel):
    ayanamsa: Ayanamsa = "lahiri"
    true_node: bool = False
    # False: geometric ('true') positions, the convention of the reference oracle. True: with light time and aberration.
    apparent_positions: bool = False
    dasha_year_days: float = Field(365.25, ge=354, le=366)


class BirthInput(BaseModel):
    birth_date: date
    birth_time: time = time(12, 0)
    place_name: str = ""
    latitude: float = Field(ge=-66.5, le=66.5)
    longitude: float = Field(ge=-180, le=180)
    country: str = ""  # ISO code of the chosen place, when known
    utc_offset_minutes: float | None = Field(None, ge=-840, le=900)
    time_standard: str | None = None
    time_accuracy: TimeAccuracy = "exact"


class TimeStandard(BaseModel):
    id: str
    utc_offset_minutes: float


class ResolvedTime(BaseModel):
    zone: str
    standard: str
    utc_offset_minutes: float
    utc: datetime
    jd_ut: float
    ambiguous: bool = False
    options: list[TimeStandard] = []
    notes: list[str] = []


class Point(BaseModel):
    longitude: float
    sign: int  # 0 = Aries
    degree: float
    nakshatra: int  # 0 = Ashwini
    pada: int


class Planet(Point):
    id: str
    speed: float
    retrograde: bool
    combust: bool
    house: int
    lord_of: list[int]
    dignity: str
    baladi: str


class Lagna(Point):
    near_border: bool
    border_sign: int | None = None


class House(BaseModel):
    number: int
    sign: int
    lord: str
    occupants: list[str]
    aspected_by: list[str]


class Chalit(BaseModel):
    midpoints: list[float]
    starts: list[float]
    houses: dict[str, int]
    shifted: list[str]


class DashaPeriod(BaseModel):
    lord: str
    start: date
    end: date
    children: list["DashaPeriod"] = []


class Shadbala(BaseModel):
    sthana: float
    dig: float
    kala: float
    cheshta: float
    naisargika: float
    drik: float
    total: float  # virupas
    rupas: float
    required: float
    ratio: float
    parts: dict[str, float]


class Yoga(BaseModel):
    id: str
    name_key: str
    status: Literal["present", "absent", "cancelled"]
    source: str
    planets: list[str] = []
    houses: list[int] = []
    detail: str = ""


class Jaimini(BaseModel):
    karakas: dict[str, str]
    karakamsa: int
    arudha_lagna: int
    arudhas: dict[int, int]


class Panchang(BaseModel):
    tithi: int  # 1..30
    paksha: Literal["shukla", "krishna"]
    vara: str
    nakshatra: int
    nakshatra_pada: int
    yoga: int  # 1..27
    karana: str
    sunrise: datetime | None
    sunset: datetime | None
    moon_sign: int


class SignPeriod(BaseModel):
    sign: int
    start: date
    end: date


class NatalHit(BaseModel):
    """A natal point the transiting planet is joined with or aspects."""

    point: str  # "lagna" or a planet id
    kind: Literal["conjunct", "aspect"]
    orb: float | None = None  # degrees apart, conjunctions only


class DegreeHit(BaseModel):
    """A fast planet within 5 degrees of a natal point, or of an exact full aspect on it, in the coming days."""

    planet: str
    point: str
    place: int  # 1 = conjunction, else the aspect counted in signs (7, or 4 / 8 for Mars)
    days: int  # days from the report date to the first day it happens (0 = today)


class SignStay(BaseModel):
    planet: str
    sign: int
    start: date
    end: date


class TransitEvent(BaseModel):
    planet: str
    kind: Literal["ingress", "retrograde", "direct", "crossing"]
    date: date
    sign: int
    degree: float
    point: str = ""  # crossings: the natal point passed over


class TransitPlanet(BaseModel):
    id: str
    sign: int
    degree: float
    retrograde: bool
    house_from_lagna: int
    house_from_moon: int
    bav_bindus: int | None
    nakshatra: int = 0
    pada: int = 1
    hits: list[NatalHit] = []


class SaturnStatus(BaseModel):
    kind: Literal["sade_sati", "ashtama_shani"]
    phase: int
    start: date
    end: date
    current: bool


class SaturnEpisode(BaseModel):
    """One whole Sade Sati or Ashtama Shani: its stays, retrograde returns and the breaks between them included."""

    kind: Literal["sade_sati", "ashtama_shani"]
    start: date
    end: date
    stays: list[SaturnStatus]


class DoubleTransit(BaseModel):
    house: int
    start: date
    end: date


class Transits(BaseModel):
    as_of: date
    planets: list[TransitPlanet]
    saturn_periods: list[SaturnStatus]
    saturn_signs: list[SignPeriod]
    jupiter_signs: list[SignPeriod]
    double_transits: list[DoubleTransit]
    stays: list[SignStay] = []  # every planet but the Moon, 12 months back to 18 months ahead
    events: list[TransitEvent] = []  # the next 18 months, in date order
    degree_hits: list[DegreeHit] = []  # Sun, Mars, Mercury and Venus over the next 60 days
    saturn_episodes: list[SaturnEpisode] = []  # those not yet over, past stays included


class Chart(BaseModel):
    birth: BirthInput
    settings: EngineSettings
    time: ResolvedTime
    ayanamsa_degrees: float
    time_dependent: bool  # True when the birth time is unknown: lagna / house results are provisional
    analysis_reference: Literal["lagna", "moon"]
    # values that change within the doubt about the birth time (approximate or unknown)
    time_sensitive: list[str] = []
    lagna: Lagna
    planets: dict[str, Planet]
    houses: list[House]
    chalit: Chalit
    vargas: dict[str, dict[str, int]]
    dashas: list[DashaPeriod]
    shadbala: dict[str, Shadbala]
    bav: dict[str, list[int]]  # by sign
    sav: list[int]  # by house from lagna
    sav_by_sign: list[int]
    yogas: list[Yoga]
    jaimini: Jaimini
    panchang: Panchang

    @property
    def moon_sign(self) -> int:
        return self.planets["moon"].sign

    def house_of_sign(self, sign: int, reference: str | None = None) -> int:
        base = self.moon_sign if (reference or self.analysis_reference) == "moon" else self.lagna.sign
        return (sign - base) % 12 + 1

    @property
    def timeline(self) -> list[DashaPeriod]:
        """The Mahadashas followed by the next cycle: Vimshottari repeats after 120 years (BPHS ch. 46),
        which matters for very old birth dates."""
        cycle = timedelta(days=round(120 * self.settings.dasha_year_days))

        def later(p: DashaPeriod) -> DashaPeriod:
            return DashaPeriod(
                lord=p.lord, start=p.start + cycle, end=p.end + cycle, children=[later(c) for c in p.children]
            )

        if "_timeline" not in self.__dict__:
            self.__dict__["_timeline"] = self.dashas + [later(p) for p in self.dashas]
        return self.__dict__["_timeline"]

    def running_dasha(self, day: date) -> list[DashaPeriod]:
        """Mahadasha, Antardasha and Pratyantar running on a day."""
        out: list[DashaPeriod] = []
        level = self.timeline
        while level:
            found = next((p for p in level if p.start <= day < p.end), None)
            if not found:
                break
            out.append(found)
            level = found.children
        return out
