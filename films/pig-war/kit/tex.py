"""Small-scale texture marks, all through the ink function.

Work small: pores and ticks on skin, bristles for stubble, rows of short dashes
for fur / wool / knits / straw, plaid, brocade scrolls, medallions, stone courses
with branching cracks, plank seams with grain marks. No long hatch strokes.
"""
import numpy as np
from . import ink as K
from .ink import INK, FINE, FINE_A


def inside(P, poly):
    """Vectorised even-odd point-in-polygon."""
    P = np.asarray(P, float)
    poly = np.asarray(poly, float)
    x, y = P[:, 0][:, None], P[:, 1][:, None]
    x0, y0 = poly[:, 0][None, :], poly[:, 1][None, :]
    x1, y1 = np.roll(poly[:, 0], -1)[None, :], np.roll(poly[:, 1], -1)[None, :]
    cond = ((y0 > y) != (y1 > y))
    xin = (x1 - x0) * (y - y0) / np.where(y1 - y0 == 0, 1e-9, y1 - y0) + x0
    return (cond & (x < xin)).sum(axis=1) % 2 == 1


def scatter(r, poly, n, margin=0.0):
    poly = np.asarray(poly, float)
    lo, hi = poly.min(0), poly.max(0)
    out = []
    tries = 0
    while len(out) < n and tries < 30:
        tries += 1
        c = r.uniform(lo, hi, size=(n * 3, 2))
        ok = inside(c, poly)
        out.extend(c[ok].tolist())
    return np.array(out[:n]) if out else np.zeros((0, 2))


def ticks(d, key, poly, n, length=6, ang=-0.9, ang_jit=0.5, w=1.4, color=FINE, alpha=FINE_A, curve=0.25):
    if d.lod <= 0:
        n = n // 3
    r = d.r(key, 'ticks')
    P = scatter(r, poly, n)
    for i, (x, y) in enumerate(P):
        a = ang + r.uniform(-ang_jit, ang_jit)
        L = length * d.pen * r.uniform(0.6, 1.25)
        dx, dy = np.cos(a) * L, np.sin(a) * L
        mx, my = x + dx / 2 - dy * curve * r.uniform(-1, 1), y + dy / 2 + dx * curve * r.uniform(-1, 1)
        d.ink([(x, y), (mx, my), (x + dx, y + dy)], (key, i), w=w, color=color, alpha=alpha,
              taper=(0.6, 0.6), swell=0.2, wobble=0.05, jitter=0.05)


def pores(d, key, poly, n, rad=0.9, color=FINE, alpha=0.42):
    if d.lod < 2:
        return
    r = d.r(key, 'pores')
    for i, (x, y) in enumerate(scatter(r, poly, n)):
        d.dot(x, y, rad * d.pen * r.uniform(0.6, 1.3), color, (key, i), alpha=alpha * r.uniform(0.7, 1.1), n=6)


