"""Plan geometry. Plan coordinates: x right, y down. North is given as degrees clockwise from the plan's up (-y)."""

import math

Point = tuple[float, float]
EPS = 1e-9
TOLERANCE = 0.02  # share of a side below which a corner is neither cut nor extended
RIGHT_ANGLE = 3.0  # degrees off a right angle that a drawn rectangle may be
SQUARE = 0.02  # relative difference of sides that still counts as a square
TRUE_CORNER = 0.1  # degrees: a corner drawn this close to 90 was meant square
DRAWN = 0.5  # degrees: a wall this close to the drawing's grid was drawn along it


def clean(points) -> list[Point]:
    """Points as floats, without repeats and without points in the middle of a straight side."""
    out: list[Point] = []
    for x, y in points:
        p = (float(x), float(y))
        if not (math.isfinite(p[0]) and math.isfinite(p[1])):
            raise ValueError("plan coordinates must be finite numbers")
        if not out or math.dist(out[-1], p) > EPS:
            out.append(p)
    if len(out) > 1 and math.dist(out[0], out[-1]) <= EPS:
        out.pop()
    i = 0
    while len(out) > 3 and i < len(out):
        a, b, c = out[i - 1], out[i], out[(i + 1) % len(out)]
        cross = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        if abs(cross) <= 1e-7 * math.dist(a, b) * math.dist(b, c):
            out.pop(i)
            i = 0
        else:
            i += 1
    return out


def signed_area(points: list[Point]) -> float:
    """Shoelace area; positive for a polygon that runs clockwise on screen (y down)."""
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1], strict=True)) / 2


def area(points: list[Point]) -> float:
    return abs(signed_area(points)) if len(points) > 2 else 0.0


def centroid(points: list[Point]) -> Point:
    """Area-weighted centre of a simple polygon; the mean of the points when it has no area."""
    total = signed_area(points)
    if abs(total) <= EPS:
        return (sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points))
    cx = cy = 0.0
    for a, b in zip(points, points[1:] + points[:1], strict=True):
        cross = a[0] * b[1] - b[0] * a[1]
        cx += (a[0] + b[0]) * cross
        cy += (a[1] + b[1]) * cross
    return (cx / (6 * total), cy / (6 * total))


def bounding_rectangle(points: list[Point]) -> tuple[float, float, float, float]:
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    return min(xs), min(ys), max(xs), max(ys)


def rotate(point: Point, degrees: float, origin: Point) -> Point:
    """Rotation that looks clockwise on screen."""
    a = math.radians(degrees)
    dx, dy = point[0] - origin[0], point[1] - origin[1]
    return (origin[0] + dx * math.cos(a) - dy * math.sin(a), origin[1] + dx * math.sin(a) + dy * math.cos(a))


def bearing(origin: Point, point: Point) -> float:
    """Degrees clockwise from up."""
    return math.degrees(math.atan2(point[0] - origin[0], origin[1] - point[1])) % 360


