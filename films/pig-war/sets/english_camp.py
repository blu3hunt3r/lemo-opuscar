"""ENGLISH CAMP, Garrison Bay, 1860-1872: twelve years of joint occupation.

The white blockhouse on its stone base by the water, white barracks with red roofs,
the formal garden, the jetty, big trees; on the parade ground the British (red-trimmed)
and American (blue-trimmed) tents side by side, two flagpoles, a long trestle table,
and a grass field for the sack race and the jig. 'winter' lays snow on everything.

Flags and bunting are animated by the shot code: C.flag(d, t, *SPOTS['flag_us'], 'us') and
C.flag(d, t, *SPOTS['flag_uk'], 'uk', flip=True) (the two flags fly toward each other over the
party), and bunting(d, t) strung between the poles at BUNTING_Y.

Layers: sky, far (bay + far hills), back (blockhouse, barracks, jetty, trees),
mid (parade ground, tents, garden, table), fore (front=True: box hedge corners).
"""
import numpy as np
from kit import ink as K
from kit import tex
from kit.palette import P
from kit.ink import INK, FINE
from . import _common as C

NAME = 'english_camp'
LIGHTS = ('day', 'winter')
REF = (0.0, 0.0)
CHAR_SCALE = 0.7
BAY_Y = -430
SHORE_Y = -250
BUNTING_Y = -270

SPOTS = {
    'toast_red': (130, 620), 'toast_blue': (-130, 620),
    'race_1': (-720, 820), 'race_2': (-720, 990), 'finish': (700, 900),
    'fiddler': (540, 540), 'jig_1': (-110, 700), 'jig_2': (170, 720),
    'table': (0, 380),
    'bunting_y': (0, BUNTING_Y), 'bunting_x0': (-632, BUNTING_Y), 'bunting_x1': (632, BUNTING_Y),
    'flag_uk': (640, 250), 'flag_us': (-640, 250),
    'blockhouse': (-420, SHORE_Y),
}


def bunting(d, t, light='day'):
    C.bunting(d, t, SPOTS['flag_us'][0] + 8, SPOTS['flag_uk'][0] - 8, BUNTING_Y, sag=70, light=light)


# ---------------------------------------------------------------- sky + far
def sky(d, light):
    c = C.colors(light)
    C.box_fill(d, -1700, -2400, 1700, 600, c.sky)
    for i, (x, y, w, h) in enumerate([(-460, -1100, 560, 110), (460, -860, 640, 130), (-100, -1450, 420, 90),
                                      (900, -1250, 380, 80), (-1050, -700, 360, 70)]):
        C.cloud(d, ('cl', i), x, y, w, h, c, ink=True)


def far(d, light):
    c = C.colors(light)
    r = d.r('far')
    xs = np.linspace(-1900, 1900, 30)
    prof = [(x, BAY_Y - 120 - 70 * np.sin(x / 400 + 0.4) - 30 * np.sin(x / 150) + r.uniform(-6, 6)) for x in xs]
    hills = np.vstack([prof, [(1900, BAY_Y + 20), (-1900, BAY_Y + 20)]])
    d.fill(hills, c.far_tree, 'hills', smooth=False, step=8 * C.wu(d))
    tex.hard_shadow(d, 'hills_sh', hills, (-1900, BAY_Y - 80), (1900, BAY_Y - 200), (0, BAY_Y + 20), c.far_tree_sh)
    C.fir_row(d, 'firs', -1900, 1900, BAY_Y - 60, 50, 110, c, tone='far', spacing=0.5, ink=False, jitter_y=30)
    bay = C.rect(-1900, BAY_Y, 1900, 400)
    C.water_band(d, 'bay', bay, c, n_ticks=50, tick_len=30, glint_n=12, glint_zone=C.rect(-600, BAY_Y + 10, 600, -300))


