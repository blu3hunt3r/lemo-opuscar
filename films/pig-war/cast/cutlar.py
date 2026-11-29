"""LYMAN CUTLAR, American settler, failed gold prospector from Kentucky.

Silhouette: tall and narrow, a long hooked nose that enters the shot before he
does, a floppy frayed straw hat. Memorable feature: the nose. Hollow cheeks,
stubble, a black barbed chin tuft, jug ear, long neck with an Adam's apple.
Faces right (3/4). Origin = base of the neck; y grows down.
"""
import numpy as np
from kit import ink as K
from kit import tex, face as F
from kit.palette import P
from kit.ink import INK, FINE

NAME = 'cutlar'
HEAD_BOX = (-200, -470, 230, 30)
HEAD_PIVOT = (0, -30)


def head(d, e):
    jaw = F.jaw_for(e, hinge=(-38, -178), mouth_y=-140, chin_y=-78, max_deg=17)
    pen = d.pen
    # ---------------------------------------------------------------- back hair (under the hat)
    hair_back = np.array([(-118, -305), (-132, -262), (-120, -228), (-104, -205), (-84, -226), (-70, -262),
                          (-60, -300)])
    tex.barbed(d, 'hair_back', hair_back, P.ink, spike=10, every=8, ink_w=0, jitter=0.8)
    # ---------------------------------------------------------------- neck
    neck = np.array([(-26, 10), (-30, -60), (-28, -120), (8, -128), (24, -96), (22, -40), (18, 10)])
    d.fill(neck, P.skin, 'neck')
    tex.hard_shadow(d, 'neck_sh', neck, (-60, -95), (40, -40), (-60, 0), P.skin_d)
    # Adam's apple
    d.ink([(23, -84), (31, -72), (25, -60)], 'adam', w=2.6, taper=(0.4, 0.4))
    d.fine([(4, -60), (9, -30)], 'cord', w=1.4)
    d.ink(neck[:3], 'neck_back', w=3.4, taper=(0.3, 0.5))
    d.ink(neck[4:7], 'neck_front', w=3.2, taper=(0.5, 0.3))
    # ---------------------------------------------------------------- head shape
    upper = np.array([(-60, -312), (-96, -296), (-108, -250), (-102, -205), (-80, -178)])
    jaw_back = jaw(np.array([(-80, -178), (-62, -140), (-36, -112)]), 0.6)
    lower = jaw(np.array([(-36, -112), (8, -92), (52, -80), (82, -78), (100, -90), (104, -112)]))
    front = np.array([(98, -138), (86, -160), (90, -190), (78, -232), (74, -268), (82, -290), (70, -312)])
    front_lo = jaw(front[:1])
    head_pts = np.vstack([upper, jaw_back[1:], lower[1:], front_lo, front[1:]])
    d.fill(head_pts, P.skin, 'head')
    # shading: far side / under the cheekbone (hollow cheek) / under the jaw
    d.begin_clip(head_pts, 'head_clip', jitter=0.0)
    d.fill(np.array([(-140, -330), (-30, -330), (-58, -250), (-40, -200), (-2, -170), (-4, -120),
                     (-140, -60)]), P.skin_d, 'sh_back', jitter=1.0)
    hollow = jaw(np.array([(0, -196), (30, -188), (52, -176), (40, -170), (14, -168), (-2, -178)]), 0.3)
    d.fill(hollow, P.skin_d, 'sh_hollow', jitter=0.2)
    d.fill(jaw(np.array([(-60, -120), (40, -100), (100, -100), (110, -60), (-60, -60)])), P.skin_d, 'sh_jaw')
    # hat brim cast shadow: a hard diagonal edge across the brow
    tex.hard_shadow(d, 'hat_sh', head_pts, (-140, -262), (120, -296), (0, -400), P.skin_d)
    # highlights where bone catches light
    d.fill(np.array([(46, -212), (66, -214), (70, -200), (52, -196)]), P.skin_l, 'hl_cheek')
    d.fill(jaw(np.array([(70, -98), (92, -100), (96, -90), (78, -86)])), P.skin_l, 'hl_chin')
    d.end()
    # pores and stubble
    tex.pores(d, 'pores', np.array([(10, -230), (70, -230), (74, -175), (20, -165)]), 26)
    tex.stubble(d, 'stub_cheek', jaw(np.array([(-30, -170), (40, -150), (90, -120), (80, -96), (-20, -110)]), 0.8),
                70, alpha=0.5)
    tex.stubble(d, 'stub_lip', np.array([(60, -164), (98, -160), (100, -150), (62, -150)]), 16, alpha=0.5)
    # ---------------------------------------------------------------- ear (jug)
    ear = np.array([(-58, -248), (-92, -262), (-118, -238), (-112, -200), (-88, -186), (-66, -196)])
    d.fill(ear, P.skin, 'ear')
    d.fill(np.array([(-74, -244), (-100, -246), (-104, -214), (-84, -204)]), P.skin_d, 'ear_in', alpha=0.95)
    d.outline(ear, 'ear', w=3.4, breaks=2)
    d.ink([(-82, -240), (-100, -232), (-98, -210), (-84, -210)], 'ear_fold', w=2.0, taper=(0.5, 0.6))
    # ---------------------------------------------------------------- head outline
    d.ink(np.vstack([upper[1:], jaw_back[1:], lower[1:]]), 'head_ink_back', w=4.2, taper=(0.2, 0.3))
    d.ink(np.vstack([front_lo, front[1:4]]), 'head_ink_front', w=3.6, taper=(0.3, 0.5))
    d.ink(front[3:], 'head_ink_brow', w=3.2, taper=(0.4, 0.2))
    # ---------------------------------------------------------------- wrinkles following the skull
    for k, yy in enumerate((-286, -298)):
        d.fine([(4, yy + 6), (36, yy - 2 + k * 2), (66, yy + 2)], ('forehead', k), w=1.5)
    d.fine([(-6, -278), (8, -284)], 'forehead_short', w=1.3)
    # nasolabial fold, nose wing to jowl
    d.fine(jaw(np.array([(80, -182), (66, -160), (52, -138), (46, -116)]), 0.5), 'naso', w=2.0)
    # second fold on the cheek (hollow)
    d.fine(np.array([(14, -192), (30, -176), (34, -160)]), 'cheek_line', w=1.4)
    # ---------------------------------------------------------------- eyes (crowded toward the middle)
    F.eye(d, 'eye_near', (30, -234), 24, 15.5, e, tilt=-0.05, lash_w=5.2, bags=2, crow=3, outer_sign=-1)
    F.eye(d, 'eye_far', (79, -240), 11, 13.5, e, tilt=0.05, lash_w=3.8, bags=1, far=True, outer_sign=1,
          lash_ticks=2)
    # brows: bushy and dark
    F.brow(d, 'brow_near', inner=(58, -266), outer=(0, -270), thick=14, e=e, spike=4.5)
    F.brow(d, 'brow_far', inner=(72, -268), outer=(94, -266), thick=10, e=e, spike=3.5, mid_lift=0.15)
    # ---------------------------------------------------------------- mouth
    F.mouth(d, 'mouth', (40, -134), (106, -138), e, jaw, w=3.6, teeth_n=8, max_open=1.0)
    # chin tuft: solid black barbed shape that follows the jaw
    tuft = jaw(np.array([(62, -104), (88, -102), (100, -86), (90, -58), (80, -40), (72, -64), (60, -84)]))
    tex.barbed(d, 'tuft', tuft, P.ink, spike=9, every=7, ink_w=0, jitter=0.6)
    # ---------------------------------------------------------------- the nose (enters first)
    flare = e['nostril']
    nose = np.array([(70, -270), (98, -248), (132, -222), (166, -196), (180, -176), (172, -160),
                     (150, -156), (128, -158), (112, -152 + 2 * flare), (92, -160 - 2 * flare),
                     (78, -176), (74, -200), (72, -240)])
    d.fill(nose, P.skin, 'nose')
    d.begin_clip(nose, 'nose_clip', jitter=0.0)
    d.fill(np.array([(60, -175), (190, -175), (190, -140), (60, -140)]), P.skin_d, 'nose_under')
    d.fill(np.array([(96, -246), (140, -214), (168, -190), (160, -186), (128, -208), (90, -238)]), P.skin_l,
           'nose_ridge')
    d.end()
    d.ink(nose[:7], 'nose_ink_top', w=4.0, taper=(0.4, 0.2))
    d.ink(nose[6:12], 'nose_ink_bot', w=3.4, taper=(0.2, 0.5))
    F.nostril(d, 'nostril', (124, -166), 6, 3.4, flare, tilt=0.15)
    tex.pores(d, 'nose_pores', nose[1:8], 14, rad=1.0)
    d.fine([(150, -190), (158, -186)], 'nose_tick', w=1.3)
    # ---------------------------------------------------------------- straw hat
    _hat(d)


