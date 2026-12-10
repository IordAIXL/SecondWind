"""Second Wind can art.

One hand-drawn SVG can per brand, styled after each brand's real can
(colors, layout, flavor color schemes). Every flavor gets its own colors,
taken from data/brands.json -> brand["flavor_colors"].

To swap the art for a brand, edit (or replace) its ART_<id> function below,
or drop a finished SVG over docs/cans/<id>.svg after the build.

Used by tools/build.py. Entry point: can_svg(brand, flavor=None).
"""
import html
import math
import os
import re

# Lettering is drawn as vector outlines from the open-source (OFL) fonts in
# tools/fonts/, so every can looks the same on every device.
BLACK = "anton"          # tall condensed impact style
WIDE = "archivo"         # wide heavy grotesk
SANS = "inter"           # small print (weight picks Bold / ExtraBold / Black)
SERIF = "dmserif"
SCRIPT = "pacifico"
MONO = "inter"
RYSE_FONT = "saira"      # heavy condensed, used slanted
GHOST_FONT = "rubik"     # chunky rounded
REIGN_FONT = "russo"     # sharp squared
COND = "oswald"

FONT_FILES = {
    "anton": "Anton-Regular.ttf", "archivo": "ArchivoBlack-Regular.ttf",
    "inter700": "Inter-Bold.ttf", "inter800": "Inter-ExtraBold.ttf", "inter900": "Inter-Black.ttf",
    "dmserif": "DMSerifDisplay-Regular.ttf", "pacifico": "Pacifico-Regular.ttf",
    "saira": "SairaCondensed-Black.ttf", "rubik": "Rubik-Black.ttf", "russo": "RussoOne-Regular.ttf",
    "oswald": "Oswald-Bold.ttf",
}
FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
_FONTS = {}


def _font(key, weight):
    if key == "inter":
        key = "inter" + str(800 if weight == 800 else (900 if weight >= 900 else 700))
    if key not in _FONTS:
        from fontTools.ttLib import TTFont
        f = TTFont(os.path.join(FONT_DIR, FONT_FILES[key]))
        _FONTS[key] = (f, f.getGlyphSet(), f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm)
    return _FONTS[key]


def _outline(s, size, key, weight, spacing=0.0):
    """Return (path_d, width) for string s at font size `size`, baseline y=0, starting x=0."""
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    f, gs, cmap, hmtx, upem = _font(key, weight)
    sc = size / upem
    pen = SVGPathPen(gs, lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    x = 0.0
    for ch in s:
        gname = cmap.get(ord(ch)) or cmap.get(ord("?"))
        if gname is None:
            continue
        gs[gname].draw(TransformPen(pen, (sc, 0, 0, -sc, x, 0)))
        x += hmtx[gname][0] * sc + spacing
    if s:
        x -= spacing
    return pen.getCommands(), x

SHAPES = {
    # x, y (top of lid), w, h  inside a 120 x 220 viewBox
    "tall": (16, 6, 88, 204),      # 16 oz tall can (Monster, Bang, Ghost...)
    "sleek": (31, 22, 58, 188),    # 12 oz skinny can (Celsius, Alani Nu, Zoa...)
    "slim": (34, 42, 52, 166),     # 8.4 oz small slim can
    "slim12": (33, 16, 54, 194),   # 12 oz slim can (Red Bull 12 oz)
    "stubby": (22, 70, 76, 138),   # 11 oz cold brew can
}

BRAND_SHAPE = {
    "redbull": "slim12", "celsius": "sleek", "zoa": "sleek", "prime": "sleek",
    "alani": "sleek", "coffee": "stubby", "tea": "sleek",
}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "flavor"


def ink(bg, dark="#111111", light="#ffffff"):
    """Readable text color on top of a background color."""
    h = bg.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return dark if lum > 0.6 else light


def esc(s):
    return html.escape(str(s))


class G:
    """Geometry + colors for one can."""

    def __init__(self, brand, flavor, shape):
        x, y, w, h = SHAPES[shape]
        self.x, self.w = x, w
        self.r = x + w
        self.cx = x + w / 2
        self.lid = y
        self.t = y + 12            # top of printed body
        self.b = y + h - 12        # bottom of printed body
        self.h = self.b - self.t
        self.my = (self.t + self.b) / 2
        c = dict(brand["colors"])
        fc = brand.get("flavor_colors", {}).get(flavor)
        if isinstance(fc, str):
            c["accent"] = fc
        elif isinstance(fc, dict):
            c.update(fc)
        self.c = c
        self.id = brand["id"]
        self.name = brand["name"]
        self.flavor = flavor

    def y(self, f):
        """Fraction of the printed body height -> y coordinate."""
        return self.t + self.h * f


def text(x, y, s, size, fill, family=SANS, weight=700, anchor="middle", fit=None, extra=""):
    """Draw a line of lettering as a vector path.

    fit: squeeze the line to at most this width (or exactly this width when extra contains "force").
    extra may hold letter-spacing="N", font-style="italic", stroke attributes and opacity.
    """
    force = "force" in extra
    extra = extra.replace("force", "")
    m = re.search(r'letter-spacing="([\d.\-]+)"', extra)
    spacing = float(m.group(1)) if m else 0.0
    extra = re.sub(r'letter-spacing="[^"]*"', "", extra)
    italic = 'font-style="italic"' in extra or family == RYSE_FONT
    extra = extra.replace('font-style="italic"', "")
    d, wdt = _outline(str(s), size, family, weight, spacing)
    sx = 1.0
    if fit is not None and wdt > 0 and (wdt > fit or force):
        sx = fit / wdt
    tw = wdt * sx
    x0 = x - tw / 2 if anchor == "middle" else (x - tw if anchor == "end" else x)
    skew = " skewX(-12)" if italic else ""
    sw = ""
    if "stroke-width" in extra:
        # keep strokes even when the line is squeezed
        extra = extra.replace('stroke-width="', 'vector-effect="non-scaling-stroke" stroke-width="')
    return (f'<path transform="translate({x0:.2f} {y:.2f}){skew} scale({sx:.4f} 1)" d="{d}" '
            f'fill="{fill}" {extra.strip()}{sw}/>')


def flavor_lines(s, maxlen):
    words, lines, cur = s.split(), [], ""
    for wd in words:
        if cur and len(cur) + 1 + len(wd) > maxlen:
            lines.append(cur)
            cur = wd
        else:
            cur = (cur + " " + wd).strip()
    lines.append(cur)
    return lines[:3]


def flavor_text(g, y, size, fill, family=SANS, weight=700, maxlen=12, upper=True, width=None):
    s = g.flavor.upper() if upper else g.flavor
    lines = flavor_lines(s, maxlen)
    out = []
    width = width or g.w - 10
    for i, ln in enumerate(lines):
        out.append(text(g.cx, y + i * (size + 1.5), ln, size, fill, family, weight, fit=width))
    return "".join(out)


def star_pts(x, y, r, inner=0.45, n=5, rot=-90):
    p = []
    for i in range(n * 2):
        rr = r if i % 2 == 0 else r * inner
        a = math.radians(rot) + math.pi * i / n
        p.append(f"{x + rr * math.cos(a):.1f},{y + rr * math.sin(a):.1f}")
    return " ".join(p)


def vtext(x, y, s, size, fill, family=BLACK, weight=900, fit=None, rot=-90, extra=""):
    """Text running up the can."""
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot})">' + text(0, 0, s, size, fill, family, weight, fit=fit, extra=extra) + "</g>"


# ------------------------------------------------------------------ brands

def shade(hexc, f):
    """Darken (f < 1) or lighten (f > 1) a hex color."""
    h = hexc.lstrip("#")
    rgb = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    if f < 1:
        rgb = [int(v * f) for v in rgb]
    else:
        rgb = [int(v + (255 - v) * (f - 1)) for v in rgb]
    return "#" + "".join(f"{max(0, min(255, v)):02x}" for v in rgb)




def bull(x, y, d, col):
    # a charging bull silhouette: head down, horns forward, facing the center
    return (f'<g transform="translate({x} {y}) scale({d * 0.72:.2f} 0.72)">'
            f'<path d="M-14 1 C-15 -4 -10 -7 -4 -6 L3 -7.5 C7 -8.5 9 -6.5 10 -3.5 L13.5 -0.5 L15 3 L12 3.4 '
            f'L10 1.6 L8.2 2.6 L8.6 7.5 L6.4 7.5 L5.6 3.4 L-5.5 3.4 L-7.5 8 L-9.7 8 L-9.6 3 '
            f'C-11 3.4 -13 5 -15.5 7.5 C-14 4.5 -13.5 3 -14 1 Z" fill="{col}"/>'
            f'<path d="M10.5 -3 q3.5 -3.2 6.5 -1.6" stroke="{col}" stroke-width="1.2" fill="none" stroke-linecap="round"/>'
            f'</g>')


