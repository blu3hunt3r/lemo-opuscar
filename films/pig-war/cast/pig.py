"""THE BOAR: an ordinary Hudson's Bay Company Berkshire.

Black, with white socks, a white snout tip and a white tail tip. Barrel body on
short legs, big expressive head, floppy-ish ears, small hooded eyes with lilac
whites, a salmon-pink snout disc, tusk stubs, a potato always in its mouth.
Faces right. Body origin = feet centre (0, 0); y grows down.

Assembly (renderer):
  body(d, frame, ghost)                at the root
  tail(d, ghost)                       at TAIL[frame]          (drawn after the body)
  head(d, e, potato, ghost)            HEAD_PIVOT placed on NECK[frame], rotated by HEAD_ROT[frame] (+ any extra;
                                       positive = clockwise = nose down)
  halo(d)                              above the head for the ghost (HALO_OFFSET from NECK)
"""
import numpy as np
from kit import ink as K
from kit import tex, face as F
from kit.palette import P
from kit.ink import INK, FINE
from props.props import potato as draw_potato, tube

NAME = 'pig'
FRAMES = ('stand', 'trot_a', 'trot_b', 'root')
BODY_BOX = (-430, -600, 420, 30)
HEAD_BOX = (-125, -440, 490, 185)
HEAD_PIVOT = (0, 0)
NECK = {'stand': (262, -262), 'trot_a': (262, -272), 'trot_b': (262, -272), 'root': (300, -226)}
HEAD_ROT = {'stand': 0.0, 'trot_a': -0.04, 'trot_b': 0.05, 'root': 0.62}
TAIL_BOX = (-120, -60, 30, 70)
TAIL = {'stand': (-336, -272), 'trot_a': (-336, -282), 'trot_b': (-336, -282), 'root': (-330, -300)}
HALO_BOX = (-110, -40, 110, 40)
HALO_OFFSET = (110, -400)       # from NECK, in body space, for a level head
BODY_LEN = 690                 # rump to chest; ~930 with the head


def _pal(ghost):
    if ghost:
        return dict(body=P.lilac, sheen=P.cream, shade=P.lilac_d, ink=P.violet_l, sock=P.cream, sock_d=P.lilac,
                    hoof=P.lilac_d, snout=P.pink_light, snout_d=P.skin_l, ear_in=P.pink_light, white=P.cream,
                    bristle=P.lilac_d, brow=P.violet_l, blaze=P.cream)
    return dict(body=P.pig, sheen=P.pig_l, shade=P.ink, ink=INK, sock=P.cream, sock_d=P.cream_d, hoof=INK,
                snout=P.pig_snout, snout_d=P.skin_d, ear_in=P.skin_d, white=P.lilac, bristle=P.pig_l, brow=P.pig_l,
                blaze=P.cream)


# ======================================================================== body
def _barrel(frame):
    B = np.array([(-345, -238), (-300, -318), (-190, -390), (-20, -404), (150, -390), (262, -346),
                  (330, -272), (334, -196), (290, -150), (180, -120), (0, -104), (-180, -116),
                  (-292, -160)])
    if frame == 'root':
        B = K.rot(B, 0.09, (-200, -230))
        B[:, 1] += 6
    elif frame in ('trot_a', 'trot_b'):
        B[:, 1] -= 10
    return B


