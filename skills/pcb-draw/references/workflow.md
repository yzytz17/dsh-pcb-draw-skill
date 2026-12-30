# Board workflow: from requirement to fab bundle

This is the procedure the agent follows. It exists because most bad first boards fail
for reasons that have nothing to do with routing quality: a part that does not exist,
a connector facing the wrong way, a power trace sized by habit, or a board that was
never checked by anything except the program that drew it.

## 1. Capture the circuit

Write down, before touching geometry:

- **Components**: reference, package, value, and the package's *pad geometry*.
- **Nets**: every net and its pads. A net with one pad is a mistake or a test point.
- **Supply rails**: voltage and current for each. If a rail feeds an unknown load, use
  the regulator's rating and say so.

The spec file is the record. A component with `"pins": {"1": "VIN", "2": "GND"}` is
verified by `pcbkit` — every pad named in `pins` must exist, and every pad not named
stays unconnected (`net None`), which the connectivity check ignores but a human
reviewer should not: an unconnected pin is usually a mistake.

## 2. Size the copper first

```
pcbkit width --current 2.0 --dt 10 --oz 1        -> 0.78 mm (external)
pcbkit width --voltage 48                        -> 0.10 mm spacing
```

Rules of thumb that agree with IPC-2221B:

| current | 1 oz external, 10 °C | practical width |
|---|---|---|
| 0.5 A | 0.16 mm | 0.25 mm |
| 1 A | 0.30 mm | 0.40 mm |
| 2 A | 0.78 mm | 0.80 mm |
| 3 A | 1.35 mm | 1.50 mm |
| 5 A | 2.6 mm | 2.5 mm + pour |

Internal layers need roughly double the width (k halves). Vias: a 0.3 mm drill on
25 µm plating is about 1.8 A, so a 3 A power net wants 2 vias in parallel — never one.

## 3. Place

Order: connectors → large parts → power stage → the small stuff.

- **Connector on an edge, pads pointing in.** Check the footprint's local pad
  coordinates before choosing an angle: `PinHeader_1x04_P2.54mm_Vertical` runs its
  pads along **+y** from the origin, so placed at `(9, 27)` with angle 0 on a board that
  ends at y = 35 the last two pads hang outside the board and the router reports
  "pad blocked". Angle 90 puts them along x, inside.
- **Decoupling**: within 3 mm of the pin, on the same layer, with its own via to the
  plane if the plane is on the other side.
- **Feedback divider** next to the regulator's FB pin, away from the inductor and switch
  node; the switch node copper is the smallest area that still carries the current.
- **Isolation**: keep 3 mm+ between a switching node and an analog node; use the voltage
  table for anything above 30 V.
- **Mounting holes**: keep 3 mm from pads and traces (the head and driver need room).
- Courtyard overlap is a warning, not an error, in KiCad — but two parts physically
  cannot occupy the same square millimetre, so treat it as an error.

## 4. Route

`pcbkit` routes on a 0.3 mm grid with A*, two layers, vias costed at 28 steps.

- Put the order in the spec: `"route": {"order": ["VIN", "SW", "VOUT", "GND"]}`. Short,
  wide power nets first; they are the least flexible.
- If a net fails ("pad blocked" / no path), the pad is probably outside the board or
  walled in by other copper. Move the part; do not widen the grid.
- Vias cost, so a route that needs many usually means a bad placement.
- After routing, the stitcher connects any pad whose net ended up in two pieces. A
  stitch of a few millimetres is normal; if there are many, placement is wrong.

## 5. Verify — three independent looks

1. `pcbkit check board.kicad_pcb --verbose` — geometry, per-net connectivity, hole
   spacing, edge distance, silk over pad.
2. `pcbkit verify board.kicad_pcb` — KiCad's `pcbnew` re-parses the file and every pad
   centre, pad angle, track and via is compared with pcbkit's model. A writer can be
   internally consistent and still wrong; this is the check that catches it. Uses
   KiCad's bundled Python (`D:\KiCad\bin\python.exe`, `/Applications/KiCad/...`), found
   automatically; `KICAD_PYTHON` overrides.
3. `kicad-cli pcb drc --severity-all --units mm -o rpt.txt board.kicad_pcb` — the
   reference implementation. Read the kinds, not the count:
   - `clearance`, `shorting_items`, `unconnected_items`, `drill_out_of_range`,
     `via_diameter`, `hole_to_hole`, `solder_mask_bridge` → real, fix them.
   - `lib_footprint_issues` naming a *standard* library → the machine's library table is
     not configured; not a file defect.
   - `isolated_copper` on a poured zone → the fill representation, see
     `kicad-format.md` §A.2.
4. **Look at the PNG.** Then check: every refdes readable and not on a pad; connector
   accessible from the board edge; no trace crossing a mounting hole; power traces
   visibly wider than signals; the outline closed.

Report which checker ran and what it said. "DRC clean" without naming the checker is
not evidence.

## 6. Fabricate

`pcbkit fab board.kicad_pcb -o gerber/` writes:

| file | content |
|---|---|
| `*.GTL` / `*.GBL` / `*.G1`.. | copper per layer, RS-274X, `%FSLAX46Y46*%`, `%MOMM*%` |
| `*.GTS` / `*.GBS` | solder mask, pads expanded 0.05 mm |
| `*.GTO` / `*.GBO` | silkscreen including refdes (stroke font, no KiCad needed) |
| `*.GKO` | board outline |
| `*_Drill_PTH.drl` / `_NPTH.drl` | Excellon, `M48 / METRIC,LZ / T01C0.30 / M05,90` |
| `*_pos.csv` | `Designator, Mid X, Mid Y, Layer, Rotation, Value, Package` |
| `*_bom.csv` | grouped by value + footprint |
| `*.zip` | everything above, ready to upload |

The drill/gerber dialect was copied from an EasyEDA Pro export this workspace actually
had manufactured at JLCPCB (`gerber/Gerber_TopLayer.GTL`, `gerber/Drill_PTH_Through.DRL`),
so the headers are known-good for that fab.

Before uploading: confirm layer count, board thickness, copper weight, surface finish,
and that the outline is inside the panel size. Those are order-form choices, not file
contents.

## 7. When something is wrong

| symptom | usual cause |
|---|---|
| `board load failed` in KiCad | wrong `(version ...)` for the installed release, or v10-style net names in a v9 file |
| KiCad DRC `shorting_items` on a rotated part | pad `(at ...)` angle written as relative, see `kicad-format.md` §A.1 |
| `unconnected_items` only between zone fragments | raster fill written as many `filled_polygon`s, see §A.2 |
| router reports `pad blocked` | footprint hangs off the board, or pads overlap after rotation |
| pad/zone clearance off by ~0.1 mm | mixing the fab minimum with KiCad's default constraint, see §A.3 |
| courtyard warnings on a clean layout | rotated footprints whose local pad direction was not checked |