def ART_monster(g):
    c = g.c
    a = c["accent"]
    out = [f'<rect x="{g.x}" y="{g.t}" width="{g.w}" height="{g.h}" fill="{c["body"]}"/>']
    # three ragged claw marks: wide and torn at the top, sharp at the bottom
    import random
    rnd = random.Random(7)
    top, bot = g.y(0.05), g.y(0.64)
    for i, dx in enumerate((-21, 0, 21)):
        x0 = g.cx + dx
        n = 16
        right, left = [], []
        for k in range(n + 1):
            f = k / n
            yy = top + (bot - top) * f + (i - 1) * 2
            half = 7.5 * (1 - f) ** 0.7 + 0.4
            drift = math.sin(f * 7 + i) * 2.2 + (i - 1) * f * 3
            right.append((x0 + drift + half + rnd.uniform(-1.6, 1.6) * (k % 2), yy))
            left.append((x0 + drift - half - rnd.uniform(0, 2.2) * ((k + 1) % 2), yy))
        poly = " ".join(f"{px:.1f},{py:.1f}" for px, py in right + left[::-1])
        out.append(f'<polygon points="{poly}" fill="{a}"/>')
        # torn specks
        for _ in range(3):
            out.append(f'<circle cx="{x0 + rnd.uniform(-9, 9):.1f}" cy="{top + rnd.uniform(-2, 30):.1f}" '
                       f'r="{rnd.uniform(0.5, 1.3):.1f}" fill="{a}"/>')
    out.append(text(g.cx, g.y(0.72), "MONSTER", 13, c["text"], BLACK, 900, fit=g.w - 16,
                    extra='letter-spacing="1" force'))
    out.append(text(g.cx, g.y(0.78), "ENERGY", 6, a if ink(a) != ink(c["body"]) else c["text"], BLACK, 900, fit=34, extra='force'))
    out.append(flavor_text(g, g.y(0.88), 6.5, c["text"], SANS, 800, maxlen=14))
    return "".join(out)








def ART_prime(g):
    c = g.c
    gid = f"pr-{slug(g.flavor)}"
    out = [f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c["accent"]}"/>'
           f'<stop offset="1" stop-color="{c["accent2"]}"/></linearGradient>',
           f'<rect x="{g.x}" y="{g.t}" width="{g.w}" height="{g.h}" fill="url(#{gid})"/>']
    # faceted gem shape
    cx, cy = g.cx, g.y(0.47)
    out.append(f'<polygon points="{cx},{cy - 26} {cx + 22},{cy - 8} {cx + 14},{cy + 22} {cx - 14},{cy + 22} {cx - 22},{cy - 8}" '
               f'fill="#fff" opacity="0.92"/>'
               f'<polygon points="{cx},{cy - 26} {cx + 8},{cy - 6} {cx},{cy + 22} {cx - 8},{cy - 6}" fill="{c["accent"]}" opacity="0.35"/>'
               f'<polyline points="{cx - 22},{cy - 8} {cx - 8},{cy - 6} {cx + 8},{cy - 6} {cx + 22},{cy - 8}" '
               f'stroke="{c["accent2"]}" stroke-width="1" fill="none" opacity="0.6"/>')
    out.append(text(g.cx, g.y(0.17), "PRIME", 18, "#fff", WIDE, 900, fit=g.w - 12, extra="force"))
    out.append(f'<rect x="{g.cx - 16}" y="{g.y(0.205)}" width="32" height="9" rx="4.5" fill="#fff"/>')
    out.append(text(g.cx, g.y(0.205) + 6.8, "ENERGY", 5.5, c["accent2"], WIDE, 900))
    out.append(flavor_text(g, g.y(0.8), 6.5, ink(c["accent2"]), WIDE, 900, maxlen=12))
    out.append(text(g.cx, g.y(0.95), "ZERO SUGAR · 200MG", 3.8, "#fff", SANS, 700))
    return "".join(out)






def fruit_kind(flavor):
    f = flavor.lower()
    for k, words in (("melon", ("watermelon", "melon")), ("cherry", ("cherry",)),
                     ("orange", ("orange", "mango", "peach", "citrus", "tangerine", "mandarin", "dreamsicle", "punch", "tropical", "pineapple")),
                     ("lemon", ("lemon", "lime", "frost")),
                     ("berry", ("berry", "razz", "rasp", "grape", "blue")),
                     ("apple", ("apple", "pear", "kiwi"))):
        if any(w in f for w in words):
            return k
    return "bubbles"


def fruit(kind, x, y, s, col):
    """Simple flavor art: a fruit drawn from circles and wedges (no brand mascots)."""
    if kind in ("orange", "lemon"):
        seg = "".join(f'<line x1="{x}" y1="{y}" x2="{x + s * 0.8 * math.cos(i * math.pi / 4):.1f}" '
                      f'y2="{y + s * 0.8 * math.sin(i * math.pi / 4):.1f}" stroke="#fff" stroke-width="{s * 0.08:.2f}" opacity="0.9"/>'
                      for i in range(8))
        return (f'<circle cx="{x}" cy="{y}" r="{s}" fill="{shade(col, 0.85)}"/>'
                f'<circle cx="{x}" cy="{y}" r="{s * 0.86:.1f}" fill="#fff6d8"/>'
                f'<circle cx="{x}" cy="{y}" r="{s * 0.78:.1f}" fill="{shade(col, 1.15)}"/>{seg}'
                f'<circle cx="{x}" cy="{y}" r="{s * 0.12:.1f}" fill="#fff"/>')
    if kind == "cherry":
        return (f'<path d="M{x - s * 0.5:.1f} {y} Q{x - s * 0.2:.1f} {y - s * 1.3:.1f} {x + s * 0.4:.1f} {y - s * 1.6:.1f} '
                f'M{x + s * 0.5:.1f} {y + s * 0.15:.1f} Q{x + s * 0.5:.1f} {y - s * 0.9:.1f} {x + s * 0.4:.1f} {y - s * 1.6:.1f}" '
                f'stroke="#3f6212" stroke-width="{s * 0.12:.2f}" fill="none"/>'
                f'<circle cx="{x - s * 0.5:.1f}" cy="{y + s * 0.3:.1f}" r="{s * 0.55:.1f}" fill="#b0102b"/>'
                f'<circle cx="{x + s * 0.5:.1f}" cy="{y + s * 0.45:.1f}" r="{s * 0.55:.1f}" fill="#d0173a"/>'
                f'<circle cx="{x - s * 0.68:.1f}" cy="{y + s * 0.12:.1f}" r="{s * 0.14:.1f}" fill="#fff" opacity="0.7"/>'
                f'<circle cx="{x + s * 0.32:.1f}" cy="{y + s * 0.27:.1f}" r="{s * 0.14:.1f}" fill="#fff" opacity="0.7"/>')
    if kind == "melon":
        return (f'<path d="M{x - s} {y - s * 0.3:.1f} A{s} {s} 0 0 0 {x + s} {y - s * 0.3:.1f} Z" fill="#2f9e44"/>'
                f'<path d="M{x - s * 0.86:.1f} {y - s * 0.3:.1f} A{s * 0.86:.1f} {s * 0.86:.1f} 0 0 0 {x + s * 0.86:.1f} {y - s * 0.3:.1f} Z" fill="#f03e5e"/>'
                + "".join(f'<ellipse cx="{x + dx * s:.1f}" cy="{y + dy * s:.1f}" rx="{s * 0.06:.2f}" ry="{s * 0.11:.2f}" fill="#222"/>'
                          for dx, dy in ((-0.4, 0), (0, 0.2), (0.4, 0), (-0.15, -0.12), (0.2, -0.1))))
    if kind == "berry":
        return "".join(f'<circle cx="{x + dx * s:.1f}" cy="{y + dy * s:.1f}" r="{s * 0.36:.1f}" fill="{shade(col, 0.75)}"/>'
                       f'<circle cx="{x + dx * s - s * 0.1:.1f}" cy="{y + dy * s - s * 0.1:.1f}" r="{s * 0.1:.1f}" fill="#fff" opacity="0.6"/>'
                       for dx, dy in ((-0.4, 0.3), (0.3, 0.3), (-0.05, -0.05), (0.55, -0.15), (-0.55, -0.2), (0.05, 0.6)))
    if kind == "apple":
        return (f'<path d="M{x} {y - s * 0.6:.1f} C{x - s * 1.3:.1f} {y - s * 1.1:.1f},{x - s * 1.2:.1f} {y + s * 1.1:.1f},{x} {y + s * 0.9:.1f} '
                f'C{x + s * 1.2:.1f} {y + s * 1.1:.1f},{x + s * 1.3:.1f} {y - s * 1.1:.1f},{x} {y - s * 0.6:.1f} Z" fill="{shade(col, 0.9)}"/>'
                f'<path d="M{x} {y - s * 0.6:.1f} q{s * 0.5:.1f} {-s * 0.7:.1f} {s * 0.9:.1f} {-s * 0.5:.1f} q-{s * 0.5:.1f} {s * 0.4:.1f} -{s * 0.9:.1f} {s * 0.5:.1f}z" fill="#3f9b2f"/>')
    return "".join(f'<circle cx="{x + dx * s:.1f}" cy="{y + dy * s:.1f}" r="{r * s:.1f}" fill="#fff" opacity="0.45"/>'
                   for dx, dy, r in ((-0.5, 0.2, 0.4), (0.4, -0.3, 0.3), (0.3, 0.5, 0.22), (-0.1, -0.6, 0.18)))


