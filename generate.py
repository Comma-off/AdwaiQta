#!/usr/bin/env python3
"""
AdwaiQta — a libadwaita (GNOME 47+) look for Qt, as a Kvantum theme.

This script generates the Kvantum theme files from a single description:

    themes/AdwaiQta/AdwaiQta.svg / .kvconfig          (light)
    themes/AdwaiQta/AdwaiQtaDark.svg / .kvconfig      (dark)

Kvantum draws widgets from named SVG objects: an interior "NAME-STATE" plus up
to eight frame pieces "NAME-STATE-{top,bottom,left,right,topleft,...}".  Every
widget shape here is described once as a stack of layers (fills, rings,
shadows) on a rounded rectangle, then sliced into the nine pieces
geometrically, so corner radii, focus rings and translucent overlays come out
pixel-exact and consistent between the light and dark variants.

Run:  python3 generate.py
No third-party dependencies.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "themes", "AdwaiQta")

# --------------------------------------------------------------------------
# Palettes (libadwaita 1.6+ named colors, default blue accent)
# --------------------------------------------------------------------------

PALETTES = {
    "light": dict(
        name="AdwaiQta",
        dark=False,
        window_bg="#fafafb",
        view_bg="#ffffff",
        headerbar_bg="#ffffff",
        headerbar_backdrop="#fafafb",
        popover_bg="#ffffff",
        card_bg="#ffffff",
        card_alpha=1.0,
        fg="#323237",           # rgb(0 0 6 / 80%) on window_bg
        fg_disabled="#96969a",
        overlay="#000006",      # "currentColor" base for translucent fills
        accent_bg="#3584e4",
        accent_bg_hover="#4a90e7",
        accent_fg="#ffffff",
        accent="#0461be",       # accent_color (links, focus ring)
        destructive="#e01b24",
        shade="#000006",        # separators / borders base
        shade_alpha=0.12,
        border_alpha=0.15,
        popover_border=("#000006", 0.14),
        shadow_alpha=0.16,
        card_border=("#000006", 0.09),
        tooltip_bg=("#000006", 0.80),
        tooltip_border=None,
        tooltip_solid="#2e2e32",
        hover=0.07,             # flat hover
        menu_hover=0.08,
        row_hover=0.04,
        selection=0.25,         # accent_bg alpha for selected rows
        link_visited="#813d9c",
    ),
    "dark": dict(
        name="AdwaiQtaDark",
        dark=True,
        window_bg="#222226",
        view_bg="#1d1d20",
        headerbar_bg="#2e2e32",
        headerbar_backdrop="#222226",
        popover_bg="#36363a",
        card_bg="#ffffff",
        card_alpha=0.08,
        fg="#ffffff",
        fg_disabled="#909093",
        overlay="#ffffff",
        accent_bg="#3584e4",
        accent_bg_hover="#4a90e7",
        accent_fg="#ffffff",
        accent="#81d0ff",
        destructive="#c01c28",
        shade="#000006",
        shade_alpha=0.36,
        border_alpha=0.15,
        popover_border=("#000006", 0.55),
        shadow_alpha=0.30,
        card_border=("#000006", 0.36),
        tooltip_bg=("#000006", 0.80),
        tooltip_border=("#ffffff", 0.10),
        tooltip_solid="#1b1b1e",
        hover=0.07,
        menu_hover=0.10,
        row_hover=0.04,
        selection=0.30,
        link_visited="#dc8add",
    ),
}


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb2hex(c):
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(round(v)))) for v in c)


def mix(top, alpha, bottom):
    """Flatten `top` at `alpha` over solid `bottom`."""
    t, b = hex2rgb(top), hex2rgb(bottom)
    return rgb2hex([alpha * x + (1 - alpha) * y for x, y in zip(t, b)])


# --------------------------------------------------------------------------
# Geometry: rounded rectangles as convex polygons, clipped into 9 pieces
# --------------------------------------------------------------------------

ARC_STEPS = 10


def rrect_poly(x, y, w, h, r):
    """Convex polygon approximating a rounded rect (clockwise)."""
    if w <= 0 or h <= 0:
        return []
    r = max(0.0, min(r, w / 2.0, h / 2.0))
    if r == 0:
        return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    pts = []
    corners = [
        (x + w - r, y + r, -90),      # top-right   (angles -90 -> 0)
        (x + w - r, y + h - r, 0),    # bottom-right(0 -> 90)
        (x + r, y + h - r, 90),       # bottom-left (90 -> 180)
        (x + r, y + r, 180),          # top-left    (180 -> 270)
    ]
    for cx, cy, a0 in corners:
        for i in range(ARC_STEPS + 1):
            a = math.radians(a0 + 90.0 * i / ARC_STEPS)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def circle_poly(cx, cy, r, steps=64):
    return [(cx + r * math.cos(2 * math.pi * i / steps),
             cy + r * math.sin(2 * math.pi * i / steps)) for i in range(steps)]


def clip_poly(poly, x0, y0, x1, y1):
    """Sutherland–Hodgman clip of a convex polygon against an axis rect."""
    def clip(pts, inside, inter):
        out = []
        n = len(pts)
        for i in range(n):
            cur, prev = pts[i], pts[i - 1]
            ci, pi = inside(cur), inside(prev)
            if ci:
                if not pi:
                    out.append(inter(prev, cur))
                out.append(cur)
            elif pi:
                out.append(inter(prev, cur))
        return out

    def ix(xc):
        return lambda p, q: (xc, p[1] + (q[1] - p[1]) * (xc - p[0]) / (q[0] - p[0]))

    def iy(yc):
        return lambda p, q: (p[0] + (q[0] - p[0]) * (yc - p[1]) / (q[1] - p[1]), yc)

    pts = poly
    for inside, inter in (
        (lambda p: p[0] >= x0, ix(x0)),
        (lambda p: p[0] <= x1, ix(x1)),
        (lambda p: p[1] >= y0, iy(y0)),
        (lambda p: p[1] <= y1, iy(y1)),
    ):
        if not pts:
            return []
        pts = clip(pts, inside, inter)
    return pts


def poly_area(pts):
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i - 1]
        x2, y2 = pts[i]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2.0


def poly_d(pts):
    if len(pts) < 3 or poly_area(pts) < 1e-4:
        return ""
    return "M" + " L".join("%.2f,%.2f" % p for p in pts) + " Z"


# --------------------------------------------------------------------------
# Layers
# --------------------------------------------------------------------------
#
# A layer is a dict describing paint on a box (bx, by, bw, bh):
#   {"fill": color, "a": alpha, "inset": (t, r, b, l) | n, "r": radius}
#   {"ring": color, "a": alpha, "inset": ..., "r": radius, "w": width}
#   {"circle": color, "a": alpha, "cx", "cy", "rad"}        (absolute in box)
#   {"shadow": color, "a": total_alpha, "depth": d, "r": radius, "dy": offset}
#      — a soft shadow around the box inset by `depth`


def norm_inset(i):
    if isinstance(i, (int, float)):
        return (i, i, i, i)
    return i


def layer_polys(layer, bx, by, bw, bh):
    """Return list of (polygons_for_evenodd, color, alpha)."""
    out = []
    if "fill" in layer or "ring" in layer:
        t, r, b, l = norm_inset(layer.get("inset", 0))
        rad = layer.get("r", 0)
        outer = rrect_poly(bx + l, by + t, bw - l - r, bh - t - b, rad)
        if "fill" in layer:
            out.append(([outer], layer["fill"], layer.get("a", 1.0)))
        else:
            w = layer["w"]
            inner = rrect_poly(bx + l + w, by + t + w, bw - l - r - 2 * w,
                               bh - t - b - 2 * w, max(0, rad - w))
            out.append(([outer, inner], layer["ring"], layer.get("a", 1.0)))
    elif "circle" in layer:
        out.append(([circle_poly(bx + layer["cx"], by + layer["cy"], layer["rad"])],
                    layer["circle"], layer.get("a", 1.0)))
    elif "shadow" in layer:
        d = layer["depth"]
        rad = layer.get("r", 0)
        dy = layer.get("dy", 0)
        total = layer["a"]
        # stack of growing translucent rects -> smooth (quadratic) falloff;
        # where all layers overlap (at the box edge) alpha sums to ~total
        weights = [((d - i + 1) / d) ** 2 for i in range(1, d + 1)]
        base = total / sum(weights)
        for i in range(1, d + 1):
            g = i  # growth beyond the box
            a = base * weights[i - 1]
            x = bx + d - g
            y = by + d - g + dy
            w = bw - 2 * d + 2 * g
            h = bh - 2 * d + 2 * g
            out.append(([rrect_poly(x, y, w, h, rad + g)], layer["shadow"], min(a, 1)))
    return out


# --------------------------------------------------------------------------
# SVG document builder
# --------------------------------------------------------------------------

class Doc:
    def __init__(self):
        self.parts = []
        self.ids = set()
        self.x = 10
        self.y = 10
        self.row_h = 0
        self.width = 1200

    def alloc(self, w, h):
        if self.x + w > self.width - 10:
            self.x = 10
            self.y += self.row_h + 10
            self.row_h = 0
        pos = (self.x, self.y)
        self.x += w + 10
        self.row_h = max(self.row_h, h)
        return pos

    def _check(self, id_):
        if id_ in self.ids:
            raise SystemExit("duplicate id: " + id_)
        self.ids.add(id_)

    def group(self, id_, x, y, w, h, body=""):
        """Element = group with an invisible bounding rect + content."""
        self._check(id_)
        self.parts.append(
            '<g id="%s"><rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" '
            'fill="#000000" fill-opacity="0"/>%s</g>' % (id_, x, y, w, h, body))

    def svg(self):
        h = self.y + self.row_h + 10
        return ('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<svg xmlns="http://www.w3.org/2000/svg" version="1.1" '
                'width="%d" height="%d">\n%s\n</svg>\n'
                % (self.width, h, "\n".join(self.parts)))


def paint_clipped(polys_list, x0, y0, x1, y1):
    body = []
    for polys, color, alpha in polys_list:
        if alpha <= 0:
            continue
        ds = [poly_d(clip_poly(p, x0, y0, x1, y1)) for p in polys]
        if not ds[0]:
            continue
        d = " ".join(s for s in ds if s)
        rule = ' fill-rule="evenodd"' if len(polys) > 1 else ""
        op = "" if alpha >= 1 else ' fill-opacity="%.4f"' % alpha
        body.append('<path d="%s" fill="%s"%s%s/>' % (d, color, op, rule))
    return "".join(body)


POSITIONS = ("topleft", "top", "topright", "left", "right",
             "bottomleft", "bottom", "bottomright")


def framed(doc, base, layers, fw, mid=(8, 8), interior=True, frame=True):
    """
    Emit interior `base` and frame pieces `base-POS` for a shape made of
    `layers` on a box of size (l + midw + r) x (t + midh + b).
    fw = (t, r, b, l) frame widths or a scalar.
    """
    t, r, b, l = norm_inset(fw)
    mw, mh = mid
    W, H = l + mw + r, t + mh + b
    x, y = doc.alloc(W, H)
    polys = []
    for ly in layers:
        polys += layer_polys(ly, x, y, W, H)
    xs = (x, x + l, x + l + mw, x + W)
    ys = (y, y + t, y + t + mh, y + H)
    if interior:
        doc.group(base, xs[1], ys[1], mw, mh,
                  paint_clipped(polys, xs[1], ys[1], xs[2], ys[2]))
    if frame:
        cells = {
            "topleft": (0, 0), "top": (1, 0), "topright": (2, 0),
            "left": (0, 1), "right": (2, 1),
            "bottomleft": (0, 2), "bottom": (1, 2), "bottomright": (2, 2),
        }
        for pos in POSITIONS:
            cx, cy = cells[pos]
            x0, x1, y0, y1 = xs[cx], xs[cx + 1], ys[cy], ys[cy + 1]
            if x1 - x0 <= 0 or y1 - y0 <= 0:
                # zero-width frame side: still give Kvantum an object
                doc.group("%s-%s" % (base, pos), x0, y0, max(x1 - x0, 0.01),
                          max(y1 - y0, 0.01))
                continue
            doc.group("%s-%s" % (base, pos), x0, y0, x1 - x0, y1 - y0,
                      paint_clipped(polys, x0, y0, x1, y1))


def simple(doc, id_, w, h, layers=(), extra=""):
    """A single (unsliced) element of size w x h."""
    x, y = doc.alloc(w, h)
    polys = []
    for ly in layers:
        polys += layer_polys(ly, x, y, w, h)
    body = paint_clipped(polys, x, y, x + w, y + h)
    if extra:
        body += '<g transform="translate(%.3f,%.3f)">%s</g>' % (x, y, extra)
    doc.group(id_, x, y, w, h, body)


def invisible(doc, *ids, size=(4, 4)):
    for i in ids:
        x, y = doc.alloc(*size)
        doc.group(i, x, y, *size)


# --------------------------------------------------------------------------
# Symbolic glyphs (16x16 box, stroked like GNOME symbolic icons)
# --------------------------------------------------------------------------

def stroke(d, color, a=1.0, w=2.0, join="round"):
    op = "" if a >= 1 else ' stroke-opacity="%.3f"' % a
    return ('<path d="%s" fill="none" stroke="%s"%s stroke-width="%.2f" '
            'stroke-linecap="round" stroke-linejoin="%s"/>' % (d, color, op, w, join))


def fillpath(d, color, a=1.0):
    op = "" if a >= 1 else ' fill-opacity="%.3f"' % a
    return '<path d="%s" fill="%s"%s/>' % (d, color, op)


CHEVRON = {
    "down": "M4,6 L8,10 L12,6",
    "up": "M4,10 L8,6 L12,10",
    "right": "M6,4 L10,8 L6,12",
    "left": "M10,4 L6,8 L10,12",
}


def scaled(svg, s, size=16):
    """Scale a 16px glyph to a box of `size` (centered)."""
    k = size / 16.0
    return '<g transform="scale(%.4f)">%s</g>' % (k, svg) if k != 1 else svg


# --------------------------------------------------------------------------
# Theme description
# --------------------------------------------------------------------------

def build_svg(P):
    d = Doc()
    ov = P["overlay"]
    fg = P["fg"]
    acc = P["accent_bg"]
    ring_c = P["accent"]
    dis_a = 0.5  # disabled indicator alpha

    STATES4 = ("normal", "focused", "pressed", "toggled")

    # ---- Push buttons / combo boxes (raised, alpha(currentColor) fills) ----
    btn_fill = {"normal": 0.10, "focused": 0.15, "pressed": 0.30, "toggled": 0.30}
    for el in ("button", "combo"):
        for st in STATES4:
            framed(d, "%s-%s" % (el, st),
                   [{"fill": ov, "a": btn_fill[st], "r": 6}], 6)
        # keyboard focus ring (focusFrame=true) — inset 2px ring
        framed(d, "%s-focus" % el,
               [{"ring": ring_c, "a": 0.5, "r": 6, "w": 2}], 6, interior=False)
    invisible(d, "button-default-indicator")

    # ---- Tool buttons (flat in toolbars; raised elsewhere when not autoRaise) ----
    tb_fill = {"normal": 0.10, "focused": 0.08, "pressed": 0.18, "toggled": 0.12}
    for st in STATES4:
        framed(d, "tbutton-%s" % st, [{"fill": ov, "a": tb_fill[st], "r": 6}], 6)
    framed(d, "tbutton-focus", [{"ring": ring_c, "a": 0.5, "r": 6, "w": 2}], 6,
           interior=False)
    # flat toolbar buttons: transparent normal
    fb_fill = {"normal": 0.0, "focused": P["hover"], "pressed": 0.16, "toggled": 0.10}
    for st in STATES4:
        framed(d, "flatbutton-%s" % st, [{"fill": ov, "a": fb_fill[st], "r": 6}], 6)

    # ---- Line edits (entries) ----
    framed(d, "lineedit-normal", [{"fill": ov, "a": 0.10, "r": 6}], 6)
    framed(d, "lineedit-focused", [
        {"fill": ov, "a": 0.10, "r": 6},
        {"ring": ring_c, "a": 0.5, "r": 6, "w": 2},
    ], 6)

    # ---- Spin box (inline +/- like libadwaita's spinbutton) ----
    for st in STATES4:
        framed(d, "spin-%s" % st, [], 3)
    for st, a in (("normal", 1.0), ("focused", 1.0), ("pressed", 1.0),
                  ("toggled", 1.0), ("disabled", dis_a)):
        plus = stroke("M8,3.5 V12.5 M3.5,8 H12.5", fg, a)
        minus = stroke("M3.5,8 H12.5", fg, a)
        simple(d, "spin-plus-%s" % st, 16, 16, extra=plus)
        simple(d, "spin-minus-%s" % st, 16, 16, extra=minus)
        # Kvantum draws up/down for horizontal inline buttons; libadwaita's
        # spinbutton shows "−  +", so use those glyphs for every direction.
        for dr, glyph in (("up", plus), ("right", plus),
                          ("down", minus), ("left", minus)):
            simple(d, "spin-%s-%s" % (dr, st), 16, 16, extra=glyph)

    # ---- Arrows (pan-*-symbolic) ----
    for dr in ("up", "down", "left", "right"):
        for st in ("normal", "focused", "pressed", "toggled", "disabled"):
            a = dis_a if st == "disabled" else 1.0
            simple(d, "arrow-%s-%s" % (dr, st), 16, 16,
                   extra=stroke(CHEVRON[dr], fg, a))
    for st in ("normal", "focused", "pressed", "toggled", "disabled"):
        a = dis_a if st == "disabled" else 1.0
        simple(d, "carrow-%s" % st, 16, 16, extra=stroke(CHEVRON["down"], fg, a))
    # submenu arrows
    for dr in ("left", "right"):
        for st in ("normal", "focused", "disabled"):
            a = dis_a if st == "disabled" else 1.0
            simple(d, "menuitem-%s-%s" % (dr, st), 16, 16,
                   extra=stroke(CHEVRON[dr], fg, a))
    # tree expander: pan-end when collapsed, pan-down when expanded
    for st in ("normal", "focused", "pressed", "toggled", "disabled"):
        a = dis_a if st == "disabled" else 0.8
        simple(d, "tree-plus-%s" % st, 16, 16, extra=stroke(CHEVRON["right"], fg, a))
        simple(d, "tree-minus-%s" % st, 16, 16, extra=stroke(CHEVRON["down"], fg, a))

    # ---- Check boxes & radio buttons (20px, radius 6 / circle) ----
    S = 20
    check_mark = stroke("M5.5,10.5 L8.5,13.5 L14.5,6.5", P["accent_fg"], 1, 2.2)
    dash = stroke("M6,10 H14", P["accent_fg"], 1, 2.2)
    unc = {"normal": 0.15, "focused": 0.25, "pressed": 0.30}
    for st, a in unc.items():
        lay = [{"ring": ov, "a": a, "r": 6, "w": 2}]
        if st == "pressed":
            lay.insert(0, {"fill": ov, "a": 0.08, "r": 6})
        simple(d, "checkbox-%s" % st, S, S, lay)
        rlay = [{"ring": ov, "a": a, "r": 10, "w": 2}]
        if st == "pressed":
            rlay.insert(0, {"fill": ov, "a": 0.08, "r": 10})
        simple(d, "radio-%s" % st, S, S, rlay)
    for st, c in (("normal", acc), ("focused", P["accent_bg_hover"]), ("pressed", acc)):
        simple(d, "checkbox-checked-%s" % st, S, S, [{"fill": c, "r": 6}], check_mark)
        simple(d, "checkbox-tristate-%s" % st, S, S, [{"fill": c, "r": 6}], dash)
        simple(d, "radio-checked-%s" % st, S, S,
               [{"fill": c, "r": 10}, {"circle": P["accent_fg"], "cx": 10, "cy": 10, "rad": 4}])
    # in menus: bare check marks / bullets (like libadwaita popover menus)
    m_check = stroke("M5.5,10.5 L8.5,13.5 L14.5,6.5", fg, 1, 2)
    m_dash = stroke("M6,10 H14", fg, 1, 2)
    for st in ("normal", "focused", "pressed"):
        simple(d, "menu-checkbox-%s" % st, S, S)
        simple(d, "menu-checkbox-checked-%s" % st, S, S, extra=m_check)
        simple(d, "menu-checkbox-tristate-%s" % st, S, S, extra=m_dash)
        simple(d, "menu-radio-%s" % st, S, S)
        simple(d, "menu-radio-checked-%s" % st, S, S,
               [{"circle": fg, "cx": 10, "cy": 10, "rad": 3.5}])

    # ---- Scrollbars (overlay style, vertical orientation) ----
    sb = {"normal": 0.20, "focused": 0.40, "pressed": 0.60}
    for st, a in sb.items():
        # 14px wide: 3px margin, 8px pill
        framed(d, "scrollbarslider-%s" % st,
               [{"fill": fg, "a": a, "inset": (3, 3, 3, 3), "r": 4}],
               7, mid=(2, 8), interior=False)
        # thin (transient, not hovered): 4px pill hugging the outer edge
        framed(d, "tslider-%s" % st,
               [{"fill": fg, "a": a, "inset": (3, 3, 3, 7), "r": 2}],
               7, mid=(2, 8), interior=False)
    invisible(d, "grip-normal", "grip-focused", "grip-pressed")
    for st in ("normal",):
        framed(d, "scrollbargroove-%s" % st, [], 2)

    # ---- Slider (scale) ----
    for st, c, a in (("normal", ov, 0.15), ("toggled", acc, 1.0)):
        framed(d, "slider-%s" % st, [{"fill": c, "a": a, "r": 2}], 2, mid=(4, 8))
    simple(d, "slider-tick-normal", 5, 1, [{"fill": fg, "a": 0.4}])
    knob_border = 0.2 if not P["dark"] else 0.5
    for suffix in ("", "-tickless"):
        for st, bfa, fill in (("normal", knob_border, "#ffffff"),
                              ("focused", knob_border + 0.1, "#ffffff"),
                              ("pressed", knob_border + 0.1, "#f2f2f4"),
                              ("disabled", knob_border, "#ffffff")):
            simple(d, "slidercursor%s-%s" % (suffix, st), 20, 20, [
                {"circle": "#000006", "a": 0.10, "cx": 10, "cy": 11, "rad": 10},
                {"circle": "#000006", "a": bfa, "cx": 10, "cy": 10, "rad": 9},
                {"circle": fill, "cx": 10, "cy": 10, "rad": 8},
            ])

    # ---- Progress bar ----
    framed(d, "progress-normal", [{"fill": ov, "a": 0.15, "r": 3}], 3, mid=(8, 2))
    framed(d, "progress-pattern-normal", [{"fill": acc, "r": 3}], 3, mid=(8, 2))
    framed(d, "progress-pattern-focused", [{"fill": acc, "r": 3}], 3, mid=(8, 2))
    framed(d, "progress-pattern-disabled", [{"fill": ov, "a": 0.25, "r": 3}], 3, mid=(8, 2))

    # ---- Tabs (AdwTabBar-like pills) ----
    tab_fill = {"normal": 0.0, "focused": P["hover"], "pressed": 0.16, "toggled": 0.12}
    for st, a in tab_fill.items():
        framed(d, "tab-%s" % st, [{"fill": ov, "a": a, "inset": 2, "r": 6}], 8)
    framed(d, "tab-focus", [{"ring": ring_c, "a": 0.5, "inset": 2, "r": 6, "w": 2}], 8,
           interior=False)
    x_glyph = "M5,5 L11,11 M11,5 L5,11"
    for st, bg, a in (("normal", 0, 0.8), ("focused", 0.10, 1.0),
                      ("pressed", 0.20, 1.0), ("disabled", 0, 0.4)):
        lay = [{"circle": ov, "a": bg, "cx": 8, "cy": 8, "rad": 8}] if bg else []
        simple(d, "tab-close-%s" % st, 16, 16, lay, stroke(x_glyph, fg, a, 1.6))
    invisible(d, "tab-tear")
    framed(d, "tabframe-normal",
           [{"ring": P["shade"], "a": P["border_alpha"] if not P["dark"] else 0.5,
             "r": 6, "w": 1}], 6, interior=False)

    # ---- Popover menus ----
    depth, mr = 12, 10
    pb = P["popover_border"]
    menu_layers = [
        {"shadow": "#000006", "a": P["shadow_alpha"], "depth": depth, "r": mr, "dy": 2},
        {"fill": P["popover_bg"], "inset": depth, "r": mr},
        {"ring": pb[0], "a": pb[1], "inset": depth, "r": mr, "w": 1},
    ]
    # shadow pieces include the shadow + the frame (frame = 10)
    framed(d, "menu-shadow", menu_layers, depth + mr, mid=(10, 10), interior=False)
    framed(d, "menu-normal", [
        {"fill": P["popover_bg"]},
        {"ring": pb[0], "a": pb[1], "w": 1},
    ], mr, mid=(10, 10))
    for side, (w, h) in (("top", (10, depth)), ("bottom", (10, depth)),
                         ("left", (depth, 10)), ("right", (depth, 10))):
        x, y = d.alloc(w, h)
        d.group("menu-shadow-hint-" + side, x, y, w, h)

    mi = {"focused": P["menu_hover"], "pressed": 0.16, "toggled": P["menu_hover"]}
    framed(d, "menuitem-normal", [], (6, 12, 6, 12))
    for st, a in mi.items():
        framed(d, "menuitem-%s" % st,
               [{"fill": ov, "a": a, "inset": (0, 6, 0, 6), "r": 6}], (6, 12, 6, 12))
    simple(d, "menuitem-separator", 20, 9, [{"fill": P["shade"], "a": P["shade_alpha"],
                                            "inset": (4, 0, 4, 0)}])
    for st in ("normal", "focused"):
        simple(d, "menuitem-tearoff-%s" % st, 20, 8,
               [{"fill": fg, "a": 0.3, "inset": (3, 4, 4, 4)}])

    # ---- Menubar / toolbar (header bar) ----
    for suffix, bg in (("", P["headerbar_bg"]), ("-inactive", P["headerbar_backdrop"])):
        line = mix(P["shade"], P["shade_alpha"] * (0.6 if not P["dark"] else 1.0), bg)
        framed(d, "toolbar-normal" + suffix, [
            {"fill": bg},
            {"fill": line, "inset": (7, 0, 0, 0)},   # bottom 1px line
            {"fill": bg, "inset": (0, 0, 1, 0)},
        ], (1, 1, 1, 1), mid=(8, 6))
    simple(d, "toolbar-handle", 8, 16, extra="".join(
        '<circle cx="%d" cy="%d" r="1" fill="%s" fill-opacity="0.35"/>' % (cx, cy, fg)
        for cx in (2.5, 5.5) for cy in (3, 6, 9, 12)))
    simple(d, "toolbar-separator", 5, 16,
           [{"fill": P["shade"], "a": P["shade_alpha"] + 0.05, "inset": (2, 2, 2, 2)}])
    mbi = {"focused": 0.10, "pressed": 0.16, "toggled": 0.16}
    for st, a in mbi.items():
        framed(d, "menubaritem-%s" % st, [{"fill": ov, "a": a, "inset": 2, "r": 6}], 8)

    # ---- Tooltips ----
    tdepth, tr = 6, 8
    tbg = P["tooltip_bg"]
    tl = [
        {"shadow": "#000006", "a": 0.12, "depth": tdepth, "r": tr, "dy": 1},
        {"fill": tbg[0], "a": tbg[1], "inset": tdepth, "r": tr},
    ]
    if P["tooltip_border"]:
        tl.append({"ring": P["tooltip_border"][0], "a": P["tooltip_border"][1],
                   "inset": tdepth, "r": tr, "w": 1})
    framed(d, "tooltip-shadow", tl, tdepth + tr, mid=(10, 10), interior=False)
    framed(d, "tooltip-normal", [{"fill": tbg[0], "a": tbg[1]}], tr, mid=(10, 10))
    for side, (w, h) in (("top", (10, tdepth)), ("bottom", (10, tdepth)),
                         ("left", (tdepth, 10)), ("right", (tdepth, 10))):
        x, y = d.alloc(w, h)
        d.group("tooltip-shadow-hint-" + side, x, y, w, h)

    # ---- Item views (rows) ----
    iv = {"normal": (ov, 0.0), "focused": (ov, P["row_hover"]),
          "pressed": (acc, P["selection"]), "toggled": (acc, P["selection"])}
    for st, (c, a) in iv.items():
        framed(d, "itemview-%s" % st, [{"fill": c, "a": a, "r": 3}], 3)
    # partial frame expansion marker -> rounder corners (radius ~6)
    simple(d, "expand-itemview-normal", 4, 4, [{"fill": "#000000"}])

    # ---- Headers (column view titles) ----
    hl = P["shade_alpha"]
    for st, a in (("normal", 0.0), ("focused", P["row_hover"]),
                  ("pressed", 0.08), ("toggled", 0.0)):
        framed(d, "header-%s" % st, [
            {"fill": ov, "a": a},
            {"fill": P["shade"], "a": hl, "inset": (7, 0, 0, 0)},
        ], (0, 0, 1, 0), mid=(8, 7))
    simple(d, "header-separator", 1, 20,
           [{"fill": P["shade"], "a": hl, "inset": (4, 0, 4, 0)}])

    # ---- Splitter ----
    for st in ("normal", "focused", "pressed"):
        simple(d, "splitter-%s" % st, 1, 16, [{"fill": P["shade"], "a": hl}])
    invisible(d, "splitter-grip-normal", "splitter-grip-focused", "splitter-grip-pressed")

    # ---- Frames ----
    bc = P["shade"]
    ba = P["border_alpha"] if not P["dark"] else 0.5
    for st in ("normal", "focused"):
        framed(d, "common-%s" % st, [{"ring": bc, "a": ba, "w": 1}], 1, interior=False)

    # group box -> boxed-list "card"
    cb = P["card_border"]
    framed(d, "group-normal", [
        {"fill": P["card_bg"], "a": P["card_alpha"], "r": 12},
        {"ring": cb[0], "a": cb[1], "r": 12, "w": 1},
    ], 12)

    # generic keyboard-focus frame (2px, accent at 50%)
    framed(d, "focus", [{"ring": ring_c, "a": 0.5, "r": 2, "w": 2}], 2,
           mid=(6, 6), interior=False)

    # ---- MDI title bars & their buttons ----
    for st in ("normal", "focused"):
        framed(d, "titlebar-%s" % st, [{"fill": P["headerbar_bg"]}], 1)
    mdi = {
        "close": "M5.5,5.5 L10.5,10.5 M10.5,5.5 L5.5,10.5",
        "maximize": "M5,5 H11 V11 H5 Z",
        "restore": "M5,7 H9 V11 H5 Z M7,5 H11 V9",
        "minimize": "M5,10.5 H11",
        "shade": "M5,7 L8,10 L11,7",
    }
    for name, path in mdi.items():
        for st, bg, a in (("normal", 0.10, 1.0), ("focused", 0.15, 1.0),
                          ("pressed", 0.30, 1.0), ("disabled", 0.05, 0.5)):
            simple(d, "mdi-%s-%s" % (name, st), 16, 16,
                   [{"circle": ov, "a": bg, "cx": 8, "cy": 8, "rad": 8}],
                   stroke(path, fg, a, 1.4))
    simple(d, "mdi-menu-normal", 16, 16,
           extra=stroke("M4,5 H12 M4,8 H12 M4,11 H12", fg, 1, 1.4))

    # ---- Dock ----
    framed(d, "dock-normal", [], 1)
    for n in ("close", "restore"):
        simple(d, "dock-%s" % n, 16, 16, extra=stroke(mdi["close"] if n == "close"
                                                      else mdi["restore"], fg, 1, 1.4))

    # ---- Dial (circular slider) ----
    simple(d, "dial", 64, 64, [
        {"circle": ov, "a": 0.15, "cx": 32, "cy": 32, "rad": 32},
        {"circle": P["window_bg"], "cx": 32, "cy": 32, "rad": 28},
    ])
    simple(d, "dial-notches", 64, 64)
    simple(d, "dial-handle", 12, 12, [
        {"circle": acc, "cx": 6, "cy": 6, "rad": 6},
    ])
    simple(d, "dial-focus", 64, 64, [
        {"ring": ring_c, "a": 0.5, "r": 32, "w": 2},
    ])

    # ---- Misc indicators that must not fall back to the default theme ----
    invisible(d, "resize-grip-normal", "resize-grip-focused")
    invisible(d, "sizegrip-normal")
    # unused interiors / glows that exist in Kvantum's default theme: make
    # them explicit so nothing from the default theme can leak in
    invisible(d, "common-normal", "common-focused",
              "scrollbarslider-normal", "scrollbarslider-focused",
              "scrollbarslider-pressed", "tslider-normal", "tslider-focused",
              "tslider-pressed", "slider-topglow-normal", "slider-bottomglow-normal",
              "scrollbargroove-topglow-normal", "scrollbargroove-bottomglow-normal")
    for st in ("normal", "focused", "pressed", "toggled", "disabled"):
        a = dis_a if st == "disabled" else 1.0
        simple(d, "arrow-plus-%s" % st, 16, 16,
               extra=stroke("M8,3.5 V12.5 M3.5,8 H12.5", fg, a))
        simple(d, "arrow-minus-%s" % st, 16, 16, extra=stroke("M3.5,8 H12.5", fg, a))

    return d.svg()


# --------------------------------------------------------------------------
# kvconfig
# --------------------------------------------------------------------------

def build_kvconfig(P):
    fg = P["fg"]
    sel_solid = mix(P["accent_bg"], P["selection"], P["view_bg"])
    sel_inactive = mix(P["accent_bg"], P["selection"] * 0.6, P["view_bg"])
    alt_base = mix(P["overlay"], 0.03, P["view_bg"])
    mid = mix(P["shade"], 0.15 if not P["dark"] else 0.5, P["window_bg"])
    button = mix(P["overlay"], 0.10, P["window_bg"])
    light = mix("#ffffff", 0.6 if not P["dark"] else 0.12, button)
    darkc = mix(P["shade"], 0.30 if not P["dark"] else 0.6, P["window_bg"])
    midlight = mix(P["overlay"], 0.05, P["window_bg"])

    def textcols(normal=fg, focus=fg, press=fg, toggle=fg):
        return ("text.normal.color=%s\ntext.focus.color=%s\n"
                "text.press.color=%s\ntext.toggle.color=%s\n"
                % (normal, focus, press, toggle))

    tc = textcols()
    general = f"""[%General]
