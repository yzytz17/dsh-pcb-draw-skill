"""Dump a board through KiCad's own parser, as JSON.

Run this with *KiCad's* Python, not the DSH runtime - only that interpreter has
``pcbnew``:

    "D:\\KiCad\\bin\\python.exe" kicad_probe.py board.kicad_pcb

``pcbkit verify`` does that for you and diffs the result against pcbkit's model,
which is the strongest statement available: KiCad's parser reads the file the
way pcbkit meant it.
"""

from __future__ import annotations

import json
import sys

NM = 1_000_000.0


def mm(value):
    return round(float(value) / NM, 6)


def main(path):
    import pcbnew

    board = pcbnew.LoadBoard(path)
    out = {
        "version": pcbnew.Version(),
        # NOTE: board.GetDesignSettings() is avoided on purpose - it pulls in the
        # full project settings and can block for minutes without a project file.
        "footprints": [],
        "segments": [],
        "vias": [],
        "zones": [],
        "outline": [],
    }

    for fp in board.GetFootprints():
        pos = fp.GetPosition()
        entry = {
            "ref": fp.GetReference(),
            "value": fp.GetValue(),
            "x": mm(pos.x),
            "y": mm(pos.y),
            "angle": round(fp.GetOrientationDegrees() % 360.0, 4),
            "pads": [],
        }
        for pad in fp.Pads():
            ppos = pad.GetPosition()
            entry["pads"].append({
                "number": pad.GetNumber(),
                "x": mm(ppos.x),
                "y": mm(ppos.y),
                "angle": round(pad.GetOrientationDegrees() % 360.0, 4),
                "w": mm(pad.GetSize().x),
                "h": mm(pad.GetSize().y),
                "net": pad.GetNetname() or None,
            })
        out["footprints"].append(entry)

    for track in board.GetTracks():
        if track.Type() == pcbnew.PCB_VIA_T:
            p = track.GetPosition()
            # Do NOT call track.GetWidth() / GetDrillValue() on a PCB_VIA here:
            # in the KiCad 9.0.9 Python binding GetWidth() blocks forever.
            out["vias"].append({"x": mm(p.x), "y": mm(p.y),
                                "net": track.GetNetname() or None})
        else:
            a, b = track.GetStart(), track.GetEnd()
            out["segments"].append({
                "x1": mm(a.x), "y1": mm(a.y), "x2": mm(b.x), "y2": mm(b.y),
                "width": mm(track.GetWidth()),
                "layer": board.GetLayerName(track.GetLayer()),
                "net": track.GetNetname() or None,
            })

    for zone in board.Zones():
        out["zones"].append({
            "net": zone.GetNetname() or None,
            "layer": board.GetLayerName(zone.GetLayer()),
            "filled_polygons": zone.GetFilledPolysList(
                zone.GetLayer()).OutlineCount(),
        })

    box = board.GetBoardEdgesBoundingBox()
    out["bbox"] = {"x1": mm(box.GetLeft()), "y1": mm(box.GetTop()),
                   "x2": mm(box.GetRight()), "y2": mm(box.GetBottom())}

    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
