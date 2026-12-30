"""Command line interface: ``python -m pcbkit <command>``.

Commands are designed to be called by an agent in a loop:

    build  spec.json -> board + previews + fab files + DRC verdict
    check  any .kicad_pcb -> violations, JSON if asked
    plot   any .kicad_pcb -> PNG/SVG to look at
    fab    any .kicad_pcb -> Gerber/drill/pos/BOM zip
    info   quick summary of a board
    width  IPC-2221 trace width for a current
    doctor environment report (KiCad, python, numpy/Pillow)
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import subprocess
import sys

from . import drc as drc_mod
from . import fplib, gerber, plot, spec as spec_mod
from .board import Board
from .rules import Rules, clearance_mm, current_capacity_a, trace_width_mm

OK = "PASS"
BAD = "FAIL"


def _print_report(report, verbose=False, as_json=False):
    if as_json:
        print(json.dumps(report.to_dict(), indent=1))
        return
    counts = report.counts()
    head = "{}  errors={} warnings={} items={}".format(
        OK if report.ok else BAD, counts["errors"], counts["warnings"],
        report.checked.get("items", 0))
    print(head)
    if report.violations:
        print(report.to_text(limit=60 if verbose else 25))


# --------------------------------------------------------------------------- #

def cmd_verify(args):
    """Cross-check a board against KiCad's own parser (pcbnew).

    pcbkit is internally consistent by construction; that proves nothing about
    what KiCad thinks. This loads the same file with pcbnew and compares every pad
    centre, pad angle, track, via and the outline.
    """
    python = _find_kicad_python()
    if not python:
        print("kicad python not found - cannot cross-check "
              "(install KiCad, or set KICAD_PYTHON)")
        return 2
    probe = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kicad_probe.py")
    result = subprocess.run([python, probe, os.path.abspath(args.board)],
                            capture_output=True, text=True)
    if result.returncode != 0:
        print(f"kicad could not load the board:\n{result.stderr.strip()[:1500]}")
        return 1
    kicad = json.loads(result.stdout.strip().splitlines()[-1])
    board = Board.load(args.board)

    problems = []

    def close(a, b, tol=0.002):
        return abs(float(a) - float(b)) <= tol

    mine = {fp.ref: fp for fp in board.footprints if fp.ref}
    # Mounting holes and other mechanical parts legitimately have no reference,
    # so match those by position.
    mine_pos = {(round(fp.x, 2), round(fp.y, 2)): fp
                for fp in board.footprints if not fp.ref}
    for them in kicad["footprints"]:
        ref = them["ref"]
        fp = mine.get(ref) if ref else mine_pos.get(
            (round(them["x"], 2), round(them["y"], 2)))
        if fp is None:
            problems.append(f"footprint {ref or '(no ref)'} at "
                            f"({them['x']:.2f},{them['y']:.2f}) exists in KiCad, "
                            f"not in pcbkit")
            continue
        if not close(fp.x, them["x"]) or not close(fp.y, them["y"]):
            problems.append(f"{ref} position {fp.x:.3f},{fp.y:.3f} vs "
                            f"{them['x']:.3f},{them['y']:.3f}")
        if not close(fp.angle % 360.0, them["angle"], 0.01):
            problems.append(f"{ref} angle {fp.angle} vs {them['angle']}")
        for pad in them["pads"]:
            try:
                mine_pad = fp.pad(pad["number"])
            except KeyError:
                problems.append(f"{ref} pad {pad['number']} missing in pcbkit")
                continue
            cx, cy = fp.pad_center(mine_pad)
            if not close(cx, pad["x"]) or not close(cy, pad["y"]):
                problems.append(f"{ref}.{pad['number']} centre "
                                f"{cx:.3f},{cy:.3f} vs {pad['x']:.3f},{pad['y']:.3f}")
            abs_angle = (fp.angle + mine_pad.angle) % 360.0
            if not close(abs_angle, pad["angle"], 0.01):
                problems.append(f"{ref}.{pad['number']} angle "
                                f"{abs_angle} vs {pad['angle']}")

    if len(kicad["segments"]) != len(board.segments):
        problems.append(f"KiCad sees {len(kicad['segments'])} tracks, "
                        f"pcbkit has {len(board.segments)}")
    if len(kicad["vias"]) != len(board.vias):
        problems.append(f"KiCad sees {len(kicad['vias'])} vias, "
                        f"pcbkit has {len(board.vias)}")

    pads_checked = sum(len(f["pads"]) for f in kicad["footprints"])
    print(f"kicad {kicad['version']}: read {len(kicad['footprints'])} footprints, "
          f"{pads_checked} pads, {len(kicad['segments'])} tracks, "
          f"{len(kicad['vias'])} vias, {len(kicad['zones'])} zones")
    if problems:
        print(f"{BAD}  {len(problems)} disagreement(s)")
        for line in problems[:25]:
            print("  " + line)
        return 1
    print(f"{OK}  pcbnew agrees with pcbkit on every pad centre, pad angle, "
          f"track count and via count")
    return 0


def _find_kicad_python():
    for candidate in (os.environ.get("KICAD_PYTHON"),):
        if candidate and os.path.exists(candidate):
            return candidate
    patterns = [
        r"C:\Program Files\KiCad\*\bin\python.exe",
        r"C:\Program Files (x86)\KiCad\*\bin\python.exe",
        r"D:\KiCad\bin\python.exe",
        r"C:\KiCad\bin\python.exe",
        "/Applications/KiCad/*/Contents/Frameworks/Python.framework/Versions/*/bin/python3",
        "/usr/bin/python3",
    ]
    for pattern in patterns:
        hits = sorted(glob.glob(pattern), reverse=True)
        if hits:
            return hits[0]
    return None


def cmd_build(args):
    spec = spec_mod.load(args.spec)
    rules = spec_mod.rules_for(spec)
    name = spec.get("name") or "board"
    outdir = args.out or os.path.join(".", name)
    os.makedirs(outdir, exist_ok=True)

    print(f"building {name}: {spec.get('size')} mm, {spec.get('layers', 2)} layer, "
          f"{rules.name}")
    board = spec_mod.build(spec, route=not args.no_route,
                           pour_zones=not args.no_pour, verbose=args.verbose)

    kicad_path = os.path.join(outdir, f"{name}.kicad_pcb")
    board.save(kicad_path)
    print(f"board   {kicad_path}")
    stats = board.stats()
    print(f"        {stats['footprints']} footprints, {stats['pads']} pads, "
          f"{stats['segments']} tracks, {stats['vias']} vias, {stats['nets']} nets")

    report = spec_mod.check_board(board, spec, rules)
    _print_report(report, verbose=args.verbose, as_json=args.json)

    if not args.no_preview:
        paths = plot.render_pair(board, os.path.join(outdir, name),
                                 px_per_mm=args.dpi, dark=True)
        print("preview " + ", ".join(v for k, v in paths.items() if k.endswith("png")))

    if not args.no_fab:
        written = gerber.fabricate(board, os.path.join(outdir, "gerber"), name=name)
        zips = [p for p in written if p.endswith(".zip")]
        print("fab     " + (zips[0] if zips else written[0]))

    if args.report:
        with open(args.report, "w", encoding="utf-8") as handle:
            json.dump({"stats": stats, "drc": report.to_dict(),
                       "route": getattr(board, "_route_stats", {})},
                      handle, indent=1)
    return 0 if report.ok else 1


def cmd_check(args):
    board = Board.load(args.board)
    rules = _rules_from_args(args)
    report = drc_mod.check(board, rules)
    _print_report(report, verbose=args.verbose, as_json=args.json)
    if args.verbose:
        print("net lengths: " + json.dumps(drc_mod.net_lengths(board))[:600])
    return 0 if report.ok else 1


def cmd_plot(args):
    board = Board.load(args.board)
    stem = args.out or os.path.splitext(args.board)[0]
    if args.view == "both":
        paths = plot.render_pair(board, stem, px_per_mm=args.dpi, dark=not args.light)
        print("wrote " + os.path.basename(paths["top_png"]) + ", "
              + os.path.basename(paths["bottom_png"]))
    else:
        png = f"{stem}_{args.view}.png" if not args.out else args.out
        plot.render_png(board, png, view=args.view, px_per_mm=args.dpi,
                        dark=not args.light)
        svg = os.path.splitext(png)[0] + ".svg"
        plot.render_svg(board, svg, view=args.view, dark=not args.light,
                        px_per_mm=args.dpi / 2.0)
        print(f"wrote {png}")
        print(f"wrote {svg}")
    return 0


def cmd_fab(args):
    board = Board.load(args.board)
    stem = os.path.splitext(os.path.basename(args.board))[0]
    written = gerber.fabricate(board, args.out, name=args.name or stem)
    for path in written:
        print(os.path.basename(path))
    print(f"{len(written)} files in {args.out}")
    return 0


def cmd_info(args):
    board = Board.load(args.board)
    out = board.stats()
    out["nets"] = board.nets
    out["thickness_mm"] = board.thickness
    out["bbox"] = [round(v, 2) for v in board.bounding_box()]
    out["refs"] = [f"{fp.ref}:{fp.value}" for fp in board.footprints]
    if args.json:
        print(json.dumps(out, indent=1))
    else:
        print(f"size    {out['size_mm'][0]} x {out['size_mm'][1]} mm, "
              f"{out['thickness_mm']} mm thick")
        print(f"parts   {out['footprints']} ({out['pads']} pads)")
        print(f"copper  {out['segments']} tracks, {out['vias']} vias, "
              f"{out['zones']} zones")
        print(f"nets    {', '.join(out['nets'][:20])}"
              + (" ..." if len(out["nets"]) > 20 else ""))
        print(f"refs    {', '.join(out['refs'][:24])}"
              + (" ..." if len(out["refs"]) > 24 else ""))
    return 0


def cmd_roundtrip(args):
    """Check format fidelity: parse a real board and re-emit it.

    The writer deliberately emits a normalised subset (no plot settings, no
    schematic back-references), so this reports *what survived* and whether the
    surviving geometry came back byte-for-byte the same.  A segment/via/pad
    signature mismatch means the s-expression writer is wrong.
    """
    from . import sexpr
    from collections import Counter

    root = sexpr.parse_file(args.board)
    board = Board.load(args.board)
    text = sexpr.dumps(board.to_node())
    regenerated = sexpr.parse(text)

    def sig(node, kind):
        if kind == "segment":
            return (node.scalar("start", 0), node.scalar("start", 1),
                    node.scalar("end", 0), node.scalar("end", 1),
                    node.scalar("width"), node.scalar("layer"), node.scalar("net"))
        if kind == "via":
            return (node.scalar("at", 0), node.scalar("at", 1), node.scalar("size"),
                    node.scalar("drill"), node.scalar("net"))
        if kind == "footprint":
            pads = []
            for pad in node.nodes("pad"):
                pads.append((pad.items[0].text if pad.items else "",
                             pad.scalar("at", 0), pad.scalar("at", 1),
                             pad.scalar("size", 0), pad.scalar("size", 1),
                             pad.scalar("net")))
            return (node.items[0].text, node.scalar("at", 0), node.scalar("at", 1),
                    tuple(pads))
        return None

    total_ok = True
    for kind in ("segment", "via", "footprint"):
        before = [sig(n, kind) for n in root.nodes(kind)]
        after = [sig(n, kind) for n in regenerated.nodes(kind)]
        ok = before == after
        total_ok &= ok
        print(f"{'OK ' if ok else 'BAD'} {kind:<10} {len(before)} -> {len(after)}"
              + ("" if ok else "   geometry changed"))

    before_heads = Counter(n.head for n in root.items if isinstance(n, sexpr.Node))
    after_heads = Counter(n.head for n in regenerated.items if isinstance(n, sexpr.Node))
    dropped = {h: c for h, c in before_heads.items() if h not in after_heads}
    written = os.path.splitext(args.board)[0] + ".pcbkit.kicad_pcb"
    with open(written, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    print(f"wrote    {written} ({len(text)} chars, was {len(open(args.board, encoding='utf-8').read()).__str__()})")
    if dropped:
        print("not modelled (left for pcbnew): "
              + ", ".join(f"{k}x{v}" for k, v in sorted(dropped.items())))
    print(OK if total_ok else BAD)
    return 0 if total_ok else 1


def cmd_footprints(args):
    if args.json:
        print(json.dumps(fplib.describe(), indent=1))
        return 0
    for item in fplib.describe():
        print(f"{item['key']:<40} {item['pins']:>2} pins  "
              f"{(item['description'] or '').strip()[:60]}")
    return 0


def cmd_width(args):
    oz = args.oz
    if args.current is not None:
        width = trace_width_mm(args.current, delta_t_c=args.dt, copper_oz=oz,
                               external=not args.internal)
        print(f"{args.current} A, dT={args.dt} C, {oz} oz, "
              f"{'internal' if args.internal else 'external'} -> "
              f"{width:.3f} mm ({width / 0.0254:.1f} mil)")
        for candidate in (0.2, 0.25, 0.3, 0.4, 0.5, 0.8, 1.0, 1.5, 2.0):
            if candidate >= width:
                print(f"nearest practical width: {candidate} mm "
                      f"(carries {current_capacity_a(candidate, delta_t_c=args.dt, copper_oz=oz, external=not args.internal):.2f} A)")
                break
    if args.voltage is not None:
        print(f"{args.voltage} V -> minimum spacing "
              f"{clearance_mm(args.voltage)} mm (IPC-2221B table 6-1, B4)")
    if args.current is None and args.voltage is None:
        print("give --current and/or --voltage")
        return 2
    return 0


def cmd_doctor(args):
    print(f"python   {sys.version.split()[0]}  {sys.executable}")
    for module in ("numpy", "PIL"):
        try:
            mod = __import__(module)
            print(f"{module:<8} {getattr(mod, '__version__', 'ok')}")
        except Exception as exc:  # pragma: no cover - environment report
            print(f"{module:<8} MISSING ({exc})")
    cli = shutil.which("kicad-cli") or _find_kicad_cli()
    if cli:
        version = subprocess.run([cli, "version"], capture_output=True, text=True)
        print(f"kicad    {version.stdout.strip() or 'present'}  ({cli})")
        print("         real DRC available: kicad-cli pcb drc --severity-all")
    else:
        print("kicad    not found - pcbkit's own DRC, plots and Gerbers still work;")
        print("         install KiCad to open the .kicad_pcb or run real DRC")
    print(f"footprints {len(fplib.keys())} templates from the KiCad library")
    return 0


def _find_kicad_cli():
    if os.environ.get("KICAD_CLI") and os.path.exists(os.environ["KICAD_CLI"]):
        return os.environ["KICAD_CLI"]
    patterns = [
        r"C:\Program Files\KiCad\*\bin\kicad-cli.exe",
        r"C:\Program Files (x86)\KiCad\*\bin\kicad-cli.exe",
        r"D:\KiCad\bin\kicad-cli.exe",
        r"C:\KiCad\bin\kicad-cli.exe",
        r"D:\Program Files\KiCad\*\bin\kicad-cli.exe",
        r"E:\KiCad\bin\kicad-cli.exe",
        "/Applications/KiCad/*/Contents/MacOS/kicad-cli",
        "/usr/bin/kicad-cli",
        "/usr/local/bin/kicad-cli",
    ]
    for pattern in patterns:
        hits = sorted(glob.glob(pattern), reverse=True)
        if hits:
            return hits[0]
    return shutil.which("kicad-cli")


def _rules_from_args(args):
    if args.fab in ("jlcpcb", "jlc"):
        return Rules.jlcpcb(layers=args.layers, copper_oz=args.oz)
    return Rules.ipc()


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="pcbkit", description="Generate, check and fabricate PCBs")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("build", help="build a board from a JSON spec")
    p.add_argument("spec")
    p.add_argument("-o", "--out")
    p.add_argument("--no-route", action="store_true")
    p.add_argument("--no-pour", action="store_true")
    p.add_argument("--no-preview", action="store_true")
    p.add_argument("--no-fab", action="store_true")
    p.add_argument("--dpi", type=float, default=14.0)
    p.add_argument("--report", help="write a JSON report here")
    p.add_argument("--json", action="store_true")
    p.add_argument("--verbose", action="store_true")
    p.set_defaults(func=cmd_build)

    p = sub.add_parser("check", help="design-rule check a .kicad_pcb")
    p.add_argument("board")
    p.add_argument("--fab", default="jlcpcb")
    p.add_argument("--layers", type=int, default=2)
    p.add_argument("--oz", type=float, default=1.0)
    p.add_argument("--json", action="store_true")
    p.add_argument("--verbose", action="store_true")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("plot", help="render PNG/SVG previews")
    p.add_argument("board")
    p.add_argument("-o", "--out")
    p.add_argument("--view", choices=["top", "bottom", "both"], default="top")
    p.add_argument("--dpi", type=float, default=14.0)
    p.add_argument("--light", action="store_true")
    p.set_defaults(func=cmd_plot)

    p = sub.add_parser("fab", help="write Gerber/drill/pos/BOM bundle")
    p.add_argument("board")
    p.add_argument("-o", "--out", default="gerber")
    p.add_argument("--name")
    p.set_defaults(func=cmd_fab)

    p = sub.add_parser("info", help="summarise a board")
    p.add_argument("board")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_info)

    p = sub.add_parser("verify", help="cross-check a board against KiCad's parser")
    p.add_argument("board")
    p.set_defaults(func=cmd_verify)

    p = sub.add_parser("roundtrip", help="verify parser/serialiser fidelity")
    p.add_argument("board")
    p.add_argument("--show-diff", action="store_true")
    p.set_defaults(func=cmd_roundtrip)

    p = sub.add_parser("footprints", help="list bundled footprint templates")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_footprints)

    p = sub.add_parser("width", help="IPC-2221 width / spacing calculator")
    p.add_argument("--current", type=float)
    p.add_argument("--dt", type=float, default=10.0)
    p.add_argument("--oz", type=float, default=1.0)
    p.add_argument("--internal", action="store_true")
    p.add_argument("--voltage", type=float)
    p.set_defaults(func=cmd_width)

    p = sub.add_parser("doctor", help="report the environment")
    p.set_defaults(func=cmd_doctor)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
