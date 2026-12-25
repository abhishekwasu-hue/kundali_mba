import math
from datetime import date
from pathlib import Path

import pytest
import yaml

from engine.constants import NAKSHATRAS
from engine.daily import TITHIS
from engine.lunar import MONTHS
from engine.muhurta import BUILDING_KINDS, find_muhurta, kind_rule
from engine.vastu import (
    average_heading,
    ayadi,
    declination,
    evaluate,
    find_dimensions,
    load_library,
    mandala_overlay,
    shape,
    summarise,
    zone_of,
)
from engine.vastu.library import PADAS, ROOT, check_condition
from engine.vastu.score import STEP_OF, STEPS

LIB = load_library()
PUNE = (18.5204, 73.8567)
SQUARE = [[0, 0], [90, 0], [90, 90], [0, 90]]  # one square of the 81 grid is 10 x 10
SPOTS = {
    "N": (45, 8), "NE": (82, 8), "E": (82, 45), "SE": (82, 82), "S": (45, 82), "SW": (8, 82), "W": (8, 45),
    "NW": (8, 8), "center": (45, 45),
}  # fmt: skip
NOTCH_NE = [[0, 0], [60, 0], [60, 30], [90, 30], [90, 90], [0, 90]]
BUMP_NE = [[0, 30], [60, 30], [60, 0], [90, 0], [90, 90], [0, 90]]


def box(x, y, half=3):
    return [[x - half, y - half], [x + half, y - half], [x + half, y + half], [x - half, y + half]]


def turned(points, quarters):
    """Quarter turns clockwise about the middle of the 90 x 90 square."""
    for _ in range(quarters):
        points = [[90 - y, x] for x, y in points]
    return points


def door(pada):
    """Middle of the pada's ninth of its side."""
    t = 10 * int(pada[1]) - 5
    return {"N": [t, 0], "E": [90, t], "S": [90 - t, 90], "W": [0, 90 - t]}[pada[0]]


def plan(**facts):
    return {"units": "ft", "north_deg": 0, "outline": SQUARE} | facts


EVERYTHING_QUIET = plan(
    rooms=[{"type": t, "polygon": box(45, 68)} for t in ("kitchen", "puja", "toilet", "bathroom", "septic_tank",
           "utensil_store", "treasury", "store", "dining", "master_bedroom")],
    entrance={"point": [45, 0]}, obstructions=[], door_faults=[], water=[], trees=[], slope_down="none",
    site_tests={n: "none" for n in ("pit_refill", "pit_water", "flower", "soil_colour", "soil_smell")},
)  # fmt: skip


def satisfying(node) -> dict:
    """A plan in which the condition is true."""
    if "any" in node:
        return satisfying(node["any"][0])
    if "all" in node:
        out = {}
        for part in node["all"]:
            out |= satisfying(part)
        return out
    if "not" in node:  # met by the plan that the other parts of the `all` describe
        return {}
    fact = node["fact"]
    if fact in ("room_zone", "room_in_center", "room_on_marma"):
        spot = {"room_in_center": (45, 45), "room_on_marma": (45, 25)}.get(fact) or SPOTS[node["in"][0]]
        return plan(rooms=[{"type": node["room"], "polygon": box(*spot)}])
    if fact == "entrance_pada":
        return plan(entrance={"point": door(node["in"][0])})
    if fact == "entrance_obstruction":
        return plan(obstructions=[node["in"][0]])
    if fact == "entrance_unclear":
        return plan(north_deg=45, entrance={"point": [45, 0]})
    if fact == "obstruction_far":
        return plan(obstructions=["tree"], building_height=10, entrance_obstruction_distance=30)
    if fact == "door_fault":
        return plan(door_faults=[node["in"][0]])
    if fact == "water_zone":
        return plan(water=[{"point": list(SPOTS[node["in"][0]])}])
    if fact == "tree":
        return plan(trees=[{"species": node["species"], "point": list(SPOTS[node["side"][0]])}])
    if fact == "slope_down":
        return plan(slope_down=node["in"][0])
    if fact == "site_test":
        equals = node["equals"]
        return plan(site_tests={node["name"]: equals[0] if isinstance(equals, list) else equals})
    if fact == "shape":
        return plan(outline={"square": SQUARE, "rectangle": [[0, 0], [60, 0], [60, 90], [0, 90]],
                             "irregular": NOTCH_NE}[node["in"][0]])  # fmt: skip
    quarters = ("NE", "SE", "SW", "NW").index(node["zone"])
    outline = turned(NOTCH_NE if node["state"] == "cut" else BUMP_NE, quarters)
    if "towards" in node and not set(node["towards"]) & set(shape(outline)["extended_towards"][node["zone"]]):
        mirrored = [[90 - y, 90 - x] for x, y in BUMP_NE]  # the same tab, sticking out to the east
        outline = turned(mirrored, quarters)
    return plan(outline=outline)


