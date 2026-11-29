"""DECK: on the weather deck of a British frigate at night.

Looking across the deck: the far bulwark with five gunports (guns run up to them),
the sea, the island and a sister ship beyond, the moon above, a mast with shrouds
and a furled yard, hanging lanterns throwing salmon pools on the planks. Red-coated
marines stand in a row at SPOTS marine_1..8 (they are drawn by the shot code).

Animate the ports with port(d, k, open_amt) (0 closed .. 1 open) drawn over the
mid layer in mid-layer coordinates.

Layers: sky, far (sea, coast, a distant frigate), rigging (depth 0.85),
mid (bulwark, guns, deck), fore (front=True: rope coil + bucket at the corners).
"""
import numpy as np
from kit import ink as K
from kit import tex
from kit.palette import P
from kit.ink import INK, FINE
from . import _common as C

NAME = 'deck'
LIGHTS = ('night',)
REF = (0.0, 0.0)
CHAR_SCALE = 0.7
RAIL_TOP = -300
DECK_Y = 40
PORTS_X = [-760 + 380 * k for k in range(5)]
PORT_Y = -150            # centre of each port
PORT_W, PORT_H = 150, 130

SPOTS = {f'marine_{k + 1}': (-770 + 220 * k, 900) for k in range(8)}
SPOTS.update({f'gun_{k + 1}': (PORTS_X[k], PORT_Y) for k in range(5)})
SPOTS.update({'lantern_1': (-430, -620), 'lantern_2': (520, -560), 'mast': (300, DECK_Y)})


def sky(d, light):
    C.sky_bands(d, 'sky', (-1700, -2400, 1700, 400), [(-2400, P.cobalt_dd), (-1000, P.cobalt_d), (-560, P.cobalt)])
    C.stars(d, 'stars', (-1700, -2400, 1700, -600), 110)
    C.moon(d, 'moon', -300, -900, 86, halo=True)


def far(d, light):
    hz = -420
    d.fill(C.rect(-1900, hz, 1900, 600), P.cobalt_d, 'sea', smooth=False, step=12 * C.wu(d))
    tex.wave_ticks(d, 'waves', C.rect(-1900, hz + 20, 1900, 0), 60, length=26 * C.wu(d), w=1.3, color=P.lilac,
                   alpha=0.45)
    r = d.r('coast')
    xs = np.linspace(-1900, 1900, 30)
    prof = [(x, hz - 40 - 40 * np.sin(x / 300) - 18 * np.sin(x / 90) + r.uniform(-4, 4)) for x in xs]
    d.fill(np.vstack([prof, [(1900, hz + 4), (-1900, hz + 4)]]), P.cobalt_dd, 'coast', smooth=False,
           step=8 * C.wu(d))
    # moon glitter
    for k in range(30):
        y = hz + 10 + r.uniform(0, 1) ** 1.5 * 380
        x = -300 + r.uniform(-1, 1) * (30 + (y - hz) * 0.25)
        L = 8 + (y - hz) * 0.05
        d.ink([(x - L, y), (x + L, y)], ('glit', k), w=1.8, color=P.lilac, alpha=0.85, taper=(0.5, 0.5), smooth=False)
    # a sister ship on the horizon, ports glowing
    from .sea import ship
    d.begin_group(transform=f'translate(620,{hz + 18}) scale(0.16)')
    ship(d, 'frigate', 'night', key='sister', ports_lit=(1, 3, 4, 7, 8, 11))
    d.end()


