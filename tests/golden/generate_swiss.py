"""Write tests/golden/swiss.json: Swiss Ephemeris (AGPL) reference values for 1900-2100. Run only in the oracle
virtualenv: SE_EPHE_PATH=<folder with *.se1> python tests/golden/generate_swiss.py"""

import json
import os
import random
from pathlib import Path

import swisseph as swe

HERE = Path(__file__).parent
BODIES = {
    "sun": swe.SUN,
    "moon": swe.MOON,
    "mars": swe.MARS,
    "mercury": swe.MERCURY,
    "jupiter": swe.JUPITER,
    "venus": swe.VENUS,
    "saturn": swe.SATURN,
    "rahu": swe.MEAN_NODE,
    "rahu_true": swe.TRUE_NODE,
}
AYANAMSAS = {
    "lahiri": swe.SIDM_LAHIRI,
    "kp": swe.SIDM_KRISHNAMURTI,
    "raman": swe.SIDM_RAMAN,
    "true_chitra": swe.SIDM_TRUE_CITRA,
}


def main() -> None:
    swe.set_ephe_path(os.environ.get("SE_EPHE_PATH", ""))
    rng = random.Random(20261222)
    rows = []
    for i in range(200):
        year = 1900 + i
        jd = swe.julday(year, rng.randint(1, 12), rng.randint(1, 28), rng.uniform(0, 24))
        lat, lon = rng.uniform(-45, 60), rng.uniform(-125, 150)
        swe.set_sid_mode(swe.SIDM_LAHIRI)
        base = swe.FLG_SWIEPH | swe.FLG_SIDEREAL
        row = {"jd": jd, "lat": lat, "lon": lon, "true": {}, "apparent": {}}
        for name, code in BODIES.items():
            row["true"][name] = swe.calc_ut(jd, code, base | swe.FLG_TRUEPOS)[0][0]
            row["apparent"][name] = swe.calc_ut(jd, code, base)[0][0]
        _, ascmc = swe.houses_ex(jd, lat, lon, b"O", base)
        row["asc"], row["mc"] = ascmc[0], ascmc[1]
        row["ayanamsa"] = {}
        for name, mode in AYANAMSAS.items():
            swe.set_sid_mode(mode)
            row["ayanamsa"][name] = swe.get_ayanamsa_ex_ut(jd, swe.FLG_SWIEPH | swe.FLG_NONUT)[1]
        for event, kind in (("rise", swe.CALC_RISE), ("set", swe.CALC_SET)):
            code, times = swe.rise_trans(
                jd, swe.SUN, kind | swe.BIT_HINDU_RISING, (lon, lat, 0.0), 0, 0, swe.FLG_SWIEPH
            )
            row[event] = times[0] if code == 0 else None
        rows.append(row)
    (HERE / "swiss.json").write_text(json.dumps({"source": f"Swiss Ephemeris {swe.version}", "rows": rows}) + "\n")
    print(len(rows), "moments written")


if __name__ == "__main__":
    main()
