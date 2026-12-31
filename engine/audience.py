"""Whom a text is for: the one notion of age and life situation every reading shares (standard, detailed and complete
reports, free readings, update messages, the assistant). It only decides what suits a reader; it never reads the
chart. The ages of dated windows are those of config/report_complete.yaml (`ages`, `reader_ages`)."""

from dataclasses import dataclass
from datetime import date

# what a text can presume or speak of; the words that show each are in content/audience.yaml
TAGS = ("spouse", "marriage", "children", "raising", "conceiving", "work", "job", "finance", "grown",
        "intimacy", "parents")
WORKING = ("job_government", "job_private", "business", "farming", "profession")
# the matter a question or a list of windows is about -> the entry of `ages` that says when it is dated at all
MATTER_AGES = {
    "career": "profession", "career_direction": "profession", "job_change": "promotion", "business": "business_start",
    "money": "investment", "trading": "trading", "trade": "trading", "compare": "profession", "marriage": "marriage",
    "children": "children", "travel": "go_abroad", "foreign_travel": "go_abroad", "property": "property_purchase",
}  # fmt: skip


def load() -> dict:
    from engine.complete.config import load as config  # here: that package reads this module

    return config()


def years_on(born: date, day: date) -> int:
    return day.year - born.year - ((day.month, day.day) < (born.month, born.day))


def birthday(born: date, years: int) -> date:
    try:
        return born.replace(year=born.year + years)
    except ValueError:  # 29 February
        return date(born.year + years, 3, 1)


@dataclass(frozen=True)
class Audience:
    age: int
    marital: str | None = None  # CompleteInputs.marital_status; None: not told, so nothing is presumed
    activity: str = "other"
    has_children: bool = False
    youngest_child: int | None = None  # age of the youngest child whose birth year was given

    @property
    def minor(self) -> bool:
        return self.age < load()["reader_ages"]["adult"]

    @property
    def elder(self) -> bool:
        return self.age >= load()["reader_ages"]["elder"]

    @property
    def stage(self) -> str:
        if self.minor:
            return "child" if self.age < load()["reader_ages"]["teen"] else "teen"
        return "elder" if self.elder else "adult"

    @property
    def married(self) -> bool:
        return self.marital == "married" and not self.minor

    @property
    def at_work(self) -> bool:
        """Whether a job may be presumed: told so, or not told and of working age."""
        if self.minor:
            return False
        return self.activity in WORKING or (
            self.activity == "other" and self.age <= load()["ages"]["promotion"][1])  # fmt: skip

    @property
    def works(self) -> bool:
        """Whether the chapters that weigh a job, a business and trade are for this reader."""
        return not (self.minor or self.activity == "retired" or self.past_age_for("career"))

    @property
    def may_marry(self) -> bool:
        """Whether the subject of getting married is raised unasked."""
        low, high = load()["ages"]["marriage"]
        return not self.minor and self.marital in (None, "single") and self.age <= high

    @property
    def raising(self) -> bool:
        """Young children at home: told so, by their years of birth or by the reader's own age."""
        if not self.has_children or self.minor:
            return False
        ages = load()["reader_ages"]
        if self.youngest_child is None:
            return self.age < ages["children_grown"]
        return self.youngest_child < ages["adult"]

    @property
    def unfit(self) -> frozenset[str]:
        """The tags a text for this reader may not carry."""
        if self.minor:
            return frozenset(TAGS) - {"parents"}
        out = {"intimacy"} if self.elder else set()
        if not self.married:
            out |= {"spouse"}
        if not (self.may_marry or self.married):
            out |= {"marriage"}
        if not self.has_children:
            out |= {"children"}
        if not self.raising:
            out |= {"raising"}
        low, high = load()["ages"]["children"]
        if not (self.married and not self.has_children and low <= self.age <= high):
            out |= {"conceiving"}
        if not self.at_work:
            out |= {"job"}
        if self.elder:  # living parents are not presumed
            out |= {"parents"}
        return frozenset(out)

    def too_young_for(self, matter: str) -> bool:
        """A matter of adult life asked about for a child: it gets a kind answer, no reading and no date."""
        name = MATTER_AGES.get(matter)
        return bool(self.minor and name and load()["ages"][name][0] >= load()["reader_ages"]["adult"])

    def earns_by(self, stream: str, trades: bool = False) -> bool:
        """Whether a way of earning (config `streams`) or a kind of asset is weighed for this reader. Trading is not put
        before someone whose working years are over unless they told us that they trade."""
        if self.works:
            return not (stream == "profession" and self.activity == "homemaker")  # no post in which to make progress
        if stream in ("profession", "business_capital"):
            return False
        if stream in ("trading", "market_as_trade") and not trades:
            return False
        return stream == "teaching_writing" or stream not in load()["ages"] or self.age <= load()["ages"][stream][1]

    def dated(self, purpose: str) -> bool:
        """Whether windows of a purpose of config/report_complete.yaml are worked out for this reader at all."""
        if self.minor:
            return load()["ages"][purpose][0] < load()["reader_ages"]["adult"]
        return self.at_work if purpose == "promotion" else True

    def past_age_for(self, matter: str) -> bool:
        name = MATTER_AGES.get(matter)
        return bool(name and self.age > load()["ages"][name][1])


def reader_of(born: date, as_of: date, inputs=None, activity: str = "other") -> Audience:
    """`inputs`: engine.complete CompleteInputs, or None when the person told nothing."""
    age = years_on(born, as_of)
    if inputs is None:
        return Audience(age=age, activity=activity)
    years = inputs.children_birth_years
    if activity == "other" and inputs.employer_type:
        activity = "business" if inputs.employer_type == "business" else "job_private"
    return Audience(age=age, marital=inputs.marital_status, activity=activity, has_children=inputs.has_children,
                    youngest_child=as_of.year - max(years) if years else None)  # fmt: skip


def cut_to_life(start: date, end: date, born: date, matter: str | None = None) -> tuple[date, date] | None:
    """[start, end) cut to the person's life and to the ages at which the matter is dated; None: nothing is left."""
    start = max(start, born)
    if name := MATTER_AGES.get(matter or ""):
        low, high = load()["ages"][name]
        start, end = max(start, birthday(born, low)), min(end, birthday(born, high + 1))
    return (start, end) if start < end else None


def edges(born: date) -> list[date]:
    """The birthdays at which a window can be cut."""
    return [birthday(born, years) for low, high in load()["ages"].values() for years in (low, high + 1)]