def _legs(frame):
    """(name, top, swing, length, near). swing > 0 = forward."""
    base = {'fh': (-262, -150), 'nh': (-196, -142), 'ff': (184, -150), 'nf': (240, -142)}
    L = {'fh': 150, 'nh': 142, 'ff': 150, 'nf': 142}
    sw = dict(fh=0.0, nh=0.0, ff=0.0, nf=0.0)
    lift = dict(fh=0.0, nh=0.0, ff=0.0, nf=0.0)
    if frame == 'trot_a':
        sw = dict(fh=0.3, nh=-0.34, ff=-0.28, nf=0.4)
        lift = dict(fh=0.0, nh=0.22, ff=0.0, nf=0.25)
    elif frame == 'trot_b':
        sw = dict(fh=-0.32, nh=0.3, ff=0.36, nf=-0.3)
        lift = dict(fh=0.22, nh=0.0, ff=0.25, nf=0.0)
    elif frame == 'root':
        sw = dict(fh=-0.08, nh=-0.04, ff=0.22, nf=0.3)
        base['ff'] = (188, -126)
        base['nf'] = (246, -118)
        L['ff'], L['nf'] = 128, 122
    out = []
    for nm in ('fh', 'ff', 'nh', 'nf'):
        top = base[nm]
        if frame in ('trot_a', 'trot_b'):
            top = (top[0], top[1] - 10)
        ln = L[nm] + (10 if frame in ('trot_a', 'trot_b') else 0)
        out.append((nm, top, sw[nm], ln * (1 - 0.25 * lift[nm]), nm[0] == 'n', lift[nm]))
    return out


def _leg(d, key, top, swing, length, near, c, lift=0.0):
    tx, ty = top
    Lg = length
    # thick ham at the top, slim cannon bone, a knee kink, the hoof
    knee = 0.12 + 0.6 * lift
    outline = np.array([(-40, -30), (40, -30), (36, Lg * 0.32), (22, Lg * 0.58), (24, Lg - 24),
                        (-24, Lg - 24), (-22, Lg * 0.58), (-34, Lg * 0.3)])
    outline[3:6, 0] += knee * 22
    outline[:, 0] += tx
    outline[:, 1] += ty
    pts = K.rot(outline, -swing, top)
    body_col = c['body'] if near else (c['shade'] if c['body'] == P.pig else P.lilac_d)
    d.fill(pts, body_col, (key, 'leg'))
    # white sock: lower part, with a ragged (furry) top edge
    sock = np.array([(-28, Lg * 0.55), (-12, Lg * 0.5), (4, Lg * 0.56), (18, Lg * 0.5), (30, Lg * 0.56),
                     (30, Lg - 20), (-30, Lg - 20)])
    sock[:, 0] += tx + np.r_[np.zeros(5), [knee * 22, knee * 22]]
    sock[:, 1] += ty
    sock = K.rot(sock, -swing, top)
    d.begin_clip(pts, (key, 'legclip'), jitter=0.0, smooth=False)
    d.fill(sock, c['sock'] if near else c['sock_d'], (key, 'sock'), jitter=0.8)
    if near:
        tex.hard_shadow(d, (key, 'sock_sh'), sock, K.rot([(tx - 30, ty + Lg * 0.9)], -swing, top)[0],
                        K.rot([(tx + 10, ty + Lg * 0.45)], -swing, top)[0],
                        K.rot([(tx - 40, ty + Lg * 0.5)], -swing, top)[0], P.lilac)
    d.end()
    # hoof, split
    hoof = np.array([(-27, Lg - 26), (27, Lg - 26), (31, Lg), (-31, Lg)])
    hoof[:, 0] += tx + knee * 22
    hoof[:, 1] += ty
    hoof = K.rot(hoof, -swing, top)
    d.fill(hoof, c['hoof'], (key, 'hoof'), smooth=False, jitter=0.3)
    mid = (hoof[0] + hoof[1]) / 2 * 0.5 + (hoof[2] + hoof[3]) / 2 * 0.5
    d.ink([(hoof[0] + hoof[1]) / 2 + (4, 0), (hoof[2] + hoof[3]) / 2 + (4, 0)], (key, 'cleft'), w=1.6,
          color=c['bristle'] if c['body'] == P.pig else c['ink'], taper=(0.2, 0.2), smooth=False)
    # ink: the two sides only; the top melts into the body
    d.ink(pts[1:5], (key, 'ink_f'), w=3.4, color=c['ink'], taper=(0.6, 0.3))
    d.ink(pts[5:8], (key, 'ink_b'), w=3.2, color=c['ink'], taper=(0.3, 0.6))
    d.ink([hoof[3], hoof[2]], (key, 'ink_hoof'), w=2.6, color=c['ink'], taper=(0.2, 0.2), smooth=False)