def segment_distance(p: Point, a: Point, b: Point) -> tuple[float, Point]:
    """(distance, nearest point of the segment)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = dx * dx + dy * dy
    t = 0.0 if length <= EPS else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / length))
    q = (a[0] + t * dx, a[1] + t * dy)
    return math.dist(p, q), q


def inside(p: Point, points: list[Point], margin: float = 1e-6) -> bool:
    """Strictly inside: a point on a side does not count."""
    edges = list(zip(points, points[1:] + points[:1], strict=True))
    if any(segment_distance(p, a, b)[0] <= margin for a, b in edges):
        return False
    crossings = 0
    for a, b in edges:
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            crossings += 1
    return crossings % 2 == 1


def overlap_area(subject: list[Point], x0: float, y0: float, x1: float, y1: float) -> float:
    """Area of a polygon inside an upright rectangle (Sutherland-Hodgman clipping)."""
    poly = list(subject)
    for axis, limit, keep_below in ((0, x0, False), (0, x1, True), (1, y0, False), (1, y1, True)):
        out: list[Point] = []
        for i, b in enumerate(poly):
            a = poly[i - 1]
            a_in = a[axis] <= limit if keep_below else a[axis] >= limit
            b_in = b[axis] <= limit if keep_below else b[axis] >= limit
            if a_in != b_in:
                t = (limit - a[axis]) / (b[axis] - a[axis])
                out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
            if b_in:
                out.append(b)
        poly = out
        if not poly:
            return 0.0
    return area(poly)


def is_simple(points: list[Point]) -> bool:
    """False when two sides that do not follow each other cross or touch."""
    n = len(points)
    size = max((abs(c) for p in points for c in p), default=1.0) or 1.0
    near = 1e-7 * size

    def turn(a: Point, b: Point, c: Point) -> float:
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    for i in range(n):
        a, b = points[i], points[(i + 1) % n]
        for j in range(i + 2, n - (i == 0)):
            c, d = points[j], points[(j + 1) % n]
            if turn(a, b, c) * turn(a, b, d) < 0 and turn(c, d, a) * turn(c, d, b) < 0:
                return False
            ends = ((c, a, b), (d, a, b), (a, c, d), (b, c, d))
            if any(segment_distance(p, q, r)[0] <= near for p, q, r in ends):
                return False
    return True


def _is_rectangle(points: list[Point]) -> bool:
    if len(points) != 4:
        return False
    for i in range(4):
        a, b, c = points[i - 1], points[i], points[(i + 1) % 4]
        u, v = (a[0] - b[0], a[1] - b[1]), (c[0] - b[0], c[1] - b[1])
        cos = (u[0] * v[0] + u[1] * v[1]) / (math.hypot(*u) * math.hypot(*v))
        if abs(math.degrees(math.acos(max(-1.0, min(1.0, cos)))) - 90) > RIGHT_ANGLE:
            return False
    return True


def _off(a: float, b: float) -> float:
    """Degrees between two wall directions, square walls counting as the same."""
    return abs((a - b + 45) % 90 - 45)


def _square_corner(sides: list, drawn: float) -> float | None:
    """Direction of the walls of a true right-angle corner: one drawn along the drawing's grid first, then the one with
    the longest walls. None when no corner is truly square."""
    found = []
    for (m, a), (n, b) in zip(sides, sides[1:] + sides[:1], strict=True):
        if _off(a, b) <= TRUE_CORNER:
            angle = (a + ((b - a + 45) % 90 - 45) * n / (m + n) + 45) % 90 - 45
            found.append((max(_off(a, drawn), _off(b, drawn)) <= DRAWN, round(m + n, 6), -abs(angle), angle))
    return max(found)[3] if found else None


def wall_angle(points: list[Point], drawn: float = 0.0) -> float:
    """Turn (-45 to 45 degrees) of the walls against the axes: that of a true right-angle corner, and failing that the
    direction that most of the outline follows. `drawn` is the direction of the drawing's own grid.

    Two sloping sides may be longer than the two straight ones, so length alone would call the straight walls slanted.
    Only the walls that agree with each other (within RIGHT_ANGLE, square to each other counting as agreeing) set it.
    An average over all sides would let one sloping side tilt the whole plan and make square corners look cut or
    extended.
    """
    sides = []  # (length, direction of the side folded into -45..45)
    for a, b in zip(points, points[1:] + points[:1], strict=True):
        angle = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        sides.append((math.dist(a, b), (angle + 45) % 90 - 45))
    if not sides:
        return 0.0
    if (angle := _square_corner(sides, drawn)) is not None:
        return angle

    def near(angle: float) -> list:
        return [(n, a) for n, a in sides if abs((a - angle + 45) % 90 - 45) <= RIGHT_ANGLE]

    # most wall length first; of equals, the direction closest to the axes
    best = max((a for _, a in sides), key=lambda c: (round(sum(n for n, _ in near(c)), 6), -abs(c)))
    x = sum(n * math.cos(math.radians(4 * a)) for n, a in near(best))
    y = sum(n * math.sin(math.radians(4 * a)) for n, a in near(best))
    return math.degrees(math.atan2(y, x)) / 4 if math.hypot(x, y) > EPS else 0.0


def _corners(points: list[Point]) -> tuple[list[str], list[str], dict[str, list[str]]]:
    """Cut and extended corners of an irregular outline whose up is north (docs/RESEARCH.md, outline corners).

    A corner of the bounding rectangle that the outline does not reach is a gap. When the gap takes more than half of
    one side (and not of the other), what is left of that side juts out: the corner at the far end is extended. A
    smaller gap is a cut corner. Two equal gaps beside a narrow middle bay are neither.
    """
    x0, y0, x1, y1 = bounding_rectangle(points)
    width, height = x1 - x0, y1 - y0
    tol_x, tol_y = TOLERANCE * width, TOLERANCE * height
    top = [p[0] for p in points if p[1] - y0 <= tol_y]
    bottom = [p[0] for p in points if y1 - p[1] <= tol_y]
    left = [p[1] for p in points if p[0] - x0 <= tol_x]
    right = [p[1] for p in points if x1 - p[0] <= tol_x]
    gaps = {  # corner -> (gap along the horizontal side, gap along the vertical side)
        "NW": (min(top) - x0, min(left) - y0),
        "NE": (x1 - max(top), min(right) - y0),
        "SE": (x1 - max(bottom), y1 - max(right)),
        "SW": (min(bottom) - x0, y1 - max(left)),
    }
    gaps = {z: g for z, g in gaps.items() if g[0] > tol_x and g[1] > tol_y}
    skip = set()
    for a, b, i, side, other in (
        ("NW", "NE", 0, width, 1), ("SW", "SE", 0, width, 1), ("NW", "SW", 1, height, 0), ("NE", "SE", 1, height, 0),
    ):  # fmt: skip
        tol = TOLERANCE * (height if other else width)
        if not (a in gaps and b in gaps and abs(gaps[a][other] - gaps[b][other]) <= tol):
            continue
        if side - gaps[a][i] - gaps[b][i] < side / 2 and max(gaps[a][i], gaps[b][i]) <= side / 2:
            skip |= {a, b}
    cut, extended = set(), set()
    towards: dict[str, set] = {}  # extended corner -> side(s) the extra part sticks out to
    for zone, (gx, gy) in gaps.items():
        if zone in skip:
            continue
        long_x, long_y = gx > width / 2, gy > height / 2
        if long_x and not long_y:
            corner = zone[0] + ("E" if zone[1] == "W" else "W")
            extended.add(corner)
            towards.setdefault(corner, set()).add(zone[0])
        elif long_y and not long_x:
            corner = ("S" if zone[0] == "N" else "N") + zone[1]
            extended.add(corner)
            towards.setdefault(corner, set()).add(zone[1])
        else:
            cut.add(zone)
    order = ["NE", "SE", "SW", "NW"]
    return (
        [z for z in order if z in cut - extended],
        [z for z in order if z in extended],
        {z: sorted(towards[z]) for z in order if z in extended},
    )


def shape(outline, drawn: float = 0.0) -> dict:
    """{kind: square|rectangle|irregular, centroid, cut: [zones], extended: [zones], extended_towards: {zone: [sides]}};
    the outline's up is north, and `drawn` is the direction of the grid it was drawn on."""
    points = clean(outline)
    if area(points) <= EPS:
        raise ValueError("the outline needs at least three points that enclose an area")
    if not is_simple(points):
        raise ValueError("the sides of the outline cross each other")
    centre = centroid(points)
    cut: list[str] = []
    extended: list[str] = []
    towards: dict[str, list[str]] = {}
    if _is_rectangle(points):
        a, b = math.dist(points[0], points[1]), math.dist(points[1], points[2])
        kind = "square" if abs(a - b) <= SQUARE * max(a, b) else "rectangle"
    else:
        kind = "irregular"
        angle = wall_angle(points, drawn)
        cut, extended, towards = _corners([rotate(p, -angle, centre) for p in points])
    return {
        "kind": kind,
        "centroid": [centre[0], centre[1]],
        "cut": cut,
        "extended": extended,
        "extended_towards": towards,
    }
