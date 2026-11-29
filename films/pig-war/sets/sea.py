"""SEA: Haro Strait at night (moon + halo) or dusk (setting sun), Vancouver Island
on the horizon. Ships are NOT baked in: draw them with ship(d, kind, light) in
ship-local units (origin = waterline amidships, bow to the RIGHT; mirror for left)
and place them at SPOTS ship_1..5 with SHIP_SCALES.

Layers: sky, far (coast), mid (the water), shore (rocks at the bottom where a figure
can stand: SPOTS['shore']), fore (front=True).
"""
import numpy as np
from kit import ink as K
from kit import tex
from kit.palette import P
from kit.ink import INK, FINE
from . import _common as C

NAME = 'sea'
LIGHTS = ('night', 'dusk')
REF = (0.0, 0.0)
CHAR_SCALE = 0.7
HORIZON = -250
MOON = (230, -660, 92)
SUN = (-160, -258, 78)

SPOTS = {
    'horizon': (0, HORIZON),
    'ship_1': (-620, -228), 'ship_2': (560, -205), 'ship_3': (-260, -110), 'ship_4': (330, 90), 'ship_5': (-380, 360),
    'shore': (-260, 940),
    'moon': MOON[:2], 'sun': SUN[:2],
}
SHIP_SCALES = {'ship_1': 0.15, 'ship_2': 0.2, 'ship_3': 0.3, 'ship_4': 0.42, 'ship_5': 0.62}
SHIP_BOX = {'frigate': (-1120, -1540, 1180, 80), 'sloop': (-760, -1120, 820, 70)}


# ---------------------------------------------------------------- sky
def sky(d, light):
    c = C.colors(light)
    box = (-1700, -2400, 1700, 700)
    if light == 'dusk':
        C.sky_bands(d, 'sky', box, [(-2400, P.cobalt), (-1100, P.violet), (-640, P.red_l), (-420, P.salmon_light),
                                     (-320, P.pink_light)])
        for i, (x, y, w, h) in enumerate([(-640, -760, 520, 50), (420, -900, 640, 60), (900, -560, 380, 40),
                                          (-1000, -520, 420, 36)]):
            C.cloud(d, ('cl', i), x, y, w, h, c)
    else:
        C.sky_bands(d, 'sky', box, [(-2400, P.cobalt_dd), (-1150, P.cobalt_d), (-520, P.cobalt)])
        C.stars(d, 'stars', (-1700, -2400, 1700, -380), 140)
        C.moon(d, 'moon', MOON[0], MOON[1], MOON[2], halo=True)
        for i, (x, y, w, h) in enumerate([(-560, -900, 560, 60), (700, -1100, 480, 50), (-1000, -560, 360, 40)]):
            C.cloud(d, ('cl', i), x, y, w, h, c)


# ---------------------------------------------------------------- far: Vancouver Island coast
def far(d, light):
    c = C.colors(light)
    r = d.r('coast')
    if light == 'dusk':
        C.sun(d, 'sun', SUN[0], SUN[1], SUN[2], c, horizon_y=None)
    # the water lives on this far layer so the horizon stays put while the camera moves
    water_col, band_col = (P.cobalt_d, P.cobalt) if light == 'night' else (P.cobalt, P.violet)
    d.fill(C.rect(-1900, HORIZON, 1900, 2400), water_col, 'water', smooth=False, step=12 * C.wu(d))
    d.fill(C.rect(-1900, HORIZON, 1900, HORIZON + 60), band_col, 'farband', smooth=False, step=12 * C.wu(d))
    tex.wave_ticks(d, 'farwaves', C.rect(-1900, HORIZON + 70, 1900, 200), 80, length=24 * C.wu(d), w=1.3,
                   color=c.water_tick, alpha=0.45)
    xs = np.linspace(-1900, 1900, 40)
    prof = []
    for x in xs:
        hgt = 70 + 55 * np.sin(x / 380 + 0.6) + 30 * np.sin(x / 140)
        if x > 400:
            hgt *= max(0.0, 1 - (x - 400) / 900)       # the coast falls away to open water on the right
        prof.append((x, HORIZON - 6 - max(hgt, 0) + r.uniform(-4, 4)))
    coast = np.vstack([prof, [(1900, HORIZON + 40), (-1900, HORIZON + 40)]])
    col = c.far_tree if light == 'dusk' else P.cobalt_dd
    d.fill(coast, col, 'coast', smooth=False, step=8 * C.wu(d))
    if light == 'dusk':
        tex.hard_shadow(d, 'coast_sh', coast, (-1900, HORIZON - 30), (1900, HORIZON - 120), (0, HORIZON + 40),
                        c.far_tree_sh)
    C.fir_row(d, 'coast_firs', -1900, 500, HORIZON - 70, 30, 60, c, tone='far', spacing=0.55, ink=False, jitter_y=30)
    if light == 'night':
        for k in range(9):
            x = r.uniform(-1500, 300)
            d.dot(x, HORIZON - r.uniform(8, 40), 3.2, P.salmon_light, ('farlight', k), alpha=0.9)


