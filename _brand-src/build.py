#!/usr/bin/env python3
"""Generate the Ferralith brand asset set into ../assets/brand/.

Mark: "Strata F", the letter F built from stacked stone strata with one iron
bar as the middle arm, drawn as a solid block in oblique 3D. Each stone slab
shows its bedding on the front, a lit top and a shaded side. The top arm
carries terrain contours, and the iron bar glows and carries map-scale ticks.

Emblem: the same F standing on a terrain block, a map tile with a survey grid
and contours on top and a geological cross-section on its edge.

The front-face geometry is the 64-unit grid the earlier flat mark used, so the
proportions stay the same. A simpler 16-unit geometry is used for the favicon.
The wordmark is Inter SemiBold (SIL OFL) converted to outlines, so the SVGs do
not depend on any installed font.

Run:  python3 _brand-src/build.py   (needs fontTools, rsvg-convert, ImageMagick)
The module also exposes mark_svg(), emblem_svg(), f_body() and tile_body() for
other builders (the site pages, the Learning books and apps).
"""
import math, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "assets", "brand"))
FONT_WORD = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
FONT_SUB = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"

INK = "#1f2221"          # wordmark on light
PAPER = "#ece7dd"        # wordmark on dark
DARK_BG = "#15110e"      # site basalt (iron-black soil)
RUST = "#9e3b22"         # hematite, on light
RUST_ON_DARK = "#c4602b" # rust, on dark

# Front faces, 64-unit grid: (x, y, w, h, role). Roles s0..s3 stone, "bar" iron.
MARK64 = [
    (10, 7, 44, 12, "s0"),   # top arm
    (10, 21, 16, 7, "s1"),
    (10, 30, 35, 9, "bar"),  # iron bar, the middle arm
    (10, 41, 15, 7, "s2"),
    (10, 50, 17, 7, "s3"),
]
MARK16 = [
    (2, 2, 10, 3, "s0"),
    (2, 6, 4, 2, "s1"),
    (2, 9, 8, 2, "bar"),
    (2, 12, 4, 3, "s2"),
]
DEPTH = 11.0
DX, DY = 0.62, -0.36     # screen offset per unit of depth (oblique view, up and right)

STONE = {
    "light": {"s0": "#c9c2b5", "s1": "#a9a296", "s2": "#8a8378", "s3": "#6d675f"},
    "dark":  {"s0": "#dcd6ca", "s1": "#bbb4a8", "s2": "#979085", "s3": "#78736b"},
}
CONTOUR = {"light": "#8a5a2e", "dark": "#c08a4e"}   # topo-map brown


# ---------- small helpers ----------
def _rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def _hex(c):
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(round(v)))) for v in c)


def mix(a, b, t):
    a, b = _rgb(a), _rgb(b)
    return _hex([a[i] + (b[i] - a[i]) * t for i in range(3)])


def P(x, y, z):
    """Project a point: x right, y down, z into the page (depth units)."""
    return (x + z * DX, y + z * DY)


def poly(pts, fill, extra=""):
    return '<polygon points="%s" fill="%s"%s/>' % (" ".join("%.2f,%.2f" % p for p in pts), fill, extra)


def terrain(a, b, hills):
    return sum(h * math.exp(-((a - cx) / rx) ** 2 - ((b - cy) / ry) ** 2) for cx, cy, rx, ry, h in hills)


TOP_HILLS = [(0.28, 0.55, 0.16, 0.42, 1.0), (0.66, 0.4, 0.22, 0.5, 0.8), (0.9, 0.7, 0.1, 0.3, 0.5)]
TILE_HILLS = [(0.3, 0.35, 0.2, 0.3, 1.0), (0.7, 0.62, 0.25, 0.35, 0.85), (0.12, 0.8, 0.12, 0.2, 0.5)]


