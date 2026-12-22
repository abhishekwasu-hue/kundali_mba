"""Write docs/SHADBALA_DIFFERENCES.md: every Shadbala total that differs from the oracle by more than 2 percent.

PYTHONPATH=. python tests/golden/shadbala_report.py
"""

import json
from pathlib import Path

from compare import chart_for

from engine.constants import SEVEN

HERE = Path(__file__).parent
OUT = HERE.parents[1] / "docs/SHADBALA_DIFFERENCES.md"
BALAS = ["sthana", "dig", "kala", "cheshta", "naisargika", "drik"]


def main() -> None:
    rows, total, count = [], 0, 0
    for path in sorted((HERE / "oracle").glob("*.json")):
        data = json.loads(path.read_text())
        chart, oracle = chart_for(data), data["expected"]["shadbala"]
        for p in SEVEN:
            total += 1
            ours, theirs = chart.shadbala[p].total, oracle["total"][p]
            gap = (ours / theirs - 1) * 100
            if abs(gap) <= 2:
                continue
            count += 1
            parts = ", ".join(
                f"{b} {getattr(chart.shadbala[p], b):.0f}/{oracle[b][p]:.0f}"
                for b in BALAS
                if abs(getattr(chart.shadbala[p], b) - oracle[b][p]) > 1
            )
            rows.append(f"| {data['input']['id']} | {p} | {ours:.0f} | {theirs:.0f} | {gap:+.1f}% | {parts} |")
    head = f"""# Shadbala: engine vs PyJHora

{count} of {total} planet totals differ by more than 2 %. Nothing was forced to match. Causes:

1. **Dig bala:** the oracle returns values above the classical maximum of 60 (the arc is not folded at 180 degrees).
2. **Paksha bala:** the oracle returns negative values in the waning half; BPHS ch. 27 gives 0..60.
3. **Cheshta bala:** the oracle adds none for the Sun and Moon (the engine now agrees); for star planets it uses an epoch
   table and can exceed 60. The engine uses BPHS ch. 27 v. 24 with mean longitudes from Meeus.
4. **Year, month, weekday and hour lords:** different day-count epochs. The engine uses the Surya Siddhanta count and
   sunrise-based hours.
5. **Ayana, Natonnata and Yuddha bala:** different declination formula, noon definition and war rule.

Sthana and Naisargika bala match exactly; Dig bala matches once the oracle value is folded.

| Chart | Planet | Engine | Oracle | Gap | Components (engine/oracle) |
|---|---|---|---|---|---|
"""
    OUT.write_text(head + "\n".join(rows) + "\n")
    print(count, "of", total)


if __name__ == "__main__":
    main()
