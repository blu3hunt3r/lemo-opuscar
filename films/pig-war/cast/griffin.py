"""CHARLES GRIFFIN, Hudson's Bay Company farm manager (Belle Vue), about 32.

Silhouette: short, round barrel with a bowler hat. All jaw: a massive underslung
jaw that juts past a small upturned button nose, with two lower teeth poking up
over the lip like a bulldog's. Memorable feature: the jaw (and one gold tooth when
he opens up). Pale barbed mutton-chops, beady close-set eyes under a heavy brow,
a vermilion brocade waistcoat with a watch chain.
Faces right (3/4). Head origin = base of the neck; y grows down.
"""
import numpy as np
from kit import ink as K
from kit import tex, face as F
from kit.palette import P
from kit.ink import INK, FINE

NAME = 'griffin'
HEAD_BOX = (-190, -380, 210, 40)
HEAD_PIVOT = (0, -24)

WHISKER = P.cream_d      # pale barbed mutton-chops
WHISKER_D = P.ochre_l


def head(d, e):
    jaw = F.jaw_for(e, hinge=(-58, -128), mouth_y=-122, chin_y=-24, max_deg=14)
    # ---------------------------------------------------------------- hair at the back (short, dark)
    hair = np.array([(-110, -222), (-122, -186), (-112, -150), (-92, -140), (-80, -170), (-70, -212)])
    tex.barbed(d, 'hair_back', hair, P.ink, spike=7, every=7, ink_w=0, jitter=0.6)
    # ---------------------------------------------------------------- neck: short and thick
    neck = np.array([(-60, 6), (-72, -40), (-56, -70), (30, -40), (50, -10), (46, 6)])
    d.fill(neck, P.skin_d, 'neck')
    d.ink(neck[:3], 'neck_back', w=3.4, taper=(0.3, 0.5))
    # ---------------------------------------------------------------- head shape: small cranium, massive jaw
    cran = np.array([(-58, -236), (-100, -222), (-116, -186), (-110, -150), (-96, -120)])
    jaw_pts = jaw(np.array([(-96, -120), (-92, -84), (-70, -50), (-30, -26), (30, -14), (86, -14), (122, -30),
                            (138, -58), (136, -88), (124, -108)]))
    front = np.array([(104, -132), (92, -150), (70, -164), (66, -190), (70, -214), (64, -232)])
    head_pts = np.vstack([cran, jaw_pts[1:], front])
    d.fill(head_pts, P.skin, 'head')
    d.begin_clip(head_pts, 'head_clip', jitter=0.0)
    # far side of the head in shadow
    d.fill(np.array([(-160, -260), (-40, -260), (-60, -170), (-40, -120), (-60, -60), (-160, -40)]), P.skin_d,
           'sh_back', jitter=1.0)
    # under the jaw: one hard-edged plane following the jaw
    d.fill(jaw(np.array([(-80, -40), (0, -22), (60, -14), (120, -26), (150, 0), (-80, 10)])), P.skin_d, 'sh_jaw')
    # hat brim casts a hard diagonal shadow across the brow
    tex.hard_shadow(d, 'hat_sh', head_pts, (-150, -214), (140, -240), (0, -400), P.skin_d)
    # highlights: chin boss, cheekbone
    d.fill(jaw(np.array([(112, -76), (126, -78), (128, -66), (114, -62)])), P.skin_l, 'hl_chin')
    d.fill(np.array([(30, -160), (52, -164), (56, -150), (36, -146)]), P.skin_l, 'hl_cheek')
    d.end()
    # stubble on the shaved chin, pores on the cheek
    tex.stubble(d, 'stub_chin', jaw(np.array([(40, -100), (124, -104), (132, -52), (100, -24), (40, -30)])), 70,
                alpha=0.45)
    tex.pores(d, 'pores', np.array([(10, -170), (60, -172), (64, -140), (14, -140)]), 18)
    # ---------------------------------------------------------------- ear (small, flat)
    ear = np.array([(-66, -188), (-88, -196), (-100, -176), (-94, -150), (-76, -144), (-64, -156)])
    d.fill(ear, P.skin, 'ear')
    d.fill(np.array([(-74, -182), (-90, -182), (-90, -160), (-78, -156)]), P.skin_d, 'ear_in')
    d.outline(ear, 'ear', w=3.2, breaks=2)
    d.ink([(-80, -180), (-90, -170), (-84, -160)], 'ear_fold', w=1.8, taper=(0.5, 0.6))
    # ---------------------------------------------------------------- outline
    d.ink(np.vstack([cran[1:], jaw_pts[1:]]), 'head_ink', w=4.4, taper=(0.2, 0.25))
    d.ink(front[:3], 'head_ink_lip', w=3.4, taper=(0.4, 0.4))
    d.ink(front[2:], 'head_ink_brow', w=3.4, taper=(0.4, 0.3))
    # jowl / second-chin folds riding on the jaw
    d.fine(jaw(np.array([(-30, -44), (20, -34), (60, -32)])), 'jowl', w=1.7)
    d.fine(jaw(np.array([(10, -18), (50, -6), (90, -8)])), 'second_chin', w=1.6)
    # chin cleft and the jaw muscle
    d.fine(jaw(np.array([(126, -70), (120, -56)])), 'cleft', w=1.5)
    d.fine(np.array([(-40, -110), (-30, -90), (-28, -70)]), 'masseter', w=1.4)
    # forehead creases following the small skull
    for k, yy in enumerate((-214, -224)):
        d.fine([(-4, yy + 8), (24, yy), (54, yy + 4)], ('forehead', k), w=1.4)
    # nasolabial fold, nose wing round the mouth to the jowl
    d.fine(jaw(np.array([(64, -150), (44, -132), (34, -110), (36, -86)]), 0.5), 'naso', w=1.9)
    # ---------------------------------------------------------------- mutton-chops (pale, barbed)
    chop = np.array([(-66, -208), (-42, -204), (-28, -170), (-14, -134), (6, -114), (22, -100), (14, -78),
                     (-14, -70), (-42, -80), (-64, -106), (-74, -150)])
    chop = jaw(chop, 0.85)
    tex.barbed(d, 'chop', chop, WHISKER, spike=7, every=6, ink_w=1.8, jitter=0.6)
    tex.ticks(d, 'chop_strands', chop, 26, length=9, ang=1.9, ang_jit=0.3, w=1.1, color=P.ochre_d, alpha=0.7)
    # ---------------------------------------------------------------- eyes: tiny, beady, close-set
    F.eye(d, 'eye_near', (18, -177), 15.5, 10.5, e, tilt=0.02, lash_w=4.4, bags=1, crow=2, outer_sign=-1,
          lash_ticks=2)
    F.eye(d, 'eye_far', (56, -180), 7.5, 9, e, tilt=0.05, lash_w=3.2, bags=1, far=True, outer_sign=1,
          lash_ticks=1)
    # heavy brow ridge: a skin bulge plus thick low brows
    ridge = np.array([(-8, -196), (24, -206), (62, -204), (70, -194), (40, -192), (6, -190)])
    d.fill(ridge, P.skin, 'ridge')
    d.fine(ridge[:4], 'ridge_line', w=1.4)
    F.brow(d, 'brow_near', inner=(40, -197), outer=(-8, -195), thick=12, e=e, color=P.ochre_d, spike=4,
           ink_w=1.4, mid_lift=0.12)
    F.brow(d, 'brow_far', inner=(54, -199), outer=(74, -197), thick=8.5, e=e, color=P.ochre_d, spike=3,
           ink_w=1.1, mid_lift=0.1)
    # ---------------------------------------------------------------- mouth: wide, underbite, gold tooth
    F.mouth(d, 'mouth', (34, -118), (108, -126), e, jaw, w=3.8, teeth_n=8, gold=5, max_open=0.9,
            lower_lip_h=6)
    if e['mouth'] in ('closed', 'smirk') or e['open'] * 0.9 < 0.04:
        # bulldog underbite: two lower teeth poke up over the upper lip
        for k, x in enumerate((58, 92)):
            t = jaw(np.array([(x - 5, -116), (x - 3, -130), (x + 2, -133), (x + 5, -117)]), 0.4)
            d.fill(t, P.tooth, ('fang', k), jitter=0.15, step=1.2)
            d.ink(np.vstack([t[:3], t[3:]]), ('fang_ink', k), w=1.6, taper=(0.2, 0.3))
        # jutting lower lip line
        d.ink(jaw(np.array([(60, -110), (96, -108), (122, -114)])), 'lower_lip', w=2.6, taper=(0.4, 0.4))
    # ---------------------------------------------------------------- nose: small, upturned button
    flare = e['nostril']
    nose = np.array([(64, -198), (74, -186), (86, -172), (100, -160), (104, -150), (96, -142), (84, -142),
                     (72, -146), (62, -150)])
    d.fill(nose, P.skin, 'nose')
    d.begin_clip(nose, 'nose_clip', jitter=0.0)
    d.fill(np.array([(56, -152), (110, -152), (110, -136), (56, -136)]), P.skin_d, 'nose_under')
    d.fill(np.array([(76, -180), (94, -162), (98, -158), (84, -170)]), P.skin_l, 'nose_hl')
    d.end()
    d.ink(nose[:6], 'nose_ink', w=3.6, taper=(0.5, 0.3))
    d.ink(nose[5:], 'nose_ink_b', w=2.6, taper=(0.3, 0.6))
    # upturned: both nostrils show from the front
    F.nostril(d, 'nostril', (88, -147), 5.2, 3.0, flare, tilt=-0.2)
    d.fill(K.ellipse_pts(74, -147, 3.6 * (1 + 0.4 * flare), 2.4, -0.1, 10), P.mouth_in, 'nostril2', jitter=0.1)
    # ---------------------------------------------------------------- bowler hat
    _bowler(d)


