"""Ashtakoota guna milan (36 points) from the two Moon positions.

Where published tables differ, the most widely printed one is used (see the open questions). A cancelled dosha keeps
its raw score; `dosha.cancelled_by` says why it does not count. `basis` strings are not for user-facing reports.
"""

from typing import Literal

from pydantic import BaseModel

from engine.constants import NAKSHATRAS, SIGN_LORDS
from engine.models import Chart
from engine.positions import natural_relation, point

PUBLISHED = "Muhurta Chintamani tradition, widely published ashtakoota table"

# Varna rank by sign, Aries first: fire kshatriya, earth vaishya, air shudra, water brahmin.
VARNAS = ["shudra", "vaishya", "kshatriya", "brahmin"]
SIGN_VARNA = ["kshatriya", "vaishya", "shudra", "brahmin"] * 3

VASHYAS = ["chatushpada", "manava", "jalachara", "vanachara", "keeta"]
# Rows: the groom's group, columns: the bride's, in VASHYAS order.
VASHYA_POINTS = [
    [2, 1, 1, 0, 1],
    [1, 2, 0.5, 0, 1],
    [1, 0.5, 2, 1, 1],
    [0, 0, 1, 2, 0],
    [1, 1, 1, 0, 2],
]

YONIS = [
    "horse", "elephant", "sheep", "serpent", "dog", "cat", "rat",
    "cow", "buffalo", "tiger", "deer", "monkey", "mongoose", "lion",
]  # fmt: skip
NAKSHATRA_YONI = [
    "horse", "elephant", "sheep", "serpent", "serpent", "dog", "cat", "sheep", "cat",
    "rat", "rat", "cow", "buffalo", "tiger", "buffalo", "tiger", "deer", "deer",
    "dog", "monkey", "mongoose", "monkey", "lion", "horse", "lion", "cow", "elephant",
]  # fmt: skip
# Symmetric, in YONIS order; 0 marks the seven pairs of sworn enemies.
_YONI_ROWS = (
    "42232221013321", "24332222312320", "23421213312031", "33242111122202", "22124212210211", "22212402213321",
    "22111042222212", "12312224303221", "03312223412221", "11121120141121", "32220323214221", "33022322212432",
    "22301212222342", "10121121111224",
)  # fmt: skip
YONI_POINTS = [[int(c) for c in row] for row in _YONI_ROWS]

_D, _M, _R = "deva", "manushya", "rakshasa"
NAKSHATRA_GANA = [
    _D, _M, _R, _M, _D, _M, _D, _D, _R, _R, _M, _M, _D, _R, _D, _R, _D, _R,
    _R, _M, _M, _D, _R, _R, _M, _M, _D,
]  # fmt: skip
# (groom, bride) -> points.
GANA_POINTS = {
    (_D, _D): 6, (_D, _M): 5, (_D, _R): 1,
    (_M, _D): 6, (_M, _M): 6, (_M, _R): 0,
    (_R, _D): 0, (_R, _M): 0, (_R, _R): 6,
}  # fmt: skip

NADIS = ["adi", "madhya", "antya"]
_NADI_CYCLE = [0, 1, 2, 2, 1, 0]


class MoonPosition(BaseModel):
    sign: int
    degree: float
    nakshatra: int
    pada: int

    @classmethod
    def from_longitude(cls, longitude: float) -> "MoonPosition":
        p = point(longitude)
        return cls(sign=p["sign"], degree=p["degree"], nakshatra=p["nakshatra"], pada=p["pada"])


class Dosha(BaseModel):
    id: Literal["nadi", "bhakoot"]
    present: bool  # the dosha arises, whether or not it is cancelled
    cancelled_by: list[str] = []

    @property
    def active(self) -> bool:
        return self.present and not self.cancelled_by


class Koota(BaseModel):
    id: str
    points: float
    maximum: int
    groom: str  # the group each side falls in
    bride: str
    basis: str


class Ashtakoota(BaseModel):
    kootas: list[Koota]
    total: float
    maximum: int = 36
    band: Literal["below_minimum", "acceptable", "good", "very_good"]
    nadi: Dosha
    bhakoot: Dosha


def vashya(moon: MoonPosition) -> str:
    """Sagittarius and Capricorn change group at 15 degrees."""
    half = moon.degree < 15
    by_sign = [
        "chatushpada", "chatushpada", "manava", "jalachara", "vanachara", "manava", "manava", "keeta",
        "manava" if half else "chatushpada", "chatushpada" if half else "jalachara", "manava", "jalachara",
    ]  # fmt: skip
    return by_sign[moon.sign]


def tara_points(groom_nakshatra: int, bride_nakshatra: int) -> float:
    """Count each way, inclusive, in nines: the 3rd, 5th and 7th taras are bad. 1.5 for each good direction."""
    good = 0
    for start, end in ((bride_nakshatra, groom_nakshatra), (groom_nakshatra, bride_nakshatra)):
        good += ((end - start) % 27 + 1) % 9 not in (3, 5, 7)
    return 1.5 * good