def contour_d(x0, w, z0, dd, y, level, hills, res=2.5, flat=False):
    """Marching squares over a horizontal face, giving path data for one level.
    With flat=True the face is the page itself (z maps straight to y)."""
    n, m = max(4, int(w * res)), max(4, int(dd * res))
    du, dv = w / n, dd / m
    out = []
    for i in range(n):
        for j in range(m):
            c = [(i * du, j * dv), ((i + 1) * du, j * dv), ((i + 1) * du, (j + 1) * dv), (i * du, (j + 1) * dv)]
            val = [terrain(p / w, q / dd, hills) for p, q in c]
            pts = []
            for k in range(4):
                a, b = val[k], val[(k + 1) % 4]
                if (a - level) * (b - level) < 0:
                    t = (level - a) / (b - a)
                    p, q = c[k], c[(k + 1) % 4]
                    pts.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
            for s in range(0, len(pts) - 1, 2):
                if flat:
                    A = (x0 + pts[s][0], z0 + pts[s][1])
                    B = (x0 + pts[s + 1][0], z0 + pts[s + 1][1])
                else:
                    A = P(x0 + pts[s][0], y, z0 + pts[s][1])
                    B = P(x0 + pts[s + 1][0], y, z0 + pts[s + 1][1])
                out.append((A, B))
    return chain(out)


def chain(segs, nd=2):
    """Join marching-squares segments that share end points into polylines."""
    key = lambda p: (round(p[0], nd), round(p[1], nd))
    ends = {}
    for i, (a, b) in enumerate(segs):
        ends.setdefault(key(a), []).append(i)
        ends.setdefault(key(b), []).append(i)
    used = [False] * len(segs)
    fmt = "%%.%df" % (nd - 1 if nd > 1 else 0)
    pt = lambda p: (fmt + " " + fmt) % p
    out = []
    for i in range(len(segs)):
        if used[i]:
            continue
        used[i] = True
        line = [segs[i][0], segs[i][1]]
        for grow_end in (True, False):
            while True:
                tip = key(line[-1] if grow_end else line[0])
                nxt = next((j for j in ends.get(tip, []) if not used[j]), None)
                if nxt is None:
                    break
                used[nxt] = True
                a, b = segs[nxt]
                far = b if key(a) == tip else a
                if grow_end:
                    line.append(far)
                else:
                    line.insert(0, far)
        out.append("M" + pt(line[0]) + "L" + " ".join(pt(q) for q in line[1:]))
    return "".join(out)


def bedding(x, y, w, h, col, seed):
    out = []
    n = max(1, int(h / 2.4))
    for k in range(1, n + 1):
        yy = y + h * k / (n + 1)
        pts = [(x + t * w / 16, yy + 0.32 * math.sin(seed * 2.3 + t * 1.3 + k * 0.7)) for t in range(17)]
        out.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="0.28" opacity=".5"/>'
                   % (" ".join("%.2f,%.2f" % p for p in pts), col))
    return "".join(out)


def defs(p, theme):
    """Gradients and filters, ids prefixed with p so several marks can share a page."""
    lit_hi, lit_lo = (".16", ".18") if theme == "dark" else (".22", ".12")
    return (
        '<linearGradient id="{p}iron" x1="0" x2="1"><stop offset="0" stop-color="#c4602b"/>'
        '<stop offset=".55" stop-color="#a8442a"/><stop offset="1" stop-color="#6e2a1a"/></linearGradient>'
        '<linearGradient id="{p}irontop" x1="0" x2="1"><stop offset="0" stop-color="#e8c27a"/>'
        '<stop offset="1" stop-color="#d98a4a"/></linearGradient>'
        '<linearGradient id="{p}lit" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="{hi}"/>'
        '<stop offset="1" stop-color="#000" stop-opacity="{lo}"/></linearGradient>'
        '<linearGradient id="{p}tide" x1="0" x2="1"><stop offset="0" stop-color="#8c9a5a"/>'
        '<stop offset=".6" stop-color="#a07a52"/><stop offset="1" stop-color="#8d989c"/></linearGradient>'
        '<filter id="{p}glow" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="1.6"/></filter>'
        '<filter id="{p}soft" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="1.2"/></filter>'
    ).format(p=p, hi=lit_hi, lo=lit_lo)