# ---------------------------------------------------------------- back: shore buildings
def back(d, light):
    c = C.colors(light)
    winter = light == 'winter'
    shore = np.array([(-1900, SHORE_Y - 30), (1900, SHORE_Y - 50), (1900, 300), (-1900, 300)])
    d.fill(shore, c.grass, 'shore', smooth=False, step=8 * C.wu(d))
    d.ink([(-1900, SHORE_Y - 30), (1900, SHORE_Y - 50)], 'shoreline', w=2.0, color=c.ink_far, taper=(0.02, 0.02))
    # jetty into the bay
    jet = np.array([(-120, SHORE_Y - 34), (-60, SHORE_Y - 34), (-30, BAY_Y + 30), (-70, BAY_Y + 30)])
    d.fill(jet, c.wood, 'jetty', smooth=False)
    for k in range(5):
        u = k / 4
        px = -95 + 45 * u
        py = SHORE_Y - 34 + (BAY_Y + 30 - SHORE_Y + 34) * u
        d.ink([(px - 20, py), (px - 20, py + 40)], ('pile', k), w=2.0, smooth=False)
    d.outline(jet, 'jetty', w=1.8, breaks=2, smooth=False)
    # trees (big-leaf maples: cobalt clouds of foliage; bare in winter)
    for k, (x, y, s) in enumerate([(-1100, SHORE_Y + 10, 1.2), (-850, SHORE_Y - 10, 0.9), (980, SHORE_Y - 10, 1.1),
                                   (1250, SHORE_Y + 20, 1.3)]):
        _maple(d, ('maple', k), x, y, s, c, winter)
    # barracks: white walls, red roofs
    for k, (x, w, h) in enumerate([(200, 300, 130), (560, 240, 110)]):
        _barracks(d, ('barr', k), x, SHORE_Y - 20, w, h, c, winter)
    _blockhouse(d, c, winter)


def _maple(d, key, x, y, s, c, winter):
    r = d.r(key, 'maple')
    trunk = np.array([(x - 18 * s, y), (x - 10 * s, y - 220 * s), (x + 10 * s, y - 220 * s), (x + 18 * s, y)])
    d.fill(trunk, c.wood_dark, (key, 'trunk'), smooth=False)
    d.outline(trunk, (key, 'trunk'), w=2.0, breaks=2, smooth=False)
    if winter:
        for b in range(7):
            a = -np.pi / 2 + r.uniform(-1.0, 1.0)
            p0 = np.array([x, y - r.uniform(120, 210) * s])
            p1 = p0 + np.array([np.cos(a), np.sin(a)]) * r.uniform(90, 170) * s
            d.ink([p0, (p0 + p1) / 2 + r.uniform(-10, 10, 2), p1], (key, 'br', b), w=2.2, taper=(0.1, 0.9))
            d.ink([p1 - (p1 - p0) * 0.1 + (0, -3), p1 + (0, -3)], (key, 'snowbr', b), w=3.0, color=P.cream,
                  taper=(0.4, 0.6))
        return
    for b in range(6):
        cx = x + r.uniform(-110, 110) * s
        cy = y - r.uniform(220, 380) * s
        rx = r.uniform(80, 130) * s
        ry = rx * 0.75
        blob = K.ellipse_pts(cx, cy, rx, ry, 0, 18, wob=0.12, r=d.r(key, 'b', b))
        C.two_tone(d, (key, 'f', b), blob, c.tree, c.tree_sh, (cx - rx, cy + ry * 0.2), (cx + rx * 0.6, cy - ry),
                   (cx + rx, cy + ry))
        d.ink(blob[9:18], (key, 'fi', b), w=1.8, taper=(0.3, 0.3))


