"""Change order 12 C: the BPHS measures behind the planet strength."""

import json
from datetime import date, time
from pathlib import Path

import pytest

from engine.chart import compute_chart
from engine.constants import SEVEN
from engine.depth import weigh
from engine.depth.strength import aspect_value
from engine.models import BirthInput
from engine.shadbala import ishta_kashta
from engine.vimshopaka import SCHEMES, vimshopaka

GOLDEN = json.loads((Path(__file__).parents[2] / "tests" / "golden" / "strength.json").read_text())["profiles"]


def chart_of(day, clock, lat, lon, offset):
    return compute_chart(BirthInput(birth_date=date.fromisoformat(day), birth_time=time.fromisoformat(clock),
                                    latitude=lat, longitude=lon, utc_offset_minutes=offset))  # fmt: skip


@pytest.mark.parametrize("name", GOLDEN)
def test_vimshopaka_against_the_answer_key(name):
    chart = chart_of(*GOLDEN[name]["input"])
    assert [vimshopaka(p, chart.vargas) for p in SEVEN] == pytest.approx(GOLDEN[name]["vimshopaka"], abs=0.001)


def test_every_scheme_adds_to_twenty():
    assert {sum(s.values()) for s in SCHEMES.values()} == {20}


def test_ishta_and_kashta_by_hand():
    # ch. 28: exaltation strength 40 and motional strength 20 give Ishta 30, Kashta 30
    assert ishta_kashta("mars", {"uchcha": 40, "cheshta": 20}, {}, 24.0) == (30, 30)
    # Moon opposite the Sun: full motional strength. Sun: the tropical Sun at 0 is 90 degrees of kendra, 30
    assert ishta_kashta("moon", {"uchcha": 60}, {"sun": 10.0, "moon": 190.0}, 24.0) == (60, 0)
    assert ishta_kashta("sun", {"uchcha": 30}, {"sun": 336.0, "moon": 0.0}, 24.0) == (30, 30)


def test_factors_of_a_planet_and_of_a_node():
    chart = chart_of("1990-08-15", "10:30", 18.52, 73.86, 330)
    names = [f["id"].split(".")[2] for f in weigh(chart, "saturn")["factors"]]
    assert {"shadbala", "ishta", "vimshopaka", "avastha"} <= set(names) and "dignity_d1" not in names
    node = [f["id"].split(".")[2] for f in weigh(chart, "rahu")["factors"]]
    assert {"dignity_d1", "dignity_d9"} <= set(node) and not {"shadbala", "ishta", "vimshopaka"} & set(node)
    assert -1 <= aspect_value(chart, "saturn", {"jupiter", "venus"}) <= 1
    off = {"strength": {"weights": dict.fromkeys(("shadbala", "ishta", "vimshopaka", "avastha", "combust",
                                                  "aspects"), 0)}}  # fmt: skip
    assert not any(f["weight"] for f in weigh(chart, "saturn", off)["factors"] if f["id"].endswith("vimshopaka"))
