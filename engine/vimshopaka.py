"""Vimshopaka bala, the 20-point strength of a planet over the divisional charts. BPHS ch. 7 v. 9-27."""

from engine.constants import SIGN_LORDS
from engine.shadbala import _compound

# v. 17-25: the full points of each division in the four schemes (every scheme adds to 20).
SCHEMES = {
    "shadvarga": {"D1": 6, "D2": 2, "D3": 4, "D9": 5, "D12": 2, "D30": 1},
    "saptavarga": {"D1": 5, "D2": 2, "D3": 3, "D7": 2.5, "D9": 4.5, "D12": 2, "D30": 1},
    "dashavarga": {
        "D1": 3, "D2": 1.5, "D3": 1.5, "D7": 1.5, "D9": 1.5, "D10": 1.5, "D12": 1.5, "D16": 1.5, "D30": 1.5,
        "D60": 5,
    },
    "shodashavarga": {
        "D1": 3.5, "D2": 1, "D3": 1, "D4": 0.5, "D7": 0.5, "D9": 3, "D10": 0.5, "D12": 0.5, "D16": 2, "D20": 0.5,
        "D24": 0.5, "D27": 0.5, "D30": 1, "D40": 0.5, "D45": 0.5, "D60": 4,
    },
}  # fmt: skip
# v. 21-25 (Varga Vishva): 20 in an own division, else by the compound relation with its lord: great friend 18,
# friend 15, neutral 10, enemy 7, great enemy 5. The relation is read from the birth chart (ch. 3).
VISHVA = {2: 18, 1: 15, 0: 10, -1: 7, -2: 5}


def vimshopaka(planet: str, vargas: dict[str, dict[str, int]], scheme: str = "shodashavarga") -> float:
    """v. 26-27: the sum of each division's full points x its Varga Vishva / 20. From 0 to 20."""
    total = 0.0
    for division, full in SCHEMES[scheme].items():
        lord = SIGN_LORDS[vargas[division][planet]]
        total += full * (20 if lord == planet else VISHVA[_compound(planet, lord, vargas["D1"])]) / 20
    return total
