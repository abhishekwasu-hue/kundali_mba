"""S2.4: which events become which message of one month: merge, cap and order by importance. Pure functions."""

from dataclasses import dataclass, field
from datetime import date, timedelta

from backend.updates.contract import Event, config
from backend.updates.events import send_dates


@dataclass
class Slot:
    """One message to be: its day, its events (most important first) and whether the month's digest is in it."""

    send_on: date
    events: list[Event] = field(default_factory=list)
    digest: bool = False
    dues: list[tuple[str, date]] = field(default_factory=list)  # (event key, the lead day it was due), for dedup

    @property
    def kind(self) -> str:
        if any(e.kind == "birthday" for e in self.events):
            return "birthday"
        return "monthly_digest" if self.digest else self.events[0].kind

    @property
    def rank(self) -> tuple:
        """The birthday first, then the digest, then by importance."""
        return (self.kind == "birthday", self.digest, max((e.importance for e in self.events), default=0.0))


def month_end(day: date) -> date:
    return (day.replace(day=1) + timedelta(days=32)).replace(day=1) - timedelta(days=1)


def plan_month(events: list[Event], since: date, cap: int) -> list[Slot]:
    """The messages from `since` to the end of its month. Send days closer than merge_within_days to the first day of a
    message join it; at most `cap` messages (the digest included) are kept, the most important ones. No message is
    planned in the last days of a month (it goes early), so that the next month's digest keeps its distance."""
    cfg = config()["messages"]
    last, merge = month_end(since), timedelta(days=cfg["merge_within_days"])
    items: list[tuple[date, float, str, Event | None]] = []
    digest_on = since.replace(day=cfg["digest_day"])
    if since <= digest_on:
        items.append((digest_on, -1e9, "", None))
    items += [(d, -e.importance, e.key, e) for e in events for d in send_dates(e) if since <= d <= last]
    cutoff = max(since, last - merge + timedelta(days=1))
    slots: list[Slot] = []
    for due, _, _, event in sorted(items, key=lambda i: i[:3]):
        day = min(due, cutoff)
        if not slots or day >= slots[-1].send_on + merge:
            slots.append(Slot(day))
        slot = slots[-1]
        if event is None:
            slot.digest = True
            continue
        slot.dues.append((event.key, due))
        if all(e.key != event.key for e in slot.events):
            slot.events.append(event)
    for slot in slots:
        slot.events.sort(key=lambda e: (e.kind != "birthday", -e.importance, e.date, e.key))
    kept = sorted(slots, key=lambda s: s.rank, reverse=True)[: max(cap, 0)]
    return sorted(kept, key=lambda s: s.send_on)