author=AdwaiQta contributors
comment={"A dark" if P["dark"] else "A light"} theme that ports the GNOME libadwaita look to Qt
x11drag=menubar_and_primary_toolbar
alt_mnemonic=true
respect_DE=true
dark_titlebar={"true" if P["dark"] else "false"}
left_tabs=true
center_doc_tabs=false
attach_active_tab=false
joined_inactive_tabs=false
mirror_doc_tabs=false
no_inactive_tab_expansion=true
bold_active_tab=false
group_toolbar_buttons=false
toolbar_item_spacing=2
toolbar_interior_spacing=3
toolbar_separator_thickness=5
center_toolbar_handle=true
slim_toolbars=false
toolbutton_style=0
spread_progressbar=true
progressbar_thickness=6
textless_progressbar=false
spread_header=true
menubar_mouse_tracking=true
merge_menubar_with_toolbar=true
composite=true
menu_shadow_depth=12
tooltip_shadow_depth=6
spread_menuitems=true
menu_separator_height=9
submenu_overlap=0
submenu_delay=250
scrollable_menu=true
shadowless_popup=false
translucent_windows=false
blurring=false
popup_blurring=false
menu_blur_radius=0
tooltip_blur_radius=0
animate_states=true
no_inactiveness=false
splitter_width=1
scroll_width=14
scroll_min_extent=40
scroll_arrows=false
scrollbar_in_view=true
transient_scrollbar=true
transient_groove=false
tree_branch_line=false
groupbox_top_label=true
slider_width=4
slider_handle_width=20
slider_handle_length=20
tickless_slider_handle_size=20
check_size=20
inline_spin_indicators=true
vertical_spin_indicators=false
spin_button_width=24
combo_as_lineedit=true
combo_menu=true
combo_focus_rect=false
hide_combo_checkboxes=true
square_combo_button=false
button_contents_shift=false
layout_spacing=6
layout_margin=9
small_icon_size=16
large_icon_size=32
button_icon_size=16
toolbar_icon_size=16
fill_rubberband=false
remove_extra_frames=false
click_behavior=0
dialog_button_layout=0
tooltip_delay=-1
drag_from_buttons=false
opaque=kaffeine,kmplayer,subtitlecomposer,kdenlive,vlc,smplayer,smplayer2,avidemux,avidemux2_qt4,avidemux3_qt4,avidemux3_qt5,kamoso,QtCreator,VirtualBox,VirtualBoxVM,trojita,dragon,digikam,lyx

