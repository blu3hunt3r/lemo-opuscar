"""Jointed cut-out rig.

A character is a set of Parts (body, collar, head-per-expression, upper arms,
forearms, hands-per-pose, extras), each with its own pivot. A Pose holds joint
angles and the face state. draw_character() poses the joints, multiplies in the
world/camera matrix and draws every part with ONE affine transform.

Angles: an arm part is drawn hanging straight down from its pivot. Positive
angles swing it toward +x (forward, for a character facing right).
"""
import numpy as np
from .raster import Part, draw_image, T, R, S, scale_of, level_for, rasterize
from .draw import Draw
from . import face as F
from .hands import hand as draw_hand

PEN_LEVELS = [0.25, 0.35, 0.5, 0.7, 1.0, 1.4, 2.0, 2.8, 4.0]


def pen_for(S_screen):
    """Pen (design units per screen px) for a nominal on-screen scale, quantised."""
    target = 1.0 / max(S_screen, 1e-3)
    return min(PEN_LEVELS, key=lambda p: abs(np.log(p / target)))


class CharDef:
    def __init__(self, name, mod):
        self.name = name
        self.m = mod
        self._parts = {}

    # ------------------------------------------------ part factories (cached per key)
    def _part(self, key, build, box, pivot):
        if key not in self._parts:
            self._parts[key] = Part(key, build, box, pivot)
        return self._parts[key]

    def head_part(self, e):
        k = ('head',) + tuple(sorted((a, (tuple(b) if isinstance(b, (list, tuple)) else b)) for a, b in e.items()))
        m = self.m

        def build(pen, e=dict(e)):
            d = Draw(f'{self.name}/head', pen=pen, lod=2 if pen <= 1.05 else 1)
            m.head(d, e)
            return d
        return self._part(k, build, m.HEAD_BOX, m.HEAD_PIVOT)

    def simple_part(self, which, fn, box, pivot, *args):
        k = (which,) + tuple(args)

        def build(pen):
            d = Draw(f'{self.name}/{which}', pen=pen, lod=2 if pen <= 1.05 else 1)
            fn(d, *args)
            return d
        return self._part(k, build, box, pivot)

    def hand_part(self, side, pose, lit, grip=None):
        m = self.m
        U = m.HAND_U
        k = ('hand', side, pose, lit, grip)

        def build(pen):
            d = Draw(f'{self.name}/hand_{side}', pen=pen, lod=2 if pen <= 1.05 else 1)
            gfn = None
            if grip is not None and hasattr(m, 'grip_' + grip):
                gfn = lambda dd: getattr(m, 'grip_' + grip)(dd, U)
            extra = {}
            if hasattr(m, 'RING') and side == m.RING[0]:
                extra['ring'] = m.RING[1]
            draw_hand(d, f'hand_{side}_{pose}', pose, U=U, lit=lit, grip_obj=gfn,
                      back=(pose != 'offer'), skin=m.SKIN if hasattr(m, 'SKIN') else None, **extra)
            if hasattr(m, 'cuff'):
                m.cuff(d, side)
            return d
        box = (-0.45 * U, -0.8 * U, 1.25 * U, 0.8 * U)
        if grip is not None and hasattr(m, 'GRIP_BOX') and grip in m.GRIP_BOX:
            box = m.GRIP_BOX[grip]
        return self._part(k, build, box, (0, 0))


class Pose(dict):
    """Joint angles in radians + face state. Missing keys fall back to defaults."""
    DEFAULT = dict(x=0.0, y=0.0, lean=0.0, sy=1.0, sx=1.0,
                   head=0.0, head_dx=0.0, head_dy=0.0,
                   n_sh=0.15, n_el=-0.25, n_wr=0.0, n_hand='relaxed', n_grip=None,
                   f_sh=-0.1, f_el=-0.2, f_wr=0.0, f_hand='relaxed', f_grip=None,
                   n_sh_lift=0.0, f_sh_lift=0.0,
                   expr='neutral', face=None)

    def get(self, k, default=None):
        if k in self:
            return self[k]
        return self.DEFAULT.get(k, default)


