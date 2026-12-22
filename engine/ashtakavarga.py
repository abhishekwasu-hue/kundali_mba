"""Bhinnashtakavarga and Sarvashtakavarga, BPHS ch. 66 and 72."""

from engine.constants import ASHTAKAVARGA, SAV_TOTAL


class CalculationError(RuntimeError):
    pass


def bhinnashtakavarga(signs: dict[str, int]) -> dict[str, list[int]]:
    """Bindus per sign for the seven planets. `signs` holds the seven planets and 'lagna'."""
    out = {}
    for planet, contributors in ASHTAKAVARGA.items():
        bindus = [0] * 12
        for contributor, places in contributors.items():
            for place in places:
                bindus[(signs[contributor] + place - 1) % 12] += 1
        out[planet] = bindus
    return out


def sarvashtakavarga(bav: dict[str, list[int]]) -> list[int]:
    total = [sum(row[s] for row in bav.values()) for s in range(12)]
    if sum(total) != SAV_TOTAL:
        raise CalculationError(f"SAV total is {sum(total)}, expected {SAV_TOTAL}")
    return total
