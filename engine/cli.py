"""python -m engine.cli --date 1989-03-23 --time 07:45 --lat 18.52 --lon 73.86"""

import argparse
from datetime import date, time

from engine.chart import compute_chart
from engine.constants import NAKSHATRAS, SIGNS
from engine.models import BirthInput, EngineSettings
from engine.transits import compute_transits


def summary(chart, transits) -> str:
    def name(items, i):
        return items[i].replace("_", " ").title()

    t = chart.time
    lines = [
        f"Birth      {chart.birth.birth_date} {chart.birth.birth_time:%H:%M}  zone {t.zone} "
        f"({t.standard}, UTC{t.utc_offset_minutes / 60:+.2f} h){'  AMBIGUOUS' if t.ambiguous else ''}",
        f"Lagna      {name(SIGNS, chart.lagna.sign)} {chart.lagna.degree:.2f}"
        + ("  (near a sign border: please confirm the birth time)" if chart.lagna.near_border else ""),
        f"Ayanamsa   {chart.settings.ayanamsa} {chart.ayanamsa_degrees:.4f}",
        "",
        f"{'Planet':<9}{'Sign':<13}{'Deg':>6}  {'Nakshatra':<19}{'H':>2}  {'Dignity':<13}{'Ratio':>5}  Marks",
    ]
    for p in chart.planets.values():
        ratio = f"{chart.shadbala[p.id].ratio:.2f}" if p.id in chart.shadbala else "-"
        marks = " ".join(m for m, on in (("R", p.retrograde), ("C", p.combust)) if on)
        lines.append(
            f"{p.id.title():<9}{name(SIGNS, p.sign):<13}{p.degree:>6.2f}  "
            f"{name(NAKSHATRAS, p.nakshatra) + ' ' + str(p.pada):<19}{p.house:>2}  {p.dignity:<13}{ratio:>5}  {marks}"
        )
    lines += ["", "SAV by house  " + " ".join(f"{x:>2}" for x in chart.sav) + f"   total {sum(chart.sav)}"]
    lines.append("Yogas         " + ", ".join(y.id for y in chart.yogas if y.status == "present"))
    running = chart.running_dasha(transits.as_of)
    lines.append("Dasha now     " + " / ".join(f"{d.lord.title()} until {d.end}" for d in running))
    for s in transits.saturn_periods[:3]:
        lines.append(f"Saturn        {s.kind} phase {s.phase}: {s.start} to {s.end}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="engine.cli", description=__doc__)
    ap.add_argument("--date", required=True, type=date.fromisoformat)
    ap.add_argument("--time", default="12:00", type=time.fromisoformat)
    ap.add_argument("--lat", required=True, type=float)
    ap.add_argument("--lon", required=True, type=float)
    ap.add_argument("--utc-offset", type=float, help="minutes east of UTC")
    ap.add_argument("--accuracy", default="exact", choices=["exact", "approximate_15min", "unknown"])
    ap.add_argument("--ayanamsa", default="lahiri", choices=["lahiri", "kp", "raman", "true_chitra"])
    ap.add_argument("--true-node", action="store_true")
    ap.add_argument("--as-of", type=date.fromisoformat, default=None)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    birth = BirthInput(
        birth_date=a.date, birth_time=a.time, latitude=a.lat, longitude=a.lon,
        utc_offset_minutes=a.utc_offset, time_accuracy=a.accuracy,
    )  # fmt: skip
    chart = compute_chart(birth, EngineSettings(ayanamsa=a.ayanamsa, true_node=a.true_node))
    print(chart.model_dump_json(indent=1) if a.json else summary(chart, compute_transits(chart, a.as_of)))


if __name__ == "__main__":
    main()