def draw_character(frame, cd, pose, M, pen, flip=False, extras_back=(), extras_front=(), held=None):
    """M: character root (feet, design units) -> frame pixels.
    held: optional dict side -> (part, local_M) drawn attached to that hand."""
    m = cd.m
    if flip:
        M = M @ S(-1, 1)
    g = pose.get
    root = M @ T(g('x'), g('y'))
    # lean about the hips, breathe in y from the feet
    hip = np.array(m.HIP, float)
    body = root @ T(*hip) @ R(g('lean')) @ T(*-hip) @ S(g('sx'), g('sy'))

    def place(part, Mpart, which=None):
        Sx = scale_of(Mpart)
        img, z = part.image(Sx, pen)
        x0, y0 = part.box[0], part.box[1]
        draw_image(frame, img, Mpart @ T(x0, y0) @ S(1.0 / z))

    def arm_chain(side):
        p = 'n' if side == 'near' else 'f'
        sh = np.array(m.SH_NEAR if side == 'near' else m.SH_FAR, float)
        lift = g(p + '_sh_lift')
        Ms = body @ T(sh[0], sh[1] - lift * 12) @ R(-g(p + '_sh'))
        Me = Ms @ T(0, m.LU) @ R(-g(p + '_el'))
        Mw = Me @ T(0, m.LL) @ R(np.pi / 2 - g(p + '_wr'))
        return Ms, Me, Mw

    def draw_arm(side):
        p = 'n' if side == 'near' else 'f'
        Ms, Me, Mw = arm_chain(side)
        lit = (side == 'near')
        up = cd.simple_part('arm_u_' + side, m.arm_u, m.ARM_U_BOX, (0, 0), side)
        lo = cd.simple_part('arm_l_' + side, m.arm_l, m.ARM_L_BOX, (0, 0), side)
        hp = cd.hand_part(side, g(p + '_hand'), lit, g(p + '_grip'))
        place(up, Ms)
        place(lo, Me)
        under = held and side in held and len(held[side]) > 2 and held[side][2] == 'under'
        if under:
            place(held[side][0], Mw @ held[side][1])
        place(hp, Mw)
        if held and side in held and not under:
            place(held[side][0], Mw @ held[side][1])

    for ex in extras_back:
        ex(frame, body, place)
    draw_arm('far')
    place(cd.simple_part('body', m.body, m.BODY_BOX, (0, 0)), body)
    neck = np.array(m.NECK, float)
    Mh = body @ T(neck[0] + g('head_dx'), neck[1] + g('head_dy')) @ R(g('head'))
    e = g('face') or F.expr(g('expr'))
    hp = cd.head_part(e)
    place(hp, Mh @ T(-hp.pivot[0], -hp.pivot[1]))
    if hasattr(m, 'collar'):
        place(cd.simple_part('collar', m.collar, m.BODY_BOX, (0, 0)), body)
    draw_arm('near')
    if hasattr(m, 'shoulder_near'):
        sh = np.array(m.SH_NEAR, float)
        place(cd.simple_part('shoulder', m.shoulder_near, m.SHOULDER_BOX, (0, 0)),
              body @ T(sh[0], sh[1] - g('n_sh_lift') * 12))
    for ex in extras_front:
        ex(frame, body, place)
    return dict(body=body, head=Mh)


def head_box_screen(cd, pose, M, flip=False):
    """Screen-space bbox of the head (for keeping captions off faces)."""
    m = cd.m
    if flip:
        M = M @ S(-1, 1)
    g = pose.get
    root = M @ T(g('x'), g('y'))
    hip = np.array(m.HIP, float)
    body = root @ T(*hip) @ R(g('lean')) @ T(*-hip) @ S(g('sx'), g('sy'))
    neck = np.array(m.NECK, float)
    Mh = body @ T(neck[0] + g('head_dx'), neck[1] + g('head_dy')) @ R(g('head'))
    x0, y0, x1, y1 = m.HEAD_BOX
    px, py = m.HEAD_PIVOT
    pts = Mh @ np.array([[x0 - px, x1 - px, x0 - px, x1 - px], [y0 - py, y0 - py, y1 - py, y1 - py], [1, 1, 1, 1]])
    return pts[0].min(), pts[1].min(), pts[0].max(), pts[1].max()