[GeneralColors]
window.color={P["window_bg"]}
inactive.window.color={P["window_bg"]}
base.color={P["view_bg"]}
alt.base.color={alt_base}
button.color={button}
light.color={light}
mid.light.color={midlight}
dark.color={darkc}
mid.color={mid}
shadow.color=#000006
highlight.color={sel_solid}
inactive.highlight.color={sel_inactive}
tooltip.base.color={P["tooltip_solid"]}
text.color={fg}
window.text.color={fg}
button.text.color={fg}
disabled.text.color={P["fg_disabled"]}
tooltip.text.color=#ffffff
highlight.text.color={fg}
link.color={P["accent"]}
link.visited.color={P["link_visited"]}
progress.indicator.text.color={P["accent_fg"]}

[Hacks]
respect_darkness=true
transparent_ktitle_label=true
transparent_menutitle=true
transparent_dolphin_view=false
transparent_pcmanfm_sidepane=false
transparent_pcmanfm_view=false
blur_translucent=false
force_size_grip=false
kcapacitybar_as_progressbar=true
no_selection_tint=true
normal_default_pushbutton=true
iconless_pushbutton=false
iconless_menu=false
transparent_arrow_button=true
single_top_toolbar=true
style_vertical_toolbars=false
middle_click_scroll=false
kinetic_scrolling=false
disabled_icon_opacity=50
tint_on_mouseover=0
"""

    sections = f"""
