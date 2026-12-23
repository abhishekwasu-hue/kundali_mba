"""Skyfield (MIT) with the NASA JPL DE440s ephemeris (public domain, 1849-12-26 to 2150-01-22).

The Vedic layer on top - ayanamsa, lunar nodes, angles and Hindu sunrise - is written here from textbook astronomy:
J. Meeus, Astronomical Algorithms (2nd ed.), and the IAU 2006 precession / IAU 2000 nutation that Skyfield provides.
"""

import os
from functools import lru_cache
from pathlib import Path

import numpy as np
from skyfield.api import load, load_file
from skyfield.nutationlib import iau2000b_radians, mean_obliquity

from engine.ephemeris.ayanamsa import ayanamsa_value, ecliptic_matrix, longitude
from engine.ephemeris.base import BodyPosition, Ephemeris, EphemerisRangeError

FILE = "de440s.bsp"
# The file covers 1849-12-26 to 2150-01-22. The margin leaves room for the sunrise search and light time; births are
# limited to 1850-2149 in engine/chart.py.
FIRST_JD, LAST_JD = 2396752.5 + 1.5, 2506352.5 - 2
TARGETS = {
    "sun": "sun", "moon": "moon", "mercury": "mercury", "venus": "venus", "mars": "mars barycenter",
    "jupiter": "jupiter barycenter", "saturn": "saturn barycenter",
}  # fmt: skip
LIGHT_SPEED_AU_PER_DAY = 173.1446326846693
HALF_STEP = 0.02  # days, for the numerical speed
EARTH_RADIUS_KM = 6378.14


