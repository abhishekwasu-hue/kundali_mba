"""Per-component differences between the engine's Shadbala and the oracle's, over the golden charts (virupas)."""

import json
from pathlib import Path

from compare import chart_for

from engine.constants import SEVEN

HERE = Path(__file__).parent
_PARTS = {
    "saptavargaja": "sapthavargaja_bala", "natonnata": "nathonnath_bala", "paksha": "paksha_bala",
    "tribhaga": "tribhaga_bala", "abda": "abda_bala", "masa": "masa_bala", "vara": "vaara_bala", "hora": "hora_bala",
    "ayana": "ayana_bala", "yuddha": "yuddha_bala",
}  # fmt: skip
REST = "uchcha + ojayugma + kendradi + drekkana"


def gaps() -> dict[str, list[float]]:
    """component -> engine minus oracle, one value per chart and planet."""
    out: dict[str, list[float]] = {}
    for path in sorted((HERE / "oracle").glob("*.json")):
        data = json.loads(path.read_text())
        chart, expected = chart_for(data), data["expected"]
        bala, parts = expected["shadbala"], expected["sthana_kala_parts"]
        for i, p in enumerate(SEVEN):
            ours = chart.shadbala[p]
            add = lambda name, value: out.setdefault(name, []).append(value)  # noqa: E731
            for name, key in _PARTS.items():
                add(name, ours.parts[name] - parts[key][i])
            rest = sum(ours.parts[k] for k in ("uchcha", "ojayugma", "kendradi", "drekkana"))
            add(REST, rest - (bala["sthana"][p] - parts["sapthavargaja_bala"][i]))
            for name in ("sthana", "dig", "kala", "cheshta", "naisargika", "drik", "total"):
                add(name, getattr(ours, name) - bala[name][p])
    return out


if __name__ == "__main__":
    for name, values in gaps().items():
        size = sorted(map(abs, values))
        print(f"{name:40} n={len(size)} within1={sum(v <= 1 for v in size)} median={size[len(size) // 2]:.2f} "
              f"mean={sum(size) / len(size):.2f} max={size[-1]:.1f} bias={sum(values) / len(values):+.2f}")
