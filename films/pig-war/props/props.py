"""Props for THE PIG WAR, at character design scale (about 620 units per metre).

PROPS[name] = dict(draw=fn(d), box=(x0, y0, x1, y1), pivot=(px, py)); the pivot is the
hold point (or the ground contact / attach point for things that stand or hang).
Physical sizes are in design units and never depend on the pen; only ink widths
(screen px) scale with the pen. Every mark is seeded by its own key.
"""
import numpy as np
from kit import ink as K
from kit import tex
from kit.palette import P
from kit.ink import INK, FINE


# ------------------------------------------------------------------ helpers
def tube(pts, w, w1=None, smooth=True, step=2.0):
    """Constant-width (or linearly tapering) physical tube polygon, in design units."""
    C = np.asarray(pts, float)
    if smooth and len(C) > 2:
        C = K.catmull_rom(C)
    C, s, L = K.resample(C, step)
    N = K.normals(C)
    ww = np.linspace(w, w if w1 is None else w1, len(C)) / 2
    return np.vstack([C + N * ww[:, None], (C - N * ww[:, None])[::-1]])


def el(cx, cy, rx, ry, rot=0.0, n=24):
    return K.ellipse_pts(cx, cy, rx, ry, rot, n)


def ring_poly(cx, cy, rx0, ry0, rx1, ry1, rot=0.0, n=40):
    return K.poly_d(el(cx, cy, rx0, ry0, rot, n)) + K.poly_d(el(cx, cy, rx1, ry1, rot, n)[::-1])


def solid(d, pts, color, key, w=3.4, shade=None, edge=None, side=None, hl=None, jitter=0.4, smooth=True,
          breaks=2, ink=INK, alpha=1.0):
    """Fill + optional hard two-tone shadow (edge p0, p1, side point) + optional highlight + outline."""
    Pf = d.fill(pts, color, (key, 'f'), jitter=jitter, smooth=smooth, alpha=alpha)
    if shade is not None and edge is not None:
        tex.hard_shadow(d, (key, 'sh'), pts, edge[0], edge[1], side, shade)
    if hl is not None:
        d.fill(hl[0], hl[1], (key, 'hl'), jitter=0.3)
    if w > 0:
        d.outline(pts, key, w=w, breaks=breaks, smooth=smooth, color=ink)
    return Pf


def scribble_lines(d, key, x0, x1, y0, n, gap, w=1.5, color=INK, alpha=0.85, wobble=4.0):
    """Illegible copperplate handwriting: loopy wavy lines."""
    r = d.r(key, 'scr')
    for i in range(n):
        y = y0 + i * gap
        xa = x0 + (r.uniform(0, 18) if i else 0)
        xb = x1 - r.uniform(0, (x1 - x0) * 0.35)
        if i == n - 1:
            xb = x0 + (x1 - x0) * r.uniform(0.35, 0.6)
        xs = np.arange(xa, xb, 5.0)
        if len(xs) < 3:
            continue
        ys = y + np.sin(xs * 0.55 + r.uniform(0, 6)) * wobble * 0.5 + r.uniform(-0.6, 0.6, len(xs))
        ys[::3] -= wobble * 0.7
        # break the line into words
        cut = 0
        while cut < len(xs) - 3:
            ln = int(r.integers(5, 12))
            seg = np.c_[xs[cut:cut + ln], ys[cut:cut + ln]]
            if len(seg) >= 3:
                d.ink(seg, (key, i, cut), w=w, color=color, alpha=alpha, taper=(0.2, 0.3), swell=0.5,
                      wobble=0.1, smooth=True)
            cut += ln + int(r.integers(1, 3))


# ------------------------------------------------------------------ potato
def potato(d, key='potato', cx=0.0, cy=0.0, rx=34.0, ry=24.0, rot=0.2, w=3.0):
    r = d.r(key, 'shape')
    pts = K.ellipse_pts(cx, cy, rx, ry, rot, 14, wob=0.1, r=r)
    d.fill(pts, P.ochre, (key, 'fill'), jitter=0.5)
    ca, sa = np.cos(rot), np.sin(rot)
    # shadow on the lower side, a hard edge across the middle
    p0 = (cx - ca * rx * 1.5 + sa * ry * 0.2, cy - sa * rx * 1.5 - ca * ry * 0.2)
    p1 = (cx + ca * rx * 1.5 + sa * ry * 0.35, cy + sa * rx * 1.5 - ca * ry * 0.35 + ry * 0.25)
    tex.hard_shadow(d, (key, 'sh'), pts, p0, p1, (cx - sa * ry * 2, cy + ca * ry * 2), P.ochre_d)
    hl = K.ellipse_pts(cx + ca * rx * 0.25 - sa * ry * -0.45, cy + sa * rx * 0.25 + ca * ry * -0.45,
                       rx * 0.32, ry * 0.14, rot, 10)
    d.fill(hl, P.ochre_l, (key, 'hl'), jitter=0.2)
    # eyes: little pits with a tick
    for k in range(4):
        u = r.uniform(-0.7, 0.7)
        v = r.uniform(-0.55, 0.45)
        ex, ey = cx + ca * rx * u - sa * ry * v, cy + sa * rx * u + ca * ry * v
        d.dot(ex, ey, max(rx * 0.07, 1.6 * d.pen), P.ochre_d, (key, 'eye', k))
        d.fine([(ex - rx * 0.08, ey - ry * 0.06), (ex + rx * 0.06, ey - ry * 0.1)], (key, 'eyet', k), w=1.0)
    d.outline(pts, (key, 'ol'), w=w, breaks=2)


def _potato_prop(rx, ry, rot, key):
    def fn(d):
        potato(d, key, 0, 0, rx, ry, rot)
    return dict(draw=fn, box=(-rx * 1.6, -ry * 2.0, rx * 1.6, ry * 2.0), pivot=(0, 0))


# ------------------------------------------------------------------ hoe
def hoe(d):
    handle = tube([(-520, 4), (0, 0), (420, -6)], 20, 17)
    solid(d, handle, P.ochre, 'hoe_handle', w=3.2, shade=P.ochre_d, edge=((-600, 4), (500, -4)),
          side=(0, 60), smooth=False, jitter=0.3)
    r = d.r('hoe_grain')
    for k in range(7):
        x = -480 + k * 125 + r.uniform(-30, 30)
        d.fine([(x, -3), (x + 22, -5), (x + 40, -2)], ('hoe_g', k), w=1.1)
    # gooseneck + blade
    neck = tube([(405, -6), (448, -8), (470, 20), (466, 52)], 13, 10)
    solid(d, neck, P.cobalt_dd, 'hoe_neck', w=2.8, smooth=False)
    blade = np.array([(420, 46), (520, 40), (528, 150), (412, 158)])
    solid(d, blade, P.cobalt_dd, 'hoe_blade', w=3.4, shade=None, smooth=False, jitter=0.6)
    tex.hard_shadow(d, 'hoe_blade_l', blade, (400, 120), (560, 60), (400, 40), P.violet)
    d.fine([(420, 150), (526, 144)], 'hoe_edge', w=1.6, color=P.lilac, alpha=0.9)
    d.glint(505, 70, 9, 'hoe_glint')


