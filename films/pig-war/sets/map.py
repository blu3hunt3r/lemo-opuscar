"""Insert: an old hand-inked chart of the San Juan Islands on cream paper, lying on
a dark mahogany table, day.

Approximate geography (simplified from real coastlines), north up: Vancouver
Island's Saanich shore on the left, the mainland and Fidalgo / Whidbey on the
right, the Olympic shore at the bottom, the San Juan Islands in between with San
Juan Island washed in ochre as the focus. Haro and Rosario straits carry a
periwinkle wash and wave ticks; coasts get ink plus water-lining. A hard diagonal
shadow crosses the top-left corner (two flat tones).

`border(d, which, progress)` inks a boundary as the shot runs:
  'haro'    the 1872 award line through Haro Strait (ink, dash-dot)
  'rosario' the British claim through Rosario Strait (dark red dashes)
"""
import numpy as np
from kit import ink as K
from kit import tex
from kit.palette import P
from kit.ink import INK, FINE, FINE_A
from sets._indoor import rect, planks, quad, line, letters, density_points

NAME = 'map'
LIGHTS = ('day',)
REF = (0.0, 0.0)
CHAR_SCALE = 0.7

LON_C, LAT_C = -123.02, 48.575
KY = 2000.0                         # world units per degree of latitude
KX = KY * np.cos(np.radians(48.6))  # per degree of longitude
ROT = np.radians(-1.6)              # the sheet lies a little crooked on the table


def ll(pts):
    a = np.asarray(pts, float)
    x = (a[:, 0] - LON_C) * KX
    y = -(a[:, 1] - LAT_C) * KY
    c, s = np.cos(ROT), np.sin(ROT)
    return np.c_[x * c - y * s, x * s + y * c]


def ll1(lon, lat):
    return tuple(ll([(lon, lat)])[0])


# ------------------------------------------------------------------ coastlines (lon, lat), simplified
VANCOUVER = [(-123.60, 48.76), (-123.47, 48.76), (-123.40, 48.69), (-123.395, 48.65), (-123.38, 48.62),
             (-123.36, 48.545), (-123.33, 48.50), (-123.28, 48.463), (-123.27, 48.452), (-123.30, 48.43),
             (-123.32, 48.41), (-123.35, 48.403), (-123.39, 48.41), (-123.41, 48.415), (-123.43, 48.425),
             (-123.48, 48.385), (-123.50, 48.36), (-123.60, 48.36)]
SALTSPRING = [(-123.60, 48.96), (-123.47, 48.93), (-123.42, 48.88), (-123.38, 48.83), (-123.41, 48.79),
              (-123.47, 48.775), (-123.60, 48.78)]
MAINLAND = [(-122.80, 49.12), (-122.78, 49.0), (-122.76, 48.96), (-122.78, 48.93), (-122.73, 48.88),
            (-122.72, 48.83), (-122.70, 48.80), (-122.66, 48.78), (-122.62, 48.76), (-122.60, 48.73),
            (-122.55, 48.74), (-122.50, 48.73), (-122.49, 48.68), (-122.50, 48.62), (-122.53, 48.58),
            (-122.57, 48.55), (-122.60, 48.52), (-122.64, 48.515), (-122.68, 48.50), (-122.67, 48.47),
            (-122.66, 48.44), (-122.645, 48.41), (-122.67, 48.39), (-122.70, 48.35), (-122.72, 48.30),
            (-122.75, 48.24), (-122.73, 48.18), (-122.68, 48.13), (-122.50, 48.13), (-122.30, 48.0),
            (-122.30, 49.12)]
OLYMPIC = [(-123.60, 48.15), (-123.43, 48.125), (-123.35, 48.12), (-123.15, 48.16), (-123.10, 48.185),
           (-123.12, 48.155), (-123.00, 48.11), (-122.90, 48.10), (-122.80, 48.12), (-122.76, 48.135),
           (-122.73, 48.10), (-122.70, 47.95), (-123.60, 47.95)]
