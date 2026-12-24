"""Evaluate the library's rules against the facts of a plan (docs/modules/vastu.md, "Plan facts")."""

from engine.vastu import geometry
from engine.vastu.compass import ZONES_8
from engine.vastu.mandala import Frame

_LIST_FACTS = ("obstructions", "door_faults", "trees")


class Facts:
    def __init__(self, library, plan: dict):
        self.plan = plan
        self.frame = Frame(library, plan, 81)
        self.rooms = []
        if self.frame.outline is not None or plan.get("rooms"):
            self.rooms = [(r.get("type"), p) for r in plan.get("rooms") or [] if (p := self.frame.polygon(r))]
        self.shape = None
        if self.frame.outline is not None:
            self.shape = geometry.shape(self.frame.outline)
        self.water = None  # None: nothing is known about water
        tanks = [geometry.centroid(p) for t, p in self.rooms if t == "underground_tank"]
        if plan.get("water") is not None or tanks:
            self.water = [self.frame.turn(w["point"]) for w in plan.get("water") or []] + tanks
        self.pada = None
        point = (plan.get("entrance") or {}).get("point")
        if point and self.frame.outline is not None:
            self.pada = self.frame.pada(point)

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

    def leaf(self, node: dict, missing: set, rooms: set) -> bool | None:
        """True, False, or None when a fact is absent (its name goes to `missing`, matched room types to `rooms`)."""
        fact = node["fact"]
        need = {
            "room_zone": ("rooms", "north", "outline"),
            "room_in_center": ("rooms", "north", "outline"),
            "room_on_marma": ("rooms", "north", "outline"),
            "entrance_pada": ("entrance", "north", "outline"),
            "entrance_obstruction": ("obstructions",),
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
            mine = [p for t, p in self.rooms if t == node["room"]]
            if not mine:
                missing.add("rooms")
                return None
            if fact == "room_zone":
                hit = any(self.frame.room_zone(p, node.get("zones", 8)) in node["in"] for p in mine)
            elif fact == "room_in_center":
                hit = any(self.frame.in_center(p) for p in mine)
            else:
                hit = any(self.frame.on_marma(p) for p in mine)
            if hit:
                rooms.add(node["room"])
            return hit
        if fact == "entrance_pada":
            return self.pada in node["in"]
        if fact == "entrance_obstruction":
            return not self.too_far() and any(o in node["in"] for o in self.plan["obstructions"])
        if fact == "door_fault":
            return any(f in node["in"] for f in self.plan["door_faults"])
        if fact == "water_zone":
            # water inside the Brahmasthana has no direction of its own
            outer = [p for p in self.water if self.frame.cell(p) not in self.frame.brahma]
            return any(self.frame.direction(p) in node["in"] for p in outer)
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
        return node["zone"] in self.shape[node["state"]]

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
    """{results: [...], not_checked: [...]}. Reference rules (`when: null`) are never evaluated."""
    facts = Facts(library, plan)
    results, not_checked = [], []
    for rule in library.rules:
        if rule["when"] is None or (rule["source_type"] == "modern" and not modern):
            continue
        missing = {name for name in rule["inputs"] if not facts.has(name)}
        rooms: set = set()
        value = None if missing else facts.test(rule["when"], missing, rooms)
        if value is None:
            not_checked.append({"rule_id": rule["id"], "category": rule["category"], "missing": sorted(missing)})
            continue
        band = rule["result_band"] if value else rule["else_band"]
        if band is None:
            continue
        if not value:  # the "otherwise" result speaks of the rooms that were looked at
            rooms = {t for t, _ in facts.rooms if t in _rooms_of(rule["when"])}
        results.append(
            {
                "rule_id": rule["id"],
                "category": rule["category"],
                "band": band,
                "text_id": rule["text_id"],
                # the rewrite answers the fear stated in the source, so it goes only with a result that needs attention
                "fear_rewrite": rule["fear_rewrite"] if band == "needs_attention" else None,
                "basis": rule["basis"],
                "source_type": rule["source_type"],
                "rooms": sorted(rooms),
            }
        )
    return {"results": results, "not_checked": not_checked}


def _rooms_of(node: dict) -> set:
    if "not" in node:
        return _rooms_of(node["not"])
    for joint in ("any", "all"):
        if joint in node:
            return set().union(*(_rooms_of(n) for n in node[joint]))
    return {node["room"]} if "room" in node else set()
