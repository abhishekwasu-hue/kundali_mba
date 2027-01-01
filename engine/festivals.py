"""Festival and vrat calendar for a civil year and a place.

Each festival is a lunar month, a tithi and the moment of the day at which that tithi has to be running. If it is
running at that moment on two days, the first is taken (the second for Ekadashi and Bhau Beej); if on neither, the
sunrise-to-sunrise day on which the tithi begins (for moonrise and night rules, the day that has it at sunrise,
which is the second). Pradosh and Vinayaki use a whole period of the day and take the day on which the tithi covers
more of it.
`month` in the rules is always the amanta month; the setting only changes the name that is reported.
`basis` strings name the source only; they are not for user-facing reports.
"""

from datetime import date as Date
from datetime import datetime, time, timedelta
from typing import Literal, NamedTuple

from pydantic import BaseModel

from engine.daily import TITHIS, _zone
from engine.ephemeris import get_ephemeris
from engine.lunar import MONTH_BASIS, MONTHS, MonthSystem, Tithi, month_name, tithi_span
from engine.models import EngineSettings

Tradition = Literal["mr", "hi"]
Moment = Literal[
    "sunrise", "purvahna", "madhyahna", "aparahna", "pradosh", "nishita", "moonrise", "madhyahna_kaal", "pradosh_kaal",
    "purvahna_kaal",
]
NIGHT = ("pradosh", "nishita", "moonrise", "pradosh_kaal")
# Periods as fractions of the day (sunrise to sunset) or of the night (sunset to sunrise).
# the third fifth of the day; the forenoon, sunrise to midday
DAY_PERIODS = {"madhyahna_kaal": (0.4, 0.6), "purvahna_kaal": (0.0, 0.5)}
NIGHT_PERIODS = {"pradosh_kaal": (0.0, 0.2)}  # the first fifth of the night

STANDARD = "Widely published standard method (drik almanac practice)"
CHINTAMANI = "Muhurta Chintamani tradition, widely published observance rule"

SINDHU = "Dharmasindhu, second pariccheda"


class Rule(NamedTuple):
    id: str
    month: str  # amanta month, "" = every month
    tithi: int  # 1..30
    moment: Moment
    basis: str = STANDARD
    traditions: tuple[str, ...] = ("mr", "hi")
    later: bool = False  # running at the moment on two days: take the second
    min_after: int = 0  # fifteenths of the day the tithi must last past sunrise, else the day before


# Yearly festivals. They are kept in the true (nija) month, never in an adhik one.
FESTIVALS = [
    Rule("gudi_padwa", "chaitra", 1, "sunrise"),
    Rule("ram_navami", "chaitra", 9, "madhyahna"),  # birth at midday
    Rule("hanuman_jayanti", "chaitra", 15, "sunrise"),
    Rule("akshaya_tritiya", "vaishakha", 3, "purvahna", CHINTAMANI),
    Rule("buddha_purnima", "vaishakha", 15, "sunrise"),
    Rule("vat_savitri", "vaishakha", 30, "madhyahna", traditions=("hi",)),  # purnimanta Jyeshtha amavasya
    Rule("vat_purnima", "jyeshtha", 15, "madhyahna", traditions=("mr",)),
    Rule("ashadhi_ekadashi", "ashadha", 11, "sunrise", later=True),
    Rule("guru_purnima", "ashadha", 15, "sunrise"),
    Rule("nag_panchami", "shravana", 5, "sunrise"),
    # Bhadra fills the first half of the Purnima. If less than three muhurtas of it are left after sunrise, the
    # thread is tied the evening before, once Bhadra is over.
    Rule("raksha_bandhan", "shravana", 15, "sunrise", min_after=3),
    Rule("janmashtami", "shravana", 23, "nishita"),  # birth at midnight (smarta practice)
    Rule("hartalika", "bhadrapada", 3, "sunrise"),
    Rule("ganesh_chaturthi", "bhadrapada", 4, "madhyahna_kaal"),
    Rule("ghatasthapana", "ashwina", 1, "sunrise"),
    Rule("durga_ashtami", "ashwina", 8, "sunrise"),
    Rule("dussehra", "ashwina", 10, "aparahna"),
    Rule("kojagiri_purnima", "ashwina", 15, "nishita"),
    Rule("karwa_chauth", "ashwina", 19, "moonrise", traditions=("hi",)),
    Rule("dhanteras", "ashwina", 28, "pradosh"),
    Rule("naraka_chaturdashi", "ashwina", 29, "sunrise"),
    Rule("lakshmi_puja", "ashwina", 30, "pradosh"),
    Rule("bali_pratipada", "kartika", 1, "sunrise"),
    Rule("bhau_beej", "kartika", 2, "aparahna", later=True),
    Rule("prabodhini_ekadashi", "kartika", 11, "sunrise", later=True),
    Rule("tulsi_vivah", "kartika", 12, "sunrise", SINDHU),
    Rule("tripuri_purnima", "kartika", 15, "pradosh"),
    Rule("datta_jayanti", "margashirsha", 15, "pradosh"),
    Rule("vasant_panchami", "magha", 5, "purvahna_kaal"),
    Rule("maha_shivratri", "magha", 29, "nishita"),
    Rule("holika_dahan", "phalguna", 15, "pradosh", CHINTAMANI),
]
# Monthly observances, adhik months included.
VRATS = [
    Rule("ekadashi", "", 11, "sunrise", later=True),
    Rule("ekadashi", "", 26, "sunrise", later=True),
    Rule("sankashti_chaturthi", "", 19, "moonrise"),
    Rule("vinayaki_chaturthi", "", 4, "madhyahna_kaal"),
    Rule("pradosh", "", 13, "pradosh_kaal"),
    Rule("pradosh", "", 28, "pradosh_kaal"),
    Rule("purnima", "", 15, "sunrise"),
    Rule("amavasya", "", 30, "sunrise"),
]


