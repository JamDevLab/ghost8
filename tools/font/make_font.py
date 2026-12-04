# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generate the SegLab segment fonts (Bold for the display, Light for always-on).

Every glyph is a set of segments on one shared grid, so a ghost glyph ("8" for digits,
"~" for letters) covers exactly the segments any other glyph can light. Metrics match
the layout in res/raw/watchface.xml: 1000 units per em, ascent 1000, descent 0, so a
glyph fills its text box from top to bottom.

Usage: .venv/bin/python tools/font/make_font.py   (writes res/font/seglab_*.ttf)
"""
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

FAMILY = "SegLab LCD"
DIGIT_ADVANCE = 820
LEFT, RIGHT, BOTTOM, TOP = 70, 750, 0, 1000
GAP = 16

# 7-segment digits: a top, b upper right, c lower right, d bottom, e lower left, f upper left, g middle.
DIGITS = {
    "0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc",
    "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg",
    "-": "g", " ": "", "!": "",  # "!" = all segments off, same width as a digit
}
# 14-segment letters: g1/g2 middle halves, tv/bv centre verticals, tl/tr/bl/br diagonals.
LETTERS = {
    "A": "a b c e f g1 g2", "B": "a b c d g2 tv bv", "C": "a d e f", "D": "a b c d tv bv",
    "E": "a d e f g1", "F": "a e f g1", "G": "a c d e f g2", "H": "b c e f g1 g2",
    "I": "a d tv bv", "J": "b c d e", "K": "e f g1 tr br", "L": "d e f",
    "M": "b c e f tl tr", "N": "b c e f tl br", "O": "a b c d e f", "P": "a b e f g1 g2",
    "Q": "a b c d e f br", "R": "a b e f g1 g2 br", "S": "a c d f g1 g2", "T": "a tv bv",
    "U": "b c d e f", "V": "e f bl tr", "W": "b c e f bl br", "X": "tl tr bl br",
    "Y": "tl tr bv", "Z": "a d tr bl",
}
GHOST_LETTER = "~"  # all 14 segments
ALL_14 = "a b c d e f g1 g2 tv bv tl tr bl br"


def hexagon_h(x0, x1, cy, h):
    """Horizontal segment with pointed ends, centre line at cy, half thickness h."""
    return [(x0, cy), (x0 + h, cy + h), (x1 - h, cy + h), (x1, cy), (x1 - h, cy - h), (x0 + h, cy - h)]


def hexagon_v(cx, y0, y1, h):
    return [(cx, y0), (cx - h, y0 + h), (cx - h, y1 - h), (cx, y1), (cx + h, y1 - h), (cx + h, y0 + h)]


def band(ax, ay, bx, by, w):
    """Diagonal stroke from box corner A to the opposite corner B, cut to the box."""
    sx, sy = (1 if bx > ax else -1), (1 if by > ay else -1)
    return [(ax + sx * w, ay), (ax, ay), (ax, ay + sy * w), (bx - sx * w, by), (bx, by), (bx, by - sy * w)]


def segments(t):
    """Polygons of every segment for stroke thickness t."""
    h = t / 2
    xl, xr, yb, yt = LEFT + h, RIGHT - h, BOTTOM + h, TOP - h
    ym, xc = (yt + yb) / 2, (xl + xr) / 2
    g = GAP
    # Inner quadrant boxes for the diagonals, clear of the surrounding segments.
    qx0, qx1 = xl + h + g / 2, xc - h - g / 2
    qx2, qx3 = xc + h + g / 2, xr - h - g / 2
    qy0, qy1 = ym + h + g / 2, yt - h - g / 2  # upper half
    qy2, qy3 = yb + h + g / 2, ym - h - g / 2  # lower half
    w = min(t * 0.9, 0.55 * (qx1 - qx0))  # thick strokes would not fit the small boxes
    return {
        "a": hexagon_h(xl + g, xr - g, yt, h),
        "d": hexagon_h(xl + g, xr - g, yb, h),
        "g": hexagon_h(xl + g, xr - g, ym, h),
        "g1": hexagon_h(xl + g, xc - g, ym, h),
        "g2": hexagon_h(xc + g, xr - g, ym, h),
        "b": hexagon_v(xr, ym + g, yt - g, h),
        "c": hexagon_v(xr, yb + g, ym - g, h),
        "e": hexagon_v(xl, yb + g, ym - g, h),
        "f": hexagon_v(xl, ym + g, yt - g, h),
        "tv": hexagon_v(xc, ym + g, yt - g, h),
        "bv": hexagon_v(xc, yb + g, ym - g, h),
        "tl": band(qx0, qy1, qx1, qy0, w),
        "tr": band(qx3, qy1, qx2, qy0, w),
        "bl": band(qx0, qy2, qx1, qy3, w),
        "br": band(qx3, qy2, qx2, qy3, w),
    }


def square(cx, cy, s):
    return [(cx - s, cy - s), (cx - s, cy + s), (cx + s, cy + s), (cx + s, cy - s)]


def glyph_shapes(t):
    """Map character -> (advance width, list of polygons)."""
    seg = segments(t)
    shapes = {}
    for ch, segs in DIGITS.items():
        shapes[ch] = (DIGIT_ADVANCE, [seg[s] for s in segs])
    for ch, segs in LETTERS.items():
        shapes[ch] = (DIGIT_ADVANCE, [seg[s] for s in segs.split()])
    shapes[GHOST_LETTER] = (DIGIT_ADVANCE, [seg[s] for s in ALL_14.split()])
    dot = max(t * 0.42, 34)
    shapes[":"] = (260, [square(130, 300, dot), square(130, 700, dot)])
    shapes["."] = (260, [square(130, dot, dot)])
    # Slash and percent: one slanted stroke across the full height, like a long diagonal segment.
    shapes["/"] = (420, [band(40, BOTTOM, 380, TOP, t * 1.1)])
    # "%" as "o/o": two hollow boxes (outer contour + reversed inner contour = hole) and a slash.
    ring, wall = 150, max(t * 0.55, 40)
    boxes = []
    for cx, cy in ((LEFT + ring, TOP - ring), (RIGHT - ring, BOTTOM + ring)):
        boxes += [square(cx, cy, ring), HOLE + square(cx, cy, ring - wall)]
    shapes["%"] = (DIGIT_ADVANCE, [band(LEFT + 230, BOTTOM, RIGHT - 230, TOP, t * 0.7)] + boxes)
    return shapes


HOLE = ["hole"]  # marker in front of a polygon: wind it the other way to cut a hole


def clockwise(poly):
    """TrueType outer contours run clockwise (negative signed area in y-up coordinates)."""
    hole = poly[:1] == HOLE
    poly = poly[1:] if hole else poly
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))
    return poly if (area < 0) != hole else poly[::-1]


def build(style, thickness, path):
    shapes = glyph_shapes(thickness)
    names = {ch: f"uni{ord(ch):04X}" for ch in shapes}
    order = [".notdef"] + list(names.values())
    cmap = {ord(ch): name for ch, name in names.items()}
    cmap.update({ord(ch.lower()): name for ch, name in names.items() if ch.isalpha()})

    glyphs, metrics = {}, {}
    notdef = TTGlyphPen(None)
    glyphs[".notdef"], metrics[".notdef"] = notdef.glyph(), (DIGIT_ADVANCE, 0)
    for ch, (advance, polys) in shapes.items():
        pen = TTGlyphPen(None)
        for poly in polys:
            pts = [(round(x), round(y)) for x, y in clockwise(poly)]
            pen.moveTo(pts[0])
            for p in pts[1:]:
                pen.lineTo(p)
            pen.closePath()
        glyphs[names[ch]] = pen.glyph()
        xs = [round(p[0]) for poly in polys for p in poly if p != "hole"]
        metrics[names[ch]] = (advance, min(xs) if xs else 0)

    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=1000, descent=0)
    fb.setupNameTable({"familyName": FAMILY, "styleName": style,
                       "copyright": "Copyright (C) 2026 JamDevLab",
                       "licenseDescription": "AGPL-3.0-or-later"})
    fb.setupOS2(sTypoAscender=1000, sTypoDescender=0, sTypoLineGap=0,
                usWinAscent=1000, usWinDescent=0, usWeightClass=700 if style == "Bold" else 300)
    fb.setupPost()
    fb.save(path)


STYLES = {"Bold": 130, "Light": 56}

if __name__ == "__main__":
    out = Path(__file__).resolve().parents[2] / "res" / "font"
    for style, thickness in STYLES.items():
        build(style, thickness, out / f"seglab_{style.lower()}.ttf")
        print(out / f"seglab_{style.lower()}.ttf")
