"""Render a board to SVG or PNG so a human (or a vision model) can check it.

Two backends share one primitive list: the SVG output is the editable artefact,
the PNG is the thing you look at before shipping.  Both are produced from the
board model, never from KiCad, so they work in a headless CI run.
"""

from __future__ import annotations

import math
import os

_LIGHT = {
    "bg": "#ffffff",
    "F.Cu": "#c83434",
    "B.Cu": "#4d7fd4",
    "F.SilkS": "#101010",
    "B.SilkS": "#606060",
    "Edge.Cuts": "#8a6d1f",
    "text": "#101010",
}

_DARK = {
    "bg": "#11131a",
    "F.Cu": "#e05252",
    "B.Cu": "#5b8ee6",
    "F.SilkS": "#e8e8ea",
    "B.SilkS": "#8a8f9c",
    "Edge.Cuts": "#d8b04a",
    "text": "#e8e8ea",
}


def _blend(hex_a, hex_b, alpha):
    a = _rgb(hex_a)
    b = _rgb(hex_b)
    out = [round(a[i] * (1 - alpha) + b[i] * alpha) for i in range(3)]
    return "#%02x%02x%02x" % tuple(out)


def _rgb(hex_color):
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _theme(dark):
    return _DARK if dark else _LIGHT


# --------------------------------------------------------------------------- #
# scene building
# --------------------------------------------------------------------------- #

def _pads_of(board):
    for fp in board.footprints:
        for pad in fp.pads:
            yield fp, pad