def _scaled(frag, dx, dy, s):
    if dx == 0 and dy == 0 and s == 1:
        return frag
    return '<g transform="translate(%g %g) scale(%g)">%s</g>' % (dx, dy, s, frag)


# ---------- the mark ----------
def f_body(theme="dark", geom=MARK64, depth=DEPTH, detail=True, p="fm", dx=0.0, dy=0.0, s=1.0):
    """Body of the 3D F (no <svg> wrapper). theme: light, dark, mono-dark, mono-light."""
    mono = theme.startswith("mono")
    ink = "#000000" if theme == "mono-dark" else "#ffffff"
    pal = STONE["light" if theme == "light" else "dark"]
    b = []
    bars = [g for g in geom if g[4] == "bar"]
    if not mono and detail and bars:
        x, y, w, h, _ = bars[0]
        b.append('<rect x="%g" y="%g" width="%g" height="%g" fill="#e0702a" opacity="%s" filter="url(#%sglow)"/>'
                 % (x, y, w + 5, h, ".55" if theme == "dark" else ".28", p))
    for i, (x, y, w, h, r) in enumerate(reversed(geom)):
        front = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        top = [(x, y), (x + w, y), P(x + w, y, depth), P(x, y, depth)]
        side = [(x + w, y), P(x + w, y, depth), P(x + w, y + h, depth), (x + w, y + h)]
        if mono:
            b.append(poly(side, ink, ' opacity=".72"'))
            b.append(poly(top, ink, ' opacity=".45"'))
            b.append(poly(front, ink))
            continue
        if r == "bar":
            fr, tp, sd = "url(#%siron)" % p, "url(#%sirontop)" % p, "#4a1f12"
        else:
            c = pal[r]
            fr, tp, sd = c, mix(c, "#ffffff", .3), mix(c, "#000000", .42)
        b.append(poly(side, sd))
        b.append(poly(top, tp))
        b.append(poly(front, fr))
        b.append(poly(front, "url(#%slit)" % p))
        if not detail:
            continue
        if r != "bar":
            b.append(bedding(x, y, w, h, mix(pal[r], "#000000", .35), i))
        if r == "s0":
            d = "".join(contour_d(x, w, 0, depth, y, L, TOP_HILLS) for L in (0.12, 0.3, 0.48, 0.66, 0.84))
            b.append('<path d="%s" fill="none" stroke="%s" stroke-width="0.2" stroke-linecap="round"/>'
                     % (d, CONTOUR["light" if theme == "light" else "dark"]))
        if r == "bar":
            ticks = "".join('<line x1="%g" y1="%g" x2="%g" y2="%g"/>' % (x + t, y, x + t, y + (1.6 if t % 10 == 0 else 0.9))
                            for t in range(2, int(w), 2))
            b.append('<g stroke="#ffffff" stroke-opacity=".3" stroke-width=".3">%s</g>' % ticks)
    return _scaled("".join(b), dx, dy, s)


