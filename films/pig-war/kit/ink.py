"""Dip-pen ink: every line in the film goes through stroke().

A stroke is a filled, variable-width polygon (never an SVG stroke):
centripetal Catmull-Rom centre line -> resampled by arc length -> pressure swell,
tapered ends, a slow wobble of the centre line and a fine jitter on both edges.

Units: geometry is in design units. `pen` = design units per screen pixel for the
shot being rendered, so a width of 4 means "about 4 px on screen".
Randomness is always a fresh generator from rng(key...): each body part reseeds,
so a part redraws identically every frame and only what moves, moves.
"""
import hashlib
import numpy as np

INK = '#170b08'      # warm sepia-black, main ink
FINE = '#4d140a'     # translucent dark red, finest marks
FINE_A = 0.78


def seed_of(*keys):
    h = hashlib.blake2b('|'.join(map(str, keys)).encode(), digest_size=8).digest()
    return int.from_bytes(h, 'little')


def rng(*keys):
    return np.random.default_rng(seed_of(*keys))


# ---------------------------------------------------------------- curves
def catmull_rom(P, closed=False, alpha=0.5, n=12):
    P = np.asarray(P, float)
    if len(P) < 2:
        return P.copy()
    if len(P) == 2 and not closed:
        t = np.linspace(0, 1, n)[:, None]
        return P[0] * (1 - t) + P[1] * t
    if closed:
        Q = np.vstack([P[-1], P, P[0], P[1]])
    else:
        Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
        t0 = 0.0
        t1 = t0 + max(np.hypot(*(p1 - p0)), 1e-4) ** alpha
        t2 = t1 + max(np.hypot(*(p2 - p1)), 1e-4) ** alpha
        t3 = t2 + max(np.hypot(*(p3 - p2)), 1e-4) ** alpha
        seg = max(3, int(np.hypot(*(p2 - p1)) / 2.0) + 3)
        seg = min(seg, 400)
        t = np.linspace(t1, t2, seg, endpoint=False)[:, None]
        A1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
        A2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
        A3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
        B1 = (t2 - t) / (t2 - t0) * A1 + (t - t0) / (t2 - t0) * A2
        B2 = (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3
        out.append((t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2)
    if not closed:
        out.append(P[-1][None])
    return np.vstack(out)


def resample(C, step, closed=False):
    C = np.asarray(C, float)
    if closed:
        C = np.vstack([C, C[:1]])
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]
    L = d[-1]
    if L < 1e-6:
        return C[:1].repeat(2, 0), np.array([0.0, 0.0]), 0.0
    n = max(3, int(np.ceil(L / max(step, 1e-3))) + 1)
    s = np.linspace(0, L, n)
    if closed:
        s = s[:-1]
    return np.c_[np.interp(s, d, C[:, 0]), np.interp(s, d, C[:, 1])], s, L


def normals(C, closed=False):
    if closed:
        T = np.roll(C, -1, 0) - np.roll(C, 1, 0)
    else:
        T = np.gradient(C, axis=0)
    T /= np.maximum(np.hypot(T[:, 0], T[:, 1]), 1e-9)[:, None]
    return np.c_[-T[:, 1], T[:, 0]]


def noise1(r, s, wave, closed_len=None):
    """Smooth value noise along arc length s (period-safe when closed_len is given)."""
    if wave <= 0:
        return np.zeros_like(s)
    if closed_len:
        n = max(3, int(round(closed_len / wave)))
        k = r.uniform(-1, 1, n)
        u = s / closed_len * n
        i = np.floor(u).astype(int)
        f = u - i
        a, b = k[i % n], k[(i + 1) % n]
    else:
        n = int(s[-1] / wave) + 3 if len(s) else 3
        k = r.uniform(-1, 1, n)
        u = s / wave
        i = np.floor(u).astype(int)
        f = u - i
        a, b = k[i], k[i + 1]
    f = f * f * (3 - 2 * f)
    return a + (b - a) * f


def smoothstep(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- ink
def stroke_poly(pts, w, pen=1.0, r=None, taper=(0.5, 0.6), swell=0.38, wobble=0.45,
                jitter=0.22, smooth=True, closed=False, w_end=0.0, profile=None, nib=0.28):
    """Variable-width tapered polygon around a centre line.

    w       nominal width in screen px (design width = w*pen)
    taper   (in, out): taper length as a multiple of the design width*6, capped at 45% of length
    swell   pressure variation (0..1)
    wobble  centre-line wander in screen px
    jitter  edge jitter in screen px (hand-cut look)
    w_end   width ratio left at the very ends (0 = pointed)
    profile optional function(u in 0..1) -> multiplier, for custom pressure
    """
    if r is None:
        r = np.random.default_rng(0)
    P = np.asarray(pts, float)
    C = catmull_rom(P, closed=closed) if smooth and len(P) > 2 else P
    W = w * pen
    C, s, L = resample(C, max(0.6 * pen, min(W * 0.35, 2.2 * pen)), closed=closed)
    if L < 1e-6:
        return None
    N = normals(C, closed)
    cl = L if closed else None
    # wander of the centre line (low frequency)
    C = C + N * (noise1(r, s, 38 * pen, cl) * wobble * pen)[:, None]
    u = s / L
    # pressure: a slow swell plus a gentle belly, and more pressure on downstrokes (pointed nib)
    p = 1 + swell * noise1(r, s, max(14 * W, 10 * pen), cl)
    Tn = np.gradient(C, axis=0)
    Tn /= np.maximum(np.hypot(Tn[:, 0], Tn[:, 1]), 1e-9)[:, None]
    p *= 1 + nib * Tn[:, 1]
    if not closed:
        p *= 0.82 + 0.18 * np.sin(np.pi * u) ** 0.5
    if profile is not None:
        p *= profile(u)
    width = W * np.clip(p, 0.25, 2.2)
    if not closed:
        tin = min(taper[0] * 6 * W, 0.45 * L)
        tout = min(taper[1] * 6 * W, 0.45 * L)
        a = smoothstep(s / max(tin, 1e-6)) if tin > 0 else np.ones_like(s)
        b = smoothstep((L - s) / max(tout, 1e-6)) if tout > 0 else np.ones_like(s)
        m = np.minimum(a, b)
        width *= w_end + (1 - w_end) * np.sqrt(m)
    jl = noise1(r, s, 3.2 * pen, cl) * jitter * pen
    jr = noise1(r, s, 3.2 * pen, cl) * jitter * pen
    left = C + N * (width / 2 + jl)[:, None]
    right = C - N * (width / 2 + jr)[:, None]
    if closed:
        return left, right[::-1]
    return np.vstack([left, right[::-1]])


def poly_d(P, prec=1):
    P = np.asarray(P)
    if P is None or len(P) < 3:
        return ''
    f = f'{{:.{prec}f}}'
    parts = ['M' + f.format(P[0, 0]) + ' ' + f.format(P[0, 1])]
    parts += ['L' + f.format(x) + ' ' + f.format(y) for x, y in P[1:]]
    return ''.join(parts) + 'Z'


def ring_d(outer, inner, prec=1):
    """Even-odd ring path from two closed loops (closed strokes)."""
    return poly_d(outer, prec) + poly_d(inner, prec)


# ---------------------------------------------------------------- fills
def blob(pts, pen=1.0, r=None, jitter=0.5, smooth=True, step=2.5):
    """Closed fill shape with hand-cut jittered edges."""
    if r is None:
        r = np.random.default_rng(0)
    P = np.asarray(pts, float)
    C = catmull_rom(P, closed=True) if smooth and len(P) > 2 else P
    C, s, L = resample(C, step * pen, closed=True)
    if L < 1e-6:
        return C
    N = normals(C, True)
    j = noise1(r, s, 9 * pen, L) * 0.7 + noise1(r, s, 3.5 * pen, L) * 0.3
    return C + N * (j * jitter * pen)[:, None]


def ellipse_pts(cx, cy, rx, ry, rot=0.0, n=24, wob=0.0, r=None):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    k = 1 + (r.uniform(-wob, wob, n) if (r is not None and wob) else 0)
    x, y = rx * np.cos(a) * k, ry * np.sin(a) * k
    c, s = np.cos(rot), np.sin(rot)
    return np.c_[cx + c * x - s * y, cy + s * x + c * y]


def arc_pts(cx, cy, rx, ry, a0, a1, n=12, rot=0.0):
    a = np.linspace(a0, a1, n)
    x, y = rx * np.cos(a), ry * np.sin(a)
    c, s = np.cos(rot), np.sin(rot)
    return np.c_[cx + c * x - s * y, cy + s * x + c * y]


def offset_open(P, d):
    """Offset an open polyline by d along its normals."""
    P = np.asarray(P, float)
    C = catmull_rom(P) if len(P) > 2 else P
    C, s, L = resample(C, 2.0)
    return C + normals(C) * d


def lerp(a, b, t):
    return a + (b - a) * t


def rot(P, ang, c=(0, 0)):
    P = np.asarray(P, float) - c
    cs, sn = np.cos(ang), np.sin(ang)
    return np.c_[P[:, 0] * cs - P[:, 1] * sn, P[:, 0] * sn + P[:, 1] * cs] + c


def mirror_x(P, x0=0.0):
    P = np.array(P, float)
    P[:, 0] = 2 * x0 - P[:, 0]
    return P
