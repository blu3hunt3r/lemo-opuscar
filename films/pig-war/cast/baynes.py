"""REAR ADMIRAL ROBERT LAMBERT BAYNES (62), Royal Navy.

Silhouette: round, low and wide, with a black bicorne worn fore-and-aft (a long
crescent). Memorable feature: the huge pale mutton-chop whiskers. A bald shiny
dome, a bulbous ruddy nose, heavy jowls and a second chin, stacked bags under
small calm hooded eyes, small round spectacles perched low on the nose.
Faces right (3/4). Head origin = neck base; root = feet centre; y grows down.
e['hat'] (default True) can be set False for indoor shots (the dome shows).
"""
import numpy as np
from kit import ink as K
from kit import tex, face as F
from kit.palette import P
from kit.ink import INK, FINE

NAME = 'baynes'
HEAD_BOX = (-240, -470, 250, 40)
HEAD_PIVOT = (0, -40)


def _calm(e):
    """Baynes's lids sit lower by default: calm, hooded."""
    e = dict(e)
    if not e.get('blink'):
        e['lid'] = min(0.92, e['lid'] + 0.13)
    return e


def head(d, e):
    e = _calm(e)
    hat = e.get('hat', True)
    jaw = F.jaw_for(e, hinge=(-40, -172), mouth_y=-124, chin_y=-62, max_deg=15)

    # ------------------------------------------------------------ far whisker (peeks out behind the cheek)
    far_chop = jaw(np.array([(96, -196), (116, -184), (132, -156), (134, -120), (122, -92), (106, -86),
                             (102, -120), (100, -168)]), 0.85)
    tex.barbed(d, 'far_chop', far_chop, P.lilac, spike=8, every=7, ink_w=1.6, jitter=0.8)
    # ------------------------------------------------------------ neck (mostly under the collar)
    neck = np.array([(-70, 6), (-78, -40), (-40, -70), (40, -70), (62, -30), (56, 6)])
    d.fill(neck, P.skin_d, 'neck')
    d.fine([(-20, -10), (10, -6), (40, -14)], 'neck_fold', w=1.6)
    # ------------------------------------------------------------ head shape
    upper_front = np.array([(-30, -332), (40, -328), (78, -302), (92, -264), (88, -238), (100, -198),
                            (108, -152), (110, -128)])
    lower = jaw(np.array([(108, -102), (94, -72), (62, -54), (20, -44), (-30, -48), (-82, -68), (-114, -108)]))
    back = np.array([(-124, -160), (-120, -222), (-98, -282), (-64, -320)])
    head_pts = np.vstack([upper_front, lower, back])
    d.fill(head_pts, P.skin, 'head')
    d.begin_clip(head_pts, 'head_clip', jitter=0.0)
    # far/back side in shadow, a hard diagonal edge
    tex.hard_shadow(d, 'back_sh', head_pts, (-60, -360), (-10, -30), (-300, -200), P.skin_d)
    # under the chin and the second chin
    d.fill(jaw(np.array([(-80, -78), (0, -66), (70, -66), (110, -80), (110, -20), (-80, -20)])), P.skin_d, 'chin_sh')
    # cheek in the shade of the nose, a small cast shadow
    d.fill(np.array([(70, -150), (104, -146), (110, -126), (78, -128)]), P.skin_d, 'nose_cast', alpha=0.9)
    if hat:
        # the hat brim throws a hard band across the forehead
        tex.hard_shadow(d, 'hat_sh', head_pts, (-160, -296), (160, -310), (0, -500), P.skin_d)
    # the bald dome catches the light: one highlight shape
    if hat:
        d.fill(np.array([(6, -298), (50, -300), (64, -290), (24, -286)]), P.skin_l, 'dome_hl')
    else:
        d.fill(np.array([(-36, -322), (10, -330), (44, -322), (30, -306), (-20, -306)]), P.skin_l, 'dome_hl')
    # cheekbone and chin highlights
    d.fill(np.array([(52, -200), (78, -204), (82, -190), (60, -186)]), P.skin_l, 'cheek_hl')
    d.fill(jaw(np.array([(78, -96), (98, -98), (100, -86), (84, -82)])), P.skin_l, 'chin_hl')
    d.end()
    tex.pores(d, 'cheek_pores', np.array([(40, -214), (96, -214), (100, -160), (50, -150)]), 18)
    # ------------------------------------------------------------ ear
    ear = np.array([(-60, -246), (-92, -256), (-112, -232), (-108, -196), (-86, -180), (-66, -192)])
    d.fill(ear, P.skin, 'ear')
    d.fill(np.array([(-74, -238), (-98, -240), (-100, -210), (-84, -200)]), P.skin_d, 'ear_in')
    d.outline(ear, 'ear', w=3.2, breaks=2)
    d.ink([(-82, -234), (-98, -226), (-96, -206)], 'ear_fold', w=1.8, taper=(0.5, 0.6))
    # ------------------------------------------------------------ head outline
    d.ink(np.vstack([back[::-1][:-1], upper_front[:3]]) if False else
          np.array([(-120, -222), (-98, -282), (-64, -320), (-30, -332), (40, -328), (78, -302)]),
          'ink_dome', w=4.2, taper=(0.3, 0.3))
    d.ink(upper_front[2:5], 'ink_brow', w=3.4, taper=(0.4, 0.4))
    d.ink(np.vstack([upper_front[5:], lower[:4]]), 'ink_front', w=4.0, taper=(0.4, 0.3))
    d.ink(lower[3:], 'ink_jowl', w=3.8, taper=(0.2, 0.5))
    # ------------------------------------------------------------ wrinkles that follow the skull
    for k, yy in enumerate((-276, -288)):
        d.fine([(2, yy + 4), (36, yy - 3), (72, yy + 4)], ('forehead', k), w=1.6)
    d.fine([(-24, -270), (-4, -276)], 'forehead_side', w=1.3)
    # nose to jowl folds (heavy) and the jowl edge
    d.fine(jaw(np.array([(84, -160), (62, -140), (44, -112), (40, -84)]), 0.5), 'naso', w=2.2)
    d.fine(jaw(np.array([(46, -104), (34, -84), (20, -70)]), 0.8), 'jowl_line', w=1.7)
    # second chin, two arcs
    d.fine(jaw(np.array([(26, -58), (60, -62), (92, -74)])), 'chin2', w=1.8)
    d.fine(jaw(np.array([(30, -46), (62, -50), (86, -58)])), 'chin3', w=1.4)
    # ------------------------------------------------------------ eyes, small and crowded to the middle
    F.eye(d, 'eye_near', (22, -230), 21, 12.5, e, tilt=-0.04, lash_w=4.6, bags=3, crow=3, outer_sign=-1)
    F.eye(d, 'eye_far', (78, -234), 9.5, 10.5, e, tilt=0.05, lash_w=3.6, bags=1, far=True, outer_sign=1,
          lash_ticks=2)
    # bushy white brows (pale, barbed)
    F.brow(d, 'brow_near', inner=(52, -258), outer=(-16, -266), thick=17, e=e, color=P.cream, spike=6,
           ink_w=1.4)
    F.brow(d, 'brow_far', inner=(70, -262), outer=(100, -252), thick=12, e=e, color=P.cream, spike=4.5,
           mid_lift=0.15, ink_w=1.2)
    # ------------------------------------------------------------ mouth (clean upper lip, so it reads)
    F.mouth(d, 'mouth', (48, -126), (106, -128), e, jaw, w=3.6, teeth_n=8, max_open=1.0)
    # ------------------------------------------------------------ near mutton-chop: huge, pale, fluffy
    near_chop = jaw(np.array([(-62, -262), (-40, -248), (-26, -220), (-6, -188), (20, -160), (36, -134),
                              (34, -104), (12, -82), (-30, -70), (-86, -78), (-138, -108), (-160, -150),
                              (-154, -198), (-132, -234), (-98, -258)]), 0.85)
    d.ink([(22, -202), (-10, -206), (-40, -210)], 'temple', w=1.5, taper=(0.1, 0.6))
    B = tex.barbed(d, 'near_chop', near_chop, P.cream, spike=10, every=8, ink_w=1.8, jitter=0.9)
    d.begin_clip(B, 'chop_clip', jitter=0.0, smooth=False)
    tex.hard_shadow(d, 'chop_sh', B, (-170, -170), (40, -60), (-200, 0), P.lilac)
    d.end()
    tex.ticks(d, 'chop_strands', near_chop[2:12], 26, length=13, ang=1.75, ang_jit=0.35, w=1.3,
              color=P.lilac_d, alpha=0.9, curve=0.3)
    # ------------------------------------------------------------ spectacles: far lens behind the nose
    far_lens = K.ellipse_pts(102, -204, 6.5, 13, 0.08, 18)
    d.fill(far_lens, P.lilac, 'far_lens', alpha=0.35)
    d.ink(np.vstack([far_lens, far_lens[:1]]), 'far_rim', w=1.8, smooth=False, taper=(0.05, 0.05))
    # ------------------------------------------------------------ the bulbous ruddy nose
    flare = e['nostril']
    nose = np.array([(70, -246), (90, -228), (104, -206), (120, -192), (138, -182), (150, -164), (146, -142),
                     (128, -133), (110, -137), (96, -144 + 2 * flare), (82, -156 - 2 * flare), (76, -184),
                     (72, -216)])
    d.fill(nose, P.skin, 'nose')
    d.begin_clip(nose, 'nose_clip', jitter=0.0)
    d.fill(K.ellipse_pts(132, -160, 26, 24, 0, 18), P.skin_d, 'nose_ruddy')
    d.fill(np.array([(80, -150), (160, -150), (160, -120), (80, -120)]), P.red_d, 'nose_under', alpha=0.45)
    d.fill(np.array([(84, -236), (104, -212), (98, -206), (80, -226)]), P.skin_l, 'nose_bridge_hl')
    d.fill(K.ellipse_pts(138, -174, 9, 6, -0.4, 10), P.skin_l, 'nose_hl')
    d.end()
    d.ink(nose[:8], 'nose_ink_top', w=4.0, taper=(0.4, 0.2))
    d.ink(nose[7:12], 'nose_ink_bot', w=3.2, taper=(0.2, 0.5))
    F.nostril(d, 'nostril', (116, -142), 5.5, 3.2, flare, tilt=0.1)
    tex.pores(d, 'nose_pores', np.array([(112, -190), (146, -170), (142, -146), (114, -150)]), 16, rad=1.1)
    # ------------------------------------------------------------ spectacles: near lens, bridge, arm
    near_lens = K.ellipse_pts(38, -200, 16, 14, 0.0, 20)
    d.fill(near_lens, P.lilac, 'near_lens', alpha=0.38)
    d.fill(np.array([(28, -208), (40, -211), (34, -202), (26, -200)]), P.cream, 'lens_glint', alpha=0.85)
    d.ink(np.vstack([near_lens, near_lens[:1]]), 'near_rim', w=2.2, smooth=False, taper=(0.05, 0.05))
    d.ink([(54, -204), (72, -214), (96, -210)], 'bridge', w=2.0, taper=(0.1, 0.1))
    # ------------------------------------------------------------ bicorne, worn fore-and-aft
    if hat:
        _bicorne(d)