class Festival(BaseModel):
    id: str
    date: Date
    kind: Literal["festival", "vrat", "solar"]
    month: str = ""  # name in the chosen month system
    adhik: bool = False
    tithi: str = ""
    rule: str  # the moment of the day the tithi was tested at
    basis: str
    flags: list[str] = []  # "angarki" (Sankashti on a Tuesday), "tithi_missed_moment", "kshaya_month"


class FestivalCalendar(BaseModel):
    year: int
    tradition: Tradition
    month_system: MonthSystem
    month_basis: str = MONTH_BASIS
    festivals: list[Festival]


class _Days:
    """Sun and Moon events of one place, computed once per day."""

    def __init__(self, lat: float, lon: float, offset: float | None) -> None:
        self.lat, self.lon, self.offset = lat, lon, offset
        self.eph = get_ephemeris()
        self._sun: dict[Date, tuple[float, float, float]] = {}

    def midnight(self, day: Date) -> float:
        tz = _zone(day, self.lat, self.lon, self.offset)[1]
        return datetime.combine(day, time(), tzinfo=tz).timestamp() / 86400 + 2440587.5

    def sun(self, day: Date) -> tuple[float, float, float]:
        if day not in self._sun:
            rise = self.eph.next_sun_event(self.midnight(day), self.lat, self.lon, "rise")
            sset = None if rise is None else self.eph.next_sun_event(rise, self.lat, self.lon, "set")
            following = None if sset is None else self.eph.next_sun_event(sset, self.lat, self.lon, "rise")
            if following is None:
                raise ValueError("no sunrise or sunset at this place on this date")
            self._sun[day] = (rise, sset, following)
        return self._sun[day]

    def overlap(self, day: Date, name: Moment, tithi: Tithi) -> float:
        """Days of the named period that the tithi covers."""
        rise, sset, following = self.sun(day)
        if name in DAY_PERIODS:
            (a, b), start, length = DAY_PERIODS[name], rise, sset - rise
        else:
            (a, b), start, length = NIGHT_PERIODS[name], sset, following - sset
        return max(0.0, min(tithi.end, start + b * length) - max(tithi.start, start + a * length))

    def moment(self, day: Date, name: Moment) -> float:
        rise, sset, following = self.sun(day)
        if name == "moonrise":
            moon = self.eph.next_moon_event(self.midnight(day) + 0.5, self.lat, self.lon, "rise", days=1.0)
            return sset if moon is None else moon
        return {
            "sunrise": rise,
            "purvahna": rise + (sset - rise) * 0.4,  # late in the forenoon
            "madhyahna": rise + (sset - rise) / 2,
            "aparahna": rise + (sset - rise) * 0.7,  # middle of the fourth fifth of the day
            "pradosh": sset + (following - sset) * 0.05,  # early in the first fifth of the night
            "nishita": sset + (following - sset) / 2,
        }[name]


def _next_evening(days: _Days, day: Date, tithi: Tithi, following: Tithi) -> bool:
    """Dharmasindhu on Lakshmi Puja: the day after, when the Amavasya also reaches that evening, or when it fills more
    than three quarters of that daytime and the Pratipada is the longer of the two."""
    rise, sset, _ = days.sun(day + timedelta(days=1))
    longer = following.end - following.start > tithi.end - tithi.start
    return tithi.end > sset or (tithi.end > rise + 0.75 * (sset - rise) and longer)


