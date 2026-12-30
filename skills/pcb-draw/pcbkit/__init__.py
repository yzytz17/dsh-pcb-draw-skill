"""pcbkit - generate, check and fabricate PCBs without an EDA GUI.

The public surface is deliberately small::

    from pcbkit import spec, drc, plot, gerber
    board = spec.build(spec.load("board.json"))
    board.save("board.kicad_pcb")
    drc.check(board, rules=spec.rules_for(spec)).ok
    plot.render_png(board, "board_top.png")
    gerber.fabricate(board, "gerber/")

``python -m pcbkit doctor`` reports what the environment can do.
"""

from .board import Board, Footprint, Pad, Segment, Via, Zone
from .rules import Rules, clearance_mm, trace_width_mm
from . import drc, fplib, gerber, geom, plot, pour, router, rules, spec

__version__ = "1.0.0"

__all__ = [
    "Board", "Footprint", "Pad", "Segment", "Via", "Zone",
    "Rules", "trace_width_mm", "clearance_mm",
    "drc", "fplib", "gerber", "geom", "plot", "pour", "router", "rules", "spec",
]
