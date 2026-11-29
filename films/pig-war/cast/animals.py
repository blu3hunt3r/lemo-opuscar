"""Animals for THE PIG WAR: sheep (Hudson's Bay Company flock), crows (the fence), gulls (the beach).

ANIMALS[name] = dict(draw=fn(d), box, pivot, height). Standing animals: origin = feet centre.
Flying birds: origin = body centre. Everything faces right; drawn at character design scale,
with the same pen and fewer marks than the leads.
"""
import numpy as np
from kit import ink as K
from kit import tex, face as F
from kit.palette import P
from kit.ink import INK, FINE
from props.props import tube, solid


# ------------------------------------------------------------------ sheep
def _scallop(cx, cy, rx, ry, bumps=16, depth=0.12, rot=0.0, n=240):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    k = 1 + depth * (np.abs(np.sin(a * bumps / 2)) - 0.6)
    x, y = rx * np.cos(a) * k, ry * np.sin(a) * k
    c, s = np.cos(rot), np.sin(rot)
    return np.c_[cx + c * x - s * y, cy + s * x + c * y]


def _sheep(d, key, grazing=False):
    face = P.pig
    # far legs
    for k, x in enumerate((-150, 170)):
        leg = np.array([(x - 15, -150), (x + 13, -150), (x + 10, -8), (x - 12, -8)])
        d.fill(leg, P.ink, (key, 'leg_far', k), smooth=False, jitter=0.3)
    # wool body
    body = _scallop(0, -260, 280, 150, bumps=18, depth=0.14)
    d.fill(body, P.cream, (key, 'wool'), smooth=False, jitter=0.4)
    tex.hard_shadow(d, (key, 'wool_sh'), body, (-320, -170), (320, -250), (0, -60), P.lilac_d)
    r = d.r(key, 'curls')
    for i, (x, y) in enumerate(tex.scatter(r, K.ellipse_pts(0, -260, 250, 128, 0, 20), 36)):
        a0 = r.uniform(0, 2 * np.pi)
        arc = K.arc_pts(x, y, 9, 7, a0, a0 + 3.6, 7)
        d.ink(arc, (key, 'curl', i), w=1.3, color=FINE, alpha=0.55, taper=(0.4, 0.4))
    d.outline(body, (key, 'wool'), w=3.4, smooth=False, breaks=3)
    # near legs
    for k, x in enumerate((-110, 210)):
        leg = np.array([(x - 15, -150), (x + 13, -150), (x + 10, -8), (x - 12, -8)])
        d.fill(leg, face, (key, 'leg', k), smooth=False, jitter=0.3)
        d.ink(leg[1:3], (key, 'legink', k), w=2.4, taper=(0.4, 0.2), smooth=False)
        d.fill(np.array([(x - 13, -12), (x + 12, -12), (x + 14, 2), (x - 14, 2)]), INK, (key, 'hoof', k),
               smooth=False)
    # head
    if grazing:
        hx, hy, rot = 300, -110, 1.0
    else:
        hx, hy, rot = 290, -330, 0.35
    headp = K.ellipse_pts(hx + 40 * np.cos(rot), hy + 40 * np.sin(rot), 78, 44, rot, 18)
    d.fill(headp, face, (key, 'head'), jitter=0.4)
    d.outline(headp, (key, 'head'), w=3.2, breaks=2)
    # ears sticking out sideways
    for k, sgn in enumerate((-1, 1)):
        ear = np.array([(hx - 10, hy - 4), (hx - 56, hy - 18 + sgn * 26), (hx - 40, hy + 4 + sgn * 22)])
        ear = K.rot(ear, rot, (hx, hy))
        d.fill(ear, face if k else P.ink, (key, 'ear', k), jitter=0.3)
    # topknot of wool
    tk = _scallop(hx - 4, hy - 34, 44, 26, bumps=8, depth=0.2, rot=rot)
    d.fill(tk, P.cream, (key, 'topknot'), smooth=False)
    d.outline(tk, (key, 'topknot'), w=2.4, smooth=False, breaks=2)
    # eye: small lilac white, hooded
    ec = K.rot(np.array([(hx + 34, hy - 10)]), rot, (hx, hy))[0]
    d.fill(K.ellipse_pts(ec[0], ec[1], 11, 7, rot, 12), P.lilac, (key, 'eye'), jitter=0.15)
    d.dot(ec[0] + 2, ec[1] + 1, 3.6, INK, (key, 'pupil'))
    d.ink(K.rot(np.array([(hx + 22, hy - 16), (hx + 34, hy - 20), (hx + 46, hy - 14)]), rot, (hx, hy)),
          (key, 'lid'), w=2.6, color=INK, taper=(0.3, 0.3))
    nose = K.rot(np.array([(hx + 104, hy + 4), (hx + 108, hy + 14)]), rot, (hx, hy))
    d.ink(nose, (key, 'nose'), w=2.0, color=P.lilac_d, taper=(0.3, 0.3))


