"""Evaluate the library's rules against the facts of a plan (docs/modules/vastu.md, "Plan facts")."""

from engine.vastu import geometry
from engine.vastu.compass import ZONES_8
from engine.vastu.mandala import Frame

_LIST_FACTS = ("obstructions", "door_faults", "trees")


class Facts:
    def __init__(self, library, plan: dict):
        self.plan = plan
        self.frame = Frame(library, plan, 81)
        self.rooms = []  # (type, north-up polygon)
        self.index = []  # place of each of them in the plan's room list
        if self.frame.outline is not None or plan.get("rooms"):
            self.rooms = [(r.get("type"), p) for r in plan.get("rooms") or [] if (p := self.frame.polygon(r))]
            self.index = [i for i, r in enumerate(plan.get("rooms") or []) if self.frame.polygon(r)]
        self.shape = None
        if self.frame.outline is not None:
            self.shape = geometry.shape(self.frame.outline, drawn=-self.frame.north)
        self.water = None  # None: nothing is known about water
        tanks = [p for t, p in self.rooms if t == "underground_tank"]
        if plan.get("water") is not None or tanks:
            points = [self.frame.turn(w["point"]) for w in plan.get("water") or []]
            self.water = [(p, False) for p in points]  # (point, its area covers the centroid)
            self.water += [(geometry.centroid(p), self.frame.covers_centre(p)) for p in tanks]
        self.pada = None
        self.entrance_unclear = False
        point = (plan.get("entrance") or {}).get("point")
        if point and self.frame.outline is not None:
            self.pada = self.frame.pada(point)
            self.entrance_unclear = self.pada is None

    def has(self, name: str) -> bool:
        """Whether a plan fact named in a rule's `inputs` is there. An empty list means "none", which is known."""
        if name == "rooms":
            return bool(self.rooms)
        if name == "north":
            return self.plan.get("north_deg") is not None
        if name == "outline":
            return self.frame.outline is not None
        if name == "entrance":
            return bool((self.plan.get("entrance") or {}).get("point"))
        if name == "water":
            return self.water is not None
        if name == "slope":
            return self.plan.get("slope_down") is not None
        if name == "site_tests":
            return bool(self.plan.get("site_tests"))
        if name in _LIST_FACTS:
            return self.plan.get(name) is not None
        return self.plan.get(name) is not None

    def too_far(self) -> bool:
        distance, height = self.plan.get("entrance_obstruction_distance"), self.plan.get("building_height")
        return distance is not None and height is not None and float(distance) > 2 * float(height)

    def room_hit(self, node: dict, polygon: list) -> bool:
        if node["fact"] == "room_zone":
            return self.frame.room_zone(polygon, node.get("zones", 8)) in node["in"]
        if node["fact"] == "room_in_center":
            return self.frame.in_center(polygon)
        return self.frame.on_marma(polygon)

    def leaf(self, node: dict, missing: set, rooms: set) -> bool | None:
        """True, False, or None when a fact is absent (its name goes to `missing`, the plan indices of the matching
        rooms to `rooms`)."""
        fact = node["fact"]
        need = {
            "room_zone": ("rooms", "north", "outline"),
            "room_in_center": ("rooms", "north", "outline"),
            "room_on_marma": ("rooms", "north", "outline"),
            "entrance_pada": ("entrance", "north", "outline"),
            "entrance_unclear": ("entrance", "north", "outline"),
            "entrance_obstruction": ("obstructions",),
            "obstruction_far": ("obstructions",),
            "door_fault": ("door_faults",),
            "water_zone": ("water", "north", "outline"),
            "tree": ("trees",),
            "slope_down": ("slope",),
            "site_test": ("site_tests",),
            "shape": ("outline",),
            "corner": ("outline", "north"),
        }[fact]
        if fact == "tree" and set(node["side"]) != set(ZONES_8):
            need = ("trees", "north", "outline")
        absent = [n for n in need if not self.has(n)]
        if absent:
            missing.update(absent)
            return None

        if fact in ("room_zone", "room_in_center", "room_on_marma"):
            mine = [(i, p) for i, (t, p) in zip(self.index, self.rooms, strict=True) if t == node["room"]]
            if not mine:
                missing.add("rooms")
                return None
            hits = [i for i, p in mine if self.room_hit(node, p)]
            rooms.update(hits)
            return bool(hits)
        if fact == "entrance_pada":
            return self.pada in node["in"]
        if fact == "entrance_unclear":
            return self.entrance_unclear
        if fact == "obstruction_far":
            return self.too_far() and bool(self.plan["obstructions"])
        if fact == "entrance_obstruction":
            return not self.too_far() and any(o in node["in"] for o in self.plan["obstructions"])
        if fact == "door_fault":
            return any(f in node["in"] for f in self.plan["door_faults"])
        if fact == "water_zone":
            # water inside the Brahmasthana has no direction of its own: its zone is `center`
            zones = {
                "center" if covers or self.frame.point_in_centre(p) else self.frame.direction(p)
                for p, covers in self.water
            }
            return bool(zones & set(node["in"]))
        if fact == "tree":
            anywhere = set(node["side"]) == set(ZONES_8)
            return any(
                t.get("species") == node["species"]
                and (anywhere or self.frame.direction(self.frame.turn(t["point"])) in node["side"])
                for t in self.plan["trees"]
            )
        if fact == "slope_down":
            return self.plan["slope_down"] in node["in"]
        if fact == "site_test":
            value = self.plan["site_tests"].get(node["name"])
            if value is None:
                missing.add("site_tests")
                return None
            equals = node["equals"]
            return value in equals if isinstance(equals, list) else value == equals
        if fact == "shape":
            return self.shape["kind"] in node["in"]
        if node["zone"] not in self.shape[node["state"]]:
            return False
        return "towards" not in node or bool(set(node["towards"]) & set(self.shape["extended_towards"][node["zone"]]))

    def test(self, node: dict, missing: set, rooms: set) -> bool | None:
        """`any` is true when one part is true, false when a part is false and none true; `all` needs every part."""
        if "not" in node:
            value = self.test(node["not"], missing, rooms)
            return None if value is None else not value
        if "any" in node:
            values = [self.test(n, missing, rooms) for n in node["any"]]
            if True in values:
                return True
            return False if False in values else None
        if "all" in node:
            values = [self.test(n, missing, rooms) for n in node["all"]]
            if False in values:
                return False
            return None if None in values else True
        return self.leaf(node, missing, rooms)