def falsifying(node) -> dict:
    """A plan that has the facts and does not meet the condition."""
    fact = node.get("fact")
    if fact == "room_zone":
        spot = next(SPOTS[z] for z in ("W", "N", "E") if z not in node["in"])
        return plan(rooms=[{"type": node["room"], "polygon": box(*spot)}])
    if fact == "entrance_pada":
        return plan(entrance={"point": door(next(p for p in PADAS if p not in node["in"]))})
    return EVERYTHING_QUIET


def result(evaluation, rule_id):
    return next((r for r in evaluation["results"] if r["rule_id"] == rule_id), None)


CONDITIONAL = [r for r in LIB.rules if r["when"] is not None]


@pytest.mark.parametrize("rule", CONDITIONAL, ids=[r["id"] for r in CONDITIONAL])
def test_every_rule_condition(rule):
    assert result(evaluate(LIB, satisfying(rule["when"])), rule["id"])["band"] == rule["result_band"]
    nothing = evaluate(LIB, {})
    assert result(nothing, rule["id"]) is None
    assert next(n for n in nothing["not_checked"] if n["rule_id"] == rule["id"])["missing"]
    if rule["id"] not in ("mm3.shape.regular", "bs53.mandala.complete"):  # true of the quiet square plan
        quiet = result(evaluate(LIB, falsifying(rule["when"])), rule["id"])
        assert (quiet and quiet["band"]) == rule["else_band"]


def test_reference_rules_are_never_evaluated():
    reference = {r["id"] for r in LIB.rules if r["when"] is None}
    out = evaluate(LIB, EVERYTHING_QUIET)
    assert not reference & {r["rule_id"] for r in out["results"] + out["not_checked"]}


def test_a_missing_room_is_not_judged():
    out = evaluate(LIB, plan(rooms=[{"type": "living", "polygon": box(45, 45)}]))
    assert result(out, "bs53.room.kitchen_se") is None
    assert {"rule_id": "bs53.room.kitchen_se", "category": "room_placement", "missing": ["rooms"]} in out["not_checked"]


def test_a_far_obstruction_does_not_count():
    near = plan(obstructions=["tree"], building_height=10, entrance_obstruction_distance=20)
    assert result(evaluate(LIB, near), "bs53.obstruction.tree")
    assert result(evaluate(LIB, near | {"entrance_obstruction_distance": 21}), "bs53.obstruction.tree") is None


def test_underground_tank_counts_as_water():
    out = evaluate(LIB, plan(rooms=[{"type": "underground_tank", "polygon": box(82, 8)}]))
    assert result(out, "bs53.water.ne")["band"] == "favourable"


def test_modern_rules_need_the_flag():
    modern = {**LIB.rules[0], "id": "x.modern", "source_type": "modern", "inputs": [],
              "when": {"fact": "slope_down", "in": ["N"]}}  # fmt: skip
    lib = type(LIB)([modern], LIB.mandala, LIB.ayadi, LIB.muhurta, LIB.site_guide)
    assert not evaluate(lib, plan(slope_down="N"))["results"]
    assert evaluate(lib, plan(slope_down="N"), modern=True)["results"]