def _hat(d):
    crown = np.array([(-96, -310), (-104, -372), (-76, -408), (-8, -420), (54, -412), (88, -380), (86, -314)])
    d.fill(crown, P.ochre, 'crown')
    d.begin_clip(crown, 'crown_clip', jitter=0.0)
    d.fill(np.array([(-130, -430), (-36, -430), (-60, -300), (-130, -300)]), P.ochre_d, 'crown_sh')
    tex.dash_rows(d, 'crown_weave', crown, spacing=9, dash=6, ang=0.06, w=1.3, color=P.ochre_d, alpha=0.8,
                  clip=False)
    d.end()
    # dent in the crown
    d.ink([(-40, -404), (-6, -392), (30, -404)], 'dent', w=2.6, taper=(0.5, 0.5))
    band = np.array([(-100, -326), (-2, -336), (90, -330), (88, -310), (-2, -316), (-98, -306)])
    d.fill(band, P.cobalt, 'band')
    d.ink(band[:3], 'band_ink', w=2.6, taper=(0.3, 0.3))
    d.outline(crown, 'crown', w=4.2, breaks=2)
    # floppy brim, frayed
    brim = np.array([(-186, -298), (-120, -330), (-10, -342), (110, -334), (190, -306), (176, -286),
                     (110, -294), (30, -296), (-60, -284), (-150, -280)])
    d.fill(brim, P.ochre, 'brim')
    d.begin_clip(brim, 'brim_clip', jitter=0.0)
    d.fill(np.array([(-200, -298), (200, -310), (200, -270), (-200, -270)]), P.ochre_d, 'brim_under')
    tex.dash_rows(d, 'brim_weave', brim, spacing=9, dash=6, ang=-0.05, w=1.2, color=P.ochre_d, alpha=0.75,
                  clip=False)
    d.end()
    d.outline(brim, 'brim', w=4.2, breaks=3)
    # fray: short straws sticking out of the brim edge
    r = d.r('fray')
    for i in range(16):
        u = r.uniform(0, 1)
        C = K.catmull_rom(brim, closed=True)
        p = C[int(u * (len(C) - 1))]
        a = np.arctan2(p[1] + 300, p[0]) + r.uniform(-0.5, 0.5)
        L = r.uniform(6, 13) * d.pen
        d.ink([p, p + np.array([np.cos(a), np.sin(a)]) * L], ('fray', i), w=1.4, taper=(0.1, 0.9))


