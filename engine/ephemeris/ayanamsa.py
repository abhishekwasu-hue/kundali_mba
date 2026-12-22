"""Ayanamsa definitions. Each is a published value at an epoch, carried to other dates by IAU 2006 precession.

- Lahiri: 23 deg 15' 00.658" on 1956-03-21 0h, measured from the true equinox (Calendar Reform Committee report,
  1955, as refined in the Indian Astronomical Ephemeris 1989). The nutation of that day, 16.769", is removed to
  measure it from the mean equinox.
- KP: 22 deg 21' 50" at 1900.0 (K. S. Krishnamurti, Krishnamurti Paddhati Reader I).
- Raman: 21 deg 00' 52" at 1900.0 (B. V. Raman, Hindu Predictive Astrology).
- True Chitra: the star Spica (Chitra) stands at exactly 180 degrees on every date.
"""

import numpy as np
from skyfield.nutationlib import mean_obliquity
from skyfield.precessionlib import compute_precession

EPOCH_VALUES = {
    "lahiri": (2435553.5, 23 + 15 / 60 + (0.658 - 16.769) / 3600),
    "kp": (2415020.0, 22 + 21 / 60 + 50 / 3600),
    "raman": (2415020.0, 21 + 0 / 60 + 52 / 3600),
}
# Spica, Hipparcos catalogue (ESA 1997) HIP 65474, ICRS, epoch J1991.25: degrees and milliarcseconds per year.
SPICA_RA, SPICA_DEC, SPICA_PM_RA, SPICA_PM_DEC = 201.2982475, -11.1613194, -42.50, -31.73


def ecliptic_matrix(jd_tt: float) -> np.ndarray:
    """ICRS -> mean ecliptic and equinox of date."""
    eps = np.radians(mean_obliquity(jd_tt) / 3600)
    c, s = np.cos(eps), np.sin(eps)
    return np.array([[1, 0, 0], [0, c, s], [0, -s, c]]) @ compute_precession(jd_tt)


def longitude(vector: np.ndarray) -> float:
    return float(np.degrees(np.arctan2(vector[1], vector[0])) % 360)


def ayanamsa_value(name: str, jd_tt: float) -> float:
    matrix = ecliptic_matrix(jd_tt)
    if name == "true_chitra":
        years = (jd_tt - 2448349.0625) / 365.25
        dec = np.radians(SPICA_DEC + SPICA_PM_DEC * years / 3.6e6)
        ra = np.radians(SPICA_RA) + np.radians(SPICA_PM_RA * years / 3.6e6) / np.cos(dec)
        star = np.array([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
        return (longitude(matrix @ star) - 180) % 360
    epoch, value = EPOCH_VALUES[name]
    # Where today's equinox lies on the ecliptic of the epoch: precession moves it backwards.
    equinox = matrix.T @ np.array([1.0, 0.0, 0.0])
    return (value - longitude(ecliptic_matrix(epoch) @ equinox)) % 360