# ------------------------------------------------------------------ rifle
def rifle(d):
    """1850s muzzle-loading rifle pointing +x. Pivot (0, 0) = wrist of the stock (trigger hand).
    Forestock support point: (300, 0)."""
    stock = np.array([(-292, -26), (-285, 42), (-200, 30), (-120, 18), (-40, 13), (0, 10), (40, 8),
                      (440, 6), (446, -8), (40, -12), (0, -16), (-50, -20), (-150, -30), (-260, -36)])
    solid(d, stock, P.ochre_d, 'stock', w=3.4, jitter=0.4, smooth=False)
    d.begin_clip(stock, 'stock_clip', jitter=0, smooth=False)
    d.fill(np.array([(-300, -40), (460, -20), (460, -6), (-300, -16)]), P.ochre, 'stock_lit', smooth=False)
    d.end()
    r = d.r('stock_grain')
    for k in range(9):
        x = -270 + k * 75 + r.uniform(-20, 20)
        y = r.uniform(-8, 14)
        d.fine([(x, y), (x + 25, y - 2), (x + 48, y + 1)], ('sg', k), w=1.1)
    d.ink(np.vstack([K.ellipse_pts(-220, 6, 7, 4, 0.2, 10)]), 'stock_knot', w=1.0, color=FINE, alpha=0.7,
          closed=True)
    # butt plate
    bp = np.array([(-296, -28), (-286, -28), (-279, 42), (-289, 44)])
    d.fill(bp, P.cobalt_dd, 'buttplate', smooth=False)
    # barrel + ramrod
    barrel = tube([(-8, -19), (300, -19), (612, -20)], 15, 13, smooth=False)
    solid(d, barrel, P.cobalt_dd, 'barrel', w=2.8, smooth=False, jitter=0.25)
    d.fill(tube([(0, -24), (606, -24)], 4.5, smooth=False), P.violet, 'barrel_lit', smooth=False, jitter=0.15)
    rod = tube([(70, -3), (600, -5)], 5, smooth=False)
    d.fill(rod, P.cobalt_d, 'ramrod', smooth=False, jitter=0.15)
    d.fine([(70, -3), (600, -5)], 'ramrod_l', w=1.0, alpha=0.7)
    for k, x in enumerate((210, 390)):
        band = np.array([(x - 6, -30), (x + 6, -30), (x + 6, 10), (x - 6, 10)])
        d.fill(band, P.cobalt_dd, ('band', k), smooth=False)
        d.outline(band, ('band', k), w=1.8, smooth=False)
    # front sight
    d.fill(np.array([(596, -27), (604, -27), (602, -35)]), P.cobalt_dd, 'sight', smooth=False)
    # lock plate + hammer
    lock = np.array([(-30, -18), (62, -16), (60, -2), (-26, -2)])
    solid(d, lock, P.cobalt_d, 'lock', w=2.2, smooth=False)
    hammer = np.array([(-6, -16), (-4, -34), (8, -46), (20, -44), (12, -34), (8, -18)])
    solid(d, hammer, P.cobalt_dd, 'hammer', w=2.2, smooth=False)
    # trigger guard
    d.ink([(-34, 10), (-24, 30), (4, 34), (26, 24), (34, 9)], 'guard', w=3.0, taper=(0.1, 0.1))
    d.ink([(2, 10), (-2, 24)], 'trigger', w=2.4, taper=(0.1, 0.7))
    d.glint(540, -22, 12, 'rifle_glint')


# ------------------------------------------------------------------ coin
def coin(d, key='coin', cx=0.0, cy=0.0, r=18.0):
    disc = el(cx, cy, r, r, 0, 28)
    d.fill(disc, P.ochre, (key, 'f'), jitter=0.2)
    tex.hard_shadow(d, (key, 'sh'), disc, (cx - r * 1.5, cy + r * 0.9), (cx + r * 1.5, cy - r * 0.3),
                    (cx + r, cy + r), P.ochre_d)
    d.ink(np.vstack([el(cx, cy, r * 0.78, r * 0.78, 0, 24), el(cx, cy, r * 0.78, r * 0.78, 0, 24)[:1]]),
          (key, 'rim'), w=1.1, color=P.ochre_d, alpha=0.9, taper=(0.05, 0.05))
    # Liberty-head profile, very small
    d.fine([(cx - r * 0.25, cy - r * 0.45), (cx + r * 0.12, cy - r * 0.35), (cx + r * 0.22, cy),
            (cx + r * 0.05, cy + r * 0.35)], (key, 'face'), w=1.0, color=P.ochre_d, alpha=1.0)
    for k in range(9):
        a = -2.6 + k * 0.42
        d.dot(cx + np.cos(a) * r * 0.88, cy + np.sin(a) * r * 0.88, max(r * 0.04, 0.6 * d.pen), P.ochre_d,
              (key, 'star', k))
    d.outline(disc, (key, 'ol'), w=2.4, breaks=2)
    d.glint(cx - r * 0.38, cy - r * 0.38, r * 0.62, (key, 'glint'))


# ------------------------------------------------------------------ papers
def warrant(d):
    sheet = np.array([(-66, -96), (64, -98), (68, 96), (-64, 98)])
    d.fill(sheet, P.cream, 'w_sheet', smooth=False, jitter=0.6)
    tex.hard_shadow(d, 'w_fold', sheet, (-80, 10), (80, -6), (0, 80), P.cream_d)
    scribble_lines(d, 'w_head', -44, 44, -78, 1, 0, w=2.4, wobble=6)
    scribble_lines(d, 'w_body', -52, 52, -52, 7, 12.5, w=1.3, wobble=3.5)
    # ribbon tails + wax seal
    for k, (dx, ang) in enumerate(((-10, 0.35), (10, -0.3))):
        tail = np.array([(dx - 5, 66), (dx + 5, 66), (dx + 5 + np.sin(ang) * 46, 112), (dx + np.sin(ang) * 46, 104),
                         (dx - 5 + np.sin(ang) * 46, 114)])
        d.fill(tail, P.red_d, ('w_ribbon', k), smooth=False, jitter=0.3)
        d.outline(tail, ('w_ribbon', k), w=1.6, smooth=False)
    seal = K.ellipse_pts(0, 70, 19, 17, 0.2, 16, wob=0.12, r=d.r('w_seal_shape'))
    solid(d, seal, P.red, 'w_seal', w=2.4, shade=P.red_d, edge=((-30, 82), (30, 60)), side=(10, 100))
    d.ink(np.vstack([el(0, 70, 10, 9, 0, 14), el(0, 70, 10, 9, 0, 14)[:1]]), 'w_seal_emboss', w=1.2,
          color=P.red_d, taper=(0.1, 0.1))
    d.fine([(-4, 66), (4, 74)], 'w_seal_x', w=1.1)
    d.outline(sheet, 'w_sheet', w=2.8, smooth=False, breaks=3)


def order(d):
    sheet = np.array([(-76, -48), (74, -50), (77, 47), (-74, 49)])
    d.fill(sheet, P.cream, 'o_sheet', smooth=False, jitter=0.6)
    # envelope fold lines
    tex.hard_shadow(d, 'o_flap', sheet, (-76, -48), (0, 8), (-60, 40), P.cream_d)
    d.fine([(-74, -46), (0, 6), (73, -48)], 'o_fold', w=1.5)
    scribble_lines(d, 'o_addr', 14, 66, 22, 2, 11, w=1.2, wobble=3)
    seal = K.ellipse_pts(0, 4, 17, 15, 0.1, 16, wob=0.14, r=d.r('o_seal_shape'))
    solid(d, seal, P.red, 'o_seal', w=2.2, shade=P.red_d, edge=((-25, 14), (25, -4)), side=(5, 40))
    d.ink(np.vstack([el(0, 4, 8, 7, 0, 12), el(0, 4, 8, 7, 0, 12)[:1]]), 'o_seal_emboss', w=1.1,
          color=P.red_d, taper=(0.1, 0.1))
    d.outline(sheet, 'o_sheet', w=2.8, smooth=False, breaks=3)