def tile_body(p="fm", x0=4, x1=62, y0=57, th=4.5, z0=-7, z1=DEPTH + 7, theme="dark"):
    """Terrain block the emblem stands on: map tile on top, cross-section on the edge."""
    b = ['<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="5" fill="#000" opacity=".45" filter="url(#%ssoft)"/>'
         % ((x0 + x1) / 2 + 4, y0 + th + 1.5, (x1 - x0) / 2 + 4, p)]
    b.append(poly([P(x1, y0, z0), P(x1, y0, z1), P(x1, y0 + th, z1), P(x1, y0 + th, z0)], "#2a221c"))
    t0 = y0
    for frac, c in zip((0.22, 0.3, 0.2, 0.28), ("#5b4b3f", "#8a6a4e", "#3d3630", "#6e5a4a")):
        hh = th * frac
        b.append(poly([P(x0, t0, z0), P(x1, t0, z0), P(x1, t0 + hh, z0), P(x0, t0 + hh, z0)], c))
        t0 += hh
    top = "#1c1713" if theme == "dark" else "#2a221c"
    b.append(poly([P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], top))
    g = []
    for gx in range(int(x0), int(x1) + 1, 6):
        g.append("M%.2f %.2fL%.2f %.2f" % (P(gx, y0, z0) + P(gx, y0, z1)))
    for gz in range(int(z0), int(z1) + 1, 4):
        g.append("M%.2f %.2fL%.2f %.2f" % (P(x0, y0, gz) + P(x1, y0, gz)))
    b.append('<path d="%s" stroke="#a07a52" stroke-opacity=".3" stroke-width=".22" fill="none"/>' % "".join(g))
    d = "".join(contour_d(x0, x1 - x0, z0, z1 - z0, y0, L, TILE_HILLS) for L in (0.08, 0.2, 0.34, 0.5, 0.66, 0.82))
    b.append('<path d="%s" fill="none" stroke="url(#%stide)" stroke-width="0.22" stroke-linecap="round"/>' % (d, p))
    return "".join(b)


# Bounding boxes (x, y, w, h) of the drawings in their own units.
MARK_BOX = (9.0, 2.0, 53.0, 56.0)
EMBLEM_BOX = (-1.0, -1.0, 78.0, 72.0)


def wrap(box, body, theme, p, w=None, h=None, bg=None, title="Ferralith"):
    x, y, bw, bh = box
    w = w or bw
    h = h or bh
    bgr = '<rect x="%g" y="%g" width="%g" height="%g" fill="%s"/>' % (x, y, bw, bh, bg) if bg else ""
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="%g %g %g %g" width="%g" height="%g" role="img" '
            'aria-label="%s"><title>%s</title><defs>%s</defs>%s%s</svg>\n') % (
        x, y, bw, bh, w, h, title, title, defs(p, "light" if theme == "light" else "dark"), bgr, body)


def mark_svg(theme="dark", p="fm", detail=True):
    return wrap(MARK_BOX, f_body(theme, p=p, detail=detail), theme, p, w=64, h=round(64 * MARK_BOX[3] / MARK_BOX[2], 2))


def emblem_svg(theme="dark", p="fe", bg=None):
    body = tile_body(p, theme=theme) + f_body(theme, p=p)
    return wrap(EMBLEM_BOX, body, theme, p, w=EMBLEM_BOX[2] * 4, h=EMBLEM_BOX[3] * 4, bg=bg)


def learning_badge_svg(p="fb", plate=True):
    """Ferralith Learning badge in the 1800 x 1650 box the Learning apps and books use:
    a paper plate with the 3D mark above FERRALITH and LEARNING. Readable on light and dark pages."""
    mx, my, mw, mh = MARK_BOX
    s = 860.0 / mh
    mark = f_body("light", p=p, dx=900 - (mx + mw / 2) * s, dy=95 - my * s, s=s)
    d1, w1 = text_path("FERRALITH", FONT_WORD, 250, 0.08, 0, 0)
    d1, _ = text_path("FERRALITH", FONT_WORD, 250, 0.08, 900 - w1 / 2, 1290)
    d2, w2 = text_path("LEARNING", FONT_SUB, 150, 0.34, 0, 0)
    d2, _ = text_path("LEARNING", FONT_SUB, 150, 0.34, 900 - w2 / 2, 1545)
    body = (('<rect x="10" y="10" width="1780" height="1630" rx="150" fill="#f7f4ef" stroke="#d9d2c6" stroke-width="12"/>'
             if plate else "") + mark + '<path d="%s" fill="%s"/><path d="%s" fill="%s"/>' % (d1, INK, d2, RUST))
    return wrap((0, 0, 1800, 1650), body, "light", p, title="Ferralith Learning")