# -- library ----------------------------------------------------------------------------------------------


def test_library_schema():
    assert len({r["id"] for r in LIB.rules}) == len(LIB.rules)
    texts = yaml.safe_load((ROOT / "content/vastu/text/en.yaml").read_text(encoding="utf-8"))
    for rule in LIB.rules:
        assert rule["text_id"] in texts
        if rule["when"] is not None and "needs_attention" in (rule["result_band"], rule["else_band"]):
            assert STEP_OF[rule["fear_rewrite"]] in STEPS
    assert kind_rule("bhoomi_puja").nakshatras <= set(NAKSHATRAS)
    assert kind_rule("bhoomi_puja").months <= set(MONTHS)


@pytest.mark.parametrize(
    "condition",
    [
        {"fact": "colour", "in": ["red"]},
        {"fact": "room_zone", "room": "kitchen", "in": ["NNE"]},
        {"fact": "room_zone", "room": "garage", "in": ["N"]},
        {"fact": "entrance_pada", "in": ["N9"]},
        {"fact": "site_test", "name": "pit_water", "equals": "half"},
        {"all": []},
    ],
)
def test_bad_conditions_are_refused(condition):
    with pytest.raises(ValueError):
        check_condition(condition)


# -- grids and geometry -----------------------------------------------------------------------------------


@pytest.mark.parametrize(("grid", "size", "brahma"), [(81, 9, 9), (64, 8, 4)])
def test_grids(grid, size, brahma):
    out = mandala_overlay(LIB, plan(), grid)
    assert len(out["squares"]) == size * size
    assert sum(s["brahma"] for s in out["squares"]) == brahma
    deities = {d["id"] for s in out["squares"] for d in s["deities"]}
    assert len(deities) == 45
    assert all(s["deities"] for s in out["squares"])


