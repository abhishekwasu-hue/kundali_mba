"""The one source of dated windows in a report (change order 10, A3).

`tone_timeline` says for every stretch of time whether it is a time to move ahead ("support") or to prepare
("prepare"). The month plan, the coming years and the windows of every topic are all read from it, so no two
sections can tell one date differently. All dates are the real starts and ends of the underlying periods (dasha,
Saturn's stays, transit months), never the edge of the report's own horizon (A1); a period that runs past what a
section looks at keeps its real end and is marked "continues".

Sources: dasha lords BPHS ch. 47 and 48; transits counted from the Moon Phaladeepika ch. 26.
"""

from datetime import date, timedelta
from functools import lru_cache

from backend.findings.models import Timing, Tone
from backend.findings.scoring import connected, lord_of, planet_strength, reference_houses
from engine.ephemeris import get_ephemeris
from engine.models import Chart, DashaPeriod, EngineSettings, Transits
from engine.positions import aspected_signs
from engine.transits import compute_transits

# houses that speak for a subject (BPHS ch. 11 and 32); one definition for every section that dates the subject
TOPIC_HOUSES = {
    "career": (10, 6), "money": (2, 11), "trading": (5, 11, 2), "education": (5, 4), "marriage": (7,),
    "children": (5,), "home": (4,), "health": (1, 6), "travel": (9, 12, 3), "spiritual": (9, 12, 5),
    "timing": (1, 10),
}  # fmt: skip
SUBJECT_HOUSES = {**TOPIC_HOUSES, "personality": (1,)}
# the report's area -> the subject its windows are about
AREA_SUBJECT = {
    "personality": "personality", "career": "career", "money": "money", "learning": "education",
    "relationships": "marriage", "family": "home", "health_mind": "health",
}  # fmt: skip
# houses from the Moon in which the transit is favoured (Phaladeepika ch. 26)
SUN_GOOD, JUPITER_GOOD = (3, 6, 10, 11), (2, 5, 7, 9, 11)
LOOK_AHEAD_YEARS, COMING_YEARS, COMING_LINES = 5, 10, 8
# Without a birth time the timeline is made of months: enough of them on both sides of the five years looked at
# that a window's start or end is its own, not the first or last month computed.
MONTHS_BACK, MONTHS_AHEAD = 12 * COMING_YEARS, 12 * COMING_YEARS


def add_years(day: date, years: int) -> date:
    return day.replace(year=day.year + years, day=min(day.day, 28))


def window_horizon(today: date) -> date:
    """How far ahead a topic's windows are looked for."""
    return today.replace(year=today.year + LOOK_AHEAD_YEARS, day=1)


def period_tone(chart: Chart, lords: list[str]) -> Tone:
    """One tone per period, used by every section, so no period is called both favourable and difficult.
    Dasha lord strength and functional role: BPHS ch. 34, 47 and 48."""
    _, house, _ = reference_houses(chart)
    value = sum(planet_strength(chart, p) for p in lords) / len(lords)
    functional = lords[-1]
    ruled = [n for n in range(1, 13) if lord_of(chart, n) == functional]
    value += 0.1 if any(n in (1, 5, 9) for n in ruled) else -0.05 if any(n in (6, 8, 12) for n in ruled) else 0
    value -= 0.05 if house(functional) in (8, 12) else 0
    return "support" if value >= 0.5 else "prepare"


def _noon(day: date) -> float:
    return day.toordinal() + 1721424.5 + 6.5 / 24  # noon IST


