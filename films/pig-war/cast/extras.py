"""Human extras: single drawings, same pen with fewer marks.

Each entry: EXTRAS[name] = dict(draw=fn(d), box=(x0, y0, x1, y1), pivot=(0, 0), height=units)
Origin = feet centre, facing right, character design scale (Cutlar ~1150 tall with hat).
Two-frame actions are name_a / name_b.

Built from a small generic caricature-head maker (gen_head) and a posable uniform
figure (figure); every line still goes through the kit's ink.
"""
import numpy as np
from kit import ink as K
from kit import tex, face as F
from kit.hands import hand as draw_hand
from kit.palette import P
from kit.ink import INK, FINE

# ====================================================================== geometry helpers


def _pt(p, s, ox=0.0, oy=0.0):
    return np.array([(ox + x * s, oy + y * s) for x, y in p])


def capsule(pts, widths):
    """Tapered limb outline through joint points with a width at each joint."""
    pts = np.asarray(pts, float)
    widths = np.asarray(widths, float)
    n = len(pts)
    left, right = [], []
    for i in range(n):
        if i == 0:
            t = pts[1] - pts[0]
        elif i == n - 1:
            t = pts[-1] - pts[-2]
        else:
            t = (pts[i + 1] - pts[i - 1])
        t = t / max(np.hypot(*t), 1e-9)
        nv = np.array([-t[1], t[0]])
        left.append(pts[i] + nv * widths[i] / 2)
        right.append(pts[i] - nv * widths[i] / 2)
    # round caps
    t0 = pts[1] - pts[0]
    t0 /= max(np.hypot(*t0), 1e-9)
    t1 = pts[-1] - pts[-2]
    t1 /= max(np.hypot(*t1), 1e-9)
    cap_end = [pts[-1] + (np.array([-t1[1], t1[0]]) * np.cos(a) + t1 * np.sin(a)) * widths[-1] / 2
               for a in np.linspace(0, np.pi, 6)[1:-1]]
    cap_start = [pts[0] + (np.array([t0[1], -t0[0]]) * np.cos(a) - t0 * np.sin(a)) * widths[0] / 2
                 for a in np.linspace(0, np.pi, 6)[1:-1]]
    return np.array(left + cap_end[::-1] + right[::-1] + cap_start[::-1])


def chain(start, angles, lengths):
    """Joint positions from a start point: angle 0 = straight down, + swings toward +x."""
    pts = [np.array(start, float)]
    a = 0.0
    for ang, L in zip(angles, lengths):
        a += ang
        pts.append(pts[-1] + np.array([np.sin(a), np.cos(a)]) * L)
    return np.array(pts), a


def _deg(rad):
    return np.degrees(rad)


def ik(S, W, LU, LL, bend=1.0):
    """Two-bone IK -> (shoulder, elbow) angles in the 0=down, +forward convention."""
    S = np.asarray(S, float)
    W = np.asarray(W, float)
    v = W - S
    dist = min(np.hypot(*v), LU + LL - 1e-3)
    base = np.arctan2(v[0], v[1])          # angle from straight down toward +x
    c = (LU * LU + dist * dist - LL * LL) / (2 * LU * dist)
    a = np.arccos(np.clip(c, -1, 1))
    sh = base - bend * a
    c2 = (LU * LU + LL * LL - dist * dist) / (2 * LU * LL)
    el = bend * (np.pi - np.arccos(np.clip(c2, -1, 1)))
    return sh, el


# ====================================================================== generic caricature head
NOSES = {
    'hook': [(0.24, -0.67), (0.32, -0.6), (0.42, -0.52), (0.5, -0.45), (0.47, -0.41), (0.4, -0.41), (0.35, -0.4),
             (0.29, -0.43), (0.26, -0.5), (0.25, -0.6)],
    'button': [(0.25, -0.64), (0.3, -0.56), (0.36, -0.5), (0.375, -0.45), (0.335, -0.42), (0.28, -0.43),
               (0.26, -0.5)],
    'long': [(0.24, -0.67), (0.31, -0.58), (0.38, -0.49), (0.44, -0.43), (0.41, -0.405), (0.33, -0.41),
             (0.28, -0.45), (0.26, -0.55)],
    'bulb': [(0.24, -0.66), (0.3, -0.58), (0.34, -0.54), (0.42, -0.53), (0.47, -0.46), (0.44, -0.4),
             (0.35, -0.39), (0.29, -0.42), (0.26, -0.5)],
    'pointy': [(0.24, -0.67), (0.33, -0.57), (0.47, -0.5), (0.37, -0.45), (0.29, -0.43), (0.26, -0.52)],
    'snub': [(0.25, -0.64), (0.31, -0.55), (0.35, -0.48), (0.4, -0.47), (0.37, -0.42), (0.29, -0.42),
             (0.26, -0.5)],
}
NOSTRIL = {'hook': (0.37, -0.425), 'button': (0.31, -0.44), 'long': (0.35, -0.42), 'bulb': (0.37, -0.42),
           'pointy': (0.32, -0.45), 'snub': (0.33, -0.44)}
JAWS = {
    'round': [(0.30, -0.33), (0.28, -0.24), (0.2, -0.17), (0.05, -0.15), (-0.12, -0.2), (-0.24, -0.28)],
    'jut': [(0.33, -0.33), (0.38, -0.24), (0.35, -0.13), (0.15, -0.1), (-0.08, -0.15), (-0.24, -0.26)],
    'weak': [(0.29, -0.34), (0.25, -0.28), (0.15, -0.25), (0.0, -0.23), (-0.14, -0.26), (-0.26, -0.31)],
    'square': [(0.31, -0.33), (0.31, -0.2), (0.22, -0.14), (0.0, -0.13), (-0.2, -0.17), (-0.28, -0.27)],
    'long': [(0.30, -0.33), (0.3, -0.2), (0.22, -0.08), (0.05, -0.06), (-0.12, -0.14), (-0.25, -0.27)],
}
UPPER_BACK = [(-0.31, -0.36), (-0.37, -0.52), (-0.38, -0.74), (-0.28, -0.93), (-0.08, -1.0)]
CROWN_FRONT = [(0.12, -0.98), (0.24, -0.88), (0.29, -0.73), (0.3, -0.63), (0.31, -0.5), (0.31, -0.42)]


