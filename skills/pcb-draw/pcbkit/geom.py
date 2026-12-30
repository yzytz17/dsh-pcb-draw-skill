"""Geometry primitives shared by the checker, the router and the plotters.

Every piece of copper is reduced to one of two shapes:

``Cap``  - a capsule: a centre segment swept by a radius (tracks, vias,
           round/circular pads).
``Poly`` - a convex polygon (rectangular / rounded-rect pads, zone fills).

Distances between any two shapes are computed exactly for the polygon/capsule
combinations that occur on a board, which is what a clearance check needs.
"""

from __future__ import annotations

import math


def hypot(dx, dy):
    return math.hypot(dx, dy)


class Cap:
    __slots__ = ("a", "b", "r")

    def __init__(self, a, b, r):
        self.a = (float(a[0]), float(a[1]))
        self.b = (float(b[0]), float(b[1]))
        self.r = float(r)

    @property
    def center(self):
        return ((self.a[0] + self.b[0]) / 2.0, (self.a[1] + self.b[1]) / 2.0)

    def bbox(self):
        r = self.r
        return (min(self.a[0], self.b[0]) - r, min(self.a[1], self.b[1]) - r,
                max(self.a[0], self.b[0]) + r, max(self.a[1], self.b[1]) + r)

    def __repr__(self):
        return f"Cap({self.a}, {self.b}, r={self.r})"


class Poly:
    __slots__ = ("pts",)

    def __init__(self, pts):
        self.pts = [(float(x), float(y)) for x, y in pts]

    def bbox(self):
        xs = [p[0] for p in self.pts]
        ys = [p[1] for p in self.pts]
        return (min(xs), min(ys), max(xs), max(ys))

    def edges(self):
        n = len(self.pts)
        return [(self.pts[i], self.pts[(i + 1) % n]) for i in range(n)]

    def __repr__(self):
        return f"Poly({len(self.pts)} pts)"


def rect_pts(x1, y1, x2, y2):
    return [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]


def pad_shape(pad_polygon) -> Poly:
    return Poly(pad_polygon)


def oval_cap(center, w, h, angle=0.0):
    """Stadium (obround) approximation: capsule along the longer axis."""
    cx, cy = center
    if abs(w - h) < 1e-9:
        return Cap((cx, cy), (cx, cy), w / 2.0)
    if w > h:
        half = (w - h) / 2.0
        dx, dy = _dir(angle, half, 0.0)
        return Cap((cx - dx, cy - dy), (cx + dx, cy + dy), h / 2.0)
    half = (h - w) / 2.0
    dx, dy = _dir(angle, 0.0, half)
    return Cap((cx - dx, cy - dy), (cx + dx, cy + dy), w / 2.0)


def _dir(angle, x, y):
    a = -math.radians(angle)
    c, s = math.cos(a), math.sin(a)
    return x * c - y * s, x * s + y * c


def point_seg_dist(p, a, b):
    px, py = p
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    denom = dx * dx + dy * dy
    if denom < 1e-18:
        return hypot(px - ax, py - ay)
    t = ((px - ax) * dx + (py - ay) * dy) / denom
    t = 0.0 if t < 0.0 else (1.0 if t > 1.0 else t)
    return hypot(px - (ax + t * dx), py - (ay + t * dy))


def seg_seg_dist(a1, a2, b1, b2):
    # handle the degenerate point cases first
    if a1 == a2 and b1 == b2:
        return hypot(a1[0] - b1[0], a1[1] - b1[1])
    if a1 == a2:
        return point_seg_dist(a1, b1, b2)
    if b1 == b2:
        return point_seg_dist(b1, a1, a2)
    if _segments_intersect(a1, a2, b1, b2):
        return 0.0
    return min(point_seg_dist(a1, b1, b2), point_seg_dist(a2, b1, b2),
               point_seg_dist(b1, a1, a2), point_seg_dist(b2, a1, a2))


def _cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def _segments_intersect(p1, p2, p3, p4):
    d1 = _cross(p3, p4, p1)
    d2 = _cross(p3, p4, p2)
    d3 = _cross(p1, p2, p3)
    d4 = _cross(p1, p2, p4)
    if ((d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)) and \
       ((d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0)):
        return True
    return False


