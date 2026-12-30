"""Rs-274X Gerber and Excellon output, plus a JLCPCB-friendly fab bundle.

The header/format choices here are copied from an EasyEDA Pro export that this
workspace actually sent to JLCPCB and had made (``gerber/Gerber_TopLayer.GTL``:
``%FSLAX45Y45*%`` ``%MOMM*%``; ``gerber/Drill_PTH_Through.DRL``:
``M48 / METRIC,LZ / T01C0.30000 / G05 / G90 / X..Y.. / M30``), so the files this
module writes use the same dialect: absolute, metric, leading zeros omitted,
decimal-point drill coordinates.

Everything is copper/geometry; silk text is drawn with a built-in stroke font so
reference designators survive without KiCad.
"""

from __future__ import annotations

import math
import os
import zipfile

from .geom import Cap, Poly

MM6 = 1_000_000


# --------------------------------------------------------------------------- #
# A tiny stroke font: 5x7 cell, polylines in (col, row) with row 0 at the top
# --------------------------------------------------------------------------- #

_GLYPHS = {
    "0": [[(0, 0), (4, 0), (4, 6), (0, 6), (0, 0)]],
    "1": [[(1, 1), (2, 0), (2, 6)], [(1, 6), (3, 6)]],
    "2": [[(0, 0), (4, 0), (4, 3), (0, 3), (0, 6), (4, 6)]],
    "3": [[(0, 0), (4, 0), (4, 6), (0, 6)], [(4, 3), (0, 3)]],
    "4": [[(0, 0), (0, 3), (4, 3)], [(4, 0), (4, 6)]],
    "5": [[(4, 0), (0, 0), (0, 3), (4, 3), (4, 6), (0, 6)]],
    "6": [[(4, 0), (0, 0), (0, 6), (4, 6), (4, 3), (0, 3)]],
    "7": [[(0, 0), (4, 0), (4, 6)]],
    "8": [[(0, 0), (4, 0), (4, 6), (0, 6), (0, 0)], [(0, 3), (4, 3)]],
    "9": [[(0, 3), (4, 3), (4, 0), (0, 0), (0, 3)], [(4, 3), (4, 6), (0, 6)]],
    "A": [[(0, 6), (0, 2), (2, 0), (4, 2), (4, 6)], [(0, 4), (4, 4)]],
    "B": [[(0, 6), (0, 0), (3, 0), (4, 1), (4, 2), (3, 3), (0, 3)],
          [(3, 3), (4, 4), (4, 5), (3, 6), (0, 6)]],
    "C": [[(4, 0), (0, 0), (0, 6), (4, 6)]],
    "D": [[(0, 0), (0, 6), (3, 6), (4, 5), (4, 1), (3, 0), (0, 0)]],
    "E": [[(4, 0), (0, 0), (0, 6), (4, 6)], [(0, 3), (3, 3)]],
    "F": [[(4, 6), (0, 6), (0, 0)], [(0, 3), (3, 3)]],
    "G": [[(4, 0), (0, 0), (0, 6), (4, 6), (4, 3), (2, 3)]],
    "H": [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    "I": [[(1, 0), (3, 0)], [(2, 0), (2, 6)], [(1, 6), (3, 6)]],
    "J": [[(4, 0), (4, 6), (0, 6)]],
    "K": [[(0, 0), (0, 6)], [(4, 0), (0, 3), (4, 6)]],
    "L": [[(0, 0), (0, 6), (4, 6)]],
    "M": [[(0, 6), (0, 0), (2, 3), (4, 0), (4, 6)]],
    "N": [[(0, 6), (0, 0), (4, 6), (4, 0)]],
    "O": [[(0, 0), (4, 0), (4, 6), (0, 6), (0, 0)]],
    "P": [[(0, 6), (0, 0), (4, 0), (4, 3), (0, 3)]],
    "Q": [[(0, 0), (4, 0), (4, 6), (0, 6), (0, 0)], [(2, 4), (4, 6)]],
    "R": [[(0, 6), (0, 0), (4, 0), (4, 3), (0, 3)], [(1, 3), (4, 6)]],
    "S": [[(4, 0), (0, 0), (0, 3), (4, 3), (4, 6), (0, 6)]],
    "T": [[(0, 0), (4, 0)], [(2, 0), (2, 6)]],
    "U": [[(0, 0), (0, 6), (4, 6), (4, 0)]],
    "V": [[(0, 0), (2, 6), (4, 0)]],
    "W": [[(0, 0), (1, 6), (2, 3), (3, 6), (4, 0)]],
    "X": [[(0, 0), (4, 6)], [(4, 0), (0, 6)]],
    "Y": [[(0, 0), (2, 3), (4, 0)], [(2, 3), (2, 6)]],
    "Z": [[(0, 0), (4, 0), (0, 6), (4, 6)]],
    "-": [[(0, 3), (4, 3)]],
    "+": [[(0, 3), (4, 3)], [(2, 1), (2, 5)]],
    ".": [[(1, 6), (1.4, 6)]],
    "_": [[(0, 6), (4, 6)]],
    "/": [[(4, 0), (0, 6)]],
    ":": [[(1, 2), (1.4, 2)], [(1, 5), (1.4, 5)]],
    " ": [],
}


def text_strokes(text, x, y, size=1.0, *, angle=0.0, anchor="middle"):
    """Return polylines (mm) for a string drawn at ``size`` mm cap height."""
    text = str(text).upper()
    advance = size * 1.1
    width = advance * max(len(text), 0)
    if anchor == "middle":
        x0 = x - width / 2.0 + advance / 2.0
    elif anchor == "end":
        x0 = x - width + advance / 2.0
    else:
        x0 = x + advance / 2.0
    scale = size / 6.0
    out = []
    ca, sa = math.cos(math.radians(-angle)), math.sin(math.radians(-angle))
    for index, char in enumerate(text):
        glyph = _GLYPHS.get(char)
        if not glyph:
            continue
        cx = x0 + index * advance
        for poly in glyph:
            pts = []
            for col, row in poly:
                px = (cx + (col - 2) * scale) - x
                py = (y + (row - 3) * scale) - y
                pts.append((x + px * ca - py * sa, y + px * sa + py * ca))
            out.append(pts)
    return out


# --------------------------------------------------------------------------- #
# Gerber writer
# --------------------------------------------------------------------------- #

class GerberFile:
    def __init__(self, file_function, comment=""):
        self.file_function = file_function
        self.comment = comment
        self.apertures = {}
        self.body = []
        self.current = None
        self._need_flash_ready = False

    def _aperture(self, kind, *params):
        key = (kind, tuple(round(float(p), 4) for p in params))
        if key not in self.apertures:
            code = 10 + len(self.apertures)
            self.apertures[key] = code
        return self.apertures[key]

    def circle_aperture(self, diameter):
        return self._aperture("C", diameter)

    def select(self, code):
        if self.current != code:
            self.body.append(f"D{code}*")
            self.current = code

    def move(self, x, y):
        self.body.append(f"X{_i(x)}Y{_i(y)}D02*")

    def draw(self, x, y):
        self.body.append(f"X{_i(x)}Y{_i(y)}D01*")

    def flash(self, x, y):
        self.body.append(f"X{_i(x)}Y{_i(y)}D03*")

    def region(self, polygons):
        if not polygons:
            return
        self.select(self._aperture("C", 0.1))
        self.body.append("G36*")
        for poly in polygons:
            pts = list(poly)
            self.move(*pts[0])
            for pt in pts[1:]:
                self.draw(*pt)
            self.move(*pts[-1])
            self.draw(*pts[0])
        self.body.append("G37*")

    def polyline(self, pts, width):
        if len(pts) < 2:
            return
        self.select(self._aperture("C", width))
        self.move(*pts[0])
        for pt in pts[1:]:
            self.draw(*pt)

    def render(self):
        lines = ["%FSLAX46Y46*%", "%MOMM*%", f"%TF.FileFunction,{self.file_function}*%",
                 "%TF.Part,Single*%", "G04 pcbkit generated*", "G01*"]
        for (kind, params), code in sorted(self.apertures.items(), key=lambda kv: kv[1]):
            if kind == "C":
                lines.append(f"%ADD{code}C,{params[0]:.4f}*%")
            elif kind == "R":
                lines.append(f"%ADD{code}R,{params[0]:.4f}X{params[1]:.4f}*%")
            elif kind == "O":
                lines.append(f"%ADD{code}O,{params[0]:.4f}X{params[1]:.4f}*%")
        lines.append("%LPD*%")
        lines.extend(self.body)
        lines.append("M02*")
        return "\n".join(lines) + "\n"


def _i(mm_value):
    return int(round(float(mm_value) * MM6))


def _offset(points, dx, dy):
    return [(x + dx, y + dy) for x, y in points]


# --------------------------------------------------------------------------- #

def _pad_gerber_polys(board, side, expand=0.0):
    """Pad outlines per copper layer, expanded by ``expand`` (used for masks)."""
    out = []
    for fp in board.footprints:
        for pad in fp.pads:
            thru = pad.type in ("thru_hole", "np_thru_hole")
            if thru:
                layers = set(board.copper_layers)
            else:
                layers = {pad.layers[0] if pad.layers else "F.Cu"}
            if side not in layers and not (side == "F.Mask" and "F.Cu" in layers) \
                    and not (side == "B.Mask" and "B.Cu" in layers):
                continue
            cx, cy = fp.pad_center(pad)
            if pad.shape == "circle":
                pts = _circle_pts(cx, cy, pad.w / 2.0 + expand)
            elif pad.shape == "oval":
                pts = _oval_pts(cx, cy, pad.w + 2 * expand, pad.h + 2 * expand,
                                fp.angle + pad.angle)
            else:
                pts = fp.pad_polygon(pad)
                if expand:
                    pts = _expand(pts, expand)
            out.append(pts)
    return out


def _circle_pts(cx, cy, r, n=24):
    return [(cx + r * math.cos(2 * math.pi * k / n),
             cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def _oval_pts(cx, cy, w, h, angle, n=24):
    if abs(w - h) < 1e-9:
        return _circle_pts(cx, cy, w / 2.0, n)
    if w > h:
        r = h / 2.0
        half = (w - h) / 2.0
        pts = []
        for k in range(n // 2 + 1):
            a = -math.pi / 2 + math.pi * k / (n // 2)
            pts.append((half + r * math.cos(a), r * math.sin(a)))
        for k in range(n // 2 + 1):
            a = math.pi / 2 + math.pi * k / (n // 2)
            pts.append((-half + r * math.cos(a), r * math.sin(a)))
    else:
        r = w / 2.0
        half = (h - w) / 2.0
        pts = []
        for k in range(n // 2 + 1):
            a = math.pi * k / (n // 2)
            pts.append((r * math.cos(a), half + r * math.sin(a)))
        for k in range(n // 2 + 1):
            a = math.pi + math.pi * k / (n // 2)
            pts.append((r * math.cos(a), -half + r * math.sin(a)))
    ca, sa = math.cos(math.radians(-angle)), math.sin(math.radians(-angle))
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]


def _expand(poly, delta):
    """Offset a convex polygon outwards by ``delta`` (edge normals)."""
    n = len(poly)
    out = []
    for i in range(n):
        p_prev = poly[(i - 1) % n]
        p = poly[i]
        p_next = poly[(i + 1) % n]
        nx1, ny1 = _normal(p_prev, p)
        nx2, ny2 = _normal(p, p_next)
        nx, ny = nx1 + nx2, ny1 + ny2
        length = math.hypot(nx, ny)
        if length < 1e-9:
            out.append(p)
            continue
        scale = delta / max(length / 2.0, 1e-9)
        out.append((p[0] + nx / length * scale, p[1] + ny / length * scale))
    return out


def _normal(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy) or 1.0
    return dy / length, -dx / length


LAYER_FUNCTIONS = {
    "F.Cu": "Copper,L1,Top",
    "B.Cu": "Copper,L2,Bot",
    "In1.Cu": "Copper,L2,Inr",
    "In2.Cu": "Copper,L3,Inr",
    "F.SilkS": "Legend,Top",
    "B.SilkS": "Legend,Bot",
    "F.Mask": "Soldermask,Top",
    "B.Mask": "Soldermask,Bot",
    "Edge.Cuts": "Profile,NP",
}

LAYER_SUFFIX = {
    "F.Cu": ".GTL", "B.Cu": ".GBL", "In1.Cu": ".G1", "In2.Cu": ".G2",
    "F.SilkS": ".GTO", "B.SilkS": ".GBO", "F.Mask": ".GTS", "B.Mask": ".GBS",
    "Edge.Cuts": ".GKO",
}


def _layer_gerber(board, layer, dx, dy):
    g = GerberFile(LAYER_FUNCTIONS[layer])
    if layer in ("F.Cu", "B.Cu", "In1.Cu", "In2.Cu"):
        # zones first (they are the big areas), then tracks, then pads
        for zone in board.zones:
            if zone.layer == layer and zone.filled:
                g.region([_offset(poly, dx, dy) for poly in zone.filled])
        for seg in board.segments:
            if seg.layer == layer:
                g.polyline(_offset([seg.start, seg.end], dx, dy), seg.width)
        for via in board.vias:
            g.select(g.circle_aperture(via.size))
            g.flash(via.x + dx, via.y + dy)
        g.region([_offset(p, dx, dy) for p in _pad_gerber_polys(board, layer)])
    elif layer in ("F.Mask", "B.Mask"):
        copper_side = "F.Cu" if layer == "F.Mask" else "B.Cu"
        expand = 0.05
        g.region([_offset(p, dx, dy) for p in _pad_gerber_polys(board, copper_side,
                                                                expand=expand)])
        for via in board.vias:
            g.select(g.circle_aperture(via.size + 2 * expand))
            g.flash(via.x + dx, via.y + dy)
    elif layer in ("F.SilkS", "B.SilkS"):
        front = layer == "F.SilkS"
        for fp in board.footprints:
            if (fp.layer == "F.Cu") != front:
                continue
            for gr in fp.graphics:
                if gr.layer != layer:
                    continue
                if gr.kind == "line":
                    a = fp.to_board(*gr.points[0])
                    b = fp.to_board(*gr.points[1])
                    g.polyline(_offset([a, b], dx, dy), max(gr.width, 0.12))
                elif gr.kind == "rect":
                    x1, y1, x2, y2 = gr.points
                    corners = [(x1, y1), (x2, y1), (x2, y2), (x1, y2), (x1, y1)]
                    pts = [fp.to_board(px, py) for px, py in corners]
                    g.polyline(_offset(pts, dx, dy), max(gr.width, 0.12))
            if fp.ref:
                box = fp.courtyard()
                for stroke in text_strokes(fp.ref, (box[0] + box[2]) / 2.0,
                                           box[1] - 0.55, size=1.0):
                    g.polyline(_offset(stroke, dx, dy), 0.15)
        for text in board.gr_texts:
            if (text.layer == "F.SilkS") == front:
                for stroke in text_strokes(text.text, text.x, text.y, size=text.size):
                    g.polyline(_offset(stroke, dx, dy), max(text.thickness, 0.15))
    elif layer == "Edge.Cuts":
        for line in board.gr_lines:
            if line.layer == "Edge.Cuts":
                g.polyline(_offset([line.start, line.end], dx, dy),
                           max(line.width, 0.1))
    return g.render()


# --------------------------------------------------------------------------- #
# Excellon
# --------------------------------------------------------------------------- #

def _drill_file(board, plated=True, dx=0.0, dy=0.0):
    tools = {}
    holes = []
    for fp, pad in board.pads():
        if not pad.drill:
            continue
        is_plated = pad.type == "thru_hole"
        if is_plated != plated:
            continue
        d = min(pad.drill)
        tools.setdefault(round(d, 4), []).append(fp.pad_center(pad))
    for via in board.vias:
        if not plated:
            continue
        tools.setdefault(round(via.drill, 4), []).append((via.x, via.y))

    lines = ["M48", f";TYPE={'PLATED' if plated else 'NONPLATED'}", "METRIC,LZ,0000.00000"]
    for index, diameter in enumerate(sorted(tools), start=1):
        lines.append(f";Hole size {index} = {diameter:.5f} METRIC")
        lines.append(f"T{index:02d}C{diameter:.5f}")
    lines.append("%")
    lines.extend(["G05", "G90"])
    for index, diameter in enumerate(sorted(tools), start=1):
        lines.append(f"T{index:02d}")
        for x, y in tools[diameter]:
            lines.append(f"X{x + dx:.4f}Y{y + dy:.4f}")
    lines.append("M30")
    return "\n".join(lines) + "\n", len(tools)


# --------------------------------------------------------------------------- #
# Fab bundle
# --------------------------------------------------------------------------- #

def fabricate(board, outdir, *, zip_bundle=True, name=None):
    """Write Gerbers, drills, pos file and BOM; optionally zip them for upload."""
    os.makedirs(outdir, exist_ok=True)
    x1, y1, _, _ = board.bounding_box()
    dx, dy = -x1 + 5.0, -y1 + 5.0
    written = []

    layers = ["F.Cu", "B.Cu"] + [l for l in board.copper_layers
                                 if l not in ("F.Cu", "B.Cu")]
    for layer in dict.fromkeys(layers + ["F.SilkS", "B.SilkS", "F.Mask", "B.Mask",
                                         "Edge.Cuts"]):
        text = _layer_gerber(board, layer, dx, dy)
        path = os.path.join(outdir, f"{name or _stem(board)}{LAYER_SUFFIX[layer]}")
        with open(path, "w", encoding="ascii") as handle:
            handle.write(text)
        written.append(path)

    for plated, suffix in ((True, "Drill_PTH.drl"), (False, "Drill_NPTH.drl")):
        text, count = _drill_file(board, plated, dx, dy)
        if count == 0 and not plated:
            continue
        path = os.path.join(outdir, f"{name or _stem(board)}_{suffix}")
        with open(path, "w", encoding="ascii") as handle:
            handle.write(text)
        written.append(path)

    pos = write_pos(board, os.path.join(outdir, f"{name or _stem(board)}_pos.csv"))
    bom = write_bom(board, os.path.join(outdir, f"{name or _stem(board)}_bom.csv"))
    written.extend([pos, bom])

    if zip_bundle:
        zpath = os.path.join(outdir, f"{name or _stem(board)}_gerber.zip")
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in written:
                if path.endswith(".csv"):
                    continue
                archive.write(path, os.path.basename(path))
        written.append(zpath)
    return written


def _stem(board):
    return (board.title or "board").replace(" ", "_")


def write_pos(board, path):
    """Pick-and-place CSV (JLCPCB column names, one file for both sides)."""
    rows = ["Designator,Mid X,Mid Y,Layer,Rotation,Value,Package"]
    for fp in board.footprints:
        if not fp.pads:
            continue
        if all(p.type == "np_thru_hole" for p in fp.pads):
            continue
        rows.append(f"{fp.ref},{fp.x:.3f},{fp.y:.3f},"
                    f"{'Top' if fp.layer == 'F.Cu' else 'Bottom'},"
                    f"{fp.angle:.1f},{fp.value},{fp.lib_id.split(':')[-1]}")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write("\n".join(rows) + "\n")
    return path


def write_bom(board, path):
    groups = {}
    for fp in board.footprints:
        if all(p.type == "np_thru_hole" for p in fp.pads):
            continue
        key = (fp.value, fp.lib_id.split(":")[-1])
        groups.setdefault(key, []).append(fp.ref)
    rows = ["Comment,Designator,Footprint,Quantity"]
    for (value, package), refs in sorted(groups.items()):
        rows.append(f"{value},{' '.join(refs)},{package},{len(refs)}")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write("\n".join(rows) + "\n")
    return path