def gen_head(d, key, s, p, e, ox=0.0, oy=0.0):
    """Caricature head, origin at neck base (ox, oy), head height s, facing right.
    p: nose, jaw, hair ('moustache'|'chops'|'kaiser'|'beard'|'goatee'|'none'|...),
       hair_color, brow_color, back_hair, hat, age (0..1), stubble, ear."""
    nose_t = p.get('nose', 'long')
    jaw_t = p.get('jaw', 'round')
    age = p.get('age', 0.3)
    jaw = F.jaw_for(e, hinge=(ox - 0.15 * s, oy - 0.5 * s), mouth_y=oy - 0.36 * s, chin_y=oy - 0.15 * s, max_deg=14)
    S_ = lambda pts: _pt(pts, s, ox, oy)
    hair_c = p.get('hair_color', INK)
    brow_c = p.get('brow_color', hair_c)
    # neck
    if p.get('draw_neck', True):
        nw = p.get('neck', 1.0)
        neck = S_([(-0.14 * nw, 0.03), (-0.16 * nw, -0.24), (0.12 * nw, -0.22), (0.1 * nw, 0.03)])
        d.fill(neck, P.skin_d, (key, 'neck'))
    # back hair under the hat
    if p.get('back_hair', True):
        bh = S_([(-0.32, -0.86), (-0.42, -0.76), (-0.4, -0.6), (-0.32, -0.54), (-0.26, -0.66), (-0.22, -0.86)])
        tex.barbed(d, (key, 'back_hair'), bh, hair_c, spike=7, every=7, ink_w=0, jitter=0.6)
    # head
    upper = S_(CROWN_FRONT)
    lower = jaw(S_(JAWS[jaw_t]))
    back = S_(UPPER_BACK)
    head_pts = np.vstack([upper, lower, back])
    d.fill(head_pts, P.skin, (key, 'head'))
    d.begin_clip(head_pts, (key, 'hclip'), jitter=0.0)
    tex.hard_shadow(d, (key, 'back_sh'), head_pts, (ox - 0.12 * s, oy - 1.1 * s), (ox - 0.02 * s, oy),
                    (ox - 2 * s, oy - 0.5 * s), P.skin_d)
    d.fill(jaw(S_([(-0.3, -0.24), (0.1, -0.18), (0.4, -0.2), (0.4, 0.05), (-0.3, 0.05)])), P.skin_d,
           (key, 'under_jaw'), alpha=0.9)
    if p.get('hat', 'none') != 'none':
        tex.hard_shadow(d, (key, 'hat_sh'), head_pts, (ox - 0.6 * s, oy - 0.8 * s), (ox + 0.6 * s, oy - 0.86 * s),
                        (ox, oy - 2 * s), P.skin_d)
    d.fill(S_([(0.16, -0.56), (0.24, -0.57), (0.25, -0.52), (0.18, -0.51)]), P.skin_l, (key, 'cheek_hl'))
    d.end()
    if p.get('stubble'):
        tex.stubble(d, (key, 'stub'), jaw(S_([(-0.2, -0.42), (0.28, -0.36), (0.32, -0.22), (0.05, -0.17),
                                               (-0.22, -0.27)]), 0.8), 40, alpha=0.5)
    # ear
    ear = S_([(-0.17, -0.66), (-0.27, -0.69), (-0.32, -0.6), (-0.3, -0.5), (-0.22, -0.47), (-0.17, -0.52)])
    d.fill(ear, P.skin, (key, 'ear'))
    d.fill(S_([(-0.2, -0.63), (-0.27, -0.62), (-0.27, -0.54), (-0.22, -0.53)]), P.skin_d, (key, 'ear_in'))
    d.outline(ear, (key, 'ear'), w=2.8, breaks=2)
    # outline
    d.ink(np.vstack([upper[:4]]), (key, 'ink_brow'), w=3.2, taper=(0.4, 0.3))
    d.ink(np.vstack([upper[4:], lower]), (key, 'ink_front'), w=3.6, taper=(0.3, 0.3))
    d.ink(np.vstack([back[:]]), (key, 'ink_back'), w=3.8, taper=(0.3, 0.4))
    # wrinkles (fewer marks for extras; more with age)
    if age > 0.35:
        for k in range(1 + int(age > 0.6)):
            yy = -0.82 + k * 0.05
            d.fine(S_([(0.04, yy + 0.01), (0.15, yy - 0.005), (0.24, yy + 0.01)]), (key, 'forehead', k), w=1.4)
    d.fine(jaw(S_([(0.3, -0.45), (0.24, -0.4), (0.16, -0.33)]), 0.5), (key, 'naso'), w=1.6)
    # eyes and brows
    F.eye(d, (key, 'eye_n'), (ox + 0.1 * s, oy - 0.62 * s), 0.075 * s, 0.048 * s, e, tilt=-0.04,
          lash_w=4.0, bags=1 + int(age > 0.5), crow=2 if age > 0.45 else 0, outer_sign=-1, lash_ticks=2)
    F.eye(d, (key, 'eye_f'), (ox + 0.268 * s, oy - 0.632 * s), 0.035 * s, 0.042 * s, e, tilt=0.05, lash_w=3.0,
          bags=0, far=True, outer_sign=1, lash_ticks=1)
    F.brow(d, (key, 'brow_n'), inner=(ox + 0.19 * s, oy - 0.7 * s), outer=(ox + 0.0 * s, oy - 0.715 * s),
           thick=0.046 * s, e=e, color=brow_c, spike=3.5, ink_w=1.2 if brow_c != INK else 0)
    F.brow(d, (key, 'brow_f'), inner=(ox + 0.245 * s, oy - 0.71 * s), outer=(ox + 0.325 * s, oy - 0.7 * s),
           thick=0.032 * s, e=e, color=brow_c, spike=3.0, mid_lift=0.15, ink_w=1.0 if brow_c != INK else 0)
    # mouth
    mr = 0.33 if jaw_t == 'jut' else 0.31
    F.mouth(d, (key, 'mouth'), (ox + 0.14 * s, oy - 0.36 * s), (ox + mr * s, oy - 0.37 * s), e, jaw, w=3.2,
            teeth_n=7, gold=p.get('gold'))
    # facial hair
    hair = p.get('hair', 'none')
    if hair in ('chops', 'kaiser'):
        chop = S_([(-0.2, -0.7), (-0.1, -0.68), (-0.05, -0.52), (0.06, -0.4), (0.07, -0.27), (-0.06, -0.21),
                   (-0.2, -0.26), (-0.32, -0.4), (-0.34, -0.58)])
        if hair == 'kaiser':
            chop = S_([(-0.2, -0.7), (-0.08, -0.66), (0.0, -0.52), (0.08, -0.45), (0.2, -0.43), (0.3, -0.44),
                       (0.42, -0.42), (0.5, -0.36), (0.44, -0.33), (0.32, -0.38), (0.2, -0.36), (0.1, -0.31),
                       (0.04, -0.2), (-0.12, -0.16), (-0.3, -0.26), (-0.38, -0.46), (-0.34, -0.62)])
        chop = jaw(chop, 0.8)
        B = tex.barbed(d, (key, 'chops'), chop, hair_c, spike=7, every=7, ink_w=1.4 if hair_c != INK else 0,
                       jitter=0.7)
        if hair_c != INK:
            d.begin_clip(B, (key, 'chop_clip'), jitter=0.0, smooth=False)
            tex.hard_shadow(d, (key, 'chop_sh'), B, (ox - 0.4 * s, oy - 0.4 * s), (ox + 0.1 * s, oy - 0.1 * s),
                            (ox - 1 * s, oy + 0.5 * s), P.lilac)
            d.end()
    if hair in ('beard',):
        beard = jaw(S_([(-0.24, -0.52), (-0.1, -0.44), (0.12, -0.35), (0.31, -0.34), (0.36, -0.24), (0.3, -0.07),
                        (0.1, -0.0), (-0.12, -0.06), (-0.27, -0.24)]), 0.9)
        tex.barbed(d, (key, 'beard'), beard, hair_c, spike=8, every=7, ink_w=0 if hair_c == INK else 1.4,
                   jitter=0.8)
    if hair == 'goatee':
        g = jaw(S_([(0.16, -0.3), (0.3, -0.3), (0.32, -0.2), (0.26, -0.08), (0.18, -0.16)]))
        tex.barbed(d, (key, 'goatee'), g, hair_c, spike=6, every=6, ink_w=0, jitter=0.6)
    # nose
    flare = e['nostril']
    nose = S_(NOSES[nose_t])
    d.fill(nose, P.skin, (key, 'nose'))
    d.begin_clip(nose, (key, 'nclip'), jitter=0.0)
    d.fill(S_([(0.2, -0.45), (0.6, -0.45), (0.6, -0.35), (0.2, -0.35)]), P.skin_d, (key, 'nose_under'))
    if p.get('ruddy'):
        nb = NOSES[nose_t][len(NOSES[nose_t]) // 2 - 1]
        d.fill(K.ellipse_pts(ox + nb[0] * s, oy + nb[1] * s, 0.06 * s, 0.05 * s, 0, 14), P.skin_d,
               (key, 'ruddy'), alpha=0.9)
    d.end()
    n = len(nose)
    d.ink(nose[:n // 2 + 2], (key, 'nose_t'), w=3.4, taper=(0.4, 0.2))
    d.ink(nose[n // 2 + 1:], (key, 'nose_b'), w=2.8, taper=(0.2, 0.5))
    nx, ny = NOSTRIL[nose_t]
    F.nostril(d, (key, 'nostril'), (ox + nx * s, oy + ny * s), 0.018 * s, 0.011 * s, flare, tilt=0.1)
    # moustache drawn last so it sits over the lip, but clear of the mouth line
    if hair in ('moustache', 'beard'):
        m = S_([(0.12, -0.39), (0.2, -0.425), (0.3, -0.432), (0.38, -0.418), (0.42, -0.38), (0.35, -0.392),
                (0.25, -0.39), (0.16, -0.38)])
        tex.barbed(d, (key, 'moustache'), m, hair_c, spike=5, every=5, ink_w=0 if hair_c == INK else 1.2,
                   jitter=0.4)
    if hair == 'upturned':
        m = S_([(0.12, -0.392), (0.22, -0.43), (0.33, -0.43), (0.42, -0.45), (0.48, -0.5), (0.46, -0.44),
                (0.38, -0.395), (0.24, -0.39), (0.15, -0.38)])
        tex.barbed(d, (key, 'moustache'), m, hair_c, spike=4, every=5, ink_w=0, jitter=0.4)
    _hat(d, (key, 'hat'), p.get('hat', 'none'), s, ox, oy, p)


def _hat(d, key, kind, s, ox, oy, p):
    S_ = lambda pts: _pt(pts, s, ox, oy)
    if kind == 'none':
        top = S_([(-0.36, -0.8), (-0.3, -0.95), (-0.1, -1.04), (0.12, -1.02), (0.26, -0.9), (0.2, -0.82),
                  (0.02, -0.9), (-0.2, -0.86)])
        tex.barbed(d, (key, 'hairtop'), top, p.get('hair_color', INK), spike=8, every=8, ink_w=0, jitter=0.7)
        return
    if kind == 'forage':
        crown = S_([(-0.31, -0.84), (-0.34, -1.0), (-0.22, -1.17), (0.08, -1.22), (0.3, -1.13), (0.3, -0.92),
                    (0.24, -0.84)])
        d.fill(crown, P.cobalt_dd, (key, 'crown'))
        tex.hard_shadow(d, (key, 'crown_sh'), crown, (ox - 0.05 * s, oy - 1.3 * s), (ox - 0.15 * s, oy - 0.7 * s),
                        (ox - s, oy - s), P.cobalt_dd)
        d.fill(S_([(-0.04, -1.16), (0.24, -1.1), (0.26, -1.0), (0.0, -1.06)]), P.cobalt_d, (key, 'crown_hl'))
        d.outline(crown, (key, 'crown'), w=3.4, breaks=2)
        band = S_([(-0.31, -0.9), (0.26, -0.92), (0.25, -0.85), (-0.3, -0.84)])
        d.fill(band, P.cobalt_d, (key, 'band'), smooth=False)
        d.ink(band[:2], (key, 'band_ink'), w=1.8, smooth=False)
        visor = S_([(0.1, -0.87), (0.42, -0.83), (0.46, -0.78), (0.16, -0.81)])
        d.fill(visor, INK, (key, 'visor'))
        d.glint(ox + 0.36 * s, oy - 0.82 * s, 0.02 * s, (key, 'visor_glint'))
        ins = K.ellipse_pts(ox + 0.12 * s, oy - 0.98 * s, 0.035 * s, 0.022 * s, 0, 10)
        d.fill(ins, P.ochre, (key, 'insignia'))
        d.ink(np.vstack([ins, ins[:1]]), (key, 'ins_ink'), w=1.2, smooth=False)
    elif kind == 'shako':
        body = S_([(-0.28, -0.84), (-0.27, -1.3), (0.25, -1.33), (0.27, -0.86)])
        d.fill(body, INK, (key, 'shako'))
        d.fill(S_([(0.02, -1.28), (0.2, -1.3), (0.21, -0.92), (0.06, -0.9)]), P.cobalt_dd, (key, 'sheen'))
        top = K.ellipse_pts(ox - 0.01 * s, oy - 1.315 * s, 0.26 * s, 0.045 * s, 0, 18)
        d.fill(top, P.cobalt_dd, (key, 'top'))
        d.outline(body, (key, 'shako'), w=3.4, breaks=2, smooth=False)
        ball = K.ellipse_pts(ox + 0.08 * s, oy - 1.38 * s, 0.05 * s, 0.05 * s, 0, 12)
        d.fill(ball, P.cream, (key, 'ball'))
        d.fill(K.ellipse_pts(ox + 0.08 * s, oy - 1.36 * s, 0.05 * s, 0.025 * s, 0, 12), P.red, (key, 'ball_r'))
        d.ink(np.vstack([ball, ball[:1]]), (key, 'ball_ink'), w=1.4, smooth=False)
        plate = S_([(0.08, -1.12), (0.2, -1.14), (0.2, -1.0), (0.14, -0.96), (0.08, -1.0)])
        d.fill(plate, P.ochre, (key, 'plate'))
        d.glint(ox + 0.16 * s, oy - 1.08 * s, 0.02 * s, (key, 'plate_glint'))
        visor = S_([(0.06, -0.87), (0.4, -0.84), (0.42, -0.79), (0.12, -0.82)])
        d.fill(visor, INK, (key, 'visor'))
    elif kind == 'pillbox':
        cap = S_([(-0.24, -0.88), (-0.22, -1.03), (0.2, -1.08), (0.24, -0.92)])
        d.fill(cap, P.cobalt_dd, (key, 'cap'))
        band = S_([(-0.24, -0.92), (0.23, -0.97), (0.24, -0.9), (-0.24, -0.86)])
        d.fill(band, P.red, (key, 'band'), smooth=False)
        d.outline(cap, (key, 'cap'), w=3.0, breaks=2)
        d.dot(ox - 0.0 * s, oy - 1.06 * s, 0.02 * s, P.red, (key, 'button'))
    elif kind == 'navy_cap':
        crown = S_([(-0.3, -0.86), (-0.38, -1.0), (-0.1, -1.08), (0.26, -1.04), (0.3, -0.98), (0.26, -0.86)])
        d.fill(crown, P.cobalt_dd, (key, 'crown'))
        d.fill(S_([(0.0, -1.06), (0.24, -1.02), (0.22, -0.98), (0.0, -1.0)]), P.cobalt_d, (key, 'hl'))
        band = S_([(-0.3, -0.93), (0.26, -0.94), (0.26, -0.87), (-0.3, -0.86)])
        d.fill(band, P.ochre, (key, 'band'), smooth=False)
        d.outline(crown, (key, 'crown'), w=3.2, breaks=2)
        visor = S_([(0.1, -0.88), (0.4, -0.84), (0.42, -0.8), (0.14, -0.82)])
        d.fill(visor, INK, (key, 'visor'))
        badge = K.ellipse_pts(ox + 0.1 * s, oy - 0.97 * s, 0.035 * s, 0.03 * s, 0, 10)
        d.fill(badge, P.ochre, (key, 'badge'))
    elif kind == 'pickelhaube':
        dome = S_([(-0.31, -0.86), (-0.31, -1.0), (-0.16, -1.15), (0.1, -1.18), (0.29, -1.05), (0.31, -0.88)])
        d.fill(dome, INK, (key, 'dome'))
        d.fill(S_([(-0.02, -1.14), (0.18, -1.1), (0.24, -1.0), (0.06, -1.06)]), P.cobalt_dd, (key, 'sheen'))
        d.outline(dome, (key, 'dome'), w=3.4, breaks=2)
        spike_base = S_([(-0.06, -1.15), (0.08, -1.16), (0.06, -1.22), (-0.04, -1.22)])
        d.fill(spike_base, P.ochre, (key, 'base'))
        spike = S_([(-0.03, -1.21), (0.05, -1.21), (0.012, -1.46)])
        d.fill(spike, P.ochre, (key, 'spike'), smooth=False, jitter=0.2)
        d.ink(spike[[0, 2]], (key, 'spike_ink_l'), w=1.6, smooth=False)
        d.ink(spike[[1, 2]], (key, 'spike_ink_r'), w=1.6, smooth=False)
        d.glint(ox + 0.02 * s, oy - 1.36 * s, 0.025 * s, (key, 'spike_glint'))
        plate = S_([(0.1, -1.1), (0.24, -1.06), (0.26, -0.94), (0.18, -0.9), (0.1, -0.96)])
        d.fill(plate, P.ochre, (key, 'plate'))
        d.fine(S_([(0.13, -1.04), (0.18, -0.98), (0.23, -1.02)]), (key, 'eagle'), w=1.2)
        visor = S_([(0.12, -0.88), (0.42, -0.84), (0.44, -0.8), (0.16, -0.82)])
        d.fill(visor, INK, (key, 'visor'))
        back = S_([(-0.31, -0.88), (-0.44, -0.84), (-0.42, -0.8), (-0.3, -0.84)])
        d.fill(back, INK, (key, 'back_visor'))
        d.ink(S_([(-0.2, -0.86), (-0.16, -0.6), (0.0, -0.3)]), (key, 'strap'), w=2.2, color=P.ochre_d,
              taper=(0.1, 0.4))


# ====================================================================== items
def musket(d, key, B, M, w=24):
    B = np.asarray(B, float)
    M = np.asarray(M, float)
    v = M - B
    L = np.hypot(*v)
    u = v / L
    nv = np.array([-u[1], u[0]])
    # stock: wide at the butt, slimmer at the wrist, runs to ~70% under the barrel
    stock = np.array([B + nv * w * 0.75, B + u * L * 0.18 + nv * w * 0.4, B + u * L * 0.72 + nv * w * 0.22,
                      B + u * L * 0.72 - nv * w * 0.26, B + u * L * 0.2 - nv * w * 0.38, B - nv * w * 0.75])
    barrel = np.array([B + u * L * 0.22 + nv * w * 0.2, M + nv * w * 0.12, M - nv * w * 0.12,
                       B + u * L * 0.22 - nv * w * 0.05])
    d.fill(barrel, P.cobalt_dd, (key, 'barrel'), smooth=False, jitter=0.2)
    d.outline(barrel, (key, 'barrel'), w=2.2, breaks=1, smooth=False)
    d.fill(stock, P.ochre_d, (key, 'stock'), smooth=False, jitter=0.3)
    for g in range(3):
        a = B + u * L * (0.08 + g * 0.2) + nv * w * 0.1
        d.fine([a, a + u * 18 + nv * 3], (key, 'grain', g), w=1.1)
    d.outline(stock, (key, 'stock'), w=2.8, breaks=2, smooth=False)
    for k, t in enumerate((0.4, 0.62)):
        c = B + u * L * t
        band = np.array([c + nv * w * 0.3, c + u * 7 + nv * w * 0.3, c + u * 7 - nv * w * 0.32,
                         c - nv * w * 0.32])
        d.fill(band, P.ochre, (key, 'band', k), smooth=False)
    d.glint(*(M - u * L * 0.1 + nv * w * 0.05), 7, (key, 'glint'))


def mug(d, key, c, size=60, tilt=0.0):
    cx, cy = c
    s = size
    body = K.rot(np.array([(cx - s * 0.36, cy - s * 0.5), (cx + s * 0.36, cy - s * 0.52), (cx + s * 0.4, cy + s * 0.5),
                           (cx - s * 0.4, cy + s * 0.5)]), tilt, (cx, cy))
    handle = K.rot(np.array([(cx - s * 0.36, cy - s * 0.3), (cx - s * 0.72, cy - s * 0.28),
                             (cx - s * 0.74, cy + s * 0.18), (cx - s * 0.38, cy + s * 0.22)]), tilt, (cx, cy))
    d.ink(handle, (key, 'handle'), w=7, color=P.lilac_d, taper=(0.1, 0.1))
    d.ink(handle, (key, 'handle_ink'), w=2.0, taper=(0.2, 0.2))
    d.fill(body, P.lilac_d, (key, 'mug'), smooth=False)
    d.fill(K.rot(np.array([(cx + s * 0.06, cy - s * 0.48), (cx + s * 0.22, cy - s * 0.49),
                           (cx + s * 0.25, cy + s * 0.46), (cx + s * 0.1, cy + s * 0.46)]), tilt, (cx, cy)),
           P.lilac, (key, 'hl'), smooth=False)
    foam = K.rot(np.array([(cx - s * 0.42, cy - s * 0.48), (cx - s * 0.2, cy - s * 0.72), (cx + s * 0.05, cy - s * 0.66),
                           (cx + s * 0.3, cy - s * 0.74), (cx + s * 0.44, cy - s * 0.5)]), tilt, (cx, cy))
    d.fill(foam, P.cream, (key, 'foam'))
    d.outline(np.vstack([body]), (key, 'mug'), w=2.6, breaks=2, smooth=False)
    d.ink(foam, (key, 'foam_ink'), w=2.0, taper=(0.2, 0.2))
    d.glint(*K.rot(np.array([(cx + s * 0.16, cy - s * 0.2)]), tilt, (cx, cy))[0], s * 0.12, (key, 'glint'))


def stamp(d, key, c, size=70):
    cx, cy = c
    s = size
    knob = K.ellipse_pts(cx, cy - s * 0.7, s * 0.28, s * 0.24, 0, 14)
    stem = np.array([(cx - s * 0.12, cy - s * 0.5), (cx + s * 0.12, cy - s * 0.5), (cx + s * 0.14, cy - s * 0.05),
                     (cx - s * 0.14, cy - s * 0.05)])
    base = np.array([(cx - s * 0.42, cy - s * 0.08), (cx + s * 0.42, cy - s * 0.08), (cx + s * 0.44, cy + s * 0.14),
                     (cx - s * 0.44, cy + s * 0.14)])
    pad = np.array([(cx - s * 0.4, cy + s * 0.12), (cx + s * 0.4, cy + s * 0.12), (cx + s * 0.38, cy + s * 0.22),
                    (cx - s * 0.38, cy + s * 0.22)])
    for nm, poly, col in (('stem', stem, P.ochre_d), ('knob', knob, P.ochre_d), ('base', base, P.ochre_d),
                          ('pad', pad, P.red)):
        d.fill(poly, col, (key, nm), smooth=(nm == 'knob'))
        d.outline(poly, (key, nm), w=2.2, breaks=1, smooth=(nm == 'knob'))
    d.glint(cx + s * 0.08, cy - s * 0.76, s * 0.08, (key, 'glint'))


def fiddle(d, key, c, ang, size=200):
    """Fiddle body centre c, pointing (neck direction) at angle ang (radians, 0 = +x)."""
    cx, cy = c
    s = size
    u = np.array([np.cos(ang), np.sin(ang)])
    nv = np.array([-u[1], u[0]])
    C = np.array(c, float)
    outline = []
    for t in np.linspace(0, 2 * np.pi, 26, endpoint=False):
        x = np.cos(t) * s * 0.42
        wv = (0.2 + 0.07 * np.cos(2 * t) ** 2) * s if abs(np.cos(t)) < 0.55 else 0.24 * s
        y = np.sin(t) * wv
        outline.append(C + u * x + nv * y)
    body = np.array(outline)
    d.fill(body, P.ochre_d, (key, 'body'))
    d.fill(np.array([C + u * s * 0.05 + nv * s * 0.12, C + u * s * 0.3 + nv * s * 0.1,
                     C + u * s * 0.28 + nv * s * 0.02, C + u * s * 0.06 + nv * s * 0.05]), P.ochre, (key, 'hl'))
    d.outline(body, (key, 'body'), w=2.6, breaks=2)
    for sgn in (-1, 1):
        d.fine([C + u * s * 0.05 + nv * s * 0.08 * sgn, C - u * s * 0.12 + nv * s * 0.1 * sgn],
               (key, 'fhole', sgn), w=1.6, color=INK)
    neck = np.array([C + u * s * 0.4 + nv * s * 0.04, C + u * s * 0.95 + nv * s * 0.035,
                     C + u * s * 0.95 - nv * s * 0.035, C + u * s * 0.4 - nv * s * 0.04])
    d.fill(neck, INK, (key, 'neck'), smooth=False)
    scroll = K.ellipse_pts(*(C + u * s * 1.02), s * 0.06, s * 0.05, ang, 10)
    d.fill(scroll, P.ochre_d, (key, 'scroll'))
    d.outline(scroll, (key, 'scroll'), w=1.6, breaks=1)
    for k in range(3):
        o = (k - 1) * s * 0.02
        d.fine([C - u * s * 0.3 + nv * o, C + u * s * 0.95 + nv * o], (key, 'string', k), w=0.8, alpha=0.6)


def bow(d, key, a, b):
    d.ink([a, b], (key, 'stick'), w=2.4, taper=(0.1, 0.5))
    a, b = np.asarray(a, float), np.asarray(b, float)
    v = b - a
    nv = np.array([-v[1], v[0]]) / max(np.hypot(*v), 1e-9)
    d.ink([a + nv * 6, b + nv * 4], (key, 'hair'), w=1.4, color=P.cream, taper=(0.05, 0.05))


def hat_in_hand(d, key, c, ang, s=330):
    """A Royal Marine pillbox cap held by the brim, tilted by ang."""
    cx, cy = c
    cap = K.rot(np.array([(cx - 0.24 * s, cy + 0.04 * s), (cx - 0.22 * s, cy - 0.11 * s), (cx + 0.2 * s, cy - 0.16 * s),
                          (cx + 0.24 * s, cy)]), ang, (cx, cy))
    band = K.rot(np.array([(cx - 0.24 * s, cy), (cx + 0.23 * s, cy - 0.05 * s), (cx + 0.24 * s, cy + 0.02 * s),
                           (cx - 0.24 * s, cy + 0.06 * s)]), ang, (cx, cy))
    d.fill(cap, P.cobalt_dd, (key, 'cap'))
    d.fill(band, P.red, (key, 'band'), smooth=False)
    d.outline(cap, (key, 'cap'), w=3.0, breaks=2)


def sack(d, key, top_y, bottom_y, half_w=105, hop=False):
    """Burlap sack from the waist to the feet, rope tied at the top."""
    b = bottom_y
    if hop:
        pts = [(-half_w * 0.95, top_y), (half_w * 0.95, top_y), (half_w * 1.05, top_y + (b - top_y) * 0.55),
               (half_w * 0.7, b - 20), (half_w * 0.2, b), (-half_w * 0.3, b - 8), (-half_w * 0.85, b - 40),
               (-half_w * 1.05, top_y + (b - top_y) * 0.55)]
    else:
        pts = [(-half_w * 0.95, top_y), (half_w * 0.95, top_y), (half_w * 1.08, top_y + (b - top_y) * 0.6),
               (half_w * 1.15, b - 10), (half_w * 0.6, b + 6), (-half_w * 0.6, b + 6), (-half_w * 1.1, b - 12),
               (-half_w * 1.05, top_y + (b - top_y) * 0.6)]
    pts = np.array(pts)
    d.fill(pts, P.ochre, (key, 'sack'))
    tex.hard_shadow(d, (key, 'sack_sh'), pts, (-20, top_y - 40), (-40, b + 40), (-400, (top_y + b) / 2),
                    P.ochre_d)
    tex.dash_rows(d, (key, 'weave'), pts, spacing=11, dash=6, ang=0.0, w=1.2, color=P.ochre_d, alpha=0.75)
    d.outline(pts, (key, 'sack'), w=3.6, breaks=2)
    d.fine([(-half_w * 0.3, top_y + 60), (-half_w * 0.1, b - 60)], (key, 'fold1'), w=1.6)
    d.fine([(half_w * 0.5, top_y + 80), (half_w * 0.4, b - 80)], (key, 'fold2'), w=1.6)
    rope = np.array([(-half_w, top_y + 4), (0, top_y + 12), (half_w, top_y + 2)])
    d.ink(rope, (key, 'rope'), w=8, color=P.cream_d, taper=(0.05, 0.05))
    d.ink(rope, (key, 'rope_ink'), w=1.6, taper=(0.1, 0.1))


# ====================================================================== the figure
UNIFORMS = {
    'us': dict(coat=P.cobalt_d, coat_sh=P.cobalt_dd, collar=P.cobalt_d, trousers=P.peri, trousers_sh=P.violet,
               belt=INK, buttons=P.ochre, skirt=True, cross=False, stripe=None, cuff=None),
    'us_shirt': dict(coat=P.cream, coat_sh=P.cream_d, collar=P.cream, trousers=P.peri, trousers_sh=P.violet,
                     belt=None, buttons=P.cream_d, skirt=False, cross=False, stripe=None, cuff=None, braces=P.ochre_d),
    'marine': dict(coat=P.red, coat_sh=P.red_d, collar=P.cobalt_dd, trousers=P.cobalt_dd, trousers_sh=P.ink,
                   belt=P.cream, buttons=P.ochre, skirt=False, cross=True, stripe=P.red, cuff=P.cobalt_dd),
    'navy': dict(coat=P.cobalt_dd, coat_sh=P.ink, collar=P.cobalt_dd, trousers=P.cobalt_dd, trousers_sh=P.ink,
                 belt=None, buttons=P.ochre, skirt=True, cross=False, stripe=None, cuff=P.ochre),
    'prussian': dict(coat=P.cobalt_dd, coat_sh=P.ink, collar=P.red, trousers=P.cobalt_dd, trousers_sh=P.ink,
                     belt=None, buttons=P.ochre, skirt=True, cross=False, stripe=P.red, cuff=P.red),
}


def legs_for(kind, k=1.0):
    """Hip/knee/ankle chains (near, far) in units of a 1000-tall figure."""
    if kind == 'stand':
        near = [(22, -360), (28, -200), (30, -44)]
        far = [(-30, -360), (-36, -200), (-40, -44)]
    elif kind == 'stride':
        near = [(22, -360), (70, -200), (100, -44)]
        far = [(-26, -360), (-50, -204), (-96, -60)]
    elif kind == 'jig_a':
        near = [(22, -360), (120, -270), (126, -130)]
        far = [(-26, -360), (-24, -200), (-20, -50)]
    elif kind == 'jig_b':
        near = [(22, -360), (30, -200), (36, -50)]
        far = [(-26, -360), (-80, -250), (-170, -230)]
    else:
        near = [(22, -360), (28, -200), (30, -44)]
        far = [(-30, -360), (-36, -200), (-40, -44)]
    return np.array(near) * k, np.array(far) * k


def _shoe(d, key, ankle, foot_dir=1.0, col=INK, k=1.0, toe_up=0.0):
    ax, ay = ankle
    sh = np.array([(ax - 24 * k, ay - 6 * k), (ax + 22 * k, ay - 8 * k), (ax + 50 * k * foot_dir, ay + 20 * k - toe_up),
                   (ax + 58 * k * foot_dir, ay + 40 * k - toe_up * 0.6), (ax - 26 * k, ay + 46 * k)])
    if foot_dir < 0:
        sh = np.array([(ax + 24 * k, ay - 6 * k), (ax - 22 * k, ay - 8 * k), (ax - 50 * k, ay + 20 * k),
                       (ax - 58 * k, ay + 40 * k), (ax + 26 * k, ay + 46 * k)])
    d.fill(sh, col, (key, 'shoe'))
    d.ink(sh[1:4], (key, 'shoe_ink'), w=2.4, taper=(0.3, 0.3), color=P.cobalt_dd)


def figure(d, key, H0=1000, uni='us', head=None, e=None, legs='stand', arms=None, item=None, lift=0.0,
           sack_hop=None):
    """A posable uniformed extra. H0 = height to the crown (feet at 0).
    arms: dict(near=(sh, el, hand_pose, wrist), far=(...)) angles in radians (0 = hanging, + forward)."""
    k = H0 / 1000.0
    u = UNIFORMS[uni]
    e = e or F.expr('neutral')
    arms = arms or {}
    oy = -lift
    neck = np.array([4 * k, -640 * k + oy])
    shN = np.array([40 * k, -600 * k + oy])
    shF = np.array([-46 * k, -604 * k + oy])
    LU, LL = 150 * k, 140 * k
    HU = 88 * k
    item = item or {}

    def arm(side):
        sh, el, hp, wr = arms.get(side, (0.12 if side == 'near' else -0.1, 0.25, 'relaxed', 0.0))
        start = shN if side == 'near' else shF
        pts, a = chain(start, [sh, el], [LU, LL])
        lit = side == 'near'
        col = u['coat'] if lit else u['coat_sh']
        sleeve = capsule(pts, [56 * k, 48 * k, 42 * k])
        d.fill(sleeve, col, (key, side, 'sleeve'))
        d.outline(sleeve, (key, side, 'sleeve'), w=3.2, breaks=2)
        if u.get('cuff'):
            wpt = pts[2]
            dv = (pts[2] - pts[1]) / max(np.hypot(*(pts[2] - pts[1])), 1e-9)
            nv = np.array([-dv[1], dv[0]])
            cuff = np.array([wpt - dv * 30 * k + nv * 23 * k, wpt + nv * 22 * k, wpt - nv * 22 * k,
                             wpt - dv * 30 * k - nv * 23 * k])
            d.fill(cuff, u['cuff'], (key, side, 'cuffband'), smooth=False)
        # hand
        hand_ang = np.arctan2(np.cos(a), np.sin(a)) + wr
        wx, wy = pts[2]
        held = item.get(side)
        if held and held[0] == 'under':
            held[1](d)
        d.begin_group(transform=f'translate({wx:.2f},{wy:.2f}) rotate({_deg(hand_ang):.2f})')
        draw_hand(d, (key, side, 'hand'), hp, U=HU, lit=lit, back=(hp != 'offer'))
        d.end()
        if held and held[0] == 'over':
            held[1](d)
        return pts

    # ---------------------------------------------------------------- far arm, far leg (behind)
    if 'back' in item:
        item['back'](d)
    arm('far')
    nearL, farL = legs_for(legs, k)
    nearL = nearL + np.array([0, oy])
    farL = farL + np.array([0, oy])
    if sack_hop is None:
        fl = capsule(farL, [64 * k, 52 * k, 42 * k])
        d.fill(fl, u['trousers_sh'], (key, 'far_leg'))
        d.outline(fl, (key, 'far_leg'), w=3.2, breaks=2)
        _shoe(d, (key, 'far'), farL[2], foot_dir=1.0 if legs != 'jig_b' else -1.0, k=k)
    # ---------------------------------------------------------------- torso
    torso = np.array([(-70, -626), (10, -642), (66, -622), (80, -540), (78, -420), (72, -330), (-66, -330),
                      (-78, -430), (-82, -540)]) * k + np.array([0, oy])
    if u.get('skirt'):
        skirt = np.array([(-68, -350), (74, -350), (86, -258), (-78, -258)]) * k + np.array([0, oy])
        d.fill(skirt, u['coat_sh'], (key, 'skirt'), smooth=False)
        d.outline(skirt, (key, 'skirt'), w=3.0, breaks=2, smooth=False)
    if sack_hop is None:
        nl = capsule(nearL, [70 * k, 56 * k, 46 * k])
        d.fill(nl, u['trousers'], (key, 'near_leg'))
        tex.hard_shadow(d, (key, 'nl_sh'), nl, nearL[0] + np.array([-14 * k, 0]), nearL[2] + np.array([-16 * k, 0]),
                        nearL[1] + np.array([-200, 0]), u['trousers_sh'])
        if u.get('stripe'):
            d.ink([nearL[0] + np.array([-6 * k, 0]), nearL[1] + np.array([-8 * k, 0]),
                   nearL[2] + np.array([-8 * k, 0])], (key, 'stripe'), w=6 * k, color=u['stripe'],
                  taper=(0.02, 0.02))
        d.outline(nl, (key, 'near_leg'), w=3.6, breaks=2)
        _shoe(d, (key, 'near'), nearL[2], k=k, toe_up=(30 * k if legs == 'jig_a' else 0))
    d.fill(torso, u['coat'], (key, 'torso'))
    tex.hard_shadow(d, (key, 'torso_sh'), torso, (-30 * k, -660 * k + oy), (0, -300 * k + oy), (-400, -400 * k),
                    u['coat_sh'])
    if u.get('braces'):
        for j, (x0, x1) in enumerate(((-34, -26), (40, 46))):
            br = np.array([(x0 - 8, -628), (x0 + 8, -630), (x1 + 8, -336), (x1 - 8, -334)]) * k + np.array([0, oy])
            d.fill(br, u['braces'], (key, 'brace', j), smooth=False)
    if u.get('cross'):
        for j, (a, b) in enumerate((((-60, -610), (70, -350)), ((60, -615), (-62, -350)))):
            a = np.array(a) * k + np.array([0, oy])
            b = np.array(b) * k + np.array([0, oy])
            v = (b - a) / np.hypot(*(b - a))
            nv = np.array([-v[1], v[0]]) * 11 * k
            belt = np.array([a + nv, b + nv, b - nv, a - nv])
            d.fill(belt, P.cream, (key, 'cross', j), smooth=False)
            d.ink(belt[[0, 1]], (key, 'cross_i', j, 0), w=1.4, smooth=False)
            d.ink(belt[[2, 3]], (key, 'cross_i', j, 1), w=1.4, smooth=False)
        plate = np.array([(-10, -490), (16, -492), (16, -466), (-10, -464)]) * k + np.array([0, oy])
        d.fill(plate, P.ochre, (key, 'xplate'), smooth=False)
    if u.get('belt') is not None and not u.get('cross'):
        belt = np.array([(-80, -372), (80, -376), (80, -344), (-78, -340)]) * k + np.array([0, oy])
        d.fill(belt, u['belt'], (key, 'belt'), smooth=False)
        buckle = np.array([(36, -378), (66, -380), (66, -342), (36, -340)]) * k + np.array([0, oy])
        d.fill(buckle, P.ochre, (key, 'buckle'), smooth=False)
        d.glint(58 * k, -368 * k + oy, 6 * k, (key, 'buckle_glint'))
    for j, y in enumerate((-590, -540, -490, -440, -390)):
        d.dot(46 * k + (y + 590) * 0.02 * k, y * k + oy, 5.5 * k, u['buttons'], (key, 'btn', j))
    d.outline(torso, (key, 'torso'), w=3.8, breaks=2)
    d.fine(np.array([(48, -600), (54, -480), (56, -350)]) * k + np.array([0, oy]), (key, 'placket'), w=1.4)
    # ---------------------------------------------------------------- sack (instead of legs)
    if sack_hop is not None:
        sack(d, (key, 'sack'), -400 * k + oy, -10 * k + oy + (0 if not sack_hop else -10 * k), half_w=110 * k,
             hop=sack_hop)
    # ---------------------------------------------------------------- neck, stand collar, head
    nk = np.array([(-34, -620), (-36, -720), (26, -722), (24, -620)]) * k + np.array([0, oy])
    d.fill(nk, P.skin_d, (key, 'neck'))
    col = np.array([(-48, -700), (6, -712), (40, -700), (46, -630), (-44, -626)]) * k + np.array([0, oy])
    d.fill(col, u['collar'], (key, 'collar'))
    d.outline(col, (key, 'collar'), w=2.8, breaks=2)
    if u.get('collar') == P.red or uni == 'marine':
        d.ink(np.array([(-46, -690), (6, -702), (40, -690)]) * k + np.array([0, oy]), (key, 'collar_lace'), w=3,
              color=P.ochre if uni == 'prussian' else P.cream, taper=(0.1, 0.1))
    if 'pre_head' in item:
        item['pre_head'](d)
    hp = dict(head or {})
    hp['draw_neck'] = False
    gen_head(d, (key, 'head'), 360 * k, hp, e, ox=neck[0], oy=neck[1] - 20 * k)
    if 'mid' in item:
        item['mid'](d)
    arm('near')
    if 'front' in item:
        item['front'](d)
    return dict(shN=shN, neck=neck)


# ====================================================================== the cast of extras
FACE = {
    'us1': dict(nose='long', jaw='weak', hair='moustache', hair_color=INK, hat='forage', age=0.3, stubble=True),
    'us2': dict(nose='snub', jaw='square', hair='beard', hair_color=P.ochre_d, hat='forage', age=0.45),
    'mar1': dict(nose='pointy', jaw='long', hair='chops', hair_color=P.ochre_d, hat='shako', age=0.35),
    'mar2': dict(nose='bulb', jaw='jut', hair='moustache', hair_color=INK, hat='pillbox', age=0.55, ruddy=True,
                 gold=None),
    'officer': dict(nose='pointy', jaw='weak', hair='none', hat='navy_cap', age=0.1, neck=0.8),
    'kaiser': dict(nose='bulb', jaw='square', hair='kaiser', hair_color=P.cream, brow_color=P.cream,
                   hat='pickelhaube', age=0.9, back_hair=False),
    'fiddler': dict(nose='hook', jaw='round', hair='goatee', hair_color=INK, hat='forage', age=0.5, stubble=True),
    'jig_r': dict(nose='button', jaw='round', hair='chops', hair_color=INK, hat='pillbox', age=0.25),
    'jig_b': dict(nose='long', jaw='jut', hair='moustache', hair_color=P.ochre_d, hat='forage', age=0.3),
    'sack_r': dict(nose='snub', jaw='jut', hair='none', hat='pillbox', age=0.2, stubble=True),
    'sack_b': dict(nose='hook', jaw='weak', hair='moustache', hair_color=INK, hat='forage', age=0.35),
}


def _mk(name, fn, H0, hat_extra=1.35, box_pad=(260, 300)):
    top = -H0 - 0.36 * H0 * (hat_extra - 1.0) - 60
    return dict(draw=fn, box=(-box_pad[0], top - 40, box_pad[1], 40), pivot=(0, 0),
                height=int(H0 + 0.36 * H0 * (hat_extra - 1.0)))


EXTRAS = {}


def _reg(name, fn, H0, hat_extra=1.35, pad=(260, 300)):
    EXTRAS[name] = _mk(name, fn, H0, hat_extra, pad)


# ---- US soldiers --------------------------------------------------------------
def _us_soldier(d, stride=False):
    H0 = 1000
    hand = np.array([122, -540])
    sh, el = ik((40, -600), hand, 150, 140, bend=-1.0)
    B = (130, -500)
    M = (-200, -1270)
    item = {'pre_head': lambda dd: musket(dd, 'musket', B, M, w=26)}
    figure(d, 'us_soldier', H0, 'us', FACE['us1'], F.expr('neutral', gaze=(0.3, 0.0)),
           legs='stride' if stride else 'stand',
           arms=dict(near=(sh, el, 'grip', -1.2), far=(-0.3 if stride else -0.08, 0.2, 'relaxed', 0.0)),
           item=item)


_reg('us_soldier_a', lambda d: _us_soldier(d, False), 1000, pad=(320, 300))
_reg('us_soldier_b', lambda d: _us_soldier(d, True), 1000, pad=(320, 300))


def _us_toast(d, high=False):
    H0 = 1000
    sh = 2.35 if high else 1.75
    el = 0.55 if high else 0.95
    # mug position: near hand (wrist) end; drawn over the hand
    pts, a = chain((40, -600), [sh, el], [150, 140])
    w = pts[2]
    ang = np.arctan2(np.cos(a), np.sin(a))
    c = w + np.array([np.cos(ang), np.sin(ang)]) * 52 + np.array([np.cos(ang - np.pi / 2), np.sin(ang - np.pi / 2)]) * 6
    item = {'near': ('under', lambda dd: mug(dd, 'mug', c, size=74, tilt=-0.12 if high else -0.05))}
    figure(d, 'us_toast', H0, 'us', FACE['us2'], F.expr('joy' if high else 'smug'), legs='stand',
           arms=dict(near=(sh, el, 'grip', -0.2), far=(-0.15, 0.3, 'relaxed', 0.0)), item=item)


_reg('us_toast_a', lambda d: _us_toast(d, False), 1000, pad=(260, 380))
_reg('us_toast_b', lambda d: _us_toast(d, True), 1000, pad=(260, 380))


# ---- Royal Marines -------------------------------------------------------------
def _marine(d, face, H0, e):
    k = H0 / 1000
    hand = np.array([96, -330]) * k
    sh, el = ik(np.array([40, -600]) * k, hand, 150 * k, 140 * k, bend=1.0)
    B = np.array([100, -300]) * k
    M = np.array([-120, -1290]) * k
    item = {'pre_head': lambda dd: musket(dd, 'musket', B, M, w=26 * k)}
    figure(d, 'marine', H0, 'marine', face, e, legs='stand',
           arms=dict(near=(sh, el, 'grip', -0.25), far=(-0.08, 0.15, 'relaxed', 0.0)), item=item)


_reg('marine_a', lambda d: _marine(d, FACE['mar1'], 1030, F.expr('neutral', gaze=(0.3, 0.0))), 1030,
     hat_extra=1.6, pad=(260, 300))
_reg('marine_b', lambda d: _marine(d, FACE['mar2'], 950, F.expr('smug')), 950, hat_extra=1.35, pad=(260, 300))


def _marine_toast(d, high=False):
    H0 = 980
    k = H0 / 1000
    sh = 2.35 if high else 1.75
    el = 0.55 if high else 0.95
    pts, a = chain((40 * k, -600 * k), [sh, el], [150 * k, 140 * k])
    w = pts[2]
    ang = np.arctan2(np.cos(a), np.sin(a))
    c = w + np.array([np.cos(ang), np.sin(ang)]) * 52 * k + np.array([np.cos(ang - np.pi / 2), np.sin(ang - np.pi / 2)]) * 6
    item = {'near': ('under', lambda dd: mug(dd, 'mug', c, size=74, tilt=-0.12 if high else -0.05))}
    figure(d, 'marine_toast', H0, 'marine', FACE['mar2'], F.expr('joy' if high else 'smug'), legs='stand',
           arms=dict(near=(sh, el, 'grip', -0.2), far=(-0.15, 0.3, 'relaxed', 0.0)), item=item)


_reg('marine_toast_a', lambda d: _marine_toast(d, False), 980, pad=(260, 380))
_reg('marine_toast_b', lambda d: _marine_toast(d, True), 980, pad=(260, 380))


def _marine_wave(d, b=False):
    H0 = 1000
    sh = 2.75 if b else 2.5
    el = 0.25 if b else 0.6
    pts, a = chain((40, -600), [sh, el], [150, 140])
    w = pts[2]
    ang = np.arctan2(np.cos(a), np.sin(a))
    c = w + np.array([np.cos(ang), np.sin(ang)]) * 70
    face = dict(FACE['mar1'])
    face['hat'] = 'none'
    item = {'near': ('under', lambda dd: hat_in_hand(dd, 'hat', c, (0.35 if b else -0.3) + ang - np.pi / 2,
                                                       s=330))}
    figure(d, 'marine_wave', H0, 'marine', face, F.expr('joy'), legs='stand',
           arms=dict(near=(sh, el, 'grip', 0.0), far=(-0.12, 0.25, 'relaxed', 0.0)), item=item)


_reg('marine_wave_a', lambda d: _marine_wave(d, False), 1000, hat_extra=1.0, pad=(260, 340))
_reg('marine_wave_b', lambda d: _marine_wave(d, True), 1000, hat_extra=1.0, pad=(260, 340))


# ---- Sack race ------------------------------------------------------------------
def _sack(d, uni, face, b=False):
    H0 = 980
    lift = 110 if b else 0
    e = F.expr('joy') if b else F.expr('neutral', mouth='teeth', open=0.25, teeth=1.0, brow_in=0.4, smile=0.3)
    figure(d, 'sack_' + uni, H0, uni, face, e, legs='stand', lift=lift, sack_hop=b,
           arms=dict(near=(2.3 if b else 0.9, 0.6 if b else 1.4, 'fist', 0.0),
                     far=(2.0 if b else -0.6, 0.5 if b else 1.2, 'fist', 0.0)))


_reg('sack_red_a', lambda d: _sack(d, 'marine', FACE['sack_r'], False), 980, hat_extra=1.35, pad=(300, 320))
_reg('sack_red_b', lambda d: _sack(d, 'marine', FACE['sack_r'], True), 1090, hat_extra=1.35, pad=(300, 320))
_reg('sack_blue_a', lambda d: _sack(d, 'us', FACE['sack_b'], False), 980, hat_extra=1.35, pad=(300, 320))
_reg('sack_blue_b', lambda d: _sack(d, 'us', FACE['sack_b'], True), 1090, hat_extra=1.35, pad=(300, 320))


# ---- Fiddler and jigs -------------------------------------------------------------
def _fiddler(d, b=False):
    H0 = 990
    k = H0 / 1000
    ang = np.radians(-40)
    fc = np.array([70, -480]) * k
    neck_end = fc + np.array([np.cos(ang), np.sin(ang)]) * 190 * k
    fsh, fel = ik(np.array([-46, -604]) * k, neck_end, 150 * k, 140 * k, bend=1.0)
    bd = np.array([np.cos(ang + np.pi / 2), np.sin(ang + np.pi / 2)])
    frog = fc + bd * (150 if not b else 70) * k
    tip = frog - bd * 330 * k
    nsh, nel = ik(np.array([40, -600]) * k, frog + np.array([10, 20]) * k, 150 * k, 140 * k, bend=1.0)
    item = {'pre_head': lambda dd: fiddle(dd, 'fiddle', fc, ang, size=200 * k),
            'front': lambda dd: bow(dd, 'bow', frog, tip)}
    figure(d, 'fiddler', H0, 'us_shirt', FACE['fiddler'], F.expr('smug', gaze=(0.3, 0.5)), legs='stand',
           arms=dict(near=(nsh, nel, 'pinch', 0.0), far=(fsh, fel, 'claw', 0.2)), item=item)


_reg('fiddler_a', lambda d: _fiddler(d, False), 990, pad=(340, 300))
_reg('fiddler_b', lambda d: _fiddler(d, True), 990, pad=(340, 300))


def _jig(d, uni, face, b=False):
    H0 = 990
    e = F.expr('joy')
    arms = dict(near=(2.6, 0.4, 'open', 0.0), far=(-0.5, 1.6, 'fist', 0.0)) if not b else \
        dict(near=(-0.5, 1.7, 'fist', 0.0), far=(2.4, 0.5, 'open', 0.0))
    figure(d, 'jig_' + uni, H0, uni, face, e, legs='jig_a' if not b else 'jig_b', arms=arms, lift=20 if b else 0)


_reg('jig_red_a', lambda d: _jig(d, 'marine', FACE['jig_r'], False), 990, pad=(320, 320))
_reg('jig_red_b', lambda d: _jig(d, 'marine', FACE['jig_r'], True), 1010, pad=(320, 320))
_reg('jig_blue_a', lambda d: _jig(d, 'us', FACE['jig_b'], False), 990, pad=(320, 320))
_reg('jig_blue_b', lambda d: _jig(d, 'us', FACE['jig_b'], True), 1010, pad=(320, 320))


# ---- Young RN officer (reacts in the cabin) ---------------------------------------
def _officer(d, which):
    H0 = 1010
    if which == 'a':
        e = F.expr('neutral', gaze=(0.3, 0.0), lid=0.3)
        arms = dict(near=(0.02, 0.05, 'relaxed', 0.0), far=(-0.02, 0.05, 'relaxed', 0.0))
    elif which == 'b':
        e = F.expr('shock')
        arms = dict(near=(1.4, 1.5, 'open', -0.4), far=(1.0, 1.6, 'open', -0.3))
    else:
        e = F.expr('joy', gaze=(0.1, -0.3))
        arms = dict(near=(2.2, 2.25, 'open', 0.6), far=(-0.1, 0.2, 'relaxed', 0.0))
    figure(d, 'officer', H0, 'navy', FACE['officer'], e, legs='stand', arms=arms)


_reg('officer_a', lambda d: _officer(d, 'a'), 1010, pad=(260, 320))
_reg('officer_b', lambda d: _officer(d, 'b'), 1010, pad=(260, 320))
_reg('officer_c', lambda d: _officer(d, 'c'), 1010, pad=(260, 320))


# ---- Kaiser Wilhelm I (cameo) ----------------------------------------------------------
def _kaiser(d, b=False):
    H0 = 1040
    k = H0 / 1000
    if not b:
        e = F.expr('neutral', brow_in=0.45, brow_out=-0.1, lid=0.45, smile=-0.25, gaze=(0.3, 0.1))
        arms = dict(near=(0.35, 1.35, 'fist', 0.4), far=(-0.25, 0.4, 'relaxed', 0.0))
        item = {}
    else:
        e = F.expr('smug')
        sh, el = 2.4, 0.5
        pts, a = chain((40 * k, -600 * k), [sh, el], [150 * k, 140 * k])
        w = pts[2]
        ang = np.arctan2(np.cos(a), np.sin(a))
        c = w + np.array([np.cos(ang), np.sin(ang)]) * 40 * k
        arms = dict(near=(sh, el, 'grip', 0.0), far=(-0.25, 0.4, 'relaxed', 0.0))
        item = {'near': ('under', lambda dd: stamp(dd, 'stamp', c + np.array([0, -10 * k]), size=96 * k))}

    def medals(dd):
        for j, (mx, my) in enumerate(((30, -540), (58, -530))):
            mx, my = mx * k, my * k
            star = []
            for t in range(16):
                rr = (16 if t % 2 == 0 else 7) * k
                star.append((mx + np.cos(t * np.pi / 8) * rr, my + np.sin(t * np.pi / 8) * rr))
            dd.fill(np.array(star), P.ochre, ('kaiser_medal', j), smooth=False, jitter=0.2)
            dd.ink(np.vstack([np.array(star), np.array(star)[:1]]), ('kaiser_medal_ink', j), w=1.2, smooth=False,
                   taper=(0.02, 0.02))
        dd.glint(30 * k, -544 * k, 7 * k, 'kaiser_medal_glint')
        # epaulette knot at the near shoulder
        ep = K.ellipse_pts(40 * k, -606 * k, 40 * k, 14 * k, -0.05, 14)
        dd.fill(ep, P.ochre, 'kaiser_ep')
        tex.dash_rows(dd, 'kaiser_ep_dash', ep, spacing=6, dash=5, ang=1.2, w=1.0, color=P.ochre_d)
        dd.outline(ep, 'kaiser_ep', w=2.0, breaks=2)
    item['mid'] = medals
    figure(d, 'kaiser', H0, 'prussian', FACE['kaiser'], e, legs='stand', arms=arms, item=item)


_reg('kaiser_a', lambda d: _kaiser(d, False), 1040, hat_extra=1.7, pad=(300, 340))
_reg('kaiser_b', lambda d: _kaiser(d, True), 1040, hat_extra=1.7, pad=(300, 340))