SAN_JUAN = [(-123.155, 48.612), (-123.12, 48.617), (-123.09, 48.607), (-123.06, 48.590), (-123.03, 48.570),
            (-123.005, 48.553), (-123.010, 48.535), (-122.985, 48.520), (-122.995, 48.505), (-123.020, 48.490),
            (-122.985, 48.470), (-122.950, 48.457), (-122.975, 48.453), (-123.010, 48.463), (-123.050, 48.478),
            (-123.075, 48.482), (-123.110, 48.495), (-123.145, 48.512), (-123.160, 48.530), (-123.165, 48.552),
            (-123.175, 48.575), (-123.160, 48.590), (-123.170, 48.600)]
ORCAS = [(-122.977, 48.712), (-122.94, 48.706), (-122.906, 48.697), (-122.885, 48.700), (-122.85, 48.705),
         (-122.80, 48.69), (-122.745, 48.66), (-122.77, 48.63), (-122.83, 48.605), (-122.845, 48.62),
         (-122.875, 48.645), (-122.89, 48.675), (-122.905, 48.688), (-122.915, 48.67), (-122.905, 48.63),
         (-122.91, 48.615), (-122.95, 48.61), (-122.97, 48.625), (-123.00, 48.615), (-123.03, 48.63),
         (-123.04, 48.66), (-123.02, 48.69)]
LOPEZ = [(-122.90, 48.565), (-122.86, 48.555), (-122.835, 48.52), (-122.82, 48.49), (-122.80, 48.46),
         (-122.80, 48.43), (-122.83, 48.425), (-122.87, 48.43), (-122.90, 48.445), (-122.92, 48.46),
         (-122.925, 48.49), (-122.93, 48.52), (-122.92, 48.55)]
SHAW = [(-123.0, 48.585), (-122.95, 48.595), (-122.92, 48.585), (-122.93, 48.56), (-122.97, 48.555), (-123.0, 48.565)]
SMALL = {
    'sidney': [(-123.33, 48.65), (-123.31, 48.652), (-123.29, 48.62), (-123.30, 48.60), (-123.32, 48.61)],
    'james': [(-123.36, 48.615), (-123.345, 48.612), (-123.35, 48.595), (-123.362, 48.6)],
    'pender': [(-123.34, 48.81), (-123.27, 48.82), (-123.22, 48.79), (-123.26, 48.75), (-123.32, 48.76)],
    'mayne': [(-123.33, 48.87), (-123.27, 48.865), (-123.26, 48.84), (-123.31, 48.835)],
    'saturna': [(-123.22, 48.81), (-123.12, 48.80), (-123.04, 48.785), (-123.08, 48.765), (-123.18, 48.765)],
    'stuart': [(-123.24, 48.685), (-123.18, 48.69), (-123.15, 48.675), (-123.19, 48.662), (-123.23, 48.665)],
    'spieden': [(-123.17, 48.642), (-123.12, 48.645), (-123.10, 48.635), (-123.14, 48.628)],
    'henry': [(-123.20, 48.62), (-123.17, 48.62), (-123.16, 48.595), (-123.19, 48.59)],
    'waldron': [(-123.06, 48.72), (-123.01, 48.722), (-122.99, 48.70), (-123.04, 48.69)],
    'sucia': [(-122.92, 48.765), (-122.89, 48.765), (-122.88, 48.75), (-122.91, 48.748)],
    'decatur': [(-122.83, 48.525), (-122.80, 48.525), (-122.79, 48.50), (-122.815, 48.49)],
    'blakely': [(-122.835, 48.58), (-122.80, 48.58), (-122.79, 48.555), (-122.82, 48.55)],
    'cypress': [(-122.72, 48.61), (-122.69, 48.61), (-122.68, 48.57), (-122.69, 48.54), (-122.72, 48.55)],
    'guemes': [(-122.66, 48.56), (-122.60, 48.57), (-122.58, 48.54), (-122.63, 48.53)],
    'lummi': [(-122.72, 48.74), (-122.69, 48.735), (-122.67, 48.69), (-122.66, 48.65), (-122.69, 48.65),
              (-122.71, 48.70)],
    'discovery': [(-123.235, 48.43), (-123.215, 48.432), (-123.21, 48.415), (-123.23, 48.412)],
    'smith': [(-123.0, 48.322), (-122.985, 48.322), (-122.99, 48.315)],
}

