"""Write tests/golden/transits_swiss.json: today's positions, sign ingresses and stations from the Swiss Ephemeris
(AGPL), found by this script's own scan. Run only in the oracle virtualenv:
SE_EPHE_PATH=<folder with *.se1> python tests/golden/generate_transits_swiss.py"""

import json
import os
from pathlib import Path

import swisseph as swe

HERE = Path(__file__).parent
BODIES = {
    "sun": swe.SUN, "moon": swe.MOON, "mars": swe.MARS, "mercury": swe.MERCURY, "jupiter": swe.JUPITER,
    "venus": swe.VENUS, "saturn": swe.SATURN, "rahu": swe.MEAN_NODE,
}  # fmt: skip
IST_DAYS = 330 / 1440
# report dates; each is looked at from noon IST, and 548 days ahead
DATES = [(2018, 1, 15), (2024, 3, 10), (2026, 12, 22)]
STEP = 0.25  # days


def longitude(jd: float, body: str) -> float:
    flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL | swe.FLG_TRUEPOS | swe.FLG_SPEED
    if body == "ketu":
        return (longitude(jd, "rahu") + 180) % 360
    return swe.calc_ut(jd, BODIES[body], flags)[0][0]


def speed(jd: float, body: str) -> float:
    return swe.calc_ut(jd, BODIES[body], swe.FLG_SWIEPH | swe.FLG_SIDEREAL | swe.FLG_TRUEPOS | swe.FLG_SPEED)[0][3]


def bisect(lo: float, hi: float, same) -> float:
    while hi - lo > 0.001:
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if same(mid) else (lo, mid)
    return hi


def events(start: float, end: float) -> list[dict]:
    out = []
    for body in ("sun", "mercury", "venus", "mars", "jupiter", "saturn", "rahu", "ketu"):
        jd = start
        while jd < end:
            nxt = min(jd + STEP, end)
            sign = int(longitude(jd, body) // 30)
            if int(longitude(nxt, body) // 30) != sign:
                at = bisect(jd, nxt, lambda x, b=body, s=sign: int(longitude(x, b) // 30) == s)
                out.append({"planet": body, "kind": "ingress", "jd": at, "sign": int(longitude(at, body) // 30)})
            if body in ("mars", "jupiter", "saturn"):
                before = speed(jd, body) < 0
                if (speed(nxt, body) < 0) != before:
                    at = bisect(jd, nxt, lambda x, b=body, r=before: (speed(x, b) < 0) == r)
                    kind = "direct" if before else "retrograde"
                    out.append({"planet": body, "kind": kind, "jd": at, "sign": int(longitude(at, body) // 30),
                                "degree": longitude(at, body) % 30})  # fmt: skip
            jd = nxt
    return out


def main() -> None:
    swe.set_ephe_path(os.environ.get("SE_EPHE_PATH", ""))
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    rows = []
    for year, month, day in DATES:
        noon = swe.julday(year, month, day, 12.0) - IST_DAYS
        midnight = swe.julday(year, month, day, 0.0) - IST_DAYS
        rows.append({
            "date": f"{year}-{month:02d}-{day:02d}",
            "positions": {p: longitude(noon, p) for p in [*BODIES, "ketu"]},
            "events": events(midnight, midnight + 549),
        })  # fmt: skip
    data = {"source": f"Swiss Ephemeris {swe.version}", "rows": rows}
    (HERE / "transits_swiss.json").write_text(json.dumps(data) + "\n")
    print([len(r["events"]) for r in rows])


if __name__ == "__main__":
    main()