def ART_redbull(g):
    c = g.c
    s, blue = c["band"], c["body"]
    hw = g.w / 2
    out = []
    # silver can with two blue panels: top-left and bottom-right
    out.append(f'<rect x="{g.x}" y="{g.t}" width="{g.w}" height="{g.h}" fill="{s}"/>')
    out.append(f'<polygon points="{g.x},{g.t - 4} {g.cx + 2},{g.t - 4} {g.cx - 4},{g.my} {g.x},{g.my}" fill="{blue}"/>')
    out.append(f'<polygon points="{g.cx + 4},{g.my} {g.r},{g.my} {g.r},{g.b} {g.cx - 2},{g.b}" fill="{blue}"/>')
    sy = g.my - 4
    out.append(f'<ellipse cx="{g.cx}" cy="{sy + 2}" rx="{hw - 1:.1f}" ry="30" fill="{s}"/>'
               f'<circle cx="{g.cx}" cy="{sy - 9}" r="10" fill="{c["accent2"]}"/>'
               + bull(g.cx - 10, sy - 5, 1, c["accent"]) + bull(g.cx + 10, sy - 5, -1, c["accent"]) +
               text(g.cx, sy + 13, g.name, 13.5, c["accent"], SANS, 900, fit=g.w - 6,
                    extra='letter-spacing="-0.5"') +
               text(g.cx, sy + 20, "ENERGY DRINK", 4.6, c["accent"], SANS, 900, fit=g.w - 14, extra='letter-spacing="0.6"'))
    out.append(text(g.x + 4, g.y(0.06), "With taurine.", 3, "#fff", SANS, 700, anchor="start"))
    out.append(text(g.x + 4, g.y(0.085), "Highly refreshing.", 3, "#fff", SANS, 700, anchor="start"))
    if g.flavor not in ("Original",):
        out.append(f'<rect x="{g.x}" y="{g.y(0.16)}" width="{g.w}" height="10" fill="{c["text"] if g.flavor in ("Sugarfree", "Zero") else c.get("accent", "#e11d2e")}" opacity="0.92"/>')
        lab = g.flavor.upper() + ("" if g.flavor in ("Sugarfree", "Zero") else " EDITION")
        out.append(text(g.cx, g.y(0.16) + 7.2, lab, 5.2, blue if g.flavor in ("Sugarfree", "Zero") else "#fff", SANS, 900, fit=g.w - 8))
    out.append(text(g.x + 4, g.y(0.78), "Vitalizes", 3.2, blue, SANS, 700, anchor="start"))
    out.append(text(g.x + 4, g.y(0.8), "body and mind.", 3.2, blue, SANS, 700, anchor="start"))
    return "".join(out)


def ART_ryse(g):
    c = g.c
    a = c["accent"]
    fg = ink(a, "#1f1a14", "#ffffff")
    cream = "#f6e7c6" if fg == "#ffffff" else "#3b2a12"
    gid = f"ry-{slug(g.flavor)}"
    g.bg = a
    out = [f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{shade(a, 1.08)}"/>'
           f'<stop offset="1" stop-color="{shade(a, 0.7)}"/></linearGradient>',
           f'<rect x="{g.x}" y="{g.t}" width="{g.w}" height="{g.h}" fill="url(#{gid})"/>']
    out.append(text(g.cx, g.y(0.065), "ENERGY DRINK", 3.6, "#e11d2e" if fg == "#ffffff" else fg, SANS, 900, extra='letter-spacing="1"'))
    lines = flavor_lines(g.flavor.upper(), 12)
    for i, ln in enumerate(lines):
        out.append(text(g.cx, g.y(0.125) + i * 10, ln, 10, cream, RYSE_FONT, 900, fit=g.w - 26,
                        extra=f'stroke="{shade(a, 0.5)}" stroke-width="1" paint-order="stroke"'))
    # 200mg badge
    bx, by = g.r - 13, g.y(0.2) + (len(lines) - 1) * 4
    out.append(f'<circle cx="{bx}" cy="{by:.1f}" r="5.5" fill="#fff"/>'
               + text(bx, by - 0.2, "200", 3.4, "#e11d2e", SANS, 900) + text(bx, by + 2.8, "MG", 2.4, "#e11d2e", SANS, 900))
    # logo mark: a white tile with a rising notch
    lx, ly, lw = g.cx, g.y(0.33), 34
    out.append(f'<rect x="{lx - lw / 2}" y="{ly}" width="{lw}" height="{lw * 0.95:.1f}" fill="{fg}"/>'
               f'<polygon points="{lx - 11},{ly + 6} {lx - 4},{ly + 6} {lx - 4},{ly + 16} {lx},{ly + 20} {lx + 4},{ly + 16} {lx + 4},{ly + 6} '
               f'{lx + 11},{ly + 6} {lx + 11},{ly + 22} {lx},{ly + 29} {lx - 11},{ly + 22}" fill="{shade(a, 0.75)}"/>')
    out.append(text(g.cx + 2, g.y(0.63), "RYSE", 19, fg, WIDE, 900, fit=g.w - 18, extra='letter-spacing="6" force'))
    out.append(text(g.cx, g.y(0.69), "FUEL ENERGY", 6.5, cream, WIDE, 900, extra='letter-spacing="1.2"'))
    cols = (("COGNITIVE", "SUPPORT"), ("SUSTAINED", "ENERGY"), ("IMPROVED", "FOCUS"))
    for i, (l1, l2) in enumerate(cols):
        x0 = g.x + 17 + i * 27
        out.append(text(x0, g.y(0.79), l1, 2.9, fg, SANS, 900, fit=24) + text(x0, g.y(0.815), l2, 2.9, fg, SANS, 900, fit=24))
        if i:
            out.append(f'<line x1="{x0 - 13.5}" y1="{g.y(0.77)}" x2="{x0 - 13.5}" y2="{g.y(0.825)}" stroke="{fg}" stroke-width="0.4"/>')
    out.append(text(g.cx, g.y(0.93), "ZERO SUGAR · 200MG CAFFEINE", 3.4, fg, SANS, 800, fit=g.w - 20))
    return "".join(out)


