"""FARM: Lyman Cutlar's potato patch, San Juan Island, August 1859.

Layers, back to front: sky, far (mountain + strait), back (forest edge + Belle Vue
farm), pasture (HBC side, BEHIND the fence: Griffin and sheep stand here), fence
(an occluder: draw characters on the pasture side before it), mid (the patch,
cabin, stump: Cutlar and the boar stand here), fore (front=True: big leaves and
clods framing the bottom corners).

Light from the upper left, by day and by dusk (sun low on the left at dusk).
"""
import numpy as np
from kit import ink as K
from kit import tex
from kit.palette import P
from kit.ink import INK, FINE
from . import _common as C

NAME = 'farm'
LIGHTS = ('day', 'dusk')
REF = (0.0, 0.0)
CHAR_SCALE = 0.7


def scale_at(y):
    """Optional perspective scale for a figure standing at ground y (1.0 at y=300)."""
    return (y - HORIZON) / (300 - HORIZON)
HORIZON = -560
VP = (60.0, -560.0)
FENCE_Y = 40
POSTS = [-1180 + 300 * k for k in range(10)]
FENCE_H = 320

SPOTS = {
    'cutlar': (-40, 300),
    'cutlar_fence': (150, 110),
    'pig_root': (150, 760),
    'fence': (470, 10),
    'griffin': (470, 10),
    'post': (320, 40),           # foot of the post used for the warrant close-up (post top ≈ y -280)
    'post_face': (320, -170),    # middle of that post's face
    'grave': (-60, 620),
    'crow_1': (-280, -292), 'crow_2': (20, -292), 'crow_3': (620, -292),
    'sheep_1': (-420, -150), 'sheep_2': (760, -120), 'sheep_3': (1000, -230),
    'cabin': (-560, 190),        # door foot
    'chimney': (-950, -760),     # chimney top (for smoke)
    'stump': (520, 330),
    'pasture_far': (200, -280),
}


# ---------------------------------------------------------------- sky
def sky(d, light):
    c = C.colors(light)
    box = (-1700, -2300, 1700, 300)
    if light == 'dusk':
        C.sky_bands(d, 'sky', box, [(-2300, P.cobalt), (-1250, P.violet), (-820, P.red_l), (-680, P.salmon_light),
                                     (-600, P.pink_light)])
        C.sun(d, 'sun', -380, -585, 70, c, horizon_y=None)
        for i, (x, y, w, h) in enumerate([(-700, -900, 520, 60), (420, -1060, 640, 70), (-80, -1240, 420, 50),
                                          (900, -760, 380, 40)]):
            C.cloud(d, ('cl', i), x, y, w, h, c)
    else:
        C.box_fill(d, *box, c.sky)
        for i, (x, y, w, h) in enumerate([(-330, -820, 420, 90), (520, -930, 520, 110), (-160, -1400, 480, 100),
                                          (900, -1240, 420, 90), (-1100, -760, 380, 80)]):
            C.cloud(d, ('cl', i), x, y, w, h, c, ink=True)


# ---------------------------------------------------------------- far: mountains + strait
def far(d, light):
    c = C.colors(light)
    # Olympic ridge (left) and the big snow cone (right)
    for i, (cx, peak, hw) in enumerate([(-860, -690, 380), (-420, -650, 300), (-1300, -660, 300)]):
        C.mountain(d, ('ridge', i), cx, HORIZON + 20, peak, hw, c, snow_frac=0.5, ink=True)
    C.mountain(d, 'baker', 360, HORIZON + 20, -830, 470, c, snow_frac=0.5)
    # far island shore, low
    shore = np.array([(-1800, HORIZON - 18), (-1200, HORIZON - 34), (-700, HORIZON - 20), (-300, HORIZON - 12),
                      (-300, HORIZON + 60), (-1800, HORIZON + 60)])
    d.fill(shore, c.far_tree_sh, 'shore', jitter=0.8, smooth=False, step=8 * C.wu(d))
    # strait
    water = C.rect(-1800, HORIZON, 1800, -380)
    C.water_band(d, 'strait', water, c, n_ticks=70, tick_len=30,
                 glint_n=18 if light == 'dusk' else 10, glint_zone=C.rect(-700, HORIZON + 6, -50, -420))
    d.ink([(-1800, HORIZON), (1800, HORIZON)], 'horizon', w=1.6, color=c.ink_far, alpha=0.7, taper=(0.02, 0.02))


