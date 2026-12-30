"""A grid maze router: two layers, obstacles, vias, same-net pass-through.

The router works on a rasterised occupancy grid and runs A* per connection.
It is not a replacement for a human laying out a dense board; it is meant for
the long tail of boards an agent generates - breakouts, sensor nodes, small
power supplies - where "connected, clearanced and short" is the whole job.

Usage::

    from pcbkit.router import Router
    router = Router(board, rules)
    router.route_all()
"""

from __future__ import annotations

import heapq
import math

import numpy as np

from .geom import Cap, Poly
from .rules import Rules

SQRT2 = math.sqrt(2.0)


class RouteObstacle:
    """A rasterisable piece of copper belonging to some other net."""

    __slots__ = ("kind", "data", "net")

    def __init__(self, kind, data, net):
        self.kind = kind      # 'seg' | 'rect'
        self.data = data
        self.net = net


def _dist_seg(X, Y, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    denom = dx * dx + dy * dy
    if denom < 1e-12:
        return np.hypot(X - ax, Y - ay)
    t = ((X - ax) * dx + (Y - ay) * dy) / denom
    np.clip(t, 0.0, 1.0, out=t)
    return np.hypot(X - (ax + t * dx), Y - (ay + t * dy))


def _dist_rect(X, Y, cx, cy, angle, hw, hh):
    a = math.radians(angle)
    c, s = math.cos(a), math.sin(a)
    px = X - cx
    py = Y - cy
    lx = px * c + py * s
    ly = -px * s + py * c
    dx = np.maximum(np.abs(lx) - hw, 0.0)
    dy = np.maximum(np.abs(ly) - hh, 0.0)
    return np.hypot(dx, dy)


class Router:
    def __init__(self, board, rules: Rules | None = None, *, resolution=0.3,
                 widths=None, clearance=None, via_cost=28.0, net_voltages=None,
                 prefer_layers=None):
        self.board = board
        self.rules = rules or Rules.jlcpcb()
        self.res = float(resolution)
        self.widths = dict(widths or {})
        self.clearance = clearance
        self.via_cost = via_cost
        self.net_voltages = net_voltages or {}
        self.prefer_layers = prefer_layers or {}
        self.layers = list(board.copper_layers)
        self._holes = None
        self._obstacles = self._collect_obstacles()
        x1, y1, x2, y2 = board.bounding_box()
        self.x0, self.y0 = x1 - 2.0, y1 - 2.0
        self.w = int(math.ceil((x2 - x1 + 4.0) / self.res)) + 1
        self.h = int(math.ceil((y2 - y1 + 4.0) / self.res)) + 1
        self._xs = self.x0 + np.arange(self.w) * self.res
        self._ys = self.y0 + np.arange(self.h) * self.res
        self._X, self._Y = np.meshgrid(self._xs, self._ys)
        self._inside = self._board_mask()

    # -- geometry -> grid ----------------------------------------------------
    def _collect_obstacles(self):
        obstacles = []
        for fp in self.board.footprints:
            for pad in fp.pads:
                if pad.type in ("thru_hole", "np_thru_hole"):
                    layers = list(self.layers)
                else:
                    layers = [pad.layers[0]]
                cx, cy = fp.pad_center(pad)
                hw, hh = pad.w / 2.0, pad.h / 2.0
                if pad.shape == "circle":
                    hw = hh = pad.w / 2.0
                for layer in layers:
                    obstacles.append((layer, RouteObstacle(
                        "rect", (cx, cy, fp.angle + pad.angle, hw, hh), pad.net)))
        for seg in self.board.segments:
            obstacles.append((seg.layer, RouteObstacle(
                "seg", (seg.start[0], seg.start[1], seg.end[0], seg.end[1],
                        seg.width / 2.0), seg.net)))
        for via in self.board.vias:
            for layer in self.layers:
                obstacles.append((layer, RouteObstacle(
                    "seg", (via.x, via.y, via.x, via.y, via.size / 2.0), via.net)))
        for zone in self.board.zones:
            for poly in (zone.filled or []):
                pts = np.array(poly, dtype=float)
                x1, y1 = pts[:, 0].min(), pts[:, 1].min()
                x2, y2 = pts[:, 0].max(), pts[:, 1].max()
                obstacles.append((zone.layer, RouteObstacle(
                    "rect", ((x1 + x2) / 2, (y1 + y2) / 2, 0.0,
                             (x2 - x1) / 2, (y2 - y1) / 2), zone.net)))
        return obstacles

    def _board_mask(self):
        edges = [(line.start, line.end) for line in self.board.gr_lines
                 if line.layer == "Edge.Cuts"]
        if not edges:
            return np.ones((self.h, self.w), dtype=bool)
        # vectorised ray casting on the outline loop
        inside = np.zeros((self.h, self.w), dtype=bool)
        X, Y = self._X, self._Y
        for (ax, ay), (bx, by) in edges:
            if ay == by:
                continue
            cond = ((ay > Y) != (by > Y))
            if not cond.any():
                continue
            with np.errstate(divide="ignore", invalid="ignore"):
                xint = (bx - ax) * (Y - ay) / (by - ay) + ax
            toggle = cond & (X < xint)
            inside ^= toggle
        return inside

    def _layer_mask(self, layer, net, half_width, clearance, hole_radius=None):
        mask = np.ones((self.h, self.w), dtype=bool)
        # Rasterised obstacles need one cell of extra margin: the centre of a
        # cell can be exactly `need` away from a shape while the copper drawn
        # through that cell still falls short of it.
        need = clearance + (hole_radius if hole_radius is not None else half_width)
        margin = need + self.res * 0.75
        for ob_layer, ob in self._obstacles:
            if ob_layer != layer or ob.net == net:
                continue
            data = ob.data
            if ob.kind == "seg":
                ax, ay, bx, by, r = data
                x1 = min(ax, bx) - r - margin
                x2 = max(ax, bx) + r + margin
                y1 = min(ay, by) - r - margin
                y2 = max(ay, by) + r + margin
            else:
                cx, cy, ang, hw, hh = data
                rr = math.hypot(hw, hh)
                x1, x2 = cx - rr - margin, cx + rr + margin
                y1, y2 = cy - rr - margin, cy + rr + margin
            i1 = max(int((y1 - self.y0) / self.res), 0)
            i2 = min(int((y2 - self.y0) / self.res) + 1, self.h)
            j1 = max(int((x1 - self.x0) / self.res), 0)
            j2 = min(int((x2 - self.x0) / self.res) + 1, self.w)
            if i1 >= i2 or j1 >= j2:
                continue
            X = self._X[i1:i2, j1:j2]
            Y = self._Y[i1:i2, j1:j2]
            if ob.kind == "seg":
                ax, ay, bx, by, r = data
                d = _dist_seg(X, Y, ax, ay, bx, by) - r
            else:
                cx, cy, ang, hw, hh = data
                d = _dist_rect(X, Y, cx, cy, ang, hw, hh)
            mask[i1:i2, j1:j2] &= (d >= need)
        mask &= self._inside
        if hole_radius is not None:
            mask &= self._hole_keepout(net)
        return mask

    def _hole_keepout(self, net):
        """Cells where a new via would sit too close to an existing drill."""
        if self._holes is None:
            self._holes = []
            for fp, pad in self.board.pads():
                if not pad.drill:
                    continue
                cx, cy = fp.pad_center(pad)
                self._holes.append((cx, cy, max(pad.drill) / 2.0, pad.net))
            for via in self.board.vias:
                self._holes.append((via.x, via.y, via.drill / 2.0, via.net))
        mask = np.ones((self.h, self.w), dtype=bool)
        for hx, hy, hr, hnet in self._holes:
            # Hole-to-hole spacing is a drill constraint, not an electrical one,
            # so the same net does not get a pass here.
            need = hr + self.rules.hole_to_hole + self.res * 0.75
            j1 = max(int((hx - need - self.x0) / self.res), 0)
            j2 = min(int((hx + need - self.x0) / self.res) + 2, self.w)
            i1 = max(int((hy - need - self.y0) / self.res), 0)
            i2 = min(int((hy + need - self.y0) / self.res) + 2, self.h)
            if i1 >= i2 or j1 >= j2:
                continue
            d = np.hypot(self._X[i1:i2, j1:j2] - hx, self._Y[i1:i2, j1:j2] - hy)
            mask[i1:i2, j1:j2] &= (d >= need)
        return mask

    # -- grid helpers --------------------------------------------------------
    def cell_of(self, x, y):
        return (int(round((y - self.y0) / self.res)), int(round((x - self.x0) / self.res)))

    def point_of(self, i, j):
        return (self.x0 + j * self.res, self.y0 + i * self.res)

    def _nearest_free(self, mask, i, j, radius=6):
        if 0 <= i < self.h and 0 <= j < self.w and mask[i, j]:
            return i, j
        best = None
        best_d = 1e18
        for di in range(-radius, radius + 1):
            for dj in range(-radius, radius + 1):
                a, b = i + di, j + dj
                if not (0 <= a < self.h and 0 <= b < self.w):
                    continue
                if not mask[a, b]:
                    continue
                d = di * di + dj * dj
                if d < best_d:
                    best_d = d
                    best = (a, b)
        return best

    # -- routing -------------------------------------------------------------
    def route_all(self, nets=None, order=None):
        """Route every multi-pad net. Returns per-net statistics."""
        stats = {}
        targets = nets if nets is not None else [n for n in self.board.nets
                                                 if len(self.board.net_pads(n)) > 1]
        if order:
            targets = [n for n in order if n in targets] + [n for n in targets if n not in order]
        for net in targets:
            stats[net] = self.route_net(net)
        return stats

    def route_net(self, net):
        # Rebuild obstacles every net: copper added by earlier routes must block
        # this one, otherwise two routes happily cross each other.
        self._obstacles = self._collect_obstacles()
        terminals = []
        for fp, pad in self.board.net_pads(net):
            width = self.width_for(net)
            clearance = self.clearance_for(net)
            layers = list(self.layers) if pad.type in ("thru_hole", "np_thru_hole") \
                else [pad.layers[0]]
            cx, cy = fp.pad_center(pad)
            terminals.append({"pos": (cx, cy), "layers": layers, "ref": fp.ref,
                              "pad": pad.number, "width": width,
                              "clearance": clearance})
        if len(terminals) < 2:
            return {"connections": 0, "length_mm": 0.0, "vias": 0}

        width = terminals[0]["width"]
        clearance = terminals[0]["clearance"]
        half = width / 2.0
        via_size, via_drill = self.rules.default_via
        masks = {layer: self._layer_mask(layer, net, half, clearance)
                 for layer in self.layers}
        via_masks = {layer: self._layer_mask(layer, net, half, clearance,
                                             hole_radius=via_size / 2.0)
                     for layer in self.layers}

        tree = set()
        pending = list(terminals)
        first = pending.pop(0)
        i, j = self.cell_of(*first["pos"])
        start = None
        for layer in first["layers"]:
            cell = self._nearest_free(masks[layer], i, j)
            if cell:
                start = (cell[0], cell[1], layer)
                break
        if start is None:
            return {"connections": 0, "length_mm": 0.0, "vias": 0, "error": "pad blocked"}
        tree.add(start)

        total_len = 0.0
        vias = 0
        connections = 0
        while pending:
            # nearest terminal to the existing tree (Prim order keeps routes short)
            best = None
            for term in pending:
                ci, cj = self.cell_of(*term["pos"])
                for cell in tree:
                    d = abs(cell[0] - ci) + abs(cell[1] - cj)
                    if best is None or d < best[0]:
                        best = (d, term, (ci, cj))
            _, term, (ci, cj) = best
            pending.remove(term)

            targets = set()
            goal_cells = []
            for layer in term["layers"]:
                cell = self._nearest_free(masks[layer], ci, cj)
                if cell:
                    goal_cells.append((cell[0], cell[1], layer))
            if not goal_cells:
                continue
            path = self._astar(masks, via_masks, tree, goal_cells,
                               width, via_size, via_drill)
            if not path:
                continue
            length, added_vias = self._emit_path(path, width, net, via_size, via_drill)
            total_len += length
            vias += added_vias
            tree.update(path)
            connections += 1
        return {"connections": connections, "length_mm": round(total_len, 2),
                "vias": vias, "terminals": len(terminals)}

    def _astar(self, masks, via_masks, sources, goals, width, via_size, via_drill):
        goal_set = set(goals)
        goal_xy = [self.point_of(i, j) for i, j, _ in goals]

        def heuristic(i, j):
            x, y = self.point_of(i, j)
            return min(abs(x - gx) + abs(y - gy) for gx, gy in goal_xy) / self.res

        open_heap = []
        gscore = {}
        came = {}
        for src in sources:
            if src in goal_set:
                return [src]
            gscore[src] = 0.0
            heapq.heappush(open_heap, (heuristic(src[0], src[1]), 0.0, src))
        neighbours = [(-1, 0), (1, 0), (0, -1), (0, 1),
                      (-1, -1), (-1, 1), (1, -1), (1, 1)]
        best_path = None
        iterations = 0
        limit = 400_000
        while open_heap and iterations < limit:
            iterations += 1
            _, g, cell = heapq.heappop(open_heap)
            if cell in goal_set:
                path = [cell]
                while cell in came:
                    cell = came[cell]
                    path.append(cell)
                best_path = list(reversed(path))
                break
            if g > gscore.get(cell, 1e18) + 1e-9:
                continue
            i, j, layer = cell
            mask = masks[layer]
            for di, dj in neighbours:
                a, b = i + di, j + dj
                if not (0 <= a < self.h and 0 <= b < self.w):
                    continue
                if not mask[a, b]:
                    continue
                step = SQRT2 if (di and dj) else 1.0
                if di and dj:
                    # no corner cutting
                    if not (mask[i, b] and mask[a, j]):
                        continue
                nxt = (a, b, layer)
                ng = g + step
                if ng < gscore.get(nxt, 1e18) - 1e-9:
                    gscore[nxt] = ng
                    came[nxt] = cell
                    heapq.heappush(open_heap, (ng + heuristic(a, b), ng, nxt))
            # layer change costs a via
            for other in self.layers:
                if other == layer:
                    continue
                if not (via_masks[layer][i, j] and via_masks[other][i, j]):
                    continue
                nxt = (i, j, other)
                ng = g + self.via_cost
                if ng < gscore.get(nxt, 1e18) - 1e-9:
                    gscore[nxt] = ng
                    came[nxt] = cell
                    heapq.heappush(open_heap, (ng + heuristic(i, j), ng, nxt))
        return best_path

    def _simplify(self, points):
        """Collapse collinear grid steps within one layer run."""
        out = []
        for pt in points:
            if out and abs(pt[0] - out[-1][0]) < 1e-9 and abs(pt[1] - out[-1][1]) < 1e-9:
                continue
            out.append(pt)
        if len(out) <= 2:
            return out
        keep = [0]
        for k in range(1, len(out) - 1):
            p0, p1, p2 = out[keep[-1]], out[k], out[k + 1]
            v1 = (p1[0] - p0[0], p1[1] - p0[1])
            v2 = (p2[0] - p1[0], p2[1] - p1[1])
            if abs(v1[0] * v2[1] - v1[1] * v2[0]) > 1e-9:
                keep.append(k)
        keep.append(len(out) - 1)
        return [out[k] for k in keep]

    def _emit_path(self, path, width, net, via_size, via_drill):
        """Split an A* path into per-layer polylines and vias at layer changes."""
        if len(path) < 2:
            return 0.0, 0
        length = 0.0
        vias = 0
        run_start = 0
        current = path[0][2]
        runs = []
        for k in range(1, len(path)):
            if path[k][2] != current:
                runs.append((run_start, k, current))
                current = path[k][2]
                run_start = k
        runs.append((run_start, len(path), current))

        for start, end, layer in runs:
            pts = [self.point_of(i, j) for i, j, _ in path[start:end]]
            pts = self._simplify(pts)
            for a, b in zip(pts, pts[1:]):
                if abs(a[0] - b[0]) < 1e-9 and abs(a[1] - b[1]) < 1e-9:
                    continue
                self.board.segment(a, b, width, layer, net)
                length += math.hypot(b[0] - a[0], b[1] - a[1])
            if end < len(path):
                # the run ends where the layer changes: drop a via there
                _, j = path[end - 1][0], path[end - 1][1]
                vx, vy = self.point_of(*path[end - 1][:2])
                self.board.via(vx, vy, size=via_size, drill=via_drill, net=net)
                vias += 1
        return length, vias


    def connect_pad_to(self, net, pad_center, layer, goal_items, width=None):
        """Route one stranded pad to existing copper of the same net.

        Used after pouring: a ground pad can end up walled in by other nets'
        copper, and KiCad would happily leave the net split.  Returns
        ``(length_mm, vias)`` or ``None`` when no path exists.
        """
        width = width or self.width_for(net)
        clearance = self.clearance_for(net)
        half = width / 2.0
        self._obstacles = self._collect_obstacles()
        via_size, via_drill = self.rules.default_via
        masks = {l: self._layer_mask(l, net, half, clearance) for l in self.layers}
        via_masks = {l: self._layer_mask(l, net, half, clearance,
                                         hole_radius=via_size / 2.0)
                     for l in self.layers}

        start = self._nearest_free(masks[layer], *self.cell_of(*pad_center), radius=8)
        if start is None:
            return None
        sources = {(start[0], start[1], layer)}

        goals = set()
        for item in goal_items:
            if item.layer not in masks:
                continue
            x1, y1, x2, y2 = item.shape.bbox()
            for fx in (0.1, 0.35, 0.5, 0.65, 0.9):
                for fy in (0.1, 0.35, 0.5, 0.65, 0.9):
                    cell = self._nearest_free(masks[item.layer],
                                              *self.cell_of(x1 + (x2 - x1) * fx,
                                                            y1 + (y2 - y1) * fy),
                                              radius=2)
                    if cell is not None:
                        goals.add((cell[0], cell[1], item.layer))
        if not goals:
            return None
        path = self._astar(masks, via_masks, sources, list(goals), width,
                           via_size, via_drill)
        if not path:
            return None
        return self._emit_path(path, width, net, via_size, via_drill)

    # -- per-net parameters --------------------------------------------------
    def width_for(self, net):
        if net in self.widths:
            return self.widths[net]
        return self.rules.default_trace

    def clearance_for(self, net):
        if self.clearance is not None:
            return self.clearance
        from .rules import clearance_mm
        base = self.rules.clearance
        if net in self.net_voltages:
            base = max(base, clearance_mm(self.net_voltages[net]))
        return base
