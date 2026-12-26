"""Change order 13: the career engine against the oracle answer keys, its condition vocabulary and its properties.
The rule records here are made-up test combinations (engine/tests/fixtures/rules_career), not classical statements."""

import json
from datetime import date, time
from pathlib import Path

import pytest

from engine.career import MARKET_TRADING_DOMAINS, compute_career, problems, project, rules, settings, verdict
from engine.career.validate import rule_problems
from engine.chart import compute_chart
from engine.models import BirthInput
from tests.regression_set import cases

FIXTURES = Path(__file__).parent / "fixtures" / "rules_career"
GOLDEN = json.loads((Path(__file__).resolve().parents[2] / "tests" / "golden" / "career.json").read_text())["profiles"]
AS_OF = date(2026, 12, 24)


def _chart(day: str, clock: str, lat: float, lon: float, offset: int, accuracy: str = "exact"):
    return compute_chart(BirthInput(birth_date=date.fromisoformat(day), birth_time=time.fromisoformat(clock),
                                    latitude=lat, longitude=lon, utc_offset_minutes=offset,
                                    time_accuracy=accuracy))  # fmt: skip


def _hits(result: dict) -> set[str]:
    return {h["rule_id"] for d in result["domains"].values() for k in ("supporting", "weakening", "cancelled")
            for h in d[k] if h["rule_id"]}  # fmt: skip


@pytest.mark.parametrize("name", sorted(GOLDEN))
def test_golden(name):
    key = GOLDEN[name]
    result = compute_career(_chart(*key["input"]), AS_OF, rules_root=FIXTURES)
    assert {m["from"]: {"tenth_lord": m["tenth_lord"], "planet": m["planet"]}
            for m in result["livelihood"]["methods"]} == key["livelihood"]  # fmt: skip
    assert (result["karakamsha"]["atmakaraka"], result["karakamsha"]["sign"]) == (key["atmakaraka"], key["karakamsha"])
    assert {k: result["arudha"]["padas"][k] for k in key["padas"]} == key["padas"]
    assert {c["planet"]: c["kind"] for c in result["varga_conflicts"]} == key["varga_conflicts"]
    assert {p: s["war"] for p, s in result["planets"].items() if s["war"]} == key["war"]
    assert {p: result["functional"][p]["role"] for p in key["functional"]} == key["functional"]
    assert result["tenth_sign"]["sign"] in key["tenth_sign_one_of"]
    assert _hits(result) - {"cr.fx.1.8", *key["not_compared"]} == set(key["rule_hits"])
    assert result["unverified_rule_ids"] == ["cr.fx.9.1"]
    assert problems(result) == []


def check(result: dict, chart) -> None:
    assert problems(result) == []
    assert set(result["domains"]) == set(settings()["domains"])
    for domain in result["domains"].values():
        assert {"supporting", "weakening", "partly", "top_supporting", "top_weakening", "contrarian"} <= set(domain)
        met = {h["rule_id"] for h in domain["supporting"] + domain["weakening"]}
        assert not met & {h["rule_id"] for h in domain["partly"]}
        heavy = [h for h in domain["weakening"] if h["weight"] >= 3]
        assert not (heavy and domain["verdict"] == "strong")
        assert len(domain["contrarian"]["weakening"]) == len(domain["weakening"])
    conflicted = {c["planet"]: c for c in result["varga_conflicts"]}
    assert result["dasha"]
    for period in result["dasha"]:
        for planet in (period["md"], period["ad"]):
            if planet in conflicted:
                assert set(conflicted[planet]["condition_ids"]) <= set(period["condition_ids"])
    assert sorted(r["option"] for r in result["comparison"]["ranked"]) == ["business", "farming", "job", "trade"]
    for window in result["windows"]:
        assert window["antardashas"] and window["method"] == "double_transit_modern_kn_rao"
    assert result["provisional"] == chart.time_dependent
    if chart.time_dependent:
        assert result["arudha"] is None and not result["windows"] and not result["damage"]


@pytest.mark.parametrize("case", cases(40), ids=lambda c: c["id"])
def test_properties(case):
    chart = compute_chart(BirthInput(**case["birth"]))
    for root in (FIXTURES, None):
        check(compute_career(chart, case["as_of"], rules_root=root), chart)


def test_missing_rules_give_no_rules(tmp_path):
    result = compute_career(_chart(*GOLDEN["rohan"]["input"]), AS_OF, rules_root=tmp_path / "none")
    assert not _hits(result) and problems(result) == []


def _hit(weight: int, rule_id: str) -> dict:
    return {"rule_id": rule_id, "weight": weight, "condition_ids": [rule_id], "unmet_condition_ids": []}


def test_weight_three_weakening_is_never_strong():
    out = verdict.judge(9.0, [_hit(3, "a"), _hit(3, "b")], [_hit(3, "c")], [], settings())
    assert out["verdict"] == "moderate_good" and out["capped"] and out["contrarian"]["must_mention"] == ["c"]


def test_strong_gains_and_weak_retention_stay_apart():
    cfg = settings()
    gain = verdict.judge(3.5, [_hit(3, "a")], [], [], cfg)
    keep = verdict.judge(-0.5, [], [_hit(3, "b")], [], cfg)
    assert (gain["verdict"], keep["verdict"]) == ("strong", "weak")


