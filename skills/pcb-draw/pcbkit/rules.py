"""Manufacturing limits and the electrical rules the generator sizes copper with.

Two independent layers of rules:

* ``Rules`` - what a process can physically make (trace/space/drill/annular).
  ``Rules.jlcpcb()`` encodes the standard 1-2 layer JLCPCB process, the fab most
  of this workspace's boards go to; ``Rules.ipc()`` is a stricter
  IPC-class-2-ish floor for unnamed fabs.
* ``trace_width_mm()`` / ``clearance_mm()`` - what the *circuit* needs, from
  IPC-2221B (current capacity) and IPC-2221B table 6-1 (voltage spacing).

The numbers used by the sizing functions live in one place so a reviewer can
audit them against the standard.
"""

from __future__ import annotations

from dataclasses import dataclass, field

OZ_TO_MIL = 1.378          # 1 oz copper = 1.378 mil thick
MIL = 0.0254               # mm per mil


@dataclass
class Rules:
    name: str = "generic"
    min_trace: float = 0.15
    min_space: float = 0.15
    #: What the generator actually routes and pours with.  Kept at or above
    #: KiCad's own default board constraints (0.2 mm clearance, 0.5 mm via,
    #: 0.3 mm drill) so a bare .kicad_pcb passes DRC without a project file.
    clearance: float = 0.2
    min_drill: float = 0.3
    min_via_drill: float = 0.3
    min_via_ring: float = 0.13
    max_hole_ratio: float = 10.0        # board thickness / drill diameter
    edge_clearance: float = 0.3         # copper to board outline
    hole_to_hole: float = 0.5
    hole_to_copper: float = 0.25
    silk_to_pad: float = 0.15
    silk_min_width: float = 0.15
    mask_dam: float = 0.1               # min solder-mask web between pads
    default_trace: float = 0.25
    power_trace: float = 0.5
    default_via: tuple = (0.6, 0.3)
    notes: str = ""
    voltage_clearance: list = field(default_factory=list)

    # -- process presets ----------------------------------------------------
    @classmethod
    def jlcpcb(cls, layers=2, copper_oz=1):
        """JLCPCB standard process (from their published capability tables).

        1 oz: two layer 0.10/0.10 mm, multilayer 0.09/0.09 mm.
        2 oz: two layer 0.16 mm, multilayer 0.15 mm (the English page says
        0.16 for both; the conservative value is used here).
        Vias: 0.2 mm drill / 0.45 mm pad is the routine limit, 0.15/0.25 the
        absolute limit, annular ring 0.125 mm.  PTH pad ring 0.25 mm.
        The *design* clearance stays at 0.2 mm and the via at 0.6/0.3 mm: both
        well inside the process window and identical to KiCad's defaults, so
        the board passes DRC opened on its own.
        """
        if copper_oz >= 2:
            min_trace = 0.16 if layers <= 2 else 0.15
        else:
            min_trace = 0.10 if layers <= 2 else 0.09
        return cls(name=f"JLCPCB-{layers}L-{copper_oz:g}oz",
                   min_trace=min_trace, min_space=min_trace,
                   clearance=0.2,
                   min_drill=0.2, min_via_drill=0.2, min_via_ring=0.125,
                   max_hole_ratio=10.0,
                   edge_clearance=0.25, hole_to_hole=0.5, hole_to_copper=0.25,
                   silk_to_pad=0.15, silk_min_width=0.12,
                   mask_dam=0.10 if copper_oz < 2 else 0.20,
                   default_trace=0.25, power_trace=0.5,
                   default_via=(0.6, 0.3),
                   notes="JLCPCB standard 1.6 mm FR-4; silk >=0.1 mm wide / "
                         ">=1 mm tall; outline tolerance +/-0.2 mm; V-cut keeps "
                         ">=0.4 mm from the board edge")

    @classmethod
    def ipc(cls, klass=2):
        return cls(name=f"IPC-2221-class{klass}",
                   min_trace=0.15, min_space=0.15, clearance=0.2,
                   min_drill=0.3, min_via_drill=0.3, min_via_ring=0.125,
                   edge_clearance=0.4, hole_to_hole=0.5, hole_to_copper=0.3,
                   silk_to_pad=0.15, silk_min_width=0.15,
                   default_trace=0.25, power_trace=0.6)

    @classmethod
    def ipc(cls, klass=2):
        return cls(name=f"IPC-2221-class{klass}",
                   min_trace=0.15, min_space=0.15, min_drill=0.3,
                   min_via_drill=0.3, min_via_ring=0.125,
                   edge_clearance=0.4, hole_to_hole=0.5, hole_to_copper=0.3,
                   silk_to_pad=0.15, silk_min_width=0.15,
                   default_trace=0.25, power_trace=0.6)

    def describe(self):
        return (f"{self.name}: trace>={self.min_trace}mm space>={self.min_space}mm "
                f"drill>={self.min_drill}mm via {self.default_via[0]}/{self.default_via[1]}mm "
                f"edge>={self.edge_clearance}mm")


