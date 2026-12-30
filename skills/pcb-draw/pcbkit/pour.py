"""Ground/power pour: rasterise the free area, then emit it as copper polygons.

The pour is computed here rather than left to KiCad's filler so that the same
geometry feeds the DRC, the SVG preview and the Gerber writer - what the checker
sees is exactly what the fab gets.
"""

from __future__ import annotations

import math

import numpy as np

from .geom import Cap, Poly
from .rules import Rules
from .board import Zone


def _obstacles(board, layer, skip_net):
    """Copper on ``layer`` that the pour must keep clear of, minus ``skip_net``."""
    out = []
    for fp in board.footprints:
        for pad in fp.pads:
            if pad.net == skip_net:
                continue
            if pad.type in ("thru_hole", "np_thru_hole"):
                pass
            else:
                first = pad.layers[0] if pad.layers else "F.Cu"
                if first not in (layer, "*.Cu"):
                    continue
            cx, cy = fp.pad_center(pad)
            hw, hh = pad.w / 2.0, pad.h / 2.0
            out.append(("rect", (cx, cy, fp.angle + pad.angle, hw, hh)))
    for seg in board.segments:
        if seg.layer != layer or seg.net == skip_net:
            continue
        out.append(("seg", (seg.start[0], seg.start[1], seg.end[0], seg.end[1],
                            seg.width / 2.0)))
    for via in board.vias:
        if via.net == skip_net:
            continue
        out.append(("seg", (via.x, via.y, via.x, via.y, via.size / 2.0)))
    for zone in board.zones:
        if zone.net == skip_net:
            continue
        for poly in (zone.filled or []):
            pts = np.array(poly, dtype=float)
            out.append(("poly", pts))
    return out


def _inside_outline(board, X, Y):
    edges = [(line.start, line.end) for line in board.gr_lines
             if line.layer == "Edge.Cuts"]
    if not edges:
        return np.ones_like(X, dtype=bool)
    inside = np.zeros(X.shape, dtype=bool)
    for (ax, ay), (bx, by) in edges:
        if ay == by:
            continue
        cond = ((ay > Y) != (by > Y))
        with np.errstate(divide="ignore", invalid="ignore"):
            xint = (bx - ax) * (Y - ay) / (by - ay) + ax
        inside ^= (cond & (X < xint))
    return inside


