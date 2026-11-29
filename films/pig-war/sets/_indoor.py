"""Shared helpers for the interior sets (cabin, study) and the map insert.

Structural sizes (plank widths, wallpaper repeats) are kept in WORLD units even
though kit.tex scales spacings by the pen: we divide by d.pen before calling it,
so a wide shot and a close-up show the same planks. Small marks (grain ticks,
foxing, wave ticks) stay screen-sized on purpose (level of detail).
"""
import numpy as np
from kit import ink as K
from kit import tex
from kit.palette import P
from kit.ink import INK, FINE, FINE_A


def rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def area(poly):
    p = np.asarray(poly, float)
    return 0.5 * abs(np.dot(p[:, 0], np.roll(p[:, 1], 1)) - np.dot(p[:, 1], np.roll(p[:, 0], 1)))


def winding(poly):
    p = np.asarray(poly, float)
    return np.sign(np.sum((np.roll(p[:, 0], -1) - p[:, 0]) * (np.roll(p[:, 1], -1) + p[:, 1])))


def path_with_holes(outer, holes):
    """Nonzero-rule path: outer one way, holes the other way, so holes stay open."""
    o = np.asarray(outer, float)
    s = K.poly_d(o)
    wo = winding(o)
    for h in holes:
        h = np.asarray(h, float)
        if winding(h) == wo:
            h = h[::-1]
        s += K.poly_d(h)
    return s


def planks(d, key, poly, width, ang=0.0, w=2.0, grain=1.5, knots=0.08, seam_color=INK):
    """World-constant plank widths (see module doc)."""
    tex.planks(d, key, poly, width=width / d.pen, ang=ang, w=w, grain=grain, knots=knots, seam_color=seam_color)


def density_points(d, key, poly, per_10k_px):
    """Scatter points with a constant density in SCREEN pixels."""
    a_screen = area(poly) / (d.pen ** 2)
    n = int(a_screen / 10000.0 * per_10k_px)
    n = min(n, 2500)
    if n <= 0:
        return np.zeros((0, 2))
    return tex.scatter(d.r(key, 'dens'), poly, n)


def wave_field(d, key, poly, per_10k_px=2.2, length=14, w=1.5, color=INK, alpha=0.45):
    r = d.r(key, 'wave')
    pts = density_points(d, key, poly, per_10k_px)
    for i, (x, y) in enumerate(pts):
        L = length * d.pen * r.uniform(0.6, 1.4)
        d.ink([(x - L / 2, y), (x, y - L * 0.14), (x + L / 2, y)], (key, i), w=w, color=color, alpha=alpha,
              taper=(0.5, 0.5), swell=0.2, wobble=0)


def stars(d, key, poly, per_10k_px=0.5, color=None):
    color = color or P.cream
    r = d.r(key, 'stars')
    for i, (x, y) in enumerate(density_points(d, key, poly, per_10k_px)):
        s = r.uniform(1.0, 2.6) * d.pen
        if r.uniform() < 0.12:
            d.glint(x, y, s * 3.2, (key, 'g', i), color=color, alpha=0.9)
        else:
            d.dot(x, y, s, color, (key, i), alpha=r.uniform(0.55, 0.95), n=6)


def moon(d, key, x, y, rad, halo=True):
    """Pale lilac moon with a soft halo made of a few flat translucent discs."""
    if halo:
        for k, (m, a) in enumerate(((3.4, 0.10), (2.6, 0.13), (1.95, 0.18), (1.45, 0.26))):
            d.fill(K.ellipse_pts(x, y, rad * m, rad * m, 0, 40), P.lilac, (key, 'halo', k), alpha=a, jitter=0.8)
    d.fill(K.ellipse_pts(x, y, rad, rad, 0, 40), P.lilac, (key, 'disc'), jitter=0.4)
    # a couple of maria in lilac_d, flat
    d.fill(K.ellipse_pts(x - rad * 0.25, y - rad * 0.15, rad * 0.32, rad * 0.24, 0.4, 14), P.lilac_d,
           (key, 'mare1'), alpha=0.8)
    d.fill(K.ellipse_pts(x + rad * 0.3, y + rad * 0.25, rad * 0.22, rad * 0.18, -0.3, 12), P.lilac_d,
           (key, 'mare2'), alpha=0.7)
    d.outline(K.ellipse_pts(x, y, rad, rad, 0, 40), (key, 'ink'), w=2.4, breaks=3, gap=0.05)


def bar(d, key, x0, y0, x1, y1, fill, w=3.0, jitter=0.6, alpha=1.0):
    q = rect(x0, y0, x1, y1)
    d.fill(q, fill, (key, 'f'), jitter=jitter, smooth=False, alpha=alpha)
    d.outline(q, (key, 'o'), w=w, breaks=2, smooth=False, gap=0.02)
    return q


def quad(d, key, pts, fill, w=3.0, jitter=0.6, breaks=2, alpha=1.0):
    q = np.asarray(pts, float)
    d.fill(q, fill, (key, 'f'), jitter=jitter, smooth=False, alpha=alpha)
    if w > 0:
        d.outline(q, (key, 'o'), w=w, breaks=breaks, smooth=False, gap=0.02)
    return q


def line(d, key, pts, w=2.4, color=INK, alpha=1.0, taper=(0.15, 0.15), wobble=0.35):
    d.ink(np.asarray(pts, float), key, w=w, color=color, alpha=alpha, smooth=False, taper=taper, wobble=wobble)