# ====================================================================== body rig
HIP = (0, -390)
NECK = (8, -706)          # head pivot lands here
SH_NEAR = (44, -648)
SH_FAR = (-44, -654)
LU, LL = 176, 162
HAND_U = 104
BODY_BOX = (-170, -760, 190, 30)
ARM_U_BOX = (-40, -40, 40, LU + 30)
ARM_L_BOX = (-36, -30, 36, LL + 26)
PLAID = [P.cobalt, P.red, P.cobalt_d]


def body(d):
    # far leg (behind), in shadow
    far_leg = np.array([(-60, -400), (-12, -400), (-24, -220), (-34, -60), (-74, -58), (-70, -230)])
    d.fill(far_leg, P.cobalt_dd, 'far_leg')
    d.outline(far_leg, 'far_leg', w=3.6, breaks=2)
    far_boot = np.array([(-78, -70), (-30, -70), (-14, -30), (-4, 0), (-86, 2), (-88, -36)])
    d.fill(far_boot, P.ink, 'far_boot')
    # near leg
    near_leg = np.array([(-14, -404), (54, -404), (60, -230), (56, -62), (12, -60), (6, -228)])
    d.fill(near_leg, P.cobalt_d, 'near_leg')
    d.begin_clip(near_leg, 'nl_clip', jitter=0)
    d.fill(np.array([(-20, -420), (12, -420), (20, -40), (-20, -40)]), P.cobalt_dd, 'nl_sh')
    # patch on the knee
    patch = np.array([(20, -260), (52, -262), (54, -222), (22, -220)])
    d.fill(patch, P.cream_d, 'patch', smooth=False)
    for k in range(6):
        t = k / 5
        p = patch[0] * (1 - t) + patch[1] * t
        d.fine([p + (0, -3), p + (2, 5)], ('stitch_t', k), w=1.3)
        p = patch[3] * (1 - t) + patch[2] * t
        d.fine([p + (0, -5), p + (2, 3)], ('stitch_b', k), w=1.3)
    d.end()
    d.outline(near_leg, 'near_leg', w=4.0, breaks=2)
    d.fine([(30, -330), (34, -300)], 'crease1', w=1.5)
    d.fine([(24, -150), (40, -130), (50, -140)], 'crease2', w=1.5)
    near_boot = np.array([(6, -72), (60, -72), (78, -40), (104, -18), (100, 2), (2, 2), (0, -40)])
    d.fill(near_boot, P.ink, 'near_boot')
    d.fill(np.array([(56, -60), (74, -38), (94, -22), (80, -20), (60, -40)]), P.cobalt_d, 'boot_glint', alpha=0.9)
    # torso: plaid shirt
    torso = np.array([(-62, -690), (12, -706), (66, -680), (74, -560), (64, -400), (-60, -398), (-70, -540)])
    d.fill(torso, P.cream, 'torso')
    tex.plaid(d, 'shirt_plaid', torso, PLAID, spacing=30, band=9, ang=0.06, alpha=0.55)
    d.begin_clip(torso, 'torso_clip', jitter=0)
    d.fill(np.array([(-90, -720), (-6, -720), (-24, -380), (-90, -380)]), P.cobalt_dd, 'torso_sh', alpha=0.45)
    d.end()
    d.outline(torso, 'torso', w=4.0, breaks=2)
    # buttons placket
    d.fine([(26, -690), (22, -560), (20, -410)], 'placket', w=1.6)
    for k, y in enumerate((-650, -590, -530, -470)):
        d.dot(30 - k, y, 4.2 * 1, P.cream, ('btn', k))
        d.fine([(26 - k, y - 2), (34 - k, y + 2)], ('btnx', k), w=1.0)
    # suspenders (ochre_d leather)
    for k, (x0, x1) in enumerate(((-30, -22), (40, 44))):
        sp = np.array([(x0 - 9, -694), (x0 + 9, -696), (x1 + 9, -402), (x1 - 9, -400)])
        d.fill(sp, P.ochre_d, ('susp', k), smooth=False)
        d.outline(sp, ('susp', k), w=2.4, breaks=2, smooth=False)
        d.dot(x1, -416, 5, P.ochre, ('susp_btn', k))
    # trouser waistband
    band = np.array([(-64, -410), (66, -414), (64, -392), (-62, -388)])
    d.fill(band, P.cobalt_d, 'waist', smooth=False)
    d.ink(band[:2], 'waist_ink', w=3.0)