def ART_c4(g):
    c = g.c
    a = c["accent"]
    top = c.get("top", shade(a, 0.55))
    fg = ink(a)
    g.bg = a
    out = [f'<rect x="{g.x}" y="{g.t}" width="{g.w}" height="{g.h}" fill="{a}"/>',
           f'<path d="M{g.x} {g.t - 5} H{g.r} V{g.y(0.17)} C{g.r - 20} {g.y(0.23)},{g.cx} {g.y(0.14)},{g.cx - 12} {g.y(0.2)} '
           f'S{g.x + 8} {g.y(0.26)},{g.x} {g.y(0.22)} Z" fill="{top}"/>']
    lines = flavor_lines(g.flavor.upper(), 13)
    for i, ln in enumerate(lines):
        out.append(text(g.cx, g.y(0.06) + i * 7, ln, 6.5, "#fff", WIDE, 900, fit=g.w - 24,
                        extra='font-style="italic" stroke="#111" stroke-width="0.8" paint-order="stroke"'))
    zy = g.y(0.06) + len(lines) * 7 - 2
    out.append(f'<rect x="{g.cx - 13}" y="{zy:.1f}" width="26" height="6" rx="1" fill="#fff"/>'
               + text(g.cx, zy + 4.5, "ZERO SUGAR", 3.8, "#e11d2e", SANS, 900, fit=23))
    # the giant C4, black with a white edge
    out.append(text(g.cx - 6, g.y(0.64), "C4", 80, "#111", WIDE, 900, fit=g.w - 30,
                    extra='font-style="italic" stroke="#fff" stroke-width="1.6" paint-order="stroke" force'))
    out.append(vtext(g.r - 5, g.y(0.42), "PERFORMANCE ENERGY", 5.2, "#111", WIDE, 900, fit=g.h * 0.36,
                     extra='font-style="italic"'))
    out.append(f'<rect x="{g.cx - 22}" y="{g.y(0.72)}" width="44" height="8" rx="4" fill="#e11d2e" stroke="#fff" stroke-width="0.8"/>'
               + text(g.cx, g.y(0.72) + 5.8, "SPORT + FITNESS", 4.6, "#fff", SANS, 900, fit=38))
    out.append(text(g.cx, g.y(0.83), "PERFORMANCE", 8, "#111" if fg != "#ffffff" else "#fff", WIDE, 900, fit=g.w - 30,
                    extra='font-style="italic" force'))
    out.append(text(g.cx, g.y(0.87), "ENERGY DRINK", 3.8, "#111" if fg != "#ffffff" else "#fff", SANS, 900, extra='letter-spacing="1"'))
    return "".join(out)


def ghost_icon(x, y, r, fill="#fff", line="#111"):
    return (f'<path d="M{x - r} {y + r * 1.25:.1f} V{y} a{r} {r} 0 0 1 {2 * r} 0 V{y + r * 1.25:.1f} '
            f'q-{r / 4:.1f} -{r * 0.35:.1f} -{r / 2:.1f} 0 q-{r / 4:.1f} {r * 0.35:.1f} -{r / 2:.1f} 0 q-{r / 4:.1f} -{r * 0.35:.1f} -{r / 2:.1f} 0 '
            f'q-{r / 4:.1f} {r * 0.35:.1f} -{r / 2:.1f} 0 z" fill="{fill}" stroke="{line}" stroke-width="{r * 0.16:.2f}" stroke-linejoin="round"/>'
            f'<ellipse cx="{x - r * 0.36:.1f}" cy="{y + r * 0.1:.1f}" rx="{r * 0.18:.2f}" ry="{r * 0.28:.2f}" fill="{line}"/>'
            f'<ellipse cx="{x + r * 0.36:.1f}" cy="{y + r * 0.1:.1f}" rx="{r * 0.18:.2f}" ry="{r * 0.28:.2f}" fill="{line}"/>')


def ART_ghost(g):
    c = g.c
    a = c["accent"]
    gid = f"gh-{slug(g.flavor)}"
    dark = shade(a, 0.45)
    g.bg = a
    out = [f'<linearGradient id="{gid}" x1="0" y1="0" x2="0.4" y2="1"><stop offset="0" stop-color="{shade(a, 0.7)}"/>'
           f'<stop offset="0.5" stop-color="{a}"/><stop offset="1" stop-color="{shade(a, 1.25)}"/></linearGradient>',
           f'<rect x="{g.x}" y="{g.t}" width="{g.w}" height="{g.h}" fill="url(#{gid})"/>']
    for i in range(4):  # soft paint streaks
        y0 = g.y(0.25 + i * 0.17)
        out.append(f'<path d="M{g.x - 4} {y0 + 10} C{g.cx - 10} {y0 - 6},{g.cx + 10} {y0 + 16},{g.r + 4} {y0}" '
                   f'stroke="#fff" stroke-width="{5 - i}" fill="none" opacity="0.14"/>')
    out.append(text(g.cx, g.y(0.075), "ENERGY", 9, "#111", WIDE, 900, fit=34, extra='font-style="italic" force'))
    out.append(text(g.cx, g.y(0.105), "ZERO SUGAR", 3.2, "#111", SANS, 900, extra='letter-spacing="0.8"'))
    out.append(ghost_icon(g.r - 12, g.y(0.05), 5.5))
    out.append(f'<g transform="rotate(-82 {g.cx} {g.y(0.43)})">'
               + text(g.cx, g.y(0.43) + 11, "GHOST", 32, "#fff", GHOST_FONT, 900, fit=g.h * 0.5,
                      extra=f'stroke="#111" stroke-width="2.4" paint-order="stroke" force') + "</g>")
    out.append(fruit(fruit_kind(g.flavor), g.cx + 10, g.y(0.72), 8, a))
    nl = len(flavor_lines(g.flavor.upper(), 12))
    out.append(flavor_text(g, g.y(0.81), 7, "#fff", GHOST_FONT, 900, maxlen=12, width=g.w - 24).replace(
        'fill="#fff"', 'fill="#fff" stroke="#111" stroke-width="1.6" paint-order="stroke" vector-effect="non-scaling-stroke"'))
    out.append(f'<rect x="{g.x + 8}" y="{g.y(0.9)}" width="11" height="12" rx="1.5" fill="#fff" stroke="#111" stroke-width="0.7"/>'
               + text(g.x + 13.5, g.y(0.9) + 7, "0", 6, "#111", SANS, 900) + text(g.x + 13.5, g.y(0.9) + 10.5, "SUGAR", 2.4, "#111", SANS, 900))
    out.append(text(g.cx + 6, g.y(0.935), "NATURAL & ARTIFICIAL FLAVOR", 2.8, ink(shade(a, 1.25)), SANS, 800, fit=g.w - 36))
    return "".join(out)


def ART_alani(g):
    c = g.c
    a = c["accent"]
    gid = f"al-{slug(g.flavor)}"
    fg = "#ffffff" if ink(a) == "#ffffff" or True else "#111"
    deep = shade(a, 0.62)
    g.bg = "#ffffff"
    out = [f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{shade(a, 0.85)}"/>'
           f'<stop offset="1" stop-color="{deep}"/></linearGradient>',
           f'<rect x="{g.x}" y="{g.t}" width="{g.w}" height="{g.h}" fill="url(#{gid})"/>']
    # bubbles and the flavor's fruit, scattered like the real cans
    k = fruit_kind(g.flavor)
    for fx, fy, fs in ((g.x + 10, g.y(0.3), 4.5), (g.r - 10, g.y(0.52), 5), (g.x + 9, g.y(0.66), 4)):
        out.append(fruit(k, fx, fy, fs, a))
    for sx, sy, sr in ((g.r - 12, g.y(0.24), 3.5), (g.x + 12, g.y(0.47), 2.5), (g.r - 9, g.y(0.72), 2.5)):
        out.append(f'<polygon points="{star_pts(sx, sy, sr, 0.35, 4, 0)}" fill="#fff" opacity="0.85"/>')
    lines = flavor_lines(g.flavor.upper(), 10)
    for i, ln in enumerate(lines):
        out.append(text(g.cx, g.y(0.07) + i * 6.5, ln, 6, "#fff", SANS, 900, fit=g.w - 14))
    out.append(text(g.cx, g.y(0.07) + len(lines) * 6.5 - 1, "FLAVORED WITH OTHER NATURAL FLAVORS", 2.2, "#fff", SANS, 700, fit=g.w - 18))
    # script logo running up the can
    out.append(f'<g transform="translate({g.cx + 4} {g.y(0.47)}) rotate(-78)">'
               + text(0, 0, "Alani", 24, "#fff", SCRIPT, 700, fit=g.h * 0.36, extra="force") + "</g>")
    out.append(vtext(g.cx + 12, g.y(0.25), "NU", 7, "#fff", SANS, 900, extra='letter-spacing="1"', rot=0))
    out.append(text(g.cx, g.y(0.76), "ENERGY", 9, "#fff", WIDE, 900, fit=g.w - 20))
    out.append(f'<circle cx="{g.r - 10}" cy="{g.y(0.82)}" r="4.6" fill="#fff"/>'
               + text(g.r - 10, g.y(0.82) + 0.3, "200", 2.8, deep, SANS, 900) + text(g.r - 10, g.y(0.82) + 2.8, "MG", 2, deep, SANS, 900))
    out.append(f'<rect x="{g.x}" y="{g.y(0.88)}" width="{g.w}" height="{g.h}" fill="#fff"/>')
    out.append(text(g.cx, g.y(0.925), "ENERGY DRINK", 4.2, "#14b8a6", SANS, 900, extra='letter-spacing="1"'))
    return "".join(out)