def rigging(d, light):
    c = C.colors('night')
    mx = 300
    # the mainmast, thick, rising out of frame, rimmed by the moon on its left edge
    mast = np.array([(mx - 34, DECK_Y + 30), (mx - 26, -2400), (mx + 26, -2400), (mx + 34, DECK_Y + 30)])
    d.fill(mast, P.cobalt_d, 'mast', smooth=False)
    d.ink([(mx - 32, DECK_Y), (mx - 25, -2400)], 'mastrim', w=3.0, color=P.pink_light, taper=(0.02, 0.02))
    d.outline(mast, 'mast', w=2.6, breaks=2, smooth=False)
    for k, y in enumerate((-260, -900, -1500)):
        d.fill(C.rect(mx - 40, y, mx + 40, y + 26), P.ink, ('hoop', k), smooth=False)
    # a yard with a furled sail across the top
    yy = -1180
    d.ink([(mx - 900, yy + 10), (mx + 900, yy - 6)], 'yard', w=9, color=P.cobalt_dd, taper=(0.15, 0.15))
    furl = np.array([(mx - 860, yy + 14), (mx + 860, yy), (mx + 800, yy + 40), (mx, yy + 56), (mx - 800, yy + 52)])
    d.fill(furl, P.lilac_d, 'furl', smooth=False)
    d.fill(np.array([(mx - 860, yy + 32), (mx + 860, yy + 20), (mx + 800, yy + 40), (mx, yy + 56), (mx - 800, yy + 52)]),
           P.violet, 'furlsh', smooth=False)
    d.outline(furl, 'furl', w=2.4, breaks=2, smooth=False)
    for g in range(9):
        gx = mx - 760 + g * 190
        d.fine([(gx, yy + 10), (gx + 14, yy + 50)], ('gasket', g), w=1.2)
    # shrouds with ratlines down to the far bulwark (left of the mast)
    feet = [(mx - 520 + 70 * k, RAIL_TOP - 20) for k in range(6)]
    top = (mx - 10, -1120)
    for k, f in enumerate(feet):
        C.rope(d, ('shroud', k), f, top, sag=0.0, w=1.6, alpha=0.9)
    for j in range(14):
        t = 0.08 + j * 0.06
        a = np.array(feet[0]) * (1 - t) + np.array(top) * t
        b = np.array(feet[-1]) * (1 - t) + np.array(top) * t
        d.ink([a, b], ('ratline', j), w=1.1, alpha=0.8, taper=(0.05, 0.05), smooth=False)
    # stays off to the right
    C.rope(d, 'stay1', (mx + 10, -1500), (1700, RAIL_TOP - 20), sag=0.03, w=1.4)
    C.rope(d, 'stay2', (mx + 10, -900), (1500, RAIL_TOP - 30), sag=0.03, w=1.2)
    # hanging lanterns
    C.lantern(d, 'lamp1', SPOTS['lantern_1'][0], SPOTS['lantern_1'][1], 26, c, hang=(SPOTS['lantern_1'][0], -900))
    C.lantern(d, 'lamp2', SPOTS['lantern_2'][0], SPOTS['lantern_2'][1], 26, c, hang=(SPOTS['lantern_2'][0], -1150))