def _signs(planet: str, days: list[date]) -> list[int]:
    """The planet's sign on each day. Only that planet is computed: a report asks this thousands of times."""
    s = EngineSettings()
    found = get_ephemeris().longitudes([_noon(d) for d in days], planet, s.ayanamsa, s.true_node)
    return [int(x // 30) for x in found]


@lru_cache(maxsize=16384)
def transit_sign(planet: str, day: date) -> int:
    return _signs(planet, [day])[0]


def house_from_moon(chart: Chart, planet: str, day: date) -> int:
    return (transit_sign(planet, day) - chart.moon_sign) % 12 + 1


def middle_of_year(start: date) -> date:
    """About six months after the start of a year of the coming-years section."""
    return start.replace(month=(start.month + 5) % 12 + 1, year=start.year + (start.month > 6))


def _month(today: date, k: int) -> tuple[date, date]:
    """The calendar month k months after the report date's."""
    y, m = divmod(today.year * 12 + today.month - 1 + k, 12)
    ny, nm = divmod(today.year * 12 + today.month + k, 12)
    return date(y, m + 1, 1), date(ny, nm + 1, 1)


def _month_good(chart: Chart, first: date) -> bool:
    mid = first + timedelta(days=24)  # past the Sun's change of sign
    return house_from_moon(chart, "sun", mid) in SUN_GOOD or house_from_moon(chart, "jupiter", mid) in JUPITER_GOOD


def _overlaps(start: date, end: date, windows) -> bool:
    return any(begin < end and finish > start for begin, finish in windows)


def year_tones(chart: Chart, today: date, saturn=()) -> list[Timing]:
    """Without a birth time: the four years after the month plan, each with its tone, from Jupiter and Saturn over
    the Moon sign."""
    out = []
    begin = _month(today, 12)[0]
    for k in range(4):
        start, end = (begin.replace(year=begin.year + k + i) for i in (0, 1))
        jupiter = house_from_moon(chart, "jupiter", middle_of_year(start))
        tone = "support" if jupiter in JUPITER_GOOD and not _overlaps(start, end, saturn) else "prepare"
        out.append(Timing(start=start, end=end, dasha=[], tone=tone))
    return out


def _split(start: date, end: date, windows) -> list[tuple[date, date, bool]]:
    """(start, end, inside one of the windows) pieces of a stretch."""
    cuts = sorted({start, end, *(d for w in windows for d in w if start < d < end)})
    return [(a, b, _overlaps(a, b, windows)) for a, b in zip(cuts, cuts[1:], strict=False)]


def tone_timeline(chart: Chart, today: date, saturn=()) -> list[Timing]:
    """Stretches of time in one tone, oldest first. With a birth time: the antardashas (their boundaries are real),
    a favourable one split where Saturn's Sade Sati or Ashtama Shani runs. Without: month by month from transits."""
    saturn = list(saturn)
    if chart.time_dependent:
        out = []
        first_bucket, yearly = _month(today, 12)[0], {}
        for k in range(-MONTHS_BACK, MONTHS_AHEAD):
            first, last = _month(today, k)
            if k < 12:
                good = _month_good(chart, first) and not _overlaps(first, last, saturn)
                tone = "support" if good else "prepare"
            else:
                n = (k - 12) // 12
                if n not in yearly:
                    start, end = (first_bucket.replace(year=first_bucket.year + n + i) for i in (0, 1))
                    good = house_from_moon(chart, "jupiter", middle_of_year(start)) in JUPITER_GOOD
                    yearly[n] = "support" if good and not _overlaps(start, end, saturn) else "prepare"
                tone = yearly[n]
            out.append(Timing(start=first, end=last, dasha=[], tone=tone))
        return out
    out = []
    low, high = add_years(today, -COMING_YEARS), add_years(today, COMING_YEARS + 1)
    for m in chart.timeline:
        for a in m.children:
            if a.end <= low or a.start >= high:
                continue
            tone = period_tone(chart, [m.lord, a.lord])
            pieces = _split(a.start, a.end, saturn) if tone == "support" else [(a.start, a.end, False)]
            out += [Timing(start=s, end=e, dasha=[m.lord, a.lord], tone="prepare" if in_saturn else tone)
                    for s, e, in_saturn in pieces]  # fmt: skip
    return out


def settled(chart: Chart, tones: list[Timing] = ()):
    """settle(md, ad, start, end, verdict): the one place where a classical reading of a dasha period meets the
    timeline above. Where the two disagree the period is "mixed", so that no table of a report (the plan, the
    antardashas, the work and trade tables, the income timeline, the phala) says "favourable" of dates that another
    calls a time to prepare, or the other way round. Outside the timeline the lords' own tone counts."""

    def settle(md: str, ad: str, start: date, end: date, verdict: str) -> str:
        seen = {t.tone for t in tones if t.start < end and t.end > start} or {period_tone(chart, [md, ad])}
        return "mixed" if {"favourable": "prepare", "care": "support"}.get(verdict) in seen else verdict

    return settle


def plan_tones(chart: Chart, transits: Transits, today: date) -> list[Timing]:
    """The report's timeline with Saturn's stays in it."""
    stays = [s for e in transits.saturn_episodes for s in e.stays]
    return tone_timeline(chart, today, sorted({(s.start, s.end) for s in [*stays, *transits.saturn_periods]}))


def settled_at(chart: Chart, today: date):
    """`settled` for a report that prints no plan of its own (detailed, complete), so that it agrees with the one
    that does. Without a birth time the plan is made of transit months, not of dasha periods: only the lords count."""
    return settled(chart, () if chart.time_dependent else plan_tones(chart, compute_transits(chart, today), today))


def segment_at(tones: list[Timing], day: date) -> Timing | None:
    return next((t for t in tones if t.start <= day < t.end), None)


def _merge(segments: list[Timing]) -> list[Timing]:
    """Neighbours that touch and share a tone are one stretch."""
    out: list[Timing] = []
    for t in segments:
        if out and out[-1].tone == t.tone and t.start <= out[-1].end:
            out[-1] = out[-1].model_copy(update={"end": max(out[-1].end, t.end)})
        else:
            out.append(t)
    return out


def subject_windows(chart: Chart, tones: list[Timing], today: date, subject: str) -> list[Timing]:
    """The windows of one subject: the stretches of the timeline in which the running antardasha lord touches its
    houses (without a birth time: the months in which Jupiter's transit does), still running or ahead. Every
    section that dates the subject calls this, so the same label always has the same dates."""
    houses = list(SUBJECT_HOUSES[subject])
    if chart.time_dependent:
        wanted = {(chart.moon_sign + n - 1) % 12 for n in houses}

        def touches(t: Timing) -> bool:
            sign = transit_sign("jupiter", t.start.replace(day=25))
            return bool(wanted & {sign, *aspected_signs("jupiter", sign)})

    else:

        def touches(t: Timing) -> bool:
            return connected(chart, t.dasha[-1], houses)

    horizon = window_horizon(today)
    return [t for t in _merge([t for t in tones if touches(t)]) if t.end > today and t.start < horizon]


def shown_windows(windows: list[Timing], tone: str, today: date, limit: int = 4) -> list[Timing]:
    """The windows of one tone that a report prints: those with at least a month still ahead."""
    return [t for t in windows if t.tone == tone and (t.end - max(t.start, today)).days >= 30][:limit]


def coming_phases(tones: list[Timing], today: date, after: date) -> list[Timing]:
    """The stretches that follow the month plan (`after` is its end), up to ten years ahead."""
    horizon = add_years(today, COMING_YEARS)
    found = [t for t in _merge_periods(tones) if (t.end - max(t.start, after)).days >= 30 and t.start < horizon]
    return found[:COMING_LINES]


def _merge_periods(tones: list[Timing]) -> list[Timing]:
    """One entry per antardasha and tone."""
    out: list[Timing] = []
    for t in tones:
        if out and (out[-1].tone, out[-1].dasha) == (t.tone, t.dasha) and t.start <= out[-1].end:
            out[-1] = out[-1].model_copy(update={"end": t.end})
        else:
            out.append(t)
    return out


def _running(chart: Chart, day: date) -> list[str]:
    return [p.lord for p in chart.running_dasha(day)]


def monthly_plan(chart: Chart, today: date, tones: list[Timing]) -> list[Timing]:
    """Twelve months, the first from the report date (A4). A month carries the state on its first day and, in
    `changes`, every later change of dasha or tone inside it with the date of the change."""
    out = []
    pratyantar = [] if chart.time_dependent else [
        p.start for m in chart.timeline for a in m.children for p in a.children
    ]
    for k in range(12):
        first, last = _month(today, k)
        first = max(first, today)

        def state(day: date) -> tuple[list[str], Tone]:
            segment = segment_at(tones, day)
            lords = [] if chart.time_dependent else _running(chart, day)
            return lords, segment.tone if segment else period_tone(chart, lords)

        lords, tone = state(first)
        month = Timing(start=first, end=last, dasha=lords, tone=tone)
        if not chart.time_dependent:
            starts = {*pratyantar, *(t.start for t in tones)}
            days = sorted(d for d in starts if first < d < last)
            for i, day in enumerate(days):
                new_lords, new_tone = state(day)
                month.changes.append(
                    Timing(start=day, end=days[i + 1] if i + 1 < len(days) else last, dasha=new_lords, tone=new_tone)
                )
        out.append(month)
    return out


def antardashas_between(chart: Chart, start: date, end: date) -> list[tuple[DashaPeriod, DashaPeriod]]:
    return [(m, a) for m in chart.timeline for a in m.children if a.end > start and a.start < end]


# -- windows of a question type (docs/narrator/QUESTION_MAP.md 0.2) ----------------------------------------------
JUPITER_HOUSES, SATURN_HOUSES = (2, 5, 7, 9, 11), (3, 6, 11)
MIN_WINDOW_DAYS, BEST_WINDOWS, CARE_WINDOWS = 45, 3, 2


@lru_cache(maxsize=4096)
def sign_changes(planet: str, start: date, end: date) -> tuple[date, ...]:
    """The days in (start, end) on which the planet is first found in another sign."""
    grid = [start + timedelta(days=k) for k in range(0, (end - start).days, 10)] + [end]
    signs = _signs(planet, grid)
    out, sign = [], signs[0]
    for day, ahead, ahead_sign in zip(grid, grid[1:], signs[1:], strict=False):
        if ahead_sign != sign:
            low, high = day, ahead
            while (high - low).days > 1:
                mid = low + timedelta(days=(high - low).days // 2)
                low, high = (mid, high) if transit_sign(planet, mid) == sign else (low, mid)
            ahead, sign = high, transit_sign(planet, high)
            if ahead < end:
                out.append(ahead)
    return tuple(out)


def _favoured(chart: Chart, planet: str, good: tuple[int, ...], day: date, targets: set[int]) -> bool:
    sign = transit_sign(planet, day)
    seen = {sign, *aspected_signs(planet, sign)}
    return bool(targets & seen) or (sign - chart.moon_sign) % 12 + 1 in good


def type_windows(
    chart: Chart, tones: list[Timing], today: date, core: set[str], care_lords: set[str], targets: set[int],
    saturn=(),
) -> tuple[list[Timing], list[Timing], date | None]:
    """(favourable windows, care windows, next review) of one question type. A favourable window also has to be a
    "support" stretch of the report's one tone timeline, and a care window a "prepare" one, so that no section
    says of a month what another denies (A3)."""
    horizon = window_horizon(today)

    def pieces(start: date, end: date) -> list[tuple[date, date, str]]:
        cuts = {start, end, *sign_changes("jupiter", start, end), *sign_changes("saturn", start, end)}
        cuts |= {d for t in tones for d in (t.start, t.end) if start < d < end}
        ordered = sorted(cuts)
        out = []
        for a, b in zip(ordered, ordered[1:], strict=False):
            segment = segment_at(tones, a)
            out.append((a, b, segment.tone if segment else "prepare"))
        return out

    def scores(a: date, b: date) -> tuple[bool, bool]:
        day = a + (b - a) // 2
        return (_favoured(chart, "jupiter", JUPITER_HOUSES, day, targets),
                _favoured(chart, "saturn", SATURN_HOUSES, day, targets))  # fmt: skip

    def join(rows: list[tuple[Timing, int]], piece: Timing, score: int) -> None:
        if rows and rows[-1][0].end == piece.start:  # touching pieces are one window, over one or more periods
            last = rows[-1][0]
            dasha = last.dasha if last.dasha[-2:] == piece.dasha else last.dasha + piece.dasha
            rows[-1] = (last.model_copy(update={"end": piece.end, "dasha": dasha}), max(rows[-1][1], score))
        else:
            rows.append((piece, score))

    def live(rows: list[tuple[Timing, int]]) -> list[tuple[Timing, int]]:
        return [(t, s) for t, s in rows if (t.end - t.start).days >= MIN_WINDOW_DAYS
                and (t.end - max(t.start, today)).days >= 30 and t.start < horizon]  # fmt: skip

    good: list[tuple[Timing, int]] = []
    care: list[tuple[Timing, int]] = []
    review = None
    end_of_search = add_years(today, LOOK_AHEAD_YEARS)
    if chart.time_dependent:  # transit months alone
        for t in tones:  # months behind and past the search are joined too: a window keeps its real start and end
            j, _ = scores(t.start, t.end)
            if j and t.tone == "support":
                join(good, t, 1)
    else:
        behind, beyond = add_years(today, -COMING_YEARS), add_years(today, COMING_YEARS)
        for m, a in antardashas_between(chart, behind, beyond):
            d = 2 * (a.lord in core) + (m.lord in core)
            care_lord = a.lord in care_lords
            if d >= 2 and review is None and today < a.start < end_of_search:
                review = a.start
            if d < 2 and not care_lord and not saturn:
                continue
            for start, end, tone in pieces(a.start, a.end):
                j, s = scores(start, end)
                piece = Timing(start=start, end=end, dasha=[m.lord, a.lord],
                               tone="support" if tone == "support" else "prepare")  # fmt: skip
                if tone == "support" and d >= 2 and d + j + s >= 3:
                    join(good, piece, d + j + s if end > today else 0)  # only what is ahead ranks a window
                elif tone == "prepare" and (care_lord or (_overlaps(start, end, saturn) and not j)):
                    join(care, piece, 1)
    best = sorted(live(good), key=lambda row: (-row[1], row[0].start))[:BEST_WINDOWS]
    slow = live(care)[:CARE_WINDOWS]
    return (sorted((t for t, _ in best), key=lambda t: t.start), [t for t, _ in slow], review)
