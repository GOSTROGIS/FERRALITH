"""Dynamic SVG art for the Ferralith site, drawn from the brand geometry.

hero_scene()      the home hero: the Strata F on a terrain block, contours that
                  draw in, a survey scan across the map, elevation pins.
contour_field()   the contour pattern behind every page hero (written as a file).
division_art(k)   a small animated scene for each division card.

All motion is CSS in assets/site.css and stops under prefers-reduced-motion.
Ids are prefixed per drawing so several can share a page.
"""
import importlib.util, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("brand", os.path.join(HERE, "..", "_brand-src", "build.py"))
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)

P, poly, defs, f_body, contour_d, MARK64, DEPTH, DX, DY = (
    B.P, B.poly, B.defs, B.f_body, B.contour_d, B.MARK64, B.DEPTH, B.DX, B.DY)


def _pts(pts):
    return " ".join("%.2f,%.2f" % p for p in pts)


def _map_group(y0, inner, cls=""):
    """A group whose local (u, z) coordinates lie on the horizontal plane at height y0."""
    c = ' class="%s"' % cls if cls else ""
    return '<g%s transform="matrix(1 0 %g %g 0 %g)">%s</g>' % (c, DX, DY, y0, inner)


# ---------- home hero ----------
HILLS = [(0.22, 0.3, 0.14, 0.3, 1.0), (0.62, 0.55, 0.2, 0.38, 0.9), (0.85, 0.2, 0.1, 0.22, 0.6),
         (0.4, 0.82, 0.14, 0.18, 0.55)]
PINS = [(0.2, 0.3, "EL 412.6"), (0.64, 0.52, "EL 398.2"), (0.87, 0.2, "EL 377.9")]


