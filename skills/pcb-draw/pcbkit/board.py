"""Board model and KiCad ``.kicad_pcb`` writer/reader.

Design notes
------------
* All geometry is stored in millimetres, board frame, Y pointing down
  (KiCad's convention).
* A footprint's own pads and graphics are stored in the footprint's *local*
  frame exactly like KiCad does: rotating the footprint is a placement-time
  transform, not something baked into the stored numbers.  Absolute geometry for
  checks/plots is derived on demand.
* KiCad 10 (``version 20260206``) identifies nets by *name* on every object --
  there is no top-level ``(net ...)`` table anymore -- which is what this writer
  emits.  ``pin_numbers`` etc. are omitted on purpose: pcbnew regenerates them.
"""

from __future__ import annotations

import math
import uuid as _uuidlib
from typing import Iterable, Sequence

from . import sexpr
from .sexpr import Atom, Node, Str
from .units import deg_norm, fmt, mm, rot

FILE_VERSION = 20241229          # KiCad 9.0 board file format (also read by 10)
GENERATOR = "pcbkit"
GENERATOR_VERSION = "1.0"
#: KiCad 9 is the oldest release that reads this format; KiCad 10 opens it and
#: migrates on save.  Writing the *older* format is the compatible direction:
#: KiCad cannot read files written by a newer release.

COPPER = ("F.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu", "B.Cu")

# Standard, complete-enough layer table.  ``B.Cu`` keeps the number pcbnew 10
# writes for a two-layer board.
_BASE_LAYERS = [
    (0, "F.Cu", "signal", "Top Layer"),
    (2, "B.Cu", "signal", "Bottom Layer"),
    (9, "F.Adhes", "user", None),
    (11, "B.Adhes", "user", None),
    (13, "F.Paste", "user", None),
    (15, "B.Paste", "user", None),
    (5, "F.SilkS", "user", "Top Overlay"),
    (7, "B.SilkS", "user", "Bottom Overlay"),
    (1, "F.Mask", "user", "Top Solder"),
    (3, "B.Mask", "user", "Bottom Solder"),
    (17, "Dwgs.User", "user", None),
    (19, "Cmts.User", "user", None),
    (21, "Eco1.User", "user", None),
    (23, "Eco2.User", "user", None),
    (25, "Edge.Cuts", "user", None),
    (27, "Margin", "user", None),
    (31, "F.CrtYd", "user", None),
    (29, "B.CrtYd", "user", None),
    (35, "F.Fab", "user", None),
    (33, "B.Fab", "user", None),
    (39, "User.1", "user", None),
    (41, "User.2", "user", None),
    (43, "User.3", "user", None),
    (45, "User.4", "user", None),
]


def _uuid() -> str:
    return str(_uuidlib.uuid4())


def _xy(x, y) -> Node:
    return Node("xy", Atom(fmt(x)), Atom(fmt(y)))


def _pts(points: Sequence[tuple[float, float]]) -> Node:
    return Node("pts", *[_xy(x, y) for x, y in points])


def _stroke(width: float = 0.1, kind: str = "solid") -> Node:
    return Node("stroke", Node("width", Atom(fmt(width))), Node("type", Atom(kind)))


# --------------------------------------------------------------------------- #
# Copper / graphics primitives
# --------------------------------------------------------------------------- #

