"""Write tests/golden/strength.json: Vimshopaka (sixteen divisions, BPHS ch. 7) of the four PROMPT_08 dummy profiles
from PyJHora (AGPL) divisional signs and compound relations, as a black box. Two readings of the text are set here,
where PyJHora's own function differs: the Hora of ch. 6 v. 5-6 (Sun and Moon) and one lord for Scorpio and
Aquarius (it may take Ketu or Rahu). Run only in the separate oracle virtualenv, as generate_depth.py. Nothing of
the engine is imported.

    python tests/golden/generate_strength.py
"""

import json
from importlib.metadata import version
from pathlib import Path

from jhora import const, utils
from jhora.horoscope.chart import charts, house
from jhora.panchanga import drik

HERE = Path(__file__).parent
PROFILES = json.loads((HERE / "depth.json").read_text())["profiles"]
LORDS = [2, 5, 3, 1, 0, 3, 5, 2, 4, 6, 6, 4]  # sign lords, 0 = Sun .. 6 = Saturn

const.set_node_mode(False)
drik.set_planet_list(set_rahu_ketu_as_true_nodes=False, include_western_planets=False)
drik.set_ayanamsa_mode("LAHIRI")


def vimshopaka(day: str, clock: str, lat: float, lon: float, offset: int) -> list[float]:
    jd = utils.julian_day_number(drik.Date(*map(int, day.split("-"))), (*map(int, clock.split(":")), 0))
    place = drik.Place("place", lat, lon, offset / 60)
    rasi = charts.divisional_chart(jd, place, divisional_chart_factor=1)[:10]
    relation = house._get_compound_relationships_of_planets(utils.get_house_planet_list_from_planet_positions(rasi))
    total = [0.0] * 7
    for division, full in const.shodhasa_varga_amsa_vimsopaka.items():
        positions = (charts._hora_traditional_parasara_chart(rasi) if division == 2
                     else charts.divisional_chart(jd, place, divisional_chart_factor=division))  # fmt: skip
        for planet, (sign, _) in positions[1:8]:
            share = 20 if LORDS[sign] == planet else const.vimsopaka_bala_scores[relation[planet][LORDS[sign]]]
            total[planet] += full * share / 20
    return [round(x, 3) for x in total]


if __name__ == "__main__":
    data = {
        "source": f"PyJHora {version('PyJHora')}",
        "profiles": {name: {"input": p["input"], "vimshopaka": vimshopaka(*p["input"])} for name, p in PROFILES.items()},
    }
    (HERE / "strength.json").write_text(json.dumps(data, indent=1) + "\n")