# ---------------------------------------------------------------- back: forest edge + Belle Vue farm
def back(d, light):
    c = C.colors(light)
    ground = np.array([(-1900, -380), (-600, -400), (200, -390), (1900, -410), (1900, 0), (-1900, 0)])
    d.fill(ground, c.grass, 'bground', jitter=0.8, smooth=False, step=8 * C.wu(d))
    d.fill(np.array([(-1900, -380), (-600, -400), (200, -390), (1900, -410), (1900, -330), (-1900, -330)]),
           c.grass_sh, 'bground_sh', jitter=0.8, smooth=False, step=8 * C.wu(d))
    # far forest on the left and right, near forest (taller) on the far left
    C.fir_row(d, 'farrow', -1900, 200, -380, 120, 210, c, tone='far', spacing=0.33, ink=False, jitter_y=8)
    C.fir_row(d, 'farrow2', 900, 1900, -390, 110, 190, c, tone='far', spacing=0.33, ink=False, jitter_y=8)
    C.fir_row(d, 'nearrow', -1900, -950, -330, 260, 420, c, tone='near', spacing=0.38, ink=True, jitter_y=10)
    C.fir_row(d, 'nearrow2', 1250, 1900, -340, 240, 380, c, tone='near', spacing=0.4, ink=True, jitter_y=10)
    # Belle Vue farm buildings (HBC), small and pale
    for i, (x, y, w, h) in enumerate([(420, -380, 220, 110), (690, -372, 150, 86), (240, -366, 110, 70)]):
        _shed(d, ('bv', i), x, y, w, h, c)
    # a lone tree in the pasture
    C.fir(d, 'lone', 980, -360, 300, c, tone='near')


def _shed(d, key, x, y, w, h, c):
    wall = np.array([(x - w / 2, y - h * 0.55), (x + w / 2, y - h * 0.55), (x + w / 2, y), (x - w / 2, y)])
    d.fill(wall, c.plaster, (key, 'wall'), smooth=False)
    tex.hard_shadow(d, (key, 'wsh'), wall, (x + w * 0.1, y - h), (x + w * 0.45, y + 10), (x + w, y), c.plaster_sh)
    roof = np.array([(x - w / 2 - 12, y - h * 0.55), (x - w * 0.15, y - h * 1.05), (x + w * 0.15, y - h * 1.05),
                     (x + w / 2 + 12, y - h * 0.55)])
    d.fill(roof, c.roof, (key, 'roof'), smooth=False)
    tex.hard_shadow(d, (key, 'rsh'), roof, (x, y - h * 1.1), (x + w * 0.2, y - h * 0.5), (x + w, y), c.roof_sh)
    d.outline(np.vstack([roof, wall[[2, 3]]]), (key, 'ink'), w=1.8, breaks=2, smooth=False)
    d.fill(C.rect(x - w * 0.08, y - h * 0.32, x + w * 0.06, y), P.cobalt_dd, (key, 'door'), smooth=False)