# ---------- wordmark ----------
def text_path(text, font_path, size, tracking_em, x0, baseline):
    """Return (svg path d-string, advance width) for text set in font at size."""
    from fontTools.ttLib import TTFont
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    f = TTFont(font_path)
    gs = f.getGlyphSet()
    cmap = f.getBestCmap()
    sc = size / f["head"].unitsPerEm
    pen = SVGPathPen(gs)
    x = x0
    for i, ch in enumerate(text):
        g = gs[cmap[ord(ch)]]
        g.draw(TransformPen(pen, (sc, 0, 0, -sc, x, baseline)))
        x += g.width * sc
        if i < len(text) - 1:
            x += tracking_em * size
    return pen.getCommands(), x - x0


def lockup(theme, sub=None, p="fl"):
    """Horizontal lockup, 64 units high: 3D mark, FERRALITH, optional sub-brand line."""
    word_col = {"light": INK, "dark": PAPER, "mono-dark": "#000000", "mono-light": "#ffffff"}[theme]
    sub_col = {"light": RUST, "dark": RUST_ON_DARK}.get(theme, word_col)
    s = 56.0 / MARK_BOX[3]
    mark = f_body(theme, p=p, detail=True, dx=-MARK_BOX[0] * s + 2, dy=-MARK_BOX[1] * s + 4, s=s)
    left = MARK_BOX[2] * s + 14.0
    size = 34.0
    base = 41.0 if sub else 45.0
    d, adv = text_path("FERRALITH", FONT_WORD, size, 0.10, left, base)
    body = mark + '<path d="%s" fill="%s"/>' % (d, word_col)
    width = left + adv + 4.0
    if sub:
        sd, sadv = text_path(sub, FONT_SUB, 11.0, 0.42, left + 1, 57.0)
        body += '<path d="%s" fill="%s"/>' % (sd, sub_col)
        width = max(width, left + 1 + sadv + 4.0)
    title = "Ferralith" + (" " + sub.title() if sub else "")
    width = round(width, 1)
    return wrap((0, 0, width, 64), body, theme, p, title=title), width


# ---------- files ----------
def write(name, content):
    path = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        fh.write(content)
    return path


def png(src, dst, w, h=None):
    args = ["rsvg-convert", "-w", str(w)]
    if h:
        args += ["-h", str(h)]
    os.makedirs(os.path.dirname(os.path.join(OUT, dst)), exist_ok=True)
    subprocess.run(args + ["-o", os.path.join(OUT, dst), os.path.join(OUT, src)], check=True)


def app_icon_svg():
    ex, ey, ew, eh = EMBLEM_BOX
    s = 385.0 / ew
    inner = tile_body("fa") + f_body("dark", p="fa")
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img" '
            'aria-label="Ferralith"><title>Ferralith</title><defs>%s<radialGradient id="fabg" cx=".5" cy=".38" r=".75">'
            '<stop offset="0" stop-color="#2f261f"/><stop offset="1" stop-color="%s"/></radialGradient></defs>'
            '<rect width="512" height="512" fill="url(#fabg)"/><g transform="translate(%g %g) scale(%g)">%s</g></svg>\n'
            % (defs("fa", "dark"), DARK_BG, 256 - (ex + ew / 2) * s, 262 - (ey + eh / 2) * s, s, inner))


