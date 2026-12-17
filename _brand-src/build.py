#!/usr/bin/env python3
"""Generate the Ferralith brand asset set into ../assets/brand/.

Mark: "Strata F", the letter F built from stacked stone strata in graphite
neutrals, with one rust-orange iron bar as the middle arm. Flat vector.

The mark geometry is hand-specified below on a 64-unit grid. A separate,
simplified 16-unit geometry is used for the favicon sizes so it stays crisp.
The wordmark is Inter SemiBold (SIL OFL) converted to outlines, so the SVGs
do not depend on any installed font.

Run:  python3 _brand-src/build.py   (needs fontTools, rsvg-convert, ImageMagick)
"""
import os, subprocess
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "assets", "brand"))
FONT_WORD = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
FONT_SUB = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"

RUST = "#b4552d"
RUST_ON_DARK = "#cf6a36"
INK = "#1f2221"          # wordmark on light
PAPER = "#ece7dd"        # wordmark on dark
DARK_BG = "#0d0f0e"

# Strata colours, top to bottom (the rust bar is separate).
STRATA_LIGHT = ["#262a29", "#454a48", "#636864", "#80857f"]
STRATA_DARK = ["#ece7dd", "#cdc7bc", "#aaa59b", "#88847c"]

# 64-unit master geometry: (x, y, w, h, role). Roles: s0..s3 strata, "bar" iron.
MARK64 = [
    (10, 7, 44, 12, "s0"),   # top arm
    (10, 21, 16, 7, "s1"),   # stem stratum
    (10, 30, 35, 9, "bar"),  # iron bar, the middle arm
    (10, 41, 15, 7, "s2"),   # stem stratum
    (10, 50, 17, 7, "s3"),   # stem stratum
]
# 16-unit favicon geometry (whole pixels, 1px gaps).
MARK16 = [
    (2, 1, 12, 3, "s0"),
    (2, 5, 4, 2, "s1"),
    (2, 8, 9, 2, "bar"),
    (2, 11, 4, 4, "s2"),
]


def fill_for(role, theme):
    if theme == "mono-dark":
        return "#000000"
    if theme == "mono-light":
        return "#ffffff"
    if role == "bar":
        return RUST if theme == "light" else RUST_ON_DARK
    pal = STRATA_LIGHT if theme == "light" else STRATA_DARK
    return pal[int(role[1])]


def mark_rects(geom, theme, dx=0.0, dy=0.0, s=1.0):
    out = []
    for x, y, w, h, role in geom:
        out.append('<rect x="%g" y="%g" width="%g" height="%g" fill="%s"/>' % (
            dx + x * s, dy + y * s, w * s, h * s, fill_for(role, theme)))
    return "".join(out)


def text_path(text, font_path, size, tracking_em, x0, baseline):
    """Return (svg path d-string, advance width) for text set in font at size."""
    f = TTFont(font_path)
    gs = f.getGlyphSet()
    cmap = f.getBestCmap()
    upm = f["head"].unitsPerEm
    sc = size / upm
    pen = SVGPathPen(gs)
    x = x0
    for i, ch in enumerate(text):
        g = gs[cmap[ord(ch)]]
        g.draw(TransformPen(pen, (sc, 0, 0, -sc, x, baseline)))
        x += g.width * sc
        if i < len(text) - 1:
            x += tracking_em * size
    return pen.getCommands(), x - x0


def svg(w, h, body, bg=None, title="Ferralith"):
    bgrect = '<rect width="100%%" height="100%%" fill="%s"/>' % bg if bg else ""
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %g %g" width="%g" height="%g" '
            'role="img" aria-label="%s"><title>%s</title>%s%s</svg>\n') % (w, h, w, h, title, title, bgrect, body)


def write(name, content):
    p = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as fh:
        fh.write(content)
    return p


def png(src, dst, w, h=None):
    args = ["rsvg-convert", "-w", str(w)]
    if h:
        args += ["-h", str(h)]
    os.makedirs(os.path.dirname(os.path.join(OUT, dst)), exist_ok=True)
    subprocess.run(args + ["-o", os.path.join(OUT, dst), os.path.join(OUT, src)], check=True)