class Pad:
    """One pad inside a footprint (local coordinates)."""

    __slots__ = ("number", "type", "shape", "x", "y", "w", "h", "drill",
                 "rratio", "layers", "net", "angle", "offset", "paste_ratio")

    def __init__(self, number, x=0.0, y=0.0, w=0.6, h=0.6, *, shape="roundrect",
                 type="smd", drill=None, net=None, layers=None, angle=0.0,
                 rratio=0.25, offset=None):
        self.number = str(number)
        self.type = type                      # 'smd' | 'thru_hole' | 'np_thru_hole'
        self.shape = shape                    # 'rect' | 'roundrect' | 'oval' | 'circle' | 'trapezoid'
        self.x, self.y = float(x), float(y)
        self.w, self.h = float(w), float(h)
        self.drill = drill                    # None or (dx, dy)
        self.rratio = float(rratio)
        self.net = net
        self.angle = float(angle)
        self.offset = offset
        self.paste_ratio = 1.0
        if layers is not None:
            self.layers = list(layers)
        elif type == "thru_hole" or type == "np_thru_hole":
            self.layers = ["*.Cu", "*.Mask"]
        else:
            self.layers = ["F.Cu", "F.Paste", "F.Mask"]

    def corners_local(self):
        """Rotated rectangle corners in the footprint's local frame."""
        hw, hh = self.w / 2.0, self.h / 2.0
        pts = [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]
        if self.angle:
            pts = [rot(px, py, self.angle) for px, py in pts]
        return [(self.x + px, self.y + py) for px, py in pts]


class Graphic:
    """A footprint graphic line/rect/circle on silk, fab, courtyard or user layer."""

    __slots__ = ("kind", "layer", "width", "points")

    def __init__(self, kind, layer, points, width=0.12):
        self.kind = kind          # 'line' | 'rect' | 'circle'
        self.layer = layer
        self.points = list(points)
        self.width = float(width)