def evaluate(library, plan: dict, *, modern: bool = False) -> dict:
    """{results, not_checked, no_rule_rooms, silent_rooms, silent_trees}. Reference rules (`when: null`) are never
    evaluated.

    A rule about where one kind of room lies is judged for every room of that kind, so it can give two results: one
    for the rooms that meet it and one (`else_band`) for those that do not. `room_indices` are places in the plan's room
    list. `no_rule_rooms` are room types that no rule speaks about; `silent_rooms` and `silent_trees` are things that
    have rules, but none for where they are."""
    facts = Facts(library, plan)
    results, not_checked = [], []

    def add(rule: dict, held: bool, found: set) -> None:
        band = rule["result_band"] if held else rule["else_band"]
        if band is None:
            return
        results.append(
            {
                "rule_id": rule["id"],
                "category": rule["category"],
                "band": band,
                "text_id": rule["text_id"] if held else rule["else_text_id"] or rule["text_id"],
                # the rewrite answers the fear stated in the source, so it goes only with a result that needs attention
                "fear_rewrite": rule["fear_rewrite"] if band == "needs_attention" else None,
                "basis": rule["basis"],
                "source_type": rule["source_type"],
                "rooms": sorted({t for i, (t, _) in zip(facts.index, facts.rooms, strict=True) if i in found}),
                "room_indices": sorted(found),
            }
        )

    for rule in library.rules:
        if rule["when"] is None or (rule["source_type"] == "modern" and not modern):
            continue
        missing = {name for name in rule["inputs"] if not facts.has(name)}
        rooms: set = set()
        value = None if missing else facts.test(rule["when"], missing, rooms)
        if value is None:
            not_checked.append({"rule_id": rule["id"], "category": rule["category"], "missing": sorted(missing)})
        elif rule["when"].get("fact") == "room_zone":
            kind = rule["when"]["room"]
            others = {i for i, (t, _) in zip(facts.index, facts.rooms, strict=True) if t == kind} - rooms
            if rooms:
                add(rule, True, rooms)
            if others:
                add(rule, False, others)
        else:
            if not value:  # the "otherwise" result speaks of the rooms that were looked at
                looked = _rooms_of(rule["when"])
                rooms = {i for i, (t, _) in zip(facts.index, facts.rooms, strict=True) if t in looked}
            add(rule, value, rooms)

    ruled = {"underground_tank"}  # judged as water
    for rule in library.rules:
        if rule["when"] is not None:
            ruled |= _rooms_of(rule["when"])
    types = [(r.get("type"), i) for i, r in enumerate(plan.get("rooms") or [])]
    spoken = {i for r in results for i in r["room_indices"]}
    silent_rooms = []
    if facts.has("north") and facts.has("outline"):
        silent_rooms = [
            {"type": t, "index": i}
            for i, (t, _) in zip(facts.index, facts.rooms, strict=True)
            if t in ruled and t != "underground_tank" and i not in spoken
        ]
    return {
        "results": results,
        "not_checked": not_checked,
        "no_rule_rooms": sorted({t for t, _ in types if t and t not in ruled}),
        "silent_rooms": silent_rooms,
        "silent_trees": _silent_trees(library, facts),
    }


def _silent_trees(library, facts: Facts) -> list[dict]:
    """Trees that no rule speaks about where they stand."""
    rules = [r["when"] for r in library.rules if r["when"] and r["when"].get("fact") == "tree"]
    out = []
    for i, tree in enumerate(facts.plan.get("trees") or []):
        alone = Facts.__new__(Facts)
        alone.__dict__ = facts.__dict__ | {"plan": facts.plan | {"trees": [tree]}}
        values = [alone.test(rule, set(), set()) for rule in rules]
        if True not in values and None not in values:
            out.append({"species": tree.get("species"), "index": i})
    return out


def _rooms_of(node: dict) -> set:
    if "not" in node:
        return _rooms_of(node["not"])
    for joint in ("any", "all"):
        if joint in node:
            return set().union(*(_rooms_of(n) for n in node[joint]))
    return {node["room"]} if "room" in node else set()
