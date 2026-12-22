"""Whole-sign houses and the Sripati (Bhava Chalit) view."""

from engine.constants import PLANETS, SIGN_LORDS
from engine.models import Chalit, House
from engine.positions import aspected_signs


def whole_sign_houses(base_sign: int, signs: dict[str, int]) -> list[House]:
    out = []
    for n in range(1, 13):
        sign = (base_sign + n - 1) % 12
        out.append(
            House(
                number=n,
                sign=sign,
                lord=SIGN_LORDS[sign],
                occupants=[p for p in PLANETS if signs[p] == sign],
                aspected_by=[p for p in PLANETS if sign in aspected_signs(p, signs[p])],
            )
        )
    return out


def sripati(asc: float, mc: float, longitudes: dict[str, float], whole: dict[str, int]) -> Chalit:
    """Sripati Paddhati ch. 1: trisect the quadrants; a house runs from midpoint to midpoint of the cusps."""
    ic, desc = (mc + 180) % 360, (asc + 180) % 360
    mids: list[float] = [0.0] * 12
    for index, (a, b) in zip((0, 3, 6, 9), ((asc, ic), (ic, desc), (desc, mc), (mc, asc)), strict=True):
        third = ((b - a) % 360) / 3
        for k in range(3):
            mids[index + k] = (a + third * k) % 360
    starts = [(mids[i - 1] + ((mids[i] - mids[i - 1]) % 360) / 2) % 360 for i in range(12)]
    placed = {}
    for planet, lon in longitudes.items():
        placed[planet] = next(
            i + 1 for i in range(12) if (lon - starts[i]) % 360 < (starts[(i + 1) % 12] - starts[i]) % 360
        )
    return Chalit(
        midpoints=mids,
        starts=starts,
        houses=placed,
        shifted=[p for p in longitudes if placed[p] != whole[p]],
    )