def _bicorne(d):
    top = np.array([(-190, -340), (-140, -386), (-70, -424), (6, -440), (84, -428), (150, -394), (196, -348)])
    bottom = np.array([(196, -348), (140, -332), (80, -318), (0, -312), (-80, -316), (-140, -324), (-190, -340)])
    hat = np.vstack([top, bottom[1:-1]])
    d.fill(hat, P.ink, 'hat')
    d.begin_clip(hat, 'hat_clip', jitter=0.0)
    # lit sheen on the near face of the hat
    d.fill(np.array([(-50, -404), (60, -420), (136, -388), (108, -372), (20, -386), (-60, -376)]), P.cobalt_dd,
           'hat_sheen', alpha=0.95)
    d.end()
    # gold lace binding along the top edge
    inner = K.offset_open(top, 12)
    lace = np.vstack([K.catmull_rom(top), inner[::-1]])
    d.fill(lace, P.ochre, 'lace', jitter=0.3)
    tex.dash_rows(d, 'lace_dash', lace, spacing=7, dash=5, ang=1.3, w=1.1, color=P.ochre_d, alpha=0.8)
    d.outline(hat, 'hat', w=4.2, breaks=2)
    # cockade: black rosette, gold loop and button
    cx, cy = 60, -366
    ros = K.ellipse_pts(cx, cy, 30, 34, 0.1, 22)
    tex.barbed(d, 'cockade', ros, P.ink, spike=5, every=6, ink_w=0, jitter=0.4)
    for k, rr in enumerate((22, 13)):
        ring = K.ellipse_pts(cx, cy, rr, rr * 1.1, 0.1, 16)
        d.ink(np.vstack([ring, ring[:1]]), ('cockade_ring', k), w=1.4, color=P.cobalt_d, smooth=False,
              taper=(0.05, 0.05))
    loop = np.array([(cx - 7, cy - 56), (cx + 7, cy - 56), (cx + 8, cy + 6), (cx - 8, cy + 6)])
    d.fill(loop, P.ochre, 'loop', smooth=False)
    d.ink(loop[[0, 3]], 'loop_l', w=1.6, smooth=False)
    d.ink(loop[[1, 2]], 'loop_r', w=1.6, smooth=False)
    d.fill(K.ellipse_pts(cx, cy + 2, 9, 9, 0, 12), P.ochre, 'button')
    d.ink(np.vstack([K.ellipse_pts(cx, cy + 2, 9, 9, 0, 12)] * 1), 'button_ink', w=1.5, closed=True)
    d.glint(cx + 3, cy - 1, 5, 'button_glint')
    # bullion tassels at both points
    for k, (tx, ty, a) in enumerate(((196, -348, 0.5), (-190, -340, np.pi - 0.5))):
        for j in range(5):
            aa = a + (j - 2) * 0.18
            p0 = np.array([tx, ty])
            d.ink([p0, p0 + np.array([np.cos(aa), np.sin(aa)]) * 22], ('tassel', k, j), w=2.0, color=P.ochre,
                  taper=(0.1, 0.7))
        d.dot(tx, ty, 6, P.ochre_d, ('tassel_knot', k))