def lockup(theme, sub=None):
    """Horizontal lockup: mark plus FERRALITH, optional sub-brand line beneath."""
    word_col = {"light": INK, "dark": PAPER, "mono-dark": "#000000", "mono-light": "#ffffff"}[theme]
    sub_col = {"light": RUST, "dark": RUST_ON_DARK}.get(theme, word_col)
    mark = mark_rects(MARK64, theme)
    size = 34.0
    base = 41.0 if sub else 45.0
    d, adv = text_path("FERRALITH", FONT_WORD, size, 0.10, 72.0, base)
    body = mark + '<path d="%s" fill="%s"/>' % (d, word_col)
    width = 72.0 + adv + 4.0
    if sub:
        sd, sadv = text_path(sub, FONT_SUB, 11.0, 0.42, 73.0, 57.0)
        body += '<path d="%s" fill="%s"/>' % (sd, sub_col)
        width = max(width, 73.0 + sadv + 4.0)
    title = "Ferralith" + (" " + sub.title() if sub else "")
    width = round(width, 1)
    return svg(width, 64, body, title=title), width


def main():
    os.makedirs(OUT, exist_ok=True)
    themes = ("light", "dark", "mono-dark", "mono-light")

    # 1. Mark masters (transparent).
    for t in themes:
        write("ferralith-mark-%s.svg" % t, svg(64, 64, mark_rects(MARK64, t)))
    write("ferralith-mark.svg", svg(64, 64, mark_rects(MARK64, "light")))

    # 2. Mark PNGs, transparent.
    for t in themes:
        for size in (128, 256, 512, 1024):
            png("ferralith-mark-%s.svg" % t, "png/ferralith-mark-%s-%d.png" % (t, size), size)

    # 3. Favicon set from the 16-unit geometry, on a rounded paper tile so it
    #    keeps contrast in both light and dark browser chrome.
    fav_body = '<rect width="16" height="16" rx="3" fill="#f4f1ea"/>' + mark_rects(MARK16, "light")
    write("favicon.svg", svg(16, 16, fav_body))
    for size in (16, 32, 48):
        png("favicon.svg", "png/favicon-%d.png" % size, size)
    subprocess.run(["convert"] + [os.path.join(OUT, "png/favicon-%d.png" % s) for s in (16, 32, 48)]
                   + [os.path.join(OUT, "favicon.ico")], check=True)

    # 4. Square app icon (full-bleed dark tile, mark centred with safe margin).
    app = svg(512, 512, '<rect width="512" height="512" fill="%s"/>' % DARK_BG
              + mark_rects(MARK64, "dark", dx=96, dy=96, s=5.0))
    write("ferralith-app-icon.svg", app)
    for size in (180, 192, 512):
        png("ferralith-app-icon.svg", "png/ferralith-app-icon-%d.png" % size, size)

    # 5. Lockups: plain wordmark plus GROUP, CONSULTING, INTERACTIVE, LEARNING.
    for sub in (None, "GROUP", "CONSULTING", "INTERACTIVE", "LEARNING"):
        stem = "ferralith-wordmark" if sub is None else "ferralith-%s" % sub.lower()
        for t in themes:
            content, _ = lockup(t, sub)
            write("%s-%s.svg" % (stem, t), content)
            png("%s-%s.svg" % (stem, t), "png/%s-%s-1200.png" % (stem, t), 1200)

    # 6. Social preview card, 1200 by 630 (dark).
    content, width = lockup("dark", "GROUP")
    inner = content.split("</title>", 1)[1].rsplit("</svg>", 1)[0]
    s = 1000.0 / width
    og = svg(1200, 630, '<g transform="translate(100,%g) scale(%g)">%s</g>' % (315 - 32 * s, s, inner),
             bg=DARK_BG, title="Ferralith Group")
    write("ferralith-og.svg", og)
    png("ferralith-og.svg", "png/ferralith-og-1200x630.png", 1200, 630)


if __name__ == "__main__":
    main()