def _jag(y0, y1, x, amp, n, r):
    ys = np.linspace(y0, y1, n)
    xs = x + r.uniform(-amp, amp, n)
    xs[0] = x
    xs[-1] = x
    return np.c_[xs, ys]


def order_torn(d, side):
    r = d.r('torn_edge')          # same edge for both halves, so they fit
    edge = _jag(-104, 104, 0, 7, 15, r)
    if side == 'l':
        sheet = np.vstack([[(-80, -102), (0, -104)], edge[1:-1], [(0, 104), (-78, 102)]])
        x0, x1 = -66, -8
        kk = 'tl'
    else:
        sheet = np.vstack([[(0, -104), (82, -103)], [(80, 102), (0, 104)], edge[::-1][1:-1]])
        x0, x1 = 8, 66
        kk = 'tr'
    d.fill(sheet, P.cream, (kk, 'sheet'), smooth=False, jitter=0.5)
    tex.hard_shadow(d, (kk, 'fold'), sheet, (-90, -10), (90, 6), (0, 90), P.cream_d)
    scribble_lines(d, (kk, 'txt'), x0, x1, -84, 10, 15, w=1.2, wobble=3)
    if side == 'r':
        # broken half of the seal at the top-left of the right half
        seal = np.array([(2, -90), (22, -96), (30, -82), (22, -70), (4, -72)])
        solid(d, seal, P.red, (kk, 'seal'), w=2.0, shade=P.red_d, edge=((0, -74), (30, -92)), side=(25, -60),
              smooth=False)
    else:
        seal = np.array([(-2, -90), (-18, -94), (-24, -80), (-14, -70), (-2, -72)])
        solid(d, seal, P.red, (kk, 'seal'), w=2.0, shade=P.red_d, edge=((0, -74), (-24, -92)), side=(-20, -60),
              smooth=False)
    d.outline(sheet, (kk, 'ol'), w=2.6, smooth=False, breaks=3)
    # tiny paper fibres on the torn edge
    for i, p in enumerate(edge[1:-1:2]):
        sgn = 1 if side == 'l' else -1
        d.fine([p, p + np.array([sgn * 5, r.uniform(-3, 3)])], (kk, 'fib', i), w=0.9)


# ------------------------------------------------------------------ linstock
def linstock(d):
    staff = tube([(0, 380), (2, 60), (0, -240)], 16, 13)
    solid(d, staff, P.ochre_d, 'ls_staff', w=3.0, smooth=False)
    d.fill(tube([(-3, 370), (-2, -230)], 4, smooth=False), P.ochre, 'ls_lit', smooth=False, jitter=0.1)
    for k in range(5):
        y = 300 - k * 120
        d.fine([(-4, y), (2, y - 16)], ('ls_g', k), w=1.0)
    # forked iron head
    fork = np.array([(-10, -236), (10, -236), (12, -262), (42, -300), (30, -306), (6, -270), (-4, -268),
                     (-26, -306), (-38, -298), (-10, -262)])
    solid(d, fork, P.cobalt_dd, 'ls_fork', w=2.4, smooth=False)
    # slow match coiled round the right prong, glowing end
    match = [(-30, -300), (-10, -320), (16, -318), (36, -306), (40, -320), (34, -332)]
    d.ink(match, 'ls_match', w=6.5, color=P.cream_d, taper=(0.1, 0.1))
    d.ink(match, 'ls_match_ink', w=1.4, color=INK, alpha=0.7, taper=(0.1, 0.1))
    gx, gy = 36, -336
    d.fill(el(gx, gy, 70, 70, 0, 28), P.salmon_light, 'ls_glow3', alpha=0.22, jitter=0.6)
    d.fill(el(gx, gy, 40, 40, 0, 24), P.pink_light, 'ls_glow2', alpha=0.45, jitter=0.5)
    d.fill(el(gx, gy, 14, 12, 0.3, 14), P.ochre_l, 'ls_core', jitter=0.3)
    d.dot(gx + 2, gy - 2, 5, P.cream, 'ls_hot')
    d.glint(gx + 4, gy - 6, 16, 'ls_glint')
    # a curl of smoke
    d.fine([(gx, gy - 20), (gx - 12, gy - 50), (gx + 6, gy - 78), (gx - 8, gy - 110)], 'ls_smoke', w=2.0,
           color=P.lilac_d, alpha=0.9)


# ------------------------------------------------------------------ bucket
def bucket(d):
    body = np.array([(-100, -188), (100, -188), (82, -4), (-82, -4)])
    solid(d, body, P.ochre, 'bk_body', w=0, smooth=False)
    tex.hard_shadow(d, 'bk_sh', body, (30, -200), (70, 10), (100, -100), P.ochre_d)
    for k, x in enumerate(np.linspace(-70, 70, 6)):
        d.ink([(x * 1.0, -184), (x * 0.82, -6)], ('bk_seam', k), w=1.8, taper=(0.05, 0.05), wobble=0.4)
        d.fine([(x * 0.94 + 9, -120), (x * 0.94 + 13, -100)], ('bk_grain', k), w=1.0)
    for k, y in enumerate((-152, -42)):
        t = (y + 188) / 184
        hw = 100 - 18 * t
        hoop = np.array([(-hw - 2, y - 9), (hw + 2, y - 9), (hw + 1, y + 9), (-hw - 1, y + 9)])
        d.fill(hoop, P.cobalt_dd, ('bk_hoop', k), smooth=False)
        d.outline(hoop, ('bk_hoop', k), w=1.8, smooth=False)
    d.outline(body, 'bk_body', w=3.4, smooth=False)
    # water in the top
    top = el(0, -188, 100, 26, 0, 32)
    d.fill(top, P.ochre_d, 'bk_inner', jitter=0.3)
    water = el(0, -184, 90, 20, 0, 28)
    d.fill(water, P.cobalt, 'bk_water', jitter=0.3)
    d.fill(el(-22, -188, 40, 6, 0, 16), P.peri, 'bk_water_l', jitter=0.2)
    tex.wave_ticks(d, 'bk_waves', water, 5, length=16, w=1.3, color=P.sky, alpha=0.9)
    d.ink(np.vstack([top, top[:1]]), 'bk_rim', w=3.0, smooth=True, taper=(0.02, 0.02))
    # rope handle
    d.ink([(-96, -176), (-80, -270), (0, -300), (80, -270), (96, -176)], 'bk_rope', w=4.2, color=P.ochre_d,
          taper=(0.1, 0.1))
    d.ink([(-96, -176), (-80, -270), (0, -300), (80, -270), (96, -176)], 'bk_rope_ink', w=1.2, alpha=0.8,
          taper=(0.1, 0.1))


# ------------------------------------------------------------------ mug
def mug(d):
    body = np.array([(-40, -112), (40, -112), (44, -4), (-44, -4)])
    solid(d, body, P.lilac_d, 'mg_body', w=0, smooth=False)
    tex.hard_shadow(d, 'mg_sh', body, (12, -130), (22, 10), (60, -60), P.peri)
    d.fill(np.array([(-30, -104), (-20, -104), (-18, -12), (-30, -12)]), P.lilac, 'mg_hl', smooth=False)
    for k, y in enumerate((-96, -22)):
        d.fine([(-42, y), (42, y)], ('mg_band', k), w=1.4, color=P.cobalt_d, alpha=0.7)
    # handle
    handle = tube([(40, -94), (72, -88), (78, -54), (64, -30), (42, -26)], 13, 11)
    solid(d, handle, P.lilac_d, 'mg_handle', w=2.6, smooth=False)
    d.outline(body, 'mg_body', w=3.2, smooth=False)
    # foam
    foam = np.array([(-46, -110), (-38, -128), (-18, -134), (0, -126), (18, -136), (40, -126), (48, -110),
                     (30, -104), (-30, -104)])
    tex.barbed(d, 'mg_foam', foam, P.cream, spike=5, every=11, ink_w=2.2, jitter=0.6)
    d.glint(-24, -70, 10, 'mg_glint')