def hero_scene(p="ha"):
    x0, x1, y0, th = -8.0, 74.0, 57.0, 5.5
    z0, z1 = -10.0, DEPTH + 12.0
    w, dd = x1 - x0, z1 - z0
    out = ['<svg class="hero-art" viewBox="-16 -12 106 88" role="img" aria-label="The Ferralith mark, an F of stone '
           'strata and an iron bar, standing on a terrain map">', "<defs>", defs(p, "dark"),
           '<linearGradient id="%sscan" x1="0" x2="1"><stop offset="0" stop-color="#8c9a5a" stop-opacity="0"/>'
           '<stop offset=".8" stop-color="#8c9a5a" stop-opacity=".28"/><stop offset="1" stop-color="#f2ebe0" stop-opacity=".7"/>'
           '</linearGradient>' % p,
           '<clipPath id="%stile"><rect x="%g" y="%g" width="%g" height="%g"/></clipPath>' % (p, x0, z0, w, dd),
           "</defs>"]
    out.append('<ellipse cx="%g" cy="%g" rx="%g" ry="7" fill="#000" opacity=".5" filter="url(#%ssoft)"/>'
               % ((x0 + x1) / 2 + 8, y0 + th + 2, w / 2 + 6, p))
    out.append(poly([P(x1, y0, z0), P(x1, y0, z1), P(x1, y0 + th, z1), P(x1, y0 + th, z0)], "#2a221c"))
    t = y0
    for frac, c in zip((0.18, 0.24, 0.16, 0.22, 0.2), ("#5b4b3f", "#8a6a4e", "#3d3630", "#6e5a4a", "#4a3f3a")):
        hh = th * frac
        out.append(poly([P(x0, t, z0), P(x1, t, z0), P(x1, t + hh, z0), P(x0, t + hh, z0)], c))
        t += hh
    out.append(poly([P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], "#1c1713"))
    m = []
    grid = "".join("M%g %gL%g %g" % (u, z0, u, z1) for u in range(int(x0), int(x1) + 1, 8))
    grid += "".join("M%g %gL%g %g" % (x0, z, x1, z) for z in range(int(z0), int(z1) + 1, 6))
    m.append('<path d="%s" stroke="#a07a52" stroke-opacity=".2" stroke-width=".6" vector-effect="non-scaling-stroke" fill="none"/>' % grid)
    for k, L in enumerate((0.07, 0.17, 0.29, 0.42, 0.56, 0.7, 0.84)):
        d = contour_d(x0, w, z0, dd, 0, L, HILLS, res=1.6, flat=True)
        m.append('<path class="ha-contour" style="--k:%d" pathLength="1" d="%s" fill="none" stroke="url(#%stide)" '
                 'stroke-width="1.1" vector-effect="non-scaling-stroke" stroke-linecap="round"/>' % (k, d, p))
    parcel = [(x0 + w * a, z0 + dd * b) for a, b in ((0.5, 0.1), (0.78, 0.14), (0.74, 0.42), (0.52, 0.38))]
    m.append('<polygon class="ha-parcel" points="%s" fill="#8c9a5a" fill-opacity=".07" stroke="#8c9a5a" stroke-width="1" '
             'stroke-dasharray="4 3" vector-effect="non-scaling-stroke"/>' % _pts(parcel))
    m.append('<g clip-path="url(#%stile)"><rect class="ha-scan" x="%g" y="%g" width="16" height="%g" fill="url(#%sscan)"/></g>'
             % (p, x0 - 16, z0, dd, p))
    out.append(_map_group(y0, "".join(m)))
    for i, g in enumerate(reversed(MARK64)):
        out.append('<g class="ha-slab" style="--i:%d">%s</g>' % (i, f_body("dark", geom=[g], p=p)))
    for i, (a, b, label) in enumerate(PINS):
        bx, by = P(x0 + w * a, y0, z0 + dd * b)
        top = by - 12 - 3 * i
        out.append('<g class="ha-pin" style="--i:%d"><line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#ddb15a" '
                   'stroke-width=".35"/><circle cx="%.2f" cy="%.2f" r="1.1" fill="#ddb15a"/><circle cx="%.2f" cy="%.2f" '
                   'r=".9" fill="none" stroke="#ddb15a" stroke-width=".3" class="ha-ping"/><text x="%.2f" y="%.2f" '
                   'font-size="2.6" fill="#f2dca8" font-family="Space Grotesk,system-ui,sans-serif" font-weight="600" '
                   'letter-spacing=".05">%s</text></g>'
                   % (i, bx, by, bx, top, bx, top, bx, by, bx + 1.8, top + 0.9, label))
    out.append("</svg>")
    return "".join(out)


# ---------- the contour field behind page heroes ----------
FIELD_HILLS = [(0.12, 0.25, 0.14, 0.3, 1.0), (0.38, 0.7, 0.2, 0.35, 0.8), (0.66, 0.28, 0.18, 0.4, 1.0),
               (0.9, 0.72, 0.12, 0.3, 0.7), (0.52, 0.05, 0.1, 0.15, 0.5), (0.8, 0.95, 0.15, 0.2, 0.45)]


def contour_field(w=1600, h=900):
    levels = [0.06 + 0.085 * k for k in range(11)]
    d = "".join(contour_d(0, w, 0, h, 0, L, FIELD_HILLS, res=0.09, flat=True) for L in levels)
    index = "".join(contour_d(0, w, 0, h, 0, L, FIELD_HILLS, res=0.09, flat=True) for L in levels[1::3])
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" preserveAspectRatio="xMidYMid slice">'
            '<path d="%s" fill="none" stroke="#a07a52" stroke-opacity=".16" stroke-width="1.2"/>'
            '<path d="%s" fill="none" stroke="#8c9a5a" stroke-opacity=".22" stroke-width="2"/></svg>\n') % (w, h, w, h, d, index)


# ---------- division cards ----------
def _iso_box(x, y, z, w, h, d, top, front, side, extra=""):
    """A box with its front face at depth z: width w (x), height h (y down), depth d."""
    fr = [P(x, y, z), P(x + w, y, z), P(x + w, y + h, z), P(x, y + h, z)]
    tp = [P(x, y, z), P(x + w, y, z), P(x + w, y, z + d), P(x, y, z + d)]
    sd = [P(x + w, y, z), P(x + w, y, z + d), P(x + w, y + h, z + d), P(x + w, y + h, z)]
    return poly(sd, side) + poly(tp, top, extra) + poly(fr, front)