def build_scene(board, *, view="top", dark=True, show_silk=True, show_text=True,
                show_zones=True):
    """Flatten the board into a list of drawing primitives."""
    theme = _theme(dark)
    scenes = []
    x1, y1, x2, y2 = board.bounding_box()
    cx = (x1 + x2) / 2.0
    mirror = view == "bottom"

    def mx(x):
        return (2 * cx - x) if mirror else x

    # --- copper zones (behind everything) -----------------------------------
    if show_zones:
        for zone in board.zones:
            if not zone.filled:
                continue
            if view == "top" and zone.layer == "B.Cu":
                color = _blend(theme["bg"], theme["B.Cu"], 0.30)
            elif view == "bottom" and zone.layer == "F.Cu":
                color = _blend(theme["bg"], theme["F.Cu"], 0.25)
            elif zone.layer in ("F.Cu", "B.Cu"):
                color = _blend(theme["bg"], theme[zone.layer], 0.55)
            else:
                continue
            for poly in zone.filled:
                scenes.append(("poly", [(mx(x), y) for x, y in poly], color, None))

    # --- tracks -------------------------------------------------------------
    for seg in board.segments:
        if seg.layer not in ("F.Cu", "B.Cu", "In1.Cu", "In2.Cu"):
            continue
        if view == "top" and seg.layer == "B.Cu":
            color = _blend(theme["bg"], theme["B.Cu"], 0.55)
        elif view == "bottom" and seg.layer == "F.Cu":
            color = _blend(theme["bg"], theme["F.Cu"], 0.4)
        else:
            color = theme.get(seg.layer, theme["F.Cu"])
        scenes.append(("line", (mx(seg.start[0]), seg.start[1]),
                       (mx(seg.end[0]), seg.end[1]), seg.width, color))

    # --- vias ---------------------------------------------------------------
    for via in board.vias:
        color = theme["F.Cu"] if view != "bottom" else theme["B.Cu"]
        scenes.append(("circle", (mx(via.x), via.y), via.size / 2.0, color))
        scenes.append(("circle", (mx(via.x), via.y), via.drill / 2.0, theme["bg"]))

    # --- pads ---------------------------------------------------------------
    for fp, pad in _pads_of(board):
        if pad.type in ("thru_hole", "np_thru_hole"):
            color = theme["F.Cu"] if view != "bottom" else theme["B.Cu"]
        else:
            side = pad.layers[0] if pad.layers else "F.Cu"
            if side == "B.Cu" and view != "bottom":
                color = _blend(theme["bg"], theme["B.Cu"], 0.6)
            elif side == "F.Cu" and view == "bottom":
                color = _blend(theme["bg"], theme["F.Cu"], 0.45)
            else:
                color = theme.get(side, theme["F.Cu"])
        cxp, cyp = fp.pad_center(pad)
        cxp = mx(cxp)
        if pad.shape == "circle":
            scenes.append(("circle", (cxp, cyp), pad.w / 2.0, color))
        elif pad.shape == "oval":
            if pad.w >= pad.h:
                half = (pad.w - pad.h) / 2.0
                a = (cxp - half, cyp)
                b = (cxp + half, cyp)
                r = pad.h
            else:
                half = (pad.h - pad.w) / 2.0
                a = (cxp, cyp - half)
                b = (cxp, cyp + half)
                r = pad.w
            scenes.append(("line", a, b, r, color))
        else:
            pts = [(mx(x), y) for x, y in fp.pad_polygon(pad)]
            radius = 0.0
            if pad.shape == "roundrect":
                radius = min(pad.w, pad.h) * pad.rratio
            scenes.append(("poly", pts, color, None))
            if radius > 0.01:
                pass
        if pad.drill:
            scenes.append(("circle", (cxp, cyp), min(pad.drill) / 2.0, theme["bg"]))

    # --- silkscreen ---------------------------------------------------------
    if show_silk:
        for fp in board.footprints:
            side = "F.SilkS" if (fp.layer == "F.Cu") == (view != "bottom") else "B.SilkS"
            color = theme[side]
            for g in fp.graphics:
                if g.layer not in ("F.SilkS", "B.SilkS"):
                    continue
                if (g.layer == "F.SilkS") != (fp.layer == "F.Cu"):
                    continue
                if g.kind == "line":
                    (ax, ay), (bx, by) = g.points
                    scenes.append(("line", (mx(fp.to_board(ax, ay)[0]), fp.to_board(ax, ay)[1]),
                                   (mx(fp.to_board(bx, by)[0]), fp.to_board(bx, by)[1]),
                                   g.width, color))
                elif g.kind == "rect":
                    ax, ay, bx, by = g.points
                    corners = [(ax, ay), (bx, ay), (bx, by), (ax, by)]
                    absn = [fp.to_board(px, py) for px, py in corners]
                    for k in range(4):
                        p = absn[k]
                        q = absn[(k + 1) % 4]
                        scenes.append(("line", (mx(p[0]), p[1]), (mx(q[0]), q[1]),
                                       g.width, color))
            # reference designator
            if show_text and fp.ref:
                bx = fp.courtyard()
                scenes.append(("text", fp.ref, mx((bx[0] + bx[2]) / 2), bx[1] - 0.55,
                               1.0, color))
        for text in board.gr_texts:
            if (text.layer == "F.SilkS") == (view != "bottom"):
                scenes.append(("text", text.text, mx(text.x), text.y, text.size,
                               theme["Edge.Cuts"]))

    # --- board outline ------------------------------------------------------
    for line in board.gr_lines:
        if line.layer == "Edge.Cuts":
            scenes.append(("line", (mx(line.start[0]), line.start[1]),
                           (mx(line.end[0]), line.end[1]), max(line.width, 0.12),
                           theme["Edge.Cuts"]))
    return scenes, theme, (x1, y1, x2, y2)


# --------------------------------------------------------------------------- #
# SVG
# --------------------------------------------------------------------------- #