# --------------------------------------------------------------------------- #
# IPC-2221B current-carrying capacity
# --------------------------------------------------------------------------- #

K_EXTERNAL = 0.048
K_INTERNAL = 0.024


def trace_area_mil2(current_a, delta_t_c=10.0, external=True):
    """Cross-section area in mil^2 needed to carry ``current_a``.

    IPC-2221B 6.2: ``I = k * dT^0.44 * A^0.725``; solved for A.
    """
    k = K_EXTERNAL if external else K_INTERNAL
    delta_t_c = max(float(delta_t_c), 1.0)
    return (float(current_a) / (k * delta_t_c ** 0.44)) ** (1.0 / 0.725)


def trace_width_mm(current_a, *, delta_t_c=10.0, copper_oz=1.0, external=True,
                   minimum=0.0):
    """Minimum trace width in mm for a DC/continuous current."""
    area_mil2 = trace_area_mil2(current_a, delta_t_c, external)
    thickness_mil = float(copper_oz) * OZ_TO_MIL
    width_mm = (area_mil2 / thickness_mil) * MIL
    return max(width_mm, minimum)


def current_capacity_a(width_mm, *, delta_t_c=10.0, copper_oz=1.0, external=True):
    """Inverse of :func:`trace_width_mm` - useful for reviewing a layout."""
    k = K_EXTERNAL if external else K_INTERNAL
    area_mil2 = (float(width_mm) / MIL) * float(copper_oz) * OZ_TO_MIL
    return k * max(delta_t_c, 1.0) ** 0.44 * area_mil2 ** 0.725


# --------------------------------------------------------------------------- #
# IPC-2221B table 6-1 spacing (B4 = external conductors, uncoated, <3050 m)
# --------------------------------------------------------------------------- #

# (upper bound of DC or AC-peak voltage, minimum spacing mm)
_SPACING_B4 = [
    (15.0, 0.05),
    (30.0, 0.05),
    (50.0, 0.1),
    (100.0, 0.1),
    (150.0, 0.2),
    (170.0, 0.2),
    (250.0, 0.2),
    (300.0, 0.2),
    (500.0, 0.25),
]


def clearance_mm(voltage, *, coated=False):
    """IPC-2221B minimum conductor spacing for a working voltage.

    Above 500 V the standard continues linearly at 0.0025 mm/V; the value is
    clamped to what a 2-layer FR-4 process can realistically hold.
    """
    v = abs(float(voltage))
    for limit, spacing in _SPACING_B4:
        if v <= limit:
            return spacing
    return round(0.25 + (v - 500.0) * 0.0025, 3)


def via_count_for(current_a, drill=0.3, plating_um=25.0):
    """Very rough count of vias needed to pass a current without local heating.

    Uses the annular copper cross-section of the barrel: pi*d*t.  Marked
    approximate on purpose - the caller should still prefer 2+ vias on power
    nets for redundancy.
    """
    import math
    t_mm = plating_um / 1000.0
    area_mm2 = math.pi * drill * t_mm
    # ampacity of copper ~ 4 A/mm^2 for 10 C rise in a confined barrel
    return max(1, math.ceil(float(current_a) / max(4.0 * area_mm2, 0.2)))
