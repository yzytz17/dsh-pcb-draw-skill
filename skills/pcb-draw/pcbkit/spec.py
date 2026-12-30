"""Declarative board specification: JSON in, routed board out.

A spec is the unit an agent iterates on - it is diffable, reviewable and small::

    {
      "name": "boost5v12v",
      "size": [38, 26],
      "layers": 2,
      "components": [
        {"ref": "U1", "footprint": "SOIC-8_3.9x4.9mm_P1.27mm", "value": "MC34063",
         "at": [10, 10], "pins": {"1": "SW", "2": "SW", "3": "C_T", "4": "GND"}}
      ],
      "nets": {
        "VIN":  {"current": 1.2},
        "VOUT": {"current": 1.0},
        "GND":  {"pour": true}
      },
      "route": {"skip": ["GND"], "order": ["VIN", "VOUT"]},
      "pour":  [{"net": "GND", "layers": ["F.Cu", "B.Cu"]}]
    }
"""

from __future__ import annotations

import json

from . import fplib, pour as pour_mod
from .board import Board
from .drc import check
from .router import Router
from .rules import Rules, trace_width_mm


def load(path):
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def load_text(text):
    return json.loads(text)


def rules_for(spec) -> Rules:
    fab = (spec.get("fab") or "jlcpcb").lower()
    layers = spec.get("layers", 2)
    copper = spec.get("copper_oz", 1)
    if fab in ("jlcpcb", "jlc", "嘉立创"):
        rules = Rules.jlcpcb(layers=layers, copper_oz=copper)
    elif fab.startswith("ipc"):
        rules = Rules.ipc()
    else:
        rules = Rules()
        if spec.get("min_trace"):
            rules.min_trace = float(spec["min_trace"])
        if spec.get("min_space"):
            rules.min_space = float(spec["min_space"])
    if spec.get("min_trace"):
        rules.min_trace = float(spec["min_trace"])
    if spec.get("min_space"):
        rules.min_space = float(spec["min_space"])
    rules.edge_clearance = float(spec.get("edge_clearance", rules.edge_clearance))
    return rules


def widths_for(spec, rules) -> dict:
    """Per-net track width: explicit, or derived from the net current."""
    widths = {}
    for net, info in (spec.get("nets") or {}).items():
        if not isinstance(info, dict):
            continue
        if info.get("width"):
            widths[net] = float(info["width"])
            continue
        current = info.get("current")
        if current:
            delta_t = info.get("delta_t", 10.0)
            width = trace_width_mm(current, delta_t_c=delta_t,
                                   copper_oz=spec.get("copper_oz", 1),
                                   external=True, minimum=rules.min_trace)
            widths[net] = round(max(width, rules.default_trace), 3)
    return widths


def build(spec, *, route=True, pour_zones=True, verbose=False, progress=None) -> Board:
    rules = rules_for(spec)
    board = Board(layers=spec.get("layers", 2),
                  thickness=spec.get("thickness", 1.6),
                  title=spec.get("name") or spec.get("title") or "board")

    size = spec.get("size")
    if not size:
        raise ValueError("spec needs a 'size': [width_mm, height_mm]")
    margin = float(spec.get("origin_margin", 5.0))
    w, h = float(size[0]), float(size[1])
    origin = (margin, margin)
    board.board_edge((origin[0], origin[1], origin[0] + w, origin[1] + h))

    # -- components ---------------------------------------------------------
    for comp in spec.get("components", []):
        key = comp.get("footprint") or comp.get("package")
        if not key:
            raise ValueError(f"component {comp.get('ref')} has no footprint")
        template = fplib.template(key)
        if comp.get("mirror") in (True, "bottom", "back"):
            template = _mirror(template)
        at = comp.get("at") or comp.get("position") or (0, 0)
        pins = comp.get("pins") or comp.get("nets") or {}
        board.place(template, comp.get("ref") or "", comp.get("value", ""),
                    (at[0], at[1]), comp.get("angle", 0) or 0,
                    pins={str(k): v for k, v in pins.items()},
                    layer="B.Cu" if comp.get("side") == "bottom" else "F.Cu")

    # -- board-level text / holes -------------------------------------------
    for hole in spec.get("mounting_holes", []):
        _add_hole(board, hole, origin)

    for text in spec.get("texts", []):
        board.text(text["text"], text["at"][0], text["at"][1],
                   size=text.get("size", 1.0), angle=text.get("angle", 0))

    # -- routing ------------------------------------------------------------
    routing = spec.get("route", {}) or {}
    widths = widths_for(spec, rules)
    vols = {net: info.get("voltage", 0)
            for net, info in (spec.get("nets") or {}).items() if isinstance(info, dict)}
    stats = {}
    if route and routing.get("enabled", True):
        router = Router(board, rules, widths=widths,
                        resolution=routing.get("resolution", 0.3),
                        net_voltages={k: v for k, v in vols.items() if v},
                        via_cost=routing.get("via_cost", 28.0))
        skip = set(routing.get("skip") or [])
        skip |= {net for net, info in (spec.get("nets") or {}).items()
                 if isinstance(info, dict) and info.get("pour")}
        nets = [n for n in board.nets if n not in skip]
        stats = router.route_all(nets=nets, order=routing.get("order"))
        if verbose:
            for net, info in stats.items():
                print(f"  route {net}: {info}")

    # -- pours --------------------------------------------------------------
    if pour_zones:
        zone_specs = spec.get("pour")
        if zone_specs is None:
            zone_specs = _implied_pours(spec)
        for zone_spec in zone_specs:
            net = zone_spec.get("net", "GND")
            for layer in zone_spec.get("layers", ["F.Cu", "B.Cu"]):
                pour_mod.pour(board, net, layer, rules=rules,
                              clearance=zone_spec.get("clearance"),
                              resolution=zone_spec.get("resolution", 0.15),
                              thermal=zone_spec.get("thermal", True))

    board._route_stats = stats
    if spec.get("stitch", True):
        stats["_stitched"] = stitch(board, rules, widths, verbose=verbose)
    return board