def _observed(days: _Days, tithi: Tithi, moment: Moment, later: bool = False) -> tuple[Date, bool]:
    """(date, whether the tithi was running at the moment on that date)."""
    start = datetime(2000, 1, 1) + timedelta(days=tithi.start - 2451544.5)
    first = start.date() - timedelta(days=2)
    around = [first + timedelta(days=k) for k in range(5)]
    if moment in DAY_PERIODS or moment in NIGHT_PERIODS:
        covered = [days.overlap(day, moment, tithi) for day in around]
        if max(covered) > 0:
            return around[covered.index(max(covered))], True
    else:
        hits = [day for day in around if tithi.start <= days.moment(day, moment) < tithi.end]
        if hits:
            return hits[-1 if later else 0], True
    if moment in NIGHT:  # then the day that has the tithi at sunrise
        for day in around:
            if tithi.start <= days.sun(day)[0] < tithi.end:
                return day, False
    for day in around:
        rise, _, following = days.sun(day)
        if rise <= tithi.start < following:
            return day, False
    return start.date(), False


def festival_calendar(
    year: int,
    lat: float,
    lon: float,
    tradition: Tradition = "mr",
    month_system: MonthSystem | None = None,
    utc_offset_minutes: float | None = None,
    settings: EngineSettings | None = None,
) -> FestivalCalendar:
    """Marathi tradition reckons months amanta, Hindi purnimanta, unless `month_system` says otherwise."""
    settings = settings or EngineSettings()
    system: MonthSystem = month_system or ("amanta" if tradition == "mr" else "purnimanta")
    days = _Days(lat, lon, utc_offset_minutes)
    first, last = Date(year, 1, 1), Date(year, 12, 31)
    tithis = tithi_span(days.midnight(first) - 3, days.midnight(last) + 3, settings.ayanamsa)
    after = dict(zip(tithis, tithis[1:], strict=False))
    yearly = [r for r in FESTIVALS if tradition in r.traditions]
    out: list[Festival] = []

    def add(rule: Rule, tithi: Tithi, kind: str) -> None:
        month = MONTHS.index(rule.month) if rule.month else tithi.month
        day, hit = _observed(days, tithi, rule.moment, rule.later)
        if hit and rule.min_after:
            rise, sset, _ = days.sun(day)
            if tithi.end - rise < (sset - rise) * rule.min_after / 15:
                day -= timedelta(days=1)
        if rule.id == "lakshmi_puja" and tradition == "mr" and hit and _next_evening(days, day, tithi, after[tithi]):
            day += timedelta(days=1)
        flags = [] if hit else ["tithi_missed_moment"]
        if rule.id == "sankashti_chaturthi" and day.weekday() == 1:
            flags.append("angarki")
        if tithi.also is not None:
            flags.append("kshaya_month")
        out.append(
            Festival(
                id=rule.id,
                date=day,
                kind=kind,
                month=month_name(month, tithi.adhik, tithi.number, system),
                adhik=tithi.adhik,
                tithi=TITHIS[tithi.number - 1],
                rule=rule.moment,
                basis=rule.basis,
                flags=flags,
            )
        )
        if rule.id == "holika_dahan":
            out.append(out[-1].model_copy(update={"id": "dhulivandan", "date": day + timedelta(days=1)}))

    for tithi in tithis:
        for rule in VRATS:
            if rule.tithi == tithi.number:
                add(rule, tithi, "vrat")
        for rule in yearly:
            in_month = MONTHS.index(rule.month) in (tithi.month, tithi.also)
            if rule.tithi == tithi.number and in_month and not tithi.adhik:
                add(rule, tithi, "festival")

    # Makar Sankranti: the Sun enters sidereal Capricorn; after sunset the observance moves to the next day.
    grid = [days.midnight(Date(year, 1, 10)) + i / 24 for i in range(24 * 10)]
    suns = days.eph.longitudes(grid, "sun", settings.ayanamsa)
    ingress = next((j for j, x in zip(grid, suns, strict=True) if x >= 270), None)
    if ingress is not None:
        day = Date(year, 1, 10)
        while days.midnight(day + timedelta(days=1)) <= ingress:
            day += timedelta(days=1)
        if ingress > days.sun(day)[1]:
            day += timedelta(days=1)
        out.append(Festival(id="makar_sankranti", date=day, kind="solar", rule="solar_ingress", basis=STANDARD))

    return FestivalCalendar(
        year=year,
        tradition=tradition,
        month_system=system,
        festivals=sorted((f for f in out if first <= f.date <= last), key=lambda f: (f.date, f.id)),
    )
