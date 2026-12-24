from datetime import date

from engine import BirthInput, compute_chart
from engine.constants import NAKSHATRAS
from engine.manglik import BASIS, manglik, manglik_from_signs, manglik_match
from engine.matching import (
    GANA_POINTS,
    NAKSHATRA_GANA,
    NAKSHATRA_YONI,
    VASHYA_POINTS,
    YONI_POINTS,
    YONIS,
    MoonPosition,
    ashtakoota,
    maitri_points,
    match_charts,
    nadi_of,
    tara_points,
    vashya,
)


def moon(nakshatra: str, pada: int = 1) -> MoonPosition:
    return MoonPosition.from_longitude((NAKSHATRAS.index(nakshatra) + (pada - 0.5) / 4) * 360 / 27)


def test_yoni_table_is_symmetric_with_seven_enemy_pairs():
    assert all(YONI_POINTS[i][j] == YONI_POINTS[j][i] for i in range(14) for j in range(14))
    assert all(YONI_POINTS[i][i] == 4 for i in range(14))
    enemies = {frozenset((YONIS[i], YONIS[j])) for i in range(14) for j in range(14) if YONI_POINTS[i][j] == 0}
    pairs = "horse-buffalo elephant-lion sheep-monkey serpent-mongoose dog-deer cat-rat cow-tiger"
    assert enemies == {frozenset(p.split("-")) for p in pairs.split()}
    assert len(NAKSHATRA_YONI) == 27 and set(NAKSHATRA_YONI) == set(YONIS)


def test_group_tables():
    assert [NAKSHATRA_GANA.count(g) for g in ("deva", "manushya", "rakshasa")] == [9, 9, 9]
    assert len(GANA_POINTS) == 9
    assert [nadi_of(i) for i in range(7)] == ["adi", "madhya", "antya", "antya", "madhya", "adi", "adi"]
    assert [sum(nadi_of(i) == n for i in range(27)) for n in ("adi", "madhya", "antya")] == [9, 9, 9]
    assert all(VASHYA_POINTS[i][i] == 2 for i in range(5))
    assert vashya(MoonPosition.from_longitude(254)) == "manava"
    assert vashya(MoonPosition.from_longitude(256)) == "chatushpada"


def test_tara_and_maitri():
    assert tara_points(0, 0) == 3
    # Ashwini to Krittika is the 3rd tara (bad); Krittika back to Ashwini is the 26th, the 8th of its nine (good).
    assert tara_points(2, 0) == 1.5
    assert maitri_points("sun", "moon") == 5
    assert maitri_points("moon", "mercury") == 1  # friend one way, enemy the other
    assert maitri_points("sun", "venus") == 0
    assert maitri_points("mars", "saturn") == 0.5  # Mars neutral, Saturn enemy
    assert maitri_points("jupiter", "saturn") == 3


def test_hand_checked_match():
    # Groom Ashwini (Aries), bride Bharani (Aries).
    result = ashtakoota(moon("ashwini"), moon("bharani"))
    points = {k.id: k.points for k in result.kootas}
    assert points == {
        "varna": 1, "vashya": 2, "tara": 3, "yoni": 2,
        "graha_maitri": 5, "gana": 5, "bhakoot": 7, "nadi": 8,
    }  # fmt: skip
    assert result.total == 33 and result.band == "very_good"
    assert sum(k.maximum for k in result.kootas) == 36
    assert not any(c.isdigit() for k in result.kootas for c in k.basis)


def test_nadi_exceptions():
    assert ashtakoota(moon("rohini"), moon("rohini")).nadi.active
    padas = ashtakoota(moon("rohini", 1), moon("rohini", 2))
    assert padas.nadi.present and padas.nadi.cancelled_by == ["same_nakshatra_different_pada"]
    assert padas.total == sum(k.points for k in padas.kootas) and padas.kootas[-1].points == 0
    assert ashtakoota(moon("krittika", 1), moon("krittika", 2)).nadi.cancelled_by == ["same_nakshatra_different_sign"]
    # Ashwini and Ardra are both adi but in different signs: no exception.
    assert ashtakoota(moon("ashwini"), moon("ardra")).nadi.active
    # Krittika (Taurus) and Rohini are both antya, same sign.
    assert ashtakoota(moon("krittika", 3), moon("rohini")).nadi.cancelled_by == ["same_sign_different_nakshatra"]


def test_bhakoot():
    def sign(n):
        return MoonPosition.from_longitude(n * 30 + 5)

    assert ashtakoota(sign(0), sign(1)).bhakoot.active  # 2/12, Venus and Mars
    assert ashtakoota(sign(0), sign(7)).bhakoot.cancelled_by == ["same_sign_lord"]
    assert ashtakoota(sign(4), sign(8)).bhakoot.cancelled_by == ["sign_lords_friends"]  # 5/9 Sun and Jupiter
    assert ashtakoota(sign(3), sign(7)).bhakoot.active  # 5/9 Moon and Mars are not mutual friends
    assert not ashtakoota(sign(0), sign(6)).bhakoot.present


SIGNS = {"mars": 6, "moon": 2, "venus": 2, "jupiter": 1}  # Mars in Libra, Jupiter in Taurus


def test_manglik_houses_and_cancellations():
    assert manglik_from_signs(SIGNS, lagna_sign=0).status == "present"  # 7th from lagna
    assert manglik_from_signs(SIGNS, lagna_sign=4).status == "absent"  # 3rd from lagna, 5th from Moon and Venus
    own = manglik_from_signs({**SIGNS, "mars": 7}, lagna_sign=7)
    assert own.status == "cancelled" and "mars_own_sign" in own.references[0].cancelled_by
    aspect = manglik_from_signs({**SIGNS, "jupiter": 10}, lagna_sign=0)
    assert aspect.references[0].cancelled_by == ["jupiter_aspect"]
    # 12th in Libra is a listed exception.
    assert "house_sign_exception" in manglik_from_signs(SIGNS, lagna_sign=7).references[0].cancelled_by
    assert [r.reference for r in manglik_from_signs(SIGNS, None).references] == ["moon", "venus"]
    assert set(BASIS) == {"dosha", "cancellation"}


def test_pair_and_charts():
    has, none = manglik_from_signs(SIGNS, 0), manglik_from_signs(SIGNS, 4)
    assert manglik_match(has, has).status == "balanced"
    assert manglik_match(has, none).status == "one_sided"
    assert manglik_match(none, none).status == "none"
    place = {"latitude": 18.52, "longitude": 73.86}
    a = compute_chart(BirthInput(birth_date=date(1989, 3, 23), birth_time="07:45", **place))
    b = compute_chart(BirthInput(birth_date=date(1991, 8, 2), time_accuracy="unknown", **place))
    assert 0 <= match_charts(a, b).total <= 36
    assert [r.reference for r in manglik(a).references] == ["lagna", "moon", "venus"]
    assert len(manglik(b).references) == 2


def test_gana_points_by_groom_and_bride():
    """The published sheet: a little less when the gentler gana is the bride's (research B40)."""
    want = {("deva", "manushya"): 5, ("manushya", "deva"): 6, ("deva", "rakshasa"): 1, ("rakshasa", "deva"): 0}
    assert {pair: GANA_POINTS[pair] for pair in want} == want