def _bowler(d):
    crown = np.array([(-104, -240), (-110, -288), (-86, -336), (-30, -364), (30, -362), (76, -330), (90, -280),
                      (86, -238)])
    d.fill(crown, P.ink, 'crown')
    d.begin_clip(crown, 'crown_clip', jitter=0.0)
    # cobalt sheen: a hard-edged highlight plane on the lit dome
    d.fill(np.array([(26, -356), (44, -352), (70, -320), (76, -286), (64, -286), (52, -322)]), P.cobalt_d,
           'sheen', jitter=0.3)
    d.fill(np.array([(40, -346), (48, -342), (58, -326), (52, -326)]), P.cobalt, 'sheen2', jitter=0.2)
    d.end()
    # band
    band = np.array([(-106, -258), (-10, -268), (88, -262), (88, -244), (-8, -250), (-104, -240)])
    d.fill(band, P.cobalt_dd, 'band')
    d.ink(band[:3], 'band_ink', w=2.0, color=P.cobalt, alpha=0.7)
    d.outline(crown, 'crown_ink', w=4.2, breaks=2)
    # brim, curled up at the sides
    brim = np.array([(-150, -264), (-128, -246), (-60, -232), (20, -230), (104, -240), (130, -262),
                     (138, -250), (110, -222), (20, -214), (-70, -216), (-140, -238), (-156, -256)])
    d.fill(brim, P.ink, 'brim')
    d.fill(np.array([(40, -228), (104, -236), (120, -246), (104, -232), (40, -222)]), P.cobalt_d, 'brim_sheen',
           jitter=0.3)
    d.outline(brim, 'brim_ink', w=3.8, breaks=2)


