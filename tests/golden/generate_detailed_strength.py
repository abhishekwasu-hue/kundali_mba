"""Write tests/golden/detailed_strength.json: maitri, sputa drishti, Sripati house middles, bhava dig bala, prastara
and the shodhanas of the four PROMPT_08 dummy profiles from PyJHora (AGPL), as a black box. Set here: the lagna and
the nodes do not count as occupants in ekadhipatya, and the Rasimana table with Virgo 6 (the one printed in ch. 69).
Nothing of the engine is imported. Run only in the oracle virtualenv:

    /opt/k/oracle/bin/python tests/golden/generate_detailed_strength.py
"""

import json
from importlib.metadata import version
from pathlib import Path

from jhora import const, utils
from jhora.horoscope.chart import ashtakavarga, charts, house, strength
from jhora.panchanga import drik

HERE = Path(__file__).parent
PROFILES = json.loads((HERE / "depth.json").read_text())["profiles"]

const.set_node_mode(False)
drik.set_planet_list(set_rahu_ketu_as_true_nodes=False, include_western_planets=False)
drik.set_ayanamsa_mode("LAHIRI")

SPUTA = getattr(strength, "__drik_bala_calc_1")


def profile(day: str, clock: str, lat: float, lon: float, offset: int) -> dict:
    jd = utils.julian_day_number(drik.Date(*map(int, day.split("-"))), (*map(int, clock.split(":")), 0))
    place = drik.Place("place", lat, lon, offset / 60)
    rasi = charts.divisional_chart(jd, place, divisional_chart_factor=1)[:10]
    cells = utils.get_house_planet_list_from_planet_positions(rasi)
    longitudes = [sign * 30 + degree for _, (sign, degree) in rasi[1:8]]
    compound = house._get_compound_relationships_of_planets(cells)
    bav, _, prastara = ashtakavarga.get_ashtaka_varga(cells)
    trikona = ashtakavarga._trikona_sodhana([row[:] for row in bav])
    seven = ["/".join(x for x in cell.split("/") if x not in ("L", "7", "8")) for cell in cells]
    eka = ashtakavarga._ekadhipatya_sodhana(trikona, seven)
    pinda = ashtakavarga._sodhya_pindas(eka, seven, rasimana_option=const.RASIMANA_MULTIPLIER_OPTION.RASIMANA_PVR)
    return {
        "input": [day, clock, lat, lon, offset],
        "signs": [sign for _, (sign, _) in rasi[1:8]],
        # 0 great enemy .. 4 great friend
        "compound": [[compound[p][q] if p != q else None for q in range(7)] for p in range(7)],
        # value of the aspect of planet p (row) on planet q
        "drishti": [[round(SPUTA((longitudes[q] - longitudes[p]) % 360, p, q), 3) for q in range(7)] for p in range(7)],
        "cusps": [round(x % 360, 4) for x in drik.bhaava_madhya(jd, place, bhava_method=2)[:12]],
        "bhava_dig": strength._bhava_dig_bala(jd, place),
        # [planet][contributor][sign], contributors Sun..Saturn then lagna
        "prastara": [[prastara[p][c] for c in range(8)] for p in range(7)],
        "trikona": [list(map(int, row)) for row in trikona[:7]],
        "ekadhipatya": [list(map(int, row)) for row in eka[:7]],
        "rasi_pinda": [int(x) for x in pinda[0][:7]],
        "graha_pinda": [int(x) for x in pinda[1][:7]],
    }


if __name__ == "__main__":
    data = {
        "source": f"PyJHora {version('PyJHora')}",
        "profiles": {name: profile(*p["input"]) for name, p in PROFILES.items()},
    }
    (HERE / "detailed_strength.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")
