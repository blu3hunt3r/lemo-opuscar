"""BEACH + AMERICAN CAMP, San Juan Island, July-August 1859.

One tall set: the strait at the bottom, a gravel beach with driftwood, a golden
bank rising to the camp plateau (earthwork redoubt with seven embrasures, tents,
flagpole) and the fir forest behind it. The camera tilts between beach (REF) and
camp (centre ≈ SPOTS['camp'], zoom ≈ 0.9).

Layers: sky, far (distant hills, placed for the camp view), forest (depth 0.85),
mid (bank, camp, beach, water), fore (front=True: surf rocks at the bottom).
Flags are animated by the shot code: use flag(d, t, x, y) (US by default).
"""
import numpy as np
from kit import ink as K
from kit import tex
from kit.palette import P
from kit.ink import INK, FINE
from . import _common as C

NAME = 'beach'
LIGHTS = ('day',)
REF = (0.0, 0.0)
CHAR_SCALE = 0.7
WATERLINE = 640
BANK_FOOT = 300
PLATEAU = -420
REDOUBT_BASE = -500
REDOUBT_TOP = -650

SPOTS = {
    'boat': (-230, 690),
    'pickett': (250, 430),
    'beach_flag': (-330, 400),
    'soldiers_1': (-150, 620), 'soldiers_2': (-70, 560), 'soldiers_3': (10, 500),
    'soldiers_4': (-330, 560), 'soldiers_5': (90, 440), 'soldiers_6': (-240, 470),
    'flag': (-620, -700),
    'camp': (0, -620),
    'pace_a': (-320, -440), 'pace_b': (320, -440),
    'path_top': (40, PLATEAU),
}
for _k in range(7):
    SPOTS[f'cannon_{_k + 1}'] = (-480 + 160 * _k, REDOUBT_TOP + 8)


def flag(d, t, x=None, y=None, kind='us', size=1.0, light='day', key='flag', **kw):
    """Waving flag on a pole, foot at (x, y). Default: the camp flagpole."""
    if x is None:
        x, y = SPOTS['flag']
    C.flag(d, t, x, y, kind=kind, size=size, light=light, key=key, **kw)


# ---------------------------------------------------------------- sky + far hills
def sky(d, light):
    c = C.colors(light)
    C.box_fill(d, -1800, -2600, 1800, 1600, c.sky)
    for i, (x, y, w, h) in enumerate([(-420, -1180, 540, 110), (500, -1000, 620, 130), (40, -1500, 420, 90),
                                      (-900, -700, 400, 80), (900, -560, 380, 70), (-300, -380, 360, 60)]):
        C.cloud(d, ('cl', i), x, y, w, h, c, ink=True)


def far(d, light):
    c = C.colors(light)
    r = d.r('hills')
    xs = np.linspace(-1800, 1800, 26)
    prof = [(x, -1010 - 70 * np.sin(x / 420 + 1.2) - 45 * np.sin(x / 190) + r.uniform(-12, 12)) for x in xs]
    hills = np.vstack([prof, [(1800, -600), (-1800, -600)]])
    d.fill(hills, c.far_tree, 'hills', smooth=False, jitter=0.8, step=8 * C.wu(d))
    tex.hard_shadow(d, 'hills_sh', hills, (-1800, -900), (1800, -1080), (0, -600), c.far_tree_sh)
    C.fir_row(d, 'ridge_firs', -1800, 1800, -985, 50, 95, c, tone='far', spacing=0.5, ink=False, jitter_y=30)
    d.ink(np.array(prof), 'hills_ink', w=1.6, color=c.ink_far, alpha=0.6, taper=(0.02, 0.02))


# ---------------------------------------------------------------- forest behind the camp
def forest(d, light):
    c = C.colors(light)
    ground = C.rect(-1900, -840, 1900, -600)
    d.fill(ground, c.tree_sh, 'fground', smooth=False, step=8 * C.wu(d))
    C.fir_row(d, 'back', -1900, 1900, -830, 260, 420, c, tone='far', spacing=0.36, ink=False, jitter_y=18)
    C.fir_row(d, 'front', -1900, 1900, -770, 300, 500, c, tone='near', spacing=0.42, ink=True, jitter_y=22)