def _tile(p, x0, x1, y0, z0, z1, th, hills, levels, top="#1c1713"):
    w, dd = x1 - x0, z1 - z0
    s = [poly([P(x1, y0, z0), P(x1, y0, z1), P(x1, y0 + th, z1), P(x1, y0 + th, z0)], "#2a221c")]
    t = y0
    for frac, c in zip((0.3, 0.4, 0.3), ("#5b4b3f", "#8a6a4e", "#3d3630")):
        s.append(poly([P(x0, t, z0), P(x1, t, z0), P(x1, t + th * frac, z0), P(x0, t + th * frac, z0)], c))
        t += th * frac
    s.append(poly([P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], top))
    d = "".join(contour_d(x0, w, z0, dd, 0, L, hills, res=2.2, flat=True) for L in levels)
    s.append(_map_group(y0, '<path d="%s" fill="none" stroke="url(#%stide)" stroke-width=".9" '
                            'vector-effect="non-scaling-stroke"/>' % (d, p)))
    return "".join(s)


def division_art(kind):
    p = "d" + kind[:2]
    box = {"slipcurve": "16 8 86 44", "consulting": "8 18 98 46", "learning": "14 -2 84 50",
           "interactive": "8 -6 98 58"}[kind]
    head = ('<svg class="div-art div-%s" viewBox="%s" aria-hidden="true" focusable="false"><defs>%s</defs>'
            % (kind, box, defs(p, "dark")))
    hills = [(0.3, 0.4, 0.22, 0.4, 1.0), (0.72, 0.6, 0.2, 0.35, 0.8)]
    if kind == "slipcurve":
        # Three planes (terrain, drawing grid, schedule) that spread apart on hover.
        body = []
        layers = (("#1c1713", contour_d(0, 60, 0, 22, 0, 0.3, hills, res=2, flat=True)
                   + contour_d(0, 60, 0, 22, 0, 0.6, hills, res=2, flat=True)),
                  ("#241d18", "".join("M%d 0L%d 22" % (u, u) for u in range(0, 61, 6))
                   + "".join("M0 %dL60 %d" % (z, z) for z in range(0, 23, 5))),
                  ("#2f261f", ""))
        for i, (fill, inner) in enumerate(layers):
            y = 46 - i * 12
            plate = poly([P(22, y, 0), P(82, y, 0), P(82, y, 22), P(22, y, 22)], fill,
                         ' fill-opacity=".92" stroke="#8d989c" stroke-opacity=".5" stroke-width=".3"')
            lines = ""
            if inner:
                lines = _map_group(y, '<g transform="translate(22 0)"><path d="%s" fill="none" stroke="%s" stroke-width=".8" '
                                      'vector-effect="non-scaling-stroke" stroke-opacity=".7"/></g>'
                                   % (inner, ("url(#%stide)" % p) if i == 0 else "#c98d3a"))
            bars = ""
            if i == 2:
                bars = _map_group(y, "".join('<rect class="sc-bar" style="--k:%d" x="%g" y="%g" width="%g" height="2.6" rx="1" fill="%s"/>'
                                             % (k, 26 + a, 3 + 5 * k, b, c) for k, (a, b, c) in enumerate(
                                                 ((0, 18, "url(#%siron)" % p), (14, 22, "#8c9a5a"), (30, 20, "#8d989c")))))
            body.append('<g class="sc-plane" style="--i:%d">%s%s%s</g>' % (i, plate, lines, bars))
        return head + "".join(body) + "</svg>"
    if kind == "consulting":
        s = _tile(p, 16, 86, 44, -4, 26, 4, hills, (0.15, 0.35, 0.55, 0.75))
        parcel = [(42, 2), (64, 4), (62, 16), (40, 14)]
        s += _map_group(44, '<polygon class="cn-parcel" points="%s" fill="#8c9a5a" fill-opacity=".12" stroke="#8c9a5a" '
                            'stroke-width="1" stroke-dasharray="3 2" vector-effect="non-scaling-stroke"/>' % _pts(parcel))
        px, py = P(53, 44, 9)
        s += ('<ellipse class="cn-ring" cx="%.2f" cy="%.2f" rx="5" ry="1.8" fill="none" stroke="#ddb15a" stroke-width=".5"/>'
              '<g class="cn-pin"><path d="M%.2f %.2fc-3.6-5.2-5.2-7.6-5.2-10a5.2 5.2 0 0 1 10.4 0c0 2.4-1.6 4.8-5.2 10z" '
              'fill="url(#%siron)"/><circle cx="%.2f" cy="%.2f" r="1.8" fill="#15110e"/></g>'
              % (px, py, px, py, p, px, py - 10))
        return head + s + "</svg>"
    if kind == "learning":
        stone = _iso_box(20, 36, 0, 56, 10, 18, "#e6e1d6", "#cfc8bb", "#8f897f")
        bed = "".join('<polyline points="%s" fill="none" stroke="#a49d91" stroke-width=".3"/>'
                      % _pts([(20 + t * 3.5, 36 + k * 3.2 + 0.35 * math.sin(t * 1.3 + k)) for t in range(17)]) for k in (1, 2))
        ruler = _iso_box(26, 31, 4, 44, 5, 7, "url(#%sirontop)" % p, "url(#%siron)" % p, "#4a1f12")
        ticks = "".join('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f"/>'
                        % (P(26 + t, 31, 4) + P(26 + t, 31 + (2 if t % 10 == 0 else 1.1), 4)) for t in range(2, 44, 2))
        tri = [P(34, 24, 6), P(58, 24, 6), P(34, 6, 6)]
        s = (stone + bed + ruler + '<g stroke="#fff" stroke-opacity=".4" stroke-width=".3">%s</g>' % ticks
             + '<polygon class="ln-tri" pathLength="1" points="%s" fill="#8c9a5a" fill-opacity=".08" stroke="#8c9a5a" '
               'stroke-width=".7" stroke-linejoin="round"/>' % _pts(tri)
             + '<rect x="%.2f" y="%.2f" width="2.4" height="2.4" fill="none" stroke="#8c9a5a" stroke-width=".4"/>'
             % (tri[0][0], tri[0][1] - 2.4))
        return head + s + "</svg>"
    if kind == "interactive":
        s = _tile(p, 14, 88, 46, -4, 24, 4, hills, (0.2, 0.45, 0.7), top="#120f0c")
        glow = poly([P(46, 22, 6), P(58, 22, 6), P(58, 46, 6), P(46, 46, 6)], "url(#%siron)" % p, ' class="ix-door"')
        gate = (_iso_box(40, 22, 6, 6, 24, 6, "#9a948a", "#7e786f", "#57524b")
                + _iso_box(58, 22, 6, 6, 24, 6, "#9a948a", "#7e786f", "#57524b")
                + _iso_box(38, 17, 6, 28, 5, 6, "#b3ada2", "#8f897f", "#5f5a53"))
        flame = '<path class="ix-flame" d="M%.2f %.2fc-1.4-2-1.6-3.6 0-6c1.6 2.4 1.4 4 0 6z" fill="#ddb15a"/>' % P(36, 30, 4)
        rain = "".join('<line class="ix-rain" style="--i:%d" x1="%d" y1="%d" x2="%d" y2="%d"/>'
                       % (k, 10 + k * 9, -6 - (k * 7) % 12, 8 + k * 9, 0 - (k * 7) % 12) for k in range(12))
        snow = "".join('<circle class="ix-snow" style="--i:%d" cx="%d" cy="%d" r=".7"/>' % (k, 12 + k * 9, -4 - (k * 5) % 10)
                       for k in range(12))
        s += glow + gate + flame + '<g class="ix-wx">%s%s</g>' % (rain, snow)
        return head + s + "</svg>"
    raise ValueError(kind)
