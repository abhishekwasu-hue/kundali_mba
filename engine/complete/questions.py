"""C3.5: what the chart holds for one question of the person. Pure facts; the words are in
backend/app/complete/phrases/questions.yaml.

`facts(cx, computed, topic)` -> {topic, private, verdicts: {name: level}, reasons: [...], windows: [...],
actions: [...], factors: [...], limits: [ids], not_read: the matter, when it is not
read at this person's age}. `computed` is compute_complete's result for the same context."""

from engine.complete.context import ChapterContext, action, planet_reason
from engine.complete.windows import age_span, for_purpose, marked, windows

# topic: (chapter, verdict names, window purposes, action prefix)
TOPICS = {
    "career": ("career", ("career", "promotion"), ("promotion",), "career."),
    "travel": ("career", ("foreign",), ("go_abroad", "settle_abroad", "return_home"), "career.foreign"),
    "business": ("income", ("business",), ("business_start",), "income."),
    "money": ("income", ("income",), ("investment", "profession"), "income."),
    "trading": ("income", ("trading",), ("trading",), "trading."),
    "marriage": ("family", ("marriage",), ("marriage",), "family."),
    "children": ("family", ("children",), ("children",), "family."),
    "home": ("wealth", ("property",), ("property_purchase", "home_move"), "wealth."),
}
# topics without a chapter: (houses, karakas, transit houses)
OTHER = {"education": ((4, 5), ("mercury", "jupiter"), (4, 5)), "spiritual": ((9, 12), ("jupiter", "ketu"), (9,))}
# the matter (engine/audience.py) of a topic that has another name there
MATTERS = {"home": "property", "outside_marriage": "marriage"}
# what a child or teenager is read for: (houses, karakas)
YOUNG = {"education": ((4, 5), ("mercury", "jupiter")), "interests": ((5,), ("venus", "mercury")),
         "effort": ((3,), ("mars",)), "home": ((4,), ("moon",)), "friends": ((11,), ("mercury",)),
         "habits": ((2, 6), ("saturn",))}  # fmt: skip
MOST_WINDOWS, MOST_REASONS = 6, 8


def _upcoming(cx: ChapterContext, found: list[dict]) -> list[dict]:
    return sorted((w for w in found if w["end"] > cx.as_of), key=lambda w: w["start"])[:MOST_WINDOWS]


def _roles(topic: str, reasons: list[dict]) -> list[dict]:
    wanted = {
        "career": ("tenth_lord", "tenth_house", "livelihood_planet", "d10_tenth_lord"),
        "marriage": ("marriage_karaka", "darakaraka", "seventh_lord", "seventh_house", "second_from_ul"),
        "children": ("fifth_lord", "children_karaka"),
        "home": ("asset.property_land",),
    }.get(topic)
    if wanted is None:
        return reasons
    return [r for r in reasons if r["id"].startswith(wanted)]


def _pick(reasons: list[dict]) -> list[dict]:
    """Both sides stay visible: supporting and weakening in turn, then the rest."""
    sides = [[r for r in reasons if r["polarity"] == p] for p in ("supporting", "weakening", "neutral")]
    out = []
    for i in range(max((len(s) for s in sides), default=0)):
        out += [s[i] for s in sides if i < len(s)]
    return out[:MOST_REASONS]


def young_verdicts(cx: ChapterContext) -> dict:
    return {k: cx.verdict(list(houses), list(karakas)) for k, (houses, karakas) in YOUNG.items()}