# ------------------------------------------------------------------ map pins
def _wave(pts, amp=6.0, per=60.0):
    pts = np.asarray(pts, float).copy()
    pts[:, 1] += amp * np.sin(pts[:, 0] / per * np.pi)
    return pts


def _rect(x0, y0, x1, y1, n=8):
    top = np.c_[np.linspace(x0, x1, n), np.full(n, y0)]
    right = np.c_[np.full(3, x1), np.linspace(y0, y1, 3)][1:]
    bot = np.c_[np.linspace(x1, x0, n), np.full(n, y1)][1:]
    left = np.c_[np.full(3, x0), np.linspace(y1, y0, 3)][1:-1]
    return np.vstack([top, right, bot, left])


def _pin_needle(d, key, head_color):
    needle = tube([(0, 0), (0, -205)], 4, 6, smooth=False)
    d.fill(needle, P.cobalt_dd, (key, 'needle'), smooth=False, jitter=0.1)
    d.fine([(0, -8), (0, -200)], (key, 'needle_l'), w=0.9, color=P.lilac, alpha=0.8)
    d.ink([(0, -2), (0, 6)], (key, 'tip'), w=2.0, taper=(0.0, 1.0))
    head = el(0, -212, 13, 13, 0, 16)
    solid(d, head, head_color, (key, 'head'), w=2.2)
    d.glint(-4, -217, 6, (key, 'head_glint'))


def pin_uk(d):
    x0, y0, x1, y1 = 4, -204, 134, -124
    fl = _wave(_rect(x0, y0, x1, y1))
    d.fill(fl, P.cobalt, 'uk_field', smooth=False, jitter=0.3)
    d.begin_clip(fl, 'uk_clip', jitter=0, smooth=False)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for k, (a, b) in enumerate((((x0, y0), (x1, y1)), ((x0, y1), (x1, y0)))):
        dv = np.array(b, float) - np.array(a, float)
        dv /= np.hypot(*dv)
        nv = np.array([-dv[1], dv[0]])
        A, B = np.array(a, float) - dv * 20, np.array(b, float) + dv * 20
        d.fill_exact(_wave(np.array([A + nv * 11, B + nv * 11, B - nv * 11, A - nv * 11])), P.cream)
        d.fill_exact(_wave(np.array([A + nv * 4, B + nv * 4, B, A])), P.red)
    d.fill_exact(_wave(np.array([(cx - 15, y0 - 10), (cx + 15, y0 - 10), (cx + 15, y1 + 10), (cx - 15, y1 + 10)])), P.cream)
    d.fill_exact(_wave(np.array([(x0 - 10, cy - 13), (x1 + 10, cy - 13), (x1 + 10, cy + 13), (x0 - 10, cy + 13)])), P.cream)
    d.fill_exact(_wave(np.array([(cx - 8, y0 - 10), (cx + 8, y0 - 10), (cx + 8, y1 + 10), (cx - 8, y1 + 10)])), P.red)
    d.fill_exact(_wave(np.array([(x0 - 10, cy - 7), (x1 + 10, cy - 7), (x1 + 10, cy + 7), (x0 - 10, cy + 7)])), P.red)
    d.end()
    d.outline(fl, 'uk_flag', w=2.6, smooth=False)
    _pin_needle(d, 'uk', P.red)


def pin_us(d):
    x0, y0, x1, y1 = 4, -204, 134, -124
    fl = _wave(_rect(x0, y0, x1, y1))
    d.fill(fl, P.cream, 'us_field', smooth=False, jitter=0.3)
    d.begin_clip(fl, 'us_clip', jitter=0, smooth=False)
    sh = (y1 - y0) / 13
    for k in range(0, 13, 2):
        ya, yb = y0 + k * sh, y0 + (k + 1) * sh
        d.fill_exact(_wave(np.array([(x0 - 5, ya), (x1 + 5, ya), (x1 + 5, yb), (x0 - 5, yb)])), P.red)
    cw, ch = (x1 - x0) * 0.42, sh * 7
    canton = _wave(np.array([(x0 - 5, y0 - 5), (x0 + cw, y0 - 5), (x0 + cw, y0 + ch), (x0 - 5, y0 + ch)]))
    d.fill_exact(canton, P.cobalt)
    for i in range(4):
        for j in range(5):
            sx = x0 + 6 + j * (cw - 10) / 4.5
            sy = y0 + 6 + i * (ch - 10) / 3.3
            sy += 6 * np.sin(sx / 60 * np.pi)
            d.dot(sx, sy, 1.9, P.cream, ('us_star', i, j))
    d.end()
    d.outline(fl, 'us_flag', w=2.6, smooth=False)
    _pin_needle(d, 'us', P.cobalt)


# ------------------------------------------------------------------ rowboat
def rowboat(d):
    gun_top = np.array([(-860, -262), (-400, -232), (0, -226), (420, -246), (760, -292), (880, -352)])
    keel = np.array([(880, -352), (850, -230), (760, -110), (400, -30), (0, -6), (-500, -18), (-800, -60),
                     (-845, -140)])
    hull = np.vstack([gun_top, keel[1:]])
    d.fill(hull, P.ochre_d, 'rb_hull', smooth=True, jitter=0.6)
    d.begin_clip(hull, 'rb_clip', jitter=0)
    # top strake lit, waterline shadow (blue-violet)
    d.fill(np.vstack([gun_top + (0, -6), (gun_top + (0, 58))[::-1]]), P.ochre, 'rb_top', smooth=True)
    d.fill(np.array([(-900, -70), (0, -40), (900, -150), (900, 40), (-900, 40)]), P.violet, 'rb_shadow',
           alpha=0.55, smooth=False)
    # clinker strakes: each overlapping plank edge with a thin shadow under it
    for k in range(1, 6):
        t = k / 6
        line = gun_top * (1 - t) + np.array([(-850, -100), (-400, -40), (0, -20), (420, -50), (760, -140),
                                             (860, -270)]) * t
        d.ink(line, ('rb_strake', k), w=2.0, taper=(0.05, 0.05), wobble=0.5)
        d.fill(np.vstack([line, (line + (0, 7))[::-1]]), P.cobalt_dd, ('rb_strake_sh', k), alpha=0.35,
               smooth=True, jitter=0.2)
    r = d.r('rb_grain')
    for k in range(18):
        x = r.uniform(-780, 780)
        y = r.uniform(-200, -50) + abs(x) * 0.05
        d.fine([(x, y), (x + 20, y - 1), (x + 38, y + 1)], ('rb_g', k), w=1.1)
    d.end()
    d.outline(hull, 'rb_hull', w=4.2, breaks=3)
    # gunwale rail + oarlocks + oar
    d.ink(gun_top, 'rb_rail', w=6.5, color=P.ochre_l, taper=(0.02, 0.02))
    d.ink(gun_top + (0, -4), 'rb_rail_ink', w=2.0, taper=(0.05, 0.05))
    for k, x in enumerate((-220, 260)):
        y = np.interp(x, gun_top[:, 0], gun_top[:, 1])
        d.ink([(x - 10, y - 2), (x - 12, y - 24), (x + 12, y - 24), (x + 10, y - 2)], ('rb_lock', k), w=2.6,
              taper=(0.1, 0.1))
    oar = tube([(-600, -440), (420, -150)], 13, 13, smooth=False)
    solid(d, oar, P.ochre, 'rb_oar', w=2.6, smooth=False)
    blade = np.array([(380, -170), (560, -112), (570, -70), (390, -126)])
    solid(d, blade, P.ochre, 'rb_blade', w=2.8, shade=P.ochre_d, edge=((380, -150), (580, -90)), side=(480, -50),
          smooth=False)