class Footprint:
    def __init__(self, lib_id, x=0.0, y=0.0, angle=0.0, *, ref="", value="",
                 layer="F.Cu", attr=None):
        self.lib_id = lib_id
        self.x, self.y = float(x), float(y)
        self.angle = deg_norm(angle)
        self.ref = ref
        self.value = value
        self.layer = layer
        self.attr = attr
        self.pads: list[Pad] = []
        self.graphics: list[Graphic] = []
        self.props = {}                     # extra (property "Name" "Value")

    # -- geometry -----------------------------------------------------------
    def to_board(self, lx: float, ly: float) -> tuple[float, float]:
        if self.angle:
            lx, ly = rot(lx, ly, self.angle)
        return self.x + lx, self.y + ly

    def pad_center(self, pad: Pad) -> tuple[float, float]:
        return self.to_board(pad.x, pad.y)

    def pad_polygon(self, pad: Pad):
        """Absolute corners of a rectangular pad."""
        return [self.to_board(px, py) for px, py in pad.corners_local()]

    def pad(self, number) -> Pad:
        for p in self.pads:
            if p.number == str(number):
                return p
        raise KeyError(f"{self.ref or self.lib_id} has no pad {number!r}")

    def courtyard(self):
        """Axis-aligned bounding box of pads + courtyard graphics (absolute)."""
        pts = []
        for g in self.graphics:
            if g.layer in ("F.CrtYd", "B.CrtYd"):
                if g.kind in ("line", "circle"):
                    pts.extend(self.to_board(px, py) for px, py in g.points)
                elif g.kind == "rect":
                    x1, y1, x2, y2 = g.points
                    pts.extend(self.to_board(px, py)
                               for px, py in ((x1, y1), (x2, y1), (x2, y2), (x1, y2)))
        if not pts:
            for p in self.pads:
                pts.extend(self.pad_polygon(p))
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        return (min(xs), min(ys), max(xs), max(ys))

    def set_net(self, number, net):
        self.pad(number).net = net
        return self

    def pins(self, mapping: dict):
        """Assign nets by pad number: ``fp.pins({'1': 'VCC', '2': 'GND'})``."""
        for number, net in mapping.items():
            self.set_net(number, net)
        return self

    # -- serialisation ------------------------------------------------------
    def to_node(self, net_ids=None) -> Node:
        net_ids = net_ids or {}
        node = Node("footprint", Str(self.lib_id))
        node.add(Node("layer", Str(self.layer)))
        node.add(Node("uuid", Str(_uuid())))
        if self.angle:
            node.add(Node("at", Atom(fmt(self.x)), Atom(fmt(self.y)), Atom(fmt(self.angle))))
        else:
            node.add(Node("at", Atom(fmt(self.x)), Atom(fmt(self.y))))
        if self.attr:
            node.add(Node("attr", *[Atom(a) for a in self.attr.split()]))
        ref_dy = self._ref_offset()
        node.add(self._property("Reference", self.ref, "F.SilkS", hide=False,
                                dx=0, dy=ref_dy, size=0.85))
        node.add(self._property("Value", self.value, "F.Fab", hide=True,
                                dx=0, dy=2.2, size=1.0))
        for name, value in self.props.items():
            node.add(self._property(name, value, "F.Fab", hide=True, dx=0, dy=0, size=1.0))
        for g in self.graphics:
            node.add(self._graphic_node(g))
        for pad in self.pads:
            node.add(self._pad_node(pad, net_ids))
        return node

    def _ref_offset(self):
        """Place the reference designator just above the courtyard."""
        top = 0.0
        for g in self.graphics:
            if g.layer not in ("F.CrtYd", "B.CrtYd"):
                continue
            if g.kind in ("line", "circle"):
                ys = [p[1] for p in g.points]
            elif g.kind == "rect":
                ys = [g.points[1], g.points[3]]
            else:
                continue
            if ys:
                top = max(top, max(abs(y) for y in ys))
        if top == 0.0:
            for pad in self.pads:
                top = max(top, abs(pad.y) + pad.h / 2.0)
        return -(top + 0.6)

    def _property(self, name, value, layer, hide, dx, dy, size):
        node = Node("property", Str(name), Str(value))
        node.add(Node("at", Atom(fmt(dx)), Atom(fmt(dy)), Atom("0")))
        node.add(Node("layer", Str(layer)))
        if hide:
            node.add(Node("hide", Atom("yes")))
        node.add(Node("uuid", Str(_uuid())))
        node.add(Node("effects", Node("font",
                                      Node("size", Atom(fmt(size)), Atom(fmt(size))))))
        return node

    def _graphic_node(self, g: Graphic) -> Node:
        if g.kind == "line":
            (x1, y1), (x2, y2) = g.points
            node = Node("fp_line",
                        Node("start", Atom(fmt(x1)), Atom(fmt(y1))),
                        Node("end", Atom(fmt(x2)), Atom(fmt(y2))))
        elif g.kind == "rect":
            x1, y1, x2, y2 = g.points
            node = Node("fp_rect",
                        Node("start", Atom(fmt(x1)), Atom(fmt(y1))),
                        Node("end", Atom(fmt(x2)), Atom(fmt(y2))))
        elif g.kind == "circle":
            cx, cy, r = g.points
            node = Node("fp_circle",
                        Node("center", Atom(fmt(cx)), Atom(fmt(cy))),
                        Node("end", Atom(fmt(cx + r)), Atom(fmt(cy))))
        else:
            raise ValueError(f"unsupported graphic kind {g.kind!r}")
        node.add(_stroke(g.width))
        node.add(Node("layer", Str(g.layer)))
        node.add(Node("uuid", Str(_uuid())))
        return node

    def _pad_node(self, pad: Pad, net_ids=None) -> Node:
        net_ids = net_ids or {}
        node = Node("pad", Str(pad.number), Atom(pad.type), Atom(pad.shape))
        # pcbnew stores the pad *position* in the footprint's unrotated frame but
        # the pad *angle* in absolute board degrees, so the footprint rotation
        # has to be folded into the angle here.
        abs_angle = deg_norm(self.angle + pad.angle)
        if abs_angle:
            node.add(Node("at", Atom(fmt(pad.x)), Atom(fmt(pad.y)),
                          Atom(fmt(abs_angle))))
        else:
            node.add(Node("at", Atom(fmt(pad.x)), Atom(fmt(pad.y))))
        node.add(Node("size", Atom(fmt(pad.w)), Atom(fmt(pad.h))))
        if pad.drill is not None:
            dx, dy = pad.drill
            if abs(dx - dy) < 1e-9 and pad.shape != "oval":
                # circular holes are written bare: (drill 0.8)
                node.add(Node("drill", Atom(fmt(dx))))
            else:
                node.add(Node("drill", Atom("oval"), Atom(fmt(dx)), Atom(fmt(dy))))
        node.add(Node("layers", *[Str(layer) for layer in pad.layers]))
        if pad.shape == "roundrect":
            node.add(Node("roundrect_rratio", Atom(fmt(pad.rratio))))
        if pad.offset:
            node.add(Node("drill", Atom("offset"), Atom(fmt(pad.offset[0])),
                          Atom(fmt(pad.offset[1]))))
        if pad.net:
            node.add(Node("net", Atom(str(net_ids.get(pad.net, 0))), Str(pad.net)))
        node.add(Node("uuid", Str(_uuid())))
        return node


