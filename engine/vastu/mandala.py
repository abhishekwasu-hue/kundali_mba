"""The Vastu Purusha Mandala laid over a plan: the outline is turned so that north is up, and the grid fills its
bounding rectangle."""

from engine.vastu import geometry
from engine.vastu.compass import zone_of

OVERLAP = 0.1  # share of one square that a room must cover to count as being in it (provisional)
SIDES = ("N", "E", "S", "W")


class Frame:
    """A plan turned north-up, with its grid. `outline` is None when the plan has none."""

    def __init__(self, library, plan: dict, grid: int = 81):
        self.spec = library.mandala["grids"][grid]
        self.size = self.spec["size"]
        self.north = float(plan.get("north_deg") or 0)
        points = geometry.clean(plan.get("outline") or [])
        self.outline = None
        self.origin = (0.0, 0.0)
        if geometry.area(points) > geometry.EPS:
            self.origin = geometry.centroid(points)
            self.outline = [self.turn(p) for p in points]
            x0, y0, x1, y1 = geometry.bounding_rectangle(self.outline)
            self.x0, self.y0, self.width, self.height = x0, y0, x1 - x0, y1 - y0
        self.brahma = {tuple(c) for c in self.spec["brahmasthana"]["cells"]}

    def turn(self, point) -> tuple[float, float]:
        """Plan coordinates -> north-up coordinates."""
        return geometry.rotate((float(point[0]), float(point[1])), -self.north, self.origin)

    def back(self, point) -> list[float]:
        x, y = geometry.rotate(point, self.north, self.origin)
        return [round(x, 4) + 0.0, round(y, 4) + 0.0]

    def at(self, row: float, col: float) -> tuple[float, float]:
        return (self.x0 + self.width * col / self.size, self.y0 + self.height * row / self.size)

    def _index(self, value: float, start: float, length: float) -> int:
        return min(self.size - 1, max(0, int((value - start) / length * self.size + 1e-9)))

    def cell(self, point) -> tuple[int, int]:
        """Square of a north-up point (points outside go to the nearest edge square)."""
        return self._index(point[1], self.y0, self.height), self._index(point[0], self.x0, self.width)

    def direction(self, point, zones: int = 8) -> str:
        """Compass zone of a north-up point seen from the centroid of the outline."""
        return zone_of(geometry.bearing(self.origin, point), zones)

    def polygon(self, room: dict) -> list:
        points = geometry.clean(room.get("polygon") or [])
        return [self.turn(p) for p in points] if geometry.area(points) > geometry.EPS else []

    def cells(self, polygon: list) -> list[tuple[int, int]]:
        w, h = self.width / self.size, self.height / self.size
        out = []
        for row in range(self.size):
            for col in range(self.size):
                x, y = self.at(row, col)
                if geometry.overlap_area(polygon, x, y, x + w, y + h) >= OVERLAP * w * h:
                    out.append((row, col))
        return out

    def room_zone(self, polygon: list, zones: int = 8) -> str:
        """Zone of the room's centroid; `center` inside the Brahmasthana."""
        middle = geometry.centroid(polygon)
        return "center" if self.cell(middle) in self.brahma else self.direction(middle, zones)

    def in_center(self, polygon: list) -> bool:
        return any(c in self.brahma for c in self.cells(polygon))

    def on_marma(self, polygon: list) -> bool:
        return any(geometry.inside(self.at(row, col), polygon) for row, col in self.spec["marma_points"])

    def pada(self, point) -> str:
        """Outer square of a door: the side its wall faces and its place along that side."""
        door = self.turn(point)
        edges = list(zip(self.outline, self.outline[1:] + self.outline[:1], strict=True))
        a, b = min(edges, key=lambda e: geometry.segment_distance(door, *e)[0])
        foot = geometry.segment_distance(door, a, b)[1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        sign = 1 if geometry.signed_area(self.outline) > 0 else -1
        facing = geometry.bearing((0, 0), (sign * dy, -sign * dx))
        side = SIDES[int(((facing + 45 + 1e-6) % 360) // 90)]
        row, col = self.cell(foot)
        row, col = {"N": (0, col), "E": (row, self.size - 1), "S": (self.size - 1, col), "W": (row, 0)}[side]
        if self.size == 9:  # nine squares, eight names: each corner square belongs to the side it starts
            return next(name for name, c in self.spec["side_padas"]["cells"].items() if tuple(c) == (row, col))
        place = {"N": col + 1, "E": row + 1, "S": self.size - col, "W": self.size - row}[side]
        return f"{side}{place}"


def mandala_overlay(library, plan: dict, grid: int = 81) -> dict:
    """Squares, deities, marmas, diagonals, rooms and door, all in plan coordinates."""
    if grid not in library.mandala["grids"]:
        raise ValueError("the grid is 81 or 64")
    frame = Frame(library, plan, grid)
    if frame.outline is None:
        raise ValueError("the plan has no outline")
    deities: dict[tuple, list] = {}
    for d in frame.spec["deities"]:
        base = {"id": d["id"], "names": d["names"]}
        for cell in d["cells"]:
            deities.setdefault(tuple(cell), []).append(dict(base))
        for half in d.get("half_cells", []):
            deities.setdefault(tuple(half["cell"]), []).append({**base, "half": True, "side": half["side"]})
    def corners(row: int, col: int) -> list:
        return [frame.back(frame.at(row + r, col + c)) for r, c in ((0, 0), (0, 1), (1, 1), (1, 0))]

    squares = [
        {
            "row": row,
            "col": col,
            "polygon": corners(row, col),
            "deities": deities.get((row, col), []),
            "brahma": (row, col) in frame.brahma,
        }
        for row in range(frame.size)
        for col in range(frame.size)
    ]
    rooms = [
        {"type": room.get("type"), "cells": [list(c) for c in frame.cells(polygon)]}
        for room in plan.get("rooms") or []
        if (polygon := frame.polygon(room))
    ]
    point = (plan.get("entrance") or {}).get("point")
    return {
        "grid": grid,
        "outline": [frame.back(p) for p in frame.outline],
        "squares": squares,
        "marmas": [frame.back(frame.at(r, c)) for r, c in frame.spec["marma_points"]],
        "diagonals": [[frame.back(frame.at(r, c)) for r, c in line["points"]] for line in frame.spec["vamsas"]],
        "rooms": rooms,
        "entrance_pada": frame.pada(point) if point else None,
    }
