"""Design-rule checking and connectivity analysis for a :class:`pcbkit.board.Board`.

Nothing here needs KiCad: the checks run on the geometry the generator just
produced, so a panel can be verified in the same process that wrote it.

Checks
------
``clearance``      copper-to-copper gap below the process/voltage minimum
``width``          track narrower than the process minimum
``drill``          via/plated hole below the minimum drill or annular ring
``edge``           copper closer to the board outline than allowed
``unconnected``    pads of one net that are not electrically joined
``courtyard``      overlapping component courtyards
``outline``        board outline missing or not closed
``silk``           silkscreen printed over an exposed pad
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from .geom import Cap, Grid, Poly, oval_cap, shape_gap, seg_seg_dist
from .rules import Rules, clearance_mm

ERROR = "error"
WARNING = "warning"


@dataclass
class Violation:
    kind: str
    severity: str
    message: str
    location: tuple = (0.0, 0.0)
    refs: tuple = ()

    def as_dict(self):
        return {"kind": self.kind, "severity": self.severity, "message": self.message,
                "x": round(self.location[0], 3), "y": round(self.location[1], 3),
                "refs": list(self.refs)}

    def __str__(self):
        return f"[{self.severity}] {self.kind}: {self.message} @({self.location[0]:.2f},{self.location[1]:.2f})"


@dataclass
class Report:
    violations: list = field(default_factory=list)
    checked: dict = field(default_factory=dict)

    @property
    def errors(self):
        return [v for v in self.violations if v.severity == ERROR]

    @property
    def warnings(self):
        return [v for v in self.violations if v.severity == WARNING]

    @property
    def ok(self):
        return not self.errors

    def counts(self):
        return {"errors": len(self.errors), "warnings": len(self.warnings),
                "checks": self.checked}

    def to_text(self, limit=40):
        lines = []
        for v in self.violations[:limit]:
            lines.append(str(v))
        if len(self.violations) > limit:
            lines.append(f"... {len(self.violations) - limit} more")
        return "\n".join(lines) if lines else "clean"

    def to_dict(self):
        return {"ok": self.ok, **self.counts(),
                "violations": [v.as_dict() for v in self.violations]}


# --------------------------------------------------------------------------- #

class _Copper:
    __slots__ = ("shape", "net", "layer", "kind", "ref", "pad_number", "uid")

    def __init__(self, shape, net, layer, kind, ref="", pad_number="", uid=None):
        self.shape = shape
        self.net = net
        self.layer = layer
        self.kind = kind
        self.ref = ref
        self.pad_number = pad_number
        # Items that are one physical feature on several layers (a through-hole
        # pad, a via barrel) must share a uid so connectivity joins the layers.
        self.uid = uid or f"{kind}:{ref}:{pad_number}:{id(shape)}"

    @property
    def label(self):
        if self.kind == "pad":
            return f"pad {self.ref}.{self.pad_number}"
        if self.kind == "track":
            return f"track [{self.net}]"
        if self.kind == "via":
            return f"via [{self.net}]"
        return f"zone [{self.net}]"


def _pad_shapes(fp, pad, copper_layers):
    """Copper shapes for a pad, on the copper layers it actually touches.

    Paste-only pads (QFN thermal-via paste apertures, for example) carry no
    copper and are skipped.
    """
    center = fp.pad_center(pad)
    angle = fp.angle + pad.angle
    shapes = []
    if pad.shape in ("circle",):
        shapes.append(Cap(center, center, pad.w / 2.0))
    elif pad.shape == "oval":
        shapes.append(oval_cap(center, pad.w, pad.h, angle))
    else:
        shapes.append(Poly(fp.pad_polygon(pad)))
    if pad.type in ("thru_hole", "np_thru_hole"):
        layers = list(copper_layers)
    else:
        declared = pad.layers or ["F.Cu"]
        if "*.Cu" in declared:
            layers = list(copper_layers)
        else:
            layers = [layer for layer in declared if layer in copper_layers]
    return [(s, layer) for s in shapes for layer in layers]


def collect_copper(board):
    """Flatten a board into ``_Copper`` items per layer."""
    layers = list(board.copper_layers)
    items = []
    for fp in board.footprints:
        for pad in fp.pads:
            uid = f"pad:{fp.ref}:{pad.number}:{round(fp.x, 3)}:{round(fp.y, 3)}"
            for shape, layer in _pad_shapes(fp, pad, layers):
                items.append(_Copper(shape, pad.net, layer, "pad", fp.ref, pad.number,
                                     uid=uid))
    for seg in board.segments:
        if seg.layer in layers:
            items.append(_Copper(Cap(seg.start, seg.end, seg.width / 2.0),
                                 seg.net, seg.layer, "track"))
    for via in board.vias:
        shape = Cap((via.x, via.y), (via.x, via.y), via.size / 2.0)
        uid = f"via:{round(via.x, 3)}:{round(via.y, 3)}:{via.drill}"
        for layer in layers:
            items.append(_Copper(shape, via.net, layer, "via", uid=uid))
    for zone in board.zones:
        if zone.layer not in layers:
            continue
        for poly in (zone.filled or []):
            items.append(_Copper(Poly(poly), zone.net, zone.layer, "zone"))
    return items


# --------------------------------------------------------------------------- #

def check(board, rules: Rules | None = None, *, net_voltages=None,
          clearance_override=None, check_courtyard=True, check_silk=True) -> Report:
    rules = rules or Rules.jlcpcb()
    net_voltages = net_voltages or {}
    report = Report()
    items = collect_copper(board)

    report.checked["items"] = len(items)
    report.checked["nets"] = len(board.nets)

    _check_outline(board, report)
    _check_clearance(board, rules, items, report, net_voltages, clearance_override)
    _check_widths(board, rules, report)
    _check_drills(board, rules, report)
    _check_edge(board, rules, items, report)
    _check_connectivity(board, items, report)
    _check_hole_to_hole(board, rules, report)
    if check_courtyard:
        _check_courtyards(board, report)
    if check_silk:
        _check_silk(board, report)
    return report


def _check_outline(board, report):
    pts = board.outline_points()
    if not pts:
        report.violations.append(Violation("outline", ERROR,
                                           "no Edge.Cuts outline defined"))
        return
    segments = [(line.start, line.end) for line in board.gr_lines
                if line.layer == "Edge.Cuts"]
    # every endpoint must meet exactly two segment ends for a closed loop
    from collections import Counter
    counter = Counter()
    for a, b in segments:
        counter[(round(a[0], 4), round(a[1], 4))] += 1
        counter[(round(b[0], 4), round(b[1], 4))] += 1
    dangling = [p for p, n in counter.items() if n < 2]
    if dangling:
        report.violations.append(Violation(
            "outline", ERROR, f"outline is open: {len(dangling)} dangling endpoint(s)",
            dangling[0]))


def _check_clearance(board, rules, items, report, net_voltages, override):
    grid = Grid(cell=2.0)
    for item in items:
        bbox = item.shape.bbox()
        grid.insert(item, (bbox[0] - 1.0, bbox[1] - 1.0, bbox[2] + 1.0, bbox[3] + 1.0))

    seen = set()
    count = 0
    for i, a in enumerate(items):
        abox = a.shape.bbox()
        for b in grid.candidates((abox[0] - 1.0, abox[1] - 1.0, abox[2] + 1.0, abox[3] + 1.0)):
            if a is b or a.layer != b.layer:
                continue
            key = (id(a), id(b)) if id(a) < id(b) else (id(b), id(a))
            if key in seen:
                continue
            seen.add(key)
            if a.net and a.net == b.net:
                continue
            required = override if override is not None else _required_gap(a, b, rules, net_voltages)
            gap = shape_gap(a.shape, b.shape)
            if gap < required - 1e-6:
                count += 1
                if count > 400:
                    continue
                loc = _midpoint(a.shape, b.shape)
                report.violations.append(Violation(
                    "clearance", ERROR,
                    f"{a.label} to {b.label}: gap {gap:.3f} mm < {required:.3f} mm",
                    loc, (a.net or "", b.net or "")))
    if count > 400:
        report.violations.append(Violation("clearance", WARNING,
                                           f"{count - 400} further clearance hits suppressed"))


def _required_gap(a, b, rules, net_voltages):
    base = rules.clearance
    for net in (a.net, b.net):
        if net and net in net_voltages:
            base = max(base, clearance_mm(net_voltages[net]))
    return base


def _midpoint(sa, sb):
    ca = sa.center if isinstance(sa, Cap) else (
        sum(p[0] for p in sa.pts) / len(sa.pts), sum(p[1] for p in sa.pts) / len(sa.pts))
    cb = sb.center if isinstance(sb, Cap) else (
        sum(p[0] for p in sb.pts) / len(sb.pts), sum(p[1] for p in sb.pts) / len(sb.pts))
    return ((ca[0] + cb[0]) / 2.0, (ca[1] + cb[1]) / 2.0)


def _check_widths(board, rules, report):
    for seg in board.segments:
        if seg.width < rules.min_trace - 1e-9:
            report.violations.append(Violation(
                "width", ERROR,
                f"track width {seg.width:.3f} mm < {rules.min_trace:.3f} mm",
                seg.start))


def _check_drills(board, rules, report):
    seen = set()
    for via in board.vias:
        if via.drill < rules.min_via_drill - 1e-9:
            report.violations.append(Violation(
                "drill", ERROR,
                f"via drill {via.drill:.2f} mm < {rules.min_via_drill:.2f} mm",
                (via.x, via.y)))
        ring = (via.size - via.drill) / 2.0
        if ring < rules.min_via_ring - 1e-9:
            report.violations.append(Violation(
                "drill", ERROR,
                f"via annular ring {ring:.3f} mm < {rules.min_via_ring:.3f} mm",
                (via.x, via.y)))
    for fp, pad in board.pads():
        if pad.drill is None:
            continue
        key = (round(pad.drill[0], 4), round(fp.x, 4), round(fp.y, 4))
        if key in seen:
            continue
        seen.add(key)
        d = min(pad.drill)
        cx, cy = fp.pad_center(pad)
        if d < rules.min_drill - 1e-9:
            report.violations.append(Violation(
                "drill", ERROR,
                f"{fp.ref}.{pad.number} drill {d:.2f} mm < {rules.min_drill:.2f} mm",
                (cx, cy)))
        ring = (min(pad.w, pad.h) - d) / 2.0
        if pad.type == "thru_hole" and ring < rules.min_via_ring - 1e-9:
            report.violations.append(Violation(
                "drill", ERROR,
                f"{fp.ref}.{pad.number} annular ring {ring:.3f} mm < {rules.min_via_ring:.3f} mm",
                (cx, cy)))


def _check_edge(board, rules, items, report):
    edges = [(line.start, line.end) for line in board.gr_lines
             if line.layer == "Edge.Cuts"]
    if not edges:
        return
    hits = 0
    for item in items:
        if item.kind == "zone":
            continue
        bbox = item.shape.bbox()
        smallest = 1e9
        nearest = None
        for a, b in edges:
            if bbox[0] > max(a[0], b[0]) + 5 or bbox[2] < min(a[0], b[0]) - 5:
                pass
            d = _shape_seg_gap(item.shape, a, b)
            if d < smallest:
                smallest = d
                nearest = a
        if smallest < rules.edge_clearance - 1e-6:
            hits += 1
            if hits <= 100:
                report.violations.append(Violation(
                    "edge", ERROR,
                    f"{item.label} is {smallest:.3f} mm from the board edge "
                    f"< {rules.edge_clearance:.3f} mm", nearest or (0, 0)))


def _shape_seg_gap(shape, a, b):
    if isinstance(shape, Cap):
        return seg_seg_dist(shape.a, shape.b, a, b) - shape.r
    best = 1e9
    for e in shape.edges():
        d = seg_seg_dist(e[0], e[1], a, b)
        if d < best:
            best = d
    return best


def _check_connectivity(board, items, report):
    """Union-find over copper that touches, then verify every net is one piece."""
    parent = {}

    def find(x):
        root = x
        while parent[root] != root:
            root = parent[root]
        while parent[x] != root:
            parent[x], x = root, parent[x]
        return root

    def union(x, y):
        rx, ry = find(x), find(y)
        if rx != ry:
            parent[rx] = ry

    for item in items:
        parent[id(item)] = id(item)

    # one physical feature spread over several layers (through-hole pad, via)
    by_uid = {}
    for item in items:
        by_uid.setdefault(item.uid, []).append(item)
    first_of = {}
    for uid, group in by_uid.items():
        head = group[0]
        first_of[uid] = head
        for other in group[1:]:
            parent[id(other)] = id(head)

    by_net = {}
    for item in items:
        if item.net:
            by_net.setdefault(item.net, []).append(item)

    grid = Grid(cell=1.0)
    for item in items:
        grid.insert(item, item.shape.bbox())
    lookup = {id(item): item for item in items}

    checked = 0
    for net, group in by_net.items():
        if len({(i.ref, i.pad_number) for i in group} | {None}) == 1 and all(
                i.kind == "pad" for i in group):
            pass
        for item in group:
            bbox = item.shape.bbox()
            pad_box = (bbox[0] - 0.02, bbox[1] - 0.02, bbox[2] + 0.02, bbox[3] + 0.02)
            for other in grid.candidates(pad_box):
                if other is item or other.net != net:
                    continue
                if other.layer != item.layer:
                    continue
                if shape_gap(item.shape, other.shape) <= 1e-6:
                    union(id(item), id(other))
                    checked += 1

    report.checked["connectivity_pairs"] = checked

    for net, group in by_net.items():
        pads = [i for i in group if i.kind == "pad"]
        if len(pads) < 2:
            continue
        roots = {find(id(i)) for i in group}
        if len(roots) > 1:
            islands = _islands(group, parent, find)
            missing = sum(1 for island in islands if not any(i.kind == "pad" for i in island))
            report.violations.append(Violation(
                "unconnected", ERROR,
                f"net '{net}' is split into {len(roots)} islands "
                f"({len(group)} copper items, {len(pads)} pads)",
                _first_center(group[0]),
                (net,)))
            for island in islands:
                if not any(i.kind == "pad" for i in island):
                    report.violations.append(Violation(
                        "unconnected", WARNING,
                        f"net '{net}' has a floating copper island "
                        f"({len(island)} item(s), no pad)",
                        _first_center(island[0]), (net,)))


def _first_center(item):
    shape = item.shape
    if isinstance(shape, Cap):
        return shape.center
    return (sum(p[0] for p in shape.pts) / len(shape.pts),
            sum(p[1] for p in shape.pts) / len(shape.pts))


def _islands(group, parent, find):
    buckets = {}
    for item in group:
        buckets.setdefault(find(id(item)), []).append(item)
    return list(buckets.values())


def _check_hole_to_hole(board, rules, report):
    """Drill centres must stay apart regardless of net (drill, not clearance)."""
    holes = []
    for via in board.vias:
        holes.append((via.x, via.y, via.drill, f"via@{via.x:.2f},{via.y:.2f}"))
    seen = set()
    for fp, pad in board.pads():
        if not pad.drill:
            continue
        cx, cy = fp.pad_center(pad)
        key = (round(cx, 3), round(cy, 3), round(min(pad.drill), 3))
        if key in seen:
            continue
        seen.add(key)
        holes.append((cx, cy, min(pad.drill), f"{fp.ref}.{pad.number}"))
    for i in range(len(holes)):
        x1, y1, d1, n1 = holes[i]
        for j in range(i + 1, len(holes)):
            x2, y2, d2, n2 = holes[j]
            gap = ((x1 - x2) ** 2 + (y1 - y2) ** 2) ** 0.5 - d1 / 2.0 - d2 / 2.0
            if gap < rules.hole_to_hole - 1e-6:
                report.violations.append(Violation(
                    "hole_to_hole", ERROR,
                    f"drills {n1} and {n2} are {gap:.3f} mm apart "
                    f"< {rules.hole_to_hole:.3f} mm",
                    ((x1 + x2) / 2, (y1 + y2) / 2), (n1, n2)))


def _check_courtyards(board, report):
    boxes = []
    for fp in board.footprints:
        boxes.append((fp.ref, fp.courtyard(), fp))
    for i in range(len(boxes)):
        r1, b1, f1 = boxes[i]
        for j in range(i + 1, len(boxes)):
            r2, b2, f2 = boxes[j]
            ox = min(b1[2], b2[2]) - max(b1[0], b2[0])
            oy = min(b1[3], b2[3]) - max(b1[1], b2[1])
            if ox > 0.05 and oy > 0.05:
                report.violations.append(Violation(
                    "courtyard", WARNING,
                    f"{r1} and {r2} courtyards overlap by {ox:.2f}x{oy:.2f} mm",
                    ((max(b1[0], b2[0]) + min(b1[2], b2[2])) / 2,
                     (max(b1[1], b2[1]) + min(b1[3], b2[3])) / 2),
                    (r1, r2)))


def _check_silk(board, report):
    pads = []
    for fp in board.footprints:
        for pad in fp.pads:
            if any(l.endswith(".Mask") for l in pad.layers) or "*.Mask" in pad.layers:
                pads.append((fp, pad))
    for fp in board.footprints:
        for g in fp.graphics:
            if g.layer not in ("F.SilkS", "B.SilkS"):
                continue
            if g.kind != "line":
                continue
            (x1, y1), (x2, y2) = g.points
            a = fp.to_board(x1, y1)
            b = fp.to_board(x2, y2)
            for ofp, pad in pads:
                if ofp is fp:
                    continue
                center = ofp.pad_center(pad)
                poly = ofp.pad_polygon(pad)
                gap = min(seg_seg_dist(a, b, e[0], e[1]) for e in Poly(poly).edges())
                if gap < 0.02:
                    report.violations.append(Violation(
                        "silk", WARNING,
                        f"silkscreen of {fp.ref} crosses pad {ofp.ref}.{pad.number}",
                        center, (fp.ref, ofp.ref)))


# --------------------------------------------------------------------------- #

def net_components(board, rules: Rules | None = None):
    """Group copper into electrically-connected components, per net.

    Returns ``{net: [[item, ...], ...]}`` with components ordered largest first.
    Used by the checker and by the post-pour stitching pass.
    """
    items = collect_copper(board)
    parent = {id(i): id(i) for i in items}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    for group in _group_by_uid(items).values():
        head = group[0]
        for other in group[1:]:
            parent[id(other)] = id(head)

    by_net = {}
    for item in items:
        if item.net:
            by_net.setdefault(item.net, []).append(item)

    grid = Grid(cell=1.0)
    for item in items:
        grid.insert(item, item.shape.bbox())
    for net, group in by_net.items():
        for item in group:
            for other in grid.candidates(item.shape.bbox()):
                if other is item or other.net != net or other.layer != item.layer:
                    continue
                if shape_gap(item.shape, other.shape) <= 1e-6:
                    union(id(item), id(other))

    out = {}
    for net, group in by_net.items():
        buckets = {}
        for item in group:
            buckets.setdefault(find(id(item)), []).append(item)
        comps = sorted(buckets.values(), key=len, reverse=True)
        out[net] = comps
    return out


def _group_by_uid(items):
    groups = {}
    for item in items:
        groups.setdefault(item.uid, []).append(item)
    return groups


def outline_gap_summary(board):
    """Distance from the board outline to the nearest copper, in mm."""
    items = collect_copper(board)
    edges = [(line.start, line.end) for line in board.gr_lines
             if line.layer == "Edge.Cuts"]
    if not edges or not items:
        return None
    best = 1e9
    for item in items:
        if item.kind == "zone":
            continue
        for a, b in edges:
            d = _shape_seg_gap(item.shape, a, b)
            if d < best:
                best = d
    return best


def net_lengths(board):
    """Copper length per net per layer - a cheap way to spot a silly route."""
    out = {}
    for seg in board.segments:
        out.setdefault(seg.net or "", {}).setdefault(seg.layer, 0.0)
        out[seg.net or ""][seg.layer] += seg.length()
    return {net: {layer: round(v, 2) for layer, v in layers.items()}
            for net, layers in out.items()}
