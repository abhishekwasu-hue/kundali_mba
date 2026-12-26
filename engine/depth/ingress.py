"""Sign stays of Jupiter and Saturn. Their changes of sign do not depend on the chart, so they are found once per
decade and kept; `engine.transits.sign_periods` gives the same dates but is far too slow to repeat per report."""

from datetime import date
from functools import lru_cache

import numpy as np

from engine.ephemeris import get_ephemeris
from engine.ephemeris.jpl import FIRST_JD, LAST_JD
from engine.models import SignPeriod

STEP = 4.0  # days; a stay shorter than this around a station is not seen (as in sign_periods)
BLOCK = 3652.0  # days
ORIGIN = 2415020.5  # 1900-01-01


@lru_cache(maxsize=256)
def _block(planet: str, ayanamsa: str, k: int) -> tuple[int, tuple[tuple[float, int], ...]]:
    """(sign at the block's start, ((jd of each change, new sign), ...))"""
    eph = get_ephemeris()
    # clipped to the ephemeris: nothing is known outside it
    first, last = (min(max(ORIGIN + (k + i) * BLOCK, FIRST_JD), LAST_JD) for i in (0, 1))
    grid = np.append(np.arange(first, last, STEP), last)
    signs = (np.asarray(eph.longitudes(grid, planet, ayanamsa)) // 30).astype(int)
    at = np.nonzero(np.diff(signs))[0]
    lo, hi = grid[at], grid[at + 1]
    for _ in range(10):  # all changes bisected together, to under ten minutes
        if not len(at):
            break
        mid = (lo + hi) / 2
        same = (np.asarray(eph.longitudes(mid, planet, ayanamsa)) // 30).astype(int) == signs[at]
        lo, hi = np.where(same, mid, lo), np.where(same, hi, mid)
    return int(signs[0]), tuple((float(jd), int(s)) for jd, s in zip(hi, signs[at + 1], strict=True))


def stays(planet: str, start: date, end: date, ayanamsa: str, offset_minutes: float = 0) -> list[SignPeriod]:
    """The stays overlapping [start, end), with their real first and last days (local dates)."""
    shift = offset_minutes / 1440

    def local(jd: float) -> date:
        return date.fromordinal(int(jd + shift - 1721424.5 + 1e-6))

    def block_of(day: date) -> int:
        return int((day.toordinal() + 1721424.5 - ORIGIN) // BLOCK)

    first, last = block_of(start) - 1, block_of(end) + 1  # no stay of either planet lasts near a decade
    changes = [c for k in range(first, last + 1) for c in _block(planet, ayanamsa, k)[1]]
    # at the edges of the ephemeris a stay has no real end: it is cut there
    if first * BLOCK + ORIGIN <= FIRST_JD:
        changes.insert(0, (FIRST_JD, _block(planet, ayanamsa, first)[0]))
    if (last + 1) * BLOCK + ORIGIN >= LAST_JD:
        changes.append((LAST_JD, -1))
    out = []
    for (a, sign), (b, _) in zip(changes, changes[1:], strict=False):
        begin, leave = local(a), local(b)
        if leave > start and begin < end:
            out.append(SignPeriod(sign=sign, start=begin, end=leave))
    return out