def body(d, frame='stand', ghost=False):
    c = _pal(ghost)
    if ghost:
        d.begin_group(opacity=0.8)
    legs = _legs(frame)
    for nm, top, sw, ln, near, lift in legs:
        if not near:
            _leg(d, ('leg', nm), top, sw, ln, near, c, lift)
    B = _barrel(frame)
    d.fill(B, c['body'], 'barrel', jitter=0.6)
    d.begin_clip(B, 'barrel_clip', jitter=0.0)
    # cobalt sheen band along the back, hard-edged
    ang = 0.09 if frame == 'root' else 0.0
    top_arc = K.arc_pts(-12, -250, 360, 170, np.pi * 1.06, np.pi * 1.94, 22)
    inner = K.arc_pts(-12, -226, 320, 110, np.pi * 1.94, np.pi * 1.06, 22)
    band = np.vstack([top_arc, inner])
    if frame == 'root':
        band = K.rot(band, 0.09, (-200, -230))
    elif frame in ('trot_a', 'trot_b'):
        band[:, 1] -= 10
    d.fill(band, c['sheen'], 'sheen', jitter=0.4)
    # belly shadow, a hard diagonal
    yb = -150 if frame != 'root' else -140
    tex.hard_shadow(d, 'belly', B, (-360, yb - 30), (360, yb + 10), (0, 40), c['shade'] if not ghost else P.lilac_d)
    # bristles: rows of short dashes with a cobalt sheen
    tex.dash_rows(d, 'bristles', B, spacing=15, dash=9, ang=-0.18 + ang, w=1.5, color=c['bristle'],
                  alpha=0.75, clip=False)
    tex.dash_rows(d, 'bristles_hi', band, spacing=13, dash=7, ang=-0.12 + ang, w=1.2,
                  color=P.peri if not ghost else P.lilac_d, alpha=0.6, clip=False)
    d.end()
    # folds: behind the front leg, at the flank, at the haunch
    fold_col = c['bristle'] if not ghost else c['ink']
    for k, pts in enumerate(([(196, -330), (178, -262), (190, -176)], [(-240, -340), (-268, -260), (-246, -180)],
                             [(60, -150), (110, -138), (150, -146)])):
        pts = np.array(pts, float)
        if frame == 'root':
            pts = K.rot(pts, 0.09, (-200, -230))
        elif frame in ('trot_a', 'trot_b'):
            pts[:, 1] -= 10
        d.ink(pts, ('fold', k), w=2.2, color=fold_col, taper=(0.5, 0.6))
    d.outline(B, 'barrel', w=4.2, color=c['ink'], breaks=2)
    for nm, top, sw, ln, near, lift in legs:
        if near:
            _leg(d, ('leg', nm), top, sw, ln, near, c, lift)
    if ghost:
        _wings(d, frame, c)
        d.end()


def _wings(d, frame, c):
    dy = -10 if frame in ('trot_a', 'trot_b') else 0
    for k, (x, y, s) in enumerate(((-70, -396, 0.85), (-10, -404, 1.0))):
        y += dy
        w = np.array([(x, y), (x - 40 * s, y - 70 * s), (x - 100 * s, y - 120 * s), (x - 120 * s, y - 92 * s),
                      (x - 112 * s, y - 60 * s), (x - 132 * s, y - 40 * s), (x - 104 * s, y - 18 * s),
                      (x - 110 * s, y + 4 * s), (x - 60 * s, y + 6 * s)])
        d.fill(w, P.cream if k else P.lilac, ('wing', k), jitter=0.4)
        d.outline(w, ('wing', k), w=2.6, color=c['ink'], breaks=2)
        for j in range(3):
            d.fine([(x - (40 + 20 * j) * s, y - (20 + 22 * j) * s), (x - (92 + 8 * j) * s, y - (30 + 26 * j) * s)],
                   ('wingf', k, j), w=1.3, color=P.lilac_d, alpha=0.9)


