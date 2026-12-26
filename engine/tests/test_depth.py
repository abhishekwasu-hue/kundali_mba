"""Change order 11: conditions, rules, strength and the shape of the depth output over the regression set."""

from datetime import date, time

import pytest
import yaml

from engine.chart import compute_chart
from engine.depth import compute_depth, load_settings, matches, rules, weigh
from engine.depth.ingress import stays
from engine.depth.past import candidate_charts, rank_candidates
from engine.models import BirthInput
from engine.transits import sign_periods
from tests.regression_set import cases

KEYS = {"as_of", "provisional", "strength", "houses", "antardashas", "pratyantars", "nakshatra", "jaimini",
        "avasthas", "timeline", "past_periods"}  # fmt: skip
AS_OF = date(2026, 12, 24)


def check(chart, as_of) -> None:
    depth = compute_depth(chart, as_of)
    assert set(depth) == KEYS
    assert [h["house"] for h in depth["houses"]] == list(range(1, 13))
    assert {s["verdict"] for s in depth["strength"].values()} <= {"strong", "moderate", "mild"}
    items = [*depth["houses"], *depth["antardashas"], *depth["pratyantars"], *depth["avasthas"], *depth["timeline"],
             *depth["past_periods"], depth["nakshatra"]["moon"], *depth["jaimini"]["karakas"],
             *depth["jaimini"]["points"].values()]  # fmt: skip
    for item in items:
        assert item["condition_ids"] and isinstance(item["rule_ids"], list)
        assert all(x.startswith("c.") for x in item["condition_ids"])
    rows = depth["antardashas"]
    assert any(r["status"] == "current" for r in rows)
    assert all(a["end"] == b["start"] for a, b in zip(rows, rows[1:], strict=False))
    assert depth["pratyantars"][0]["start"] <= as_of < depth["pratyantars"][0]["end"]
    years = depth["timeline"]
    assert len(years) == 10 and years[0]["start"] == as_of
    for year in years:
        assert year["dashas"] and year["key_theme"]
        if year["end"].year < 2149:  # past the ephemeris no transit is known
            assert year["jupiter"] and year["saturn"]
    born = chart.birth.birth_date
    assert all(born <= p["start"] < p["end"] <= as_of for p in depth["past_periods"])
    assert len(depth["past_periods"]) <= load_settings()["past"]["max_items"]
    if chart.time_dependent:
        assert set(depth["jaimini"]["points"]) == {"karakamsha"}
        assert not any("from_lagna" in c for r in rows for c in r["condition_ids"])


def test_regression_set_over_three_hundred_births():
    everything = cases()
    assert sum(c["group"] not in ("dummy", "golden") for c in everything) >= 300
    assert {"dummy", "golden", "high_latitude", "unknown_time"} <= {c["group"] for c in everything}
    for case in everything:
        try:
            check(compute_chart(BirthInput(**case["birth"])), case["as_of"])
        except Exception as error:
            raise AssertionError(case["id"]) from error


@pytest.fixture(scope="module")
def chart():
    return compute_chart(BirthInput(birth_date=date(1990, 8, 15), birth_time=time(10, 30), latitude=18.52,
                                    longitude=73.86, utc_offset_minutes=330))  # fmt: skip


def test_matches():
    facts = {"ad": "venus", "ad_rules_house": [2, 7], "ad_combust": False}
    assert matches({}, facts)
    assert matches({"ad": ["sun", "venus"], "ad_rules_house": [7, 8], "ad_combust": False}, facts)
    assert not matches({"ad_combust": True}, facts)
    assert not matches({"ad_house_from_lagna": [1]}, facts)