def test_square_numbering():
    """BS 53.42-50: square 1 is NE, 9 SE, 73 NW, 81 SW; Brahma has 31-33, 40-42 and 49-51."""
    size = LIB.mandala["grids"][81]["size"]
    number = {((n - 1) % size, 8 - (n - 1) // size): n for n in range(1, 82)}
    assert (number[0, 8], number[8, 8], number[0, 0], number[8, 0]) == (1, 9, 73, 81)
    centre = sorted(number[tuple(c)] for c in LIB.mandala["grids"][81]["brahmasthana"]["cells"])
    assert centre == [31, 32, 33, 40, 41, 42, 49, 50, 51]
    centre64 = sorted((7 - c) * 8 + r + 1 for r, c in LIB.mandala["grids"][64]["brahmasthana"]["cells"])
    assert centre64 == [28, 29, 36, 37]


@pytest.mark.parametrize("pada", PADAS)
def test_entrance_square(pada):
    assert mandala_overlay(LIB, plan(entrance={"point": door(pada)}))["entrance_pada"] == pada
    at = 90 / 8 * (int(pada[1]) - 0.5)
    point = {"N": [at, 0], "E": [90, at], "S": [90 - at, 90], "W": [0, 90 - at]}[pada[0]]
    assert mandala_overlay(LIB, plan(entrance={"point": point}), 64)["entrance_pada"] == pada


def test_corner_square_belongs_to_the_side_it_starts():
    assert mandala_overlay(LIB, plan(entrance={"point": [85, 0]}))["entrance_pada"] == "E1"


def test_north_turns_the_grid():
    # north points to the right of the drawing: the right wall is the north wall
    out = mandala_overlay(LIB, plan(north_deg=90, entrance={"point": [90, 45]}))
    assert out["entrance_pada"] == "N5"
    first = next(s for s in out["squares"] if (s["row"], s["col"]) == (0, 8))  # north-east square
    assert [90.0, 90.0] in first["polygon"]
    room = plan(north_deg=90, rooms=[{"type": "puja", "polygon": box(82, 82)}])
    assert result(evaluate(LIB, room), "bs53.room.puja_ne")["band"] == "favourable"


def test_overlay_rooms_marmas_diagonals():
    out = mandala_overlay(LIB, plan(rooms=[{"type": "toilet", "polygon": [[0, 0], [20, 0], [20, 10], [0, 10]]}]))
    assert out["rooms"] == [{"type": "toilet", "cells": [[0, 0], [0, 1]]}]
    assert len(out["marmas"]) == 9 and [45.0, 25.0] in out["marmas"]
    assert [[0.0, 0.0], [90.0, 90.0]] in out["diagonals"] and out["entrance_pada"] is None
    with pytest.raises(ValueError):
        mandala_overlay(LIB, {"outline": []})


def test_centroid_of_irregular_polygons():
    lower, upper = 5400, 1800  # NOTCH_NE as 90 x 60 below and 60 x 30 above
    expected = [(lower * 45 + upper * 30) / 7200, (lower * 60 + upper * 15) / 7200]
    assert shape(NOTCH_NE)["centroid"] == pytest.approx(expected)
    assert shape([[0, 0], [6, 0], [0, 3]])["centroid"] == pytest.approx([2, 1])


@pytest.mark.parametrize("quarters", range(4))
def test_cut_and_extended_corners(quarters):
    zone = ("NE", "SE", "SW", "NW")[quarters]
    cut, grown = shape(turned(NOTCH_NE, quarters)), shape(turned(BUMP_NE, quarters))
    assert (cut["kind"], cut["cut"], cut["extended"]) == ("irregular", [zone], [])
    assert (grown["kind"], grown["cut"], grown["extended"]) == ("irregular", [], [zone])


def test_regular_shapes_have_no_corner_faults():
    assert shape(SQUARE) == {"kind": "square", "centroid": [45, 45], "cut": [], "extended": [], "extended_towards": {}}
    a = math.radians(20)
    tilted = [[x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)] for x, y in
              [(0, 0), (60, 0), (60, 90), (0, 90)]]  # fmt: skip
    assert shape(tilted)["kind"] == "rectangle" and shape(tilted)["cut"] == []
    bay = [[0, 10], [30, 10], [30, 0], [60, 0], [60, 10], [90, 10], [90, 90], [0, 90]]
    assert (shape(bay)["cut"], shape(bay)["extended"]) == ([], [])


# -- compass ----------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("heading", "n", "zone"),
    [
        (337.4999, 8, "NW"), (337.5, 8, "N"), (0, 8, "N"), (22.4999, 8, "N"), (22.5, 8, "NE"), (360, 8, "N"),
        (11.2499, 16, "N"), (11.25, 16, "NNE"), (348.75, 16, "N"),
        (5.6249, 32, "N"), (5.625, 32, "NbE"), (354.375, 32, "N"), (354.374, 32, "NbW"), (90, 32, "E"),
    ],
)  # fmt: skip
def test_zone_boundaries(heading, n, zone):
    assert zone_of(heading, n) == zone


def test_average_heading_crosses_north():
    mean = average_heading([{"heading": 350, "accuracy": 3}, {"heading": 10, "accuracy": 3}])
    assert mean == {"magnetic": 0.0, "spread": 10.0}
    assert average_heading([90, 90])["magnetic"] == 90.0
    for bad in ([], [0, 180]):
        with pytest.raises(ValueError):
            average_heading(bad)


@pytest.mark.parametrize(
    ("lat", "lon", "day", "expected"),
    [  # NCEI "Test Values for WMM2025", height 0 km
        (80, 0, date(2025, 1, 1), 1.28), (0, 120, date(2025, 1, 1), -0.16), (-80, -120, date(2025, 1, 1), 68.78),
        (80, 0, date(2027, 7, 2), 2.59), (0, 120, date(2027, 7, 2), -0.24), (-80, -120, date(2027, 7, 2), 68.49),
    ],
)  # fmt: skip
def test_declination_test_values(lat, lon, day, expected):
    assert declination(lat, lon, day) == pytest.approx(expected, abs=0.006)


