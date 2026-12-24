"""Ayadi shadvarga: seven values from the length and breadth, and a search for dimensions that pass the checks."""

import math

from engine.constants import NAKSHATRAS
from engine.vastu.library import load_library

FEET = {"ft": 30.48, "feet": 30.48}
METRES = {"m": 100.0, "metres": 100.0, "meter": 100.0, "metre": 100.0, "meters": 100.0}
SEARCH = 0.10  # dimension search: this share on either side
MAX_FOUND = 20
MAX_LENGTH = 10_000  # traditional units; keeps the search small


def _round(value: float) -> int:
    """To the nearest whole unit, halves upwards."""
    return math.floor(value + 0.5)


def _units(data: dict, unit: str, traditional: str) -> tuple[str, float]:
    """(traditional unit of the count, traditional units per input unit)."""
    units = data["units"]["units"]
    if unit in units:
        return unit, 1.0
    cm = FEET.get(unit) or METRES.get(unit)
    if cm is None or traditional not in units:
        raise ValueError(f"unknown unit {unit!r}")
    hasta_cm = data["units"]["length"]["hasta_cm"] * units[traditional]["angula"] / units["hasta"]["angula"]
    return traditional, cm / hasta_cm


def _star(nakshatra) -> int:
    """1 (Ashwini) to 27, from the number or the engine's id."""
    if isinstance(nakshatra, str):
        if nakshatra not in NAKSHATRAS:
            raise ValueError(f"unknown nakshatra {nakshatra!r}")
        return NAKSHATRAS.index(nakshatra) + 1
    if not 1 <= int(nakshatra) <= 27:
        raise ValueError("the nakshatra is 1 to 27")
    return int(nakshatra)


def _values(data: dict, length: int, breadth: int, nakshatra) -> dict:
    base = {"length": length, "breadth": breadth, "perimeter": 2 * (length + breadth)}
    values = {}
    for name, spec in data["values"].items():
        value = (base[spec["base"]] * spec["multiply"]) % spec["cycle"] or spec["cycle"]
        row = spec["remainders"][value]
        values[name] = {
            "value": value,
            "name_key": row.get("text_id", spec["text_id"]),
            "favourable": row["favourable"],
            "label": spec["name"],
            "names": row["name"],
        }
        if "zone" in row:
            values[name]["zone"] = row["zone"]
    relation = None
    if nakshatra is not None:
        rule = data["rules"]["janma_nakshatra"]
        birth, house = _star(nakshatra), values["riksha"]["value"]
        tara = (house - birth) % 27 % 9 + 1
        band = next(b for b in ("favourable", "neutral", "needs_attention") if tara in rule[b])
        relation = {
            "tara": tara,
            "name": rule["names"][tara - 1],
            "band": band,
            "favourable": {"favourable": True, "neutral": None, "needs_attention": False}[band],
            "house_star": house,
            "birth_star": birth,
            "rule_id": rule["rule_ids"][("favourable", "neutral", "needs_attention").index(band)],
        }
    gain = values["aya"]["value"] > values["vyaya"]["value"]
    checks = [gain, *(values[n]["favourable"] for n in ("yoni", "vara", "tithi", "amsha"))]
    return {
        "values": values,
        # length means the longer side; the sums change when the two are swapped
        "length_shorter": length < breadth,
        "aya_gt_vyaya": gain,
        "nakshatra_relation": relation,
        "all_favourable": all(checks) and (relation is None or relation["band"] != "needs_attention"),
        "rule_ids": [
            data["rules"]["aya_vyaya"]["rule_ids"][0 if gain else 1],
            data["rules"]["yoni"]["rule_ids"][0 if values["yoni"]["favourable"] else 1],
            *([relation["rule_id"]] if relation else []),
        ],
    }


def _counted(length: float, breadth: float, unit: str, traditional_unit: str):
    data = load_library().ayadi
    traditional, factor = _units(data, unit, traditional_unit)
    if not (math.isfinite(length) and math.isfinite(breadth) and length > 0 and breadth > 0):
        raise ValueError("length and breadth must be positive")
    size = _round(length * factor), _round(breadth * factor)
    if not all(1 <= s <= MAX_LENGTH for s in size):
        raise ValueError(f"length and breadth must be 1 to {MAX_LENGTH} {traditional}")
    return data, traditional, factor, size


def ayadi(length: float, breadth: float, unit: str, *, nakshatra=None, traditional_unit: str = "hasta") -> dict:
    """`unit` is a traditional unit, `ft` or `m`; the latter are counted as whole `traditional_unit`s."""
    data, traditional, _, (long, wide) = _counted(length, breadth, unit, traditional_unit)
    return {
        **_values(data, long, wide, nakshatra),
        "base": {"length": long, "breadth": wide, "perimeter": 2 * (long + wide), "unit": traditional},
        "unit": unit,
    }


def find_dimensions(
    length: float, breadth: float, unit: str, *, nakshatra=None, traditional_unit: str = "hasta"
) -> list[dict]:
    """Sizes within 10% (whole traditional units) that pass every check; a good birth star first, then the closest."""
    data, traditional, factor, _ = _counted(length, breadth, unit, traditional_unit)

    def steps(value: float) -> range:
        middle = value * factor
        return range(max(1, math.ceil(middle * (1 - SEARCH) - 1e-9)), math.floor(middle * (1 + SEARCH) + 1e-9) + 1)

    found = []
    for long in steps(length):
        for wide in steps(breadth):
            result = _values(data, long, wide, nakshatra)
            if not result["all_favourable"]:
                continue
            here = (round(long / factor, 2), round(wide / factor, 2))
            off = abs(long / factor - length) / length + abs(wide / factor - breadth) / breadth
            found.append(
                (
                    (bool(result["nakshatra_relation"]) and result["nakshatra_relation"]["band"] != "favourable", off),
                    {
                        "length": here[0],
                        "breadth": here[1],
                        "unit": unit,
                        "base": {"length": long, "breadth": wide, "perimeter": 2 * (long + wide), "unit": traditional},
                        **result,
                    },
                )
            )
    return [row for _, row in sorted(found, key=lambda f: f[0])][:MAX_FOUND]
