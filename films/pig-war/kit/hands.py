"""Hands: padded finger joints, knuckle bumps, tiny crease marks, short dark nails
that stop before the fingertip. One hand lit, one shaded.

Local space: wrist at (0, 0), the hand points along +x, the thumb is on the -y side
(top of the image for a hand pointing right). Units: U = wrist-to-middle-fingertip.
"""
import numpy as np
from . import ink as K
from .ink import INK, FINE
from .palette import P

# finger proportions (fractions of U): base y offset along the knuckle line, segment lengths, width
FINGERS = {
    'index':  dict(base=(0.50, -0.19), seg=(0.17, 0.115, 0.10), w=0.138),
    'middle': dict(base=(0.53, -0.055), seg=(0.185, 0.125, 0.105), w=0.145),
    'ring':   dict(base=(0.51, 0.08), seg=(0.17, 0.115, 0.10), w=0.135),
    'pinky':  dict(base=(0.46, 0.19), seg=(0.13, 0.09, 0.085), w=0.118),
}
ORDER_BACK_TO_FRONT = ['pinky', 'ring', 'middle', 'index']

POSES = {
    #          per finger (spread angle, curl1, curl2, curl3); thumb (angle, curl1, curl2)
    'relaxed': dict(f={'index': (-0.12, 0.12, 0.2, 0.12), 'middle': (-0.03, 0.16, 0.24, 0.14),
                       'ring': (0.07, 0.2, 0.28, 0.16), 'pinky': (0.17, 0.26, 0.3, 0.18)},
                    thumb=(-0.62, 0.2, 0.25)),
    'fist':    dict(f={'index': (0.0, 1.4, 1.5, 1.0), 'middle': (0.0, 1.4, 1.5, 1.0),
                       'ring': (0.0, 1.4, 1.5, 1.0), 'pinky': (0.0, 1.4, 1.5, 1.0)},
                    thumb=(-0.05, 0.55, 0.45)),
    'grip':    dict(f={'index': (0.0, 1.4, 1.5, 1.0), 'middle': (0.0, 1.4, 1.5, 1.0),
                       'ring': (0.0, 1.4, 1.5, 1.0), 'pinky': (0.0, 1.4, 1.5, 1.0)},
                    thumb=(-0.25, 0.45, 0.35)),
    'open':    dict(f={'index': (-0.32, 0.02, 0.04, 0.02), 'middle': (-0.08, 0.0, 0.03, 0.02),
                       'ring': (0.14, 0.02, 0.04, 0.03), 'pinky': (0.38, 0.05, 0.06, 0.04)},
                    thumb=(-0.85, 0.0, 0.08)),
    'point':   dict(f={'index': (-0.06, 0.0, 0.02, 0.0), 'middle': (0.0, 1.35, 1.5, 1.0),
                       'ring': (0.05, 1.4, 1.55, 1.0), 'pinky': (0.1, 1.45, 1.55, 1.0)},
                    thumb=(-0.35, 0.55, 0.7)),
    'offer':   dict(f={'index': (-0.18, 0.12, 0.15, 0.1), 'middle': (-0.05, 0.15, 0.18, 0.12),
                       'ring': (0.08, 0.2, 0.22, 0.14), 'pinky': (0.22, 0.26, 0.24, 0.15)},
                    thumb=(-0.8, 0.05, 0.1), palm=True),
    'pinch':   dict(f={'index': (-0.2, 0.55, 0.75, 0.4), 'middle': (-0.02, 0.75, 0.9, 0.55),
                       'ring': (0.08, 0.95, 1.05, 0.6), 'pinky': (0.18, 1.05, 1.1, 0.6)},
                    thumb=(-0.42, 0.15, 0.2)),
    'claw':    dict(f={'index': (-0.28, 0.45, 0.85, 0.7), 'middle': (-0.07, 0.5, 0.9, 0.7),
                       'ring': (0.12, 0.5, 0.9, 0.7), 'pinky': (0.32, 0.55, 0.9, 0.7)},
                    thumb=(-1.0, 0.4, 0.6)),
}


def _chain(base, ang, segs, curls, U):
    pts = [np.array(base, float) * U]
    a = ang
    for L, c in zip(segs, curls):
        a += c
        pts.append(pts[-1] + np.array([np.cos(a), np.sin(a)]) * L * U)
    return np.array(pts)