def maitri_points(groom_lord: str, bride_lord: str) -> float:
    """Natural friendship of the two Moon-sign lords, both ways."""
    if groom_lord == bride_lord:
        return 5
    pair = sorted((natural_relation(groom_lord, bride_lord), natural_relation(bride_lord, groom_lord)))
    return {(1, 1): 5, (0, 1): 4, (0, 0): 3, (-1, 1): 1, (-1, 0): 0.5, (-1, -1): 0}[tuple(pair)]


def _bhakoot(groom: MoonPosition, bride: MoonPosition) -> Dosha:
    """2/12, 5/9 and 6/8 Moon signs. Cancelled when the sign lords are one planet or mutual friends."""
    place = (groom.sign - bride.sign) % 12 + 1
    dosha = Dosha(id="bhakoot", present=place in (2, 12, 5, 9, 6, 8))
    a, b = SIGN_LORDS[groom.sign], SIGN_LORDS[bride.sign]
    if dosha.present and a == b:
        dosha.cancelled_by = ["same_sign_lord"]
    elif dosha.present and natural_relation(a, b) == natural_relation(b, a) == 1:
        dosha.cancelled_by = ["sign_lords_friends"]
    return dosha


def nadi_of(nakshatra: int) -> str:
    return NADIS[_NADI_CYCLE[nakshatra % 6]]


def _nadi(groom: MoonPosition, bride: MoonPosition) -> Dosha:
    """Same nadi. Cancelled for one sign with two nakshatras, one nakshatra in two signs or in two padas."""
    dosha = Dosha(id="nadi", present=nadi_of(groom.nakshatra) == nadi_of(bride.nakshatra))
    if not dosha.present:
        return dosha
    same_sign, same_nakshatra = groom.sign == bride.sign, groom.nakshatra == bride.nakshatra
    if same_sign and not same_nakshatra:
        dosha.cancelled_by = ["same_sign_different_nakshatra"]
    elif same_nakshatra and not same_sign:
        dosha.cancelled_by = ["same_nakshatra_different_sign"]
    elif same_nakshatra and groom.pada != bride.pada:
        dosha.cancelled_by = ["same_nakshatra_different_pada"]
    return dosha


def ashtakoota(groom: MoonPosition, bride: MoonPosition) -> Ashtakoota:
    lords = SIGN_LORDS[groom.sign], SIGN_LORDS[bride.sign]
    varnas = SIGN_VARNA[groom.sign], SIGN_VARNA[bride.sign]
    groups = vashya(groom), vashya(bride)
    yonis = NAKSHATRA_YONI[groom.nakshatra], NAKSHATRA_YONI[bride.nakshatra]
    ganas = NAKSHATRA_GANA[groom.nakshatra], NAKSHATRA_GANA[bride.nakshatra]
    nadi, bhakoot = _nadi(groom, bride), _bhakoot(groom, bride)
    stars = NAKSHATRAS[groom.nakshatra], NAKSHATRAS[bride.nakshatra]
    signs = str(groom.sign), str(bride.sign)
    rows = [
        # Varna: full point when the groom's rank is not below the bride's.
        ("varna", float(VARNAS.index(varnas[0]) >= VARNAS.index(varnas[1])), 1, varnas),
        # Vashya: the groups of the two Moon signs.
        ("vashya", VASHYA_POINTS[VASHYAS.index(groups[0])][VASHYAS.index(groups[1])], 2, groups),
        # Tara: birth-star count both ways.
        ("tara", tara_points(groom.nakshatra, bride.nakshatra), 3, stars),
        # Yoni: the animals of the two birth stars.
        ("yoni", YONI_POINTS[YONIS.index(yonis[0])][YONIS.index(yonis[1])], 4, yonis),
        # Graha maitri: friendship of the sign lords.
        ("graha_maitri", maitri_points(*lords), 5, lords),
        # Gana: temperament group of the birth stars.
        ("gana", GANA_POINTS[ganas], 6, ganas),
        # Bhakoot: distance between the Moon signs.
        ("bhakoot", 0 if bhakoot.present else 7, 7, signs),
        # Nadi: the three-fold division of the birth stars.
        ("nadi", 0 if nadi.present else 8, 8, (nadi_of(groom.nakshatra), nadi_of(bride.nakshatra))),
    ]
    kootas = [
        Koota(id=name, points=score, maximum=top, groom=pair[0], bride=pair[1], basis=f"{PUBLISHED}: {name}")
        for name, score, top, pair in rows
    ]
    total = sum(k.points for k in kootas)
    # Widely published bands: under 18 not advised, 18-24 acceptable, 25-32 good, 33 and above very good.
    band = "below_minimum" if total < 18 else "acceptable" if total < 25 else "good" if total < 33 else "very_good"
    return Ashtakoota(kootas=kootas, total=total, band=band, nadi=nadi, bhakoot=bhakoot)


def match_charts(groom: Chart, bride: Chart) -> Ashtakoota:
    return ashtakoota(*(MoonPosition.from_longitude(c.planets["moon"].longitude) for c in (groom, bride)))
