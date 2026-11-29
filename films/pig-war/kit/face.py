"""Faces: hooded lidded eyes, brows, mouths with teeth, and the jaw-drop warp.

Conventions: y grows downward. Brows are defined by their INNER end (next to the
nose) and OUTER end, never left/right: anger = inner end down, worry/grief =
inner end up.
"""
import numpy as np
from . import ink as K
from .ink import INK, FINE, FINE_A
from . import tex
from .palette import P

# ---------------------------------------------------------------- expressions
BASE = dict(brow_in=0.0, brow_out=0.0, knit=0.0, lid=0.36, lid_low=0.1, lid_slant=0.0,
            pupil=1.0, eye=1.0, gaze=(0.2, 0.05), mouth='closed', open=0.0, smile=0.05,
            smirk=0.0, cheek=0.0, nostril=0.0, teeth=0.0, gums=0.0, tongue=0.6, blink=False,
            lips_round=0.0, squint=0.0)

PRESETS = {
    'neutral': {},
    'blink': dict(blink=True),
    'anger': dict(brow_in=0.85, brow_out=-0.25, knit=0.7, lid=0.5, lid_slant=0.55, pupil=0.55,
                  mouth='teeth', open=0.28, smile=-0.55, nostril=1.0, cheek=0.25, teeth=1.0, gaze=(0.25, 0.0)),
    'smug': dict(brow_in=0.1, brow_out=-0.35, lid=0.64, lid_low=0.22, pupil=0.85, mouth='smirk', smile=0.45,
                 smirk=0.9, cheek=0.55, gaze=(0.15, 0.08)),
    'joy': dict(brow_in=-0.35, brow_out=-0.25, lid=0.3, lid_low=0.42, pupil=1.0, mouth='grin', open=0.62,
                smile=1.0, cheek=1.0, teeth=1.0, gums=1.0, squint=0.5),
    'shock': dict(brow_in=-1.0, brow_out=-0.85, lid=-0.05, lid_low=0.0, eye=1.5, pupil=0.16, mouth='open',
                  open=1.0, smile=-0.25, nostril=0.6, gaze=(0.0, 0.0), lips_round=0.35),
    'fear': dict(brow_in=-0.9, brow_out=0.35, lid=0.12, lid_low=0.05, eye=1.2, pupil=0.45, mouth='open',
                 open=0.35, smile=-0.6, gaze=(-0.25, 0.0), teeth=0.6),
    'grief': dict(brow_in=-0.75, brow_out=0.45, lid=0.66, lid_low=0.18, pupil=0.9, mouth='closed',
                  smile=-0.85, gaze=(0.1, 0.55)),
    'talk': dict(mouth='open', open=0.5),
}


def expr(name='neutral', **over):
    e = dict(BASE)
    e.update(PRESETS.get(name, {}))
    e.update(over)
    return e


# ---------------------------------------------------------------- jaw warp
class Jaw:
    """Jaw-drop warp: lower-face points rotate about the jaw hinge (below the ear)
    by an angle proportional to the mouth opening, weighted from 0 at the upper lip
    line to 1 at the chin. Jaw, chin, jowls, beard and lower lip all go through it."""

    def __init__(self, hinge, mouth_y, chin_y, drop_deg=0.0, band=None):
        self.h = np.array(hinge, float)
        self.my = mouth_y
        self.cy = chin_y
        self.a = np.radians(drop_deg)
        self.band = band if band is not None else max(8.0, (chin_y - mouth_y) * 0.55)

    def w(self, P):
        y = P[:, 1]
        return K.smoothstep((y - (self.my - self.band * 0.15)) / self.band)

    def __call__(self, P, weight=1.0):
        P = np.asarray(P, float)
        if abs(self.a) < 1e-6:
            return P.copy()
        wv = self.w(P) * weight
        out = P.copy()
        rel = P - self.h
        for i in range(len(P)):
            a = -self.a * wv[i]   # facing right: opening rotates the chin down/back (clockwise -> negative? see sign)
            c, s = np.cos(a), np.sin(a)
            out[i] = self.h + np.array([rel[i, 0] * c - rel[i, 1] * s, rel[i, 0] * s + rel[i, 1] * c])
        return out


def jaw_for(e, hinge, mouth_y, chin_y, max_deg=16):
    return Jaw(hinge, mouth_y, chin_y, drop_deg=-max_deg * e['open'])