# --------------------------------------------------------------------------- #
# Board-level primitives
# --------------------------------------------------------------------------- #

class Segment:
    __slots__ = ("start", "end", "width", "layer", "net")

    def __init__(self, start, end, width, layer, net=None):
        self.start = (float(start[0]), float(start[1]))
        self.end = (float(end[0]), float(end[1]))
        self.width = float(width)
        self.layer = layer
        self.net = net

    def length(self):
        (x1, y1), (x2, y2) = self.start, self.end
        return math.hypot(x2 - x1, y2 - y1)

    def to_node(self, net_ids=None):
        net_ids = net_ids or {}
        node = Node("segment",
                    Node("start", Atom(fmt(self.start[0])), Atom(fmt(self.start[1]))),
                    Node("end", Atom(fmt(self.end[0])), Atom(fmt(self.end[1]))),
                    Node("width", Atom(fmt(self.width))),
                    Node("layer", Str(self.layer)))
        if self.net:
            node.add(Node("net", Atom(str(net_ids.get(self.net, 0)))))
        node.add(Node("uuid", Str(_uuid())))
        return node


class Via:
    __slots__ = ("x", "y", "size", "drill", "layers", "net")

    def __init__(self, x, y, size=0.6, drill=0.3, net=None, layers=("F.Cu", "B.Cu")):
        self.x, self.y = float(x), float(y)
        self.size = float(size)
        self.drill = float(drill)
        self.layers = tuple(layers)
        self.net = net

    def to_node(self, net_ids=None):
        net_ids = net_ids or {}
        node = Node("via",
                    Node("at", Atom(fmt(self.x)), Atom(fmt(self.y))),
                    Node("size", Atom(fmt(self.size))),
                    Node("drill", Atom(fmt(self.drill))),
                    Node("layers", *[Str(layer) for layer in self.layers]))
        if self.net:
            node.add(Node("net", Atom(str(net_ids.get(self.net, 0)))))
        node.add(Node("uuid", Str(_uuid())))
        return node


class Zone:
    __slots__ = ("net", "layer", "outline", "clearance", "min_thickness",
                 "thermal_gap", "thermal_width", "priority", "filled", "island_removal")

    def __init__(self, net, layer, outline, *, clearance=0.3, min_thickness=0.25,
                 thermal_gap=0.3, thermal_width=0.5, priority=1, filled=None,
                 island_removal=1):
        self.net = net
        self.layer = layer
        self.outline = [(float(x), float(y)) for x, y in outline]
        self.clearance = float(clearance)
        self.min_thickness = float(min_thickness)
        self.thermal_gap = float(thermal_gap)
        self.thermal_width = float(thermal_width)
        self.priority = int(priority)
        self.filled = filled          # list of polygons (list of pts) or None
        self.island_removal = island_removal

    def to_node(self, net_ids=None) -> Node:
        net_ids = net_ids or {}
        node = Node("zone")
        if self.net:
            node.add(Node("net", Atom(str(net_ids.get(self.net, 0)))))
            node.add(Node("net_name", Str(self.net)))
        node.add(Node("layer", Str(self.layer)))
        node.add(Node("uuid", Str(_uuid())))
        node.add(Node("hatch", Atom("edge"), Atom("0.508")))
        node.add(Node("connect_pads", Node("clearance", Atom(fmt(self.clearance)))))
        node.add(Node("min_thickness", Atom(fmt(self.min_thickness))))
        node.add(Node("filled_areas_thickness", Atom("no")))
        node.add(Node("fill", Atom("yes"),
                      Node("thermal_gap", Atom(fmt(self.thermal_gap))),
                      Node("thermal_bridge_width", Atom(fmt(self.thermal_width)))))
        node.add(Node("polygon", _pts(self.outline)))
        for poly in (self.filled or []):
            node.add(Node("filled_polygon", Node("layer", Str(self.layer)), _pts(poly)))
        return node


