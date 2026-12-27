"""Avasthas of the seven planets, BPHS ch. 45 (Santhanam).

v. 3-4 Baladi (six degrees each, reversed in even signs: engine.positions). v. 5-6 Jagradadi: awake in an own or
exaltation sign, dreaming in a friend's or neutral's, asleep in an enemy's or in debilitation (natural relations,
the dignity the engine already gives).
"""

from engine.constants import SEVEN

JAGRADADI = {
    "exalted": "jagrat", "moolatrikona": "jagrat", "own": "jagrat", "friend": "swapna", "neutral": "swapna",
    "enemy": "sushupti", "debilitated": "sushupti",
}  # fmt: skip


def avasthas(chart) -> dict[str, dict[str, str]]:
    return {
        p: {"baladi": chart.planets[p].baladi, "jagradadi": JAGRADADI[chart.planets[p].dignity]} for p in SEVEN
    }