# ---------------------------------------------------------------- mid: water
def mid(d, light):
    c = C.colors(light)
    r = d.r('sea')
    # (transparent layer: the water fill is on the far layer) wave ticks grow toward us
    for band, (y0, y1, n, L, w) in enumerate([(0, 500, 60, 46, 1.6), (500, 1500, 50, 80, 2.0)]):
        tex.wave_ticks(d, ('waves', band), C.rect(-1900, y0, 1900, y1), n, length=L * C.wu(d), w=w,
                       color=c.water_tick, alpha=0.5)
    # glitter path under the moon / sun
    gx = MOON[0] if light == 'night' else SUN[0]
    col = P.lilac if light == 'night' else P.pink_light
    for k in range(70):
        y = HORIZON + 8 + (1500 - HORIZON) * (r.uniform() ** 1.7)
        spread = 40 + (y - HORIZON) * 0.22
        x = gx + r.uniform(-1, 1) * spread
        L = (10 + (y - HORIZON) * 0.05) * r.uniform(0.6, 1.4)
        d.ink([(x - L, y), (x + L, y)], ('glitter', k), w=2.0 + (y - HORIZON) / 500, color=col, alpha=0.9,
              taper=(0.5, 0.5), wobble=0, smooth=False)


# ---------------------------------------------------------------- shore (figures stand here)
def shore(d, light):
    c = C.colors(light)
    r = d.r('shore')
    xs = np.linspace(-1900, 1900, 30)
    edge = [(x, 820 + 90 * np.sin(x / 300 + 1.0) + 40 * np.sin(x / 110) + r.uniform(-6, 6)) for x in xs]
    land = np.vstack([edge, [(1900, 1800), (-1900, 1800)]])
    lit, shade = (P.cobalt, P.cobalt_dd) if light == 'night' else (P.salmon_light, P.cobalt_d)
    d.fill(land, shade, 'land', smooth=False, step=10 * C.wu(d))
    # lit top edge band (rim light from the sky), hard lower edge
    rim = np.vstack([edge, [(x, y + 34) for x, y in edge[::-1]]])
    d.fill(rim, lit, 'rim', smooth=False, step=8 * C.wu(d))
    d.ink(np.array(edge), 'edge', w=2.6, smooth=False, taper=(0.02, 0.02))
    for k, (x, y, s) in enumerate([(-700, 860, 70), (420, 900, 90), (900, 820, 60), (-1100, 900, 80)]):
        rock = K.ellipse_pts(x, y, s * 1.4, s * 0.8, 0.1, 14, wob=0.15, r=d.r('rock', k))
        C.two_tone(d, ('rock', k), rock, lit, shade, (x - s, y - s), (x + s * 0.6, y + s), (x + s * 2, y))
        d.outline(rock, ('rock', k), w=2.4, breaks=2)
    C.grass_tufts(d, 'tufts', np.array([(-1900, 900), (1900, 900), (1900, 1300), (-1900, 1300)]), 60,
                  c, h=40, color=lit, alpha=0.9)
    # foam where the water meets the rocks
    for k in range(20):
        x = r.uniform(-1500, 1500)
        y = 820 + 90 * np.sin(x / 300 + 1.0) + 40 * np.sin(x / 110) - 6
        d.ink([(x - 30, y), (x, y - 6), (x + 30, y)], ('foam', k), w=2.2, color=P.lilac if light == 'night' else
              P.pink_light, alpha=0.85, taper=(0.5, 0.5))