[PanelButtonCommand]
frame=true
frame.element=button
frame.top=6
frame.bottom=6
frame.left=6
frame.right=6
interior=true
interior.element=button
focusFrame=true
indicator.element=arrow
indicator.size=16
{tc}text.shadow=false
text.bold=false
text.margin=true
text.margin.top=3
text.margin.bottom=3
text.margin.left=6
text.margin.right=6
text.iconspacing=6
frame.expansion=0

[PanelButtonTool]
inherits=PanelButtonCommand
frame.element=tbutton
interior.element=tbutton
focusFrame=true
text.margin.left=3
text.margin.right=3

[ToolbarButton]
frame.element=flatbutton
interior.element=flatbutton
indicator.element=arrow
{tc}
[Dock]
inherits=PanelButtonCommand
frame=false
interior=false
frame.element=dock
interior.element=dock
indicator.element=dock

[DockTitle]
inherits=PanelButtonCommand
frame=false
interior=false
text.bold=true
text.margin.top=3
text.margin.bottom=3
text.margin.left=6
text.margin.right=6

[IndicatorSpinBox]
inherits=PanelButtonCommand
frame=false
interior=false
frame.element=spin
interior.element=spin
indicator.element=spin
indicator.size=16
focusFrame=false

[RadioButton]
inherits=PanelButtonCommand
frame=false
interior.element=radio
focusFrame=false
text.margin.top=2
text.margin.bottom=2
text.margin.left=4
text.margin.right=4