# ------------------------------------------------------------------ cannons
def _wheel(d, key, cx, cy, R, shaded=False, spokes=12):
    tire = ring_poly(cx, cy, R, R, R - 16, R - 16)
    d.fill_d(tire, P.cobalt_dd, rule='evenodd')
    fel = ring_poly(cx, cy, R - 16, R - 16, R - 42, R - 42)
    d.fill_d(fel, P.ochre_d if not shaded else P.red_d, rule='evenodd')
    for k in range(spokes):
        a = 2 * np.pi * k / spokes + 0.13
        sp = tube([(cx + np.cos(a) * 30, cy + np.sin(a) * 30), (cx + np.cos(a) * (R - 36), cy + np.sin(a) * (R - 36))],
                  16, 11, smooth=False)
        d.fill(sp, P.ochre_d if not shaded else P.red_d, (key, 'spoke', k), smooth=False, jitter=0.2)
        d.outline(sp, (key, 'spoke', k), w=1.8, smooth=False, breaks=1)
    hub = el(cx, cy, 42, 42, 0, 20)
    solid(d, hub, P.cobalt_dd, (key, 'hub'), w=2.6)
    d.fill(el(cx - 8, cy - 8, 16, 16, 0, 12), P.violet, (key, 'hub_l'), jitter=0.2)
    for rr in (R, R - 16, R - 42):
        c = el(cx, cy, rr, rr, 0, 48)
        d.ink(np.vstack([c, c[:1]]), (key, 'rim', rr), w=2.6 if rr == R else 1.8, taper=(0.02, 0.02))
    if not shaded:
        arc = K.arc_pts(cx, cy, R - 6, R - 6, -2.6, -1.2, 14)
        d.ink(arc, (key, 'tire_glint'), w=3.0, color=P.violet, taper=(0.4, 0.4))


def cannon_field(d):
    _wheel(d, 'cf_far', -40, -306, 280, shaded=True)
    trail = np.array([(-60, -330), (40, -360), (60, -300), (-700, -40), (-740, -6), (-760, -40)])
    solid(d, trail, P.cobalt_d, 'cf_trail', w=3.6, shade=P.cobalt_dd, edge=((-760, -20), (60, -320)),
          side=(-400, 0), smooth=False)
    d.fill(np.array([(-748, -46), (-700, -60), (-690, -20), (-740, -4)]), P.cobalt_dd, 'cf_trail_plate', smooth=False)
    # bronze barrel (Napoleon), muzzle +x, slightly raised
    axis = np.array([(-250, -392), (700, -446)])
    dv = (axis[1] - axis[0]) / np.hypot(*(axis[1] - axis[0]))
    nv = np.array([-dv[1], dv[0]])
    prof = [(0.0, 48), (0.08, 52), (0.1, 46), (0.55, 40), (0.88, 33), (0.93, 38), (1.0, 38)]
    top = [axis[0] + dv * u * 950 + nv * -r for u, r in prof]
    bot = [axis[0] + dv * u * 950 + nv * r for u, r in prof][::-1]
    barrel = np.array(top + bot)
    solid(d, barrel, P.ochre_d, 'cf_barrel', w=3.6, smooth=False, jitter=0.4)
    d.begin_clip(barrel, 'cf_b_clip', jitter=0, smooth=False)
    lit = np.array([axis[0] + nv * -60, axis[1] + nv * -60, axis[1] + nv * -14, axis[0] + nv * -20])
    d.fill(lit, P.ochre, 'cf_barrel_lit', smooth=False)
    d.end()
    knob = el(*(axis[0] - dv * 30), 22, 22, 0, 14)
    solid(d, knob, P.ochre_d, 'cf_knob', w=2.4)
    for k, u in enumerate((0.09, 0.9)):
        c = axis[0] + dv * u * 950
        d.ink([c + nv * -50, c + nv * 50], ('cf_ring', k), w=2.2, taper=(0.1, 0.1))
    d.glint(*(axis[0] + dv * 760 + nv * -30), 16, 'cf_glint')
    # muzzle mouth
    mz = axis[1] + dv * 0
    d.fill(el(mz[0], mz[1], 10, 30, np.arctan2(dv[1], dv[0]), 16), P.ink, 'cf_bore', jitter=0.2)
    # cheek of the carriage over the barrel trunnion
    cheek = np.array([(-140, -430), (60, -460), (110, -380), (90, -310), (-120, -300)])
    solid(d, cheek, P.cobalt_d, 'cf_cheek', w=3.2, shade=P.cobalt_dd, edge=((-160, -330), (120, -400)),
          side=(0, -250), smooth=False)
    d.dot(10, -410, 13, P.cobalt_dd, 'cf_trunnion')
    _wheel(d, 'cf_near', 0, -290, 290)


def cannon_naval(d):
    # truck carriage (wood) on small wheels
    car = np.array([(-430, -150), (-430, -250), (-300, -250), (-300, -310), (-120, -310), (-120, -370),
                    (120, -370), (130, -150)])
    solid(d, car, P.ochre_d, 'cn_car', w=3.6, shade=P.red_d, edge=((-460, -170), (160, -230)), side=(0, -100),
          smooth=False)
    r = d.r('cn_grain')
    for k in range(10):
        x, y = r.uniform(-400, 100), r.uniform(-340, -170)
        d.fine([(x, y), (x + 24, y - 1), (x + 44, y + 1)], ('cn_g', k), w=1.1)
    for k, (cx, rr) in enumerate(((-320, 78), (40, 82))):
        w_ = el(cx, -rr, rr, rr, 0, 24)
        solid(d, w_, P.ochre_d, ('cn_truck', k), w=3.0, shade=P.red_d, edge=((cx - rr, 0), (cx + rr, -rr * 2)),
              side=(cx + rr, 0))
        d.dot(cx, -rr, 14, P.cobalt_dd, ('cn_axle', k))
    # iron barrel, cobalt with violet light
    axis = np.array([(-470, -430), (740, -470)])
    dv = (axis[1] - axis[0]) / np.hypot(*(axis[1] - axis[0]))
    nv = np.array([-dv[1], dv[0]])
    L = np.hypot(*(axis[1] - axis[0]))
    prof = [(0.0, 50), (0.03, 70), (0.07, 74), (0.09, 64), (0.4, 58), (0.42, 54), (0.85, 44), (0.92, 44),
            (0.94, 52), (1.0, 52)]
    top = [axis[0] + dv * u * L + nv * -rr for u, rr in prof]
    bot = [axis[0] + dv * u * L + nv * rr for u, rr in prof][::-1]
    barrel = np.array(top + bot)
    solid(d, barrel, P.cobalt_dd, 'cn_barrel', w=3.6, smooth=False, jitter=0.4)
    d.begin_clip(barrel, 'cn_b_clip', jitter=0, smooth=False)
    lit = np.array([axis[0] + nv * -90, axis[1] + nv * -90, axis[1] + nv * -26, axis[0] + nv * -36])
    d.fill(lit, P.violet, 'cn_barrel_lit', smooth=False)
    d.end()
    for k, u in enumerate((0.08, 0.41, 0.93)):
        c = axis[0] + dv * u * L
        d.ink([c + nv * -76, c + nv * 76], ('cn_ring', k), w=2.4, taper=(0.1, 0.1))
    casc = el(*(axis[0] - dv * 36), 26, 26, 0, 14)
    solid(d, casc, P.cobalt_dd, 'cn_casc', w=2.4)
    d.fill(el(axis[1][0], axis[1][1], 14, 46, np.arctan2(dv[1], dv[0]), 18), P.ink, 'cn_bore', jitter=0.2)
    d.glint(*(axis[0] + dv * 0.7 * L + nv * -40), 18, 'cn_glint')
    # breeching rope
    d.ink([(-500, -432), (-540, -380), (-470, -300), (-420, -240)], 'cn_rope', w=9, color=P.ochre_l,
          taper=(0.05, 0.05))
    d.ink([(-500, -432), (-540, -380), (-470, -300), (-420, -240)], 'cn_rope_ink', w=1.6, alpha=0.8,
          taper=(0.05, 0.05))


