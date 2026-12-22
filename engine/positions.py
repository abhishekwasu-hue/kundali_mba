"""Sidereal positions, dignity, combustion, avastha and aspects."""

from engine.constants import (
    COMBUSTION_ORBS,
    ENEMIES,
    EXALTATION,
    FRIENDS,
    MOOLATRIKONA,
    NAKSHATRAS,
    NODE_EXALTATION,
    PLANETS,
    SIGN_LORDS,
    SPECIAL_ASPECTS,
)  # fmt: skip
from engine.ephemeris import BodyPosition, get_ephemeris
from engine.models import EngineSettings

NAK = 360 / 27
BALADI = ["bala", "kumara", "yuva", "vriddha", "mrita"]


def point(longitude: float) -> dict:
    """Sign, degree, nakshatra and pada of a longitude."""
    longitude %= 360
    nak = min(int(longitude / NAK), len(NAKSHATRAS) - 1)
    return {
        "longitude": longitude,
        "sign": int(longitude // 30),
        "degree": longitude % 30,
        "nakshatra": nak,
        "pada": min(int((longitude - nak * NAK) / (NAK / 4)), 3) + 1,
    }


def body_positions(jd_ut: float, settings: EngineSettings) -> dict[str, BodyPosition]:
    eph = get_ephemeris()
    out = {
        p: eph.position(jd_ut, p, settings.ayanamsa, settings.true_node, settings.apparent_positions)
        for p in PLANETS
        if p != "ketu"
    }
    rahu = out["rahu"]
    out["ketu"] = BodyPosition((rahu.longitude + 180) % 360, -rahu.latitude, rahu.speed, -rahu.declination)
    return out


def separation(a: float, b: float) -> float:
    d = abs(a - b) % 360
    return min(d, 360 - d)


def is_combust(planet: str, longitude: float, sun: float, retrograde: bool) -> bool:
    # Surya Siddhanta ch. 9
    if planet not in COMBUSTION_ORBS:
        return False
    return separation(longitude, sun) <= COMBUSTION_ORBS[planet][1 if retrograde else 0]


def natural_relation(planet: str, other: str) -> int:
    """+1 friend, 0 neutral, -1 enemy. BPHS ch. 3."""
    if other in FRIENDS[planet]:
        return 1
    return -1 if other in ENEMIES[planet] else 0


def dignity(planet: str, sign: int, degree: float | None = None) -> str:
    """BPHS ch. 3. Without a degree (divisional charts) the whole sign is used."""
    if planet in NODE_EXALTATION:
        if sign == NODE_EXALTATION[planet]:
            return "exalted"
        return "debilitated" if sign == (NODE_EXALTATION[planet] + 6) % 12 else "neutral"
    exalted, deep = EXALTATION[planet]
    mt_sign, mt_from, mt_to = MOOLATRIKONA[planet]
    in_mt = sign == mt_sign and (degree is None or mt_from <= degree < mt_to)
    if sign == exalted:
        # Moon and Mercury have exaltation and moolatrikona in one sign, split by degree.
        if planet in ("moon", "mercury") and degree is not None and degree > deep:
            if in_mt:
                return "moolatrikona"
            return "own" if SIGN_LORDS[sign] == planet else "exalted"
        return "exalted"
    if sign == (exalted + 6) % 12:
        return "debilitated"
    if in_mt:
        return "moolatrikona"
    if SIGN_LORDS[sign] == planet:
        return "own"
    return {1: "friend", 0: "neutral", -1: "enemy"}[natural_relation(planet, SIGN_LORDS[sign])]


def baladi_avastha(sign: int, degree: float) -> str:
    # BPHS ch. 45: five states of 6 degrees, in reverse order in even signs.
    index = min(int(degree // 6), 4)
    return BALADI[index if sign % 2 == 0 else 4 - index]


def aspected_signs(planet: str, sign: int) -> list[int]:
    # BPHS ch. 26, full aspects in whole signs.
    places = (7,) + SPECIAL_ASPECTS.get(planet, ())
    return [(sign + p - 1) % 12 for p in places]