def mid(d, light):
    r = d.r('deck')
    # ---- far bulwark (inner face): planks, rail rimmed pink, ports
    bul = C.rect(-1900, RAIL_TOP, 1900, DECK_Y)
    d.fill(bul, P.cobalt, 'bulwark', smooth=False, step=10 * C.wu(d))
    for k in range(5):
        y = RAIL_TOP + 70 + k * 64
        d.ink([(-1900, y), (1900, y + r.uniform(-3, 3))], ('bseam', k), w=1.8, color=P.cobalt_dd, taper=(0.02, 0.02))
    # stanchions (timberheads) between ports, lit on one face
    for k in range(11):
        x = -1900 + 190 + k * 380 / 1.0 - 190
        st = C.rect(x - 20, RAIL_TOP, x + 20, DECK_Y)
        C.two_tone(d, ('stan', k), st, P.cobalt, P.cobalt_dd, (x, RAIL_TOP), (x + 4, DECK_Y), (x + 30, 0))
        d.outline(st, ('stan', k), w=2.0, breaks=2, smooth=False)
    rail = C.rect(-1900, RAIL_TOP - 40, 1900, RAIL_TOP + 6)
    d.fill(rail, P.cobalt_d, 'rail', smooth=False)
    d.ink([(-1900, RAIL_TOP - 40), (1900, RAIL_TOP - 38)], 'railrim', w=3.6, color=P.pink_light, taper=(0.02, 0.02))
    d.ink([(-1900, RAIL_TOP + 6), (1900, RAIL_TOP + 6)], 'railink', w=2.4, taper=(0.02, 0.02))
    # moonlight from the upper left: a hard diagonal lighter wash on the left of the bulwark
    tex.hard_shadow(d, 'moonwash', bul, (-1900, DECK_Y), (-200, RAIL_TOP), (-1900, RAIL_TOP), P.peri, alpha=0.35)
    for k in range(5):
        port(d, k, 1.0)          # open by default: the shot code draws closed lids over them, then opens
        _gun(d, k)
    # ---- deck planks in perspective (seams get wider apart toward us)
    deck = C.rect(-1900, DECK_Y, 1900, 1800)
    d.fill(deck, P.cobalt_d, 'deckfill', smooth=False, step=12 * C.wu(d))
    y = DECK_Y
    gap = 22
    j = 0
    while y < 1800:
        d.ink([(-1900, y), (1900, y + r.uniform(-2, 2))], ('seam', j), w=1.6 + j * 0.08, color=P.cobalt_dd,
              taper=(0.02, 0.02))
        x = -1900 + r.uniform(0, 400)
        while x < 1900:
            d.ink([(x, y + 2), (x, y + gap - 2)], ('butt', j, int(x)), w=1.2, color=P.cobalt_dd, taper=(0.1, 0.1),
                  smooth=False)
            d.dot(x + 10, y + gap * 0.5, 2.0 + gap * 0.03, P.cobalt_dd, ('nail', j, int(x)))
            x += r.uniform(500, 900)
        y += gap
        gap *= 1.16
        j += 1
    # lantern light pools on the deck (salmon, flat, hard-edged ellipses) and moon diagonals
    for k, (x, y, rx, ry) in enumerate([(-430, 520, 420, 120), (520, 440, 360, 100)]):
        pool = K.ellipse_pts(x, y, rx, ry, 0, 30)
        d.fill(pool, P.salmon_light, ('pool', k), alpha=0.28)
        d.fill(K.ellipse_pts(x, y, rx * 0.6, ry * 0.6, 0, 26), P.salmon_light, ('pool2', k), alpha=0.22)
    C.shadow_band(d, 'moonbar', deck, (-1900, 260), (300, 1700), 260, P.peri, alpha=0.25)
    # hatch grating and a coil of rope on the deck
    _grating(d, 960, 300)
    _coil(d, -1050, 380, 1.0)
    # the mast's foot (the mast itself is on the rigging layer)
    d.fill(K.ellipse_pts(SPOTS['mast'][0], DECK_Y + 30, 70, 22, 0, 20), P.cobalt_dd, 'mastfoot')


