from datetime import date, time

import pytest

from engine.chart import compute_chart
from engine.karma import capacity, maturity, naisargika, personality, temper, years_of_practice
from engine.karma.personality import SECTIONS
from engine.models import BirthInput

AS_OF = date(2026, 6, 1)


def chart(accuracy="exact", day=date(1985, 3, 14)):
    return compute_chart(BirthInput(birth_date=day, birth_time=time(7, 40), latitude=18.52, longitude=73.86,
                                    utc_offset_minutes=330, time_accuracy=accuracy))  # fmt: skip


@pytest.mark.parametrize(
    "age,lord,low,high",
    [(0, "moon", 0, 1), (1, "mars", 1, 3), (3, "mercury", 3, 12), (12, "venus", 12, 32), (31, "venus", 12, 32),
     (32, "jupiter", 32, 50), (50, "sun", 50, 70), (70, "saturn", 70, 120), (125, "saturn", 70, 120)],
)  # fmt: skip
def test_naisargika(age, lord, low, high):
    assert naisargika(age) == {"lord": lord, "from_age": low, "to_age": high}


def test_maturity():
    rows = {r["planet"]: r for r in maturity(32, {"saturn", "mercury"})}
    assert rows["mercury"] == {"planet": "mercury", "age": 32, "passed": True, "weak": True}
    assert not rows["saturn"]["passed"] and rows["saturn"]["weak"]
    assert rows["ketu"]["age"] == 48 and len(rows) == 9


def test_years_of_practice():
    assert years_of_practice(None, AS_OF, AS_OF) is None
    assert years_of_practice(4, AS_OF, date(2020, 1, 1)) == 4
    assert years_of_practice(4, AS_OF, date(2029, 7, 1)) == 7


def test_capacity_shape_and_experience():
    out = capacity(chart(), AS_OF, {"years_in_field": 5, "hard_times_note": "private words"})
    assert out["resilience"]["level"] in ("high", "medium", "low")
    assert out["resilience"]["score"] == sum(i["points"] for i in out["resilience"]["indicators"])
    assert out["track"]["facts"] == {"years_in_field": 5, "has_note": True}
    assert out["experience"][0]["years_of_practice"] == 5
    assert out["experience"][-1]["years_of_practice"] > 10
    assert not out["provisional"]
    assert {x["point"] for x in out["personality_factors"]} == {"lagna", "lagna_nakshatra", "moon_sign",
                                                                "moon_nakshatra"}  # fmt: skip


@pytest.mark.parametrize(
    "track,level",
    [
        (None, "unknown"),
        ({"systems": [], "hard_times_note": ""}, "unknown"),
        ({"years_in_field": 1}, "none"),
        ({"years_in_field": 30}, "some"),
        ({"years_in_field": 12, "past_results": "good", "systems": ["savings"]}, "strong"),
        ({"years_in_field": 12, "past_results": "poor", "systems": ["savings", "mentor", "risk_limit"],
          "hard_times": "recovered_stronger"}, "some"),
    ],
)  # fmt: skip
def test_track_level(track, level):
    assert capacity(chart(), AS_OF, track)["track"]["level"] == level


def _capacity(resilience="medium", level="unknown"):
    return {"resilience": {"level": resilience, "indicators": [{"id": "moon", "points": 1},
                                                               {"id": "third_house", "points": -1}]},
            "track": {"given": level != "unknown", "level": level, "facts": {"past_results": "good"}}}  # fmt: skip


def test_temper():
    none = {"label": None, "offsets": [], "conditions": []}
    assert temper("care", _capacity()) == none
    assert temper("mixed", _capacity("high", "strong")) == none
    assert temper("care", _capacity("medium", "some")) == none
    high = temper({"verdict": "care", "score": -1}, _capacity("high"))
    assert high["label"] == "consolidate" and high["offsets"] == ["moon"] and high["conditions"]
    assert temper("care", _capacity("low", "strong"))["offsets"] == ["track.past_results"]


def test_personality():
    out = personality(chart())
    sections = [i["section"] for i in out["items"]]
    assert sections == sorted(sections, key=SECTIONS.index)
    assert {"lagna", "nakshatra", "moon", "sun_ak", "d9", "arudha", "forward"} <= set(sections)
    assert {s for s in SECTIONS if s.startswith("synthesis.") and s != "synthesis.strengths"} <= set(sections)
    for item in out["items"]:
        assert item["factors"] and item["tendency"] == (len(item["factors"]) < 2)
    assert out["missing_sources"]


def test_unknown_time():
    c = chart("unknown")
    out = capacity(c, AS_OF, None)
    assert out["provisional"] and out["experience"] == [] and out["resilience"]["level"] != "high"
    assert {i["id"] for i in out["resilience"]["indicators"]} == {"moon", "atmakaraka"}
    items = personality(c)["items"]
    assert not {"lagna", "arudha", "lagna_planets"} & {i["section"] for i in items}
    ids = [f["condition_id"] for i in items for f in i["factors"]]
    assert not [x for x in ids if ".house." in x or x.startswith("c.house")]