# ---------------------------------------------------------------- pasture (behind the fence)
def pasture(d, light):
    c = C.colors(light)
    top = []
    xs = np.linspace(-1900, 1900, 30)
    r = d.r('pasture')
    for x in xs:
        top.append((x, -360 + np.sin(x / 300) * 14 + r.uniform(-6, 6)))
    field = np.vstack([top, [(1900, 140), (-1900, 140)]])
    d.fill(field, c.grass, 'field', jitter=0.6, step=8 * C.wu(d), smooth=False)
    # long diagonal shadow bands from the trees (blue-violet, hard edges)
    for i, (xa, ya, xb, yb, wdt) in enumerate([(-1500, -330, -300, 60, 90), (-700, -350, 300, 80, 46),
                                                (1100, -350, 1700, 40, 120)]):
        C.shadow_band(d, ('band', i), field, (xa, ya), (xb, yb), wdt, c.grass_sh)
    # grass ticks: rows of short steep dashes, sparse far, denser near
    tex.dash_rows(d, 'grass_far', np.array([(-1900, -350), (1900, -350), (1900, -180), (-1900, -180)]),
                  spacing=26 * C.wu(d), dash=10 * C.wu(d), ang=-1.35, w=1.1, color=c.grass_tick, alpha=0.55,
                  clip=True, lod_skip=False)
    C.grass_tufts(d, 'tufts', np.array([(-1900, -180), (1900, -180), (1900, 120), (-1900, 120)]), 150, c, h=24)
    # a few pale rocks
    for i, (x, y, s) in enumerate([(-640, -60, 40), (140, -230, 26), (860, 20, 52)]):
        rock = K.ellipse_pts(x, y, s, s * 0.55, 0, 12, wob=0.12, r=d.r('rock', i))
        d.fill(rock, c.stone, ('rock', i))
        tex.hard_shadow(d, ('rocksh', i), rock, (x - s, y + s), (x + s, y - s * 0.3), (x + s, y + s), c.stone_sh)
        d.outline(rock, ('rock', i), w=2.0, breaks=2)


# ---------------------------------------------------------------- fence (occluder)
def fence(d, light):
    c = C.colors(light)
    base = FENCE_Y
    rails_y = [base - 290, base - 190, base - 90]
    # rails first behind posts? Rails are nailed on the near face: posts, then rails.
    for k, x in enumerate(POSTS):
        _post(d, ('post', k), x, base, FENCE_H, c)
    r = d.r('rails')
    for j, yy in enumerate(rails_y):
        for k in range(len(POSTS) - 1):
            x0, x1 = POSTS[k] - 18, POSTS[k + 1] + 18
            sag = r.uniform(4, 12)
            y0 = yy + r.uniform(-6, 6)
            y1 = yy + r.uniform(-6, 6)
            th = 26 + r.uniform(-4, 5)
            top = np.array([(x0, y0 - th / 2), ((x0 + x1) / 2, (y0 + y1) / 2 - th / 2 + sag), (x1, y1 - th / 2)])
            bot = np.array([(x1, y1 + th / 2), ((x0 + x1) / 2, (y0 + y1) / 2 + th / 2 + sag * 0.8), (x0, y0 + th / 2)])
            rail = np.vstack([top, bot])
            d.fill(rail, c.wood, ('rail', j, k), jitter=0.6, smooth=False)
            # split face: lower half in shadow, hard edge
            mid = np.array([(x0, y0 + 1), ((x0 + x1) / 2, (y0 + y1) / 2 + sag * 0.9 + 1), (x1, y1 + 1)])
            d.fill(np.vstack([mid, bot]), c.wood_sh, ('railsh', j, k), jitter=0.4, smooth=False)
            # grain ticks along the rail
            for g in range(4):
                u = r.uniform(0.1, 0.9)
                gx = x0 + (x1 - x0) * u
                gy = (y0 + (y1 - y0) * u) - th * 0.18 + sag * 4 * u * (1 - u)
                L = r.uniform(24, 60)
                d.fine([(gx - L / 2, gy + r.uniform(-2, 2)), (gx, gy - 2), (gx + L / 2, gy + r.uniform(-2, 2))],
                       ('grain', j, k, g), w=1.2)
            d.outline(rail, ('rail', j, k), w=2.8, breaks=2)
            # split end cracks
            d.fine([(x1 - 6, y1 - th * 0.3), (x1 - 22, y1 - th * 0.1)], ('rcrack', j, k), w=1.2)


