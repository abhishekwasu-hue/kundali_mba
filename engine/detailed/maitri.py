"""Maitri chakra of the seven planets, BPHS ch. 3 (Santhanam).

v. 55 natural relations (engine.constants), v. 56 temporary (2nd, 3rd, 4th, 10th, 11th, 12th from a planet: friend,
else enemy), v. 57-58 five-fold: the sum of the two, -2 great enemy .. +2 great friend.
"""

from engine.constants import SEVEN
from engine.positions import natural_relation

TEMPORARY_FRIEND_PLACES = (2, 3, 4, 10, 11, 12)


def temporary(sign: int, other_sign: int) -> int:
    return 1 if (other_sign - sign) % 12 + 1 in TEMPORARY_FRIEND_PLACES else -1


def maitri(chart) -> dict[str, dict[str, dict[str, int]]]:
    """{"natural" | "temporary" | "compound": {planet: {other: value}}}."""
    signs = {p: chart.planets[p].sign for p in SEVEN}
    nat = {p: {q: natural_relation(p, q) for q in SEVEN if q != p} for p in SEVEN}
    tmp = {p: {q: temporary(signs[p], signs[q]) for q in SEVEN if q != p} for p in SEVEN}
    both = {p: {q: nat[p][q] + tmp[p][q] for q in nat[p]} for p in SEVEN}
    return {"natural": nat, "temporary": tmp, "compound": both}
