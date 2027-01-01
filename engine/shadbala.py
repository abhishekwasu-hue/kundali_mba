"""Shadbala (six-fold strength) in virupas, written from BPHS ch. 26-27.

Where BPHS allows more than one reading, the reading used is stated beside the code and in docs/OPEN_QUESTIONS.md.
"""

from datetime import timedelta
from math import floor

from engine.constants import (
    ENEMIES,
    EXALTATION,
    FRIENDS,
    MOOLATRIKONA,
    REQUIRED_RUPAS,
    SEVEN,
    SIGN_LORDS,
    WEEKDAY_LORDS,
)  # fmt: skip
from engine.ephemeris import BodyPosition, get_ephemeris
from engine.models import Shadbala
from engine.panchang import sun_times
from engine.positions import separation
from engine.timezones import jd_to_datetime

_WEIGHTS = {"sun": 7, "moon": 6, "venus": 5, "jupiter": 4, "mercury": 3, "mars": 2, "saturn": 1}
NAISARGIKA = {p: 60 * n / 7 for p, n in _WEIGHTS.items()}
# Planetary hours run in descending order of orbital period.
HORA_ORDER = ["saturn", "jupiter", "mars", "sun", "venus", "mercury", "moon"]
# Surya Siddhanta ch. 1: civil days from creation to the start of Kali Yuga (Julian day 588465.5, a Friday).
KALI_AHARGANA, KALI_JD = 714402296627, 588465.5
# Mean tropical longitudes of date: J. Meeus, Astronomical Algorithms, ch. 31 (degrees, degrees per century).
MEAN_LONGITUDE = {
    "sun": (280.46646, 36000.76983), "mercury": (252.250906, 149474.0722491),
    "venus": (181.979801, 58519.2130302), "mars": (355.433000, 19141.6964471),
    "jupiter": (34.351519, 3036.3027748), "saturn": (50.077444, 1223.5110686),
}  # fmt: skip


def uchcha(planet: str, longitude: float) -> float:
    # ch. 27 v. 1: distance from the deepest debilitation point / 3
    sign, degree = EXALTATION[planet]
    return separation(longitude, sign * 30 + degree + 180) / 3


def _compound(planet: str, other: str, signs: dict[str, int]) -> int:
    """-2 great enemy .. +2 great friend. ch. 3: natural plus temporary friendship."""
    natural = 1 if other in FRIENDS[planet] else -1 if other in ENEMIES[planet] else 0
    distance = (signs[other] - signs[planet]) % 12 + 1
    return natural + (1 if distance in (2, 3, 4, 10, 11, 12) else -1)


def saptavargaja(planet: str, vargas: dict[str, dict[str, int]]) -> float:
    # ch. 27 v. 2-4: moolatrikona 45, own 30, great friend 22.5, friend 15, neutral 7.5, enemy 3.75, great enemy 1.875
    points = {2: 22.5, 1: 15.0, 0: 7.5, -1: 3.75, -2: 1.875}
    total = 0.0
    for chart in ("D1", "D2", "D3", "D7", "D9", "D12", "D30"):
        sign = vargas[chart][planet]
        if chart == "D1" and sign == MOOLATRIKONA[planet][0]:
            total += 45
        elif SIGN_LORDS[sign] == planet:
            total += 30
        else:
            total += points[_compound(planet, SIGN_LORDS[sign], vargas["D1"])]
    return total


def ojayugma(planet: str, rasi: int, navamsa: int) -> float:
    # ch. 27 v. 4: Moon and Venus gain in even signs, the others in odd signs
    want = 1 if planet in ("moon", "venus") else 0
    return 15.0 * ((rasi % 2 == want) + (navamsa % 2 == want))


def kendradi(house: int) -> float:
    return {0: 15.0, 1: 60.0, 2: 30.0}[house % 3]  # ch. 27 v. 5