def _post(d, key, x, base, h, c):
    r = d.r(key, 'post')
    w = 34 + r.uniform(-3, 4)
    lean = r.uniform(-6, 6)
    top_y = base - h + r.uniform(-8, 8)
    post = np.array([(x - w / 2 + lean, top_y + 6), (x + lean, top_y - 4), (x + w / 2 + lean, top_y + 8),
                     (x + w / 2 + 2, base + 6), (x - w / 2 - 2, base + 6)])
    d.fill(post, c.wood, (key, 'f'), smooth=False, jitter=0.5)
    tex.hard_shadow(d, (key, 'sh'), post, (x + lean + 3, top_y - 10), (x + 6, base + 20), (x + w, base), c.wood_sh)
    # end grain on top
    d.fill(K.ellipse_pts(x + lean, top_y + 2, w * 0.46, 6, 0, 10), c.endgrain, (key, 'top'))
    d.fine([(x + lean - 6, top_y + 1), (x + lean + 8, top_y + 3)], (key, 'ring'), w=1.0)
    # grain + a knot
    for g in range(3):
        gy = top_y + h * r.uniform(0.15, 0.85)
        d.fine([(x - w * 0.25, gy), (x - w * 0.18, gy + 22), (x - w * 0.22, gy + 46)], (key, 'grain', g), w=1.1)
    if r.uniform() < 0.5:
        ky = top_y + h * r.uniform(0.3, 0.7)
        d.ink(np.vstack([K.ellipse_pts(x - w * 0.1, ky, 5, 8, 0, 10)]), (key, 'knot'), w=1.2, color=FINE, closed=True)
    tex.crack(d, (key, 'crack'), (x + lean - 4, top_y + 6), np.pi / 2 + r.uniform(-0.2, 0.2), 30 * C.wu(d) * 0.8,
              w=1.3, color=INK, alpha=0.8)
    d.outline(post, (key, 'ink'), w=3.0, breaks=2, smooth=False)


# ---------------------------------------------------------------- mid: the patch
def _row_x(i, y):
    """x of row i at height y (rows converge to the VP on the horizon)."""
    xb = -2700 + 430 * i
    yb = 1700
    t = (y - VP[1]) / (yb - VP[1])
    return VP[0] + (xb - VP[0]) * t


def _s(y):
    return (y - VP[1]) / (700 - VP[1])


def mid(d, light):
    c = C.colors(light)
    r = d.r('patch')
    ground = C.rect(-1900, FENCE_Y - 20, 1900, 1800)
    d.fill(ground, c.soil, 'ground', jitter=0.6, step=10 * C.wu(d), smooth=False)
    # fence shadow strip on the ground (just in front of the fence), posts cast diagonals
    strip = np.array([(-1900, FENCE_Y - 8), (1900, FENCE_Y - 8), (1900, FENCE_Y + 34), (-1900, FENCE_Y + 26)])
    d.fill(strip, c.soil_sh, 'fence_sh', jitter=1.0, step=6 * C.wu(d), smooth=False)
    for k, x in enumerate(POSTS):
        d.fill(np.array([(x - 14, FENCE_Y + 8), (x + 18, FENCE_Y + 8), (x + 96, FENCE_Y + 92), (x + 66, FENCE_Y + 96)]),
               c.soil_sh, ('postsh', k), smooth=False)
    # hilled rows: lighter ridges, darker furrows, plant clumps
    nrows = 14
    for i in range(nrows):
        ys = np.linspace(FENCE_Y + 20, 1800, 26)
        cen = np.array([(_row_x(i, y), y) for y in ys])
        wid = np.array([60 * _s(y) for y in ys])
        ridge = np.vstack([cen + np.c_[-wid, 0 * wid], (cen + np.c_[wid, 0 * wid])[::-1]])
        d.fill(ridge, c.clod, ('ridge', i), jitter=0.8, step=7 * C.wu(d), smooth=False)
        # shadow side of the ridge (right), hard edge
        sh = np.vstack([cen + np.c_[wid * 0.42, 0 * wid], (cen + np.c_[wid, 0 * wid])[::-1]])
        d.fill(sh, c.clod_sh, ('ridgesh', i), jitter=0.6, step=7 * C.wu(d), smooth=False)
        # clod ticks along the ridge
        for k in range(6):
            y = FENCE_Y + 60 + (1700 - FENCE_Y) * (k / 6) ** 1.3 + r.uniform(-20, 20)
            x = _row_x(i, y) + r.uniform(-0.8, 0.6) * 70 * _s(y)
            s = 9 * _s(y)
            d.fine([(x - s, y), (x, y - s * 0.5), (x + s, y)], ('clodtick', i, k), w=1.3)
        # plants along the row
        y = FENCE_Y + 30
        k = 0
        while y < 1750:
            s = _s(y)
            x = _row_x(i, y) + r.uniform(-8, 8) * s
            if not (abs(x - SPOTS['pig_root'][0] - 40) < 190 and abs(y - SPOTS['pig_root'][1]) < 120):
                _plant(d, ('plant', i, k), x, y, s, c)
            y += 165 * s * r.uniform(0.85, 1.2)
            k += 1
    # dug-up mess at the boar's spot: loose clods, a hole, potatoes
    px, py = SPOTS['pig_root']
    hole = K.ellipse_pts(px + 40, py + 30, 130, 38, 0.05, 20, wob=0.15, r=d.r('hole'))
    d.fill(hole, c.soil_sh, 'hole')
    d.ink(hole[10:], 'hole_ink', w=2.4, taper=(0.4, 0.4))
    for k in range(14):
        a = r.uniform(0, 2 * np.pi)
        rr = r.uniform(120, 230)
        x, y = px + 40 + np.cos(a) * rr, py + 30 + np.sin(a) * rr * 0.4
        rx_, ry_ = r.uniform(12, 24), r.uniform(8, 14)
        clod = K.ellipse_pts(x, y, rx_, ry_, r.uniform(-0.3, 0.3), 10, wob=0.15, r=d.r('cl', k))
        C.two_tone(d, ('clod', k), clod, c.clod, c.clod_sh, (x - rx_, y + ry_ * 0.2), (x + rx_, y - ry_ * 0.4),
                   (x + rx_, y + ry_))
        d.ink(clod[0:6], ('clodink', k), w=1.6, taper=(0.3, 0.3))
    for k, (dx, dy, rot_) in enumerate([(-150, 60, 0.4), (210, 40, -0.3), (120, 110, 1.2)]):
        _potato(d, ('spud', k), px + dx, py + dy, 26, rot_, c)
    # dry cracks in the soil
    for k in range(6):
        x, y = r.uniform(-900, 900), r.uniform(300, 1500)
        tex.crack(d, ('soilcrack', k), (x, y), r.uniform(-0.4, 0.4), 70 * C.wu(d), w=1.3, color=FINE, alpha=0.7)
    _cabin(d, c)
    _stump(d, c)