[CheckBox]
inherits=PanelButtonCommand
frame=false
interior.element=checkbox
focusFrame=false
text.margin.top=2
text.margin.bottom=2
text.margin.left=4
text.margin.right=4

[Focus]
inherits=PanelButtonCommand
frame=true
interior=false
frame.element=focus
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2
frame.patternsize=0

[GenericFrame]
inherits=PanelButtonCommand
frame=true
interior=false
frame.element=common
interior.element=common
focusFrame=false
frame.top=1
frame.bottom=1
frame.left=1
frame.right=1

[LineEdit]
inherits=PanelButtonCommand
frame.element=lineedit
interior.element=lineedit
focusFrame=false
frame.top=6
frame.bottom=6
frame.left=6
frame.right=6
text.margin.top=2
text.margin.bottom=2
text.margin.left=4
text.margin.right=4

[ToolbarLineEdit]
frame.element=lineedit
interior.element=lineedit

[DropDownButton]
inherits=PanelButtonCommand
indicator.element=arrow-down
indicator.size=16

[IndicatorArrow]
indicator.element=arrow
indicator.size=16

[ToolboxTab]
inherits=PanelButtonCommand
{tc}
[Tab]
inherits=PanelButtonCommand
frame.element=tab
interior.element=tab
indicator.element=tab
indicator.size=16
focusFrame=true
frame.top=8
frame.bottom=8
frame.left=8
frame.right=8
text.margin.top=1
text.margin.bottom=1
text.margin.left=6
text.margin.right=6
{tc}frame.expansion=0