def facts(cx: ChapterContext, computed: dict, topic: str | None) -> dict:
    """`topic`: a key of TOPICS or OTHER, "health", "outside_marriage", or None / "timing" for a general question."""
    out = {"topic": topic or "general", "private": False, "verdicts": {}, "reasons": [], "windows": [],
           "actions": [], "factors": [], "limits": [] if cx.timed else ["no_birth_time"]}  # fmt: skip
    chapters, reader = computed["chapters"], cx.reader
    matter = MATTERS.get(topic, topic)
    if reader.too_young_for(matter):
        return out | {"not_read": matter}  # a kind answer only: no reason, no window
    if reader.minor and topic is None:
        topic = "education"
    if reader.past_age_for(matter):
        out["not_read"] = matter
    if topic == "outside_marriage":
        # a tendency of the marriage houses only: no window, no count, and never outside the questions chapter
        family = chapters["family"]
        out |= {"private": True, "reasons": _pick(_roles("marriage", family["reasons"])),
                "actions": [action("family.talk_money"), action("family.shared_time")]}  # fmt: skip
        out["limits"].append("no_cited_rule")
    elif topic == "health":
        out["actions"] = [action(f"health.{a}") for a in ("routine", "breath", "doctor")]
        out["limits"].append("not_medical")
    elif topic in OTHER:
        houses, karakas, transit = OTHER[topic]
        planets = [cx.lord(n) for n in houses] if cx.timed else []
        reasons = [planet_reason(cx, "strongest", p) for p in dict.fromkeys([*planets, *karakas])]
        start, end = age_span(cx, topic)
        dated = windows(cx, houses, transit, start=start, end=end) if start < end else []
        found = [w | {"purpose": topic} for w in marked(cx, dated)]
        out |= {"verdicts": {topic: cx.verdict(list(houses), list(karakas))["level"]}, "reasons": _pick(reasons),
                "windows": _upcoming(cx, found), "actions": [action(f"questions.{topic}")]}  # fmt: skip
    elif topic in TOPICS:
        chapter_id, names, purposes, prefix = TOPICS[topic]
        chapter = chapters[chapter_id]
        reasons, factors = _roles(topic, chapter["reasons"]), chapter["factors"]
        # an empty list in a chapter is its answer (already abroad, children given): never worked out again here
        if topic == "career" and not reader.at_work:
            purposes = ("profession",) if reader.works else ()
        listed = chapter["windows"]
        if (topic == "marriage" and not reader.married) or (topic == "children" and not cx.inputs.has_children):
            listed = {}  # not raised unasked (family_chapter), so worked out for the one who asks
        found = [w for p in purposes for w in (listed[p] if p in listed else for_purpose(cx, p))]
        if topic == "travel" and cx.inputs.abroad == "living":
            out["limits"].append("already_abroad")
        if topic == "children" and cx.inputs.has_children:
            out["limits"].append("children_given")
        if topic == "marriage" and cx.inputs.marital_status == "married":
            found = []
        if topic == "travel":
            reasons = [{"id": f"foreign.{f['id']}", "polarity": "supporting", "condition_ids": f["condition_ids"],
                        "rule_ids": [], "params": f["params"]}
                       for f in chapter["data"].get("foreign", {}).get("factors", []) if f["present"]]  # fmt: skip
        elif topic in ("trading", "business"):
            stream = next((s for s in chapter["data"]["streams"] if s["stream"] == "trading"), None)
            if topic == "trading":
                factors = chapter["data"]["trading"]["weak_factors"]
                if stream:  # not listed for someone past the working years (Audience.earns_by)
                    reasons = stream["reasons"]
        acts = [a for a in chapter["actions"] if a["id"].startswith(prefix)][:3] or chapter["actions"][:2]
        out |= {"verdicts": {n: chapter["verdicts"][n]["level"] for n in names if n in chapter["verdicts"]},
                "reasons": _pick(reasons), "windows": _upcoming(cx, found), "factors": factors,
                "actions": acts}  # fmt: skip
    else:
        career, income = chapters["career"], chapters["income"]
        found = [w for w in computed["timeline"] if w["mark"] == "opportunity"]
        out |= {"verdicts": {"career": career["verdicts"]["career"]["level"],
                             "income": income["verdicts"]["income"]["level"]},
                "reasons": _pick(career["reasons"]), "windows": _upcoming(cx, found),
                "actions": career["actions"][:2]}  # fmt: skip
    return out