# ====================================================================== body rig
HIP = (0, -232)
NECK = (12, -600)         # head pivot lands here (head origin at (12, -560))
SH_NEAR = (72, -548)
SH_FAR = (-70, -552)
LU, LL = 150, 140
HAND_U = 92
BODY_BOX = (-190, -640, 210, 30)
ARM_U_BOX = (-48, -40, 48, LU + 30)
ARM_L_BOX = (-44, -30, 44, LL + 26)
SHOULDER_BOX = (-70, -40, 70, 80)


def body(d):
    # coat tail behind
    tail = np.array([(-104, -320), (-56, -290), (-62, -130), (-96, -116), (-136, -150), (-132, -270)])
    d.fill(tail, P.cobalt_dd, 'tail')
    d.outline(tail, 'tail', w=3.2, breaks=2)
    # legs: cream trousers, short
    far_leg = np.array([(-66, -244), (-6, -244), (-14, -120), (-22, -34), (-66, -34), (-64, -130)])
    d.fill(far_leg, P.cream_d, 'far_leg')
    d.outline(far_leg, 'far_leg', w=3.4, breaks=2)
    far_shoe = np.array([(-74, -42), (-22, -42), (-6, -14), (2, 4), (-78, 4)])
    d.fill(far_shoe, P.ink, 'far_shoe')
    near_leg = np.array([(-12, -250), (64, -250), (68, -130), (60, -36), (10, -34), (6, -130)])
    d.fill(near_leg, P.cream, 'near_leg')
    tex.hard_shadow(d, 'near_leg_sh', near_leg, (14, -260), (22, -20), (-100, -140), P.lilac)
    d.outline(near_leg, 'near_leg', w=3.8, breaks=2)
    d.fine([(36, -200), (44, -170)], 'leg_crease', w=1.4)
    d.fine([(30, -100), (48, -86), (56, -96)], 'leg_crease2', w=1.4)
    near_shoe = np.array([(2, -44), (62, -44), (86, -22), (100, -6), (94, 4), (0, 4)])
    d.fill(near_shoe, P.ink, 'near_shoe')
    d.fill(np.array([(58, -34), (78, -24), (90, -12), (76, -12), (60, -24)]), P.cobalt_d, 'shoe_sheen')
    d.fill(np.array([(30, -40), (50, -40), (50, -26), (30, -26)]), P.ochre, 'buckle', smooth=False)
    d.glint(46, -34, 5, 'buckle_glint')
    # the round coat
    coat = np.array([(-80, -574), (40, -584), (98, -552), (134, -470), (152, -380), (142, -300),
                     (112, -236), (0, -226), (-92, -232), (-120, -300), (-126, -420), (-112, -520)])
    d.fill(coat, P.cobalt_d, 'coat')
    d.begin_clip(coat, 'coat_clip', jitter=0.0)
    tex.hard_shadow(d, 'coat_sh', coat, (-40, -600), (10, -200), (-300, -400), P.cobalt_dd)
    d.end()
    # cream waistcoat in the opening
    vest = np.array([(36, -576), (70, -572), (116, -476), (138, -384), (128, -300), (102, -248), (90, -300),
                     (82, -420), (54, -520)])
    d.fill(vest, P.cream, 'vest')
    tex.hard_shadow(d, 'vest_sh', vest, (60, -600), (96, -220), (-200, -400), P.lilac)
    d.fine([(108, -470), (118, -380), (112, -300)], 'vest_edge', w=1.3)
    for k, y in enumerate((-520, -470, -420, -370, -320)):
        x = 96 + (y + 520) * 0.07 + 18 * np.sin((y + 520) / 300 * np.pi)
        d.dot(x, y, 4, P.ochre, ('vest_btn', k))
    d.outline(coat, 'coat', w=4.2, breaks=3)
    # coat front edge and the two rows of gold buttons
    d.ink([(54, -560), (84, -470), (92, -380), (98, -260)], 'coat_edge', w=3.0, taper=(0.3, 0.3))
    for k, y in enumerate((-520, -470, -420, -370, -320, -272)):
        t = (y + 520) / 250
        for j, off in enumerate((-30, 0)):
            x = 60 + t * 34 + off
            d.fill(K.ellipse_pts(x, y, 7, 7, 0, 10), P.ochre, ('btn', k, j))
            d.ink(np.vstack([K.ellipse_pts(x, y, 7, 7, 0, 10)]), ('btn_ink', k, j), w=1.3, closed=True)
            if k == 1 and j == 1:
                d.glint(x + 2, y - 2, 6, 'btn_glint')
    # belly wrinkles in the coat
    d.fine([(100, -330), (120, -310), (130, -280)], 'coat_fold1', w=1.5)
    d.fine([(-60, -300), (-30, -280)], 'coat_fold2', w=1.4)
    # two medals on the breast: ribbon + medallion, one glint
    for k, (mx, my, rib) in enumerate(((10, -476, P.red), (36, -470, P.cobalt))):
        ribbon = np.array([(mx - 9, my - 40), (mx + 9, my - 40), (mx + 8, my - 14), (mx - 8, my - 14)])
        d.fill(ribbon, rib, ('ribbon', k), smooth=False)
        d.fill(np.array([(mx - 2, my - 40), (mx + 2, my - 40), (mx + 2, my - 14), (mx - 2, my - 14)]), P.cream,
               ('ribbon_stripe', k), smooth=False)
        d.outline(ribbon, ('ribbon', k), w=1.6, breaks=1, smooth=False)
        disc = K.ellipse_pts(mx, my, 12, 12, 0, 16)
        d.fill(disc, P.ochre, ('medal', k))
        for j in range(8):
            a = j * np.pi / 4
            d.fine([(mx + np.cos(a) * 4, my + np.sin(a) * 4), (mx + np.cos(a) * 10, my + np.sin(a) * 10)],
                   ('medal_ray', k, j), w=1.0)
        d.ink(np.vstack([disc, disc[:1]]), ('medal_ink', k), w=1.8, smooth=False, taper=(0.05, 0.05))
    d.glint(14, -480, 7, 'medal_glint')
    # far epaulette at the back shoulder
    _epaulette(d, 'ep_far', -70, -552, shade=True)