def sheep_a(d):
    _sheep(d, 'sheep_a', grazing=False)


def sheep_b(d):
    _sheep(d, 'sheep_b', grazing=True)


# ------------------------------------------------------------------ birds
def _wing(S, ang, L, C, fingers=5):
    """Broad wing: leading edge from the shoulder S to the tip, fingered primaries fanning back,
    scalloped secondaries along the trailing edge back to the body."""
    S = np.array(S, float)
    dv = np.array([np.cos(ang), np.sin(ang)])
    nv = np.array([-dv[1], dv[0]])
    if nv[0] > 0:
        nv = -nv                      # trailing edge toward the tail (-x)
    pts = [S - nv * C * 0.1, S + dv * L * 0.38 - nv * C * 0.16, S + dv * L * 0.72 - nv * C * 0.08, S + dv * L]
    for i in range(1, fingers + 1):
        t = i / fingers
        a = -0.5 * t                      # fan back
        rot = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        fd = rot @ dv if nv[0] < 0 else rot.T @ dv
        base = S + dv * L * (0.86 - 0.14 * t) + nv * C * 0.62 * t
        pts.append(base + nv * C * 0.05)
        pts.append(base + fd * L * (0.16 - 0.04 * t) + nv * C * 0.06)
    last = pts[-1]
    endp = S + nv * C * 0.8
    for i in range(1, 5):
        t = i / 5
        p = last * (1 - t) + endp * t
        pts.append(p + nv * C * 0.14)
        pts.append(p + nv * C * 0.02)
    pts.append(endp)
    return np.array(pts)


def _crow(d, key, up):
    body = np.array([(-118, 4), (-60, -14), (20, -24), (70, -26), (100, -14), (96, 8), (60, 20), (0, 22),
                     (-70, 16)])
    tail = np.array([(-100, -4), (-170, -22), (-182, 6), (-170, 26), (-100, 14)])
    wf = _wing((-26, -16), -1.55 if up > 0 else 1.45, 250, 96)
    d.fill(wf, P.cobalt_dd, (key, 'wing_far'), jitter=0.4)
    d.outline(wf, (key, 'wing_far'), w=2.6, breaks=2)
    d.fill(tail, INK, (key, 'tail'), jitter=0.4)
    for i in range(3):
        d.ink([(-110, 4), (-176, -14 + i * 18)], (key, 'tailf', i), w=1.3, color=P.cobalt_d, alpha=0.9)
    d.fill(body, INK, (key, 'body'), jitter=0.4)
    d.ink([(-60, -10), (10, -20), (60, -22)], (key, 'sheen'), w=3.4, color=P.cobalt_d, taper=(0.4, 0.4))
    head = K.ellipse_pts(84, -14, 32, 26, 0, 16)
    d.fill(head, INK, (key, 'head'), jitter=0.3)
    beak = np.array([(104, -22), (150, -10), (106, 0)])
    d.fill(beak, P.cobalt_dd, (key, 'beak'), smooth=False)
    d.ink([(106, -10), (146, -10)], (key, 'beakline'), w=1.4, color=P.peri, smooth=False)
    d.dot(92, -20, 5.5, P.lilac, (key, 'eyew'))
    d.dot(93, -20, 2.6, INK, (key, 'eye'))
    ang = -1.85 if up > 0 else 1.95
    wn = _wing((0, -10), ang, 290, 110)
    d.fill(wn, INK, (key, 'wing'), jitter=0.4)
    dv = np.array([np.cos(ang), np.sin(ang)])
    for i in range(4):
        p0 = np.array([0.0, -10.0]) + dv * (40 + i * 40)
        d.ink([p0, p0 + dv * 60 + np.array([-50, 0])], (key, 'wsheen', i), w=1.5, color=P.cobalt_d, alpha=0.9)
    d.outline(wn, (key, 'wing'), w=2.6, breaks=2)


def crow_a(d):
    _crow(d, 'crow', 0.75)


def crow_b(d):
    _crow(d, 'crow', -0.45)


