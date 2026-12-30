"""Footprint templates built from the bundled KiCad-library geometry table.

``fplib.json`` next to this module holds pad/silk geometry extracted verbatim
from the official KiCad footprint library (see ``references/footprints.md`` for
provenance), so a generated board uses land patterns a fab already knows instead
of numbers someone guessed.
"""

from __future__ import annotations

import json
import os

from .board import Footprint, Graphic, Pad

_HERE = os.path.dirname(os.path.abspath(__file__))
_DATA = os.path.join(_HERE, "fplib.json")

_cache = None

# Friendly aliases so a spec can say "0603" instead of the library name.
ALIASES = {
    "0402": "R_0402_1005Metric",
    "0603": "R_0603_1608Metric",
    "0805": "R_0805_2012Metric",
    "1206": "R_1206_3216Metric",
    "R_0402": "R_0402_1005Metric", "R_0603": "R_0603_1608Metric",
    "R_0805": "R_0805_2012Metric", "R_1206": "R_1206_3216Metric",
    "C_0402": "R_0402_1005Metric", "C_0603": "R_0603_1608Metric",
    "C_0805": "R_0805_2012Metric", "C_1206": "R_1206_3216Metric",
    "SOT23": "SOT-23", "SOT23-6": "SOT-23-6", "SOT-223": "SOT-223-3_TabPin2",
    "SOIC8": "SOIC-8_3.9x4.9mm_P1.27mm",
    "SOIC16": "SOIC-16_3.9x9.9mm_P1.27mm",
    "TSSOP20": "TSSOP-20_4.4x6.5mm_P0.65mm",
    "LQFP48": "LQFP-48_7x7mm_P0.5mm",
    "SOD323": "D_SOD-323", "SOD123": "D_SOD-123",
    "HDR1X2": "PinHeader_1x02_P2.54mm_Vertical",
    "HDR1X4": "PinHeader_1x04_P2.54mm_Vertical",
    "HDR1X8": "PinHeader_1x08_P2.54mm_Vertical",
    "MOUNT_M3": "MountingHole_3.2mm_M3",
    "XTAL3225": "Crystal_SMD_3225-4Pin_3.2x2.5mm",
    "LED0805": "LED_0805_2012Metric",
    "DPAK": "TO-252-2",
}


def library() -> dict:
    global _cache
    if _cache is None:
        with open(_DATA, "r", encoding="utf-8") as handle:
            _cache = json.load(handle)
    return _cache


def keys():
    return [fp["key"] for fp in library()["footprints"]]


def describe() -> list:
    out = []
    for fp in library()["footprints"]:
        out.append({"key": fp["key"], "pins": fp.get("pins_count"),
                    "library": fp.get("library"),
                    "description": (fp.get("description") or "")[:80]})
    return out


def _resolve(key: str):
    target = ALIASES.get(key, key)
    catalog = library()["footprints"]
    for fp in catalog:
        if fp["key"] == target:
            return fp
    # tolerant lookup: case-insensitive, then common library prefixes
    lowered = target.lower()
    for fp in catalog:
        if fp["key"].lower() == lowered:
            return fp
    for prefix in ("D_", "R_", "C_", "L_", "LED_"):
        for fp in catalog:
            if fp["key"].lower() == (prefix + target).lower():
                return fp
    for fp in catalog:
        if lowered in fp["key"].lower():
            return fp
    raise KeyError(f"unknown footprint {key!r}; known: {', '.join(keys())}")


def template(key: str) -> Footprint:
    """Build a fresh :class:`~pcbkit.board.Footprint` for ``key``."""
    data = _resolve(key)
    # Use the *official* library nickname: the geometry came from that library,
    # so KiCad resolves it against an installed kicad-footprints instead of
    # warning about an unknown 'pcbkit' library.
    lib = data.get("library") or "pcbkit"
    fp = Footprint(f"{lib}:{data['key']}", layer="F.Cu",
                   attr=data.get("attr") or "smd")
    for spec in data["pads"]:
        drill = _drill(spec.get("drill"))
        pad = Pad(spec["number"], spec.get("x", 0.0), spec.get("y", 0.0),
                  spec.get("w", 0.5), spec.get("h", 0.5),
                  shape=spec.get("shape", "rect"),
                  type=spec.get("type", "smd"),
                  angle=spec.get("angle", 0.0),
                  drill=drill,
                  rratio=spec.get("rratio", 0.25),
                  layers=spec.get("layers"))
        fp.pads.append(pad)
    silk = data.get("silk") or {}
    for line in silk.get("lines", []):
        fp.graphics.append(Graphic("line", "F.SilkS",
                                   [(line[0], line[1]), (line[2], line[3])], 0.12))
    for rect in silk.get("rects", []):
        fp.graphics.append(Graphic("rect", "F.SilkS", list(rect), 0.12))
    for circle in silk.get("circles", []):
        fp.graphics.append(Graphic("circle", "F.SilkS", list(circle), 0.12))
    fab = data.get("fab") or {}
    for line in fab.get("lines", []):
        fp.graphics.append(Graphic("line", "F.Fab",
                                   [(line[0], line[1]), (line[2], line[3])], 0.1))
    for rect in fab.get("rects", []):
        fp.graphics.append(Graphic("rect", "F.Fab", list(rect), 0.1))
    court = data.get("courtyard")
    if court:
        fp.graphics.append(Graphic("rect", "F.CrtYd", list(court), 0.05))
    return fp


def _drill(value):
    if not value:
        return None
    if isinstance(value, (int, float)):
        return (float(value), float(value))
    text = str(value).lower().replace("mm", "")
    if "x" in text:
        a, b = text.split("x", 1)
        return (float(a), float(b))
    return (float(text), float(text))


def pin_count(key: str) -> int:
    data = _resolve(key)
    return data.get("pins_count") or len(data["pads"])


def pin_numbers(key: str) -> list:
    data = _resolve(key)
    return [p["number"] for p in data["pads"]]


def courtyard(key: str) -> tuple:
    data = _resolve(key)
    box = data.get("courtyard")
    if box:
        return tuple(box)
    xs = [p.get("x", 0) for p in data["pads"]]
    ys = [p.get("y", 0) for p in data["pads"]]
    return (min(xs) - 0.5, min(ys) - 0.5, max(xs) + 0.5, max(ys) + 0.5)