class GrLine:
    __slots__ = ("start", "end", "width", "layer")

    def __init__(self, start, end, width=0.1, layer="Edge.Cuts"):
        self.start = (float(start[0]), float(start[1]))
        self.end = (float(end[0]), float(end[1]))
        self.width = float(width)
        self.layer = layer

    def to_node(self):
        return Node("gr_line",
                    Node("start", Atom(fmt(self.start[0])), Atom(fmt(self.start[1]))),
                    Node("end", Atom(fmt(self.end[0])), Atom(fmt(self.end[1]))),
                    _stroke(self.width),
                    Node("layer", Str(self.layer)),
                    Node("uuid", Str(_uuid())))


class GrText:
    __slots__ = ("text", "x", "y", "layer", "size", "angle", "thickness")

    def __init__(self, text, x, y, *, layer="F.SilkS", size=1.0, angle=0.0, thickness=0.15):
        self.text = text
        self.x, self.y = float(x), float(y)
        self.layer = layer
        self.size = float(size)
        self.angle = float(angle)
        self.thickness = float(thickness)

    def to_node(self):
        node = Node("gr_text", Str(self.text),
                    Node("at", Atom(fmt(self.x)), Atom(fmt(self.y)),
                         Atom(fmt(self.angle)) if self.angle else Atom("0")))
        node.add(Node("layer", Str(self.layer)))
        node.add(Node("uuid", Str(_uuid())))
        node.add(Node("effects",
                      Node("font", Node("size", Atom(fmt(self.size)), Atom(fmt(self.size))),
                           Node("thickness", Atom(fmt(self.thickness)))),
                      Node("justify", Atom("left"))))
        return node


# --------------------------------------------------------------------------- #
# Board
# --------------------------------------------------------------------------- #

