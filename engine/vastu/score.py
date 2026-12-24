"""Counts, strengths and the suggestion ladder: no-cost, then low-cost, then "consult an architect or engineer"."""

STEPS = ("no_cost", "low_cost", "professional")

# Step of each practical action (the `fear_rewrite` texts of the library), read from what the text asks for.
STEP_OF = {
    "vastu.fix.ayadi_change": "no_cost",
    "vastu.fix.centre_clean": "no_cost",
    "vastu.fix.corner_cut": "no_cost",
    "vastu.fix.corner_extended": "no_cost",
    "vastu.fix.entrance_east": "no_cost",
    "vastu.fix.entrance_north": "no_cost",
    "vastu.fix.entrance_south": "no_cost",
    "vastu.fix.entrance_west": "no_cost",
    "vastu.fix.marma": "no_cost",
    "vastu.fix.order": "no_cost",
    "vastu.fix.sleep": "no_cost",
    "vastu.fix.surroundings": "no_cost",
    "vastu.fix.tree": "no_cost",
    "vastu.fix.water_side": "no_cost",
    "vastu.fix.door_centre": "low_cost",
    "vastu.fix.door_over_door": "professional",
    "vastu.fix.door_repair": "low_cost",
    "vastu.fix.mud_drain": "low_cost",
    "vastu.fix.obstruction": "low_cost",
    "vastu.fix.door_size": "professional",
    "vastu.fix.ground_care": "professional",
    "vastu.fix.shape": "professional",
    "vastu.fix.slope": "professional",
    "vastu.fix.soil_engineer": "professional",
    "vastu.fix.soil_smell": "professional",
}

# What matters most comes first within one band and step.
PRIORITY = (
    "mandala", "entrance", "room_placement", "water", "shape", "slope", "soil_test", "trees", "site", "ayadi",
    "muhurta", "construction_order",
)  # fmt: skip


def _by_priority(results: list[dict]) -> list[dict]:
    return sorted(results, key=lambda r: PRIORITY.index(r["category"]))


def summarise(library, evaluation: dict) -> dict:
    results = evaluation["results"]
    counts = {band: sum(r["band"] == band for r in results) for band in ("favourable", "neutral", "needs_attention")}
    counts["not_checked"] = len(evaluation["not_checked"])
    strengths = _by_priority([r for r in results if r["band"] == "favourable"])[:3]
    items = [
        {**r, "step": STEP_OF.get(r["fear_rewrite"], "professional"), "step_text_id": r["fear_rewrite"]}
        for r in _by_priority([r for r in results if r["band"] == "needs_attention"])
    ]
    seen: set = set()
    for item in items:  # five different actions before the same one twice
        item["_repeat"] = item["step_text_id"] in seen
        seen.add(item["step_text_id"])
    chosen = sorted(items, key=lambda i: (i["_repeat"], STEPS.index(i["step"])))[:5]
    look_at = sorted(chosen, key=lambda i: STEPS.index(i["step"]))
    for item in items:
        del item["_repeat"]
    return {"counts": counts, "strengths": strengths, "look_at": look_at}