def port(d, k, open_amt=0.0, key=None):
    """Port k from inside: closed = a planked lid; opening = the lid swings up and the
    moonlit sea shows through. open_amt 0..1."""
    x = PORTS_X[k]
    key = key or ('port', k)
    x0, y0, x1, y1 = x - PORT_W / 2, PORT_Y - PORT_H / 2, x + PORT_W / 2, PORT_Y + PORT_H / 2
    hole = C.rect(x0, y0, x1, y1)
    d.fill(hole, P.cobalt_dd, (key, 'sea'), smooth=False)
    # the view through: sea band + horizon + moon glints
    d.fill(C.rect(x0, y0 + PORT_H * 0.35, x1, y1), P.cobalt_d, (key, 'seaband'), smooth=False)
    d.ink([(x0 + 20, y0 + PORT_H * 0.55), (x0 + 60, y0 + PORT_H * 0.55)], (key, 'g1'), w=2.0, color=P.lilac,
          taper=(0.5, 0.5), smooth=False)
    d.ink([(x0 + 70, y0 + PORT_H * 0.75), (x0 + 120, y0 + PORT_H * 0.75)], (key, 'g2'), w=2.0, color=P.lilac,
          taper=(0.5, 0.5), smooth=False)
    # the lid: hinged on top, it foreshortens as it opens (inner face toward us)
    h = PORT_H * (1 - 0.92 * open_amt)
    lid = C.rect(x0 - 4, y0 - 4, x1 + 4, y0 - 4 + h + 8)
    if h > 6:
        d.fill(lid, P.cobalt if open_amt < 0.5 else P.peri, (key, 'lid'), smooth=False)
        for q in range(3):
            xx = x0 + (q + 1) * PORT_W / 4
            d.ink([(xx, y0), (xx, y0 + h)], (key, 'lidseam', q), w=1.4, color=P.cobalt_dd, taper=(0.05, 0.05),
                  smooth=False)
        d.ink([(x0 - 4, y0 - 4 + h + 8), (x1 + 4, y0 - 4 + h + 8)], (key, 'lidedge'), w=2.4, color=P.pink_light,
              taper=(0.05, 0.05))
    d.outline(C.rect(x0 - 8, y0 - 8, x1 + 8, y1 + 8), (key, 'frame'), w=2.6, breaks=2, smooth=False)


def _gun(d, k):
    """The gun run out to port k, seen three-quarter from behind: a tapered barrel on
    a diagonal into the port, stepped red carriage cheek, trucks, breeching ropes."""
    x = PORTS_X[k]
    Mz = np.array([x + 6.0, PORT_Y + 10.0])            # muzzle disappears into the port
    B = np.array([x - 170.0, PORT_Y + 150.0])           # breech, toward us and lower
    ax = (Mz - B) / np.hypot(*(Mz - B))
    nv = np.array([-ax[1], ax[0]])
    # carriage cheek under the barrel (side profile, stepped at the back)
    c0 = B + nv * 40 - ax * 30
    cheek = np.array([c0, c0 + ax * 60 - nv * 0, c0 + ax * 60 + nv * 30, c0 + ax * 130 + nv * 30,
                      c0 + ax * 150 + nv * 80, (B[0] + 150, DECK_Y + 50), (B[0] - 10, DECK_Y + 50)])
    d.fill(cheek, P.red, ('cheek', k), smooth=False)
    tex.hard_shadow(d, ('cheeksh', k), cheek, (B[0] - 20, DECK_Y + 20), (B[0] + 170, DECK_Y + 5), (B[0], DECK_Y + 60),
                    P.red_d)
    d.outline(cheek, ('cheek', k), w=2.2, breaks=2, smooth=False)
    for q, wx in enumerate((B[0] + 10, B[0] + 130)):
        wheel = K.ellipse_pts(wx, DECK_Y + 52, 24, 26, 0, 16)
        d.fill(wheel, P.cobalt_dd, ('wheel', k, q))
        d.ink(np.vstack([wheel]), ('wheelink', k, q), w=2.0, closed=True)
        d.dot(wx, DECK_Y + 52, 5, P.pink_light, ('hub', k, q))
    # barrel
    rb, rm = 44.0, 28.0
    barrel = np.array([B + nv * rb, Mz + nv * rm, Mz - nv * rm, B - nv * rb])
    d.fill(barrel, P.ink, ('barrel', k), smooth=False)
    d.ink([B - nv * (rb - 6), Mz - nv * (rm - 4)], ('barrelrim', k), w=3.0, color=P.salmon_light, taper=(0.3, 0.5))
    for q, u in enumerate((0.3, 0.6)):
        p0 = B + (Mz - B) * u
        rr = rb * (1 - u) + rm * u
        d.ink([p0 + nv * (rr + 3), p0 - nv * (rr + 3)], ('ring', k, q), w=2.6, color=P.cobalt_d, taper=(0.1, 0.1),
              smooth=False)
    face = K.ellipse_pts(B[0], B[1], rb * 0.42, rb, np.arctan2(nv[1], nv[0]), 22)
    d.fill(face, P.cobalt_dd, ('breech', k))
    d.ink(np.vstack([face]), ('breechink', k), w=2.0, closed=True)
    knob = B - ax * 34
    d.ink([B - ax * 6, knob], ('neck', k), w=10, color=P.ink, taper=(0.0, 0.0))
    d.fill(K.ellipse_pts(knob[0], knob[1], 14, 14, 0, 12), P.ink, ('cascabel', k))
    d.dot(knob[0] + 4, knob[1] - 5, 3.5, P.pink_light, ('casglint', k))
    # breeching rope from the cascabel to ring bolts either side of the port
    C.rope(d, ('breeching', k), knob, (x - 110, PORT_Y + 60), sag=0.12, w=2.0)
    C.rope(d, ('breeching2', k), knob, (x + 110, PORT_Y + 60), sag=0.15, w=2.0)