# ------------------------------------------------------------------ grave
def grave(d):
    mound = np.array([(-250, 10), (-200, -40), (-90, -76), (40, -84), (160, -60), (240, -18), (250, 10)])
    solid(d, mound, P.ochre_d, 'gr_mound', w=3.4, shade=P.violet, edge=((-260, -20), (260, -60)), side=(0, 40),
          smooth=True)
    tex.ticks(d, 'gr_clods', mound, 18, length=7, ang=-0.2, w=1.4, color=INK, alpha=0.6)
    # wooden marker with a pointed top
    plank = np.array([(-38, -70), (-36, -330), (0, -372), (36, -330), (38, -70)])
    solid(d, plank, P.ochre, 'gr_plank', w=3.6, shade=P.ochre_d, edge=((10, -400), (14, -60)), side=(40, -200),
          smooth=False)
    for k in range(4):
        y = -110 - k * 52
        d.fine([(-28, y), (-8, y - 3), (14, y + 2)], ('gr_grain', k), w=1.1)
    # the pig, scratched into the board
    pig = np.array([(-28, -226), (-18, -256), (10, -262), (24, -250), (30, -238), (26, -218), (10, -210),
                    (-16, -208)])
    d.ink(np.vstack([pig, pig[:1]]), 'gr_pig', w=2.6, taper=(0.05, 0.05), smooth=True)
    for k, x in enumerate((-18, -8, 8, 18)):
        d.ink([(x, -212), (x, -196)], ('gr_leg', k), w=2.2, taper=(0.1, 0.6), smooth=False)
    d.ink([(-28, -234), (-38, -242), (-36, -230)], 'gr_tail', w=2.0, taper=(0.1, 0.8))
    d.dot(19, -244, 2.4, INK, 'gr_eye')
    d.ink([(26, -252), (32, -266), (21, -256)], 'gr_ear', w=2.0, taper=(0.1, 0.6))
    d.ink([(28, -236), (36, -232)], 'gr_snout', w=2.0, taper=(0.1, 0.4))
    # a little halo scratched above it
    d.ink(np.vstack([el(2, -282, 18, 5, 0, 16), el(2, -282, 18, 5, 0, 16)[:1]]), 'gr_halo', w=1.8,
          taper=(0.05, 0.05))
    # a crack in the board
    tex.crack(d, 'gr_crack', (-20, -330), 1.4, 46, w=1.3, branch=0.2)
    # potato plant beside it
    stem = [(120, -70), (126, -150), (118, -220)]
    d.ink(stem, 'gr_stem', w=3.2, color=P.cobalt_d, taper=(0.1, 0.5))
    for k, (x, y, a) in enumerate(((122, -120, -0.5), (126, -160, 0.45 + np.pi), (118, -200, -0.35),
                                   (120, -226, 0.3 + np.pi))):
        L = 64
        tip = np.array([x + np.cos(a) * L, y + np.sin(a) * L * 0.6])
        base = np.array([x, y])
        dv = (tip - base) / np.hypot(*(tip - base))
        nv = np.array([-dv[1], dv[0]])
        leaf = np.array([base, base + dv * L * 0.3 + nv * 16, base + dv * L * 0.7 + nv * 13, tip,
                         base + dv * L * 0.7 - nv * 11, base + dv * L * 0.3 - nv * 14])
        solid(d, leaf, P.violet, ('gr_leaf', k), w=2.2, shade=P.cobalt_d, edge=(base, tip), side=base - nv * 30)
        d.fine([base, tip], ('gr_vein', k), w=1.1, color=P.cobalt_dd)
    fl = el(116, -238, 11, 9, 0, 10)
    solid(d, fl, P.cream, 'gr_flower', w=1.8)
    d.dot(116, -238, 3.4, P.ochre, 'gr_fc')


# ------------------------------------------------------------------ desk things
def quill(d):
    shaft = tube([(0, 0), (-30, -120), (-66, -270)], 5, 3)
    d.fill(shaft, P.cream_d, 'ql_shaft', smooth=False)
    vane_l = np.array([(-22, -70), (-58, -110), (-92, -190), (-96, -250), (-68, -276), (-44, -200), (-28, -110)])
    vane_r = np.array([(-22, -70), (-12, -120), (-26, -200), (-56, -268), (-66, -276), (-44, -200), (-28, -110)])
    for k, v in enumerate((vane_l, vane_r)):
        solid(d, v, P.cream, ('ql_vane', k), w=2.4, shade=P.lilac if k == 0 else None,
              edge=((-120, -150), (0, -200)) if k == 0 else None, side=(-120, -100))
        tex.dash_rows(d, ('ql_barbs', k), v, spacing=7, dash=10, ang=-2.2 if k == 0 else -1.0, w=1.0,
                      color=FINE, alpha=0.5)
    d.ink([(-2, 4), (-30, -120), (-64, -268)], 'ql_shaft_ink', w=1.6, taper=(0.4, 0.6))
    nib = np.array([(-6, -36), (6, -34), (2, 6)])
    d.fill(nib, P.ink, 'ql_nib', smooth=False)


def stamp(d):
    knob = el(0, -160, 30, 26, 0, 18)
    solid(d, knob, P.ochre_d, 'st_knob', w=2.8, shade=P.red_d, edge=((-40, -150), (40, -170)), side=(0, -120))
    neck = tube([(0, -138), (0, -96)], 22, 30, smooth=False)
    solid(d, neck, P.ochre_d, 'st_neck', w=2.4, smooth=False)
    body = np.array([(-58, -98), (58, -98), (64, -32), (-64, -32)])
    solid(d, body, P.ochre, 'st_body', w=3.0, shade=P.ochre_d, edge=((20, -110), (30, -20)), side=(70, -60),
          smooth=False)
    base = np.array([(-68, -32), (68, -32), (68, -2), (-68, -2)])
    solid(d, base, P.red_d, 'st_base', w=2.8, smooth=False)
    d.glint(-34, -80, 10, 'st_glint')