def _barracks(d, key, x, y, w, h, c, winter):
    wall = C.rect(x - w / 2, y - h, x + w / 2, y)
    d.fill(wall, c.plaster, (key, 'wall'), smooth=False)
    tex.hard_shadow(d, (key, 'wsh'), wall, (x + w * 0.15, y - h - 10), (x + w * 0.4, y + 10), (x + w, y), c.plaster_sh)
    for k in range(int(w / 70)):
        wx = x - w / 2 + 40 + k * 70
        d.fill(C.rect(wx, y - h * 0.7, wx + 24, y - h * 0.35), P.cobalt_dd, (key, 'win', k), smooth=False)
    roof = np.array([(x - w / 2 - 16, y - h), (x - w / 2 + 30, y - h - 70), (x + w / 2 - 30, y - h - 70),
                     (x + w / 2 + 16, y - h)])
    d.fill(roof, c.red_roof, (key, 'roof'), smooth=False)
    tex.hard_shadow(d, (key, 'rsh'), roof, (x + w * 0.1, y - h - 80), (x + w * 0.3, y - h + 10), (x + w, y - h),
                    c.red_roof_sh)
    if winter:
        d.fill(np.array([(x - w / 2 + 26, y - h - 72), (x + w / 2 - 26, y - h - 72), (x + w / 2 - 8, y - h - 40),
                         (x - w / 2 + 8, y - h - 40)]), P.cream, (key, 'snowroof'), smooth=False)
    d.outline(np.vstack([roof, wall[[2, 3]]]), (key, 'ink'), w=2.0, breaks=2, smooth=False)


def _blockhouse(d, c, winter):
    """Two-storey white blockhouse on a stone base; the upper storey overhangs."""
    x, y = SPOTS['blockhouse']
    base = C.rect(x - 150, y - 70, x + 150, y)
    d.fill(base, c.stone, 'bh_base', smooth=False)
    tex.masonry(d, 'bh_stones', (x - 150, y - 70, x + 150, y), course=24 * C.wu(d), stone=(36 * C.wu(d), 60 * C.wu(d)),
                light=c.stone, shade=c.stone_sh, w=1.4, crack_p=0.3, ticks_n=1)
    low = C.rect(x - 130, y - 230, x + 130, y - 70)
    d.fill(low, c.plaster, 'bh_low', smooth=False)
    tex.planks(d, 'bh_low_pl', low, width=22 * C.wu(d), ang=0.0, w=1.2, grain=1, color=FINE)
    tex.hard_shadow(d, 'bh_low_sh', low, (x - 130, y - 200), (x + 130, y - 120), (x, y - 240), c.plaster_sh)
    up = C.rect(x - 160, y - 400, x + 160, y - 230)
    d.fill(up, c.plaster, 'bh_up', smooth=False)
    tex.planks(d, 'bh_up_pl', up, width=22 * C.wu(d), ang=0.0, w=1.2, grain=1, color=FINE)
    tex.hard_shadow(d, 'bh_up_sh', up, (x + 20, y - 410), (x + 90, y - 220), (x + 200, y - 300), c.plaster_sh)
    for k in range(3):
        lx = x - 100 + k * 100
        d.fill(C.rect(lx - 9, y - 330, lx + 9, y - 300), P.ink, ('loop', k), smooth=False)      # loopholes
    d.fill(C.rect(x - 30, y - 150, x + 30, y - 70), P.cobalt_dd, 'bh_door', smooth=False)
    roof = np.array([(x - 190, y - 400), (x, y - 520), (x + 190, y - 400)])
    d.fill(roof, c.roof, 'bh_roof', smooth=False)
    tex.hard_shadow(d, 'bh_roof_sh', roof, (x, y - 530), (x + 40, y - 390), (x + 200, y - 400), c.roof_sh)
    if winter:
        d.fill(np.array([(x - 170, y - 404), (x, y - 520), (x + 170, y - 404), (x + 120, y - 430), (x, y - 500),
                         (x - 120, y - 430)]), P.cream, 'bh_snow', smooth=False)
    for poly, key in ((base, 'bh_base'), (low, 'bh_low'), (up, 'bh_up'), (roof, 'bh_roof')):
        d.outline(poly, key, w=2.4, breaks=2, smooth=False)