def ART_celsius(g):
    c = g.c
    a = c["accent"]
    gid = f"ce-{slug(g.flavor)}"
    g.bg = "#ffffff"
    out = [f'<rect x="{g.x}" y="{g.t}" width="{g.w}" height="{g.h}" fill="#fbfbfa"/>',
           f'<linearGradient id="{gid}" x1="0" y1="1" x2="0.6" y2="0"><stop offset="0" stop-color="{shade(a, 0.35)}"/>'
           f'<stop offset="0.55" stop-color="{shade(a, 0.8)}"/><stop offset="1" stop-color="{a}"/></linearGradient>']
    words = g.flavor.upper().split()
    out.append(text(g.cx, g.y(0.04), words[-1], 3.2, a, SANS, 900, extra='letter-spacing="0.6"'))
    # the big "C" mark plus its little degree ring
    cx, cy, r = g.cx + 1, g.y(0.2), 13
    a0, a1 = math.radians(-40), math.radians(40)
    p0 = (cx + r * math.cos(a0), cy + r * math.sin(a0))
    p1 = (cx + r * math.cos(a1), cy + r * math.sin(a1))
    out.append(f'<path d="M{p0[0]:.1f} {p0[1]:.1f} A{r} {r} 0 1 0 {p1[0]:.1f} {p1[1]:.1f}" stroke="url(#{gid})" '
               f'stroke-width="9" fill="none"/>')
    out.append(f'<circle cx="{cx - 17}" cy="{cy - 12}" r="2.3" fill="none" stroke="#222" stroke-width="1.3"/>')
    out.append(text(g.cx, g.y(0.38), "CELSIUS.", 10.5, "#1a1a1a", WIDE, 900, fit=g.w - 10, extra="force"))
    out.append(text(g.cx + 12, g.y(0.42), "LIVE FIT", 3.6, a, SANS, 900, extra='letter-spacing="0.4"'))
    out.append(fruit(fruit_kind(g.flavor), g.cx - 4, g.y(0.52), 9, a))
    for i in range(4):
        out.append(f'<circle cx="{g.cx + 9 + i * 3}" cy="{g.y(0.47) - i * 3:.1f}" r="{1 - i * 0.15:.2f}" fill="none" stroke="#999" stroke-width="0.4"/>')
    if words[0] == "SPARKLING" and len(words) > 1:
        out.append(text(g.cx, g.y(0.64), "SPARKLING", 6.4, "#1a1a1a", SANS, 900, fit=g.w - 16))
        rest = " ".join(words[1:])
        out.append(text(g.cx, g.y(0.685), rest, 6.4, a, SANS, 900, fit=g.w - 14))
    else:
        for i, ln in enumerate(flavor_lines(g.flavor.upper(), 12)[:2]):
            out.append(text(g.cx, g.y(0.64) + i * 7, ln, 6.4, a if i else "#1a1a1a", SANS, 900, fit=g.w - 14))
    for i, s in enumerate(("+ ESSENTIAL ENERGY", "+ ZERO SUGAR", "+ 200MG CAFFEINE")):
        out.append(text(g.x + 9, g.y(0.75) + i * 4.6, s, 3.2, "#1a1a1a", SANS, 900, anchor="start"))
    out.append(f'<rect x="{g.x + 9}" y="{g.y(0.85)}" width="8" height="9" rx="1" fill="#1a1a1a"/>'
               + text(g.x + 13, g.y(0.85) + 5.5, "0", 4.5, "#fff", SANS, 900) + text(g.x + 13, g.y(0.85) + 8.2, "SUGAR", 1.8, "#fff", SANS, 900))
    return "".join(out)


def ART_bang(g):
    c = g.c
    a = c["accent"]
    a2 = c["accent2"]
    gid = f"bg-{slug(g.flavor)}"
    g.bg = "#ffffff"
    out = [f'<linearGradient id="{gid}" x1="0" x2="1"><stop offset="0" stop-color="#c9ced6"/>'
           f'<stop offset="0.45" stop-color="#ffffff"/><stop offset="1" stop-color="#b8bec7"/></linearGradient>',
           f'<rect x="{g.x}" y="{g.t}" width="{g.w}" height="{g.h}" fill="url(#{gid})"/>',
           # slanted top band
           f'<polygon points="{g.x},{g.t - 4} {g.r},{g.t - 4} {g.r},{g.y(0.05)} {g.x},{g.y(0.12)}" fill="{a}"/>',
           f'<g transform="rotate(-4.6 {g.cx} {g.y(0.06)})">' + text(g.cx, g.y(0.07), "FUEL YOUR DESTINY", 5.4, "#fff", WIDE, 900,
                                                                     fit=g.w - 16, extra='font-style="italic"') + "</g>"]
    # the "b" mark: stem plus a ring with a crosshair center
    rx, ry, rr = g.cx + 4, g.y(0.38), 19
    out.append(f'<rect x="{g.cx - 22}" y="{g.y(0.15)}" width="9" height="{ry - g.y(0.15) + 8:.1f}" rx="4.5" fill="{a}" stroke="{shade(a, 0.5)}" stroke-width="1"/>')
    out.append(f'<circle cx="{rx}" cy="{ry}" r="{rr}" fill="#fff" stroke="{a}" stroke-width="8"/>'
               f'<circle cx="{rx}" cy="{ry}" r="{rr + 4}" fill="none" stroke="{shade(a, 0.5)}" stroke-width="1"/>'
               f'<circle cx="{rx}" cy="{ry}" r="10" fill="{a2}"/>'
               f'<circle cx="{rx}" cy="{ry}" r="10" fill="none" stroke="{shade(a, 0.5)}" stroke-width="1.6"/>'
               f'<line x1="{rx - 14}" y1="{ry}" x2="{rx + 14}" y2="{ry}" stroke="{shade(a, 0.5)}" stroke-width="1.4"/>'
               f'<line x1="{rx}" y1="{ry - 14}" x2="{rx}" y2="{ry + 14}" stroke="{shade(a, 0.5)}" stroke-width="1.4"/>')
    out.append(text(g.cx, g.y(0.66), "bang", 26, a, GHOST_FONT, 900, fit=g.w - 20,
                    extra=f'stroke="{shade(a, 0.45)}" stroke-width="1.4" paint-order="stroke" force'))
    out.append(text(g.cx, g.y(0.715), "ENERGY", 7, a, WIDE, 900, extra='letter-spacing="0.5"'))
    for i, ln in enumerate(flavor_lines(g.flavor.upper(), 13)[:2]):
        out.append(text(g.cx, g.y(0.78) + i * 7, ln, 6.5, shade(a, 0.75), WIDE, 900, fit=g.w - 30))
    out.append(text(g.cx, g.y(0.9), "NATURAL & ARTIFICIAL FLAVORS", 2.6, "#555", SANS, 800))
    out.append(f'<circle cx="{g.r - 12}" cy="{g.y(0.82)}" r="5" fill="{a}"/>' + text(g.r - 12, g.y(0.82) + 2.4, "0", 7, "#fff", SANS, 900))
    return "".join(out)