def _grating(d, x, y):
    g = np.array([(x - 260, y - 60), (x + 260, y - 60), (x + 300, y + 60), (x - 300, y + 60)])
    d.fill(g, P.cobalt_dd, 'grate', smooth=False)
    for k in range(9):
        u = k / 8
        d.ink([(x - 260 + 520 * u, y - 60), (x - 300 + 600 * u, y + 60)], ('gv', k), w=2.0, color=P.cobalt,
              taper=(0.05, 0.05), smooth=False)
    for k in range(4):
        v = (k + 0.5) / 4
        d.ink([(x - 260 - 40 * v, y - 60 + 120 * v), (x + 260 + 40 * v, y - 60 + 120 * v)], ('gh', k), w=2.0,
              color=P.cobalt, taper=(0.05, 0.05), smooth=False)
    d.outline(g, 'grate', w=2.6, breaks=2, smooth=False)


def _coil(d, x, y, s):
    for k in range(5):
        rx, ry = (120 - k * 20) * s, (40 - k * 6) * s
        ring = K.ellipse_pts(x, y - k * 6 * s, rx, ry, 0, 26)
        d.fill(ring, P.ochre_d if k % 2 == 0 else P.ochre, ('coil', k))
        d.ink(np.vstack([ring]), ('coilink', k), w=1.8, closed=True)
    d.fill(K.ellipse_pts(x, y - 30 * s, 26 * s, 10 * s, 0, 12), P.ink, 'coilhole')


def fore(d, light):
    # a bucket and a coil at the bottom corners, big and dark (framing)
    _coil(d, -900, 1300, 2.2)
    bx, by = 950, 1180
    body = np.array([(bx - 160, by), (bx + 160, by), (bx + 130, by + 300), (bx - 130, by + 300)])
    d.fill(body, P.red_d, 'bucket', smooth=False)
    tex.hard_shadow(d, 'bucketsh', body, (bx, by - 20), (bx + 40, by + 320), (bx + 200, by), P.ink, alpha=0.5)
    d.outline(body, 'bucket', w=3.4, breaks=2, smooth=False)
    rim = K.ellipse_pts(bx, by, 160, 36, 0, 24)
    d.fill(rim, P.cobalt_dd, 'bucketwater')
    d.ink(np.vstack([rim]), 'bucketrim', w=3.0, closed=True)


LAYERS = [
    dict(name='sky', depth=0.05, box=(-1700, -2400, 1700, 400), draw=sky),
    dict(name='far', depth=0.3, box=(-1900, -900, 1900, 600), draw=far),
    dict(name='rigging', depth=0.85, box=(-1700, -2400, 1900, 200), draw=rigging),
    dict(name='mid', depth=1.0, box=(-1900, -360, 1900, 1800), draw=mid),
    dict(name='fore', depth=1.35, box=(-1600, 1000, 1600, 1700), draw=fore, front=True),
]