HARO = [(-123.24, 48.08), (-123.22, 48.25), (-123.22, 48.38), (-123.21, 48.46), (-123.215, 48.53),
        (-123.25, 48.60), (-123.235, 48.655), (-123.21, 48.70), (-123.13, 48.73), (-123.05, 48.76),
        (-123.00, 48.80), (-123.00, 48.85), (-123.02, 48.92), (-123.06, 49.00), (-123.09, 49.05)]
ROSARIO = [(-122.82, 48.08), (-122.80, 48.25), (-122.77, 48.38), (-122.75, 48.45), (-122.74, 48.52),
           (-122.74, 48.60), (-122.78, 48.68), (-122.85, 48.74), (-122.92, 48.80), (-122.98, 48.86),
           (-123.02, 48.92), (-123.06, 49.00), (-123.09, 49.05)]

PAPER = (-598.0, -915.0, 598.0, 915.0)

SPOTS = {
    'island': ll1(-123.06, 48.53),
    'pin_uk': ll1(-123.15, 48.588),      # English Camp, Garrison Bay
    'pin_us': ll1(-122.99, 48.466),      # American Camp, the south end
    'haro_start': tuple(ll(HARO)[1]),
    'rosario_start': tuple(ll(ROSARIO)[1]),
    'compass': ll1(-123.27, 48.35),
}


def _paper_poly():
    """Deckled rectangle (rotated with the chart), with one torn notch."""
    x0, y0, x1, y1 = PAPER
    r = np.random.default_rng(7)
    pts = []
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for k in range(4):
        a, b = np.array(corners[k]), np.array(corners[(k + 1) % 4])
        n = int(np.hypot(*(b - a)) / 7)
        nv = np.array([-(b - a)[1], (b - a)[0]]) / np.hypot(*(b - a))
        for i in range(n):
            p = a + (b - a) * i / n
            dev = r.uniform(-3.2, 1.2)
            if k == 1 and 0.62 < i / n < 0.7:          # a torn bite out of the right edge
                dev -= 16 * np.sin(np.pi * (i / n - 0.62) / 0.08)
            pts.append(p + nv * dev)
    P0 = np.array(pts)
    c, s = np.cos(ROT), np.sin(ROT)
    return np.c_[P0[:, 0] * c - P0[:, 1] * s, P0[:, 0] * s + P0[:, 1] * c]


PAPER_POLY = _paper_poly()
LANDS = {'vancouver': VANCOUVER, 'saltspring': SALTSPRING, 'mainland': MAINLAND, 'olympic': OLYMPIC,
         'san_juan': SAN_JUAN, 'orcas': ORCAS, 'lopez': LOPEZ, 'shaw': SHAW, **SMALL}


def _jag(poly, name, amp, step=8.0):
    """Give a simplified coast a natural ragged edge (world units, fixed seed per island)."""
    P0 = np.asarray(poly, float)
    P0 = K.catmull_rom(P0, closed=True, alpha=0.5)
    C, s, L = K.resample(P0, step, closed=True)
    r = np.random.default_rng(K.seed_of('coast', name))
    n = K.noise1(r, s, 46.0, L) * amp + K.noise1(r, s, 15.0, L) * amp * 0.55 + K.noise1(r, s, 6.0, L) * amp * 0.25
    return C + K.normals(C, True) * n[:, None]


