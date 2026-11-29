"""GUNPORT: extreme close on a British warship's side at night.

Hull planks with seams, grain and bolt heads; the chequer band; ONE big open
gunport (dark inside, a salmon glow from the gun crew's lit match) with its lid
hinged up above; a hanging lantern; a leather fire bucket on a hook; the sea at the
bottom with glints; moonlight from the upper right rims the edges in pink/lilac.
The cannon muzzle and the linstock are drawn by the shot code at SPOTS.

Layers: sky (moon above the rail), mid (hull), sea (front of hull, bottom),
fore (front=True: a hanging rope at the left edge).
"""
import numpy as np
from kit import ink as K
from kit import tex
from kit.palette import P
from kit.ink import INK, FINE
from . import _common as C

NAME = 'gunport'
LIGHTS = ('night',)
REF = (0.0, 0.0)
CHAR_SCALE = 0.7
RAIL_Y = -760
WATER_Y = 640
PORT = (-200, -320, 200, 60)          # x0, y0, x1, y1 of the port opening

SPOTS = {
    'muzzle': (0, -120),          # centre of the opening: the muzzle comes out here
    'linstock': (-90, -250),      # inside the port, upper left: where the lit match glows
    'lantern': (380, -300),
    'bucket': (-430, 120),        # rim centre of the hanging fire bucket
    'port_floor': (0, 60),
}


def sky(d, light):
    C.sky_bands(d, 'sky', (-1700, -2200, 1700, 0), [(-2200, P.cobalt_dd), (-1100, P.cobalt_d)])
    C.stars(d, 'stars', (-1700, -2200, 1700, -800), 60)
    C.moon(d, 'moon', 310, -905, 96, halo=True)


def mid(d, light):
    r = d.r('hull')
    hull = C.rect(-1900, RAIL_Y, 1900, WATER_Y + 200)
    d.fill(hull, P.cobalt_dd, 'hull', smooth=False, step=12 * C.wu(d))
    # planks: horizontal strakes with seams, grain, treenails / bolt heads
    y = RAIL_Y + 40
    j = 0
    while y < WATER_Y + 200:
        hgt = r.uniform(70, 92)
        d.ink([(-1900, y), (1900, y + r.uniform(-3, 3))], ('seam', j), w=2.4, color=INK, taper=(0.02, 0.02))
        # moonlight catches the lower lip of each strake: a thin pink rim
        d.ink([(-1900, y + 4), (1900, y + 6)], ('seamrim', j), w=1.4, color=P.cobalt, alpha=0.9, taper=(0.02, 0.02))
        x = -1900 + r.uniform(0, 300)
        while x < 1900:
            pl = r.uniform(380, 700)
            d.ink([(x, y + 4), (x + 2, y + hgt - 4)], ('butt', j, int(x)), w=1.8, taper=(0.1, 0.1))
            for b in range(2):
                d.dot(x + 14, y + hgt * (0.3 + 0.4 * b), 4.5, P.ink, ('bolt', j, int(x), b))
                d.dot(x + 13, y + hgt * (0.3 + 0.4 * b) - 1.5, 1.6, P.lilac_d, ('boltglint', j, int(x), b), alpha=0.8)
            for g in range(3):
                gx = x + r.uniform(40, pl - 40)
                gy = y + r.uniform(0.25, 0.75) * hgt
                L = r.uniform(40, 110)
                d.fine([(gx - L / 2, gy), (gx, gy + r.uniform(-3, 3)), (gx + L / 2, gy + r.uniform(-2, 2))],
                       ('grain', j, int(x), g), w=1.2, color=P.cobalt_d, alpha=0.9)
            x += pl
        y += hgt
        j += 1
    # the chequer band (lilac in moonlight) the port interrupts
    band = C.rect(-1900, -380, 1900, -260 + 0)
    d.fill(band, P.lilac_d, 'band', smooth=False, step=10 * C.wu(d))
    tex.hard_shadow(d, 'band_sh', band, (-1900, -300), (1900, -340), (0, -200), P.violet)
    for k in range(2):
        d.ink([(-1900, -380 + k * 120), (1900, -380 + k * 120)], ('bandink', k), w=2.2, taper=(0.02, 0.02))
    # moonlight wash on the right half of the hull, two flat tones with a hard diagonal edge
    tex.hard_shadow(d, 'moonwash', hull, (240, RAIL_Y), (1100, WATER_Y + 200), (1900, RAIL_Y), P.cobalt_d, alpha=0.55)
    # rail / gunwale at the top, rimmed
    rail = C.rect(-1900, RAIL_Y - 70, 1900, RAIL_Y + 10)
    d.fill(rail, P.cobalt_d, 'rail', smooth=False)
    d.ink([(-1900, RAIL_Y - 70), (1900, RAIL_Y - 66)], 'railrim', w=3.6, color=P.pink_light, taper=(0.02, 0.02))
    d.ink([(-1900, RAIL_Y + 10), (1900, RAIL_Y + 10)], 'railink', w=2.6, taper=(0.02, 0.02))
    _port(d)
    _lantern_bracket(d)
    _bucket(d)