def _epaulette(d, key, x, y, shade=False):
    pad = K.ellipse_pts(x, y - 4, 42, 16, -0.05, 18)
    fringe = np.array([(x - 40, y + 2), (x + 40, y + 2), (x + 36, y + 44), (x - 36, y + 44)])
    d.fill(fringe, P.ochre_d if shade else P.ochre, (key, 'fringe_fill'), jitter=0.6, smooth=False)
    tex.dash_rows(d, (key, 'bullion'), fringe, spacing=6, dash=9, ang=np.pi / 2, w=1.8,
                  color=P.ochre_d if not shade else P.ink, alpha=0.75, jit=0.12)
    d.ink(fringe[2:4], (key, 'fringe_edge'), w=2.0, smooth=False)
    d.fill(pad, P.ochre_d if shade else P.ochre, (key, 'pad'))
    tex.scrolls(d, (key, 'pad_scroll'), pad, spacing=22, color=P.ochre_d if not shade else P.ink, w=1.1,
                alpha=0.7)
    d.outline(pad, (key, 'pad'), w=2.6, breaks=2)


def collar(d):
    col = np.array([(-84, -590), (0, -604), (56, -598), (64, -566), (2, -556), (-76, -562)])
    d.fill(col, P.cobalt_dd, 'collar')
    tex.scrolls(d, 'collar_scroll', col, spacing=22, color=P.ochre, w=1.4, alpha=0.95)
    d.ink([(-84, -590), (0, -604), (56, -598)], 'collar_top', w=3.0, color=P.ochre, taper=(0.1, 0.1))
    d.outline(col, 'collar', w=3.0, breaks=2)