# ======================================================================== tail
def tail(d, ghost=False):
    c = _pal(ghost)
    if ghost:
        d.begin_group(opacity=0.8)
    pts = [(6, 0), (-16, -14), (-42, -12), (-58, 6), (-48, 28), (-28, 26), (-24, 8), (-40, -4), (-64, -2),
           (-82, 14)]
    C = K.catmull_rom(np.array(pts, float))
    poly = tube(C, 15, 9, smooth=False)
    d.fill(poly, c['body'], 'tail', smooth=False, jitter=0.25)
    tip = tube(C[int(len(C) * 0.78):], 11, 9, smooth=False)
    d.fill(tip, c['sock'], 'tail_tip', smooth=False, jitter=0.2)
    d.outline(poly, 'tail', w=2.6, color=c['ink'], smooth=False, breaks=1)
    end = C[-1]
    tuft = np.array([end + (-4, -10), end + (-22, -8), end + (-28, 6), end + (-16, 16), end + (2, 10)])
    tex.barbed(d, 'tail_tuft', tuft, c['sock'], spike=6, every=5, ink_w=1.6, ink_color=c['ink'], jitter=0.4)
    if ghost:
        d.end()


# ======================================================================== head
H_UP = np.array([(-48, 34), (-62, -40), (-34, -112), (28, -158), (110, -170), (182, -148), (234, -114),
                 (284, -88), (318, -76), (336, -54), (340, -16), (332, 10), (306, 22), (262, 26), (214, 32),
                 (170, 42), (132, 64), (70, 92), (8, 98), (-36, 80)])
JAW = np.array([(146, 40), (210, 36), (262, 31), (292, 30), (296, 46), (276, 62), (230, 70), (176, 68),
                (140, 56)])
HINGE = np.array([124.0, 42.0])


HEAD_SCALE = 1.22


def head(d, e, potato=True, ghost=False):
    """Drawn 1.22x larger than its coordinates (caricature head); ink widths are compensated."""
    pen0 = d.pen
    d.begin_group(transform=f'scale({HEAD_SCALE})')
    d.pen = pen0 / HEAD_SCALE
    try:
        _head(d, e, potato, ghost)
    finally:
        d.pen = pen0
        d.end()