def _leaf(d, key, base, ang, L, W, lit, shade, vein=True, ink=False):
    """A small pointed leaf: lit half / shaded half split along the midrib, a vein tick."""
    b = np.array(base, float)
    dv = np.array([np.cos(ang), np.sin(ang)])
    nv = np.array([-dv[1], dv[0]])
    tip = b + dv * L
    m1 = b + dv * L * 0.42
    m2 = b + dv * L * 0.72
    left = np.array([b, m1 + nv * W * 0.5, m2 + nv * W * 0.38, tip])
    right = np.array([tip, m2 - nv * W * 0.38, m1 - nv * W * 0.5, b])
    d.fill_exact(np.vstack([left, right[1:-1]]), lit)
    d.fill_exact(np.vstack([[b], [tip], right[1:-1]]), shade)
    if ink:
        d.ink(np.vstack([left, right[1:]]), (key, 'ink'), w=1.3, taper=(0.2, 0.2), wobble=0.05)
    if vein:
        d.fine([b + dv * L * 0.15, b + dv * L * 0.8], (key, 'vein'), w=1.0, color=shade if not ink else FINE, alpha=0.9)


def _plant(d, key, x, y, s, c, mound=True):
    """A potato plant: a low soil mound, a few curved stalks, clusters of 3-5 small
    pointed leaves (periwinkle lit / cobalt shade), the odd tiny cream flower."""
    r = d.r(key, 'p')
    far = s < 0.62
    if mound:
        mw, mh = 62 * s, 16 * s
        m = np.array([(x - mw, y + 4 * s), (x - mw * 0.5, y - mh), (x + mw * 0.45, y - mh * 0.9), (x + mw, y + 4 * s)])
        C.two_tone(d, (key, 'mound'), m, c.clod, c.clod_sh, (x + mw * 0.1, y - mh * 2), (x + mw * 0.4, y + 10 * s),
                   (x + mw, y))
    nst = 2 if far else int(r.integers(3, 5))
    lit, shade = c.plant, c.plant_sh
    for k in range(nst):
        a = -np.pi / 2 + (k - (nst - 1) / 2) * 0.55 + r.uniform(-0.2, 0.2)
        Ls = (48 + r.uniform(0, 34)) * s
        b0 = np.array([x + (k - (nst - 1) / 2) * 9 * s, y - 6 * s])
        mid = b0 + np.array([np.cos(a) * Ls * 0.5 + r.uniform(-6, 6) * s, np.sin(a) * Ls * 0.5])
        tip = b0 + np.array([np.cos(a) * Ls, np.sin(a) * Ls])
        if s > 0.75:
            d.ink([b0, mid, tip], (key, 'stalk', k), w=1.6 if s < 1.0 else 2.0, color=shade, taper=(0.1, 0.6))
        else:
            d.fill_exact(np.array([b0 + (-1.2 * s, 0), tip, b0 + (1.2 * s, 0)]), shade)
        # a leaf pair along the stalk
        if not far:
            for sgn in (-1, 1):
                _leaf(d, (key, 'pair', k, sgn), mid, a + sgn * 1.0 + r.uniform(-0.2, 0.2), 24 * s, 11 * s, lit, shade,
                      vein=s > 1.0, ink=s > 1.1)
        # the cluster at the tip: 3-5 leaves fanning out
        nl = 3 if far else int(r.integers(3, 6))
        for j in range(nl):
            la = a + (j - (nl - 1) / 2) * 0.62 + r.uniform(-0.12, 0.12)
            _leaf(d, (key, 'cl', k, j), tip, la, (30 + r.uniform(-4, 8)) * s, 13 * s, lit, shade,
                  vein=s > 1.0, ink=s > 1.1)
        if (not far) and r.uniform() < 0.35:
            fx, fy = tip + np.array([np.cos(a), np.sin(a)]) * 8 * s
            for q in range(5):
                qa = q * 2 * np.pi / 5
                d.dot(fx + np.cos(qa) * 3.2 * s, fy + np.sin(qa) * 3.2 * s, 2.6 * s, P.cream, (key, 'pet', k, q))
            d.dot(fx, fy, 1.6 * s, P.ochre, (key, 'flc', k))