def collar(d):
    col = np.array([(-34, -702), (8, -690), (40, -704), (34, -680), (10, -670), (-30, -680)])
    d.fill(col, P.cream, 'collar')
    tex.plaid(d, 'collar_plaid', col, PLAID, spacing=22, band=6, alpha=0.5)
    d.outline(col, 'collar', w=3.2, breaks=2)


def arm_u(d, side):
    lit = side == 'near'
    sleeve = np.array([(-30, -18), (28, -22), (32, 80), (26, LU + 8), (-24, LU + 10), (-30, 90)])
    d.fill(sleeve, P.cream if lit else P.cream_d, ('sleeve', side))
    tex.plaid(d, ('sleeve_plaid', side), sleeve, PLAID, spacing=28, band=8, ang=0.1, alpha=0.55 if lit else 0.75)
    if lit:
        d.begin_clip(sleeve, ('sl_clip', side), jitter=0)
        d.fill(np.array([(-40, -30), (-10, -30), (-14, LU + 20), (-40, LU + 20)]), P.cobalt_dd, ('sl_sh', side),
               alpha=0.35)
        d.end()
    d.outline(sleeve, ('sleeve', side), w=3.8, breaks=2)
    d.fine([(-10, 60), (6, 74), (16, 66)], ('fold', side), w=1.6)


def arm_l(d, side):
    lit = side == 'near'
    sk = P.skin if lit else P.skin_d
    fore = np.array([(-22, -6), (22, -8), (20, 80), (17, LL + 6), (-17, LL + 6), (-21, 80)])
    d.fill(fore, sk, ('fore', side))
    if lit:
        d.begin_clip(fore, ('fore_clip', side), jitter=0)
        d.fill(np.array([(-30, -10), (-8, -10), (-6, LL + 20), (-30, LL + 20)]), P.skin_d, ('fore_sh', side))
        d.end()
    tex.dash_rows(d, ('arm_hair', side), np.array([(-4, 30), (16, 30), (14, 130), (-4, 130)]), spacing=11,
                  dash=5, ang=1.25, w=1.1, color=P.fine, alpha=0.6)
    d.outline(fore, ('fore', side), w=3.6, breaks=2)
    # rolled cuff
    cuff = np.array([(-28, -16), (28, -18), (30, 18), (-28, 20)])
    d.fill(cuff, P.cream if lit else P.cream_d, ('cuff', side))
    tex.plaid(d, ('cuff_plaid', side), cuff, PLAID, spacing=20, band=6, alpha=0.55)
    d.outline(cuff, ('cuff', side), w=3.4, breaks=2)
    d.fine([(-20, 2), (20, 0)], ('cuff_roll', side), w=1.4)