def shoulder_near(d):
    _epaulette(d, 'ep_near', 0, 0)


def arm_u(d, side):
    lit = side == 'near'
    sl = np.array([(-38, -24), (36, -26), (40, 70), (34, LU + 10), (-32, LU + 12), (-40, 70)])
    d.fill(sl, P.cobalt_d if lit else P.cobalt_dd, ('sleeve', side))
    if lit:
        tex.hard_shadow(d, ('sl_sh', side), sl, (-12, -30), (-4, LU + 20), (-100, 60), P.cobalt_dd)
    d.outline(sl, ('sleeve', side), w=3.8, breaks=2)
    d.fine([(-14, 64), (4, 78), (18, 70)], ('fold', side), w=1.5, color=P.peri, alpha=0.7)


def arm_l(d, side):
    lit = side == 'near'
    sl = np.array([(-34, -10), (32, -12), (32, 70), (30, LL + 4), (-30, LL + 4), (-32, 70)])
    d.fill(sl, P.cobalt_d if lit else P.cobalt_dd, ('fore', side))
    if lit:
        tex.hard_shadow(d, ('fore_sh', side), sl, (-10, -20), (-2, LL + 10), (-100, 60), P.cobalt_dd)
    # gold cuff rings with braid
    for k, (y0, y1) in enumerate(((LL - 44, LL - 26), (LL - 18, LL - 10))):
        ring = np.array([(-33, y0), (33, y0 - 2), (32, y1 - 2), (-31, y1)])
        d.fill(ring, P.ochre if lit else P.ochre_d, ('ring', side, k), smooth=False, jitter=0.3)
        if k == 0:
            tex.scrolls(d, ('ring_scroll', side), ring, spacing=14, color=P.ochre_d, w=1.0, alpha=0.8, size=0.8)
        d.ink(ring[:2], ('ring_ink_t', side, k), w=1.4, smooth=False)
        d.ink(ring[2:], ('ring_ink_b', side, k), w=1.4, smooth=False)
    d.outline(sl, ('fore', side), w=3.6, breaks=2)


def cuff(d, side):
    """Sleeve mouth over the wrist, in hand space (hand points +x)."""
    lit = side == 'near'
    U = HAND_U
    c = np.array([(-0.42 * U, -0.33 * U), (0.03 * U, -0.35 * U), (0.07 * U, 0.0), (0.03 * U, 0.35 * U),
                  (-0.42 * U, 0.33 * U)])
    d.fill(c, P.cobalt_d if lit else P.cobalt_dd, ('cuff', side))
    band = np.array([(-0.12 * U, -0.34 * U), (-0.02 * U, -0.345 * U), (0.0, 0.345 * U), (-0.1 * U, 0.34 * U)])
    d.fill(band, P.ochre if lit else P.ochre_d, ('cuff_band', side), smooth=False)
    d.ink(c[:3], ('cuff_ink_t', side), w=3.0, taper=(0.1, 0.4))
    d.ink(c[2:], ('cuff_ink_b', side), w=3.0, taper=(0.4, 0.1))