def test_declination_outside_the_model_warns():
    with pytest.warns(UserWarning, match="extrapolation"):
        declination(*PUNE, date(2031, 1, 1))


# -- ayadi ------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("length", "breadth", "expected"),
    [(24, 16, [12, 4, 3, 8, 6, 30, 5]), (25, 17, [8, 3, 11, 3, 7, 6, 3])],
)
def test_ayadi_answer_keys(length, breadth, expected):
    out = ayadi(length, breadth, "hasta")
    names = ("aya", "vyaya", "riksha", "yoni", "vara", "tithi", "amsha")
    assert [out["values"][n]["value"] for n in names] == expected
    assert out["aya_gt_vyaya"] and out["nakshatra_relation"] is None


def test_ayadi_units_and_birth_star():
    feet = ayadi(36, 24, "ft", nakshatra="ashwini")  # 1.5 ft to the hasta
    assert feet["base"] == {"length": 24, "breadth": 16, "perimeter": 80, "unit": "hasta"}
    assert feet["nakshatra_relation"]["tara"] == 3 and not feet["all_favourable"]  # Krittika from Ashwini: vipat
    assert ayadi(24, 16, "hasta", nakshatra=1) == ayadi(24, 16, "hasta", nakshatra="ashwini")
    assert ayadi(10.9728, 7.3152, "m")["base"]["length"] == 24
    for bad in (lambda: ayadi(0, 5, "hasta"), lambda: ayadi(5, 5, "yard"), lambda: ayadi(5, 5, "ft", nakshatra="x")):
        with pytest.raises(ValueError):
            bad()


def test_find_dimensions():
    found = find_dimensions(60, 45, "ft", nakshatra="rohini")
    assert found
    for row in found:
        assert row["all_favourable"] and 54 <= row["length"] <= 66 and 40.5 <= row["breadth"] <= 49.5
        again = ayadi(row["length"], row["breadth"], "ft", nakshatra="rohini")
        assert again["values"] == row["values"]
    ranks = [r["nakshatra_relation"]["band"] != "favourable" for r in found]
    assert ranks == sorted(ranks)


# -- four sample properties (change order section 6.3) ----------------------------------------------------


def rectangle(x0, y0, x1, y1):
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def rooms(**polygons):
    return [{"type": t, "polygon": p} for t, p in polygons.items()]


SAMPLES = {
    "house": plan(
        outline=rectangle(0, 0, 30, 40),
        entrance={"point": [30, 17]},
        rooms=rooms(
            kitchen=rectangle(20, 30, 30, 40), puja=rectangle(22, 0, 30, 8), master_bedroom=rectangle(0, 28, 12, 40)
        ),
        obstructions=[],
        door_faults=[],
        water=[{"point": [27, 2]}],
        trees=[],
        slope_down="NE",
    ),
    "flat": plan(
        # north is up and to the left, so the door in the left wall faces north-west and the top is north-east
        north_deg=315,
        outline=rectangle(0, 0, 30, 30),
        entrance={"point": [0, 15]},
        rooms=rooms(kitchen=rectangle(11, 1, 19, 9), toilet=rectangle(1, 21, 9, 29)),
    ),
    "plot": plan(
        outline=[[0, 0], [40, 0], [40, 20], [60, 20], [60, 60], [0, 60]],
        slope_down="SW",
        site_tests={"pit_refill": "deficit"},
    ),  # fmt: skip
    "shop": plan(outline=rectangle(0, 0, 20, 30), entrance={"point": [10, 30]}, obstructions=["pillar"]),
}


