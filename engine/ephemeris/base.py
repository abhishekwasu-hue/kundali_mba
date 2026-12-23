"""Adapter interface. Nothing outside this folder may know which ephemeris is used."""

from abc import ABC, abstractmethod
from collections.abc import Sequence
from typing import NamedTuple


class EphemerisRangeError(ValueError):
    """The moment is outside the years covered by the data file. The API turns this into a translated message."""

    code = "date_out_of_range"


class BodyPosition(NamedTuple):
    longitude: float  # sidereal, degrees
    latitude: float
    speed: float  # degrees per day
    declination: float


class Ephemeris(ABC):
    @abstractmethod
    def position(
        self, jd_ut: float, body: str, ayanamsa: str, true_node: bool = False, apparent: bool = False
    ) -> BodyPosition:
        """Geocentric position of sun..saturn or rahu. `apparent` adds light time and aberration."""

    @abstractmethod
    def longitudes(self, jds: Sequence[float], body: str, ayanamsa: str, true_node: bool = False) -> list[float]:
        """Sidereal longitudes at many moments, for transit scans."""

    @abstractmethod
    def ayanamsa(self, jd_ut: float, ayanamsa: str) -> float:
        """Ayanamsa measured from the mean equinox of date (nutation left out)."""

    @abstractmethod
    def angles(self, jd_ut: float, lat: float, lon: float, ayanamsa: str) -> tuple[float, float]:
        """Sidereal (ascendant, midheaven)."""

    @abstractmethod
    def next_sun_event(self, jd_ut: float, lat: float, lon: float, event: str) -> float | None:
        """Next 'rise' or 'set' of the centre of the Sun after jd_ut; None in polar day or night."""

    @abstractmethod
    def next_moon_event(self, jd_ut: float, lat: float, lon: float, event: str, days: float = 1.0) -> float | None:
        """First moonrise or moonset (upper limb, refraction, parallax) within `days` after jd_ut, else None."""