# ---------------------------------------------------------------- eyes
def eye(d, key, c, rx, ry, e, tilt=0.0, skin=None, skin_d=None, lash_w=5.0, far=False, bags=2,
        lid_color=None, outer_sign=1, crow=0, lash_ticks=3, white=None):
    """A hooded, lidded cartoon eye with lilac white and a heavy lash line.
    outer_sign: +1 when the outer corner is to the right."""
    skin = skin or P.skin
    skin_d = skin_d or P.skin_d
    white = white or P.lilac
    cx, cy = c
    sc = e['eye']
    rx2, ry2 = rx * (1 + (sc - 1) * 0.75), ry * sc
    shape = K.ellipse_pts(cx, cy, rx2, ry2, tilt, 28)
    # almond: flatten the bottom a little and point the corners
    shape[:, 1] = np.where(shape[:, 1] > cy, cy + (shape[:, 1] - cy) * 0.86, shape[:, 1])
    if e['blink']:
        # closed lid: skin over the eye, a down-curved lash line
        d.fill(shape, skin_d if far else skin, (key, 'lidclosed'), jitter=0.3)
        lo = np.array([(cx - rx2, cy), (cx, cy + ry2 * 0.35), (cx + rx2, cy)])
        lo = K.rot(lo, tilt, (cx, cy))
        d.ink(lo, (key, 'lash_closed'), w=lash_w, taper=(0.35, 0.25), nib=0.1)
        for t in range(lash_ticks):
            u = 0.62 + 0.13 * t
            p = K.catmull_rom(lo)[int(u * (len(K.catmull_rom(lo)) - 1))]
            ang = np.pi / 2 + outer_sign * (0.5 + 0.25 * t)
            d.ink([p, p + np.array([np.cos(ang), np.sin(ang)]) * ry * 0.38], (key, 'lt', t), w=1.6,
                  taper=(0.1, 0.9))
        d.fine([(cx - rx2 * 0.9, cy - ry2 * 0.85), (cx, cy - ry2 * 1.18), (cx + rx2 * 0.95, cy - ry2 * 0.75)],
               (key, 'fold'), w=1.5)
        _bags(d, key, cx, cy, rx2, ry2, bags, tilt)
        return
    d.fill(shape, white, (key, 'white'), jitter=0.25)
    d.begin_clip(shape, (key, 'eclip'), jitter=0.0)
    # iris + pupil
    gx, gy = e['gaze']
    ir = ry * 0.52 * min(1.0, 0.55 + 0.45 * e['pupil'] / max(sc, 1e-3)) if e['pupil'] > 0.3 else 0
    px = cx + gx * rx2 * 0.45
    py = cy + gy * ry2 * 0.35 + ry2 * 0.06
    if ir > 0:
        d.fill(K.ellipse_pts(px, py, ir * 0.92, ir, 0, 16), P.cobalt_d, (key, 'iris'), jitter=0.15)
    pr = ry * (0.3 * e['pupil'] if e['pupil'] > 0.3 else 0.11 + 0.0 * e['pupil'])
    d.fill(K.ellipse_pts(px, py, pr * 0.95, pr, 0, 12), INK, (key, 'pupil'), jitter=0.1)
    if e['pupil'] > 0.3:
        d.dot(px + pr * 0.35, py - pr * 0.4, max(pr * 0.28, 0.8 * d.pen), P.cream, (key, 'catch'))
    # upper lid (hooded) and lower lid
    lid = e['lid'] + e['squint'] * 0.2
    sl = e['lid_slant'] * outer_sign
    lid_y_in = cy - ry2 + 2 * ry2 * max(-0.1, lid) * (1 + sl * 0.6)
    lid_y_out = cy - ry2 + 2 * ry2 * max(-0.1, lid) * (1 - sl * 0.6)
    xin, xout = (cx - rx2, cx + rx2) if outer_sign > 0 else (cx + rx2, cx - rx2)
    lid_edge = np.array([(xin - outer_sign * rx2 * 0.1, lid_y_in + ry2 * 0.15),
                         (cx, (lid_y_in + lid_y_out) / 2 - ry2 * 0.12 * (1 - abs(sl))),
                         (xout + outer_sign * rx2 * 0.1, lid_y_out + ry2 * 0.12)])
    lid_edge = K.rot(lid_edge, tilt, (cx, cy))
    lid_poly = np.vstack([lid_edge, [(lid_edge[-1, 0], cy - ry2 * 3), (lid_edge[0, 0], cy - ry2 * 3)]])
    d.fill(lid_poly, lid_color or (skin_d if far else skin), (key, 'lid'), jitter=0.2)
    low = e['lid_low'] + e['cheek'] * 0.25
    if low > 0.02:
        ly = cy + ry2 - 2 * ry2 * low
        lo_edge = np.array([(cx - rx2 * 1.1, cy + ry2 * 0.3), (cx, ly), (cx + rx2 * 1.1, cy + ry2 * 0.3)])
        lo_edge = K.rot(lo_edge, tilt, (cx, cy))
        lo_poly = np.vstack([lo_edge, [(lo_edge[-1, 0], cy + ry2 * 3), (lo_edge[0, 0], cy + ry2 * 3)]])
        d.fill(lo_poly, skin_d if far else skin, (key, 'lidlow'), jitter=0.2)
    d.end()
    # heavy lash line on the lid edge, thicker toward the outer corner
    if lid < 0.97:
        prof = (lambda u: 0.55 + 0.75 * u) if outer_sign > 0 else (lambda u: 1.3 - 0.75 * u)
        d.ink(lid_edge, (key, 'lash'), w=lash_w, taper=(0.3, 0.25), profile=prof, nib=0.05)
        CE = K.catmull_rom(lid_edge)
        for t in range(lash_ticks):
            u = 0.8 + 0.08 * t if outer_sign > 0 else 0.2 - 0.08 * t
            p = CE[int(np.clip(u, 0, 1) * (len(CE) - 1))]
            ang = -np.pi / 2 + outer_sign * (0.65 + 0.3 * t)
            d.ink([p, p + np.array([np.cos(ang), np.sin(ang)]) * ry * 0.42], (key, 'lt', t), w=1.8,
                  taper=(0.05, 0.9))
    # lid crease / hood above the eye
    hood_y = min(lid_y_in, lid_y_out) - ry2 * 0.42
    hood = np.array([(cx - rx2 * 0.95, hood_y + ry2 * 0.38), (cx, hood_y - ry2 * 0.05),
                     (cx + rx2 * 1.0, hood_y + ry2 * 0.3)])
    d.fine(K.rot(hood, tilt, (cx, cy)), (key, 'hood'), w=1.7)
    # lower lid line, thin
    lower = np.array([(cx - rx2 * 0.85, cy + ry2 * 0.55), (cx, cy + ry2 * 0.92 - 2 * ry2 * low * 0.6),
                      (cx + rx2 * 0.9, cy + ry2 * 0.5)])
    d.fine(K.rot(lower, tilt, (cx, cy)), (key, 'lower'), w=1.4)
    _bags(d, key, cx, cy, rx2, ry2, bags, tilt)
    for t in range(crow):
        ox = cx + outer_sign * rx2 * 1.25
        a = outer_sign * (-0.35 + 0.35 * t)
        d.fine([(ox, cy + (t - 1) * ry2 * 0.4),
                (ox + outer_sign * np.cos(a) * rx2 * 0.55, cy + (t - 1) * ry2 * 0.55 + np.sin(a) * rx2 * 0.3)],
               (key, 'crow', t), w=1.3)