def pour(board, net="GND", layer="F.Cu", *, rules: Rules | None = None,
         clearance=None, min_thickness=None, resolution=0.15, edge_margin=None,
         thermal=True, thermal_gap=0.3, thermal_spoke=0.5):
    """Fill the free space of ``layer`` with copper of ``net``.

    Returns the :class:`~pcbkit.board.Zone` that was added to the board.
    """
    rules = rules or Rules.jlcpcb()
    clearance = rules.clearance if clearance is None else clearance
    min_thickness = min_thickness or 0.25
    edge_margin = rules.edge_clearance if edge_margin is None else edge_margin

    # A raster cell is filled as a whole rectangle, so an obstacle must be
    # inflated by one cell on top of the required clearance or the rectangle
    # edges end up inside the clearance band.
    need = clearance + res_guard(resolution)

    x1, y1, x2, y2 = board.bounding_box()
    res = float(resolution)
    nx = int(math.ceil((x2 - x1) / res)) + 1
    ny = int(math.ceil((y2 - y1) / res)) + 1
    X, Y = np.meshgrid(x1 + np.arange(nx) * res, y1 + np.arange(ny) * res)

    free = _inside_outline(board, X, Y)
    # keep away from the board edge
    if edge_margin > 0:
        edges = [(line.start, line.end) for line in board.gr_lines
                 if line.layer == "Edge.Cuts"]
        for (ax, ay), (bx, by) in edges:
            d = _dist_seg_np(X, Y, ax, ay, bx, by)
            free &= (d >= edge_margin)
        if clearance > edge_margin:
            pass

    for kind, data in _obstacles(board, layer, net):
        if kind == "rect":
            cx, cy, angle, hw, hh = data
            rr = math.hypot(hw, hh) + need + res
            j1 = max(int((cx - rr - x1) / res), 0)
            j2 = min(int((cx + rr - x1) / res) + 2, nx)
            i1 = max(int((cy - rr - y1) / res), 0)
            i2 = min(int((cy + rr - y1) / res) + 2, ny)
            if i1 >= i2 or j1 >= j2:
                continue
            d = _dist_rect_np(X[i1:i2, j1:j2], Y[i1:i2, j1:j2], cx, cy, angle, hw, hh)
            free[i1:i2, j1:j2] &= (d >= need)
        elif kind == "seg":
            ax, ay, bx, by, r = data
            rr = r + need + res
            j1 = max(int((min(ax, bx) - rr - x1) / res), 0)
            j2 = min(int((max(ax, bx) + rr - x1) / res) + 2, nx)
            i1 = max(int((min(ay, by) - rr - y1) / res), 0)
            i2 = min(int((max(ay, by) + rr - y1) / res) + 2, ny)
            if i1 >= i2 or j1 >= j2:
                continue
            d = _dist_seg_np(X[i1:i2, j1:j2], Y[i1:i2, j1:j2], ax, ay, bx, by) - r
            free[i1:i2, j1:j2] &= (d >= need)
        else:
            poly = data
            j1 = max(int((poly[:, 0].min() - need - x1) / res), 0)
            j2 = min(int((poly[:, 0].max() + need - x1) / res) + 2, nx)
            i1 = max(int((poly[:, 1].min() - need - y1) / res), 0)
            i2 = min(int((poly[:, 1].max() + need - y1) / res) + 2, ny)
            if i1 >= i2 or j1 >= j2:
                continue
            sub = _poly_mask(poly, X[i1:i2, j1:j2], Y[i1:i2, j1:j2], need)
            free[i1:i2, j1:j2] &= ~sub

    # thermal relief around same-net pads: carve the ring but keep 4 spokes
    if thermal:
        for fp, pad in board.net_pads(net):
            cx, cy = fp.pad_center(pad)
            r_in = math.hypot(pad.w, pad.h) / 2.0
            r_out = r_in + thermal_gap
            j1 = max(int((cx - r_out - res - x1) / res), 0)
            j2 = min(int((cx + r_out + res - x1) / res) + 2, nx)
            i1 = max(int((cy - r_out - res - y1) / res), 0)
            i2 = min(int((cy + r_out + res - y1) / res) + 2, ny)
            if i1 >= i2 or j1 >= j2:
                continue
            Xs = X[i1:i2, j1:j2] - cx
            Ys = Y[i1:i2, j1:j2] - cy
            d = np.hypot(Xs, Ys)
            ring = (d >= r_in) & (d <= r_out)
            spoke = (np.abs(Xs) < thermal_spoke / 2.0) | (np.abs(Ys) < thermal_spoke / 2.0)
            free[i1:i2, j1:j2] &= ~(ring & ~spoke)

    # remove isolated slivers
    free = _despeckle(free)
    # drop copper islands that reach no pad of this net (they would be dead
    # copper in the Gerber, and KiCad would delete them on the next refill)
    free = _keep_connected(free, X, Y, board, net, layer)

    rects = _rectangles(free, x1, y1, res)
    # Grow every rectangle by a hair: a rasterised boundary is a staircase, and
    # neighbouring cells then meet only at a corner.  KiCad's connectivity does
    # not join corner-only contact, so 10% of a cell of overlap makes the pour
    # one connected piece again (and costs nothing against the clearance guard).
    overlap = res * 0.1
    filled = [[(a - overlap, b - overlap), (c + overlap, b - overlap),
               (c + overlap, d + overlap), (a - overlap, d + overlap)]
              for a, b, c, d in rects]
    zone = Zone(net, layer, [(x1, y1), (x2, y1), (x2, y2), (x1, y2)],
                clearance=clearance, min_thickness=min_thickness,
                thermal_gap=thermal_gap, thermal_width=thermal_spoke,
                filled=filled)
    board.zones.append(zone)
    return zone


def _keep_connected(free, X, Y, board, net, layer):
    """Keep only the copper components that touch a pad of ``net``."""
    try:
        from scipy import ndimage  # noqa: F401
        have_scipy = True
    except Exception:
        have_scipy = False

    labels = _label(free)
    if labels is None:
        return free
    keep = set()
    for fp, pad in board.net_pads(net):
        if pad.type not in ("thru_hole", "np_thru_hole"):
            first = pad.layers[0] if pad.layers else "F.Cu"
            if first not in (layer, "*.Cu"):
                continue
        cx, cy = fp.pad_center(pad)
        j = int(round((cx - X[0, 0]) / (X[0, 1] - X[0, 0]))) if X.shape[1] > 1 else 0
        i = int(round((cy - Y[0, 0]) / (Y[1, 0] - Y[0, 0]))) if Y.shape[0] > 1 else 0
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                a, b = i + di, j + dj
                if 0 <= a < labels.shape[0] and 0 <= b < labels.shape[1]:
                    if labels[a, b]:
                        keep.add(labels[a, b])
    if not keep:
        return free
    return np.isin(labels, list(keep))