def ART_reign(g):
    c = g.c
    a = c["accent"]
    gid = f"re-{slug(g.flavor)}"
    g.bg = "#111111"
    out = [f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{shade(a, 1.35)}"/>'
           f'<stop offset="1" stop-color="{shade(a, 0.8)}"/></linearGradient>',
           f'<rect x="{g.x}" y="{g.t}" width="{g.w}" height="{g.h}" fill="#0f0f10"/>',
           text(g.cx, g.y(0.06), "BCAA AMINOS", 6.5, a, COND, 700, extra='letter-spacing="0.8"')]
    # crown
    cy = g.y(0.25)
    out.append(f'<path d="M{g.cx - 26} {cy + 8} L{g.cx - 28} {cy - 14} L{g.cx - 14} {cy - 4} L{g.cx} {cy - 20} '
               f'L{g.cx + 14} {cy - 4} L{g.cx + 28} {cy - 14} L{g.cx + 26} {cy + 8} Z" fill="url(#{gid})"/>'
               f'<path d="M{g.cx - 8} {cy + 2} L{g.cx} {cy - 8} L{g.cx + 8} {cy + 2} Z" fill="#0f0f10" opacity="0.35"/>')
    # emblem: three heavy blocks under the crown
    t, bm = cy + 11, g.y(0.52)
    out.append(f'<polygon points="{g.cx - 26},{t} {g.cx + 26},{t} {g.cx + 26},{t + 8} {g.cx - 26},{t + 8}" fill="{shade(a, 1.15)}"/>'
               f'<polygon points="{g.cx - 22},{t + 11} {g.cx - 9},{t + 11} {g.cx - 9},{bm - 6} {g.cx - 15},{bm} {g.cx - 22},{bm - 6}" fill="{a}"/>'
               f'<polygon points="{g.cx - 5},{t + 11} {g.cx + 5},{t + 11} {g.cx + 5},{bm - 10} {g.cx},{bm - 4} {g.cx - 5},{bm - 10}" fill="{shade(a, 0.8)}"/>'
               f'<polygon points="{g.cx + 9},{t + 11} {g.cx + 22},{t + 11} {g.cx + 22},{bm - 6} {g.cx + 15},{bm} {g.cx + 9},{bm - 6}" fill="{a}"/>')
    out.append(text(g.cx, g.y(0.68), "REIGN", 21, a, REIGN_FONT, 400, fit=g.w - 18, extra="force"))
    out.append(text(g.cx, g.y(0.73), "TOTAL BODY FUEL", 6.4, "#fff", COND, 700, extra='letter-spacing="1.2"'))
    out.append(f'<circle cx="{g.r - 11}" cy="{g.y(0.83)}" r="4.4" fill="none" stroke="#fff" stroke-width="0.6"/>'
               + text(g.r - 11, g.y(0.83) + 0.6, "0", 4, "#fff", SANS, 900) + text(g.r - 11, g.y(0.83) + 3, "SUGAR", 1.6, "#fff", SANS, 800))
    out.append(flavor_text(g, g.y(0.88), 5.6, a, COND, 700, maxlen=18, width=g.w - 30))
    return "".join(out)


def ART_rockstar(g):
    c = g.c
    a = c["accent"]
    gid = f"rs-{slug(g.flavor)}"
    g.bg = "#111111"
    out = [f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{shade(a, 1.3)}"/>'
           f'<stop offset="0.5" stop-color="{a}"/><stop offset="1" stop-color="{shade(a, 0.7)}"/></linearGradient>',
           f'<rect x="{g.x}" y="{g.t}" width="{g.w}" height="{g.h}" fill="#0b0b0b"/>',
           f'<rect x="{g.x}" y="{g.t - 4}" width="{g.w}" height="{g.y(0.08) - g.t + 4:.1f}" fill="url(#{gid})"/>',
           text(g.cx, g.y(0.06), g.flavor.upper(), 4.6, "#111", SANS, 900, fit=g.w - 20, extra='letter-spacing="0.6"')]
    # the name wraps around the can: STAR on the left edge, ROCK on the right
    out.append(text(g.x + 24, g.y(0.15), "STAR", 15, a, WIDE, 900, anchor="end", extra='font-style="italic"'))
    out.append(text(g.x + 24, g.y(0.185), "GY DRINK", 5, "#fff", WIDE, 900, anchor="end", extra='font-style="italic"'))
    out.append(text(g.r - 24, g.y(0.15), "ROCK", 15, a, WIDE, 900, anchor="start", extra='font-style="italic"'))
    out.append(text(g.r - 24, g.y(0.185), "ENER", 5, "#fff", WIDE, 900, anchor="start", extra='font-style="italic"'))
    sy = g.y(0.45)
    out.append(f'<polygon points="{star_pts(g.cx, sy, 40, 0.42)}" fill="url(#{gid})" stroke="#111" stroke-width="1.2"/>')
    out.append(f'<polygon points="{star_pts(g.cx, sy, 33, 0.42)}" fill="none" stroke="#111" stroke-width="1.6"/>')
    out.append(f'<g transform="translate({g.cx - 0.5} 0) scale(-1 1)">' + text(0, sy + 7, "R", 20, "#111", BLACK, 900, anchor="start") + "</g>")
    out.append(text(g.cx + 0.5, sy + 7, "R", 20, "#111", BLACK, 900, anchor="start"))
    out.append(text(g.cx, g.y(0.74), "SUSTAINS", 8, a, WIDE, 900, extra='font-style="italic"'))
    out.append(text(g.cx, g.y(0.775), "MIND-BODY ENERGY", 4, "#fff", SANS, 900, extra='font-style="italic"'))
    out.append(f'<rect x="{g.x}" y="{g.y(0.82)}" width="{g.w}" height="{g.h}" fill="url(#{gid})"/>')
    for i in range(3):
        bx = g.cx - 22 + i * 22
        out.append(f'<circle cx="{bx}" cy="{g.y(0.875)}" r="5.2" fill="none" stroke="#111" stroke-width="0.7"/>'
                   f'<path d="M{bx - 1.5} {g.y(0.875) - 3} l3 0 -2 2.4 2.5 0 -4 4 1 -3 -2 0 z" fill="#111"/>')
    return "".join(out)


def ART_zoa(g):
    c = g.c
    a = c["accent"]
    gid = f"zo-{slug(g.flavor)}"
    top = c.get("top", shade(a, 1.3))
    g.bg = "#ffffff"
    out = [f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0.04" stop-color="{top}"/>'
           f'<stop offset="0.45" stop-color="{a}"/><stop offset="0.85" stop-color="{c.get("bottom", shade(a, 0.75))}"/></linearGradient>',
           f'<rect x="{g.x}" y="{g.t}" width="{g.w}" height="{g.h}" fill="url(#{gid})"/>',
           f'<rect x="{g.x}" y="{g.t - 4}" width="{g.w}" height="{g.y(0.06) - g.t + 4:.1f}" fill="#fff"/>',
           text(g.cx, g.y(0.048), "ZOA ENERGY", 3.4, shade(a, 0.6), SANS, 900, extra='letter-spacing="0.6"')]
    for i, ln in enumerate(flavor_lines(g.flavor.upper(), 12)[:2]):
        out.append(text(g.x + 8, g.y(0.09) + i * 5.5, ln, 5, "#fff", WIDE, 900, anchor="start", fit=g.w - 20))
    out.append(text(g.x + 8, g.y(0.15), "FLAVOR WITH OTHER", 2.4, "#fff", SANS, 800, anchor="start"))
    out.append(text(g.x + 8, g.y(0.17), "NATURAL FLAVORS", 2.4, "#fff", SANS, 800, anchor="start"))
    # huge ZOA running down the can, with a round emblem in the O
    out.append(vtext(g.cx - 14, g.y(0.52), "ZOA", 44, "#fff", WIDE, 900, fit=g.h * 0.62, rot=90, extra="force"))
    ex, ey = g.cx - 2, g.y(0.52)
    out.append(f'<circle cx="{ex}" cy="{ey}" r="12" fill="#fff"/>'
               f'<circle cx="{ex}" cy="{ey}" r="9.5" fill="none" stroke="{shade(a, 0.7)}" stroke-width="0.8"/>'
               f'<path d="M{ex - 7} {ey} q3.5 -5 7 0 t7 0 M{ex - 7} {ey + 3.5} q3.5 -5 7 0 t7 0 M{ex - 7} {ey - 3.5} q3.5 -5 7 0 t7 0" '
               f'stroke="{shade(a, 0.7)}" stroke-width="1" fill="none"/>')
    out.append(f'<rect x="{g.x}" y="{g.y(0.84)}" width="{g.w}" height="{g.h}" fill="#fff"/>')
    out.append(text(g.cx, g.y(0.885), "ZERO SUGAR", 6, shade(a, 0.65), WIDE, 900, fit=g.w - 14))
    out.append(text(g.cx, g.y(0.915), "ENERGY DRINK", 3.4, "#222", SANS, 900, extra='letter-spacing="0.8"'))
    return "".join(out)