class Board:
    def __init__(self, *, layers=2, thickness=1.6, title="", paper="A4"):
        self.copper_layers = [COPPER[0], COPPER[-1]] if layers == 2 else \
            [COPPER[0], "In1.Cu", "In2.Cu", COPPER[-1]][:layers]
        self.thickness = thickness
        self.title = title
        self.paper = paper
        self.footprints: list[Footprint] = []
        self.segments: list[Segment] = []
        self.vias: list[Via] = []
        self.zones: list[Zone] = []
        self.gr_lines: list[GrLine] = []
        self.gr_texts: list[GrText] = []
        self._refcount = {}

    # -- construction -------------------------------------------------------
    def add(self, footprint: Footprint) -> Footprint:
        if not footprint.ref:
            prefix = ''.join(c for c in footprint.lib_id.split(":")[-1] if c.isalpha())[:1].upper() or "U"
            prefix = PREFIX_HINTS.get(footprint.lib_id.split(":")[-1].split("_")[0], prefix)
            self._refcount[prefix] = self._refcount.get(prefix, 0) + 1
            footprint.ref = f"{prefix}{self._refcount[prefix]}"
        self.footprints.append(footprint)
        return footprint

    def place(self, template: Footprint, ref, value, at, angle=0.0, pins=None,
              layer="F.Cu") -> Footprint:
        """Clone a library footprint onto the board.

        ``pins`` maps pad numbers to net names, e.g. ``{"1": "3V3", "2": "GND"}``.
        """
        import copy
        fp = copy.deepcopy(template)
        fp.ref, fp.value = ref, value
        fp.x, fp.y, fp.angle = float(at[0]), float(at[1]), deg_norm(angle)
        fp.layer = layer
        for pad in fp.pads:
            pad.net = None
        if pins:
            fp.pins(pins)
        self.footprints.append(fp)
        return fp

    def segment(self, start, end, width, layer="F.Cu", net=None) -> Segment:
        seg = Segment(start, end, width, layer, net)
        self.segments.append(seg)
        return seg

    def via(self, x, y, *, size=0.6, drill=0.3, net=None) -> Via:
        v = Via(x, y, size, drill, net)
        self.vias.append(v)
        return v

    def board_edge(self, rect, width=0.1):
        """Close the board outline from ``(x1, y1, x2, y2)``."""
        x1, y1, x2, y2 = rect
        corners = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
        for i in range(4):
            self.gr_lines.append(GrLine(corners[i], corners[(i + 1) % 4], width))
        return rect

    def text(self, text, x, y, **kwargs) -> GrText:
        t = GrText(text, x, y, **kwargs)
        self.gr_texts.append(t)
        return t

    # -- queries ------------------------------------------------------------
    @property
    def nets(self):
        seen = []
        for fp in self.footprints:
            for pad in fp.pads:
                if pad.net and pad.net not in seen:
                    seen.append(pad.net)
        for seg in self.segments:
            if seg.net and seg.net not in seen:
                seen.append(seg.net)
        for v in self.vias:
            if v.net and v.net not in seen:
                seen.append(v.net)
        for z in self.zones:
            if z.net and z.net not in seen:
                seen.append(z.net)
        return seen

    def pads(self) -> Iterable[tuple[Footprint, Pad]]:
        for fp in self.footprints:
            for pad in fp.pads:
                yield fp, pad

    def net_pads(self, net: str):
        return [(fp, pad) for fp, pad in self.pads() if pad.net == net]

    def outline_points(self):
        pts = []
        for line in self.gr_lines:
            if line.layer == "Edge.Cuts":
                pts.append(line.start)
                pts.append(line.end)
        return pts

    def bounding_box(self):
        pts = self.outline_points()
        if not pts:
            pts = [(0, 0), (0, 0)]
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        return (min(xs), min(ys), max(xs), max(ys))

    def stats(self):
        return {
            "footprints": len(self.footprints),
            "pads": sum(len(fp.pads) for fp in self.footprints),
            "segments": len(self.segments),
            "vias": len(self.vias),
            "zones": len(self.zones),
            "nets": len(self.nets),
            "size_mm": [round(self.bounding_box()[2] - self.bounding_box()[0], 3),
                        round(self.bounding_box()[3] - self.bounding_box()[1], 3)],
        }

    # -- serialisation ------------------------------------------------------
    def to_node(self) -> Node:
        net_ids = self.net_ids()
        root = Node("kicad_pcb",
                    Node("version", Atom(str(FILE_VERSION))),
                    Node("generator", Str(GENERATOR)),
                    Node("generator_version", Str(GENERATOR_VERSION)))
        root.add(Node("general", Node("thickness", Atom(fmt(self.thickness)))))
        root.add(Node("paper", Str(self.paper)))
        root.add(self._layers_node())
        root.add(Node("setup", Node("pad_to_mask_clearance", Atom("0"))))
        root.add(Node("net", Atom("0"), Str("")))
        for name, code in net_ids.items():
            root.add(Node("net", Atom(str(code)), Str(name)))
        for fp in self.footprints:
            root.add(fp.to_node(net_ids))
        for line in self.gr_lines:
            root.add(line.to_node())
        for text in self.gr_texts:
            root.add(text.to_node())
        for seg in self.segments:
            root.add(seg.to_node(net_ids))
        for via in self.vias:
            root.add(via.to_node(net_ids))
        for zone in self.zones:
            root.add(zone.to_node(net_ids))
        return root

    def net_ids(self) -> dict:
        """Stable name -> net-code map (0 is always the unconnected net)."""
        return {name: index + 1 for index, name in enumerate(self.nets)}

    def _layers_node(self) -> Node:
        table = list(_BASE_LAYERS)
        if len(self.copper_layers) > 2:
            # Copper layer numbers are even, technical layers odd: F.Cu=0,
            # In1.Cu=4, In2.Cu=6, ... with B.Cu fixed at 2.
            inner = [layer for layer in self.copper_layers if layer not in ("F.Cu", "B.Cu")]
            table = [(0, "F.Cu", "signal", "Top Layer"), (2, "B.Cu", "signal", "Bottom Layer")]
            for i, name in enumerate(inner, start=1):
                table.append((2 * i + 2, name, "signal", None))
            table.extend(row for row in _BASE_LAYERS if row[1] not in ("F.Cu", "B.Cu"))
        node = Node("layers")
        for number, name, kind, alias in table:
            items = [Atom(str(number)), Str(name), Atom(kind)]
            if alias:
                items.append(Str(alias))
            node.add(Node(*items))
        return node

    def save(self, path):
        text = sexpr.dumps(self.to_node())
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
        return path

    # -- loading ------------------------------------------------------------
    @classmethod
    def load(cls, path):
        root = sexpr.parse_file(path)
        board = cls()
        board.footprints.clear()
        general = root.first("general")
        if general and general.get("thickness"):
            board.thickness = float(general.scalar("thickness", default=1.6))

        # v9 and older files carry a (net CODE "NAME") table and refer to nets
        # by code; v10 dropped the table and uses names directly.
        net_table = {}
        for node in root.nodes("net"):
            code = node.items[0].text if node.items else ""
            name = node.items[1].text if len(node.items) > 1 else ""
            net_table[code] = name

        def net_of(node):
            ref = node.first("net")
            if ref is None:
                return None
            if len(ref.items) > 1 and isinstance(ref.items[1], Str):
                return ref.items[1].text or None
            code = ref.items[0].text
            return net_table.get(code, None) or None

        for node in root.nodes("footprint"):
            board.footprints.append(_footprint_from_node(node, net_of))
        for node in root.nodes("segment"):
            board.segments.append(Segment(
                (float(node.get("start").items[0].text), float(node.get("start").items[1].text)),
                (float(node.get("end").items[0].text), float(node.get("end").items[1].text)),
                float(node.scalar("width")), node.scalar("layer"), net_of(node)))
        for node in root.nodes("via"):
            at = node.get("at")
            board.vias.append(Via(
                float(at.items[0].text), float(at.items[1].text),
                float(node.scalar("size")), float(node.scalar("drill")),
                net_of(node)))
        for node in root.nodes("gr_line"):
            start = node.get("start")
            end = node.get("end")
            board.gr_lines.append(GrLine(
                (float(start.items[0].text), float(start.items[1].text)),
                (float(end.items[0].text), float(end.items[1].text)),
                float(node.first("stroke").scalar("width")) if node.first("stroke") else 0.1,
                node.scalar("layer")))
        for node in root.nodes("gr_rect"):
            start, end = node.get("start"), node.get("end")
            if node.scalar("layer") == "Edge.Cuts":
                board.board_edge((float(start.items[0].text), float(start.items[1].text),
                                  float(end.items[0].text), float(end.items[1].text)))
        for node in root.nodes("zone"):
            board.zones.append(_zone_from_node(node, net_of))
        return board