def point_in_poly(p, poly_pts):
    x, y = p
    inside = False
    n = len(poly_pts)
    for i in range(n):
        ax, ay = poly_pts[i]
        bx, by = poly_pts[(i + 1) % n]
        if (ay > y) != (by > y):
            xint = (bx - ax) * (y - ay) / (by - ay) + ax
            if x < xint:
                inside = not inside
    return inside


def poly_cap_dist(poly: Poly, cap: Cap):
    """Smallest distance between a polygon and a capsule (edge-to-edge).

    A capsule end that sits *inside* the polygon is overlapping copper, so it
    returns a negative distance instead of the distance to the far edge.
    """
    if point_in_poly(cap.a, poly.pts) or point_in_poly(cap.b, poly.pts):
        core = 0.0
    else:
        core = min(point_seg_dist(p, cap.a, cap.b) for p in poly.pts)
        for e in poly.edges():
            d = seg_seg_dist(e[0], e[1], cap.a, cap.b)
            if d < core:
                core = d
    return core - cap.r


def poly_poly_dist(a: Poly, b: Poly):
    """Exact distance between two convex polygons (never an AABB shortcut:
    a rotated rectangle's AABB is closer to its neighbour than the part is).

    Containment is checked first - a pad fully inside a pour rectangle has no
    crossing edges, and an edge-only distance would wrongly report a clearance.
    """
    if point_in_poly(a.pts[0], b.pts) or point_in_poly(b.pts[0], a.pts):
        return 0.0
    best = 1e18
    for p in a.pts:
        for e in b.edges():
            d = point_seg_dist(p, e[0], e[1])
            if d < best:
                best = d
    for p in b.pts:
        for e in a.edges():
            d = point_seg_dist(p, e[0], e[1])
            if d < best:
                best = d
    for ea in a.edges():
        for eb in b.edges():
            d = seg_seg_dist(ea[0], ea[1], eb[0], eb[1])
            if d < best:
                best = d
    return best


def shape_gap(a, b):
    """Clearance gap between two copper shapes (negative means overlap)."""
    if isinstance(a, Cap) and isinstance(b, Cap):
        return seg_seg_dist(a.a, a.b, b.a, b.b) - a.r - b.r
    if isinstance(a, Poly) and isinstance(b, Cap):
        return poly_cap_dist(a, b)
    if isinstance(a, Cap) and isinstance(b, Poly):
        return poly_cap_dist(b, a)
    if isinstance(a, Poly) and isinstance(b, Poly):
        return poly_poly_dist(a, b)
    raise TypeError(f"unsupported shape pair {type(a)} {type(b)}")


def _aabb_gap(a, b):
    dx = max(a[0] - b[2], b[0] - a[2], 0.0)
    dy = max(a[1] - b[3], b[1] - a[3], 0.0)
    return math.hypot(dx, dy)


def _aabb_overlap(a, b, margin=0.0):
    return not (a[2] + margin < b[0] or b[2] + margin < a[0] or
                a[3] + margin < b[1] or b[3] + margin < a[1])


def shapes_touch(a, b, tol=1e-6):
    """True when two shapes of the same net are electrically joined."""
    return shape_gap(a, b) <= tol


class Grid:
    """Simple uniform spatial hash for prune-then-test collision queries."""

    def __init__(self, cell=2.0):
        self.cell = float(cell)
        self.buckets = {}

    def _keys(self, bbox):
        c = self.cell
        x0 = int(math.floor(bbox[0] / c))
        y0 = int(math.floor(bbox[1] / c))
        x1 = int(math.floor(bbox[2] / c))
        y1 = int(math.floor(bbox[3] / c))
        for ix in range(x0, x1 + 1):
            for iy in range(y0, y1 + 1):
                yield (ix, iy)

    def insert(self, item, bbox):
        for key in self._keys(bbox):
            self.buckets.setdefault(key, []).append(item)

    def candidates(self, bbox):
        seen = set()
        out = []
        for key in self._keys(bbox):
            for item in self.buckets.get(key, ()):
                if id(item) in seen:
                    continue
                seen.add(id(item))
                out.append(item)
        return out

    def near(self, bbox):
        """Everything whose bucket overlaps ``bbox`` including the item itself."""
        return self.candidates(bbox)