def _potato(d, key, x, y, size, rot_, c):
    r = d.r(key, 'pot')
    pts = K.ellipse_pts(x, y, size * 1.25, size * 0.85, rot_, 14, wob=0.12, r=r)
    d.fill(pts, P.ochre_l if not c.night else P.salmon_light, (key, 'f'))
    tex.hard_shadow(d, (key, 'sh'), pts, (x - size, y + size), (x + size, y - size * 0.4), (x + size, y + size),
                    P.ochre if c.sky != P.violet else P.red_l)
    for k in range(3):
        ex, ey = x + r.uniform(-0.6, 0.6) * size, y + r.uniform(-0.4, 0.4) * size
        d.fine([(ex - 2, ey), (ex + 2, ey + 1)], (key, 'eye', k), w=1.4)
    d.outline(pts, (key, 'ink'), w=2.2, breaks=2)


def _cabin(d, c):
    x0, x1 = -1040, -430
    base = 190
    wall_top = -420
    # stone chimney on the left
    ch = C.rect(-1010, -740, -890, base)
    d.fill(ch, c.stone, 'chim', smooth=False)
    tex.masonry(d, 'chim_m', (-1010, -740, -890, base), course=34 * C.wu(d), stone=(40 * C.wu(d), 70 * C.wu(d)),
                w=1.6, crack_p=0.2, ticks_n=1)
    tex.hard_shadow(d, 'chim_sh', ch, (-935, -760), (-920, base + 20), (-860, 0), c.stone_sh, alpha=0.85)
    d.outline(ch, 'chim', w=2.8, breaks=2, smooth=False)
    # log wall
    wall = C.rect(x0, wall_top, x1, base)
    d.fill(wall, c.chink, 'wall_bg', smooth=False)
    n = 12
    hgt = (base - wall_top) / n
    r = d.r('logs')
    for i in range(n):
        y0 = wall_top + i * hgt + 3
        y1 = y0 + hgt - 6
        log = np.array([(x0 - 10, y0), (x1 + 34, y0 + r.uniform(-2, 2)), (x1 + 40, y1), (x0 - 12, y1 + r.uniform(-2, 2))])
        d.fill(log, c.log, ('log', i), jitter=0.6, smooth=False, step=5 * C.wu(d))
        d.fill(np.array([(x0 - 12, (y0 + y1) / 2 + 4), (x1 + 40, (y0 + y1) / 2 + 2), (x1 + 40, y1), (x0 - 12, y1)]),
               c.log_sh, ('logsh', i), smooth=False)
        d.ink([(x0 - 10, y1), (x1 + 40, y1)], ('logline', i), w=2.2, taper=(0.1, 0.1))
        for g in range(3):
            gx = r.uniform(x0 + 20, x1 - 20)
            d.fine([(gx, y0 + hgt * 0.3), (gx + 40, y0 + hgt * 0.28)], ('lg', i, g), w=1.1)
        # end grain at the right corner
        ex, ey = x1 + 40, (y0 + y1) / 2
        rr = (y1 - y0) / 2
        d.fill(K.ellipse_pts(ex, ey, rr * 0.55, rr, 0, 14), c.endgrain, ('end', i))
        for k in (0.6, 0.3):
            d.ink(np.vstack([K.ellipse_pts(ex, ey, rr * 0.55 * k, rr * k, 0, 12)]), ('ring', i, k), w=1.0,
                  color=FINE, alpha=0.8, closed=True)
        d.ink(np.vstack([K.ellipse_pts(ex, ey, rr * 0.55, rr, 0, 14)]), ('endink', i), w=1.8, closed=True)
    # roof shadow on the wall: hard diagonal
    tex.hard_shadow(d, 'eave_sh', wall, (x0, wall_top + 120), (x1, wall_top + 40), (x0, wall_top), c.log_sh, alpha=0.85)
    # door and window
    door = C.rect(-640, -170, -480, base)
    d.fill(door, c.wood_dark, 'door', smooth=False)
    tex.planks(d, 'door_pl', door, width=42 * C.wu(d), ang=np.pi / 2, w=1.6, grain=2)
    d.outline(door, 'door', w=2.8, breaks=2, smooth=False)
    d.dot(-500, 0, 6, P.ink, 'latch')
    win = C.rect(-850, -300, -750, -200)
    d.fill(win, P.cobalt_dd, 'win', smooth=False)
    d.ink([(-800, -300), (-800, -200)], 'winbar', w=2.0, smooth=False)
    d.ink([(-850, -250), (-750, -250)], 'winbar2', w=2.0, smooth=False)
    d.glint(-825, -278, 12, 'winglint')
    d.outline(win, 'win', w=2.6, breaks=2, smooth=False)
    # shake roof
    roof = np.array([(x0 - 70, wall_top + 30), (x0 + 120, -640), (x1 - 40, -640), (x1 + 90, wall_top + 40)])
    d.fill(roof, c.roof, 'roof', smooth=False)
    tex.dash_rows(d, 'shakes', roof, spacing=22 * C.wu(d), dash=16 * C.wu(d), ang=1.45, w=1.4, color=c.roof_sh,
                  alpha=0.85, row_ang=0.0, lod_skip=False)
    tex.hard_shadow(d, 'roof_sh', roof, (x0 + 200, -660), (x1 + 120, wall_top + 70), (x1 + 120, -500), c.roof_sh,
                    alpha=0.8)
    d.outline(roof, 'roof', w=3.2, breaks=2, smooth=False)
    d.ink([(x0 + 20, wall_top + 30), (x1 + 60, wall_top + 40)], 'eave', w=3.0)