def stitch(board, rules=None, widths=None, *, max_rounds=3, verbose=False):
    """Join pads left stranded by the pour (a ground pad walled in by tracks).

    KiCad's filler would drop such an island on the next refill, leaving the net
    split - better to add the one short track that connects it now.
    """
    from . import drc
    from .geom import Cap, Poly

    rules = rules or Rules.jlcpcb()
    router = Router(board, rules, widths=widths)
    fixed = 0
    for _ in range(max_rounds):
        comps = drc.net_components(board)
        changed = False
        for net, parts in comps.items():
            if len(parts) < 2:
                continue
            main = parts[0]
            for island in parts[1:]:
                pads = [i for i in island if i.kind in ("pad", "via")]
                if not pads:
                    continue
                item = pads[0]
                if isinstance(item.shape, Cap):
                    center = item.shape.center
                else:
                    pts = item.shape.pts
                    center = (sum(p[0] for p in pts) / len(pts),
                              sum(p[1] for p in pts) / len(pts))
                result = router.connect_pad_to(net, center, item.layer, main)
                if result:
                    length, vias = result
                    fixed += 1
                    changed = True
                    if verbose:
                        print(f"  stitch {net} at "
                              f"({center[0]:.2f},{center[1]:.2f}) +{length:.1f} mm, "
                              f"{vias} via")
        if not changed:
            break
    return fixed


def _implied_pours(spec):
    out = []
    for net, info in (spec.get("nets") or {}).items():
        if isinstance(info, dict) and info.get("pour"):
            out.append({"net": net, "layers": info.get("layers", ["F.Cu", "B.Cu"])})
    return out


def _mirror(template):
    """Flip a footprint to the bottom side (x mirror, silk to B.SilkS)."""
    from .board import Graphic, Pad
    for pad in template.pads:
        pad.layers = [l.replace("F.", "B.") for l in pad.layers]
        pad.x = -pad.x
    template.graphics = [
        Graphic(g.kind, g.layer.replace("F.", "B."),
                [(-g.points[0], g.points[1]), (-g.points[2], g.points[3])]
                if g.kind in ("line", "rect") else g.points, g.width)
        for g in template.graphics]
    template.layer = "B.Cu"
    return template


def _add_hole(board, hole, origin):
    """Add a non-plated mounting hole; ``hole`` is [x, y] or {at, drill}."""
    from .board import Footprint, Pad
    if isinstance(hole, dict):
        at = hole.get("at", [0, 0])
        drill = float(hole.get("drill", 3.2))
        pad_size = float(hole.get("pad", drill + 1.2))
    else:
        at = hole
        drill, pad_size = 3.2, 4.4
    fp = Footprint("pcbkit:MountingHole", at[0], at[1], 0.0, attr="through_hole")
    fp.pads.append(Pad("", 0, 0, pad_size, pad_size, shape="circle",
                       type="np_thru_hole", drill=(drill, drill),
                       layers=["*.Cu", "*.Mask"]))
    board.footprints.append(fp)
    return fp


def check_board(board, spec, rules=None):
    rules = rules or rules_for(spec)
    vols = {net: info.get("voltage", 0)
            for net, info in (spec.get("nets") or {}).items()
            if isinstance(info, dict) and info.get("voltage")}
    return check(board, rules, net_voltages=vols)