def _port(d):
    x0, y0, x1, y1 = PORT
    fr = 34
    # frame (sill + jambs) in wood, rimmed by moonlight on the upper-right edges
    frame = C.rect(x0 - fr, y0 - fr, x1 + fr, y1 + fr)
    d.fill(frame, P.cobalt, 'frame', smooth=False)
    tex.hard_shadow(d, 'frame_sh', frame, (x0 - fr, y1 + fr), (x1 + fr, y0 - fr), (x0 - 2 * fr, y1 + 2 * fr),
                    P.cobalt_d)
    d.outline(frame, 'frame', w=3.0, breaks=2, smooth=False)
    # the opening: dark, with the glow of the match from inside
    hole = C.rect(x0, y0, x1, y1)
    d.fill(hole, P.ink, 'hole', smooth=False)
    d.begin_clip(hole, 'holeclip', jitter=0, smooth=False)
    for i, (k, a) in enumerate(((260, 0.12), (170, 0.18), (100, 0.26))):
        d.fill(K.ellipse_pts(SPOTS['linstock'][0], SPOTS['linstock'][1], k, k * 0.85, 0, 24), P.salmon_light,
               ('glow', i), alpha=a)
    # inside edges of the frame (thickness of the hull) catching the glow
    d.fill(np.array([(x0, y0), (x1, y0), (x1 - 40, y0 + 40), (x0 + 40, y0 + 40)]), P.red_d, 'reveal_top', smooth=False)
    d.fill(np.array([(x0, y0), (x0 + 40, y0 + 40), (x0 + 40, y1 - 30), (x0, y1)]), P.red_d, 'reveal_l', smooth=False,
           alpha=0.8)
    d.end()
    d.ink(np.vstack([hole, hole[:1]]), 'holeink', w=3.4, smooth=False, taper=(0.0, 0.0))
    # the sill lit pink on its top face (moonlight)
    d.fill(np.array([(x0 - fr, y1 + fr - 12), (x1 + fr, y1 + fr - 12), (x1 + fr, y1 + fr), (x0 - fr, y1 + fr)]),
           P.pink_light, 'sill_rim', smooth=False)
    # lid hinged up above the port, angled out toward us (we see its inner face)
    lid = np.array([(x0 - fr - 10, y0 - fr - 10), (x1 + fr + 10, y0 - fr - 10), (x1 + fr + 70, y0 - fr - 250),
                    (x0 - fr + 60, y0 - fr - 250)])
    d.fill(lid, P.cobalt, 'lid', smooth=False)
    tex.planks(d, 'lid_pl', lid, width=60 * C.wu(d), ang=np.pi / 2 + 0.12, w=1.6, grain=2, color=INK)
    tex.hard_shadow(d, 'lid_sh', lid, (x0 - fr, y0 - fr - 120), (x1 + fr + 80, y0 - fr - 60), (0, y0), P.cobalt_d)
    d.ink(lid[[3, 2]], 'lidrim', w=3.6, color=P.pink_light, taper=(0.1, 0.1))
    d.outline(lid, 'lid', w=3.0, breaks=2, smooth=False)
    # hinge irons and the lid rope
    for k, hx in enumerate((x0 + 30, x1 - 30)):
        d.fill(np.array([(hx - 14, y0 - fr - 16), (hx + 14, y0 - fr - 16), (hx + 18, y0 - fr - 150),
                         (hx - 10, y0 - fr - 150)]), P.ink, ('hinge', k), smooth=False)
        d.dot(hx + 2, y0 - fr - 140, 6, P.lilac_d, ('hingebolt', k))
    C.rope(d, 'lidrope', (x1 + fr + 60, y0 - fr - 240), (x1 + 120, RAIL_Y - 30), sag=0.02, w=2.2)


def _lantern_bracket(d):
    lx, ly = SPOTS['lantern']
    d.ink([(lx, ly - 120), (lx + 110, ly - 120), (lx + 110, ly - 170)], 'bracket', w=3.4, smooth=False,
          taper=(0.05, 0.05))
    C.lantern(d, 'lantern', lx, ly, 34, C.colors('night'), hang=(lx, ly - 120))


