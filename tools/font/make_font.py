# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generate the Ghost8 LCD segment fonts.

- ghost8_bold.ttf   monospaced, for the big time and its ghost digits
- ghost8_prop.ttf   proportional, with icons, for everything else (centred as one unit)

Every glyph is a set of segments on one shared grid, so a ghost glyph ("8" for digits,
"~" for letters) covers exactly the segments any other glyph can light. Metrics match
the layout in res/raw/watchface.xml: 1000 units per em, ascent 1000, descent 0, so a
glyph fills its text box from top to bottom.

Usage: .venv/bin/python tools/font/make_font.py   (writes res/font/ghost8_*.ttf)
"""
import math
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

FAMILY = "Ghost8 LCD"
LEFT, RIGHT, BOTTOM, TOP = 85, 715, 0, 1000  # digit cell: 0.63 wide per 1.0 high
DIGIT_ADVANCE = 800
GAP = 22  # space between neighbouring segments
PROP_BEARING = 55  # side bearing of the proportional font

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

# Icons in the private use area, only in the proportional font.
BATTERY = [chr(0xE000 + n) for n in range(5)]  # battery with 0..4 bars
BATTERY_CHARGING = "\uE005"  # battery outline with a bolt instead of bars
HEART, STEPS, BOLT, BELL = "\uE010", "\uE011", "\uE012", "\uE013"

HOLE = ["hole"]  # marker in front of a polygon: wind it the other way to cut a hole


def segments(t):
    """Polygons of every segment for stroke thickness t. Corners are mitered at 45 degrees."""
    L, R, B, T, g, h = LEFT, RIGHT, BOTTOM, TOP, GAP, t / 2
    ym, xc = (B + T) / 2, (L + R) / 2

    def vertical(x_out, x_in, y_end, y_mid):
        """Outer vertical: mitered at the corner (y_end), pointed towards the middle (y_mid)."""
        s = 1 if y_end > y_mid else -1  # +1 = upper half
        return [(x_out, y_end - s * g), (x_in, y_end - s * (t + g)),
                (x_in, y_mid + s * (h + g)), ((x_out + x_in) / 2, y_mid + s * g), (x_out, y_mid + s * (h + g))]

    def mid(x0, x1):
        return [(x0, ym), (x0 + h, ym + h), (x1 - h, ym + h), (x1, ym), (x1 - h, ym - h), (x0 + h, ym - h)]

    def centre(y0, y1):
        return [(xc, y0), (xc + h, y0 + h), (xc + h, y1 - h), (xc, y1), (xc - h, y1 - h), (xc - h, y0 + h)]

    # Diagonals fill the four boxes between the outer, middle and centre segments.
    qx = (L + t + g, xc - h - g, xc + h + g, R - t - g)
    qy_up, qy_lo = (ym + h + g, T - t - g), (B + t + g, ym - h - g)
    w = min(t * 0.9, 0.55 * (qx[1] - qx[0]))
    return {
        "a": [(L + g, T), (R - g, T), (R - t - g, T - t), (L + t + g, T - t)],
        "d": [(L + g, B), (L + t + g, B + t), (R - t - g, B + t), (R - g, B)],
        "f": vertical(L, L + t, T, ym), "e": vertical(L, L + t, B, ym),
        "b": vertical(R, R - t, T, ym), "c": vertical(R, R - t, B, ym),
        "g": mid(L + h + g, R - h - g),
        "g1": mid(L + h + g, xc - g), "g2": mid(xc + g, R - h - g),
        "tv": centre(ym + g, T - t - g), "bv": centre(B + t + g, ym - g),
        "tl": band(qx[0], qy_up[1], qx[1], qy_up[0], w),
        "tr": band(qx[3], qy_up[1], qx[2], qy_up[0], w),
        "bl": band(qx[0], qy_lo[0], qx[1], qy_lo[1], w),
        "br": band(qx[3], qy_lo[0], qx[2], qy_lo[1], w),
    }


def band(ax, ay, bx, by, w):
    """Diagonal stroke from box corner A to the opposite corner B, cut to the box."""
    sx, sy = (1 if bx > ax else -1), (1 if by > ay else -1)
    return [(ax + sx * w, ay), (ax, ay), (ax, ay + sy * w), (bx - sx * w, by), (bx, by), (bx, by - sy * w)]


def square(cx, cy, s):
    return [(cx - s, cy - s), (cx - s, cy + s), (cx + s, cy + s), (cx + s, cy - s)]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]


def ellipse(cx, cy, rx, ry, n=28, tilt=0.0):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + x * math.cos(tilt) - y * math.sin(tilt), cy + x * math.sin(tilt) + y * math.cos(tilt)))
    return pts


def icons(t):
    """Battery (0..4 bars), heart and steps, drawn in the same segment style."""
    shapes = {}
    wall, y0, y1, x1 = t * 0.6, 180, 820, 1250  # battery body
    body, inner = rect(0, y0, x1, y1), HOLE + rect(wall, y0 + wall, x1 - wall, y1 - wall)
    nub = rect(x1, 380, x1 + wall * 1.3, 620)
    pad, step = wall + 2 * GAP, (x1 - 2 * wall - 2 * GAP) / 4
    for n in range(5):
        bars = [rect(pad + i * step, y0 + pad, pad + i * step + step - 2 * GAP, y1 - pad) for i in range(n)]
        shapes[BATTERY[n]] = [body, inner, nub] + bars
    # Heart: the classic parametric curve with softer lobes and a shallow notch.
    pts = []
    for i in range(80):
        a = 2 * math.pi * i / 80
        x = 16 * math.sin(a) ** 3
        y = 13 * math.cos(a) - 4 * math.cos(2 * a) - 1.5 * math.cos(3 * a) - 0.5 * math.cos(4 * a)
        pts.append((x, y))
    xs, ys = [x for x, _ in pts], [y for _, y in pts]
    k = 880 / (max(ys) - min(ys))  # 880 units high, from y 60
    shapes[HEART] = [[((x - min(xs)) * k, 60 + (y - min(ys)) * k) for x, y in pts]]
    # Steps: two shoe soles, each a tilted ellipse with a separate heel.
    shapes[STEPS] = [ellipse(250, 640, 150, 250, tilt=0.15), ellipse(250, 210, 120, 95),
                     ellipse(650, 520, 150, 250, tilt=-0.15), ellipse(650, 100, 120, 95)]
    # Bolt (charging): a zigzag from top right to bottom left.
    bolt = [(560, 940), (180, 430), (420, 430), (300, 60), (680, 570), (440, 570), (700, 940)]
    shapes[BOLT] = [bolt]
    # Charging battery: the bolt, scaled to the inside of the body, replaces the bars.
    k, m = (y1 - y0 - 2 * wall - 4 * GAP) / 880, wall + 2 * GAP  # fills the inside, GAP away from the wall
    shapes[BATTERY_CHARGING] = [body, inner, nub,
                                [(x1 / 2 + (x - 440) * k * 2, y0 + m + (y - 60) * k) for x, y in bolt]]
    # Bell (notifications): rim, dome, knob on top and a separate clapper.
    dome = [(400 + 240 * math.cos(math.pi * i / 16), 700 + 200 * math.sin(math.pi * i / 16)) for i in range(17)]
    shapes[BELL] = [[(0, 230), (800, 230), (800, 320), (700, 360), (640, 700)] + dome[1:-1] +
                    [(160, 700), (100, 360), (0, 320)],
                    rect(360, 880, 440, 950), ellipse(400, 130, 110, 70)]
    return shapes


def stroke(x0, y0, x1, y1, w):
    """Stroke of width w from tip (x0, y0) to tip (x1, y1), both ends pointed like the middle bar of 8."""
    n = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / n * w / 2, (y1 - y0) / n * w / 2
    nx, ny = -uy, ux
    return [(x0, y0), (x0 + ux + nx, y0 + uy + ny), (x1 - ux + nx, y1 - uy + ny),
            (x1, y1), (x1 - ux - nx, y1 - uy - ny), (x0 + ux - nx, y0 + uy - ny)]


def shear(poly, k, y0):
    """Lean a polygon to the right by k units of x per unit of y above y0."""
    return [(x + (y - y0) * k, y) for x, y in poly]


def drawn_letters(t):
    """Letters of the weekday names, drawn freely in segment style.

    The weekday has no ghost layer, so these letters need not stay on the 14-segment grid:
    diagonals run all the way from the frame to the centre, D gets chamfered corners, and
    the middle bar of E and F reaches further to the right than a 14-segment half bar.
    Other letters fall back to the 14-segment table.
    """
    seg = segments(t)
    L, R, B, T, g, h = LEFT, RIGHT, BOTTOM, TOP, GAP, t / 2
    xc, ym = (L + R) / 2, (B + T) / 2
    flip = lambda poly: [(x, T + B - y) for x, y in poly]  # mirror top <-> bottom
    stem = lambda y0, y1: rect(xc - h, y0, xc + h, y1)
    # D: top bar and upper right vertical shortened, joined by a chamfer.
    c = 2.2 * t
    top = [(L + g, T), (R - c, T), (R - c, T - t), (L + t + g, T - t)]
    chamfer = [(R - c + g, T), (R, T - c + g), (R - t, T - c + g), (R - c + g, T - t)]
    right = [(R, T - c), (R - t, T - c), (R - t, ym + h + g), (R - h, ym + g), (R, ym + h + g)]
    upper_d = [top, chamfer, right]
    down = lambda x0: stroke(x0, T - t - g, xc, ym + g, t)  # from a top corner to the centre
    up = lambda x0: stroke(x0, B + t + g, xc, ym - g, t)
    x0, x1 = L + h + g, R - 1.5 * t - g  # long middle bar of E and F
    long_mid = [(x0, ym), (x0 + h, ym + h), (x1 - h, ym + h), (x1, ym), (x1 - h, ym - h), (x0 + h, ym - h)]
    letters = {
        "M": [seg[k] for k in "fbec"] + [down(L + t + g), down(R - t - g)],
        "W": [seg[k] for k in "fbec"] + [up(L + t + g), up(R - t - g)],
        "R": [seg[k] for k in "abfeg"] + [stroke(xc, ym - g, R - h, B + g, t)],
        "F": [seg[k] for k in "afe"] + [long_mid],
        "E": [seg[k] for k in "afed"] + [long_mid],
        "D": [seg["f"], seg["e"]] + upper_d + [flip(poly) for poly in upper_d],
        "I": [seg["a"], seg["d"], stem(B + t + g, T - t - g)],
        "T": [seg["a"], stem(B, T - t - g)],
    }
    return {ch: (DIGIT_ADVANCE, polys) for ch, polys in letters.items()}


def glyph_shapes(t, with_icons=False):
    """Map character -> (advance width, list of polygons)."""
    seg = segments(t)
    lseg = seg  # letters use the digit stroke weight
    shapes = {}
    for ch, segs in DIGITS.items():
        shapes[ch] = (DIGIT_ADVANCE, [seg[s] for s in segs])
    for ch, segs in LETTERS.items():
        shapes[ch] = (DIGIT_ADVANCE, [lseg[s] for s in segs.split()])
    shapes[GHOST_LETTER] = (DIGIT_ADVANCE, [lseg[s] for s in ALL_14.split()])
    shapes.update(drawn_letters(t))
    dot = t / 2
    shapes[":"] = (300, [square(150, 270, dot), square(150, 730, dot)])
    shapes["."] = (300, [square(150, dot, dot)])
    # Slash: a "1" leaning to the right, so it keeps the segment ends of the digits.
    ym, lean = (BOTTOM + TOP) / 2, 0.36
    one = [[(x - (RIGHT - t) + 60, y) for x, y in poly] for poly in (seg["b"], seg["c"])]
    shapes["/"] = (round(60 + t + lean * (TOP - BOTTOM) + 60), [shear(poly, lean, BOTTOM) for poly in one])
    # "%": the leaning "1" between two square dots like the colon's.
    pd, px = t * 0.75, (LEFT + RIGHT) / 2 - t / 2 - lean * (ym - BOTTOM)
    shapes["%"] = (DIGIT_ADVANCE, [shear([(x - 60 + px, y) for x, y in poly], lean, BOTTOM) for poly in one] +
                   [square(LEFT + pd, TOP - pd, pd), square(RIGHT - pd, BOTTOM + pd, pd)])
    if with_icons:
        shapes.update({ch: (0, polys) for ch, polys in icons(t).items()})
    return shapes


def proportional(shapes):
    """Shift every glyph to a fixed side bearing and size its advance to the ink."""
    out = {}
    for ch, (adv, polys) in shapes.items():
        xs = [p[0] for poly in polys for p in poly if p != "hole"]
        if not xs:
            out[ch] = (300, polys)  # space and "!"
            continue
        dx = PROP_BEARING - min(xs)
        moved = [[p if p == "hole" else (p[0] + dx, p[1]) for p in poly] for poly in polys]
        out[ch] = (round(max(xs) - min(xs) + 2 * PROP_BEARING), moved)
    return out


def clockwise(poly):
    """TrueType outer contours run clockwise (negative signed area in y-up coordinates)."""
    hole = poly[:1] == HOLE
    poly = poly[1:] if hole else poly
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))
    return poly if (area < 0) != hole else poly[::-1]


def build(style, shapes, path):
    names = {ch: f"uni{ord(ch):04X}" for ch in shapes}
    order = [".notdef"] + list(names.values())
    cmap = {ord(ch): name for ch, name in names.items()}
    cmap.update({ord(ch.lower()): name for ch, name in names.items() if ch.isascii() and ch.isalpha()})

    glyphs, metrics = {}, {}
    glyphs[".notdef"], metrics[".notdef"] = TTGlyphPen(None).glyph(), (DIGIT_ADVANCE, 0)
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
                usWinAscent=1000, usWinDescent=0, usWeightClass=300 if style == "Light" else 700)
    fb.setupPost()
    fb.save(path)


BOLD = 145  # segment thickness


def fonts():
    """File name -> (style, glyph shapes)."""
    return {
        "ghost8_bold.ttf": ("Bold", glyph_shapes(BOLD)),
        "ghost8_prop.ttf": ("Proportional", proportional(glyph_shapes(BOLD, with_icons=True))),
    }


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[2] / "res" / "font"
    for name, (style, shapes) in fonts().items():
        build(style, shapes, out / name)
        print(out / name)
