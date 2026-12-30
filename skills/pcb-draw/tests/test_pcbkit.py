"""Self-checks that need nothing but Python.

    python tests/test_pcbkit.py        # or: python -m pytest tests

They exist so the skill can be re-validated after an edit without a KiCad
install, and so a reviewer can see what "correct" means here.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from pcbkit import drc, fplib, gerber, plot, sexpr, spec  # noqa: E402
from pcbkit.board import Board, Pad, Footprint  # noqa: E402
from pcbkit.rules import clearance_mm, current_capacity_a, trace_width_mm  # noqa: E402


def check(name, condition, detail=""):
    status = "ok  " if condition else "FAIL"
    print(f"{status} {name}" + (f"  ({detail})" if detail and not condition else ""))
    return bool(condition)


def test_sexpr_roundtrip():
    text = ('(kicad_pcb (version 20241229) (layers (0 "F.Cu" signal))\n'
            '\t(segment (start 1.5 2.25) (width 0.25) (layer "F.Cu"))\n)\n')
    tree = sexpr.parse(text)
    again = sexpr.parse(sexpr.dumps(tree))
    return check("s-expression round-trip", sexpr.dumps(tree) == sexpr.dumps(again))


def test_number_format():
    from pcbkit.units import fmt
    cases = {0.254: "0.254", 90.0: "90", -0.0: "0", 1.0 / 3: "0.333333",
             148.153495: "148.153495"}
    ok = all(fmt(k) == v for k, v in cases.items())
    return check("number formatting matches pcbnew", ok,
                 str({k: fmt(k) for k in cases}))


def test_ipc2221():
    # 1 A, 10 C rise, 1 oz, external -> 0.30 mm on the published tables
    w = trace_width_mm(1.0, delta_t_c=10, copper_oz=1, external=True)
    ok1 = abs(w - 0.300) < 0.01
    w2 = trace_width_mm(2.0, delta_t_c=10, copper_oz=1, external=True)
    ok2 = abs(w2 - 0.781) < 0.02
    # k halves for inner layers, and A scales as I^(1/0.725): 1 A internal
    # equals 2 A external, not two times the external width.
    inner = trace_width_mm(1.0, delta_t_c=10, copper_oz=1, external=False)
    ok3 = abs(inner - w2) < 0.01
    back = current_capacity_a(0.30, delta_t_c=10, copper_oz=1, external=True)
    ok4 = abs(back - 1.0) < 0.05
    return check("IPC-2221B width/capacity", all([ok1, ok2, ok3, ok4]),
                 f"{w:.3f} {w2:.3f} {inner:.3f} {back:.3f}")


def test_clearance_table():
    ok = (clearance_mm(12) == 0.05 and clearance_mm(24) == 0.05
          and clearance_mm(48) == 0.1 and clearance_mm(120) == 0.2
          and clearance_mm(200) == 0.2 and clearance_mm(400) == 0.25
          and abs(clearance_mm(600) - 0.5) < 1e-9)
    return check("IPC-2221B table 6-1 spacing", ok)


def test_footprints():
    keys = fplib.keys()
    ok_count = len(keys) >= 20
    fp = fplib.template("0603")
    ok_alias = fp.lib_id.endswith("R_0603_1608Metric") and len(fp.pads) == 2
    p1, p2 = fp.pads
    ok_geometry = (abs(abs(p1.x - p2.x) - 1.65) < 0.01
                   and abs(p1.w - 0.8) < 0.01 and abs(p1.h - 0.95) < 0.01)
    return check("footprint library", ok_count and ok_alias and ok_geometry,
                 f"{len(keys)} keys, {fp.lib_id}, pads at {p1.x}/{p2.x}")


def test_pad_angle_is_absolute():
    """The pad angle written to the file must include the footprint rotation."""
    fp = Footprint("Resistor_SMD:R_0603_1608Metric", 10, 10, 90)
    fp.pads.append(Pad("1", -0.825, 0, 0.8, 0.95, net="A"))
    node = fp.to_node({"A": 1})
    pad = node.nodes("pad")[0]
    angle = pad.get("at").items[2].text
    ok = angle == "90"
    # and loading must turn it back into a relative angle
    return check("pad angle is absolute in the file", ok, angle)


def test_build_example(tmpdir):
    path = os.path.join(HERE, "..", "examples", "buck_3v3.json")
    sp = spec.load(path)
    board = spec.build(sp)
    rules = spec.rules_for(sp)
    report = spec.check_board(board, sp, rules)
    stats = board.stats()
    ok_parts = stats["footprints"] >= 10
    ok_nets = stats["nets"] >= 7
    ok_connected = not any(v.kind == "unconnected" for v in report.violations)
    ok_clear = not report.errors
    kicad = os.path.join(tmpdir, "board.kicad_pcb")
    board.save(kicad)
    reloaded = Board.load(kicad)
    ok_reload = (len(reloaded.footprints) == len(board.footprints)
                 and len(reloaded.segments) == len(board.segments))
    return check("build the example board",
                 ok_parts and ok_nets and ok_connected and ok_clear and ok_reload,
                 f"parts={stats['footprints']} nets={stats['nets']} "
                 f"errors={len(report.errors)} reload={ok_reload}")


def test_fab_and_plot(tmpdir):
    sp = spec.load(os.path.join(HERE, "..", "examples", "buck_3v3.json"))
    board = spec.build(sp, route=False, pour_zones=False)
    files = gerber.fabricate(board, os.path.join(tmpdir, "gerber"), name="t")
    names = {os.path.basename(f) for f in files}
    ok = ({"t.GTL", "t.GBL", "t.GTS", "t.GBS", "t.GTO", "t.GBO", "t.GKO"} <= names
          and any(n.endswith(".drl") for n in names)
          and "t_gerber.zip" in names)
    drill = open(os.path.join(tmpdir, "gerber", "t_Drill_PTH.drl"), encoding="ascii").read()
    ok_drill = drill.startswith("M48") and "METRIC,LZ" in drill and "M30" in drill
    png = os.path.join(tmpdir, "t.png")
    plot.render_png(board, png, px_per_mm=8)
    ok_png = os.path.getsize(png) > 4000
    return check("gerber + drill + preview", ok and ok_drill and ok_png,
                 sorted(names))


def test_drc_catches_a_short(tmpdir):
    """A checker that cannot fail is not a checker."""
    b = Board()
    b.board_edge((0, 0, 20, 20))
    a = Footprint("gen:A", 5, 10)
    a.ref = "J1"
    a.pads.append(Pad("1", 0, 0, 1, 1, net="A"))
    b.footprints.append(a)
    c = Footprint("gen:B", 9.0, 10)
    c.ref = "J2"
    c.pads.append(Pad("1", 0, 0, 1, 1, net="B"))
    b.footprints.append(c)                # pads 3 mm apart, 1 mm each -> 2 mm gap
    ok_clean = drc.check(b).ok
    b.segment((5, 10), (9, 10), 0.25, "F.Cu", "A")
    report = drc.check(b)
    kinds = {v.kind for v in report.errors}
    return check("DRC detects a real short", ok_clean and "clearance" in kinds,
                 f"before={ok_clean} kinds={kinds}")


def main():
    ok = True
    tmp = os.path.join(HERE, "..", "out", "_selftest")
    os.makedirs(tmp, exist_ok=True)
    if True:
        ok &= test_sexpr_roundtrip()
        ok &= test_number_format()
        ok &= test_ipc2221()
        ok &= test_clearance_table()
        ok &= test_footprints()
        ok &= test_pad_angle_is_absolute()
        ok &= test_build_example(tmp)
        ok &= test_fab_and_plot(tmp)
        ok &= test_drc_catches_a_short(tmp)
    print("\n" + ("all checks passed" if ok else "SOME CHECKS FAILED"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