def _bucket(d):
    bx, by = SPOTS['bucket']
    w0, w1, h = 70, 56, 120
    body = np.array([(bx - w0, by), (bx + w0, by), (bx + w1, by + h), (bx - w1, by + h)])
    d.fill(body, P.red_d, 'bucket', smooth=False)     # leather fire bucket, painted
    tex.hard_shadow(d, 'bucket_sh', body, (bx + 10, by - 10), (bx + 24, by + h + 10), (bx + w0, by), P.cobalt_dd,
                    alpha=0.6)
    for k in range(2):
        d.ink([(bx - w0 + 4 + k * 4, by + 18 + k * 70), (bx + w0 - 4 - k * 4, by + 18 + k * 70)], ('hoop', k), w=2.2,
              color=P.ink, taper=(0.05, 0.05))
    rim = K.ellipse_pts(bx, by, w0, 16, 0, 20)
    d.fill(rim, P.cobalt_dd, 'bucket_water')
    d.ink([(bx - 30, by - 2), (bx + 20, by + 3)], 'waterglint', w=2.0, color=P.lilac, alpha=0.9, taper=(0.5, 0.5))
    d.ink(np.vstack([rim]), 'rim', w=2.6, closed=True)
    d.outline(body, 'bucket', w=2.8, breaks=2, smooth=False)
    # crown painted on the leather (a small ochre mark)
    d.fill(np.array([(bx - 16, by + 64), (bx - 8, by + 48), (bx, by + 60), (bx + 8, by + 48), (bx + 16, by + 64)]),
           P.ochre, 'crown', smooth=False)
    # rope handle to a hook in the hull
    C.rope(d, 'handle', (bx - w0 + 6, by + 4), (bx + w0 - 6, by + 4), sag=-0.35, w=2.0)
    d.ink([(bx, by - 46), (bx, by - 80), (bx + 14, by - 92)], 'hook', w=3.2, taper=(0.1, 0.2))


def sea(d, light):
    r = d.r('sea')
    water = C.rect(-1900, WATER_Y, 1900, 2000)
    d.fill(water, P.cobalt_d, 'water', smooth=False, step=12 * C.wu(d))
    xs = np.linspace(-1900, 1900, 50)
    foam = np.vstack([[(x, WATER_Y - 6 + 8 * np.sin(x / 60)) for x in xs],
                      [(x, WATER_Y + 18 + 10 * np.sin(x / 45 + 1)) for x in xs[::-1]]])
    d.fill(foam, P.lilac_d, 'foam', smooth=False, step=6 * C.wu(d))
    d.ink(np.array([(x, WATER_Y + 18 + 10 * np.sin(x / 45 + 1)) for x in xs]), 'foamink', w=1.8, color=INK,
          alpha=0.7, smooth=False)
    tex.wave_ticks(d, 'waves', C.rect(-1900, WATER_Y + 60, 1900, 1800), 60, length=60 * C.wu(d), w=2.0,
                   color=P.lilac, alpha=0.6)
    for k in range(26):
        x = r.uniform(-1500, 1500)
        y = r.uniform(WATER_Y + 60, 1500)
        L = r.uniform(16, 50)
        d.ink([(x - L, y), (x + L, y)], ('glint', k), w=2.6, color=P.pink_light, alpha=0.85, taper=(0.5, 0.5),
              smooth=False)
    # the salmon glow of the port reflected on the water below it
    for k in range(10):
        y = WATER_Y + 40 + k * 40
        L = 50 + k * 14
        d.ink([(-L + r.uniform(-20, 20), y), (L + r.uniform(-20, 20), y)], ('portrefl', k), w=3.0,
              color=P.salmon_light, alpha=0.5 - k * 0.04, taper=(0.5, 0.5), smooth=False)


def fore(d, light):
    # a hanging rope at the left edge, out of focus in feel (thick, dark, rim-lit)
    pts = np.array([(-480, -1400), (-450, -800), (-480, -200), (-440, 400), (-470, 1100)])
    d.ink(pts, 'rope', w=26, color=P.ink, taper=(0.0, 0.0), swell=0.1, wobble=2.0)
    d.ink(pts + np.array([8, 0]), 'roperim', w=4, color=P.pink_light, alpha=0.7, taper=(0.1, 0.1))
    r = d.r('lay')
    for k in range(40):
        y = -1400 + k * 64
        d.ink([(-490, y), (-458, y + 26)], ('lay', k), w=2.2, color=P.cobalt_d, alpha=0.9, taper=(0.3, 0.3),
              smooth=False)


LAYERS = [
    dict(name='sky', depth=0.05, box=(-1700, -2200, 1700, 0), draw=sky),
    dict(name='mid', depth=1.0, box=(-1900, -900, 1900, 900), draw=mid),
    dict(name='sea', depth=1.0, box=(-1900, 560, 1900, 2000), draw=sea),
    dict(name='fore', depth=1.35, box=(-900, -1500, -300, 1200), draw=fore, front=True),
]