# ====================================================================== body rig
HIP = (0, -232)
NECK = (-6, -490)         # head pivot lands here (head sits low: no neck to speak of)
SH_NEAR = (58, -470)
SH_FAR = (-62, -476)
LU, LL = 132, 118
HAND_U = 96
BODY_BOX = (-190, -560, 210, 30)
ARM_U_BOX = (-48, -46, 48, LU + 34)
ARM_L_BOX = (-42, -30, 42, LL + 30)
COAT = P.ochre_d
COAT_D = '#7d5320'        # ochre_d deepened for the shaded side (same hue family)


def body(d):
    # legs: short and thick, cream trousers with a fine ochre check
    far_leg = np.array([(-74, -250), (-10, -250), (-16, -120), (-22, -46), (-80, -46), (-80, -130)])
    d.fill(far_leg, P.cream_d, 'far_leg')
    d.begin_clip(far_leg, 'fl_clip', jitter=0)
    d.fill(np.array([(-100, -260), (0, -260), (0, -30), (-100, -30)]), P.violet, 'fl_sh', alpha=0.55)
    d.end()
    d.outline(far_leg, 'far_leg', w=3.6, breaks=2)
    far_boot = np.array([(-86, -60), (-20, -60), (-4, -30), (8, 0), (-92, 2), (-96, -30)])
    d.fill(far_boot, P.ink, 'far_boot')
    near_leg = np.array([(-20, -256), (64, -256), (72, -130), (66, -48), (6, -46), (0, -130)])
    d.fill(near_leg, P.cream_d, 'near_leg')
    tex.plaid(d, 'trouser_check', near_leg, [P.ochre_d, P.cream], spacing=24, band=3, alpha=0.35)
    d.begin_clip(near_leg, 'nl_clip', jitter=0)
    d.fill(np.array([(-30, -270), (14, -270), (24, -30), (-30, -30)]), P.violet, 'nl_sh', alpha=0.45)
    d.end()
    d.outline(near_leg, 'near_leg', w=4.0, breaks=2)
    d.fine([(30, -170), (44, -150), (56, -158)], 'knee', w=1.5)
    near_boot = np.array([(2, -62), (70, -62), (90, -34), (118, -18), (114, 2), (-2, 2), (-4, -30)])
    d.fill(near_boot, P.ink, 'near_boot')
    d.fill(np.array([(66, -50), (86, -30), (108, -16), (92, -14), (70, -30)]), P.cobalt_d, 'boot_glint')
    # barrel torso: coat open over a red brocade waistcoat
    torso = np.array([(-84, -480), (-10, -508), (70, -484), (100, -400), (108, -320), (96, -250),
                      (60, -214), (-60, -212), (-96, -260), (-104, -360), (-98, -440)])
    d.fill(torso, COAT, 'coat')
    tex.dash_rows(d, 'tweed', torso, spacing=10, dash=5, ang=0.8, w=1.1, color=COAT_D, alpha=0.6)
    d.begin_clip(torso, 'coat_clip', jitter=0)
    d.fill(np.array([(-140, -520), (-34, -520), (-50, -200), (-140, -200)]), COAT_D, 'coat_sh', alpha=0.8)
    d.end()
    # waistcoat front (belly), vermilion brocade
    vest = np.array([(-6, -496), (40, -488), (84, -420), (98, -330), (88, -262), (60, -238), (10, -236),
                     (2, -330)])
    d.fill(vest, P.red, 'vest')
    tex.scrolls(d, 'vest_brocade', vest, spacing=26, color=P.red_d, w=1.3, alpha=0.85)
    d.begin_clip(vest, 'vest_clip', jitter=0)
    d.fill(np.array([(-20, -520), (30, -520), (20, -220), (-20, -220)]), P.red_d, 'vest_sh', alpha=0.6)
    d.end()
    d.outline(vest, 'vest', w=3.4, breaks=2)
    for k, (x, y) in enumerate(((46, -456), (64, -410), (76, -362), (80, -314), (74, -268))):
        d.dot(x, y, 5.0, P.ochre, ('vbtn', k))
        d.fine([(x - 3, y - 2), (x + 3, y + 2)], ('vbtnx', k), w=1.0)
    # watch chain (ochre) with one glint on the fob
    chain = np.array([(78, -340), (56, -316), (30, -312), (12, -326)])
    C, _, _ = K.resample(K.catmull_rom(chain), 7.0)
    for k, p in enumerate(C):
        d.fill(K.ellipse_pts(p[0], p[1], 3.4, 2.4, 0.4 * k, 8), P.ochre, ('link', k), jitter=0.1)
    d.fill(K.ellipse_pts(10, -318, 9, 11, 0, 14), P.ochre, 'fob')
    d.outline(K.ellipse_pts(10, -318, 9, 11, 0, 14), 'fob', w=2.0, breaks=1)
    d.glint(12, -322, 5.5, 'fob_glint')
    # coat lapel edge and outline
    d.ink([(-8, -500), (-2, -420), (6, -330), (8, -240)], 'lapel', w=3.0, taper=(0.3, 0.4))
    d.outline(torso, 'coat', w=4.2, breaks=3)
    d.fine([(-70, -300), (-50, -296)], 'pocket', w=1.6)
    d.fine([(-78, -282), (-46, -278)], 'pocket2', w=1.4)