def glass_streaks(d, key, pane, color=None, alpha=0.22):
    """Two thin diagonal reflection streaks across a window pane."""
    color = color or P.lilac
    p = np.asarray(pane, float)
    x0, y0 = p.min(0)
    x1, y1 = p.max(0)
    w = x1 - x0
    h = y1 - y0
    for k, (u, t) in enumerate(((0.25, 0.16), (0.55, 0.07))):
        a = np.array([(x0 + w * u, y1 - h * 0.05), (x0 + w * (u + t), y1 - h * 0.05),
                      (x0 + w * (u + t + 0.35), y0 + h * 0.05), (x0 + w * (u + 0.35), y0 + h * 0.05)])
        a[:, 0] = np.clip(a[:, 0], x0, x1)
        d.begin_clip(p, (key, 'clip', k), jitter=0.0, smooth=False)
        d.fill(a, color, (key, 's', k), alpha=alpha, jitter=0.3, smooth=False)
        d.end()


# ----------------------------------------------------------------------- stroke lettering (map)
_GLYPHS = {
    'H': [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, 0.5), (1, 0.5)]],
    'A': [[(0, 1), (0.5, 0), (1, 1)], [(0.22, 0.62), (0.78, 0.62)]],
    'R': [[(0, 1), (0, 0), (0.68, 0), (0.92, 0.14), (0.92, 0.36), (0.68, 0.5), (0, 0.5)], [(0.42, 0.5), (1, 1)]],
    'O': 'ellipse',
    'S': [[(0.92, 0.14), (0.62, 0.0), (0.22, 0.04), (0.06, 0.24), (0.3, 0.46), (0.7, 0.56), (0.94, 0.76),
           (0.8, 0.96), (0.4, 1.0), (0.06, 0.86)]],
    'T': [[(0, 0), (1, 0)], [(0.5, 0), (0.5, 1)]],
    'I': [[(0.5, 0), (0.5, 1)]],
    'N': [[(0, 1), (0, 0), (1, 1), (1, 0)]],
    'J': [[(0.78, 0), (0.78, 0.74), (0.58, 0.98), (0.26, 0.98), (0.06, 0.8)]],
    'U': [[(0, 0), (0, 0.7), (0.2, 0.97), (0.5, 1.0), (0.8, 0.97), (1, 0.7), (1, 0)]],
    'E': [[(1, 0), (0, 0), (0, 1), (1, 1)], [(0, 0.5), (0.72, 0.5)]],
    'C': [[(0.95, 0.18), (0.7, 0.0), (0.3, 0.02), (0.04, 0.3), (0.04, 0.7), (0.3, 0.98), (0.7, 1.0), (0.95, 0.82)]],
    'D': [[(0, 0), (0, 1), (0.55, 1), (0.92, 0.75), (0.98, 0.5), (0.92, 0.25), (0.55, 0), (0, 0)]],
    'G': [[(0.95, 0.18), (0.7, 0.0), (0.3, 0.02), (0.04, 0.3), (0.04, 0.7), (0.3, 0.98), (0.7, 1.0), (0.95, 0.8),
           (0.95, 0.55), (0.6, 0.55)]],
    'V': [[(0, 0), (0.5, 1), (1, 0)]],
    '.': 'dot',
    ' ': [],
}
_WIDTH = {'I': 0.35, ' ': 0.55, '.': 0.3, 'J': 0.8}


def letters(d, key, text, x, y, h, ang=0.0, w=1.8, color=INK, alpha=0.95, track=0.32, slant=0.12):
    """Hand-lettered capitals along a baseline from (x, y) at angle ang (radians)."""
    ca, sa = np.cos(ang), np.sin(ang)
    cx = 0.0
    out = []
    for i, ch in enumerate(text.upper()):
        g = _GLYPHS.get(ch, [])
        gw = _WIDTH.get(ch, 0.72) * h
        if g == 'ellipse':
            e = K.ellipse_pts(0.5, 0.5, 0.5, 0.5, 0, 18)
            strokes = [np.vstack([e, e[:1]])]
        elif g == 'dot':
            strokes = []
            px, py = cx + gw * 0.5, h * 0.92
            X = x + px * ca - (py - h) * sa
            Y = y + px * sa + (py - h) * ca
            d.dot(X, Y, max(w * 0.9, 1.4) * d.pen, color, (key, 'dot', i), alpha=alpha)
        else:
            strokes = [np.asarray(s, float) for s in g]
        for j, s in enumerate(strokes):
            s = np.asarray(s, float)
            lx = cx + (s[:, 0] * (gw / h if ch not in ('I',) else 1.0)) * h * (0.72 if ch not in ('I', 'J') else 1.0)
            if ch == 'I':
                lx = cx + s[:, 0] * gw
            elif ch == 'J':
                lx = cx + s[:, 0] * gw
            else:
                lx = cx + s[:, 0] * gw
            ly = s[:, 1] * h
            lx = lx + (h - ly) * slant
            # local (lx, ly) with ly measured down from the cap line; baseline at ly = h
            X = x + lx * ca - (ly - h) * sa
            Y = y + lx * sa + (ly - h) * ca
            d.ink(np.c_[X, Y], (key, i, j), w=w, color=color, alpha=alpha, smooth=len(s) > 2, taper=(0.25, 0.3),
                  swell=0.25, wobble=0.1, jitter=0.06)
        cx += gw + track * h
    return cx
