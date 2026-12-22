"""Ephemeris access goes through `get_ephemeris()` only, so the source can be replaced in one place."""

from functools import lru_cache

from engine.ephemeris.base import BodyPosition, Ephemeris, EphemerisRangeError

__all__ = ["BodyPosition", "Ephemeris", "EphemerisRangeError", "get_ephemeris"]


@lru_cache(maxsize=1)
def get_ephemeris() -> Ephemeris:
    from engine.ephemeris.jpl import JplEphemeris

    return JplEphemeris()