_AMP = {'vancouver': 7.0, 'mainland': 7.0, 'olympic': 6.0, 'saltspring': 5.0, 'san_juan': 4.2, 'orcas': 4.5,
        'lopez': 4.0, 'shaw': 2.6}
LAND_XY = {k: _jag(ll(v), k, _AMP.get(k, 3.0), step=8.0 if k in _AMP else 4.0) for k, v in LANDS.items()}


def _waterline(d, key, poly, offs=(7.0, 15.0)):
    """Old-chart water-lining: dashed offsets just off the coast."""
    C, s, L = K.resample(np.asarray(poly, float), 3.0, closed=True)
    N = K.normals(C, True)
    mid = C[len(C) // 3]
    if tex.inside([mid + N[len(C) // 3] * 4], poly)[0]:
        N = -N
    for j, off in enumerate(offs):
        Q = C + N * off
        seg = 18 if j == 0 else 12
        gap = 6 if j == 0 else 9
        i = 0
        n = len(Q)
        k = 0
        while i < n - 2:
            a = i
            b = min(n - 1, i + seg // 3 + 1)
            d.fine(Q[a:b + 1], (key, j, k), w=1.0 if j else 1.2, alpha=0.5 - 0.15 * j, taper=(0.2, 0.2))
            i = b + gap // 3 + 1
            k += 1


def _compass(d, key, cx, cy, R=70.0):
    for k, (rr, w) in enumerate(((R * 1.08, 1.6), (R * 0.96, 1.2))):
        ring = K.ellipse_pts(cx, cy, rr, rr, 0, 48)
        d.ink(np.vstack([ring, ring[:1]]), (key, 'ring', k), w=w, alpha=0.85, taper=(0.02, 0.02))
    for k in range(16):
        a = -np.pi / 2 + k * np.pi / 8
        long = k % 4 == 0
        mid = k % 2 == 0
        rr = R * (1.0 if long else (0.7 if mid else 0.46))
        wdt = R * (0.13 if long else 0.09)
        tip = (cx + np.cos(a) * rr, cy + np.sin(a) * rr)
        l = (cx + np.cos(a + np.pi / 2) * wdt, cy + np.sin(a + np.pi / 2) * wdt)
        rgt = (cx + np.cos(a - np.pi / 2) * wdt, cy + np.sin(a - np.pi / 2) * wdt)
        half1 = np.array([(cx, cy), l, tip])
        half2 = np.array([(cx, cy), rgt, tip])
        if long or mid:
            d.fill(half1, P.ochre if long else P.peri, (key, 'h1', k), jitter=0.2, smooth=False)
            d.fill(half2, P.cream if long else P.cream_d, (key, 'h2', k), jitter=0.2, smooth=False)
            d.ink(np.array([l, tip, rgt]), (key, 'edge', k), w=1.4, smooth=False, taper=(0.1, 0.1))
        else:
            d.ink(np.array([(cx, cy), tip]), (key, 'ray', k), w=1.1, smooth=False, alpha=0.7)
    d.dot(cx, cy, 4.5, INK, (key, 'hub'))
    letters(d, (key, 'N'), 'N', cx - 8, cy - R * 1.2, 20, w=2.0)


def paper(d, light):
    # table: dark mahogany planks under the sheet
    table = rect(-1400, -1900, 1400, 1900)
    d.fill_exact(table, P.red_d)
    planks(d, 'table', table, 120, ang=np.radians(-1.0), w=2.2, grain=0.8, knots=0.05)
    # the sheet's shadow on the table, then the sheet
    sh = PAPER_POLY + np.array([12.0, 16.0])
    d.fill_exact(sh, P.cobalt_dd, alpha=0.55)
    d.fill_exact(PAPER_POLY, P.cream)
    clip = K.poly_d(PAPER_POLY)
    d.begin_clip(clip)
    # water wash everywhere, land drawn over it
    d.fill_exact(rect(-1400, -1900, 1400, 1900), P.sky, alpha=0.42)
    # wave ticks in open water
    pts = density_points(d, 'wavepts', PAPER_POLY, 1.6)
    land_all = list(LAND_XY.values())
    keep = np.ones(len(pts), bool)
    for poly in land_all:
        keep &= ~tex.inside(pts, poly)
    r = d.r('wavetick')
    for i, (x, y) in enumerate(pts[keep]):
        L = 12 * d.pen * r.uniform(0.6, 1.3)
        d.ink([(x - L / 2, y), (x, y - L * 0.16), (x + L / 2, y)], ('wt', i), w=1.3, color=P.cobalt, alpha=0.5,
              taper=(0.5, 0.5), swell=0.2, wobble=0)
    # land
    for name, poly in LAND_XY.items():
        d.fill_exact(poly, P.cream)
        if name == 'san_juan':
            d.fill(poly, P.ochre_l, ('wash', name), alpha=0.92, jitter=0.3, smooth=False, step=4)
        else:
            d.fill(poly, P.ochre_l, ('wash', name), alpha=0.28, jitter=0.3, smooth=False, step=4)
    for name, poly in LAND_XY.items():
        big = name in ('vancouver', 'mainland', 'olympic', 'san_juan', 'orcas', 'lopez', 'saltspring')
        _waterline(d, ('wl', name), poly, offs=(7.0, 15.0) if big else (6.0,))
        d.outline(poly, ('coast', name), w=2.4 if big else 1.7, breaks=3 if big else 2, gap=0.0, smooth=False)
    # hill hachure ticks on the big islands (small, not long hatching)
    for name in ('san_juan', 'orcas', 'lopez'):
        tex.ticks(d, ('hills', name), LAND_XY[name], 26 if name == 'san_juan' else 18, length=7, ang=-1.2,
                  ang_jit=0.4, w=1.2)
    # paper wear: foxing spots, small ticks, two fold creases
    r = d.r('foxing')
    for k in range(60):
        x, y = r.uniform(-580, 580), r.uniform(-900, 900)
        rr = r.uniform(3, 14)
        d.fill(K.ellipse_pts(x, y, rr, rr * r.uniform(0.6, 1.0), r.uniform(0, 3), 12), P.ochre,
               ('fox', k), alpha=r.uniform(0.08, 0.22), jitter=1.0)
    tex.ticks(d, 'paper_ticks', PAPER_POLY, 90, length=4, w=1.0, alpha=0.35)
    for k, (a, b) in enumerate((((30, -940), (24, 940)), ((-620, -70), (620, -58)))):
        a, b = np.array(a, float), np.array(b, float)
        c, s = np.cos(ROT), np.sin(ROT)
        a = np.array([a[0] * c - a[1] * s, a[0] * s + a[1] * c])
        b = np.array([b[0] * c - b[1] * s, b[0] * s + b[1] * c])
        nv = np.array([-(b - a)[1], (b - a)[0]]) / np.hypot(*(b - a))
        d.fill_exact(np.array([a, b, b + nv * 9, a + nv * 9]), P.cream_d, alpha=0.5)
        d.fine([a, b], ('fold', k), w=1.1, alpha=0.5, taper=(0.02, 0.02))
    # compass rose in the Strait of Juan de Fuca
    _compass(d, 'compass', *SPOTS['compass'])
    # hand lettering
    hx, hy = ll1(-123.275, 48.455)
    letters(d, 'lbl_haro', 'HARO STRAIT', hx, hy, 18, ang=-np.pi / 2 + ROT, w=1.7)
    rx, ry = ll1(-122.718, 48.33)
    letters(d, 'lbl_rosario', 'ROSARIO STRAIT', rx, ry, 17, ang=-np.pi / 2 + ROT, w=1.6)
    sx, sy = ll1(-123.115, 48.538)
    letters(d, 'lbl_sanjuan', 'SAN JUAN', sx, sy, 15, ang=ROT - 0.78, w=1.5, track=0.28)
    d.end()
    d.outline(PAPER_POLY, 'paper_edge', w=2.0, breaks=3, alpha=0.8, gap=0.0)
    # hard diagonal shadow across the top-left corner (two flat tones), over table and sheet
    d.fill_exact(np.array([(-1400, -1900), (-120, -1900), (-1400, -380)]), P.cobalt_dd, alpha=0.32)


def border(d, which, progress, w=3.4):
    """Ink a boundary up to `progress` (0..1). Call on a fresh Draw in map coordinates.
    Dash positions are fixed along the line, so each frame only adds ink."""
    lane = HARO if which == 'haro' else ROSARIO
    col = INK if which == 'haro' else P.red_d
    C = K.catmull_rom(ll(lane))
    C, s, L = K.resample(C, 2.0)
    upto = np.clip(progress, 0, 1) * L
    d.begin_clip(K.poly_d(PAPER_POLY))
    pattern = [(26, 'dash'), (10, 'gap'), (5, 'dot'), (10, 'gap')] if which == 'haro' else [(22, 'dash'), (12, 'gap')]
    pos = 0.0
    k = 0
    while pos < upto and pos < L:
        ln, kind = pattern[k % len(pattern)]
        a, b = pos, min(pos + ln, upto)
        if kind != 'gap' and b > a + 0.5:
            i0, i1 = np.searchsorted(s, a), np.searchsorted(s, b)
            seg = C[i0:max(i1, i0 + 2)]
            if kind == 'dot':
                d.dot(seg[0][0], seg[0][1], w * 0.62 * d.pen, col, ('bd', which, k))
            elif len(seg) >= 2:
                d.ink(seg, ('bd', which, k), w=w, color=col, taper=(0.25, 0.35), swell=0.3, smooth=False,
                      wobble=0.15)
        pos += ln
        k += 1
    if 0 < progress < 1:
        tip = C[min(np.searchsorted(s, upto), len(C) - 1)]
        d.dot(tip[0], tip[1], w * 1.15 * d.pen, col, ('tip', which))
        d.dot(tip[0] + 1.2 * d.pen, tip[1] - 1.4 * d.pen, w * 0.35 * d.pen, P.cream, ('tipwet', which), alpha=0.7)
    d.end()


def fore(d, light):
    """Brass dividers resting on the right edge of the chart (parallax on push-ins)."""
    hinge = np.array([505.0, -460.0])
    for k, tip in enumerate((np.array([470.0, 240.0]), np.array([548.0, 230.0]))):
        dv = tip - hinge
        nv = np.array([-dv[1], dv[0]]) / np.hypot(*dv)
        leg = np.array([hinge + nv * 9, tip + nv * 1.5, tip - nv * 1.5, hinge - nv * 9])
        d.fill(leg, P.ochre, ('leg', k), jitter=0.3, smooth=False)
        d.fill(np.array([hinge + nv * 9, tip + nv * 1.5, tip, hinge]), P.ochre_d, ('legsh', k), alpha=0.9,
               jitter=0.2, smooth=False)
        d.outline(leg, ('leg', k), w=2.2, breaks=2, smooth=False)
    hub = K.ellipse_pts(hinge[0], hinge[1], 20, 20, 0, 20)
    d.fill(hub, P.ochre, 'hub')
    d.outline(hub, 'hub', w=2.2, breaks=2)
    d.glint(hinge[0] - 5, hinge[1] - 6, 10, 'hub_glint')


LAYERS = [
    dict(name='paper', depth=1.0, box=(-1400, -1900, 1400, 1900), draw=paper),
    dict(name='fore', depth=1.25, box=(380, -560, 640, 320), draw=fore, front=True),
]