def _head(d, e, potato=True, ghost=False):
    c = _pal(ghost)
    if ghost:
        d.begin_group(opacity=0.8)
    op = float(e.get('open', 0.0))
    if e.get('mouth') == 'grin':
        op = max(op, 0.45)
    ang = 0.42 * op
    J = K.rot(JAW, ang, HINGE)
    # -------- far ear (behind)
    ear_f = np.array([(-6, -138), (6, -214), (40, -268), (104, -292), (92, -238), (72, -184), (48, -150)])
    d.fill(ear_f, c['body'] if not ghost else P.lilac_d, 'ear_far', jitter=0.4)
    d.fill(np.array([(16, -160), (26, -214), (52, -250), (86, -268), (74, -226), (58, -190), (40, -162)]),
           P.pig_l if not ghost else P.lilac, 'ear_far_in', jitter=0.3)
    d.outline(ear_f, 'ear_far', w=3.2, color=c['ink'], breaks=2)
    # -------- mouth interior (only when open)
    if op > 0.03:
        upper_lip = np.array([(140, 44), (214, 32), (262, 26), (306, 22)])
        lower_lip = J[:4][::-1]
        inside = np.vstack([upper_lip, lower_lip])
        d.fill(inside, P.mouth_in, 'mouth_in', jitter=0.3)
        d.begin_clip(inside, 'mouth_clip', jitter=0.0)
        tg = K.rot(np.array([(240, 46)]), ang * 0.8, HINGE)[0]
        d.fill(K.ellipse_pts(tg[0], tg[1], 46, 14 + 18 * op, ang * 0.6, 16), P.tongue, 'tongue', jitter=0.3)
        d.fine([(tg[0] - 26, tg[1] - 2), (tg[0] + 20, tg[1] - 6)], 'tongue_line', w=1.3)
        # little upper teeth
        for k, x in enumerate((236, 256, 276, 294)):
            y = np.interp(x, [214, 262, 306], [32, 26, 22])
            d.fill(np.array([(x - 7, y - 3), (x + 7, y - 3), (x + 1, y + 11)]), P.tooth, ('ut', k), smooth=False,
                   jitter=0.15)
        d.end()
    # -------- lower jaw
    d.fill(J, c['body'], 'jaw', jitter=0.4)
    d.fill(np.vstack([J[5:8], K.rot(np.array([(180, 60), (262, 56)]), ang, HINGE)[::-1]]),
           c['shade'] if not ghost else P.lilac_d, 'jaw_sh', jitter=0.2)
    d.ink(J[3:], 'jaw_ink', w=3.4, color=c['ink'], taper=(0.3, 0.6))
    # -------- head mass
    d.fill(H_UP, c['body'], 'head', jitter=0.5)
    d.begin_clip(H_UP, 'head_clip', jitter=0.0)
    # white blaze at the snout end (hard slanted edge)
    d.fill(np.array([(262, -140), (420, -140), (420, 60), (282, 60), (252, -20)]), c['blaze'], 'blaze',
           smooth=False, jitter=0.5)
    # cheek sheen crescent and brow sheen
    d.fill(np.array([(20, 10), (70, -18), (128, -16), (162, 8), (128, 2), (74, 2), (34, 24)]), c['sheen'],
           'cheek_sheen', jitter=0.4)
    d.fill(np.array([(-40, -40), (-20, -96), (20, -132), (0, -80), (-22, -30)]), c['sheen'], 'back_sheen', jitter=0.4)
    d.fill(np.array([(40, -150), (140, -160), (210, -136), (150, -128), (60, -128)]), c['sheen'], 'crown_sheen',
           jitter=0.4)
    tex.dash_rows(d, 'head_bristles', np.array([(-50, -110), (230, -110), (230, 80), (-50, 80)]), spacing=13,
                  dash=8, ang=-0.3, w=1.5, color=P.peri if not ghost else P.lilac_d, alpha=0.45, clip=False)
    # under-snout shadow on the white blaze (a hard-edged strip, not a half-plane)
    d.fill(np.array([(258, 2), (346, -8), (350, 40), (258, 40)]), P.lilac if not ghost else P.lilac_d, 'snout_sh',
           smooth=False, jitter=0.3)
    d.end()
    # snout rings
    for k, x in enumerate((292, 308)):
        d.fine([(x, -76 + k * 4), (x - 6, -30), (x + 2, 14)], ('ring', k), w=1.5)
    # smile crease at the mouth corner
    sm = float(e.get('smile', 0.0))
    crease_col = c['brow']
    d.ink([(150, 46), (132, 34 - 26 * sm), (118, 22 - 36 * sm)], 'crease', w=2.6, color=crease_col,
          taper=(0.2, 0.8))
    d.outline(H_UP, 'head', w=4.2, color=c['ink'], breaks=2, skip=(0.55, 0.69))
    d.ink(H_UP[12:17], 'upper_lip', w=3.2, color=c['ink'], taper=(0.4, 0.4))
    # -------- snout disc
    disc = K.ellipse_pts(340, -24, 18, 44, 0.06, 22)
    d.fill(disc, c['snout'], 'disc', jitter=0.3)
    tex.hard_shadow(d, 'disc_sh', disc, (320, -10), (362, -40), (360, 20), c['snout_d'])
    d.outline(disc, 'disc', w=3.2, color=c['ink'], breaks=2)
    flare = float(e.get('nostril', 0.0))
    for k, y in enumerate((-42, -8)):
        d.fill(K.ellipse_pts(343, y, 5 + 2 * flare, 9 + 2 * flare, 0.1, 10), P.mouth_in, ('nostril', k), jitter=0.1)
    # -------- tusk stubs on the lower jaw (move with it)
    for k, (x, y) in enumerate(((268, 30), (284, 28))):
        tb = K.rot(np.array([(x - 6, y + 2), (x + 6, y + 2), (x + 3, y - 14)]), ang, HINGE)
        d.fill(tb, P.tooth, ('tusk', k), smooth=False, jitter=0.15)
        d.ink(np.vstack([tb, tb[:1]]), ('tusk_ink', k), w=1.4, color=c['ink'], smooth=False, taper=(0.1, 0.1))
    # -------- eyes, crowded toward the snout
    wink = float(e.get('smirk', 0.0)) > 0.5
    e_near = dict(e)
    if wink:
        e_near['blink'] = True
    for k in range(2):
        yb = -62 + k * 12
        d.ink([(166 - k * 4, yb), (192, yb + 8), (218 - k * 6, yb - 2)], ('bag', k), w=1.8 - 0.3 * k,
              color=P.peri if not ghost else P.lilac_d, alpha=0.8, taper=(0.4, 0.4))
    d.ink([(150, -118), (186, -132), (222, -122)], 'hood', w=1.8, color=P.peri if not ghost else P.lilac_d,
          alpha=0.8, taper=(0.4, 0.4))
    F.eye(d, 'eye_near', (192, -86), 31, 20, e_near, tilt=0.08, skin=c['body'], skin_d=c['body'], lash_w=4.6,
          bags=0, outer_sign=-1, crow=0, lash_ticks=2, white=c['white'])
    e_far = dict(e)
    if wink:
        e_far['lid'] = 0.45
    F.eye(d, 'eye_far', (250, -94), 13, 16, e_far, tilt=0.1, skin=c['body'], skin_d=c['body'], lash_w=3.4,
          bags=0, far=True, outer_sign=1, crow=0, lash_ticks=1, white=c['white'])
    bcol = P.peri if not ghost else P.violet_l
    F.brow(d, 'brow_near', inner=(220, -128), outer=(156, -134), thick=13, e=e, color=bcol, spike=3.5)
    F.brow(d, 'brow_far', inner=(240, -132), outer=(266, -126), thick=8, e=e, color=bcol, spike=2.5,
           mid_lift=0.12)
    # forehead wrinkles between the eyes (in sheen)
    for k in range(2):
        d.ink([(206 + k * 10, -158 + k * 8), (222 + k * 8, -152 + k * 8), (234 + k * 6, -140 + k * 8)],
              ('brow_wr', k), w=1.6, color=P.peri if not ghost else P.lilac_d, alpha=0.7, taper=(0.4, 0.4))
    # jowl fold
    d.ink([(40, 60), (90, 82), (140, 70)], 'jowl', w=2.0, color=P.peri if not ghost else P.lilac_d, alpha=0.7,
          taper=(0.4, 0.5))
    # -------- near ear (in front), can flick
    ear_n = np.array([(52, -150), (66, -226), (104, -276), (196, -300), (180, -240), (154, -196), (128, -160)])
    flick = float(e.get('ear_flick', 0.0))
    ear_n = K.rot(ear_n, -flick, (90, -155))
    d.fill(ear_n, c['body'], 'ear_near', jitter=0.4)
    inner = np.array([(76, -168), (86, -224), (114, -258), (172, -278), (162, -236), (136, -198), (112, -166)])
    inner = K.rot(inner, -flick, (90, -155))
    d.fill(inner, c['ear_in'], 'ear_near_in', jitter=0.3)
    tex.hard_shadow(d, 'ear_in_sh', inner, K.rot([(70, -170)], -flick, (90, -155))[0],
                    K.rot([(150, -270)], -flick, (90, -155))[0], K.rot([(70, -260)], -flick, (90, -155))[0],
                    P.skin_d if ghost else P.red_d)
    for k in range(2):
        v = K.rot(np.array([(100 + k * 18, -180), (118 + k * 14, -226)]), -flick, (90, -155))
        d.fine(v, ('ear_vein', k), w=1.2)
    d.outline(ear_n, 'ear_near', w=3.6, color=c['ink'], breaks=2)
    # -------- the potato
    if potato:
        if op > 0.8:          # shock: it drops out
            pc = K.rot(np.array([(318, 74)]), ang * 0.3, HINGE)[0] + (10, 30)
            draw_potato(d, 'mouth_potato', pc[0], pc[1], 32, 23, 0.7)
            for k in range(2):
                d.fine([(pc[0] - 30 + k * 18, pc[1] - 44), (pc[0] - 34 + k * 18, pc[1] - 66)], ('drop', k), w=1.6,
                       color=c['ink'], alpha=0.8)
        else:
            pc = K.rot(np.array([(304, 34)]), ang * 0.55, HINGE)[0]
            draw_potato(d, 'mouth_potato', pc[0], pc[1], 32, 23, -0.35 + ang * 0.4)
    if ghost:
        d.end()