def _finger_poly(J, w, U, pad=0.2):
    """Outline of a finger along joint chain J with padded joints and a round tip."""
    side_a, side_b = [], []
    n = len(J)
    for i in range(n - 1):
        p, q = J[i], J[i + 1]
        dv = (q - p) / max(np.hypot(*(q - p)), 1e-9)
        nv = np.array([-dv[1], dv[0]])
        taper = 1 - 0.12 * i
        ww = w * U * taper / 2
        for t, bulge in ((0.0, 1 + pad), (0.5, 0.9), (1.0, 1 + pad * 0.85)):
            c = p + (q - p) * t
            side_a.append(c + nv * ww * bulge)
            side_b.append(c - nv * ww * bulge)
    # round tip
    p, q = J[-2], J[-1]
    dv = (q - p) / max(np.hypot(*(q - p)), 1e-9)
    nv = np.array([-dv[1], dv[0]])
    ww = w * U * (1 - 0.12 * (n - 2)) / 2
    tip = [q + (nv * np.cos(t) + dv * np.sin(t)) * ww for t in np.linspace(0, np.pi, 7)[1:-1]]
    return np.array(side_a + tip[::-1] + side_b[::-1]), side_a, side_b


def hand(d, key, pose='relaxed', U=100.0, lit=True, ring=None, sleeve=None, cuff=None,
         skin=None, skin_d=None, skin_l=None, w=3.2, grip_obj=None, back=True):
    """Draw a hand. `grip_obj(d)` is called between fingers and palm for held props.
    back=True shows the back of the hand (nails visible); offer shows the palm."""
    skin = skin or P.skin
    skin_d = skin_d or P.skin_d
    skin_l = skin_l or P.skin_l
    base_col = skin if lit else skin_d
    hi_col = skin_l if lit else skin
    cfg = POSES[pose]
    palm_side = cfg.get('palm', False)
    # palm: wrist to knuckle line
    palm = np.array([(-0.02, -0.17), (0.18, -0.24), (0.42, -0.25), (0.55, -0.18), (0.56, 0.02),
                     (0.52, 0.2), (0.42, 0.27), (0.2, 0.24), (0.02, 0.17)]) * U
    chains = {}
    for name in ORDER_BACK_TO_FRONT:
        f = FINGERS[name]
        a, c1, c2, c3 = cfg['f'][name]
        chains[name] = _chain(f['base'], a, f['seg'], (0.0, c1, c2 + 0.0)[:1] + (c1, c2, c3)[1:] if False else (c1, c2, c3), U)
        chains[name] = _chain(f['base'], a + c1 * 0.0, f['seg'], (c1, c2, c3), U)
    # thumb
    ta, tc1, tc2 = cfg['thumb']
    thumb = _chain((0.16, -0.17), ta, (0.17, 0.135), (tc1, tc2), U)
    # fingers back to front (curled fingers tuck behind the palm)
    curled = {n: cfg['f'][n][1] + cfg['f'][n][2] > 1.6 for n in ORDER_BACK_TO_FRONT}
    front = [n for n in ORDER_BACK_TO_FRONT if not curled[n]]
    d.fill(palm, base_col, (key, 'palm'))
    if grip_obj:
        grip_obj(d)
    for name in [n for n in ['index', 'middle', 'ring', 'pinky'] if curled[n]]:
        _roll(d, (key, 'roll', name), FINGERS[name], U, base_col, hi_col, w, lit)
    for name in front:
        _draw_finger(d, (key, name), chains[name], FINGERS[name]['w'], U, base_col, hi_col, w, back, lit,
                     ring=(ring if name == 'ring' else None))
    # palm ink (top and bottom edges, knuckle bumps on top), wrist left open
    d.ink(palm[0:4], (key, 'palm_top'), w=w, taper=(0.5, 0.3))
    d.ink(palm[5:9], (key, 'palm_bot'), w=w, taper=(0.3, 0.6))
    if back:
        for k, name in enumerate(['index', 'middle', 'ring', 'pinky']):
            b = np.array(FINGERS[name]['base']) * U
            d.fine([b + np.array([-0.07, -0.035]) * U, b + np.array([-0.035, 0.0]) * U,
                    b + np.array([-0.07, 0.035]) * U], (key, 'knuckle', k), w=1.4)
            if lit and d.lod >= 1:
                d.ink([b + np.array([-0.075, -0.025]) * U, b + np.array([-0.06, 0.012]) * U], (key, 'kh', k),
                      w=1.8, color=hi_col, taper=(0.5, 0.5))
        # tendons on the back of the hand
        for k, yy in enumerate((-0.12, 0.0, 0.12)):
            d.fine([(0.12 * U, yy * U * 0.6), (0.38 * U, yy * U)], (key, 'tendon', k), w=1.1, alpha=0.45)
    else:
        # palm creases
        d.fine([(0.12 * U, -0.1 * U), (0.3 * U, -0.02 * U), (0.48 * U, -0.06 * U)], (key, 'crease1'), w=1.4)
        d.fine([(0.18 * U, 0.08 * U), (0.36 * U, 0.1 * U), (0.5 * U, 0.06 * U)], (key, 'crease2'), w=1.3)
        d.fine([(0.1 * U, -0.14 * U), (0.16 * U, 0.04 * U), (0.12 * U, 0.16 * U)], (key, 'crease3'), w=1.3)
    _draw_finger(d, (key, 'thumb'), thumb, 0.16, U, base_col, hi_col, w, back, lit, thumb=True)
    if cuff:
        cuff(d)