# ---------------------------------------------------------------- mid: water, beach, bank, camp
def mid(d, light):
    c = C.colors(light)
    r = d.r('mid')
    # ---- plateau + bank (golden grass)
    xs = np.linspace(-1900, 1900, 24)
    plateau_edge = [(x, PLATEAU + 30 * np.sin(x / 340) + r.uniform(-8, 8)) for x in xs]
    bank = np.vstack([[(-1900, -830), (1900, -830)], [(1900, BANK_FOOT + 30)], [(-1900, BANK_FOOT + 30)]])
    d.fill(bank, c.grass, 'bank', smooth=False, step=10 * C.wu(d))
    # slope face below the plateau edge sits in light, the far lip in violet shadow (hard diagonal)
    slope = np.vstack([plateau_edge, [(1900, BANK_FOOT + 30), (-1900, BANK_FOOT + 30)]])
    d.fill(slope, c.grass, 'slope', smooth=False, step=10 * C.wu(d))
    # one big hard-edged shadow down the left of the bank, one sliver on the right
    # a cloud's shadow sliding diagonally across the bank (two flat tones, hard edges)
    C.shadow_band(d, 'cloud_sh', slope, (-1900, -520), (1900, 260), 260, c.grass_sh)
    tex.hard_shadow(d, 'slope_sh2', slope, (700, PLATEAU), (1900, -80), (1900, PLATEAU), c.grass_sh)
    d.ink(np.array(plateau_edge), 'lip', w=2.4, taper=(0.02, 0.02))
    C.grass_tufts(d, 'slope_tufts', np.array([(-1900, PLATEAU + 40), (1900, PLATEAU + 40), (1900, BANK_FOOT),
                                               (-1900, BANK_FOOT)]), 160, c, h=30)
    tex.dash_rows(d, 'plateau_grass', np.array([(-1900, -830), (1900, -830), (1900, PLATEAU - 20),
                                                 (-1900, PLATEAU - 20)]),
                  spacing=34 * C.wu(d), dash=11 * C.wu(d), ang=-1.35, w=1.1, color=c.grass_tick, alpha=0.5,
                  lod_skip=False)
    # zig-zag path up the bank
    path = np.array([(40, PLATEAU + 10), (-90, -260), (120, -60), (-30, 120), (60, BANK_FOOT + 20)])
    pc = K.catmull_rom(path)
    pc, s_, L = K.resample(pc, 6.0)
    N = K.normals(pc)
    wv = 12 + 22 * (s_ / L)
    road = np.vstack([pc + N * wv[:, None], (pc - N * wv[:, None])[::-1]])
    d.fill(road, c.sand, 'path', smooth=False, step=6 * C.wu(d))
    d.fine(pc + N * wv[:, None], 'path_ink_l', w=1.4, smooth=False)
    d.fine(pc - N * wv[:, None], 'path_ink_r', w=1.4, smooth=False)
    for k, (x, y, s_) in enumerate([(-520, -200, 46), (640, -80, 60), (-760, 160, 38), (420, 230, 30)]):
        rock = K.ellipse_pts(x, y, s_, s_ * 0.6, 0, 12, wob=0.15, r=d.r('rock', k))
        C.two_tone(d, ('rock', k), rock, c.stone, c.stone_sh, (x - s_, y + s_), (x + s_, y - s_ * 0.5), (x + s_, y + s_))
        d.outline(rock, ('rock', k), w=2.2, breaks=2)
    # ---- camp: tents behind the redoubt
    for k in range(9):
        x = -900 + 225 * k + r.uniform(-30, 30)
        y = -700 - (k % 2) * 40
        _tent(d, ('tent', k), x, y, 0.95 + 0.1 * (k % 2), c)
    _redoubt(d, c)
    # ---- beach
    beach = np.array([(-1900, BANK_FOOT), (1900, BANK_FOOT - 20), (1900, WATERLINE + 40), (-1900, WATERLINE + 30)])
    d.fill(beach, c.gravel, 'beach', smooth=False, step=10 * C.wu(d))
    tex.hard_shadow(d, 'beach_sh', beach, (-1900, BANK_FOOT + 60), (1900, BANK_FOOT + 10), (0, BANK_FOOT - 100),
                    c.gravel_sh)
    _pebbles(d, c, np.array([(-1900, BANK_FOOT + 70), (1900, BANK_FOOT + 50), (1900, WATERLINE), (-1900, WATERLINE)]))
    _driftwood(d, c, -360, 520, 0.8)
    _driftwood(d, c, 470, 430, 0.6, flip=True)
    # ---- water
    xs = np.linspace(-1900, 1900, 40)
    wl = [(x, WATERLINE + 14 * np.sin(x / 120) + r.uniform(-4, 4)) for x in xs]
    water = np.vstack([wl, [(1900, 1800), (-1900, 1800)]])
    d.fill(water, c.water, 'water', smooth=False, step=10 * C.wu(d))
    shallow = np.vstack([wl, [(x, y + 70 + 10 * np.sin(x / 90)) for x, y in wl[::-1]]])
    d.fill(shallow, c.water_hi, 'shallow', smooth=False, step=8 * C.wu(d))
    # foam line
    foam = np.vstack([[(x, y - 8) for x, y in wl], [(x, y + 14 + 6 * np.sin(x / 50)) for x, y in wl[::-1]]])
    d.fill(foam, P.cream, 'foam', smooth=False, step=6 * C.wu(d))
    d.ink(np.array([(x, y + 14 + 6 * np.sin(x / 50)) for x, y in wl]), 'foam_ink', w=1.8, color=c.ink_far,
          alpha=0.7, smooth=False)
    tex.wave_ticks(d, 'waves', np.array([(-1900, WATERLINE + 90), (1900, WATERLINE + 90), (1900, 1700), (-1900, 1700)]),
                   90, length=40 * C.wu(d), w=1.8, color=P.cream, alpha=0.6)