# ---------------------------------------------------------------- mid: parade ground
def mid(d, light):
    c = C.colors(light)
    winter = light == 'winter'
    r = d.r('parade')
    ground = C.rect(-1900, SHORE_Y + 60, 1900, 1800)
    d.fill(ground, c.grass, 'ground', smooth=False, step=10 * C.wu(d))
    # long hard shadows of the trees and tents across the field (violet / lilac in winter)
    for i, (xa, ya, xb, yb, wd) in enumerate([(-1500, SHORE_Y + 80, -300, 900, 180), (800, SHORE_Y + 80, 1900, 600, 220)]):
        C.shadow_band(d, ('fsh', i), ground, (xa, ya), (xb, yb), wd, c.grass_sh)
    if not winter:
        C.grass_tufts(d, 'tufts', np.array([(-1900, SHORE_Y + 100), (1900, SHORE_Y + 100), (1900, 1500),
                                            (-1900, 1500)]), 220, c, h=26)
    else:
        r2 = d.r('snowticks')
        for k, (x, y) in enumerate(tex.scatter(r2, np.array([(-1900, SHORE_Y + 100), (1900, SHORE_Y + 100),
                                                               (1900, 1500), (-1900, 1500)]), 120)):
            d.ink([(x - 14, y), (x, y - 3), (x + 14, y)], ('snowtick', k), w=1.4, color=P.lilac_d, alpha=0.8,
                  taper=(0.5, 0.5))
    # the formal garden (left-middle): geometric beds edged with box, gravel paths
    _garden(d, -1100, 80, c, winter)
    # tents side by side: Americans (blue-trimmed) left of centre, British (red-trimmed) right
    for k in range(3):
        _tent(d, ('ustent', k), -560 + 150 * k, 40 - (k % 2) * 26, 0.9, c, P.cobalt, winter)
        _tent(d, ('uktent', k), 170 + 150 * k, 40 - (k % 2) * 26, 0.9, c, P.red, winter)
    # flagpole bases (the poles themselves are drawn with the flags by the shot code)
    for key in ('flag_uk', 'flag_us'):
        fx, fy = SPOTS[key]
        d.fill(K.ellipse_pts(fx, fy, 40, 12, 0, 14), c.soil, (key, 'base'))
    _table(d, c, winter)


def _garden(d, x, y, c, winter):
    beds = [(-220, -40, -40, 60), (40, -40, 220, 60), (-220, 90, -40, 190), (40, 90, 220, 190)]
    gravel = C.rect(x - 260, y - 70, x + 260, y + 220)
    d.fill(gravel, c.gravel, 'gravel', smooth=False)
    for k, (a, b, e, f) in enumerate(beds):
        bed = C.rect(x + a, y + b, x + e, y + f)
        d.fill(bed, c.soil, ('bed', k), smooth=False)
        if not winter:
            for q in range(5):
                fx = x + a + 20 + q * (e - a - 40) / 4
                d.dot(fx, y + (b + f) / 2, 9, [P.red, P.ochre, P.lilac][q % 3], ('flw', k, q))
        hedge = np.vstack([C.rect(x + a - 8, y + b - 8, x + e + 8, y + f + 8)])
        d.ink(np.vstack([hedge, hedge[:1]]), ('hedge', k), w=5.0, color=c.tree if not winter else P.cream,
              taper=(0.0, 0.0), smooth=False)
    d.outline(gravel, 'gravel', w=1.6, breaks=2, smooth=False)


def _tent(d, key, x, y, s, c, trim, winter):
    w, h = 160 * s, 150 * s
    front = np.array([(x - w / 2, y), (x, y - h), (x + w / 2, y)])
    side = np.array([(x, y - h), (x + w * 0.9, y - h * 0.94), (x + w * 1.2, y - 6 * s), (x + w / 2, y)])
    d.fill(side, c.canvas_sh, (key, 'side'), smooth=False)
    d.fill(front, c.canvas, (key, 'front'), smooth=False)
    d.fill(np.array([(x - w * 0.13, y), (x, y - h * 0.6), (x + w * 0.13, y)]), P.cobalt_dd, (key, 'door'),
           smooth=False)
    # national trim: a scalloped valance along the ridge
    val = np.array([(x, y - h), (x + w * 0.9, y - h * 0.94), (x + w * 0.9, y - h * 0.8), (x, y - h * 0.86)])
    d.fill(val, trim, (key, 'trim'), smooth=False)
    if winter:
        d.fill(np.array([(x - w * 0.1, y - h * 0.9), (x, y - h - 4), (x + w * 0.9, y - h * 0.94 - 4),
                         (x + w * 0.95, y - h * 0.85)]), P.cream, (key, 'snow'), smooth=False)
    d.outline(np.vstack([front, side[1:3]]), (key, 'ink'), w=2.0, breaks=2, smooth=False)


