import pytest

from engine.constants import PLANETS, SIGN_LORDS
from engine.models import Planet
from engine.positions import dignity, point
from engine.yogas import evaluate_yogas, load_rules


def make(signs: dict, lagna=0, combust=()):
    """Planets placed mid-sign; unnamed ones are spread over signs 2, 5, 8, 11."""
    out = {}
    lords = [SIGN_LORDS[(lagna + h) % 12] for h in range(12)]
    for i, name in enumerate(PLANETS):
        sign = signs.get(name, (2, 5, 8, 11)[i % 4])
        out[name] = Planet(
            id=name, **point(sign * 30 + 15), speed=1, retrograde=False, combust=name in combust,
            house=(sign - lagna) % 12 + 1, lord_of=[h + 1 for h, lord in enumerate(lords) if lord == name],
            dignity=dignity(name, sign), baladi="yuva",
        )  # fmt: skip
    return out


def found(planets, rule, lagna=0, status="present"):
    return [y for y in evaluate_yogas(planets, lagna) if y.id == rule and y.status == status]


def test_every_rule_reports_and_has_a_source():
    result = evaluate_yogas(make({}), 0)
    assert {r["id"] for r in load_rules()} == {y.id for y in result}
    assert all(y.source for y in result)


def test_mahapurusha_and_gajakesari():
    planets = make({"jupiter": 3, "moon": 0})
    assert found(planets, "hamsa")[0].detail == "lagna+moon"
    assert found(planets, "gajakesari")
    assert found(make({"jupiter": 9, "moon": 0}), "gajakesari", status="cancelled")


def test_conjunctions():
    assert found(make({"sun": 1, "mercury": 1}), "budha_aditya")
    assert found(make({"sun": 1, "mercury": 1}, combust=("mercury",)), "budha_aditya", status="cancelled")
    assert found(make({"moon": 1, "mars": 1}), "chandra_mangala")
    assert found(make({"moon": 1, "mars": 4}), "chandra_mangala", status="absent")


def test_exchange_types():
    maha = found(make({"mars": 1, "venus": 0}), "parivartana")  # lords of 1 and 2
    assert maha and maha[0].detail == "maha"
    # Aries lagna: Mars (1) and Mercury (6) exchange -> dainya
    assert any(y.detail == "dainya" for y in found(make({"mars": 5, "mercury": 0}), "parivartana"))
    assert any(y.detail == "khala" for y in found(make({"mars": 2, "mercury": 0}), "parivartana"))


def test_raja_and_dhana():
    assert found(make({"moon": 4, "sun": 4}), "raja_kendra_trikona")  # lords of 4 and 5 together
    assert found(make({"venus": 10, "saturn": 10}), "dhana")
    yogakaraka = found(make({}, lagna=1), "raja_kendra_trikona", lagna=1)  # Saturn rules 9 and 10 for Taurus
    assert any(y.planets == ["saturn"] for y in yogakaraka)


def test_neecha_bhanga_and_vipareeta():
    assert found(make({"sun": 6, "venus": 0}), "neecha_bhanga")[0].detail == "dispositor"
    assert found(
        make({"mercury": 11, "jupiter": 2, "venus": 2, "moon": 0, "mars": 0}), "neecha_bhanga", status="absent"
    )
    assert found(make({"mercury": 7}), "vipareeta_raja")[0].detail  # lord of 6 in 8


@pytest.mark.parametrize(
    ("others", "status"),
    [({"mars": 4, "mercury": 4, "jupiter": 4, "venus": 4, "saturn": 4}, "present"), ({"mars": 3}, "cancelled")],
)
def test_kemadruma(others, status):
    base = {"moon": 0, "mars": 4, "mercury": 4, "jupiter": 4, "venus": 4, "saturn": 4}
    assert found(make({**base, **others}, lagna=2), "kemadruma", lagna=2, status=status)
    assert found(make({**base, "mars": 1}, lagna=2), "kemadruma", lagna=2, status="absent")