def _tent(d, key, x, y, s, c):
    w, h = 150 * s, 120 * s
    front = np.array([(x - w / 2, y), (x, y - h), (x + w / 2, y)])
    side = np.array([(x, y - h), (x + w * 0.95, y - h * 0.92), (x + w * 1.25, y - 6 * s), (x + w / 2, y)])
    d.fill(side, c.canvas_sh, (key, 'side'), smooth=False)
    d.fill(front, c.canvas, (key, 'front'), smooth=False)
    door = np.array([(x - w * 0.12, y), (x, y - h * 0.62), (x + w * 0.12, y)])
    d.fill(door, P.cobalt_dd, (key, 'door'), smooth=False)
    d.outline(np.vstack([front, side[1:3]]), (key, 'ink'), w=1.8, breaks=2, smooth=False)
    d.fine([(x, y - h), (x + w * 0.95, y - h * 0.92)], (key, 'ridge'), w=1.3)
    for k in range(2):
        d.fine([(x + w * (0.35 + 0.3 * k), y - h * 0.95 + 4), (x + w * (0.48 + 0.3 * k), y - 4)], (key, 'seam', k),
               w=1.0, alpha=0.6)


def _redoubt(d, c):
    """Earthwork redoubt: a turf bank with a rounded parapet, seven embrasures
    flanked by wicker gabions (rows of short dashes)."""
    r = d.r('redoubt')
    xa, xb = -820, 820
    xs = np.linspace(xa - 260, xb + 260, 40)
    top = []
    for x in xs:
        y = REDOUBT_TOP + 10 * np.sin(x / 90) * 0.3
        for k in range(7):
            ex = -480 + 160 * k
            if abs(x - ex) < 40:
                y = REDOUBT_TOP + 38
        top.append((x, y))
    face = np.vstack([top, [(xb + 300, REDOUBT_BASE), (xa - 300, REDOUBT_BASE)]])
    d.fill(face, c.grass, 'rface', smooth=False, step=6 * C.wu(d))
    tex.hard_shadow(d, 'rface_sh', face, (xa - 300, REDOUBT_BASE - 40), (xb + 300, REDOUBT_BASE - 95),
                    (0, REDOUBT_BASE + 50), c.grass_sh)
    # turf cap along the parapet
    cap = np.vstack([top, [(x, y + 30) for x, y in top[::-1]]])
    d.fill(cap, c.grass_deep if c.night else P.ochre, 'rcap', smooth=False, step=6 * C.wu(d))
    tex.dash_rows(d, 'turf', face, spacing=26 * C.wu(d), dash=10 * C.wu(d), ang=-1.3, w=1.1, color=c.grass_tick,
                  alpha=0.55, lod_skip=False)
    for k in range(7):
        x = -480 + 160 * k
        emb = np.array([(x - 36, REDOUBT_TOP + 36), (x + 36, REDOUBT_TOP + 36), (x + 52, REDOUBT_TOP + 92),
                        (x - 52, REDOUBT_TOP + 92)])
        d.fill(emb, c.grass_deep, ('emb', k), smooth=False)
        d.ink(emb[[3, 0, 1, 2]], ('embink', k), w=1.8, smooth=False, taper=(0.1, 0.1))
        for sgn in (-1, 1):
            gx = x + sgn * 66
            gab = np.array([(gx - 22, REDOUBT_TOP - 34), (gx + 22, REDOUBT_TOP - 34), (gx + 24, REDOUBT_TOP + 20),
                            (gx - 24, REDOUBT_TOP + 20)])
            d.fill(gab, c.wood, ('gab', k, sgn), smooth=False)
            tex.hard_shadow(d, ('gabsh', k, sgn), gab, (gx + 4, REDOUBT_TOP - 40), (gx + 8, REDOUBT_TOP + 30),
                            (gx + 30, REDOUBT_TOP), c.wood_sh)
            tex.dash_rows(d, ('wicker', k, sgn), gab, spacing=9 * C.wu(d), dash=7 * C.wu(d), ang=0.25, w=1.1,
                          color=FINE, alpha=0.75, lod_skip=False)
            d.fill(K.ellipse_pts(gx, REDOUBT_TOP - 34, 22, 7, 0, 12), c.soil, ('gabtop', k, sgn))
            d.outline(gab, ('gab', k, sgn), w=1.8, breaks=2, smooth=False)
    d.ink(np.array(top), 'rtop', w=2.6, smooth=False, taper=(0.02, 0.02))
    d.ink([(xa - 300, REDOUBT_BASE), (xb + 300, REDOUBT_BASE)], 'rbase', w=2.0, taper=(0.05, 0.05))


