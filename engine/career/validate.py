"""The checks a career result must pass before anything is printed from it. Each problem is one string."""

from engine.career.rules import unknown_keys

VERDICTS = {"strong", "moderate_good", "moderate", "weak"}


def rule_problems(records) -> list[str]:
    return [f"{rule_id}: unknown condition keys {keys}" for rule_id, keys in unknown_keys(records).items()]


def problems(result: dict) -> list[str]:
    out = []
    for name, d in result["domains"].items():
        if d["verdict"] not in VERDICTS:
            out.append(f"{name}: unknown verdict {d['verdict']}")
        for key in ("supporting", "weakening", "partly", "top_supporting", "top_weakening"):
            if key not in d:
                out.append(f"{name}: side {key} missing")
        heavy = [h for h in d.get("weakening", []) if h["weight"] >= 3]
        if d["verdict"] == "strong" and heavy:
            out.append(f"{name}: strong against a weight-3 weakening rule")
        met = {h["rule_id"] for h in d.get("supporting", []) + d.get("weakening", []) if h["rule_id"]}
        for h in d.get("partly", []):
            if h["rule_id"] in met or not h["unmet_condition_ids"]:
                out.append(f"{name}: partly met {h['rule_id']} shown as met")
        for h in d.get("supporting", []) + d.get("weakening", []):
            if h["unmet_condition_ids"]:
                out.append(f"{name}: {h['rule_id']} printed as met with an unmet condition")
    for y in result["yogas"]:
        if y["status"] not in ("formed", "partly", "not") or (y["status"] != "formed" and y["strength"]):
            out.append(f"yoga {y['id']}: status {y['status']} with strength {y['strength']}")
    conflicted = {c["planet"]: c for c in result["varga_conflicts"]}
    for p in result["dasha"]:
        for who in (p["md"], p["ad"]):
            if who in conflicted and not set(conflicted[who]["condition_ids"]) <= set(p["condition_ids"]):
                out.append(f"dasha {p['md']}-{p['ad']}: varga dignity of {who} not applied")
        kind = conflicted.get(p["ad"], {}).get("kind")
        if (kind, p["verdict"]) in (("d1_exalted_d9_debilitated", "favourable"),
                                    ("d1_debilitated_d9_exalted", "care")):  # fmt: skip
            out.append(f"dasha {p['md']}-{p['ad']}: verdict ignores the Navamsa")
    for w in result["windows"]:
        if not w["antardashas"]:
            out.append(f"window {w['start']}: no antardasha verdict")
        if w["inside_adverse"] != any(a["verdict"] == "care" for a in w["antardashas"]):
            out.append(f"window {w['start']}: adverse antardasha not stated")
    return out