def crow_perch(d):
    key = 'crow_perch'
    body = np.array([(-30, -150), (30, -190), (78, -196), (92, -170), (70, -110), (20, -64), (-40, -50),
                     (-62, -80)])
    tail = np.array([(-40, -70), (-108, -10), (-90, 6), (-28, -50)])
    d.fill(tail, INK, (key, 'tail'))
    d.fill(body, INK, (key, 'body'))
    d.ink([(-20, -150), (30, -176), (66, -180)], (key, 'sheen'), w=3.0, color=P.cobalt_d, taper=(0.4, 0.4))
    wing = np.array([(-20, -140), (40, -150), (60, -110), (10, -64), (-50, -60), (-80, -40)])
    d.fill(wing, INK, (key, 'wing'))
    for i in range(3):
        d.ink([(0 + i * 14, -132), (-50 + i * 16, -62)], (key, 'wf', i), w=1.3, color=P.cobalt_d)
    head = K.ellipse_pts(86, -196, 30, 26, 0, 16)
    d.fill(head, INK, (key, 'head'))
    beak = np.array([(108, -204), (152, -190), (108, -184)])
    d.fill(beak, P.cobalt_dd, (key, 'beak'), smooth=False)
    d.dot(94, -202, 5.5, P.lilac, (key, 'eyew'))
    d.dot(95, -202, 2.6, INK, (key, 'eye'))
    d.outline(np.vstack([body, tail[1:3]]), (key, 'ol'), w=2.4, breaks=2)
    for k, x in enumerate((0, 26)):
        d.ink([(x, -56), (x + 2, -8)], (key, 'leg', k), w=2.4, color=P.cobalt_dd, smooth=False)
        d.ink([(x - 12, -4), (x + 16, -4)], (key, 'toe', k), w=2.2, color=P.cobalt_dd, smooth=False)


def _gull(d, key, up):
    body = np.array([(-110, 2), (-50, -18), (20, -24), (70, -22), (96, -10), (90, 10), (50, 20), (-10, 20),
                     (-80, 12)])
    tail = np.array([(-100, -4), (-150, -14), (-150, 14), (-100, 12)])
    wf = _wing((-26, -16), -1.55 if up > 0 else 1.45, 280, 84)
    d.fill(wf, P.lilac_d, (key, 'wing_far'), jitter=0.4)
    d.outline(wf, (key, 'wing_far'), w=2.4, breaks=2)
    d.fill(tail, P.cream, (key, 'tail'))
    d.fill(body, P.cream, (key, 'body'))
    tex.hard_shadow(d, (key, 'body_sh'), body, (-120, 4), (100, -4), (0, 40), P.lilac)
    head = K.ellipse_pts(80, -12, 28, 23, 0, 16)
    d.fill(head, P.cream, (key, 'head'))
    beak = np.array([(100, -18), (140, -8), (102, -2)])
    d.fill(beak, P.ochre, (key, 'beak'), smooth=False)
    d.dot(126, -9, 3.2, P.red, (key, 'spot'))
    d.dot(88, -18, 3.0, INK, (key, 'eye'))
    d.outline(np.vstack([body, tail[1:3]]), (key, 'ol'), w=2.4, breaks=2)
    d.outline(head, (key, 'headol'), w=2.2, breaks=2)
    ang = -1.85 if up > 0 else 1.95
    wn = _wing((0, -10), ang, 320, 96)
    d.fill(wn, P.lilac, (key, 'wing'), jitter=0.4)
    # black wing tips
    dv = np.array([np.cos(ang), np.sin(ang)])
    tip = np.array([0.0, -10.0]) + dv * 300
    d.begin_clip(wn, (key, 'tipclip'), jitter=0)
    d.fill(K.ellipse_pts(tip[0], tip[1], 90, 90, 0, 18), INK, (key, 'tip'))
    d.end()
    d.outline(wn, (key, 'wing'), w=2.4, breaks=2)


def gull_a(d):
    _gull(d, 'gull', 0.7)


def gull_b(d):
    _gull(d, 'gull', -0.4)


ANIMALS = {
    'sheep_a': dict(draw=sheep_a, box=(-330, -470, 420, 20), pivot=(0, 0), height=430),
    'sheep_b': dict(draw=sheep_b, box=(-330, -440, 440, 20), pivot=(0, 0), height=420),
    'crow_a': dict(draw=crow_a, box=(-260, -340, 230, 80), pivot=(0, 0), height=260),
    'crow_b': dict(draw=crow_b, box=(-260, -80, 230, 320), pivot=(0, 0), height=200),
    'crow_perch': dict(draw=crow_perch, box=(-120, -240, 170, 10), pivot=(0, 0), height=230),
    'gull_a': dict(draw=gull_a, box=(-260, -370, 250, 70), pivot=(0, 0), height=260),
    'gull_b': dict(draw=gull_b, box=(-260, -80, 250, 350), pivot=(0, 0), height=200),
}
EXTRAS = ANIMALS