def drekkana(planet: str, degree: float) -> float:
    # ch. 27 v. 6: male planets gain in the first, neuter in the second, female in the third decanate
    part = 0 if planet in ("sun", "mars", "jupiter") else 1 if planet in ("mercury", "saturn") else 2
    return 15.0 if int(degree // 10) == part else 0.0


def dig(planet: str, longitude: float, asc: float, mc: float) -> float:
    # ch. 27 v. 7: distance from the powerless angle / 3
    powerless = {
        "sun": mc + 180, "mars": mc + 180, "jupiter": asc + 180, "mercury": asc + 180,
        "moon": mc, "venus": mc, "saturn": asc,
    }  # fmt: skip
    value = separation(longitude, powerless[planet]) / 3
    if not 0 <= value <= 60:  # guard of change order 14 D2.8: an arc folded to 180, so never above 60
        raise ValueError(f"dig bala of {planet} is {value}, outside 0..60")
    return value


def ayana(planet: str, declination: float) -> float:
    # ch. 27 v. 15-17: (24 + or - kranti) * 60 / 48; Sun, Mars, Jupiter, Venus gain in the north, Moon and
    # Saturn in the south, Mercury in both. The Sun's value is doubled.
    if planet == "mercury":
        k = abs(declination)
    elif planet in ("moon", "saturn"):
        k = -declination
    else:
        k = declination
    value = max(0.0, (24 + k) * 1.25)
    return value * 2 if planet == "sun" else value


def sputa_drishti(angle: float, planet: str) -> float:
    # ch. 26 v. 6-11: aspect value from the arc between the aspecting and the aspected planet
    a = angle % 360
    if a < 30 or a >= 300:
        value = 0.0
    elif a < 60:
        value = (a - 30) / 2
    elif a < 90:
        value = a - 60 + 15
    elif a < 120:
        value = 45 - (a - 90) / 2
    elif a < 150:
        value = 150 - a
    elif a < 180:
        value = (a - 150) * 2
    else:
        value = (300 - a) / 2
    if planet == "saturn" and (60 <= a < 90 or 270 <= a < 300):
        value += 45
    elif planet == "mars" and (90 <= a < 120 or 210 <= a < 240):
        value += 15
    elif planet == "jupiter" and (120 <= a < 150 or 240 <= a < 270):
        value += 30
    return min(value, 60.0)


def benefics(positions: dict[str, BodyPosition], signs: dict[str, int]) -> set[str]:
    """ch. 3 v. 11: waxing Moon and unafflicted Mercury are benefic."""
    good = {"jupiter", "venus"}
    if (positions["moon"].longitude - positions["sun"].longitude) % 360 < 180:
        good.add("moon")
    malefic = {"sun", "mars", "saturn", "rahu", "ketu"} | ({"moon"} - good)
    if not any(signs[m] == signs["mercury"] for m in malefic):
        good.add("mercury")
    return good


def _lords_of_time(jd_ut: float, offset: float, rise: float | None) -> tuple[str, str, str, str]:
    """Lords of the 360-day year, the 30-day month, the weekday and the hour. ch. 27 v. 10-14."""
    start = rise if rise is not None else floor(jd_ut + offset / 1440 - 0.5) + 0.75 - offset / 1440
    day = jd_to_datetime(start) + timedelta(minutes=offset)
    weekday = (day.weekday() + 1) % 7
    civil_jd = day.date().toordinal() + 1721424.5
    ahargana = KALI_AHARGANA + int(civil_jd - KALI_JD)
    # Creation began on a Sunday, so day n of the count has weekday n mod 7.
    year = WEEKDAY_LORDS[(ahargana - ahargana % 360) % 7]
    month = WEEKDAY_LORDS[(ahargana - ahargana % 30) % 7]
    vara = WEEKDAY_LORDS[weekday]
    hours = int((jd_ut - start) * 24)
    hora = HORA_ORDER[(HORA_ORDER.index(vara) + hours) % 7]
    return year, month, vara, hora


def _kala_parts(
    jd_ut: float, lat: float, lon: float, offset: float, pos: dict[str, BodyPosition], good: set[str]
) -> dict[str, dict[str, float]]:
    parts: dict[str, dict[str, float]] = {p: {} for p in SEVEN}
    rise, sset, next_rise = sun_times(jd_ut, lat, lon)

    # v. 8-9 Natonnata: hours from midnight, on the Sun's own clock (local apparent time).
    noon = (rise + sset) / 2 if rise is not None and sset is not None else floor(jd_ut) - lon / 360
    from_noon = abs((jd_ut - noon + 0.5) % 1 - 0.5) * 24  # 0 at noon, 12 at midnight
    for p in SEVEN:
        if p == "mercury":
            value = 60.0
        elif p in ("sun", "jupiter", "venus"):
            value = 60 - 5 * from_noon
        else:
            value = 5 * from_noon
        parts[p]["natonnata"] = value

    # v. 10 Paksha, to v. 11. The Sanskrit names the Moon, Mercury, Venus and Jupiter for the Moon-Sun arc / 3, and
    # the malefics for 60 minus it, so the Moon takes the arc in both halves of the month (B1210), doubled.
    waxing = separation(pos["moon"].longitude, pos["sun"].longitude) / 3
    for p in SEVEN:
        value = waxing if p == "moon" or p in good else 60 - waxing
        parts[p]["paksha"] = value * 2 if p == "moon" else value

    # v. 11 Tribhaga
    for p in SEVEN:
        parts[p]["tribhaga"] = 60.0 if p == "jupiter" else 0.0
    if rise is not None and sset is not None and next_rise is not None:
        if jd_ut < sset:
            lord = ("mercury", "sun", "saturn")[min(int((jd_ut - rise) / (sset - rise) * 3), 2)]
        else:
            lord = ("moon", "venus", "mars")[min(int((jd_ut - sset) / (next_rise - sset) * 3), 2)]
        parts[lord]["tribhaga"] = 60.0

    # v. 12-14 lords of year 15, month 30, day 45, hour 60
    lords = _lords_of_time(jd_ut, offset, rise)
    for name, lord, value in zip(("abda", "masa", "vara", "hora"), lords, (15.0, 30.0, 45.0, 60.0), strict=True):
        for p in SEVEN:
            parts[p][name] = value if p == lord else 0.0

    for p in SEVEN:
        parts[p]["ayana"] = ayana(p, pos[p].declination)
    return parts


def cheshta(planet: str, longitude: float, jd_ut: float, ayanamsa: float) -> float:
    # ch. 27 v. 24-25: seeghrocha minus the average of the mean and true longitude, folded to 180, / 3
    t = (jd_ut - 2451545.0) / 36525

    def mean(name: str) -> float:
        a, b = MEAN_LONGITUDE[name]
        return (a + b * t - ayanamsa) % 360

    if planet in ("mercury", "venus"):
        madhya, seeghra = mean("sun"), mean(planet)
    else:
        madhya, seeghra = mean(planet), mean("sun")
    average = madhya + ((longitude - madhya + 180) % 360 - 180) / 2
    return separation(seeghra, average) / 3


def ishta_kashta(planet: str, parts: dict[str, float], longitudes: dict[str, float], ayanamsa: float) -> tuple:
    """(Ishta, Kashta) phala, BPHS ch. 28 v. 2-6. A ray is 1 + arc/30, so (ray - 1) x 10 is the arc / 3: Ishta is
    half the sum of the exaltation strength and the motional strength, and Kashta is 60 less Ishta."""
    if planet == "sun":  # v. 3-4: the tropical Sun advanced by three signs
        motion = separation(longitudes["sun"] + ayanamsa + 90, 0) / 3
    elif planet == "moon":  # v. 3-4: the Moon less the Sun
        motion = separation(longitudes["moon"], longitudes["sun"]) / 3
    else:
        motion = parts["cheshta"]
    ishta = (parts["uchcha"] + motion) / 2
    return ishta, 60 - ishta


def shadbala(
    jd_ut: float,
    lat: float,
    lon: float,
    offset_minutes: float,
    ayanamsa_name: str,
    positions: dict[str, BodyPosition],
    vargas: dict[str, dict[str, int]],
    asc: float,
    mc: float,
) -> dict[str, Shadbala]:
    signs = {p: vargas["D1"][p] for p in positions}
    ayanamsa = get_ephemeris().ayanamsa(jd_ut, ayanamsa_name)
    good = benefics(positions, signs)
    kala = _kala_parts(jd_ut, lat, lon, offset_minutes, positions, good)
    rows: dict[str, dict[str, float]] = {}
    for p in SEVEN:
        x = positions[p].longitude
        house = (signs[p] - vargas["D1"]["lagna"]) % 12 + 1
        parts = {
            "uchcha": uchcha(p, x),
            "saptavargaja": saptavargaja(p, vargas),
            "ojayugma": ojayugma(p, signs[p], vargas["D9"][p]),
            "kendradi": kendradi(house),
            "drekkana": drekkana(p, x % 30),
            "dig": dig(p, x, asc, mc),
            **kala[p],
            "yuddha": 0.0,
            # v. 18 gives the Sun his ayana value and the Moon her paksha value as motional strength. Both are already
            # counted inside kala bala, so, following B.V. Raman (Graha and Bhava Balas), they are not added twice.
            "cheshta": 0.0 if p in ("sun", "moon") else cheshta(p, x, jd_ut, ayanamsa),
            "naisargika": NAISARGIKA[p],
            # v. 19: a quarter of benefic aspects minus a quarter of malefic aspects
            "drik": sum(
                (1 if q in good else -1) * sputa_drishti(x - positions[q].longitude, q)
                for q in SEVEN if q != p
            ) / 4,
        }  # fmt: skip
        rows[p] = parts
    _planetary_war(rows, positions)
    return {p: _summary(p, parts) for p, parts in rows.items()}


STHANA = ("uchcha", "saptavargaja", "ojayugma", "kendradi", "drekkana")
KALA = ("natonnata", "paksha", "tribhaga", "abda", "masa", "vara", "hora", "ayana", "yuddha")


def _planetary_war(rows: dict[str, dict[str, float]], pos: dict[str, BodyPosition]) -> None:
    # ch. 27 v. 20: star planets within one degree are at war; the difference of their strengths goes from the
    # loser to the winner. The winner is the planet further north (Surya Siddhanta ch. 7).
    stars = ("mars", "mercury", "jupiter", "venus", "saturn")
    before = {p: sum(rows[p][k] for k in STHANA + ("dig",) + KALA) for p in stars}
    for i, a in enumerate(stars):
        for b in stars[i + 1 :]:
            if separation(pos[a].longitude, pos[b].longitude) < 1:
                winner, loser = (a, b) if pos[a].latitude > pos[b].latitude else (b, a)
                gap = abs(before[a] - before[b])
                rows[winner]["yuddha"] += gap
                rows[loser]["yuddha"] -= gap


def _summary(planet: str, parts: dict[str, float]) -> Shadbala:
    sthana = sum(parts[k] for k in STHANA)
    kala = sum(parts[k] for k in KALA)
    total = sthana + parts["dig"] + kala + parts["cheshta"] + parts["naisargika"] + parts["drik"]
    required = REQUIRED_RUPAS[planet]
    return Shadbala(
        sthana=sthana, dig=parts["dig"], kala=kala, cheshta=parts["cheshta"],
        naisargika=parts["naisargika"], drik=parts["drik"], total=total, rupas=total / 60,
        required=required, ratio=total / 60 / required, parts=parts,
    )  # fmt: skip