def collar(d):
    # white shirt collar + a dark knotted cravat over the neck base
    col = np.array([(-46, -522), (0, -506), (44, -526), (40, -500), (0, -488), (-42, -500)])
    d.fill(col, P.cream, 'collar')
    d.outline(col, 'collar', w=3.0, breaks=2)
    knot = np.array([(-8, -508), (14, -510), (18, -494), (2, -486), (-10, -494)])
    d.fill(knot, P.cobalt_dd, 'cravat')
    d.outline(knot, 'cravat', w=2.4, breaks=1)
    for k, sgn in enumerate((-1, 1)):
        tail = np.array([(4, -492), (4 + sgn * 14, -470), (4 + sgn * 6, -462), (2, -486)])
        d.fill(tail, P.cobalt_dd, ('cravat_tail', k))
        d.ink(tail[:3], ('cravat_tail', k), w=2.0, taper=(0.3, 0.4))


def arm_u(d, side):
    lit = side == 'near'
    sleeve = np.array([(-40, -26), (38, -30), (40, 60), (34, LU + 8), (-30, LU + 10), (-38, 64)])
    d.fill(sleeve, COAT if lit else COAT_D, ('sleeve', side))
    tex.dash_rows(d, ('tweed_u', side), sleeve, spacing=10, dash=5, ang=0.8, w=1.1, color=COAT_D if lit else P.ink,
                  alpha=0.55 if lit else 0.35)
    if lit:
        d.begin_clip(sleeve, ('sl_clip', side), jitter=0)
        d.fill(np.array([(-50, -40), (-14, -40), (-18, LU + 20), (-50, LU + 20)]), COAT_D, ('sl_sh', side),
               alpha=0.8)
        d.end()
    d.outline(sleeve, ('sleeve', side), w=3.8, breaks=2)
    d.fine([(-14, 50), (6, 64), (20, 56)], ('fold', side), w=1.6)


def arm_l(d, side):
    lit = side == 'near'
    fore = np.array([(-34, -10), (32, -12), (32, 60), (28, LL + 4), (-28, LL + 4), (-34, 60)])
    d.fill(fore, COAT if lit else COAT_D, ('fore', side))
    tex.dash_rows(d, ('tweed_l', side), fore, spacing=10, dash=5, ang=0.8, w=1.1, color=COAT_D if lit else P.ink,
                  alpha=0.55 if lit else 0.35)
    if lit:
        d.begin_clip(fore, ('fore_clip', side), jitter=0)
        d.fill(np.array([(-44, -20), (-12, -20), (-10, LL + 20), (-44, LL + 20)]), COAT_D, ('fore_sh', side),
               alpha=0.8)
        d.end()
    d.outline(fore, ('fore', side), w=3.6, breaks=2)
    # shirt cuff peeking out at the wrist
    cuff = np.array([(-30, LL - 4), (30, LL - 6), (28, LL + 16), (-28, LL + 16)])
    d.fill(cuff, P.cream if lit else P.cream_d, ('cuff', side))
    d.outline(cuff, ('cuff', side), w=2.8, breaks=2)