def lantern(d):
    glow = el(0, -10, 120, 120, 0, 32)
    d.fill(glow, P.salmon_light, 'ln_glow', alpha=0.2, jitter=0.6)
    d.fill(el(0, -10, 76, 76, 0, 28), P.pink_light, 'ln_glow2', alpha=0.32, jitter=0.5)
    handle = [(-26, -112), (-30, -150), (0, -168), (30, -150), (26, -112)]
    d.ink(handle, 'ln_handle', w=6, color=P.ochre_d, taper=(0.05, 0.05))
    d.ink(handle, 'ln_handle_i', w=1.5, alpha=0.8, taper=(0.05, 0.05))
    cap = np.array([(-46, -84), (-20, -118), (20, -118), (46, -84)])
    solid(d, cap, P.ochre_d, 'ln_cap', w=2.8, smooth=False)
    glass = np.array([(-46, -84), (46, -84), (52, 62), (-52, 62)])
    d.fill(glass, P.salmon_light, 'ln_glass', smooth=False)
    d.fill(el(0, -6, 22, 40, 0, 16), P.pink_light, 'ln_inner', jitter=0.3)
    flame = np.array([(0, -46), (12, -16), (8, 8), (-8, 8), (-12, -16)])
    d.fill(flame, P.ochre_l, 'ln_flame', jitter=0.3)
    d.fill(el(0, 0, 5, 10, 0, 10), P.cream, 'ln_flame_core', jitter=0.2)
    for k, x in enumerate((-48, -16, 16, 48)):
        xb = x * 1.1
        d.ink([(x, -84), (xb, 62)], ('ln_bar', k), w=4.0 if abs(x) > 40 else 2.6, color=P.ochre_d,
              taper=(0.02, 0.02))
    base = np.array([(-58, 60), (58, 60), (50, 96), (-50, 96)])
    solid(d, base, P.ochre_d, 'ln_base', w=2.8, smooth=False)
    d.outline(glass, 'ln_glass', w=2.6, smooth=False)
    d.glint(-26, -40, 15, 'ln_glint')


# ------------------------------------------------------------------ smoke / steam / dirt / fireworks
def _puff_cluster(d, key, circles, fill, shade, ink_w=3.0, ink_color=INK, alpha=1.0, shade_cut=0.15):
    """Union outline trick: ink every circle slightly larger first, then fill them all; one hard
    diagonal shadow across the whole cluster, clipped to the union of the circles."""
    if alpha < 0.999:
        d.begin_group(opacity=alpha)
    if ink_w > 0:
        for i, (x, y, rr) in enumerate(circles):
            c = K.ellipse_pts(x, y, rr + ink_w * 0.55 * d.pen, rr + ink_w * 0.55 * d.pen, 0, 26)
            d.fill(c, ink_color, (key, 'ink', i), jitter=0.4)
    for i, (x, y, rr) in enumerate(circles):
        d.fill(K.ellipse_pts(x, y, rr, rr, 0, 26), fill, (key, 'fill', i), jitter=0.3)
    if shade is not None:
        union = ''.join(K.poly_d(K.ellipse_pts(x, y, rr, rr, 0, 26)) for (x, y, rr) in circles)
        xs = [c[0] for c in circles]
        ys = [c[1] for c in circles]
        rs = [c[2] for c in circles]
        x0, x1 = min(xs) - max(rs), max(xs) + max(rs)
        y0, y1 = min(ys) - max(rs), max(ys) + max(rs)
        ym = y0 + (y1 - y0) * (0.5 + shade_cut)
        p0 = np.array([x0 - 50, ym + (y1 - y0) * 0.18])
        p1 = np.array([x1 + 50, ym - (y1 - y0) * 0.18])
        dv = (p1 - p0) / np.hypot(*(p1 - p0))
        nv = np.array([-dv[1], dv[0]])
        if nv[1] < 0:
            nv = -nv
        quad = np.array([p0, p1, p1 + nv * 4000, p0 + nv * 4000])
        d.begin_clip(union, (key, 'uclip'))
        d.fill_exact(quad, shade)
        d.end()
        # a few bottom crescents for volume
        for i, (x, y, rr) in enumerate(circles):
            if y + rr > ym:
                arc = K.arc_pts(x, y, rr * 0.82, rr * 0.82, 0.5, 2.4, 10)
                d.fine(arc, (key, 'cres', i), w=1.3, color=P.lilac_d, alpha=0.9)
    if alpha < 0.999:
        d.end()


def _smoke(size, key):
    def fn(d):
        r = d.r(key, 'layout')
        n = {'a': 4, 'b': 7, 'c': 11}[size]
        R = {'a': 46, 'b': 78, 'c': 118}[size]
        circles = []
        for i in range(n):
            a = r.uniform(0, 2 * np.pi)
            dist = R * np.sqrt(r.uniform(0.0, 1.0)) * 0.9
            rr = R * r.uniform(0.42, 0.7)
            circles.append((np.cos(a) * dist, -R - np.sin(a) * dist * 0.8, rr))
        _puff_cluster(d, key, circles, P.cream, P.lilac, ink_w=3.2)
        # a couple of detached wisps
        for i in range(2 if size != 'a' else 1):
            x = r.uniform(-R, R)
            y = -R * 2.2 - r.uniform(0, R * 0.5)
            _puff_cluster(d, (key, 'w', i), [(x, y, R * 0.22)], P.cream, P.lilac, ink_w=2.4)
    R = {'a': 46, 'b': 78, 'c': 118}[size]
    return dict(draw=fn, box=(-R * 2.3, -R * 3.4, R * 2.3, R * 0.6), pivot=(0, 0))


def _steam(size, key):
    def fn(d):
        r = d.r(key, 'layout')
        n = 5 if size == 'a' else 8
        H = 160 if size == 'a' else 260
        circles = []
        for i in range(n):
            t = i / (n - 1)
            x = np.sin(t * 5 + r.uniform(0, 1)) * 18 * (1 + t)
            circles.append((x, -t * H, 16 + 26 * t))
        _puff_cluster(d, key, circles, P.cream, None, ink_w=2.2, ink_color=P.lilac_d, alpha=0.8)
        for i in range(3):
            x0 = r.uniform(-30, 30)
            d.fine([(x0, -H * 0.2), (x0 - 16, -H * 0.5), (x0 + 10, -H * 0.8), (x0 - 6, -H * 1.05)],
                   (key, 'curl', i), w=1.6, color=P.lilac_d, alpha=0.8)
    H = 160 if size == 'a' else 260
    return dict(draw=fn, box=(-110, -H - 90, 110, 40), pivot=(0, 0))


def _dirt(size, key):
    def fn(d):
        r = d.r(key, 'layout')
        n = 7 if size == 'a' else 12
        spread = 120 if size == 'a' else 220
        hgt = 110 if size == 'a' else 240
        for i in range(n):
            x = r.uniform(-spread, spread)
            y = -r.uniform(10, hgt)
            rr = r.uniform(9, 22)
            clod = K.ellipse_pts(x, y, rr, rr * r.uniform(0.6, 0.9), r.uniform(0, 3), 9, wob=0.25, r=r)
            solid(d, clod, P.ochre_d, (key, 'clod', i), w=2.2, shade=P.violet,
                  edge=((x - rr, y + rr * 0.2), (x + rr, y - rr * 0.3)), side=(x + rr, y + rr))
            # motion dashes trailing down to the ground
            d.fine([(x - np.sign(x) * 6, y + rr + 4), (x - np.sign(x) * 14, y + rr + 22)], (key, 'dash', i), w=1.4,
                   color=INK, alpha=0.6)
        px = spread * (0.45 if size == 'a' else 0.2)
        potato(d, (key, 'potato'), px, -hgt * 1.05, 30, 21, 0.9)
        d.fine([(px - 10, -hgt * 1.05 + 30), (px - 24, -hgt * 1.05 + 60)], (key, 'pdash'), w=1.6, alpha=0.7)
    spread = 120 if size == 'a' else 220
    hgt = 110 if size == 'a' else 240
    return dict(draw=fn, box=(-spread - 60, -hgt * 1.05 - 70, spread + 60, 30), pivot=(0, 0))