PREFIX_HINTS = {
    "R": "R", "C": "C", "L": "L", "D": "D", "LED": "D", "SOT": "Q",
    "SOIC": "U", "TSSOP": "U", "QFN": "U", "LQFP": "U", "PinHeader": "J",
    "SOD": "D", "MountingHole": "H", "Crystal": "Y", "SW": "SW",
}


def _footprint_from_node(node: Node, net_of=None) -> Footprint:
    net_of = net_of or (lambda n: n.scalar("net"))
    at = node.first("at")
    x = float(at.items[0].text) if at else 0.0
    y = float(at.items[1].text) if at else 0.0
    angle = float(at.items[2].text) if at and len(at.items) > 2 else 0.0
    fp = Footprint(node.items[0].text, x, y, angle,
                   layer=node.scalar("layer", default="F.Cu"))
    for prop in node.nodes("property"):
        name, value = prop.items[0].text, prop.items[1].text
        if name == "Reference":
            fp.ref = value
        elif name == "Value":
            fp.value = value
    for text_node in node.nodes("fp_text"):
        kind = text_node.items[0].text
        value = text_node.items[1].text if len(text_node.items) > 1 else ""
        if kind == "reference":
            fp.ref = value
        elif kind == "value":
            fp.value = value
    for pad_node in node.nodes("pad"):
        pad = _pad_from_node(pad_node, net_of)
        # stored angle is absolute; keep it relative internally
        pad.angle = deg_norm(pad.angle - angle)
        fp.pads.append(pad)
    for kind in ("fp_line", "fp_rect", "fp_circle"):
        for gnode in node.nodes(kind):
            layer = gnode.scalar("layer", default="F.SilkS")
            width = 0.12
            if gnode.get("stroke"):
                width = float(gnode.first("stroke").scalar("width"))
            if kind == "fp_line":
                s, e = gnode.get("start"), gnode.get("end")
                fp.graphics.append(Graphic("line", layer, [
                    (float(s.items[0].text), float(s.items[1].text)),
                    (float(e.items[0].text), float(e.items[1].text))], width))
            elif kind == "fp_rect":
                s, e = gnode.get("start"), gnode.get("end")
                fp.graphics.append(Graphic("rect", layer, [
                    float(s.items[0].text), float(s.items[1].text),
                    float(e.items[0].text), float(e.items[1].text)], width))
    return fp