def _stump(d, c):
    x, y = SPOTS['stump']
    w, h = 86, 110
    side = np.array([(x - w, y - h), (x + w, y - h), (x + w + 8, y), (x - w - 8, y)])
    d.fill(side, c.wood_dark, 'stump', smooth=False)
    tex.hard_shadow(d, 'stump_sh', side, (x + 10, y - h - 10), (x + 30, y + 10), (x + w, y), c.wood_sh)
    tex.dash_rows(d, 'bark', side, spacing=16 * C.wu(d), dash=26 * C.wu(d), ang=np.pi / 2, w=1.2, color=FINE,
                  alpha=0.7, lod_skip=False)
    d.outline(side, 'stump', w=3.0, breaks=2, smooth=False)
    top = K.ellipse_pts(x, y - h, w, 26, 0, 24)
    d.fill(top, c.endgrain, 'stumptop')
    for k in (0.7, 0.45, 0.22):
        d.ink(np.vstack([K.ellipse_pts(x + 6, y - h, w * k, 26 * k, 0, 18)]), ('sring', k), w=1.1, color=FINE,
              alpha=0.85, closed=True)
    tex.crack(d, 'stumpcrack', (x - 10, y - h), 2.6, 60 * C.wu(d), w=1.4)
    d.ink(np.vstack([top]), 'stumptop_ink', w=2.6, closed=True)
    # the axe: handle up-right, blade sunk into the top, one glint
    handle = np.array([(x + 4, y - h - 8), (x + 16, y - h - 2), (x + 150, y - h - 170), (x + 138, y - h - 178)])
    d.fill(handle, c.wood_l, 'handle', smooth=False)
    d.outline(handle, 'handle', w=2.2, breaks=2, smooth=False)
    blade = np.array([(x - 46, y - h - 4), (x + 30, y - h - 22), (x + 34, y - h + 4), (x - 30, y - h + 10)])
    d.fill(blade, c.steel, 'blade', smooth=False)
    tex.hard_shadow(d, 'blade_sh', blade, (x - 50, y - h), (x + 40, y - h - 8), (x, y - h + 20), c.steel_sh)
    d.outline(blade, 'blade', w=2.4, breaks=2, smooth=False)
    d.glint(x - 18, y - h - 8, 16, 'axe_glint')