class JplEphemeris(Ephemeris):
    def __init__(self, path: str | None = None) -> None:
        file = Path(path or os.environ.get("EPHE_PATH") or Path(__file__).parents[1] / "ephe") / FILE
        if not file.exists():
            raise FileNotFoundError(f"{file} is missing: run python -m engine.tools.download_ephe")
        self._kernel = load_file(str(file))
        self._ts = load.timescale(builtin=True)  # bundled Delta T tables, no download
        self._earth = self._kernel["earth"]
        self._cached_ayanamsa = lru_cache(maxsize=4096)(ayanamsa_value)

    # -- basics -----------------------------------------------------------------------------------------------
    def _time(self, jd_ut):
        low, high = np.min(jd_ut), np.max(jd_ut)
        if low < FIRST_JD or high > LAST_JD:
            raise EphemerisRangeError("supported birth years are 1850 to 2149")
        return self._ts.ut1_jd(jd_ut)

    def _vector(self, t, body: str, apparent: bool) -> np.ndarray:
        """Geocentric ICRS vector in au."""
        target = self._kernel[TARGETS[body]]
        earth = self._earth.at(t)
        vector = target.at(t).position.au - earth.position.au
        if apparent:
            for _ in range(2):
                lag = np.linalg.norm(vector, axis=0) / LIGHT_SPEED_AU_PER_DAY
                past = self._ts.tdb_jd(t.tdb - lag)
                vector = target.at(past).position.au - earth.position.au
            unit = vector / np.linalg.norm(vector, axis=0)
            vector = unit + earth.velocity.au_per_d / LIGHT_SPEED_AU_PER_DAY  # annual aberration
        return vector

    def _mean_longitude(self, jd_ut: float, body: str, true_node: bool, apparent: bool) -> tuple[float, float]:
        """Longitude and latitude on the mean ecliptic of date."""
        t = self._time(jd_ut)
        if body == "rahu" and not true_node:
            return mean_node(t.tt), 0.0
        matrix = ecliptic_matrix(t.tt)
        if body == "rahu":
            moon = self._kernel["moon"].at(t) - self._earth.at(t)
            r, v = matrix @ moon.position.au, matrix @ moon.velocity.au_per_d
            h = np.cross(r, v)  # the orbit's pole; the ascending node is 90 degrees ahead of its projection
            return float(np.degrees(np.arctan2(h[0], -h[1])) % 360), 0.0
        x = matrix @ self._vector(t, body, apparent)
        return longitude(x), float(np.degrees(np.arcsin(x[2] / np.linalg.norm(x))))

    # -- interface --------------------------------------------------------------------------------------------
    def ayanamsa(self, jd_ut, ayanamsa):
        return self._cached_ayanamsa(ayanamsa, float(self._time(jd_ut).tt))

    def position(self, jd_ut, body, ayanamsa, true_node=False, apparent=False):
        if body not in TARGETS and body != "rahu":
            raise ValueError(f"unknown body {body}")
        lon, lat = self._mean_longitude(jd_ut, body, true_node, apparent)
        before, _ = self._mean_longitude(jd_ut - HALF_STEP, body, true_node, apparent)
        after, _ = self._mean_longitude(jd_ut + HALF_STEP, body, true_node, apparent)
        ayan = self.ayanamsa(jd_ut, ayanamsa)
        speed = ((after - before + 180) % 360 - 180) / (2 * HALF_STEP)
        eps, lam, beta = (np.radians(v) for v in (mean_obliquity(self._time(jd_ut).tt) / 3600, lon, lat))
        dec = np.arcsin(np.sin(beta) * np.cos(eps) + np.cos(beta) * np.sin(eps) * np.sin(lam))
        return BodyPosition((lon - ayan) % 360, lat, speed - 3.82e-5, float(np.degrees(dec)))

    def longitudes(self, jds, body, ayanamsa, true_node=False):
        jds = np.asarray(jds, dtype=float)
        if body in ("rahu", "ketu"):
            turn = 180 if body == "ketu" else 0
            return [(self.position(j, "rahu", ayanamsa, true_node).longitude + turn) % 360 for j in jds]
        t = self._time(jds)
        vectors = self._vector(t, body, False)
        out = []
        for i, tt in enumerate(t.tt):
            lon = longitude(ecliptic_matrix(tt) @ vectors[:, i])
            out.append((lon - self._cached_ayanamsa(ayanamsa, float(tt))) % 360)
        return out

    def _sidereal_time(self, t, lon: float) -> tuple[float, float, float]:
        """Local apparent sidereal time (radians), true obliquity (radians), nutation in longitude (degrees)."""
        dpsi, deps = iau2000b_radians(t)
        eps = np.radians(mean_obliquity(t.tt) / 3600) + deps
        return float(np.radians(t.gast * 15 + lon)), float(eps), float(np.degrees(dpsi))

    def angles(self, jd_ut, lat, lon, ayanamsa):
        t = self._time(jd_ut)
        theta, eps, dpsi = self._sidereal_time(t, lon)
        phi = np.radians(lat)
        # Meeus ch. 14: the point of the ecliptic on the eastern horizon, and on the meridian.
        asc = np.arctan2(np.cos(theta), -(np.sin(theta) * np.cos(eps) + np.tan(phi) * np.sin(eps)))
        mc = np.arctan2(np.sin(theta), np.cos(theta) * np.cos(eps))
        shift = dpsi + self.ayanamsa(jd_ut, ayanamsa)
        return float((np.degrees(asc) - shift) % 360), float((np.degrees(mc) - shift) % 360)

    def next_sun_event(self, jd_ut, lat, lon, event):
        """Centre of the disc on the horizon, no refraction (the Hindu definition). Meeus ch. 15."""
        phi, sign = np.radians(lat), -1 if event == "rise" else 1
        for attempt in range(3):
            jd = jd_ut + attempt * 0.9
            for step in range(6):
                t = self._time(jd)
                theta, eps, dpsi = self._sidereal_time(t, lon)
                lam = np.radians(longitude(ecliptic_matrix(t.tt) @ self._vector(t, "sun", True)) + dpsi)
                ra = np.arctan2(np.sin(lam) * np.cos(eps), np.cos(lam))
                dec = np.arcsin(np.sin(lam) * np.sin(eps))
                cos_h = -np.tan(phi) * np.tan(dec)
                if abs(cos_h) >= 1:
                    return None
                gap = np.degrees(ra + sign * np.arccos(cos_h) - theta)
                gap = gap % 360 if step == 0 else (gap + 180) % 360 - 180
                jd += float(gap) / 360.98564736629
                if step and abs(gap) < 1e-6:
                    break
            if jd > jd_ut:
                return jd
        return None

    def next_moon_event(self, jd_ut, lat, lon, event, days=1.0):
        """Upper limb on the refracted horizon: h0 = 0.7275 x horizontal parallax - 34 arcmin. Meeus ch. 15."""
        sign, phi = (1 if event == "rise" else -1), np.radians(lat)

        def height(jd):
            t = self._time(jd)
            ra, dec, distance = self._earth.at(t).observe(self._kernel["moon"]).apparent().radec(epoch="date")
            hour = np.radians(t.gast * 15 + lon - ra.hours * 15)
            d = dec.radians
            alt = np.arcsin(np.sin(phi) * np.sin(d) + np.cos(phi) * np.cos(d) * np.cos(hour))
            h0 = 0.7275 * np.arcsin(EARTH_RADIUS_KM / distance.km) - np.radians(34 / 60)
            return sign * (alt - h0)

        grid = jd_ut + np.linspace(0, days, round(days * 24) + 1)
        values = height(grid)
        crossings = np.nonzero((values[:-1] < 0) & (values[1:] >= 0))[0]
        if not len(crossings):
            return None
        low, high = float(grid[crossings[0]]), float(grid[crossings[0] + 1])
        for _ in range(14):  # an hour halved 14 times is under a quarter of a second
            mid = (low + high) / 2
            low, high = (mid, high) if height(mid) < 0 else (low, mid)
        return high


def mean_node(jd_tt: float) -> float:
    """Mean ascending node of the Moon, mean equinox of date. Meeus ch. 47."""
    t = (jd_tt - 2451545.0) / 36525
    return float((125.0445479 - 1934.1362891 * t + 0.0020754 * t**2 + t**3 / 467441 - t**4 / 60616000) % 360)