[TabFrame]
inherits=PanelButtonCommand
frame=true
interior=false
frame.element=tabframe
interior.element=tabframe
focusFrame=false
frame.top=6
frame.bottom=6
frame.left=6
frame.right=6

[TabBarFrame]
inherits=GenericFrame
frame=false
interior=false

[TreeExpander]
inherits=PanelButtonCommand
frame=false
interior=false
indicator.element=tree
indicator.size=16

[HeaderSection]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=header
interior.element=header
indicator.element=arrow
indicator.size=12
focusFrame=false
frame.top=0
frame.bottom=1
frame.left=0
frame.right=1
text.margin.top=4
text.margin.bottom=4
text.margin.left=6
text.margin.right=6
text.bold=true
{tc}
[SizeGrip]
indicator.element=resize-grip
indicator.size=13

[Toolbar]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=toolbar
interior.element=toolbar
indicator.element=toolbar
indicator.size=5
focusFrame=false
frame.top=1
frame.bottom=1
frame.left=1
frame.right=1
text.margin=0
{tc}
[MenuBar]
inherits=Toolbar
frame.element=toolbar
interior.element=toolbar

[MenuBarItem]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=menubaritem
interior.element=menubaritem
focusFrame=false
frame.top=8
frame.bottom=8
frame.left=8
frame.right=8
text.margin.top=0
text.margin.bottom=0
text.margin.left=2
text.margin.right=2
{tc}
[Scrollbar]
inherits=PanelButtonCommand
indicator.element=arrow
indicator.size=10