# ---------------------------------------------------------------- fore (front=True)
def fore(d, light):
    """Low leafy plants and clods hugging the bottom corners: they frame shots, never
    the subject (kept outside x -250..+450 and below y 700 at REF)."""
    c = C.colors(light)
    r = d.r('fore')
    clusters = [(-860, 1000, 1.7), (-620, 1060, 1.5), (-1040, 940, 1.3), (-380, 1110, 1.2),
                (640, 1050, 1.6), (900, 980, 1.8), (1120, 1020, 1.3), (520, 1120, 1.2)]
    for i, (x, y, s) in enumerate(clusters):
        _plant(d, ('fp', i), x, y, s, c)
    for k in range(14):
        x = r.choice([-1, 1]) * r.uniform(320, 1150)
        if -250 < x < 450:
            continue
        y = r.uniform(1050, 1250)
        rx_, ry_ = r.uniform(26, 46), r.uniform(14, 24)
        clod = K.ellipse_pts(x, y, rx_, ry_, r.uniform(-0.2, 0.2), 10, wob=0.2, r=d.r('fc', k))
        C.two_tone(d, ('fclod', k), clod, c.clod, c.clod_sh, (x - rx_, y + ry_ * 0.2), (x + rx_, y - ry_ * 0.4),
                   (x + rx_, y + ry_))
        d.ink(clod[0:6], ('fclodink', k), w=2.4, taper=(0.3, 0.3))


LAYERS = [
    dict(name='sky', depth=0.05, box=(-1700, -2300, 1700, 300), draw=sky),
    dict(name='far', depth=0.25, box=(-1800, -1300, 1800, -300), draw=far),
    dict(name='back', depth=0.5, box=(-1900, -900, 1900, 0), draw=back),
    dict(name='pasture', depth=1.0, box=(-1900, -420, 1900, 140), draw=pasture),
    dict(name='fence', depth=1.0, box=(-1900, -330, 1900, 90), draw=fence, occluder=True),
    dict(name='mid', depth=1.0, box=(-1900, -800, 1900, 1800), draw=mid),
    dict(name='fore', depth=1.45, box=(-1600, 760, 1600, 1500), draw=fore, front=True),
]