def _label(free):
    """Two-pass 4-connected component labelling, returned as an int array."""
    ny, nx = free.shape
    labels = np.zeros((ny, nx), dtype=np.int32)
    parent = [0]

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)

    next_label = 1
    for i in range(ny):
        for j in range(nx):
            if not free[i, j]:
                continue
            up = labels[i - 1, j] if i > 0 else 0
            left = labels[i, j - 1] if j > 0 else 0
            if up and left:
                labels[i, j] = min(up, left)
                union(up, left)
            elif up or left:
                labels[i, j] = up or left
            else:
                parent.append(next_label)
                labels[i, j] = next_label
                next_label += 1
    if next_label == 1:
        return None
    for i in range(ny):
        row = labels[i]
        for j in range(nx):
            if row[j]:
                row[j] = find(row[j])
    return labels


def res_guard(resolution):
    return float(resolution) * 1.05


def _dist_seg_np(X, Y, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    denom = dx * dx + dy * dy
    if denom < 1e-12:
        return np.hypot(X - ax, Y - ay)
    t = ((X - ax) * dx + (Y - ay) * dy) / denom
    t = np.clip(t, 0.0, 1.0)
    return np.hypot(X - (ax + t * dx), Y - (ay + t * dy))


def _dist_rect_np(X, Y, cx, cy, angle, hw, hh):
    a = math.radians(angle)
    c, s = math.cos(a), math.sin(a)
    px, py = X - cx, Y - cy
    lx = px * c + py * s
    ly = -px * s + py * c
    dx = np.maximum(np.abs(lx) - hw, 0.0)
    dy = np.maximum(np.abs(ly) - hh, 0.0)
    return np.hypot(dx, dy)


def _poly_mask(poly, X, Y, margin):
    """Cells inside ``poly`` expanded by ``margin`` (sampled at corners)."""
    inside = np.zeros(X.shape, dtype=bool)
    n = len(poly)
    for k in range(n):
        ax, ay = poly[k]
        bx, by = poly[(k + 1) % n]
        if ay == by:
            continue
        cond = ((ay > Y) != (by > Y))
        with np.errstate(divide="ignore", invalid="ignore"):
            xint = (bx - ax) * (Y - ay) / (by - ay) + ax
        inside ^= (cond & (X < xint))
    if margin <= 0:
        return inside
    near = np.zeros(X.shape, dtype=bool)
    for k in range(n):
        ax, ay = poly[k]
        bx, by = poly[(k + 1) % n]
        near |= (_dist_seg_np(X, Y, ax, ay, bx, by) <= margin)
    return inside | near


def _despeckle(free):
    """Drop 1-cell-wide copper islands that would etch away or short."""
    out = free.copy()
    inner = free[1:-1, 1:-1]
    up = free[:-2, 1:-1]
    down = free[2:, 1:-1]
    left = free[1:-1, :-2]
    right = free[1:-1, 2:]
    lonely = inner & ~(up | down | left | right)
    out[1:-1, 1:-1] = inner & ~lonely
    return out


def _rectangles(free, x1, y1, res):
    """Greedy vertical merge of horizontal runs into a small set of rectangles."""
    ny, nx = free.shape
    open_runs = {}     # (col_start, col_end) -> row_start
    rects = []
    for i in range(ny + 1):
        row_runs = set()
        if i < ny:
            row = free[i]
            j = 0
            while j < nx:
                if row[j]:
                    k = j
                    while k + 1 < nx and row[k + 1]:
                        k += 1
                    row_runs.add((j, k))
                    j = k + 1
                else:
                    j += 1
        for run, start in list(open_runs.items()):
            if run not in row_runs:
                # Cell (i, j) is sampled at its centre, so emit the rectangle
                # centred on the samples: half a cell of overhang each side is
                # covered by the router's cell guard.
                rects.append((x1 + (run[0] - 0.5) * res, y1 + (start - 0.5) * res,
                              x1 + (run[1] + 0.5) * res, y1 + (i - 0.5) * res))
                del open_runs[run]
        for run in row_runs:
            open_runs.setdefault(run, i)
    return rects