[ScrollbarSlider]
inherits=PanelButtonCommand
frame=true
interior=false
frame.element=scrollbarslider
interior.element=scrollbarslider
indicator.element=grip
indicator.size=12
focusFrame=false
frame.top=7
frame.bottom=7
frame.left=7
frame.right=7

[ScrollbarTransientSlider]
frame=true
interior=false
frame.element=tslider
interior.element=tslider
frame.top=7
frame.bottom=7
frame.left=7
frame.right=7

[ScrollbarGroove]
inherits=PanelButtonCommand
frame=false
interior=false
frame.element=scrollbargroove
interior.element=scrollbargroove

[Slider]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=slider
interior.element=slider
focusFrame=false
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2

[SliderCursor]
inherits=PanelButtonCommand
frame=false
interior=true
interior.element=slidercursor
focusFrame=false

[Progressbar]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=progress
interior.element=progress
focusFrame=false
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3
text.margin=0
text.bold=false
{tc}frame.expansion=0

[ProgressbarContents]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=progress-pattern
interior.element=progress-pattern
focusFrame=false
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3

# Vertical frame+text margin is kept tiny on purpose: Kvantum adds it twice
# to combo popup rows when an app disables menu-style combo popups (e.g.
# Prism Launcher). Row height comes from min_height instead.
[ItemView]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=itemview
interior.element=itemview
focusFrame=false
frame.top=1
frame.bottom=1
frame.left=3
frame.right=3
frame.expansion=12
text.margin.top=0
text.margin.bottom=0
text.margin.left=4
text.margin.right=4
min_height=2.1font
{tc}
[Splitter]
frame=false
interior=true
interior.element=splitter
indicator.element=splitter-grip
indicator.size=0

