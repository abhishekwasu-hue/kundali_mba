"""Writes tests/fixtures/shraddha_key.yaml, the answer key of the shraddha tithi dates (PROMPT 17 B1.5).

Independent of `engine/`: it uses only Skyfield and the DE440 file, its own search for tithi boundaries, its own
sunrise and sunset, and a linear Lahiri ayanamsa to name the month (good to a few thousandths of a degree here).
It is not a printed almanac: the owner is asked to compare a sample with one (docs/review/reminder_samples.md).

    python tests/fixtures/shraddha_key.py
"""

from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml
from skyfield import almanac
from skyfield.api import load, load_file, wgs84
from skyfield.framelib import ecliptic_frame

HERE = Path(__file__).parent
EPH = load_file(str(HERE.parents[1] / "engine" / "ephe" / "de440s.bsp"))
TS = load.timescale()
MONTHS = ["chaitra", "vaishakha", "jyeshtha", "ashadha", "shravana", "bhadrapada",
          "ashwina", "kartika", "margashirsha", "pausha", "magha", "phalguna"]  # fmt: skip
CITIES = {
    "pune": (18.5204, 73.8567, "Asia/Kolkata"), "delhi": (28.6139, 77.2090, "Asia/Kolkata"),
    "kolkata": (22.5726, 88.3639, "Asia/Kolkata"), "new_york": (40.7128, -74.0060, "America/New_York"),
    "london": (51.5074, -0.1278, "Europe/London"), "sydney": (-33.8688, 151.2093, "Australia/Sydney"),
}  # fmt: skip


def longitude(t, body):
    return EPH["earth"].at(t).observe(EPH[body]).apparent().frame_latlon(ecliptic_frame)[1].degrees


def number_at(t):
    return ((longitude(t, "moon") - longitude(t, "sun")) % 360 // 12).astype(int) + 1


number_at.step_days = 0.2


def tithis(first: date, last: date):
    """(number, start, end) as datetimes in UTC."""
    utc = ZoneInfo("UTC")
    t0 = TS.from_datetime(datetime(first.year, first.month, first.day, tzinfo=utc))
    t1 = TS.from_datetime(datetime(last.year, last.month, last.day, tzinfo=utc))
    times, values = almanac.find_discrete(t0, t1, number_at)
    edges = [(t, int(v)) for t, v in zip(times, values, strict=True)]
    return [(v, a.utc_datetime(), b.utc_datetime()) for (a, v), (b, _) in zip(edges, edges[1:], strict=False)]


def month_of(new_moon: datetime) -> int:
    t = TS.from_datetime(new_moon)
    ayanamsa = 23.857 + (t.J - 2000.0) * 0.013969
    return (int((float(longitude(t, "sun")) - ayanamsa) % 360 // 30) + 1) % 12


def with_months(found):
    """(number, start, end, month, adhik) for the tithis of whole lunar months."""
    moons = [(i, month_of(a)) for i, (n, a, _) in enumerate(found) if n == 1]
    out = []
    for (i, month), (j, following) in zip(moons, moons[1:], strict=False):
        out += [(*found[k], month, month == following) for k in range(i, j)]
    return out


def sun(city: str, day: date):
    lat, lon, zone = CITIES[city]
    tz = ZoneInfo(zone)
    t0 = TS.from_datetime(datetime(day.year, day.month, day.day, tzinfo=tz))
    t1 = TS.from_datetime(datetime(day.year, day.month, day.day, tzinfo=tz) + timedelta(days=2))
    observer = EPH["earth"] + wgs84.latlon(lat, lon)
    rise = almanac.find_risings(observer, EPH["sun"], t0, t1)[0][0].utc_datetime()
    sset = next(s.utc_datetime() for s in almanac.find_settings(observer, EPH["sun"], t0, t1)[0]
                if s.utc_datetime() > rise)  # fmt: skip
    following = almanac.find_risings(observer, EPH["sun"], t0, t1)[0][1].utc_datetime()
    return rise, sset, following


def observed(city: str, start: datetime, end: datetime):
    around = [start.date() + timedelta(days=k) for k in range(-2, 3)]
    covered = {}
    for day in around:
        rise, sset, _ = sun(city, day)
        a, b = rise + (sset - rise) * 0.6, rise + (sset - rise) * 0.8
        overlap = (min(end, b) - max(start, a)).total_seconds()
        if overlap > 0:
            covered[day] = overlap
    if covered:
        best = max(covered, key=covered.get)
        return best, "two_days" if len(covered) > 1 else "", min(covered.values()) if len(covered) > 1 else None
    for day in around:
        rise, _, following = sun(city, day)
        if rise <= start < following:
            return day, "no_day", None
    return start.date(), "no_day", None


def main():
    cases, kinds = [], {"": 0, "two_days": 0, "no_day": 0, "adhik": 0}
    wanted = {"": 22, "two_days": 8, "no_day": 4, "adhik": 6}
    cities = list(CITIES)
    k = 0
    for year in (2027, 2029, 2026, 2031, 2028, 2030):
        months = with_months(tithis(date(year, 1, 1), date(year + 1, 2, 20)))
        adhik = {m for *_, m, is_adhik in months if is_adhik}
        for number, start, end, month, is_adhik in months[::7]:
            if is_adhik or not date(year, 2, 1) <= start.date() < date(year + 1, 1, 1):
                continue
            k += 1
            city = cities[k % len(cities)]
            day, kind, smaller = observed(city, start, end)
            if smaller is not None and smaller < 900:  # too close to call between two implementations
                continue
            label = "adhik" if month in adhik else kind
            if kinds[label] >= wanted[label]:
                continue
            kinds[label] += 1
            cases.append({"city": city, "latitude": CITIES[city][0], "longitude": CITIES[city][1],
                          "tithi": number, "month": MONTHS[month], "after": date(year, 1, 1).isoformat(),
                          "expected": day.isoformat(), "kind": label or "plain"})  # fmt: skip
        if all(kinds[x] >= wanted[x] for x in wanted):
            break
    head = "# Written by tests/fixtures/shraddha_key.py; an independent calculation (see that file). Do not edit.\n"
    (HERE / "shraddha_key.yaml").write_text(head + yaml.safe_dump(cases, sort_keys=False, width=120), encoding="utf-8")
    print(len(cases), kinds)


if __name__ == "__main__":
    main()