def test_partly_met_and_unknown_conditions():
    chart = _chart(*GOLDEN["rohan"]["input"])
    facts = rules.Facts(chart, {"jupiter"}, {}, None, set())
    owner_house = chart.planets[chart.houses[10].lord].house
    one = {"id": "x", "when": {"house": 11, "lord_in": owner_house, "sav_at_least": 99}}
    assert rules.unknown_keys([{"id": "y", "when": {"any": [{"house": 1, "bogus": 2}]}}]) == {"y": ["bogus"]}
    assert rules.evaluate(one, facts)[0] == "partly"
    assert rules.evaluate({"id": "x", "when": {"house": 11, "lord_in": owner_house}}, facts)[0] == "met"
    unknown = {"id": "x", "when": {"house": 11, "lord_in": owner_house, "no_such_key": 1}}
    assert rules.evaluate(unknown, facts)[0] == "not"
    assert rules.evaluate({"id": "x", "when": {"tenth_sign": 1}}, facts)[0] == "not"


def test_unknown_time_applies_no_house_rule():
    result = compute_career(_chart("1990-08-15", "12:00", 18.5204, 73.8567, 330, "unknown"), AS_OF,
                            rules_root=FIXTURES)  # fmt: skip
    assert not _hits(result) & {f"cr.fx.1.{n}" for n in (1, 2, 3, 4, 5, 13, 14)}
    assert result["trade"]["house"] is None and [m["from"] for m in result["livelihood"]["methods"]] == ["moon", "sun"]


def test_experience_shortens_preparation():
    chart = _chart(*GOLDEN["rohan"]["input"])
    fresh = compute_career(chart, AS_OF)["phases"]
    seasoned = compute_career(chart, AS_OF, experience_years=10)["phases"]
    assert seasoned["shortened"] and not fresh["shortened"]
    assert seasoned["results"]["start"] <= fresh["results"]["start"]


def test_market_trading_is_read_as_trade():
    result = compute_career(_chart(*GOLDEN["rohan"]["input"]), AS_OF)
    assert set(MARKET_TRADING_DOMAINS) <= set(result["domains"])
    assert all(5 not in d["houses"] for n, d in settings()["domains"].items() if n in MARKET_TRADING_DOMAINS)


def test_projection():
    out = project(100000, 0.02, 0.5, monthly_topup=1000, months=2, start=date(2027, 1, 1))
    assert [r["closing"] for r in out["months"]] == [102000.0, 104020.0]
    assert out["totals"] == {"closing": 104020.0, "taken_out": 2020.0, "added": 2000.0}
    assert out["is_prediction"] is False
    bad_month = {"start": date(2027, 2, 1), "end": date(2027, 3, 1), "monthly_return": -0.5}
    loss = project(1000, 0.1, 1.0, months=2, start=date(2027, 1, 1), scenarios=[bad_month])
    assert [r["closing"] for r in loss["months"]] == [1100.0, 550.0]
    for bad in ({"capital": -1}, {"reinvest_share": 2}, {"months": 0}, {"monthly_return": 3}):
        with pytest.raises(ValueError):
            project(**{"capital": 1, "monthly_return": 0.01, "reinvest_share": 1, **bad})


def test_every_content_key_is_supported():
    records = rules.load(rules.ROOT)
    assert len(records) > 500
    assert rule_problems(records) == []


def test_content_rules_reach_the_verdicts():
    met, partly = set(), set()
    for case in cases(120):
        chart = compute_chart(BirthInput(**case["birth"]))
        result = compute_career(chart, case["as_of"])
        for domain in result["domains"].values():
            met |= {h["rule_id"] for h in domain["supporting"] + domain["weakening"] if h["rule_id"]}
            partly |= {h["rule_id"] for h in domain["partly"]}
        met |= {i for p in result["dasha"] for h in p["supporting"] + p["weakening"] for i in h["rule_ids"]}
    assert len(met) > 250 and partly
    assert not met & {r["id"] for r in rules.load(rules.ROOT) if rules.is_definition(r)}


def test_one_clause_in_two_texts_counts_once():
    cfg = settings()
    twice = [_hit(2, "a"), {**_hit(2, "b"), "condition_ids": ["a"]}]
    once = verdict.judge(1.0, [_hit(2, "a")], [_hit(2, "z")], [], cfg)
    assert verdict.judge(1.0, twice, [_hit(2, "z")], [], cfg)["score"] == once["score"]


@pytest.mark.parametrize("when,held", [
    ({"house": 1, "any": [{"lord_in": [1]}, {"lord_in": list(range(2, 13))}]}, True),
    ({"all": [{"house": 1, "sav_at_least": 0}, {"house": 2, "sav_at_least": 0}]}, True),
    ({"house": 1, "not": {"sav_at_least": 0}}, False),
    ({"planet": "sun", "in_house": 1, "from": "moon", "not": {"with_planet": "sun"}}, None),
])  # fmt: skip
def test_combining_keys(when, held):
    chart = _chart(*GOLDEN["rohan"]["input"])
    status = rules.evaluate({"id": "x", "when": when}, rules.Facts(chart, {"jupiter"}, {}, None, set()))[0]
    if held is None:  # decided by the chart itself
        held = (chart.planets["sun"].sign == chart.moon_sign)
    assert (status == "met") is held


def test_option_verdicts_follow_their_score_and_weak_trade_never_expands():
    """The word of an option is read from the score of all its domains (never strong against a weight-3 weakening
    rule), and no Antardasha advises more size while the trade reading itself is weak."""
    weak_seen = 0
    for case in cases(120):
        result = compute_career(compute_chart(BirthInput(**case["birth"])), case["as_of"])
        for row in result["comparison"]["ranked"]:
            names = settings()["options"][row["option"]]["domains"]
            heavy = any(h["weight"] >= 3 for d in names for h in result["domains"][d]["weakening"])
            expected = verdict.name_of(row["natal_score"], settings())
            assert row["verdict"] == ("moderate_good" if expected == "strong" and heavy else expected)
        if result["domains"]["trade"]["verdict"] == "weak":
            weak_seen += 1
            assert {s["stance"] for s in result["advice"]["scale"]} == {"hold"}
    assert weak_seen