def _pad_from_node(node: Node, net_of=None) -> Pad:
    net_of = net_of or (lambda n: n.scalar("net"))
    at = node.first("at")
    x = float(at.items[0].text) if at else 0.0
    y = float(at.items[1].text) if at else 0.0
    angle = float(at.items[2].text) if at and len(at.items) > 2 else 0.0
    size = node.get("size")
    w = float(size.items[0].text)
    h = float(size.items[1].text) if len(size.items) > 1 else w
    drill = None
    dnode = node.first("drill")
    if dnode is not None:
        values = [i for i in dnode.items if isinstance(i, Atom) and _is_number(i.text)]
        if values:
            dx = float(values[0].text)
            dy = float(values[1].text) if len(values) > 1 else dx
            drill = (dx, dy)
    layers = []
    lnode = node.first("layers")
    if lnode is not None:
        layers = [i.text for i in lnode.items if isinstance(i, Str)]
    net = net_of(node)
    return Pad(node.items[0].text, x, y, w, h,
               shape=node.items[2].text if len(node.items) > 2 else "rect",
               type=node.items[1].text if len(node.items) > 1 else "smd",
               angle=angle, drill=drill, net=net, layers=layers)


def _is_number(text):
    try:
        float(text)
        return True
    except (TypeError, ValueError):
        return False


def _pts_of(node):
    pts = node.get("pts")
    if pts is None:
        return []
    out = []
    for xy in pts.nodes("xy"):
        out.append((float(xy.items[0].text), float(xy.items[1].text)))
    return out


def _zone_from_node(node: Node, net_of) -> Zone:
    net = None
    ref = node.first("net")
    if ref is not None:
        net = net_of(node)
    name_node = node.first("net_name")
    if name_node is not None and name_node.items:
        net = name_node.items[0].text or net
    layer = node.scalar("layer", default="F.Cu")
    clearance = 0.3
    cpads = node.first("connect_pads")
    if cpads is not None:
        clearance = float(cpads.scalar("clearance", default=0.3))
    filled = [_pts_of(fp) for fp in node.nodes("filled_polygon")]
    return Zone(net, layer, _pts_of(node.get("polygon")),
                clearance=clearance,
                min_thickness=float(node.scalar("min_thickness", default=0.25)),
                filled=[p for p in filled if len(p) >= 3] or None)