# ======================================================================== halo
def halo(d):
    ring = K.poly_d(K.ellipse_pts(0, 0, 80, 20, 0, 40)) + K.poly_d(K.ellipse_pts(0, 0, 62, 12, 0, 40)[::-1])
    d.fill_d(ring, P.ochre_l, rule='evenodd')
    for rx, ry, w in ((80, 20, 2.4), (62, 12, 1.6)):
        C = K.ellipse_pts(0, 0, rx, ry, 0, 40)
        d.ink(np.vstack([C, C[:1]]), ('halo', rx), w=w, color=P.ochre_d, taper=(0.02, 0.02))
    d.glint(46, -10, 16, 'halo_glint', color=P.cream)


# ======================================================================== previews
def _compose(frame='stand', expr='neutral', ghost=False, potato=True, extra_rot=0.0, **over):
    e = F.expr(expr, **over)

    def fn(d):
        body(d, frame, ghost)
        tx, ty = TAIL[frame]
        d.begin_group(transform=f'translate({tx},{ty})')
        tail(d, ghost)
        d.end()
        nx, ny = NECK[frame]
        rot = HEAD_ROT[frame] + extra_rot
        px, py = HEAD_PIVOT
        d.begin_group(transform=f'translate({nx},{ny}) rotate({np.degrees(rot):.3f}) translate({-px},{-py})')
        head(d, e, potato, ghost)
        d.end()
        if ghost:
            hx, hy = HALO_OFFSET
            d.begin_group(transform=f'translate({nx + hx},{ny + hy})')
            halo(d)
            d.end()
    return dict(draw=fn, box=(-460, -720, 860, 60), pivot=(0, 0), height=600)


EXTRAS = {
    'stand': _compose('stand'),
    'trot_a': _compose('trot_a', 'joy'),
    'trot_b': _compose('trot_b', 'joy'),
    'root': _compose('root', 'neutral', open=0.3),
    'blink': _compose('stand', 'blink'),
    'smug': _compose('stand', 'smug'),
    'shock': _compose('stand', 'shock', extra_rot=-0.15),
    'chew': _compose('stand', 'neutral', open=0.4, ear_flick=0.35),
    'anger': _compose('stand', 'anger'),
    'ghost': _compose('stand', 'smug', ghost=True),
}