def fore(d, light):
    lit, shade = (P.cobalt, P.cobalt_dd) if light == 'night' else (P.red_l, P.cobalt_dd)
    for k, (x, y, s) in enumerate([(-820, 1150, 1.3), (860, 1180, 1.6)]):
        rock = K.ellipse_pts(x, y, 200 * s, 110 * s, 0.05, 16, wob=0.12, r=d.r('frock', k))
        C.two_tone(d, ('frock', k), rock, shade, P.ink, (x - 200 * s, y + 60 * s), (x + 200 * s, y - 40 * s),
                   (x + 200 * s, y + 110 * s))
        d.ink(rock[8:16], ('frockrim', k), w=4.0, color=lit, taper=(0.4, 0.4))
        d.outline(rock, ('frock', k), w=3.0, breaks=2)


# ---------------------------------------------------------------- the warship
def ship(d, kind='frigate', light='night', key='ship', ports_lit=(2, 5, 9), sails_set=False):
    """Steam frigate (or sloop) side view, bow to the right, waterline at y=0."""
    c = C.colors(light)
    big = kind == 'frigate'
    L = 1380 if big else 900
    H = 175 if big else 130
    xs = -L / 2
    xb = L / 2
    hull_col = P.cobalt_dd if light != 'day' else P.ink
    band_col = c.hull_band
    rim = c.rim
    sheer = lambda x: -H - 40 * ((x - (-L * 0.05)) / (L / 2)) ** 2        # deck line rises at both ends
    xx = np.linspace(xs + 30, xb - 20, 24)
    deck = [(x, sheer(x)) for x in xx]
    stern = [(xs + 30, sheer(xs + 30)), (xs - 10, sheer(xs + 30) + 30), (xs - 4, -40), (xs + 40, 6)]
    bow = [(xb - 20, sheer(xb - 20)), (xb + 70, sheer(xb - 20) - 18), (xb + 40, -60), (xb - 10, 8)]
    hull = np.vstack([stern[::-1][:-1], deck, bow, [(xb - 30, 10), (xs + 40, 10)]])
    # --- masts and spars first (behind the hull's near rail)
    masts = [(L * 0.27, 1.0), (-L * 0.02, 1.08), (-L * 0.29, 0.8)] if big else [(L * 0.18, 0.95), (-L * 0.2, 1.0)]
    mast_h = 1150 if big else 820
    for i, (mx, k) in enumerate(masts):
        top = sheer(mx) - mast_h * k
        d.fill(np.array([(mx - 9, sheer(mx)), (mx - 5, top), (mx + 5, top), (mx + 9, sheer(mx))]), c.mast,
               (key, 'mast', i), smooth=False)
        d.ink([(mx - 8, sheer(mx)), (mx - 5, top)], (key, 'mastink', i), w=1.8, taper=(0.05, 0.4))
        # shrouds: fan of lines from the rail to the mast tops
        for j in range(5):
            bx = mx - 120 + j * 22
            C.rope(d, (key, 'shroud', i, j), (bx, sheer(mx) + 4), (mx, top + mast_h * k * 0.32), sag=0.0, w=1.1,
                   alpha=0.75)
        # yards with furled (or set) sails
        for j, (u, span) in enumerate(((0.36, 1.0), (0.6, 0.78), (0.8, 0.55))):
            yy = sheer(mx) - mast_h * k * u
            ys = 230 * span * (1 if big else 0.8)
            d.ink([(mx - ys, yy + 6), (mx + ys, yy)], (key, 'yard', i, j), w=2.6, taper=(0.2, 0.2))
            if sails_set:
                sail = np.array([(mx - ys, yy + 6), (mx + ys, yy), (mx + ys * 1.05, yy + mast_h * k * 0.2),
                                 (mx - ys * 1.05, yy + mast_h * k * 0.21)])
                d.fill(sail, c.sail, (key, 'sail', i, j), jitter=0.8)
                tex.hard_shadow(d, (key, 'sailsh', i, j), sail, (mx + ys * 0.2, yy - 10), (mx + ys * 0.5, yy + 400),
                                (mx + ys, yy + 100), c.sail_sh)
                d.outline(sail, (key, 'sail', i, j), w=1.8, breaks=2)
            else:
                furl = np.array([(mx - ys * 0.95, yy + 6), (mx + ys * 0.95, yy + 1), (mx + ys * 0.9, yy + 17),
                                 (mx, yy + 22), (mx - ys * 0.9, yy + 19)])
                scol = P.lilac_d if light == 'night' else c.sail
                d.fill(furl, scol, (key, 'furl', i, j), jitter=0.5)
                d.fill(np.array([(mx - ys, yy + 12), (mx + ys, yy + 9), (mx + ys * 0.9, yy + 18), (mx, yy + 24),
                                 (mx - ys * 0.9, yy + 21)]), c.sail_sh, (key, 'furlsh', i, j), smooth=False)
                d.ink(furl[[4, 3, 2]], (key, 'furlink', i, j), w=1.4, taper=(0.3, 0.3))
                for g in range(5):
                    gx = mx - ys * 0.8 + g * ys * 0.4
                    d.fine([(gx, yy + 6), (gx + 6, yy + 20)], (key, 'gask', i, j, g), w=1.1)
        # mast top light
        if i == 0:
            C.lantern(d, (key, 'mastlamp'), mx + 2, top + 40, 13 if big else 10, c)
    # stays: bowsprit to fore top, mast tops chained aft
    sprit0 = (xb + 30, sheer(xb - 20) - 12)
    sprit1 = (xb + 360 if big else xb + 240, sheer(xb - 20) - 200)
    d.fill(np.array([sprit0, (sprit0[0], sprit0[1] - 14), sprit1, (sprit1[0], sprit1[1] + 6)]), c.mast,
           (key, 'sprit'), smooth=False)
    d.ink([sprit0, sprit1], (key, 'spritink'), w=2.4, taper=(0.1, 0.5))
    tops = [(mx, sheer(mx) - mast_h * k) for mx, k in masts]
    C.rope(d, (key, 'forestay'), sprit1, tops[0], sag=0.02, w=1.2)
    C.rope(d, (key, 'jibstay'), sprit1, (tops[0][0], tops[0][1] + mast_h * 0.3), sag=0.03, w=1.1)
    for i in range(len(tops) - 1):
        C.rope(d, (key, 'stay', i), tops[i], (tops[i + 1][0], tops[i + 1][1] + mast_h * 0.55), sag=0.02, w=1.1)
    C.rope(d, (key, 'backstay'), tops[-1], (xs + 20, sheer(xs + 30)), sag=0.02, w=1.1)
    # funnel (steam frigate)
    if big:
        fx = L * 0.12
        fun = np.array([(fx - 32, sheer(fx) + 4), (fx - 28, sheer(fx) - 280), (fx + 28, sheer(fx) - 280),
                        (fx + 32, sheer(fx) + 4)])
        d.fill(fun, hull_col, (key, 'funnel'), smooth=False)
        d.fill(np.array([(fx - 30, sheer(fx) - 230), (fx + 30, sheer(fx) - 230), (fx + 30, sheer(fx) - 200),
                         (fx - 30, sheer(fx) - 200)]), band_col, (key, 'funband'), smooth=False)
        d.ink(fun[1:3], (key, 'funlip'), w=2.4)
        d.ink(np.vstack([fun[:2], fun[2:]]), (key, 'funink'), w=1.8, smooth=False)
    # --- hull
    d.fill(hull, hull_col, (key, 'hull'), smooth=False, step=4 * C.wu(d))
    # gunport band following the sheer, chequered with ports
    bt = [(x, sheer(x) + 52) for x in xx]
    bb = [(x, sheer(x) + 92) for x in xx[::-1]]
    band = np.vstack([bt, bb])
    d.fill(band, band_col, (key, 'band'), smooth=False, step=4 * C.wu(d))
    nports = 15 if big else 9
    for p in range(nports):
        px = xs + 120 + p * (L - 260) / (nports - 1)
        py = sheer(px) + 56
        port = np.array([(px - 17, py), (px + 17, py), (px + 17, py + 32), (px - 17, py + 32)])
        lit_port = p in ports_lit and light != 'day'
        d.fill(port, P.salmon_light if lit_port else P.ink, (key, 'port', p), smooth=False)
        if lit_port:
            d.fill(K.ellipse_pts(px, py + 16, 46, 36, 0, 16), P.salmon_light, (key, 'portglow', p), alpha=0.16)
    # rim light along the deck line (salmon / pink against cobalt), wales and the waterline
    d.ink(np.array(deck), (key, 'rim'), w=3.4, color=rim, taper=(0.1, 0.1))
    d.ink(np.array(deck) + np.array([0, 4]), (key, 'rail'), w=2.0, taper=(0.1, 0.1))
    d.ink(np.array([(x, sheer(x) + 128) for x in xx]), (key, 'wale'), w=1.6, color=rim, alpha=0.55, taper=(0.1, 0.1))
    d.outline(hull, (key, 'hullink'), w=2.8, breaks=2, smooth=False)
    # stern windows glowing, stern lantern
    for w_ in range(3):
        wx = xs + 18 + w_ * 4
        wy = sheer(xs + 30) + 30 + w_ * 34
        d.fill(np.array([(wx - 10, wy), (wx + 14, wy), (wx + 14, wy + 22), (wx - 10, wy + 22)]),
               P.salmon_light if light != 'day' else P.ochre_l, (key, 'sternwin', w_), smooth=False)
    C.lantern(d, (key, 'sternlamp'), xs + 10, sheer(xs + 30) - 70, 18 if big else 14, c,
              hang=(xs + 20, sheer(xs + 30) - 110))
    # figurehead knob at the bow
    d.fill(K.ellipse_pts(xb + 58, sheer(xb - 20) - 4, 16, 22, 0.3, 12), P.ochre, (key, 'fig'))
    d.glint(xb + 54, sheer(xb - 20) - 12, 9, (key, 'figglint'))
    # waterline foam
    d.ink([(xs + 40, 8), (xb - 20, 8)], (key, 'foam'), w=3.0, color=P.lilac if light == 'night' else P.pink_light,
          alpha=0.8, taper=(0.3, 0.6))


def ship_reflection(d, kind='frigate', light='night', key='shiprefl'):
    """A broken reflection strip under the hull (draw after placing the ship, same transform)."""
    L = 1380 if kind == 'frigate' else 900
    r = d.r(key)
    col = P.salmon_light if light != 'day' else P.cobalt_d
    for k in range(14):
        x = r.uniform(-L / 2, L / 2)
        y = r.uniform(20, 120)
        w = r.uniform(20, 70)
        d.ink([(x - w, y), (x + w, y)], (key, k), w=2.4, color=col, alpha=0.55, taper=(0.5, 0.5), smooth=False)


LAYERS = [
    dict(name='sky', depth=0.05, box=(-1700, -2400, 1700, 700), draw=sky),
    dict(name='far', depth=0.3, box=(-1900, -700, 1900, 2400), draw=far),
    dict(name='mid', depth=1.0, box=(-1900, -260, 1900, 1800), draw=mid),
    dict(name='shore', depth=1.0, box=(-1900, 700, 1900, 1800), draw=shore),
    dict(name='fore', depth=1.4, box=(-1600, 950, 1600, 1700), draw=fore, front=True),
]