def _firework(size, key):
    def fn(d):
        r = d.r(key, 'layout')
        n = 16 if size == 'a' else 26
        R = 120 if size == 'a' else 260
        cols = [P.ochre_l, P.cream, P.red, P.ochre]
        for i in range(n):
            a = 2 * np.pi * i / n + r.uniform(-0.08, 0.08)
            r0 = R * r.uniform(0.25, 0.4)
            r1 = R * r.uniform(0.75, 1.0)
            col = cols[i % len(cols)]
            # each ray is a few dashes
            for j in range(3):
                t0 = r0 + (r1 - r0) * j / 3
                t1 = t0 + (r1 - r0) / 3 * 0.65
                p0 = (np.cos(a) * t0, np.sin(a) * t0)
                p1 = (np.cos(a) * t1, np.sin(a) * t1)
                d.ink([p0, p1], (key, 'ray', i, j), w=(6.5 if size == 'b' else 5.0) - j * 1.2, color=col, taper=(0.3, 0.6), smooth=False)
            if size == 'b' and i % 3 == 0:
                x, y = np.cos(a) * r1 * 1.08, np.sin(a) * r1 * 1.08 + 40
                d.dot(x, y, 4.0, col, (key, 'spark', i))
                d.fine([(x, y - 6), (x, y - 26)], (key, 'trail', i), w=1.2, color=col, alpha=0.8)
        d.glint(0, 0, R * 0.16, (key, 'core'), color=P.cream)
    R = 120 if size == 'a' else 260
    return dict(draw=fn, box=(-R * 1.2, -R * 1.2, R * 1.2, R * 1.4), pivot=(0, 0))


# ------------------------------------------------------------------ bunting
def bunting(d):
    L = 1600
    xs = np.linspace(0, L, 60)
    sag = 120
    ys = sag * (1 - ((xs - L / 2) / (L / 2)) ** 2)
    rope = np.c_[xs, ys]
    cols = [P.red, P.cream, P.cobalt]
    n = 17
    for i in range(n):
        x0 = 30 + i * (L - 60) / n
        x1 = x0 + (L - 60) / n * 0.82
        y0 = np.interp(x0, xs, ys)
        y1 = np.interp(x1, xs, ys)
        tip = ((x0 + x1) / 2 + 4, (y0 + y1) / 2 + 92)
        tri = np.array([(x0, y0), (x1, y1), tip])
        solid(d, tri, cols[i % 3], ('bt_flag', i), w=2.2, smooth=False, jitter=0.3,
              shade=(P.red_d if i % 3 == 0 else (P.cream_d if i % 3 == 1 else P.cobalt_d)),
              edge=(((x0 + x1) / 2, (y0 + y1) / 2), tip), side=(x1, y1 + 60))
    d.ink(rope, 'bt_rope', w=2.6, taper=(0.02, 0.02))


def sack(d):
    body = np.array([(-170, -600), (-120, -560), (0, -545), (130, -562), (172, -604), (186, -420), (200, -120),
                     (176, -8), (60, 6), (-60, 8), (-180, -6), (-196, -140), (-188, -420)])
    solid(d, body, P.cream_d, 'sk_body', w=0, shade=P.ochre_d, edge=((40, -640), (110, 20)), side=(220, -300))
    tex.dash_rows(d, 'sk_weave', body, spacing=10, dash=6, ang=0.0, w=1.1, color=P.ochre_d, alpha=0.55)
    tex.dash_rows(d, 'sk_weave2', body, spacing=13, dash=5, ang=1.57, w=1.0, color=P.ochre_d, alpha=0.35)
    d.outline(body, 'sk_body', w=3.6, breaks=2)
    # open top: dark inside
    mouth = el(0, -588, 172, 34, 0.0, 30)
    d.fill(mouth, P.ochre_d, 'sk_mouth', jitter=0.4)
    d.fill(el(0, -582, 150, 22, 0, 26), P.red_d, 'sk_inside', alpha=0.6, jitter=0.4)
    d.ink(np.vstack([mouth, mouth[:1]]), 'sk_rim', w=3.0, taper=(0.02, 0.02))
    for k, (x0, y0, x1, y1) in enumerate(((-120, -480, -60, -300), (70, -500, 110, -330), (-40, -220, 20, -90))):
        d.fine([(x0, y0), ((x0 + x1) / 2 + 12, (y0 + y1) / 2), (x1, y1)], ('sk_fold', k), w=1.6)
    # stencil letters? no text: a patch instead
    patch = np.array([(40, -300), (110, -306), (114, -236), (44, -230)])
    d.fill(patch, P.ochre_l, 'sk_patch', smooth=False)
    for k in range(5):
        t = k / 4
        p = np.array([40, -300]) * (1 - t) + np.array([110, -306]) * t
        d.fine([p + (0, -3), p + (2, 5)], ('sk_st', k), w=1.1)


PROPS = {
    'potato_a': _potato_prop(34, 24, 0.2, 'potato_a'),
    'potato_b': _potato_prop(40, 26, -0.4, 'potato_b'),
    'potato_c': _potato_prop(28, 22, 0.9, 'potato_c'),
    'hoe': dict(draw=hoe, box=(-540, -40, 560, 180), pivot=(0, 0)),
    'rifle': dict(draw=rifle, box=(-310, -70, 640, 60), pivot=(0, 0), grip2=(300, 0), muzzle=(612, -20)),
    'coin': dict(draw=coin, box=(-26, -26, 26, 26), pivot=(0, 0)),
    'warrant': dict(draw=warrant, box=(-82, -110, 82, 124), pivot=(0, -60)),
    'order': dict(draw=order, box=(-90, -64, 90, 64), pivot=(0, 0)),
    'order_torn_l': dict(draw=lambda d: order_torn(d, 'l'), box=(-96, -118, 18, 118), pivot=(-66, 0)),
    'order_torn_r': dict(draw=lambda d: order_torn(d, 'r'), box=(-18, -118, 96, 118), pivot=(66, 0)),
    'linstock': dict(draw=linstock, box=(-110, -420, 120, 400), pivot=(0, 120), ember=(36, -336)),
    'bucket': dict(draw=bucket, box=(-120, -320, 120, 20), pivot=(0, 0)),
    'mug': dict(draw=mug, box=(-66, -150, 96, 14), pivot=(70, -60)),
    'pin_uk': dict(draw=pin_uk, box=(-30, -240, 150, 14), pivot=(0, 0)),
    'pin_us': dict(draw=pin_us, box=(-30, -240, 150, 14), pivot=(0, 0)),
    'rowboat': dict(draw=rowboat, box=(-900, -470, 920, 30), pivot=(0, 0)),
    'cannon_field': dict(draw=cannon_field, box=(-790, -760, 760, 24), pivot=(0, 0), muzzle=(700, -446)),
    'cannon_naval': dict(draw=cannon_naval, box=(-580, -560, 800, 24), pivot=(0, 0), muzzle=(740, -470)),
    'grave': dict(draw=grave, box=(-270, -400, 270, 30), pivot=(0, 0)),
    'quill': dict(draw=quill, box=(-120, -300, 30, 20), pivot=(-12, -50)),
    'stamp': dict(draw=stamp, box=(-80, -200, 80, 14), pivot=(0, -160)),
    'lantern': dict(draw=lantern, box=(-130, -180, 130, 140), pivot=(0, -168)),
    'smoke_a': _smoke('a', 'smoke_a'),
    'smoke_b': _smoke('b', 'smoke_b'),
    'smoke_c': _smoke('c', 'smoke_c'),
    'steam_a': _steam('a', 'steam_a'),
    'steam_b': _steam('b', 'steam_b'),
    'dirt_a': _dirt('a', 'dirt_a'),
    'dirt_b': _dirt('b', 'dirt_b'),
    'firework_a': _firework('a', 'firework_a'),
    'firework_b': _firework('b', 'firework_b'),
    'bunting': dict(draw=bunting, box=(-20, -30, 1620, 260), pivot=(0, 0)),
    'sack': dict(draw=sack, box=(-220, -660, 230, 24), pivot=(0, 0)),
}
