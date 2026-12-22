import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests/golden"))

from compare import chart_for, differences, shadbala_total_differences  # noqa: E402

from engine.constants import SEVEN  # noqa: E402
from engine.ephemeris import get_ephemeris  # noqa: E402

ORACLE = sorted((ROOT / "tests/golden/oracle").glob("*.json"))
MANUAL = sorted((ROOT / "tests/golden/manual").glob("*.json"))


def test_golden_set_is_large_enough():
    assert len(ORACLE) >= 50


@pytest.mark.parametrize("path", ORACLE + MANUAL, ids=lambda p: p.stem)
def test_golden_chart(path):
    assert differences(json.loads(path.read_text())) == []


@pytest.mark.parametrize("path", ORACLE, ids=lambda p: p.stem)
def test_shadbala_is_within_classical_bounds(path):
    chart = chart_for(json.loads(path.read_text()))
    for p in SEVEN:
        s = chart.shadbala[p]
        assert 0 <= s.dig <= 60 and 0 <= s.cheshta <= 60 and 0 <= s.parts["paksha"] <= 120
        assert s.total == pytest.approx(s.sthana + s.dig + s.kala + s.cheshta + s.naisargika + s.drik)
        assert 2 < s.rupas < 15


@pytest.mark.parametrize("path", MANUAL, ids=lambda p: p.stem)  # skipped while the folder has no charts
def test_hand_verified_shadbala_totals_are_within_2_percent(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    assert shadbala_total_differences(data) == []


def test_the_shadbala_total_check_catches_a_difference_above_2_percent():
    data = json.loads(ORACLE[0].read_text())
    chart = chart_for(data)
    near = {p: chart.shadbala[p].total * 1.019 for p in SEVEN}
    assert shadbala_total_differences({"input": data["input"], "expected": {"shadbala_total": near}}) == []
    far = {**near, "mars": chart.shadbala["mars"].total * 1.03}
    found = shadbala_total_differences({"input": data["input"], "expected": {"shadbala_total": far}})
    assert len(found) == 1 and "mars" in found[0]


def _gap(a, b):
    return abs((a - b + 180) % 360 - 180)


def test_accuracy_against_swiss_ephemeris_1900_2100():
    """Change order 1: planets and ascendant within 0.01 degree, Lahiri ayanamsa within 0.001 degree."""
    eph = get_ephemeris()
    rows = json.loads((ROOT / "tests/golden/swiss.json").read_text())["rows"]
    for row in rows:
        jd = row["jd"]
        for name in row["true"]:
            body, true_node = ("rahu", True) if name == "rahu_true" else (name, False)
            for mode in ("true", "apparent"):
                got = eph.position(jd, body, "lahiri", true_node, mode == "apparent").longitude
                assert _gap(got, row[mode][name]) < 0.01, (jd, name, mode)
        asc, mc = eph.angles(jd, row["lat"], row["lon"], "lahiri")
        assert _gap(asc, row["asc"]) < 0.01 and _gap(mc, row["mc"]) < 0.01
        assert abs(eph.ayanamsa(jd, "lahiri") - row["ayanamsa"]["lahiri"]) < 0.001
        for name in ("kp", "raman", "true_chitra"):
            assert abs(eph.ayanamsa(jd, name) - row["ayanamsa"][name]) < 0.01
        for event in ("rise", "set"):
            got = eph.next_sun_event(jd, row["lat"], row["lon"], event)
            if got and row[event]:
                assert abs(got - row[event]) * 86400 < 5
