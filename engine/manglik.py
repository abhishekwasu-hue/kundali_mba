"""Manglik (Kuja) dosha from the lagna, the Moon and Venus, with the usual cancellations. Whole-sign houses.

`basis` strings name the tradition only and are not for user-facing reports.
"""

from typing import Literal

from pydantic import BaseModel

from engine.models import Chart
from engine.positions import aspected_signs

# Houses of Mars that make the dosha. BPHS 80.47-49 names 4, 7, 8 and 12 (and the 1st in Muhurta
# Chintamani's commentary); the 2nd is later practice.
MANGLIK_HOUSES = (1, 2, 4, 7, 8, 12)
# Own and exaltation signs of Mars (Aries, Scorpio, Capricorn), and Leo and Aquarius.
CANCELLING_SIGNS = {0: "mars_own_sign", 7: "mars_own_sign", 9: "mars_exalted", 4: "mars_in_leo", 10: "mars_in_aquarius"}
# House of Mars -> signs in which that house does not give the dosha.
HOUSE_SIGN_EXCEPTIONS = {2: (2, 5), 4: (0, 7), 7: (3, 9), 8: (8, 11), 12: (1, 6)}

BASIS = {
    "dosha": "Widely published standard method: Mars in houses 1, 2, 4, 7, 8 or 12",
    "cancellation": "Muhurta Chintamani tradition, widely published exceptions",
}

Status = Literal["absent", "present", "cancelled"]


class ManglikReference(BaseModel):
    reference: Literal["lagna", "moon", "venus"]
    house: int
    afflicted: bool
    cancelled_by: list[str] = []


class Manglik(BaseModel):
    status: Status
    references: list[ManglikReference]  # the lagna is left out when the birth time is unknown
    basis: dict[str, str] = BASIS


class ManglikMatch(BaseModel):
    groom: Manglik
    bride: Manglik
    status: Literal["none", "one_sided", "balanced"]  # balanced: both have it, which cancels it for the match


def _cancellations(house: int, sign: int, signs: dict[str, int]) -> list[str]:
    out = []
    if sign in CANCELLING_SIGNS:
        out.append(CANCELLING_SIGNS[sign])
    if sign in HOUSE_SIGN_EXCEPTIONS.get(house, ()):
        out.append("house_sign_exception")
    # Jupiter with Mars, or aspecting it.
    if signs["jupiter"] == sign:
        out.append("jupiter_conjunct")
    elif sign in aspected_signs("jupiter", signs["jupiter"]):
        out.append("jupiter_aspect")
    if signs["moon"] == sign:  # Chandra-Mangala
        out.append("moon_conjunct")
    return out


def manglik_from_signs(
    signs: dict[str, int],
    lagna_sign: int | None,
    houses: tuple[int, ...] = MANGLIK_HOUSES,
    reference_points: tuple[str, ...] = ("lagna", "moon", "venus"),
    cancellations: tuple[str, ...] | None = None,
) -> Manglik:
    """`signs` needs mars, moon, venus and jupiter (0 = Aries). `cancellations` None means all of them apply."""
    bases = {"lagna": lagna_sign, "moon": signs["moon"], "venus": signs["venus"]}
    references = []
    for name, base in bases.items():
        if base is None or name not in reference_points:
            continue
        house = (signs["mars"] - base) % 12 + 1
        afflicted = house in houses
        cancelled = _cancellations(house, signs["mars"], signs) if afflicted else []
        if cancellations is not None:
            cancelled = [c for c in cancelled if c in cancellations]
        references.append(ManglikReference(reference=name, house=house, afflicted=afflicted, cancelled_by=cancelled))
    hits = [r for r in references if r.afflicted]
    status = "absent" if not hits else "cancelled" if all(r.cancelled_by for r in hits) else "present"
    return Manglik(status=status, references=references)


def manglik(chart: Chart) -> Manglik:
    signs = {p: chart.planets[p].sign for p in ("mars", "moon", "venus", "jupiter")}
    return manglik_from_signs(signs, None if chart.time_dependent else chart.lagna.sign)


def manglik_match(groom: Manglik, bride: Manglik) -> ManglikMatch:
    count = (groom.status == "present") + (bride.status == "present")
    return ManglikMatch(groom=groom, bride=bride, status=["none", "one_sided", "balanced"][count])