def ART_buckedup(g):
    c = g.c
    a = c["accent"]
    a2 = c.get("grad", shade(a, 1.45))
    gid = f"bu-{slug(g.flavor)}"
    g.bg = "#111111"
    out = [f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a2}"/>'
           f'<stop offset="1" stop-color="{a}"/></linearGradient>',
           f'<rect x="{g.x}" y="{g.t}" width="{g.w}" height="{g.h}" fill="#111"/>']
    # deer head: antlers and a shield-shaped face
    x, y = g.cx, g.y(0.3)

    def side(s):
        return (f'<path d="M{x + s * 5} {y - 6} C{x + s * 9} {y - 16},{x + s * 20} {y - 18},{x + s * 27} {y - 34} '
                f'M{x + s * 13} {y - 15} L{x + s * 26} {y - 18} M{x + s * 20} {y - 23} L{x + s * 17} {y - 36} '
                f'M{x + s * 24} {y - 29} L{x + s * 34} {y - 30}" stroke="url(#{gid})" stroke-width="3.6" fill="none" stroke-linecap="round"/>')
    out.append(side(1) + side(-1))
    out.append(f'<path d="M{x - 9} {y - 7} L{x + 9} {y - 7} L{x + 6} {y + 9} L{x} {y + 15} L{x - 6} {y + 9} Z" fill="url(#{gid})"/>'
               f'<path d="M{x - 9} {y - 6} l-8 -4 4 8 z M{x + 9} {y - 6} l8 -4 -4 8 z" fill="url(#{gid})"/>'
               f'<path d="M{x - 5} {y - 1} l3 2 M{x + 5} {y - 1} l-3 2" stroke="#111" stroke-width="1.2"/>')
    out.append(text(g.cx, g.y(0.46), "BUCKED UP", 12, "#fff", WIDE, 900, fit=g.w - 14, extra="force"))
    out.append(text(g.cx + 6, g.y(0.505), "ENERGY", 7, f"url(#{gid})", WIDE, 900, extra='letter-spacing="1.5"'))
    lines = flavor_lines(g.flavor.upper(), 9)[:2]
    for i, ln in enumerate(lines):
        out.append(text(g.cx, g.y(0.66) + i * 13, ln, 14, f"url(#{gid})", WIDE, 900, fit=g.w - 12,
                        extra='stroke="#fff" stroke-width="0.8" paint-order="stroke"'))
    k = fruit_kind(g.flavor)
    for fx, fy, fs in ((g.cx - 18, g.y(0.84), 6), (g.cx + 2, g.y(0.86), 7), (g.cx + 20, g.y(0.84), 6)):
        out.append(fruit(k if k != "bubbles" else "berry", fx, fy, fs, a))
    out.append(text(g.cx, g.y(0.95), "300MG CAFFEINE · ZERO SUGAR", 3.2, "#fff", SANS, 800, fit=g.w - 16))
    return "".join(out)


def ART_3d(g):
    c = g.c
    a = c.get("can", c["accent"])
    fg = ink(a, "#111111", "#ffffff")
    g.bg = a
    out = [f'<rect x="{g.x}" y="{g.t}" width="{g.w}" height="{g.h}" fill="{a}"/>']
    for i, ln in enumerate(flavor_lines(g.flavor.upper(), 12)[:2]):
        out.append(text(g.cx - 4, g.y(0.07) + i * 6, ln, 5.4, fg, WIDE, 900, fit=g.w - 30))
    out.append(text(g.cx - 4, g.y(0.07) + 9 + (len(flavor_lines(g.flavor.upper(), 12)[:2]) - 1) * 6,
                    "NATURALLY AND ARTIFICIALLY FLAVORED", 2, fg, SANS, 700, fit=g.w - 36))
    size = 64
    out.append(vtext(g.cx + 4, g.y(0.55), "3D", size, fg, WIDE, 900, fit=g.h * 0.5, extra="force"))
    out.append(vtext(g.cx + 18, g.y(0.55), "ENERGY", 11, fg, WIDE, 900, extra='letter-spacing="0.5"'))
    out.append(text(g.cx, g.y(0.9), "ENERGY DRINK", 3.4, fg, SANS, 900, extra='letter-spacing="0.6"'))
    return "".join(out)


def ART_coffee(g):
    c = g.c
    a = c["accent"]
    out = [f'<rect x="{g.x}" y="{g.t}" width="{g.w}" height="{g.h}" fill="{c["body"]}"/>']
    for i in range(14):
        bx = g.x + 6 + (i * 23) % (g.w - 8)
        by = g.t + 6 + (i * 17) % (g.h - 10)
        out.append(f'<g transform="rotate({(i * 47) % 180} {bx} {by})"><ellipse cx="{bx}" cy="{by}" rx="3" ry="4.5" '
                   f'fill="{c["band"]}"/><path d="M{bx} {by - 4} q-1.5 4 0 8" stroke="{c["body"]}" stroke-width="0.8" fill="none"/></g>')
    out.append(f'<rect x="{g.x + 8}" y="{g.y(0.18)}" width="{g.w - 16}" height="{g.h * 0.62:.1f}" rx="3" fill="{a}"/>')
    out.append(text(g.cx, g.y(0.34), "COLD BREW", 11, c["body"], SERIF, 700, fit=g.w - 24, extra="force"))
    out.append(f'<line x1="{g.x + 16}" y1="{g.y(0.39)}" x2="{g.r - 16}" y2="{g.y(0.39)}" stroke="{c["accent2"]}" stroke-width="1"/>')
    out.append(flavor_text(g, g.y(0.52), 8, c["accent2"], SERIF, 700, maxlen=12, upper=False, width=g.w - 24))
    out.append(text(g.cx, g.y(0.74), "SMALL BATCH · STRONG", 4, c["body"], SANS, 700, extra='letter-spacing="0.5"'))
    return "".join(out)


def ART_tea(g):
    c = g.c
    a = c["accent"]
    out = [f'<rect x="{g.x}" y="{g.t}" width="{g.w}" height="{g.h}" fill="{c["body"]}"/>',
           f'<circle cx="{g.cx}" cy="{g.y(0.4)}" r="22" fill="none" stroke="{a}" stroke-width="6" '
           f'stroke-dasharray="120 20" stroke-linecap="round" transform="rotate(-60 {g.cx} {g.y(0.4)})"/>',
           f'<path d="M{g.cx} {g.y(0.4) - 14} q12 14 0 28 q-12 -14 0 -28 z" fill="{c["accent2"]}"/>',
           f'<line x1="{g.cx}" y1="{g.y(0.4) - 10}" x2="{g.cx}" y2="{g.y(0.4) + 12}" stroke="{c["body"]}" stroke-width="1.2"/>',
           text(g.cx, g.y(0.14), "TEA", 18, c["text"], SERIF, 700, extra='letter-spacing="6"'),
           f'<rect x="{g.x}" y="{g.y(0.66)}" width="{g.w}" height="26" fill="{a}"/>']
    out.append(flavor_text(g, g.y(0.66) + 11, 7, "#fff", SERIF, 700, maxlen=12, upper=False))
    out.append(text(g.cx, g.y(0.92), "STEEPED · UNSWEETENED", 3.8, c["text"], SANS, 700, extra='letter-spacing="0.5"'))
    return "".join(out)


def ART_mystery(g):
    c = g.c
    gid = f"my-{slug(g.flavor)}"
    out = [f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["band"]}"/>'
           f'<stop offset="1" stop-color="{c["body"]}"/></linearGradient>',
           f'<rect x="{g.x}" y="{g.t}" width="{g.w}" height="{g.h}" fill="url(#{gid})"/>']
    for row in range(9):
        for col in range(4):
            out.append(text(g.x + 10 + col * 22 + (row % 2) * 11, g.t + 14 + row * 21, "?", 14, "#fff", SERIF, 700,
                            extra='opacity="0.12"'))
    out.append(text(g.cx, g.y(0.16), "MYSTERY", 14, c["accent"], WIDE, 900, fit=g.w - 16, extra="force"))
    out.append(text(g.cx, g.y(0.22), "CAN", 8, c["text"], WIDE, 900, extra='letter-spacing="6"'))
    # sticker label with the made-up flavor
    out.append(f'<g transform="rotate(-6 {g.cx} {g.y(0.5)})"><rect x="{g.x + 8}" y="{g.y(0.36)}" width="{g.w - 16}" '
               f'height="{g.h * 0.28:.1f}" rx="6" fill="#fff"/>'
               + text(g.cx, g.y(0.36) + 10, "FLAVOR:", 5, c["body"], SANS, 900, extra='letter-spacing="1"')
               + flavor_text(g, g.y(0.36) + 23, 9, c["body"], SCRIPT, 700, maxlen=10, upper=False, width=g.w - 24)
               + "</g>")
    out.append(f'<circle cx="{g.cx}" cy="{g.y(0.82)}" r="12" fill="{c["accent"]}"/>'
               + text(g.cx, g.y(0.82) + 6, "?", 17, c["body"], SERIF, 700))
    return "".join(out)


