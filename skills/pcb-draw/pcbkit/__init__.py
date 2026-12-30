"""Numerical helpers.

KiCad board/schematic files store lengths as decimal millimetres, so every
internal computation here stays in millimetres too.  Only the serialiser and
the Gerber writer care about the text form.
"""

from __future__ import annotations

import math

DP = 6          # KiCad writes at most 6 decimal places
NM = 1_000_000  # internal KiCad unit is 1 nm == 1e-6 mm


def fmt(value: float) -> str:
    """Format a length for a KiCad s-expression.

    ``0.254 -> '0.254'``, ``90.0 -> '90'``, ``-0.0 -> '0'``.
    """
    if value is None:
        return "0"
    if isinstance(value, str):
        return value
    v = round(float(value), DP)
    if v == 0:
        return "0"
    text = f"{v:.{DP}f}".rstrip("0").rstrip(".")
    return text


def mm(value: float) -> float:
    """Snap to the file precision so round-trips are stable."""
    return round(float(value), DP)


def mil_to_mm(value: float) -> float:
    return float(value) * 0.0254


def mm_to_mil(value: float) -> float:
    return float(value) / 0.0254


def rot(x: float, y: float, degrees: float) -> tuple[float, float]:
    """Rotate a point about the origin. KiCad rotates counter-clockwise in the
    display frame, which for its (Y down) board coordinates means a negative
    mathematical rotation; ``-degrees`` gives the frame KiCad renders."""
    a = -math.radians(degrees)
    c, s = math.cos(a), math.sin(a)
    return x * c - y * s, x * s + y * c


def deg_norm(degrees: float) -> float:
    d = float(degrees) % 360.0
    return 0.0 if abs(d) < 1e-9 else d
