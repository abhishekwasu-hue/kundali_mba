"""Jaimini basics: chara karakas, Karakamsa and arudha padas."""

from engine.constants import SEVEN, SIGN_LORDS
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


def jaimini(degrees: dict[str, float], signs: dict[str, int], navamsa: dict[str, int], lagna: int) -> Jaimini:
    ordered = sorted(SEVEN, key=lambda p: degrees[p], reverse=True)
    karakas = dict(zip(KARAKAS, ordered, strict=True))
    arudhas = {}
    for n in range(1, 13):
        sign = (lagna + n - 1) % 12
        arudhas[n] = arudha(sign, signs[SIGN_LORDS[sign]])
    return Jaimini(
        karakas=karakas,
        karakamsa=navamsa[karakas["atmakaraka"]],
        arudha_lagna=arudhas[1],
        arudhas=arudhas,
    )