@pytest.mark.parametrize("name", SAMPLES)
def test_sample_property(name):
    evaluation = evaluate(LIB, SAMPLES[name])
    summary = summarise(LIB, evaluation)
    assert sum(summary["counts"].values()) == len(evaluation["results"]) + len(evaluation["not_checked"])
    assert len(summary["strengths"]) <= 3 and len(summary["look_at"]) <= 5
    steps = [STEPS.index(i["step"]) for i in summary["look_at"]]
    assert steps == sorted(steps) and all(i["step_text_id"] for i in summary["look_at"])
    assert mandala_overlay(LIB, SAMPLES[name])["squares"]


def test_sample_results():
    bands = {name: {r["rule_id"]: r["band"] for r in evaluate(LIB, p)["results"]} for name, p in SAMPLES.items()}
    assert bands["house"]["bs53.room.kitchen_se"] == "favourable"
    assert bands["house"]["bs53.room.puja_ne"] == "favourable"
    assert bands["house"]["bs53.water.ne"] == "favourable"
    assert bands["flat"]["mm27.room.kitchen_ne"] == "neutral"
    assert bands["plot"]["bs53.shape.cut_ne"] == "needs_attention"
    assert bands["plot"]["bs53.soil.pit_refill_deficit"] == "needs_attention"
    assert bands["shop"]["bs53.obstruction.pillar"] == "needs_attention"


# -- muhurta ----------------------------------------------------------------------------------------------


@pytest.mark.parametrize("kind", BUILDING_KINDS)
def test_building_muhurta(kind):
    # Vaishakha 2027
    out = find_muhurta(kind, date(2027, 4, 20), date(2027, 6, 10), *PUNE, utc_offset_minutes=330, limit=400)
    rule = kind_rule(kind)
    assert out.windows
    for w in out.windows:
        assert w.nakshatra in rule.nakshatras
        assert w.date.strftime("%A").lower() not in rule.bad_weekdays
        if rule.tithis:
            assert TITHIS.index(w.tithi) + 1 in rule.tithis


def test_door_fixing_follows_bhoomi_puja():
    args = (date(2027, 5, 7), date(2027, 5, 25), *PUNE)
    assert find_muhurta("door_fixing", *args).windows == find_muhurta("bhoomi_puja", *args).windows


def test_renovation_entry_is_open_in_shravana():
    args = (date(2026, 8, 14), date(2026, 9, 10), *PUNE)  # Shravana 2026
    new = find_muhurta("griha_pravesh", *args)
    renovated = find_muhurta("griha_pravesh_renovation", *args)
    assert new.windows == [] and new.rejected_days["chaturmas"] > 20
    assert "chaturmas" not in renovated.rejected_days and renovated.windows


def bands(evaluation, category):
    return {r["rule_id"]: r["band"] for r in evaluation["results"] if r["category"] == category}


@pytest.mark.parametrize("slope", [6, 8, 10, 20, 30])
def test_a_sloping_side_gives_one_finding_and_none_at_a_square_corner(slope):
    found = shape([[0, 0], [100, slope], [100, 100], [0, 100]])
    assert found["cut"] == [] and found["extended"] == ["NW"]
    assert found["extended_towards"] == {"NW": ["N"]}
    out = bands(evaluate(LIB, plan(outline=[[0, 0], [100, slope], [100, 100], [0, 100]])), "shape")
    assert out == {"bs53.shape.irregular": "needs_attention", "bs53.shape.extended_nw_north": "needs_attention"}


def test_two_sloping_sides_give_at_most_two_findings():
    found = shape([[5, 0], [35, 0], [40, 40], [0, 40]])
    assert len(found["cut"] + found["extended"]) == 2


@pytest.mark.parametrize(
    "quarters,towards,expected",
    [(q, t, "needs_attention") for q, t in enumerate("NESW")],
)
def test_growth_on_one_side_needs_attention_in_every_direction(quarters, towards, expected):
    out = evaluate(LIB, plan(outline=turned(BUMP_NE, quarters)))
    found = [r for r in out["results"] if "extended" in r["rule_id"]]
    assert [(r["band"], r["basis"]["verse"]) for r in found] == [(expected, "116-117")]


L_PLOT = [[0, 0], [55, 0], [55, 85], [100, 85], [100, 100], [0, 100]]