[Menu]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=menu
interior.element=menu
focusFrame=false
frame.top=10
frame.bottom=10
frame.left=10
frame.right=10
text.shadow=false
{tc}
[MenuItem]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=menuitem
interior.element=menuitem
indicator.element=menuitem
indicator.size=16
focusFrame=false
frame.top=6
frame.bottom=6
frame.left=12
frame.right=12
text.margin.top=1
text.margin.bottom=1
text.margin.left=4
text.margin.right=4
{tc}
[TitleBar]
inherits=PanelButtonCommand
frame=false
interior=true
interior.element=titlebar
indicator.element=mdi
indicator.size=16
text.bold=true
text.italic=false
text.margin.top=3
text.margin.bottom=3
text.margin.left=6
text.margin.right=6
{tc}
[ComboBox]
inherits=PanelButtonCommand
frame.element=combo
interior.element=combo
indicator.element=carrow
indicator.size=16
focusFrame=true

[GroupBox]
inherits=GenericFrame
frame=true
interior=true
frame.element=group
interior.element=group
focusFrame=false
frame.top=12
frame.bottom=12
frame.left=12
frame.right=12
text.margin=0
text.bold=true
text.shadow=false
{tc}
[ToolTip]
inherits=GenericFrame
frame=true
interior=true
frame.element=tooltip
interior.element=tooltip
frame.top=8
frame.bottom=8
frame.left=8
frame.right=8
text.margin=true
text.margin.top=2
text.margin.bottom=2
text.margin.left=4
text.margin.right=4
text.normal.color=#ffffff
text.focus.color=#ffffff

[StatusBar]
inherits=GenericFrame
frame=false
interior=false

[Window]
interior=false
frame=false

[Dialog]
interior=false
frame=false
"""
    return general + sections


# --------------------------------------------------------------------------

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for key in ("light", "dark"):
        P = PALETTES[key]
        svg = build_svg(P)
        cfg = build_kvconfig(P)
        with open(os.path.join(OUT_DIR, P["name"] + ".svg"), "w") as f:
            f.write(svg)
        with open(os.path.join(OUT_DIR, P["name"] + ".kvconfig"), "w") as f:
            f.write(cfg)
        print("wrote %s (.svg %d KiB, .kvconfig)" % (P["name"], len(svg) // 1024))


if __name__ == "__main__":
    sys.exit(main())