def _table(d, c, winter):
    x, y = SPOTS['table']
    top = np.array([(x - 460, y - 210), (x + 460, y - 210), (x + 480, y - 180), (x - 480, y - 180)])
    cloth = np.array([(x - 480, y - 180), (x + 480, y - 180), (x + 470, y - 90), (x - 470, y - 90)])
    for sgn in (-1, 1):
        for q in (0.15, 0.85):
            lx = x + sgn * 460 * q
            d.ink([(lx, y - 100), (lx + sgn * 6, y)], ('leg', sgn, q), w=6, color=c.wood_dark, taper=(0.0, 0.0))
    d.fill(top, P.cream, 'tabletop', smooth=False)
    d.fill(cloth, P.cream, 'cloth', smooth=False)
    tex.hard_shadow(d, 'cloth_sh', cloth, (x + 60, y - 200), (x + 140, y - 80), (x + 600, y - 100), P.lilac_d)
    # scalloped hem
    xs = np.linspace(x - 470, x + 470, 18)
    hem = []
    for i in range(len(xs) - 1):
        hem += [(xs[i], y - 90), ((xs[i] + xs[i + 1]) / 2, y - 78)]
    d.ink(np.array(hem), 'hem', w=2.0, smooth=True, taper=(0.05, 0.05))
    d.outline(np.vstack([top, cloth[2:]]), 'table', w=2.4, breaks=2, smooth=False)
    # a pie, a jug, plates (the mugs are the shot code's props)
    d.fill(K.ellipse_pts(x - 250, y - 214, 60, 16, 0, 16), P.ochre, 'pie')
    d.ink(np.vstack([K.ellipse_pts(x - 250, y - 214, 60, 16, 0, 16)]), 'pieink', w=1.8, closed=True)
    jug = np.array([(x + 240, y - 300), (x + 290, y - 300), (x + 300, y - 214), (x + 230, y - 214)])
    d.fill(jug, P.cobalt, 'jug', smooth=False)
    d.outline(jug, 'jug', w=1.8, breaks=2, smooth=False)
    d.glint(x + 255, y - 276, 9, 'jugglint')
    for k in range(3):
        d.fill(K.ellipse_pts(x - 60 + k * 90, y - 212, 34, 9, 0, 12), P.lilac, ('plate', k))


# ---------------------------------------------------------------- fore (front=True)
def fore(d, light):
    c = C.colors(light)
    winter = light == 'winter'
    for k, (x0, y0, x1, y1) in enumerate([(-1500, 1130, -520, 1260), (560, 1150, 1500, 1280)]):
        hedge = np.array([(x0, y1), (x0 + 30, y0), (x1 - 30, y0 - 10), (x1, y1)])
        d.fill(hedge, c.tree if not winter else P.cream, ('hedge', k), smooth=False)
        tex.hard_shadow(d, ('hedgesh', k), hedge, (x0, y0 + 50), (x1, y0 + 30), (x0, y1), c.tree_sh if not winter
                        else P.lilac_d)
        tex.dash_rows(d, ('leaves', k), hedge, spacing=24 * C.wu(d), dash=12 * C.wu(d), ang=-0.6, w=1.4,
                      color=c.tree_sh if not winter else P.lilac_d, alpha=0.9, lod_skip=False)
        d.outline(hedge, ('hedge', k), w=3.0, breaks=2, smooth=False)


LAYERS = [
    dict(name='sky', depth=0.05, box=(-1700, -2400, 1700, 600), draw=sky),
    dict(name='far', depth=0.3, box=(-1900, -900, 1900, 400), draw=far),
    dict(name='back', depth=0.6, box=(-1900, -900, 1900, 300), draw=back),
    dict(name='mid', depth=1.0, box=(-1900, -260, 1900, 1800), draw=mid),
    dict(name='fore', depth=1.35, box=(-1600, 1000, 1600, 1500), draw=fore, front=True),
]