def ART_generic(g):
    c = g.c
    return (f'<rect x="{g.x}" y="{g.t}" width="{g.w}" height="{g.h}" fill="{c["body"]}"/>'
            f'<rect x="{g.x}" y="{g.y(0.1)}" width="{g.w}" height="26" fill="{c["band"]}"/>'
            + text(g.cx, g.y(0.1) + 18, g.name.upper(), 14, c["text"], WIDE, 900, fit=g.w - 12)
            + flavor_text(g, g.y(0.85), 7, c["text"]))


# ------------------------------------------------------------------ shell

SIZE_LABEL = {
    "tall": "16 FL OZ (473 mL)", "sleek": "12 FL OZ (355 mL)",
    "slim": "8.4 FL OZ (250 mL)", "slim12": "12 FL OZ (355 mL)", "stubby": "11 FL OZ (325 mL)",
}


def can_svg(brand, flavor=None):
    bid = brand["id"]
    flavor = flavor or brand.get("flavors", ["???"])[0]
    shape = BRAND_SHAPE.get(bid, "tall")
    g = G(brand, flavor, shape)
    art = globals().get(f"ART_{bid}", ART_generic)(g)
    x, r, cx, lid, t, b, w = g.x, g.r, g.cx, g.lid, g.t, g.b, g.w
    u = f"{bid}-{slug(flavor)}"
    rx = w / 2
    ry = round(max(3.0, w * 0.075), 1)  # perspective: we look down at the can a little
    trx = rx - 6                        # lid radius (the neck is narrower than the body)
    tcy = lid + 3                       # lid center
    lry = round(ry * 0.9, 1)
    tw = round(trx * 0.55, 1)           # pull tab width
    label = f"{brand['name']} {flavor} can, Second Wind art"
    size_col = ink(getattr(g, "bg", g.c["body"]))
    body_path = f"M{x} {t} A{rx} {ry} 0 0 0 {r} {t} L{r} {b} A{rx} {ry} 0 0 1 {x} {b} Z"
    H = round(g.h + ry * 2, 1)
    ty = round(t - ry, 1)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 220" width="120" height="220" role="img" aria-label="{esc(label)}">
  <defs>
    <linearGradient id="shade-{u}" x1="0" x2="1">
      <stop offset="0" stop-color="#000" stop-opacity="0.55"/>
      <stop offset="0.07" stop-color="#000" stop-opacity="0.22"/>
      <stop offset="0.17" stop-color="#fff" stop-opacity="0.10"/>
      <stop offset="0.23" stop-color="#fff" stop-opacity="0.45"/>
      <stop offset="0.29" stop-color="#fff" stop-opacity="0.08"/>
      <stop offset="0.42" stop-color="#fff" stop-opacity="0"/>
      <stop offset="0.70" stop-color="#000" stop-opacity="0.08"/>
      <stop offset="0.84" stop-color="#000" stop-opacity="0.28"/>
      <stop offset="0.91" stop-color="#fff" stop-opacity="0.16"/>
      <stop offset="1" stop-color="#000" stop-opacity="0.62"/>
    </linearGradient>
    <linearGradient id="vshade-{u}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#000" stop-opacity="0.28"/>
      <stop offset="0.05" stop-color="#000" stop-opacity="0"/>
      <stop offset="0.94" stop-color="#000" stop-opacity="0"/>
      <stop offset="1" stop-color="#000" stop-opacity="0.32"/>
    </linearGradient>
    <linearGradient id="metal-{u}" x1="0" x2="1">
      <stop offset="0" stop-color="#5d626b"/><stop offset="0.12" stop-color="#9aa0a8"/>
      <stop offset="0.24" stop-color="#ffffff"/><stop offset="0.36" stop-color="#c5cad1"/>
      <stop offset="0.62" stop-color="#e3e6ea"/><stop offset="0.86" stop-color="#8d939b"/>
      <stop offset="1" stop-color="#4b5058"/>
    </linearGradient>
    <linearGradient id="lid-{u}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#f4f6f8"/><stop offset="0.5" stop-color="#bfc4cb"/>
      <stop offset="1" stop-color="#8e949c"/>
    </linearGradient>
    <linearGradient id="well-{u}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#9ea4ac"/><stop offset="0.55" stop-color="#d9dde2"/>
      <stop offset="1" stop-color="#eef0f3"/>
    </linearGradient>
    <radialGradient id="floor-{u}"><stop offset="0" stop-color="#000" stop-opacity="0.4"/>
      <stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
    <clipPath id="body-{u}"><path d="{body_path}"/></clipPath>
  </defs>
  <ellipse cx="{cx}" cy="{b + 9}" rx="{rx + 8}" ry="{ry + 3}" fill="url(#floor-{u})"/>
  <path d="M{x} {b} A{rx} {ry} 0 0 0 {r} {b} L{r - 5} {b + 7} A{rx - 5} {lry} 0 0 1 {x + 5} {b + 7} Z" fill="url(#metal-{u})"/>
  <path d="M{x + 5} {b + 7} A{rx - 5} {lry} 0 0 0 {r - 5} {b + 7}" stroke="#3f444b" stroke-width="0.8" fill="none" opacity="0.6"/>
  <path d="M{x} {t} C{x} {t - 5},{x + 5} {tcy + 6},{x + 6} {tcy} L{r - 6} {tcy} C{r - 5} {tcy + 6},{r} {t - 5},{r} {t} A{rx} {ry} 0 0 1 {x} {t} Z" fill="url(#metal-{u})"/>
  <path d="M{x + 2} {t - 3} A{rx - 2} {ry} 0 0 0 {r - 2} {t - 3}" stroke="#fff" stroke-width="0.6" fill="none" opacity="0.5"/>
  <g clip-path="url(#body-{u})">
    {art}
    <text x="{cx}" y="{b - 2.5}" font-family="{SANS}" font-size="3.1" font-weight="700" text-anchor="middle" fill="{size_col}" opacity="0.75">{SIZE_LABEL[shape]}</text>
    <rect x="{x}" y="{ty}" width="{w}" height="{H}" fill="url(#vshade-{u})"/>
    <rect x="{x}" y="{ty}" width="{w}" height="{H}" fill="url(#shade-{u})"/>
    <rect x="{x + w * 0.205:.1f}" y="{ty}" width="{w * 0.025:.1f}" height="{H}" fill="#fff" opacity="0.3"/>
  </g>
  <path d="{body_path}" fill="none" stroke="#000" stroke-opacity="0.25" stroke-width="0.5"/>
  <ellipse cx="{cx}" cy="{tcy}" rx="{trx}" ry="{lry}" fill="url(#lid-{u})" stroke="#6e747c" stroke-width="0.7"/>
  <ellipse cx="{cx}" cy="{tcy + 0.4}" rx="{trx - 2.2:.1f}" ry="{lry - 1.3:.1f}" fill="url(#well-{u})" stroke="#8a9098" stroke-width="0.5"/>
  <path d="M{cx - tw * 0.45:.1f} {tcy + lry * 0.3:.1f} q{tw * 0.45:.1f} {lry * 0.55:.1f} {tw * 0.9:.1f} 0 l-{tw * 0.12:.1f} -{lry * 0.35:.1f} h-{tw * 0.66:.1f} z" fill="#a9aeb5" stroke="#7c828a" stroke-width="0.4"/>
  <path d="M{cx - tw / 2:.1f} {tcy - lry * 0.38:.1f} h{tw} a{lry * 0.38:.1f} {lry * 0.38:.1f} 0 0 1 0 {lry * 0.76:.1f} h-{tw} a{lry * 0.38:.1f} {lry * 0.38:.1f} 0 0 1 0 -{lry * 0.76:.1f} z" fill="#d6dade" stroke="#737981" stroke-width="0.5"/>
  <ellipse cx="{cx - tw * 0.22:.1f}" cy="{tcy}" rx="{tw * 0.17:.1f}" ry="{lry * 0.18:.1f}" fill="#7f858d"/>
  <circle cx="{cx + tw * 0.2:.1f}" cy="{tcy}" r="{lry * 0.15:.1f}" fill="#9097a0" stroke="#6b717a" stroke-width="0.3"/>
  <path d="M{cx - trx + 1.5:.1f} {tcy - 0.4} A{trx - 1.5:.1f} {lry - 0.6:.1f} 0 0 1 {cx + trx - 1.5:.1f} {tcy - 0.4}" stroke="#fff" stroke-width="0.7" fill="none" opacity="0.8"/>
</svg>
"""