def _roll(d, key, f, U, base_col, hi_col, w, lit):
    """A fully curled finger seen from the back: a rounded lump under the knuckle,
    the middle phalanx folded down with a short nail peeking out."""
    bx, by = np.array(f['base']) * U
    fw = f['w'] * U
    roll = np.array([(bx - 0.02 * U, by - fw * 0.55), (bx + 0.1 * U, by - fw * 0.6), (bx + 0.155 * U, by - fw * 0.1),
                     (bx + 0.15 * U, by + fw * 0.45), (bx + 0.06 * U, by + fw * 0.62), (bx - 0.03 * U, by + fw * 0.5)])
    d.fill(roll, base_col, (key, 'fill'), jitter=0.25)
    d.ink(roll[1:5], (key, 'ink'), w=w * 0.9, taper=(0.45, 0.45))
    if d.lod >= 1:
        nail = K.ellipse_pts(bx + 0.085 * U, by + fw * 0.25, 0.028 * U, fw * 0.2, 0.2, 8)
        d.fill(nail, '#3a120c', (key, 'nail'), alpha=0.85, jitter=0.1)
        d.fine([(bx + 0.02 * U, by - fw * 0.2), (bx + 0.05 * U, by + fw * 0.05)], (key, 'crease'), w=1.1)
        if lit:
            d.ink([(bx + 0.02 * U, by - fw * 0.42), (bx + 0.1 * U, by - fw * 0.38)], (key, 'hl'), w=2.0,
                  color=hi_col, taper=(0.5, 0.5))


def _draw_finger(d, key, J, wf, U, base_col, hi_col, w, back, lit, ring=None, thumb=False):
    poly, sa, sb = _finger_poly(J, wf, U)
    d.fill(poly, base_col, (key, 'fill'), jitter=0.25, step=1.5)
    # lit pad highlight along one side
    if lit and d.lod >= 1:
        hl = np.array(sa[1:-1])
        if len(hl) > 2:
            d.ink(hl - (np.array(sa[1:-1]) - np.array(sb[1:-1])) * 0.22, (key, 'hl'), w=2.2, color=hi_col,
                  taper=(0.5, 0.5), wobble=0.1)
    # outline: one stroke down one side, round the tip, back up the other
    d.ink(poly, (key, 'ink'), w=w, taper=(0.55, 0.55))
    # crease marks at joints
    if d.lod >= 1:
        for i in range(1, len(J) - 1):
            p = J[i]
            q = J[i + 1]
            dv = (q - p) / max(np.hypot(*(q - p)), 1e-9)
            nv = np.array([-dv[1], dv[0]])
            ww = wf * U * 0.28
            for k in range(2 if back else 1):
                c = p + dv * (k * 0.025 * U - 0.01 * U)
                d.fine([c + nv * ww, c - nv * ww * 0.6], (key, 'cr', i, k), w=1.1)
    # nail: short and dark, stopping before the tip
    if back and d.lod >= 1:
        p, q = J[-2], J[-1]
        dv = (q - p) / max(np.hypot(*(q - p)), 1e-9)
        nv = np.array([-dv[1], dv[0]])
        L = np.hypot(*(q - p))
        nw = wf * U * (0.26 if not thumb else 0.3)
        a = p + dv * L * 0.3
        b = p + dv * L * 0.68
        nail = np.array([a + nv * nw * 0.8, b + nv * nw * 0.95, b + dv * L * 0.04, b - nv * nw * 0.95, a - nv * nw * 0.8])
        d.fill(nail, '#3a120c', (key, 'nail'), alpha=0.88, jitter=0.15, step=1.2)
        d.fine([b + nv * nw * 0.6, b - nv * nw * 0.6], (key, 'nailtip'), w=0.9, color=P.cream, alpha=0.6)
    if ring:
        p, q = J[0], J[1]
        dv = (q - p) / max(np.hypot(*(q - p)), 1e-9)
        nv = np.array([-dv[1], dv[0]])
        c = p + dv * np.hypot(*(q - p)) * 0.55
        band = np.array([c + nv * wf * U * 0.55 - dv * 0.022 * U, c + nv * wf * U * 0.55 + dv * 0.022 * U,
                         c - nv * wf * U * 0.55 + dv * 0.022 * U, c - nv * wf * U * 0.55 - dv * 0.022 * U])
        d.fill(band, ring, (key, 'ring'), jitter=0.1, smooth=False)
        d.ink(np.vstack([band, band[:1]]), (key, 'ringink'), w=1.4, smooth=False, taper=(0.1, 0.1))
        d.glint(*(c + nv * wf * U * 0.25), 0.03 * U, (key, 'ringglint'))