def test_rules_are_read_and_absent_files_are_fine(chart, tmp_path, monkeypatch):
    def write(name, records):
        (tmp_path / f"{name}.yaml").write_text(yaml.safe_dump(records), encoding="utf-8")

    monkeypatch.setattr(rules, "ROOT", tmp_path)
    bare = compute_depth(chart, AS_OF)
    assert all(not h["rule_ids"] for h in bare["houses"])
    lord_house = f"{bare['houses'][0]['lord']['house']:02d}"
    now = next(r for r in bare["antardashas"] if r["status"] == "current")
    pd = bare["pratyantars"][0]
    write("bhava_lords", [{"id": f"bl.01.{lord_house}", "when": {"lord_of": 1, "in_house": int(lord_house)}}])
    # `when: {}` is the general result of the combination named by the id
    write("antardasha", [{"id": f"ad.{now['md']}.{now['ad']}.1", "when": {}, "polarity": "good", "themes": ["x"]},
                         {"id": f"ad.{now['md']}.{now['ad']}.2", "when": {}, "polarity": "care"}])  # fmt: skip
    write("pratyantar", [{"id": f"pd.{pd['ad']}.{pd['pd']}", "when": {}, "polarity": "good"}])
    rules.clear()
    depth = compute_depth(chart, AS_OF)
    assert depth["houses"][0]["rule_ids"] == [f"bl.01.{lord_house}"]
    row = next(r for r in depth["antardashas"] if r["status"] == "current")
    assert len(row["rule_ids"]) == 2 and row["themes"] == ["x"] and row["conflict"]
    assert all(not r["rule_ids"] for r in depth["antardashas"] if r is not row)
    assert depth["pratyantars"][0]["rule_ids"] == [f"pd.{pd['ad']}.{pd['pd']}"]
    assert rules.get(f"bl.01.{lord_house}")
    rules.clear()


def test_strength_is_one_function_with_settings(chart):
    base = weigh(chart, "saturn")
    assert base["score"] == pytest.approx(sum(f["weight"] for f in base["factors"]))
    assert weigh(chart, "saturn", {"strength": {"strong_min": -99}})["verdict"] == "strong"
    assert compute_depth(chart, AS_OF)["strength"]["saturn"] == base
    assert not [f for f in weigh(chart, "rahu")["factors"] if f["id"].endswith("shadbala")]


def test_karaka_ties_are_flagged(chart):
    wide = compute_depth(chart, AS_OF, {"karaka_tie_degrees": 30})["jaimini"]
    assert len(wide["time_sensitive"]) == 7
    assert any(c.endswith(".tie") for c in wide["karakas"][0]["condition_ids"])


@pytest.mark.parametrize("planet", ["jupiter", "saturn"])
def test_cached_stays_agree_with_sign_periods(chart, planet):
    a = stays(planet, date(2025, 1, 1), date(2040, 1, 1), chart.settings.ayanamsa, 330)
    b = sign_periods(planet, date(2025, 1, 1), date(2040, 1, 1), chart.settings, 330)
    assert [s.sign for s in a] == [s.sign for s in b]
    for x, y in zip(a[1:-1], b[1:-1], strict=True):
        assert abs((x.start - y.start).days) <= 1 and abs((x.end - y.end).days) <= 1


def test_windows_are_placed_in_their_years(chart):
    window = {"subject": "career", "kind": "support", "start": date(2028, 1, 1), "end": date(2028, 6, 1)}
    years = compute_depth(chart, AS_OF, windows=[window])["timeline"]
    assert [y["year"] for y in years if y["windows"]] == [2]


def test_candidates_are_ranked_only_when_flagged_and_never_change_the_time(chart):
    past = compute_depth(chart, AS_OF)["past_periods"]
    answers = [{**p, "happened": True} for p in past]
    assert rank_candidates(chart, answers)["ranking"] == []  # an exact time well inside its sign
    doubtful = chart.model_copy(update={"time_sensitive": ["d9_lagna"]})
    out = rank_candidates(doubtful, answers)
    scores = [r["score"] for r in out["ranking"]]
    assert scores == sorted(scores, reverse=True) and len(scores) == len(candidate_charts(doubtful))
    assert doubtful.birth.birth_time == time(10, 30)
    assert rank_candidates(doubtful, answers[:1])["available"] == []