def test_the_centroid_is_the_brahmasthana_on_an_irregular_plot():
    centre = shape(L_PLOT)["centroid"]
    room = plan(outline=L_PLOT, rooms=[{"type": "toilet", "polygon": box(*centre, half=2)}])
    assert result(evaluate(LIB, room), "bs53.mandala.centre_clean")["band"] == "needs_attention"
    store = plan(outline=L_PLOT, rooms=[{"type": "treasury", "polygon": box(*centre, half=2)}])
    assert result(evaluate(LIB, store), "bs53.room.treasury_nw") is None
    well = evaluate(LIB, plan(outline=L_PLOT, water=[{"point": centre}]))
    assert bands(well, "water") == {"bs53.water.center": "neutral"}


@pytest.mark.parametrize("north", [41, 44, 45, 46, 49, 135, 225, 315])
def test_a_door_near_a_diagonal_gets_no_pada(north):
    p = plan(north_deg=north, entrance={"point": [45, 0]})
    out = evaluate(LIB, p)
    assert bands(out, "entrance") == {"app.entrance.measure_again": "neutral"}
    overlay = mandala_overlay(LIB, p)
    assert overlay["entrance_unclear"] and overlay["entrance_pada"] is None and overlay["entrance_cell"] is None


@pytest.mark.parametrize("north,side", [(39, "N"), (51, "W")])
def test_the_pada_names_the_square_that_the_overlay_marks(north, side):
    overlay = mandala_overlay(LIB, plan(north_deg=north, entrance={"point": [45, 0]}))
    row, col = overlay["entrance_cell"]
    assert not overlay["entrance_unclear"] and overlay["entrance_pada"].startswith(side)
    assert (row == 0) if side == "N" else (col == 0)


def test_every_room_of_a_type_is_judged():
    rooms = [{"type": "kitchen", "polygon": box(*SPOTS[z])} for z in ("SE", "NW")]
    out = evaluate(LIB, plan(rooms=rooms))
    found = [r for r in out["results"] if r["rule_id"] == "bs53.room.kitchen_se"]
    assert [(r["band"], r["room_indices"]) for r in found] == [("favourable", [0]), ("neutral", [1])]
    assert found[0]["text_id"] != found[1]["text_id"]


def test_rooms_without_a_rule_or_a_word_are_listed():
    rooms = [{"type": t, "polygon": box(*SPOTS["NW"])} for t in ("living", "toilet", "balcony")]
    out = evaluate(LIB, plan(rooms=rooms))
    assert out["no_rule_rooms"] == ["balcony", "living"]
    assert out["silent_rooms"] == [{"type": "toilet", "index": 1}]


def test_no_answer_vanishes():
    out = evaluate(LIB, plan(site_tests={"flower": "faded", "soil_colour": "mixed"}, water=[{"point": [45, 45]}],
                             obstructions=["tree"], building_height=10, entrance_obstruction_distance=21,
                             trees=[{"species": "peepal", "point": [45, 8]}]))  # fmt: skip
    ids = {r["rule_id"] for r in out["results"]}
    assert {"bs53.soil.flower_faded", "ss8.soil.colour_mixed", "bs53.water.center", "bs53.obstruction.far"} <= ids
    assert out["silent_trees"] == [{"species": "peepal", "index": 0}]


@pytest.mark.parametrize("zone", ["SE", "S", "SW", "W", "NW"])
def test_the_slope_result_names_the_direction(zone):
    out = evaluate(LIB, plan(slope_down=zone))
    found = [r for r in out["results"] if r["category"] == "slope"]
    assert [r["rule_id"] for r in found] == [f"ss48.slope.down_{zone.lower()}"]


def test_ayadi_flags_a_length_shorter_than_the_breadth():
    assert ayadi(30, 40, "ft")["length_shorter"] and not ayadi(40, 30, "ft")["length_shorter"]