def _fist(d, key, U, lit, ring, base_col, hi_col, w, grip=False, grip_obj=None):
    """A fist seen from the back-side: a rounded block, four rolled fingers stacked
    under the knuckle ridge, the thumb wrapped across."""
    block = np.array([(-0.02, -0.18), (0.2, -0.25), (0.44, -0.26), (0.58, -0.2), (0.64, -0.05),
                      (0.63, 0.12), (0.55, 0.24), (0.3, 0.26), (0.05, 0.19)]) * U
    if grip and grip_obj:
        grip_obj(d)
    d.fill(block, base_col, (key, 'block'))
    # rolled fingers: four rounded bumps on the front face
    for k in range(4):
        y0 = (-0.21 + k * 0.115) * U
        roll = np.array([(0.4 * U, y0), (0.6 * U, y0 - 0.01 * U), (0.68 * U, y0 + 0.05 * U),
                         (0.6 * U, y0 + 0.11 * U), (0.4 * U, y0 + 0.11 * U)])
        d.fill(roll, base_col, (key, 'roll', k), jitter=0.25)
        d.ink(roll[1:], (key, 'rollink', k), w=w * 0.85, taper=(0.4, 0.6))
        # nail peeking at the end of each rolled finger, short and dark
        if d.lod >= 1:
            nx = 0.47 * U
            nail = K.ellipse_pts(nx, y0 + 0.055 * U, 0.03 * U, 0.024 * U, 0, 8)
            d.fill(nail, '#3a120c', (key, 'nail', k), alpha=0.85, jitter=0.1)
        if k > 0:
            d.fine([(0.44 * U, y0 + 0.002 * U), (0.56 * U, y0 - 0.004 * U)], (key, 'sep', k), w=1.2)
        if ring and k == 2:
            d.fill(np.array([(0.33 * U, y0 + 0.01 * U), (0.37 * U, y0 + 0.01 * U), (0.37 * U, y0 + 0.1 * U),
                             (0.33 * U, y0 + 0.1 * U)]), ring, (key, 'ring'), smooth=False)
    # knuckle ridge bumps on top
    top = np.array([(0.0, -0.18), (0.2, -0.25), (0.33, -0.27), (0.4, -0.24), (0.47, -0.275), (0.54, -0.24),
                    (0.6, -0.2)]) * U
    d.ink(top, (key, 'top'), w=w, taper=(0.5, 0.3))
    d.ink(block[5:9], (key, 'bot'), w=w, taper=(0.3, 0.6))
    for k in range(4):
        d.fine([(0.33 * U + k * 0.0 * U, (-0.24 + k * 0.1) * U), (0.36 * U, (-0.2 + k * 0.1) * U)],
               (key, 'kn', k), w=1.2)
    if lit and d.lod >= 1:
        d.fill(K.ellipse_pts(0.42 * U, -0.21 * U, 0.06 * U, 0.025 * U, 0.1, 10), hi_col, (key, 'hl'))
    # thumb wrapped across the front
    th = np.array([(0.18 * U, -0.2 * U), (0.36 * U, -0.12 * U), (0.52 * U, -0.06 * U), (0.6 * U, -0.02 * U),
                   (0.56 * U, 0.04 * U), (0.38 * U, -0.0 * U), (0.2 * U, -0.06 * U)])
    d.fill(th, base_col, (key, 'thumb'))
    d.ink(th[:5], (key, 'thumbink'), w=w * 0.9, taper=(0.4, 0.4))
    if d.lod >= 1:
        nail = np.array([(0.5 * U, -0.065 * U), (0.565 * U, -0.035 * U), (0.555 * U, 0.0), (0.495 * U, -0.02 * U)])
        d.fill(nail, '#3a120c', (key, 'thumbnail'), alpha=0.85, jitter=0.1)