def render_svg(board, path=None, *, view="top", dark=True, px_per_mm=6.0, **kwargs):
    scenes, theme, (x1, y1, x2, y2) = build_scene(board, view=view, dark=dark, **kwargs)
    pad = 1.5
    w = (x2 - x1) + 2 * pad
    h = (y2 - y1) + 2 * pad
    px = max(int(w * px_per_mm), 100)
    py = max(int(h * px_per_mm), 100)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{px}" height="{py}" '
             f'viewBox="{x1 - pad:.4f} {y1 - pad:.4f} {w:.4f} {h:.4f}">',
             f'<rect x="{x1 - pad:.4f}" y="{y1 - pad:.4f}" width="{w:.4f}" '
             f'height="{h:.4f}" fill="{theme["bg"]}"/>']
    for item in scenes:
        kind = item[0]
        if kind == "poly":
            _, pts, fill, stroke = item
            d = "M " + " L ".join(f"{x:.4f} {y:.4f}" for x, y in pts) + " Z"
            parts.append(f'<path d="{d}" fill="{fill}" fill-rule="evenodd" '
                         f'stroke="none"/>')
        elif kind == "line":
            _, a, b, width, color = item
            r = width / 2.0
            parts.append(f'<line x1="{a[0]:.4f}" y1="{a[1]:.4f}" x2="{b[0]:.4f}" '
                         f'y2="{b[1]:.4f}" stroke="{color}" stroke-width="{width:.4f}" '
                         f'stroke-linecap="round"/>')
        elif kind == "circle":
            _, c, r, color = item
            parts.append(f'<circle cx="{c[0]:.4f}" cy="{c[1]:.4f}" r="{r:.4f}" '
                         f'fill="{color}"/>')
        elif kind == "text":
            _, text, tx, ty, size, color = item
            parts.append(f'<text x="{tx:.4f}" y="{ty:.4f}" font-size="{size:.3f}" '
                         f'font-family="monospace" fill="{color}" '
                         f'text-anchor="middle">{_xml(text)}</text>')
    parts.append("</svg>")
    svg = "\n".join(parts)
    if path:
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(svg)
    return svg


def _xml(text):
    return (str(text).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


# --------------------------------------------------------------------------- #
# PNG
# --------------------------------------------------------------------------- #

def render_png(board, path=None, *, view="top", dark=True, px_per_mm=14.0,
               supersample=2, **kwargs):
    from PIL import Image, ImageDraw, ImageFont

    scenes, theme, (x1, y1, x2, y2) = build_scene(board, view=view, dark=dark, **kwargs)
    pad = 1.5
    w_mm = (x2 - x1) + 2 * pad
    h_mm = (y2 - y1) + 2 * pad
    scale = px_per_mm * supersample
    w = max(int(w_mm * scale), 64)
    h = max(int(h_mm * scale), 64)

    def tx(x):
        return (x - (x1 - pad)) * scale

    def ty(y):
        return (y - (y1 - pad)) * scale

    img = Image.new("RGB", (w, h), _rgb(theme["bg"]))
    draw = ImageDraw.Draw(img)

    for item in scenes:
        kind = item[0]
        if kind == "poly":
            _, pts, fill, stroke = item
            draw.polygon([(tx(x), ty(y)) for x, y in pts], fill=_rgb(fill))
        elif kind == "line":
            _, a, b, width, color = item
            wpx = max(int(round(width * scale)), 1)
            draw.line([(tx(a[0]), ty(a[1])), (tx(b[0]), ty(b[1]))],
                      fill=_rgb(color), width=wpx)
            if wpx > 2:
                for cx, cy in (a, b):
                    r = width / 2.0
                    draw.ellipse([tx(cx - r), ty(cy - r), tx(cx + r), ty(cy + r)],
                                 fill=_rgb(color))
        elif kind == "circle":
            _, c, r, color = item
            draw.ellipse([tx(c[0] - r), ty(c[1] - r), tx(c[0] + r), ty(c[1] + r)],
                         fill=_rgb(color))
        elif kind == "text":
            _, text, px_, py_, size, color = item
            try:
                font = ImageFont.load_default(size=int(max(size * scale * 0.9, 8)))
            except TypeError:
                font = ImageFont.load_default()
            draw.text((tx(px_), ty(py_)), str(text), fill=_rgb(color), font=font,
                      anchor="mm")

    if supersample > 1:
        img = img.resize((w // supersample, h // supersample), Image.LANCZOS)
    if path:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        img.save(path)
    return img


def render_pair(board, stem, *, px_per_mm=14.0, dark=True):
    """Write top+bottom PNG/SVG next to each other; returns the written paths."""
    out = {}
    for view in ("top", "bottom"):
        png = f"{stem}_{view}.png"
        svg = f"{stem}_{view}.svg"
        render_png(board, png, view=view, px_per_mm=px_per_mm, dark=dark)
        render_svg(board, svg, view=view, dark=dark, px_per_mm=px_per_mm / 2.0)
        out[f"{view}_png"] = png
        out[f"{view}_svg"] = svg
    return out
