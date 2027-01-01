"""Jaimini basics: chara karakas, Karakamsa and arudha padas."""

from engine.constants import CO_LORDS, SEVEN, SIGN_LORDS
from engine.models import Jaimini

# Jaimini Sutras 1.1.10-18 / BPHS ch. 32, seven-karaka scheme.
KARAKAS = [
    "atmakaraka", "amatyakaraka", "bhratrikaraka", "matrikaraka", "putrakaraka", "gnatikaraka", "darakaraka",
]  # fmt: skip


def arudha(house_sign: int, lord_sign: int) -> int:
    # BPHS ch. 29: as far from the lord as the lord is from the house; if that is the house itself or
    # its 7th, take the 10th from there.
    pada = (2 * lord_sign - house_sign) % 12
    if (pada - house_sign) % 12 in (0, 6):
        pada = (pada + 9) % 12
    return pada


def sign_lord(sign: int, signs: dict[str, int]) -> str:
    """The lord an arudha is counted from. Scorpio (Mars, Ketu) and Aquarius (Saturn, Rahu) have two: the stronger one
    counts (BPHS ch. 29 v. 7, with the order of strength given for these signs in ch. 46): the one away from the
    sign, the one with more planets, the one in a dual before a fixed before a movable sign, the farther one."""
    if sign not in CO_LORDS:
        return SIGN_LORDS[sign]
    away = [p for p in CO_LORDS[sign] if signs[p] != sign]

    def strength(planet: str) -> tuple[int, int, int]:
        at = signs[planet]
        return sum(s == at for s in signs.values()), at % 3, (at - sign) % 12

    return max(away, key=strength) if away else SIGN_LORDS[sign]


def jaimini(degrees: dict[str, float], signs: dict[str, int], navamsa: dict[str, int], lagna: int) -> Jaimini:
    ordered = sorted(SEVEN, key=lambda p: degrees[p], reverse=True)
    karakas = dict(zip(KARAKAS, ordered, strict=True))
    arudhas = {}
    for n in range(1, 13):
        sign = (lagna + n - 1) % 12
        arudhas[n] = arudha(sign, signs[sign_lord(sign, signs)])
    return Jaimini(
        karakas=karakas,
        karakamsa=navamsa[karakas["atmakaraka"]],
        arudha_lagna=arudhas[1],
        arudhas=arudhas,
    )