def test_first_stone_stars_include_pushya():
    stars = LIB.muhurta["kinds"]["bhoomi_puja"]
    assert stars["first_stone_basis"]["verified"] and "pushya" in kind_rule("bhoomi_puja").nakshatras
    assert set(stars["first_stone_nakshatras"]) <= set(stars["nakshatras"])


def test_variants_are_safe_to_show():
    seen = 0

    def walk(node):
        nonlocal seen
        if isinstance(node, dict):
            for v in node.get("variants", []):
                seen += 1
                assert v.get("internal") or set(v["says"]) == {"mr", "hi", "en"}, v
                if v["text"] in ("open_point", "muhurta_tradition", "manasara"):
                    assert v["verified"] is False, v
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    walk([LIB.rules, LIB.ayadi, LIB.mandala, LIB.muhurta])
    assert seen > 100


@pytest.mark.parametrize("north", [0, 30])
@pytest.mark.parametrize("east", [5, 6, 9, 10, 15, 20, 25, 30])
@pytest.mark.parametrize("top", [5, 6, 10, 15, 20, 25, 30])
def test_two_sloping_sides_leave_the_straight_walls_alone(top, east, north):
    # west and south are straight and meet at a right angle; north and east slope
    outline = [[0, 0], [100, top], [100 - east, 100], [0, 100]]
    # as the plan engine sees it: turned north-up, the drawing's grid turned with it
    a = math.radians(-north)
    up = [[x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)] for x, y in outline]
    found = shape(up, drawn=-north)
    assert "SW" not in found["extended"] + found["cut"]
    assert all(set(t) <= {"N", "E"} for t in found["extended_towards"].values()), found
    out = evaluate(LIB, plan(outline=outline, north_deg=0))
    assert not [r for r in out["results"] if r["rule_id"] in ("ss48.shape.extended_sw", "bs53.shape.cut_sw")]


@pytest.mark.parametrize("outline,corner", [
    ([[0, 0], [40, 0], [40, 30], [100, 30], [100, 100], [30, 100], [30, 40], [0, 40]], "NW"),
    ([[0, 0], [70, 0], [70, 60], [100, 60], [100, 100], [60, 100], [60, 70], [0, 70]], "SE"),
])  # fmt: skip
def test_one_corner_gets_one_verdict(outline, corner):
    assert len(shape(outline)["extended_towards"][corner]) == 2
    out = evaluate(LIB, plan(outline=outline))
    assert len([r for r in out["results"] if f"extended_{corner.lower()}" in r["rule_id"]]) == 1


def test_a_crossing_outline_is_not_judged():
    bow = [[0, 0], [90, 90], [90, 0], [0, 60]]
    with pytest.raises(ValueError):
        shape(bow)
    drawn = plan(outline=bow, entrance={"point": [45, 0]}, rooms=[{"type": "puja", "polygon": box(70, 20)}])
    out = evaluate(LIB, drawn)
    assert not [r for r in out["results"] if r["category"] in ("shape", "entrance", "room_placement")]
    assert any("outline" in n["missing"] for n in out["not_checked"])
    with pytest.raises(ValueError):
        mandala_overlay(LIB, plan(outline=bow))


@pytest.mark.parametrize("point", [[0, 0], [90, 0], [90, 90], [0, 90]])
def test_a_door_on_a_corner_is_unclear(point):
    p = plan(entrance={"point": point})
    assert bands(evaluate(LIB, p), "entrance") == {"app.entrance.measure_again": "neutral"}
    assert mandala_overlay(LIB, p)["entrance_unclear"]


def test_ast2_5_corner_square_texts_name_the_corner():
    """A door at the end of another wall counts for the side that starts in that corner: the words say so."""
    texts = yaml.safe_load((Path(__file__).resolve().parents[2] / "content/vastu/text/en.yaml").read_text())
    for key, corner in (("e1", "north-east"), ("s1", "south-east"), ("w1", "south-west"), ("n1", "north-west")):
        assert f"This is the {corner} corner" in texts[f"vastu.rule.entrance_{key}"]