def main():
    os.makedirs(OUT, exist_ok=True)
    themes = ("light", "dark", "mono-dark", "mono-light")

    # 1. Mark masters and PNGs (transparent).
    for t in themes:
        write("ferralith-mark-%s.svg" % t, mark_svg(t))
        for size in (128, 256, 512, 1024):
            png("ferralith-mark-%s.svg" % t, "png/ferralith-mark-%s-%d.png" % (t, size), size)
    write("ferralith-mark.svg", mark_svg("light"))

    # 2. Emblem: the F on its terrain block.
    for t in ("dark", "light"):
        write("ferralith-emblem-%s.svg" % t, emblem_svg(t))
        png("ferralith-emblem-%s.svg" % t, "png/ferralith-emblem-%s-1024.png" % t, 1024)

    # 2b. Ferralith Learning badge for the Learning apps and books.
    write("ferralith-learning-badge.svg", learning_badge_svg())
    for size in (512, 1024):
        png("ferralith-learning-badge.svg", "png/ferralith-learning-badge-%d.png" % size, size)

    # 3. Favicon from the 16-unit geometry on a dark rounded tile.
    fav = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" width="16" height="16" role="img" '
           'aria-label="Ferralith"><title>Ferralith</title><defs>%s</defs><rect width="16" height="16" rx="3.5" fill="%s"/>%s</svg>\n'
           % (defs("fv", "dark"), DARK_BG, f_body("dark", geom=MARK16, depth=3.4, detail=False, p="fv")))
    write("favicon.svg", fav)
    for size in (16, 32, 48):
        png("favicon.svg", "png/favicon-%d.png" % size, size)
    subprocess.run(["convert"] + [os.path.join(OUT, "png/favicon-%d.png" % s) for s in (16, 32, 48)]
                   + [os.path.join(OUT, "favicon.ico")], check=True)

    # 4. Square app icon: the emblem on a dark tile, inside the maskable safe zone.
    write("ferralith-app-icon.svg", app_icon_svg())
    for size in (180, 192, 512, 1024):
        png("ferralith-app-icon.svg", "png/ferralith-app-icon-%d.png" % size, size)

    # 5. Lockups: plain wordmark plus GROUP, CONSULTING, INTERACTIVE, LEARNING.
    for sub in (None, "GROUP", "CONSULTING", "INTERACTIVE", "LEARNING"):
        stem = "ferralith-wordmark" if sub is None else "ferralith-%s" % sub.lower()
        for t in themes:
            content, _ = lockup(t, sub)
            write("%s-%s.svg" % (stem, t), content)
            png("%s-%s.svg" % (stem, t), "png/%s-%s-1200.png" % (stem, t), 1200)

    # 6. Social preview card, 1200 by 630: emblem left, words right, contours behind.
    ex, ey, ew, eh = EMBLEM_BOX
    s = 470.0 / eh
    word, _ = text_path("FERRALITH", FONT_WORD, 92, 0.10, 560, 300)
    sub, _ = text_path("GROUP", FONT_SUB, 30, 0.42, 564, 352)
    bgc = "".join(contour_d(0, 1200, 0, 630, 0, L, [(0.8, 0.3, 0.3, 0.5, 1), (0.55, 0.85, 0.25, 0.35, .7)],
                            res=0.08, flat=True) for L in (0.1, 0.25, 0.4, 0.55, 0.7, 0.85))
    og = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630" role="img" '
          'aria-label="Ferralith Group"><title>Ferralith Group</title><defs>%s</defs><rect width="1200" height="630" fill="%s"/>'
          '<path d="%s" fill="none" stroke="#a07a52" stroke-opacity=".2" stroke-width="2"/>'
          '<g transform="translate(%g %g) scale(%g)">%s</g>'
          '<path d="%s" fill="%s"/><path d="%s" fill="%s"/></svg>\n'
          % (defs("fo", "dark"), DARK_BG, bgc, 40 - ex * s, 80 - ey * s, s,
             tile_body("fo") + f_body("dark", p="fo"), word, PAPER, sub, RUST_ON_DARK))
    write("ferralith-og.svg", og)
    png("ferralith-og.svg", "png/ferralith-og-1200x630.png", 1200, 630)


if __name__ == "__main__":
    main()