def stubble(d, key, poly, n, color=INK, alpha=0.55, size=1.0):
    """Bristles: tiny short dark ticks pointing down/out."""
    r = d.r(key, 'stubble')
    for i, (x, y) in enumerate(scatter(r, poly, n if d.lod >= 1 else n // 3)):
        a = np.pi / 2 + r.uniform(-0.6, 0.6)
        L = r.uniform(1.6, 3.2) * d.pen * size
        d.ink([(x, y), (x + np.cos(a) * L, y + np.sin(a) * L)], (key, i), w=1.1 * size, color=color,
              alpha=alpha, taper=(0.2, 0.7), swell=0.1, wobble=0, jitter=0.03, smooth=False)


def dash_rows(d, key, poly, spacing=7, dash=5, ang=0.0, w=1.3, color=FINE, alpha=0.7, stagger=0.5,
              row_ang=None, jit=0.25, clip=True, lod_skip=True):
    """Rows of short dashes (fur, wool, knit, straw, grass) clipped to poly."""
    if d.lod <= 0 and lod_skip:
        spacing *= 1.8
    r = d.r(key, 'dashrows')
    poly = np.asarray(poly, float)
    lo, hi = poly.min(0), poly.max(0)
    sp = spacing * d.pen
    ra = ang if row_ang is None else row_ang
    c, s = np.cos(ra), np.sin(ra)
    # iterate in a rotated grid big enough to cover the bbox
    cen = (lo + hi) / 2
    R = np.hypot(*(hi - lo)) / 2 + sp
    rows = np.arange(-R, R, sp)
    pts = []
    for j, v in enumerate(rows):
        off = (stagger * sp) if j % 2 else 0
        us = np.arange(-R + off, R, sp * 1.15)
        for u in us:
            x = cen[0] + u * c - v * s + r.uniform(-jit, jit) * sp
            y = cen[1] + u * s + v * c + r.uniform(-jit, jit) * sp
            pts.append((x, y))
    pts = np.array(pts)
    if len(pts) == 0:
        return
    ok = inside(pts, poly)
    pts = pts[ok]
    if clip:
        d.begin_clip(poly, (key, 'clip'), jitter=0.0, smooth=False)
    for i, (x, y) in enumerate(pts):
        a = ang + r.uniform(-0.25, 0.25)
        L = dash * d.pen * r.uniform(0.75, 1.2)
        dx, dy = np.cos(a) * L / 2, np.sin(a) * L / 2
        d.ink([(x - dx, y - dy), (x + dx, y + dy)], (key, i), w=w, color=color, alpha=alpha,
              taper=(0.5, 0.5), swell=0.15, wobble=0, jitter=0.04, smooth=False)
    if clip:
        d.end()


def barbed(d, key, pts, color, spike=6.0, every=7.0, outward=True, ink_w=2.2, ink_color=INK,
           jitter=0.5, skip=None, inner_ticks=0, spike_side=None):
    """A solid or pale hair mass whose edge breaks into barbs (beards, moustaches,
    whiskers, brows). Barbs alternate long/short and lean along the contour."""
    r = d.r(key, 'barbed')
    P = K.blob(pts, d.pen, r, jitter=jitter)
    C, s, L = K.resample(P, every * d.pen, closed=True)
    N = K.normals(C, True)
    out = []
    n = len(C)
    for i in range(n):
        p = C[i]
        q = C[(i + 1) % n]
        if spike_side is not None and not spike_side(p):
            out.append(p)
            continue
        ln = spike * d.pen * r.uniform(0.45, 1.25) * (1.0 if i % 2 == 0 else 0.55)
        nrm = N[i] if outward else -N[i]
        tip = (p + q) / 2 + nrm * ln + (q - p) * r.uniform(0.15, 0.6)
        out.append(p)
        out.append(tip)
    B = np.array(out)
    d.fill_exact(B, color)
    if ink_w > 0:
        d.ink(np.vstack([B, B[:1]]), (key, 'edge'), w=ink_w, color=ink_color, smooth=False,
              taper=(0.0, 0.0), swell=0.25, closed=True, jitter=0.05)
    for i in range(inner_ticks):
        pass
    return B


def strands(d, key, poly, n, length=10, ang=1.4, w=1.2, color=INK, alpha=0.55):
    """A few hair strands inside a hair mass."""
    ticks(d, key, poly, n, length=length, ang=ang, ang_jit=0.25, w=w, color=color, alpha=alpha, curve=0.35)


def plaid(d, key, poly, colors, spacing=26, band=7, ang=0.08, line_color=FINE, alpha=0.38):
    """Woven plaid: translucent bands both ways + thin over-check lines."""
    poly = np.asarray(poly, float)
    lo, hi = poly.min(0), poly.max(0)
    cen = (lo + hi) / 2
    R = np.hypot(*(hi - lo)) / 2 + spacing * 2
    sp = spacing * d.pen
    bw = band * d.pen
    d.begin_clip(poly, (key, 'clip'), jitter=0.0, smooth=False)
    for axis in (0, 1):
        a = ang + axis * np.pi / 2
        c, s = np.cos(a), np.sin(a)
        for j, v in enumerate(np.arange(-R, R, sp)):
            col = colors[j % len(colors)]
            p0 = cen + np.array([-R * c - v * s, -R * s + v * c])
            p1 = cen + np.array([R * c - v * s, R * s + v * c])
            nrm = np.array([-s, c]) * bw / 2
            quad = np.array([p0 + nrm, p1 + nrm, p1 - nrm, p0 - nrm])
            d.fill(quad, col, (key, axis, j), alpha=alpha, jitter=0.6, smooth=False, step=6)
            if d.lod >= 1:
                d.fine([p0 + nrm * 1.9, p1 + nrm * 1.9], (key, 'l', axis, j), w=0.9, alpha=0.5,
                       taper=(0.02, 0.02))
    d.end()


def scrolls(d, key, poly, spacing=34, color=FINE, w=1.4, alpha=0.75, size=1.0):
    """Brocade scroll motif: paired C-curls on a staggered grid."""
    poly = np.asarray(poly, float)
    lo, hi = poly.min(0), poly.max(0)
    sp = spacing * d.pen
    d.begin_clip(poly, (key, 'clip'), jitter=0.0, smooth=False)
    j = 0
    for row, y in enumerate(np.arange(lo[1] - sp, hi[1] + sp, sp * 0.8)):
        for x in np.arange(lo[0] - sp + (sp / 2 if row % 2 else 0), hi[0] + sp, sp):
            j += 1
            sz = sp * 0.32 * size
            for sgn in (-1, 1):
                th = np.linspace(0, 1.6 * np.pi, 9)
                rr = sz * (1 - th / (2.4 * np.pi))
                cx = x + sgn * sz * 0.55
                px = cx - sgn * rr * np.cos(th)
                py = y - rr * np.sin(th) * 0.9
                d.ink(np.c_[px, py], (key, j, sgn), w=w, color=color, alpha=alpha, taper=(0.3, 0.6),
                      swell=0.3)
            d.dot(x, y + sz * 0.5, 1.4 * d.pen, color, (key, 'dt', j), alpha=alpha)
    d.end()


def medallions(d, key, poly, spacing=40, color=FINE, fill=None, w=1.3, alpha=0.75, petals=8):
    poly = np.asarray(poly, float)
    lo, hi = poly.min(0), poly.max(0)
    sp = spacing * d.pen
    d.begin_clip(poly, (key, 'clip'), jitter=0.0, smooth=False)
    j = 0
    for row, y in enumerate(np.arange(lo[1] - sp, hi[1] + sp, sp * 0.86)):
        for x in np.arange(lo[0] - sp + (sp / 2 if row % 2 else 0), hi[0] + sp, sp):
            j += 1
            rad = sp * 0.26
            if fill:
                d.fill(K.ellipse_pts(x, y, rad, rad, 0, 14), fill, (key, 'f', j), alpha=0.85)
            d.ink(np.vstack([K.ellipse_pts(x, y, rad, rad, 0, 16), K.ellipse_pts(x, y, rad, rad, 0, 16)[:1]]),
                  (key, 'o', j), w=w, color=color, alpha=alpha, taper=(0.1, 0.1))
            for k in range(petals):
                a = 2 * np.pi * k / petals
                p0 = (x + np.cos(a) * rad * 0.35, y + np.sin(a) * rad * 0.35)
                p1 = (x + np.cos(a) * rad * 0.8, y + np.sin(a) * rad * 0.8)
                d.ink([p0, p1], (key, 'p', j, k), w=w * 0.9, color=color, alpha=alpha, taper=(0.4, 0.6),
                      smooth=False)
    d.end()


def crack(d, key, start, ang, length, w=1.6, color=INK, alpha=0.85, branch=0.35, depth=0):
    r = d.r(key, 'crack', depth)
    pts = [np.array(start, float)]
    a = ang
    seg = max(4.0, length / 6) * d.pen
    L = 0
    while L < length * d.pen:
        a += r.uniform(-0.55, 0.55)
        pts.append(pts[-1] + seg * np.array([np.cos(a), np.sin(a)]) * r.uniform(0.6, 1.2))
        L += seg
        if depth < 2 and r.uniform() < branch * 0.35:
            crack(d, (key, len(pts)), pts[-1], a + r.choice([-1, 1]) * r.uniform(0.5, 1.1),
                  length * 0.4, w * 0.7, color, alpha, branch * 0.6, depth + 1)
    d.ink(np.array(pts), (key, 'c'), w=w, color=color, alpha=alpha, taper=(0.15, 0.9), swell=0.3,
          smooth=False, wobble=0.1)


def masonry(d, key, rect, course=34, stone=(46, 90), mortar='#00000000', light=None, shade=None,
            w=2.0, crack_p=0.25, ticks_n=2, color=INK):
    """Stone courses with offset joints, rounded jittered blocks, branching cracks."""
    x0, y0, x1, y1 = rect
    r = d.r(key, 'masonry')
    j = 0
    y = y0
    row = 0
    while y < y1:
        h = course * d.pen * r.uniform(0.8, 1.15)
        x = x0 - r.uniform(0, stone[1]) * d.pen
        while x < x1:
            sw = r.uniform(*stone) * d.pen
            pad = 1.6 * d.pen
            q = [(x + pad, y + pad), (x + sw - pad, y + pad), (x + sw - pad, y + h - pad), (x + pad, y + h - pad)]
            j += 1
            if light is not None:
                d.fill(q, light if r.uniform() < 0.8 else shade, (key, 's', j), jitter=1.2, smooth=False)
            d.outline(q, (key, 'o', j), w=w * r.uniform(0.7, 1.1), color=color, breaks=2, smooth=False,
                      gap=0.06)
            if r.uniform() < crack_p:
                crack(d, (key, 'k', j), (x + sw * r.uniform(0.2, 0.8), y + pad), np.pi / 2 + r.uniform(-0.6, 0.6),
                      h / d.pen * 0.8, w=w * 0.6)
            for t in range(ticks_n):
                tx, ty = x + r.uniform(0.2, 0.8) * sw, y + r.uniform(0.25, 0.75) * h
                d.fine([(tx, ty), (tx + 4 * d.pen, ty - 2 * d.pen)], (key, 't', j, t), w=1.2)
            x += sw
        y += h
        row += 1


def planks(d, key, poly, width=30, ang=np.pi / 2, w=2.0, grain=3, knots=0.12, color=INK, seam_color=None):
    """Plank seams with little grain marks and the odd knot."""
    poly = np.asarray(poly, float)
    lo, hi = poly.min(0), poly.max(0)
    cen = (lo + hi) / 2
    R = np.hypot(*(hi - lo)) / 2 + width
    r = d.r(key, 'planks')
    c, s = np.cos(ang), np.sin(ang)
    sp = width * d.pen
    d.begin_clip(poly, (key, 'clip'), jitter=0.0, smooth=False)
    for j, v in enumerate(np.arange(-R, R, sp)):
        p0 = cen + np.array([-R * c - v * s, -R * s + v * c])
        p1 = cen + np.array([R * c - v * s, R * s + v * c])
        mid = (p0 + p1) / 2 + np.array([-s, c]) * r.uniform(-1, 1) * d.pen
        d.ink([p0, mid, p1], (key, 'seam', j), w=w, color=seam_color or color, taper=(0.02, 0.02),
              swell=0.25, wobble=0.6)
        # grain marks: short arcs along the plank
        for g in range(int(grain * R * 2 / (60 * d.pen))):
            u = r.uniform(-R, R)
            off = r.uniform(0.2, 0.8) * sp
            gx = cen[0] + u * c - (v + off) * s
            gy = cen[1] + u * s + (v + off) * c
            if not inside([(gx, gy)], poly)[0]:
                continue
            L = r.uniform(8, 20) * d.pen
            pts = [(gx - c * L / 2, gy - s * L / 2), (gx - s * 1.2 * d.pen, gy + c * 1.2 * d.pen),
                   (gx + c * L / 2, gy + s * L / 2)]
            d.fine(pts, (key, 'g', j, g), w=1.2)
            if r.uniform() < knots:
                kx, ky = gx + c * L * 0.8, gy + s * L * 0.8
                d.ink(np.vstack([K.ellipse_pts(kx, ky, 3.2 * d.pen, 1.8 * d.pen, ang, 10)] * 1),
                      (key, 'kn', j, g), w=1.0, color=FINE, alpha=FINE_A, closed=True)
    d.end()


def wave_ticks(d, key, poly, n, length=12, w=1.6, color=INK, alpha=0.5):
    """Water: short flat arcs."""
    r = d.r(key, 'waves')
    for i, (x, y) in enumerate(scatter(r, poly, n)):
        L = length * d.pen * r.uniform(0.6, 1.4)
        d.ink([(x - L / 2, y), (x, y - L * 0.12), (x + L / 2, y)], (key, i), w=w, color=color, alpha=alpha,
              taper=(0.5, 0.5), swell=0.2, wobble=0)


def hard_shadow(d, key, poly_clip, edge_p0, edge_p1, side_pt, color, alpha=1.0, extent=4000):
    """Two flat tones with a hard straight edge: fill the half-plane (beyond the
    line p0-p1, on the side of side_pt) clipped to poly_clip."""
    p0, p1 = np.array(edge_p0, float), np.array(edge_p1, float)
    dv = (p1 - p0) / max(np.hypot(*(p1 - p0)), 1e-9)
    nrm = np.array([-dv[1], dv[0]])
    if np.dot(np.array(side_pt) - p0, nrm) < 0:
        nrm = -nrm
    a = p0 - dv * extent
    b = p1 + dv * extent
    quad = np.array([a, b, b + nrm * extent, a + nrm * extent])
    d.begin_clip(poly_clip, (key, 'hs'), jitter=0.0, smooth=False)
    d.fill_exact(quad, color, alpha)
    d.end()