def _bags(d, key, cx, cy, rx2, ry2, n, tilt):
    for b in range(n):
        yy = cy + ry2 * (1.15 + 0.42 * b)
        w = rx2 * (0.85 - 0.12 * b)
        arc = np.array([(cx - w, yy - ry2 * 0.22), (cx - w * 0.1, yy + ry2 * 0.12), (cx + w * 0.9, yy - ry2 * 0.18)])
        d.fine(K.rot(arc, tilt, (cx, cy)), (key, 'bag', b), w=1.4 - 0.2 * b)


# ---------------------------------------------------------------- brows
def brow(d, key, inner, outer, thick, e, color=INK, hairy=True, mid_lift=0.25, spike=4.0, scale=1.0,
         ink_w=0.0):
    """inner/outer are rest positions; e moves them (positive = down)."""
    inner = np.array(inner, float)
    outer = np.array(outer, float)
    span = np.hypot(*(outer - inner))
    di = e['brow_in'] * span * 0.28 * scale
    do = e['brow_out'] * span * 0.28 * scale
    kn = e['knit'] * span * 0.12 * np.sign(outer[0] - inner[0])
    a = inner + np.array([kn, di])
    b = outer + np.array([0, do])
    m = (a + b) / 2 + np.array([0, -span * mid_lift * (1 - 0.6 * max(0, e['brow_in']))])
    top = K.catmull_rom(np.array([a, m, b]))
    top, s, L = K.resample(top, 2.0)
    N = K.normals(top)
    if N[len(N) // 2][1] > 0:
        N = -N
    u = s / L
    th = thick * (0.65 + 0.7 * np.sin(np.pi * np.clip(u * 0.85 + 0.12, 0, 1)))
    upper = top + N * (th / 2)[:, None]
    lower = top - N * (th / 2)[:, None]
    poly = np.vstack([upper, lower[::-1]])
    if hairy:
        tex.barbed(d, key, poly[::max(1, len(poly) // 18)], color, spike=spike, every=5.0, ink_w=ink_w,
                   jitter=0.3)
    else:
        d.fill_exact(poly, color)


# ---------------------------------------------------------------- mouth
def mouth(d, key, left, right, e, jaw, lip=None, inside=None, tongue=None, teeth_n=8,
          gold=None, w=3.6, upper_bow=0.0, max_open=1.0, smile_k=1.0, rim=True, lower_lip_h=None):
    """left/right are the mouth corners at rest. The lower lip and everything below
    it goes through `jaw`. Draws lip rim, dark interior, tongue, both tooth rows."""
    lip = lip or P.lip
    inside = inside or P.mouth_in
    tongue = tongue or P.tongue
    L = np.array(left, float)
    R = np.array(right, float)
    width = R[0] - L[0]
    mid = (L + R) / 2
    sm = e['smile'] * smile_k
    lift = -sm * width * 0.22
    # smirk lifts the far (right) corner more
    lr = lift - e['smirk'] * width * 0.16
    ll = lift + e['smirk'] * width * 0.06
    Lc = L + np.array([-abs(sm) * width * 0.05, ll])
    Rc = R + np.array([abs(sm) * width * 0.08 + e['smirk'] * width * 0.06, lr])
    op = e['open'] * max_open
    if e['mouth'] in ('closed', 'smirk') or op < 0.04:
        # closed: one tapered line, a bit of a cupid's bow, corner ticks
        mid_up = mid + np.array([0, -sm * width * 0.02 + upper_bow])
        line = np.array([Lc, (Lc + mid_up) / 2 + np.array([0, -width * 0.02 - sm * width * 0.05]), mid_up,
                         (mid_up + Rc) / 2 + np.array([0, -width * 0.01 - sm * width * 0.06]), Rc])
        line = jaw(line, 0.35)
        d.ink(line, (key, 'line'), w=w, taper=(0.35, 0.35))
        for k, c in enumerate((Lc, Rc)):
            sgn = -1 if k == 0 else 1
            d.fine([c + np.array([sgn * width * 0.02, -width * 0.04]),
                    c + np.array([sgn * width * 0.07, width * (0.05 if sm >= 0 else 0.02)])],
                   (key, 'corner', k), w=1.6)
        # lower lip shadow tick
        d.fine([mid + np.array([-width * 0.14, width * 0.12]), mid + np.array([width * 0.12, width * 0.13])],
               (key, 'llip'), w=1.4)
        return
    # ---- open mouth
    up_mid = mid + np.array([0, -width * (0.04 + 0.04 * e['gums']) + upper_bow])
    upper = np.array([Lc, (Lc + up_mid) / 2 + np.array([0, -width * 0.05 - sm * width * 0.04]), up_mid,
                      (up_mid + Rc) / 2 + np.array([0, -width * 0.05 - sm * width * 0.05]), Rc])
    depth = width * (0.12 + 0.6 * op) * (1 - 0.35 * max(0, sm))
    rnd = e['lips_round']
    lo_mid = mid + np.array([0, depth])
    lower = np.array([Rc, (Rc + lo_mid) / 2 + np.array([width * 0.03 * (1 - rnd), depth * 0.35]), lo_mid,
                      (lo_mid + Lc) / 2 + np.array([-width * 0.03 * (1 - rnd), depth * 0.35]), Lc])
    if rnd > 0:
        k = 1 - rnd * 0.35
        upper[:, 0] = mid[0] + (upper[:, 0] - mid[0]) * k
        lower[:, 0] = mid[0] + (lower[:, 0] - mid[0]) * k
    lower = jaw(lower)
    U = K.catmull_rom(upper)
    Lw = K.catmull_rom(lower)
    hole = np.vstack([U, Lw[1:-1]])
    if rim:
        # lip rim: a band around the opening
        rim_poly = np.vstack([K.offset_open(upper, -width * 0.045), K.offset_open(lower, -width * 0.06)])
        d.fill(rim_poly, lip, (key, 'rim'), jitter=0.35)
    d.fill_exact(hole, inside)
    d.begin_clip(hole, (key, 'hclip'), jitter=0.0, smooth=False)
    # tongue
    tc = (lo_mid if True else mid)
    tw = width * 0.34
    tongue_pts = K.ellipse_pts(tc[0] + width * 0.04, tc[1] - depth * 0.08, tw, depth * 0.42, 0, 16)
    tongue_pts = tongue_pts
    d.fill(tongue_pts, tongue, (key, 'tongue'), jitter=0.3)
    d.fine([(tc[0] - tw * 0.1, tc[1] - depth * 0.38), (tc[0] + width * 0.02, tc[1] - depth * 0.12)],
           (key, 'tongue_line'), w=1.3, color=FINE)
    # gums
    if e['gums'] > 0.05:
        g = np.vstack([U, K.offset_open(upper, width * 0.16 * e['gums'])[::-1]])
        d.fill(g, P.gum, (key, 'gums'), jitter=0.3)
    # teeth rows
    if e['teeth'] > 0.05 or e['mouth'] in ('grin', 'teeth', 'open'):
        th = width * 0.13 * (1 if e['mouth'] != 'open' else 0.8)
        gum_off = width * 0.16 * e['gums'] * 0.75
        _teeth_row(d, (key, 'top'), upper, teeth_n, th, gum_off, down=True, gold=gold)
        _teeth_row(d, (key, 'bot'), lower[::-1], teeth_n - 1, th * 0.85, 0, down=False)
    d.end()
    d.ink(upper, (key, 'upper_ink'), w=w, taper=(0.25, 0.25))
    d.ink(lower, (key, 'lower_ink'), w=w * 0.8, taper=(0.3, 0.3))
    for k, c in enumerate((Lc, Rc)):
        sgn = -1 if k == 0 else 1
        d.fine([c + np.array([sgn * width * 0.01, -width * 0.05]),
                c + np.array([sgn * width * 0.08, width * 0.06])], (key, 'corner', k), w=1.6)
    if lower_lip_h:
        d.fine(K.offset_open(lower, -lower_lip_h), (key, 'llipline'), w=1.3)


def _teeth_row(d, key, curve, n, th, off, down=True, gold=None):
    C = K.catmull_rom(np.asarray(curve, float))
    C, s, L = K.resample(C, 1.0)
    N = K.normals(C)
    # make normals point into the mouth (down for the top row, up for the bottom)
    mid = len(C) // 2
    if (N[mid][1] < 0) == down:
        N = -N
    m = 0.08
    edges = np.linspace(m, 1 - m, n + 1)
    for i in range(n):
        u0, u1 = edges[i], edges[i + 1]
        i0, i1 = int(u0 * (len(C) - 1)), int(u1 * (len(C) - 1))
        a, b = C[i0] + N[i0] * off, C[i1] + N[i1] * off
        na, nb = N[i0], N[i1]
        h = th * (0.8 + 0.4 * np.sin(np.pi * (u0 + u1) / 2))
        tooth = np.array([a + na * -2, b + nb * -2, b + nb * h * 0.92, (a + b) / 2 + (na + nb) / 2 * h,
                          a + na * h * 0.92])
        col = P.ochre if (gold is not None and i == gold and down) else P.tooth
        d.fill(tooth, col, (key, 't', i), jitter=0.25, step=1.5)
        d.fine([b + nb * h * 0.05, b + nb * h * 0.85], (key, 'sep', i), w=1.0, alpha=0.7)
        if col == P.ochre:
            d.glint(*(((a + b) / 2) + (na + nb) / 2 * h * 0.45), max(th * 0.35, 2 * d.pen), (key, 'gold'))


# ---------------------------------------------------------------- misc
def wrinkle(d, key, pts, w=1.6, alpha=FINE_A):
    d.fine(pts, key, w=w, alpha=alpha)


def nostril(d, key, c, rx, ry, flare, tilt=0.0, color=INK):
    cx, cy = c
    rx2 = rx * (1 + 0.45 * flare)
    ry2 = ry * (1 + 0.25 * flare)
    d.fill(K.ellipse_pts(cx, cy, rx2, ry2, tilt, 14), P.mouth_in, (key, 'hole'), jitter=0.15)
    wing = np.array([(cx - rx2 * 1.9, cy - ry2 * 0.6), (cx - rx2 * 2.2, cy + ry2 * 0.9),
                     (cx - rx2 * 0.6, cy + ry2 * 1.7), (cx + rx2 * 1.2, cy + ry2 * 1.2)])
    d.ink(K.rot(wing, tilt, (cx, cy)), (key, 'wing'), w=2.6, taper=(0.4, 0.5))