def _pebbles(d, c, poly):
    r = d.r('pebbles')
    pts = tex.scatter(r, poly, 240)
    for i, (x, y) in enumerate(pts):
        s = r.uniform(5, 14) * (0.7 + 0.6 * (y - BANK_FOOT) / (WATERLINE - BANK_FOOT))
        peb = K.ellipse_pts(x, y, s, s * 0.6, r.uniform(-0.3, 0.3), 8)
        col = [c.stone, c.gravel_sh, P.cream, c.sand][i % 4]
        d.fill(peb, col, ('peb', i), jitter=0.2)
        if s > 8:
            d.ink(peb[3:8], ('pebink', i), w=1.3, taper=(0.3, 0.3))


def _driftwood(d, c, x, y, s, flip=False):
    sg = -1 if flip else 1
    L, th = 520 * s, 46 * s
    log = np.array([(x - L / 2 * sg, y - th / 2), (x + L / 2 * sg, y - th * 0.4), (x + L / 2 * sg, y + th * 0.45),
                    (x - L / 2 * sg, y + th / 2)])
    key = ('drift', x)
    d.fill(log, P.cream, (key, 'f'), smooth=False)
    d.fill(np.array([(x - L / 2 * sg, y + 2), (x + L / 2 * sg, y + 2), (x + L / 2 * sg, y + th * 0.45),
                     (x - L / 2 * sg, y + th / 2)]), P.lilac_d, (key, 'sh'), smooth=False)
    r = d.r(key, 'g')
    for k in range(6):
        u = r.uniform(-0.4, 0.4)
        d.fine([(x + u * L * sg - 40, y - th * 0.2 + r.uniform(-4, 4)), (x + u * L * sg + 40, y - th * 0.15)],
               (key, 'grain', k), w=1.2)
    ex = x + L / 2 * sg
    d.fill(K.ellipse_pts(ex, y, th * 0.25, th * 0.48, 0, 12), P.cream_d, (key, 'end'))
    d.ink(np.vstack([K.ellipse_pts(ex, y, th * 0.25, th * 0.48, 0, 12)]), (key, 'endink'), w=1.6, closed=True)
    d.ink(np.vstack([K.ellipse_pts(ex, y, th * 0.12, th * 0.24, 0, 10)]), (key, 'ring'), w=1.0, color=FINE, closed=True)
    stub = np.array([(x - L * 0.15 * sg, y - th / 2), (x - L * 0.2 * sg, y - th * 1.6), (x - L * 0.16 * sg, y - th * 1.62),
                     (x - L * 0.1 * sg, y - th / 2)])
    d.fill(stub, P.cream, (key, 'stub'), smooth=False)
    d.outline(stub, (key, 'stub'), w=1.8, breaks=1, smooth=False)
    d.outline(log, (key, 'ink'), w=2.6, breaks=2, smooth=False)


# ---------------------------------------------------------------- fore (front=True)
def fore(d, light):
    c = C.colors(light)
    for k, (x, y, s) in enumerate([(-780, 1240, 1.4), (820, 1300, 1.7), (-1060, 1120, 1.0)]):
        rock = K.ellipse_pts(x, y, 150 * s, 80 * s, 0.05, 16, wob=0.12, r=d.r('frock', k))
        C.two_tone(d, ('frock', k), rock, P.cobalt_d, P.cobalt_dd, (x - 150 * s, y + 20), (x + 150 * s, y - 60 * s),
                   (x + 150 * s, y + 80 * s))
        d.outline(rock, ('frock', k), w=3.0, breaks=2)
        foam = K.ellipse_pts(x, y + 70 * s, 190 * s, 26 * s, 0, 18, wob=0.2, r=d.r('ffoam', k))
        d.fill(foam, P.cream, ('ffoam', k), alpha=0.9)
        d.ink(foam[9:18], ('ffoamink', k), w=1.6, color=c.ink_far, alpha=0.6)


LAYERS = [
    dict(name='sky', depth=0.05, box=(-1800, -2600, 1800, 1600), draw=sky),
    dict(name='far', depth=0.35, box=(-1800, -1300, 1800, -600), draw=far),
    dict(name='forest', depth=0.85, box=(-1900, -1500, 1900, -600), draw=forest),
    dict(name='mid', depth=1.0, box=(-1900, -860, 1900, 1800), draw=mid),
    dict(name='fore', depth=1.4, box=(-1600, 900, 1600, 1700), draw=fore, front=True),
]
