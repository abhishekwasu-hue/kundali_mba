"""Shared comparison of one golden file with the engine."""

from datetime import date, timedelta

from engine import BirthInput, compute_chart
from engine.constants import PLANETS, SEVEN

LONGITUDE_TOLERANCE = 0.01
DATE_TOLERANCE_DAYS = 1


def chart_for(data: dict):
    i = data["input"]
    return compute_chart(
        BirthInput(
            birth_date=i["date"],
            birth_time=i["time"],
            latitude=i["lat"],
            longitude=i["lon"],
            utc_offset_minutes=i.get("manual_offset"),
        )  # fmt: skip
    )


def _date(jd: float) -> date:
    return date.fromordinal(int(jd + 0.5 - 1721425))


def differences(data: dict) -> list[str]:
    """Everything that must match exactly or within tolerance. Shadbala is compared separately."""
    chart, expected, out = chart_for(data), data["expected"], []
    if "offset" in data["input"] and abs(chart.time.utc_offset_minutes - data["input"]["offset"]) > 0.01:
        out.append(f"utc offset {chart.time.utc_offset_minutes} != {data['input']['offset']}")
    points = {"lagna": chart.lagna, **{p: chart.planets[p] for p in PLANETS}}
    for name, value in expected.get("longitudes", {}).items():
        gap = abs((points[name].longitude - value + 180) % 360 - 180)
        if gap > LONGITUDE_TOLERANCE:
            out.append(f"longitude {name} off by {gap:.4f}")
    for name, (nakshatra, pada) in expected.get("nakshatra_pada", {}).items():
        if (points[name].nakshatra + 1, points[name].pada) != (nakshatra, pada):
            out.append(f"nakshatra {name}")
    for varga, signs in expected.get("vargas", {}).items():
        out += [f"{varga} {k}" for k, s in signs.items() if chart.vargas[varga][k] != s]
    for planet, row in expected.get("bav", {}).items():
        if chart.bav[planet] != row:
            out.append(f"bav {planet}")
    if "sav_by_sign" in expected and chart.sav_by_sign != expected["sav_by_sign"]:
        out.append("sav")
    periods = {}

    def walk(items, lords):
        for p in items:
            periods[(*lords, p.lord)] = p.start
            walk(p.children, (*lords, p.lord))

    walk(chart.dashas, ())
    for lords, jd in expected.get("vimshottari", []):
        start = periods.get(tuple(lords))
        if start is None or abs(start - _date(jd)) > timedelta(days=DATE_TOLERANCE_DAYS):
            out.append(f"dasha {'-'.join(lords)} {start} != {_date(jd)}")
    # Shadbala components on which classical practice agrees.
    for bala in ("sthana", "naisargika"):
        for p in SEVEN if bala in expected.get("shadbala", {}) else []:
            if abs(getattr(chart.shadbala[p], bala) - expected["shadbala"][bala][p]) > 0.02:
                out.append(f"shadbala {bala} {p}")
    for p in SEVEN if "dig" in expected.get("shadbala", {}) else []:
        # The oracle does not fold the arc beyond 180 degrees, so its value can exceed the maximum of 60.
        value = expected["shadbala"]["dig"][p]
        value = 120 - value if value > 60 else value
        if min(abs(chart.shadbala[p].dig - value), abs(chart.shadbala[p].dig - (120 - value))) > 0.5:
            out.append(f"shadbala dig {p}")
    return out


SHADBALA_TOLERANCE = 0.02


def shadbala_total_differences(data: dict) -> list[str]:
    """Hand-verified Shadbala totals (virupas) against the engine, within 2 percent."""
    totals = data["expected"].get("shadbala_total", {})
    if unknown := set(totals) - set(SEVEN):
        return [f"unknown planet: {', '.join(sorted(unknown))}"]
    chart = chart_for(data)
    return [
        f"shadbala total {p}: engine {chart.shadbala[p].total:.1f}, hand-verified {value} "
        f"({(chart.shadbala[p].total / value - 1) * 100:+.1f}%)"
        for p, value in totals.items()
        if abs(chart.shadbala[p].total - value) > SHADBALA_TOLERANCE * value
    ]
