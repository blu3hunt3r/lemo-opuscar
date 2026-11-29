"""CAPTAIN GEORGE E. PICKETT, US Army, 9th Infantry, 34 in 1859.

Silhouette: lean and upright, chin always lifted, a forage cap tipped forward.
Memorable feature: long perfumed RINGLETS falling to his shoulders, and a black
moustache waxed UP at the tips (it rides above the upper lip so it clears a grin).
Small curling chin beard. Cobalt frock coat, brass buttons with one glint each,
sky-blue trousers with a dark stripe, sword at the hip. Smug by default.
Faces right (3/4). Head origin = base of the neck; y grows down.
"""
import numpy as np
from kit import ink as K
from kit import tex, face as F
from kit.palette import P
from kit.ink import INK, FINE

NAME = 'pickett'
HEAD_BOX = (-245, -515, 265, 95)
HEAD_PIVOT = (0, -30)
TILT = -5.0          # degrees: the chin is always a little lifted
HEAD_SCALE = 1.1    # oversized head


def _ringlet(d, key, pts, width, lobes, back=False):
    """A corkscrew curl: a lobed ink column with spiral sheen marks."""
    C = K.catmull_rom(np.asarray(pts, float))
    C, s, L = K.resample(C, 1.6 * d.pen)
    N = K.normals(C)
    u = s / L
    w = width * (0.72 + 0.28 * np.abs(np.sin(np.pi * lobes * u))) * (1 - 0.55 * u ** 3)
    left = C + N * (w / 2)[:, None]
    right = C - N * (w / 2)[:, None]
    poly = np.vstack([left, right[::-1]])
    d.fill_exact(poly, P.cobalt_dd if back else P.ink)
    d.ink(np.vstack([left, right[::-1][:1]]), (key, 'edgeL'), w=1.6, taper=(0.1, 0.6),
          color=P.ink)
    # spiral sheen: one slanted stroke per lobe, perfumed gloss
    for k in range(int(lobes)):
        uc = (k + 0.5) / lobes
        i = int(uc * (len(C) - 1))
        c = C[i]
        n = N[i]
        t = np.array([n[1], -n[0]])
        ww = w[i] * 0.42
        a = c + n * ww * 0.8 - t * ww * 0.35
        b = c - n * ww * 0.2 + t * ww * 0.45
        d.ink([a, (a + b) / 2 + t * ww * 0.12, b], (key, 'sheen', k), w=2.2 if not back else 1.6,
              color=P.cobalt if not back else P.cobalt_d, taper=(0.5, 0.5), wobble=0.05)


def head(d, e):
    jaw = F.jaw_for(e, hinge=(-30, -192), mouth_y=-172, chin_y=-112, max_deg=15)
    d.begin_group(transform=f'translate(0 -30) scale({HEAD_SCALE}) translate(0 30) rotate({TILT} 0 -30)')
    # ---------------------------------------------------------------- back ringlets (behind the head)
    for k, x in enumerate((-96, -74)):
        _ringlet(d, ('rl_back', k), [(x, -300), (x - 14, -200), (x - 6, -100), (x - 20, 10)], 28, 9, back=True)
    # ---------------------------------------------------------------- neck
    neck = np.array([(-30, 14), (-36, -40), (-34, -120), (10, -130), (30, -100), (30, -40), (26, 14)])
    d.fill(neck, P.skin, 'neck')
    tex.hard_shadow(d, 'neck_sh', neck, (-60, -110), (50, -60), (-60, 0), P.skin_d)
    d.ink(neck[4:7], 'neck_front', w=3.0, taper=(0.5, 0.3))
    # ---------------------------------------------------------------- head shape: lean oval, high cheekbones
    upper = np.array([(-50, -342), (-86, -318), (-98, -270), (-94, -222), (-74, -190)])
    jaw_back = jaw(np.array([(-74, -190), (-58, -160), (-32, -136)]), 0.6)
    lower = jaw(np.array([(-32, -136), (10, -118), (52, -110), (88, -112), (110, -122), (116, -142)]))
    front = np.array([(112, -168), (100, -190), (96, -226), (86, -262), (86, -296), (92, -318), (76, -344)])
    head_pts = np.vstack([upper, jaw_back[1:], lower[1:], jaw(front[:1]), front[1:]])
    d.fill(head_pts, P.skin, 'head')
    d.begin_clip(head_pts, 'head_clip', jitter=0.0)
    d.fill(np.array([(-140, -360), (-20, -360), (-36, -260), (-20, -200), (14, -170), (6, -120),
                     (-140, -80)]), P.skin_d, 'sh_back', jitter=1.0)
    # hollow under the high cheekbone: a crisp crescent
    d.fill(jaw(np.array([(16, -214), (52, -206), (78, -196), (60, -184), (26, -184), (10, -196)]), 0.3), P.skin_d,
           'sh_hollow', jitter=0.2)
    d.fill(jaw(np.array([(-40, -136), (50, -116), (120, -120), (130, -80), (-40, -80)])), P.skin_d, 'sh_jaw')
    # the visor throws a hard diagonal shadow across the brow
    tex.hard_shadow(d, 'visor_sh', head_pts, (-140, -300), (150, -312), (0, -420), P.skin_d)
    d.fill(np.array([(48, -230), (72, -232), (78, -224), (56, -222)]), P.skin_l, 'hl_cheekbone', jitter=0.2)
    d.fill(jaw(np.array([(96, -126), (112, -130), (114, -120), (100, -116)])), P.skin_l, 'hl_chin')
    d.end()
    tex.pores(d, 'pores', np.array([(20, -250), (80, -250), (84, -200), (24, -196)]), 22)
    tex.stubble(d, 'stub', jaw(np.array([(-20, -170), (60, -150), (110, -140), (100, -118), (0, -126)]), 0.8),
                40, alpha=0.4)
    # ---------------------------------------------------------------- ear
    ear = np.array([(-42, -262), (-70, -272), (-88, -248), (-84, -212), (-62, -200), (-44, -212)])
    d.fill(ear, P.skin, 'ear')
    d.fill(np.array([(-52, -256), (-74, -256), (-76, -222), (-58, -214)]), P.skin_d, 'ear_in')
    d.outline(ear, 'ear', w=3.2, breaks=2)
    d.ink([(-58, -250), (-72, -240), (-70, -220)], 'ear_fold', w=1.8, taper=(0.5, 0.6))
    # ---------------------------------------------------------------- outline
    d.ink(np.vstack([upper[1:], jaw_back[1:], lower[1:]]), 'head_ink', w=4.0, taper=(0.2, 0.3))
    d.ink(np.vstack([jaw(front[:1]), front[1:4]]), 'head_ink_front', w=3.4, taper=(0.3, 0.5))
    d.ink(front[3:], 'head_ink_brow', w=3.2, taper=(0.4, 0.2))
    # wrinkles: few, he's 34; a crease at the brow and a smile line
    d.fine([(44, -304), (66, -310), (86, -306)], 'brow_crease', w=1.4)
    d.fine(jaw(np.array([(100, -206), (82, -186), (70, -166), (68, -150)]), 0.5), 'naso', w=1.8)
    # ---------------------------------------------------------------- eyes, brows
    F.eye(d, 'eye_near', (40, -260), 22, 14, e, tilt=-0.04, lash_w=5.0, bags=1, crow=2, outer_sign=-1)
    F.eye(d, 'eye_far', (92, -264), 10, 12.5, e, tilt=0.05, lash_w=3.6, bags=1, far=True, outer_sign=1,
          lash_ticks=2)
    F.brow(d, 'brow_near', inner=(66, -290), outer=(10, -296), thick=11, e=e, spike=3.5, mid_lift=0.3)
    F.brow(d, 'brow_far', inner=(82, -292), outer=(104, -290), thick=8, e=e, spike=3, mid_lift=0.2)
    # ---------------------------------------------------------------- mouth (under the moustache)
    F.mouth(d, 'mouth', (60, -170), (114, -174), e, jaw, w=3.4, teeth_n=8, max_open=0.95)
    # chin beard: a small black curl that rides the jaw
    beard = jaw(np.array([(80, -150), (104, -150), (114, -130), (108, -104), (98, -88), (90, -104), (78, -128)]))
    tex.barbed(d, 'beard', beard, P.ink, spike=7, every=6, ink_w=0, jitter=0.5)
    curl = jaw(np.array([(100, -96), (94, -82), (102, -74), (110, -82), (104, -88)]))
    d.ink(curl, 'beard_curl', w=3.0, taper=(0.2, 0.7))
    # ---------------------------------------------------------------- nose: straight, long
    flare = e['nostril']
    nose = np.array([(86, -284), (102, -262), (118, -238), (134, -214), (136, -202), (124, -196),
                     (112, -196 + 2 * flare), (98, -200 - 2 * flare), (90, -214), (88, -250)])
    d.fill(nose, P.skin, 'nose')
    d.begin_clip(nose, 'nose_clip', jitter=0.0)
    d.fill(np.array([(80, -212), (150, -212), (150, -186), (80, -186)]), P.skin_d, 'nose_under')
    d.fill(np.array([(98, -262), (124, -226), (130, -214), (122, -216), (94, -254)]), P.skin_l, 'nose_ridge')
    d.end()
    d.ink(nose[:5], 'nose_ink', w=3.6, taper=(0.4, 0.2))
    d.ink(nose[4:9], 'nose_ink_b', w=3.0, taper=(0.2, 0.5))
    F.nostril(d, 'nostril', (114, -203), 5, 3, flare, tilt=0.1)
    # ---------------------------------------------------------------- moustache, waxed up at the tips
    # it rides high (above the upper lip) so a grin clears it
    stache = np.array([(50, -186), (74, -198), (96, -200), (118, -198), (136, -190), (128, -182), (110, -186),
                       (92, -184), (72, -182), (54, -178)])
    tex.barbed(d, 'stache', stache, P.ink, spike=4, every=6, ink_w=0, jitter=0.4,
               spike_side=lambda p: p[1] > -188)
    for k, (base, tip, curl_dir) in enumerate((((54, -184), (34, -206), -1), ((134, -190), (150, -214), 1))):
        b = np.array(base, float)
        t = np.array(tip, float)
        mid = (b + t) / 2 + np.array([0, 6])
        c1 = t + np.array([curl_dir * 6, -6])
        c2 = t + np.array([curl_dir * 10, 2])
        c3 = t + np.array([curl_dir * 3, 4])
        d.ink([b, mid, t, c1, c2, c3], ('stache_tip', k), w=4.4, taper=(0.05, 0.85), nib=0.0)
    d.fine([(80, -194), (100, -196)], 'stache_hair', w=1.1, color=P.cobalt, alpha=0.7)
    # ---------------------------------------------------------------- front ringlets + kepi
    for k, (x0, y0, x1) in enumerate(((-62, -306, -66), (-44, -300, -40))):
        _ringlet(d, ('rl_front', k), [(x0, y0), (x0 + 6, -230), (x1 - 4, -140), (x1 + 10, -40), (x1 + 2, 40)],
                 27, 10)
    _kepi(d)
    d.end()


def _kepi(d):
    # crown slumps forward over the visor
    crown = np.array([(-96, -330), (-102, -390), (-80, -438), (-20, -450), (54, -422), (96, -368), (92, -332)])
    d.fill(crown, P.cobalt_d, 'crown')
    d.begin_clip(crown, 'crown_clip', jitter=0.0)
    d.fill(np.array([(-130, -468), (-30, -468), (-50, -318), (-130, -318)]), P.cobalt_dd, 'crown_sh')
    d.fill(np.array([(0, -448), (40, -432), (80, -380), (60, -378), (24, -422)]), P.cobalt, 'crown_hl', jitter=0.3)
    d.end()
    d.ink([(-60, -422), (0, -402), (60, -394)], 'crown_fold', w=2.2, taper=(0.5, 0.5))
    d.outline(crown, 'crown', w=4.0, breaks=2)
    band = np.array([(-98, -352), (0, -360), (92, -354), (94, -324), (0, -328), (-96, -322)])
    d.fill(band, P.cobalt_dd, 'band')
    d.outline(band, 'band', w=3.0, breaks=2)
    # infantry bugle insignia in brass
    hx, hy = 40, -384
    horn = K.arc_pts(hx, hy, 15, 10, 0.3, 5.6, 14)
    d.ink(horn, 'horn', w=3.6, color=P.ochre, taper=(0.2, 0.5))
    d.ink([(hx + 14, hy - 4), (hx + 26, hy - 10)], 'horn_bell', w=4.4, color=P.ochre, taper=(0.1, 0.1))
    d.glint(hx + 8, hy - 8, 5, 'horn_glint')
    # leather visor jutting forward, one glint
    visor = np.array([(30, -330), (90, -336), (148, -322), (156, -312), (100, -310), (40, -316)])
    d.fill(visor, P.ink, 'visor')
    d.fill(np.array([(96, -328), (140, -320), (130, -318), (96, -322)]), P.cobalt_d, 'visor_sheen')
    d.glint(124, -306, 6, 'visor_glint')
    # chin strap
    d.ink([(-90, -322), (0, -318), (60, -322)], 'strap', w=2.4, taper=(0.1, 0.1))


# ====================================================================== body rig
HIP = (0, -380)
NECK = (8, -686)          # head pivot lands here
SH_NEAR = (46, -624)
SH_FAR = (-42, -630)
LU, LL = 164, 150
HAND_U = 92
BODY_BOX = (-190, -740, 200, 30)
ARM_U_BOX = (-40, -40, 40, LU + 30)
ARM_L_BOX = (-36, -30, 36, LL + 28)
SHOULDER_BOX = (-40, -30, 40, 30)


def body(d):
    # sword scabbard angled back from the far hip (behind the legs)
    scab = np.array([(-56, -390), (-46, -384), (-150, -110), (-162, -116)])
    d.fill(scab, P.ink, 'scabbard', smooth=False)
    d.fill(np.array([(-150, -118), (-162, -114), (-168, -100), (-156, -98)]), P.ochre, 'scab_tip', smooth=False)
    d.fill(np.array([(-80, -330), (-70, -326), (-74, -312), (-84, -316)]), P.ochre, 'scab_band', smooth=False)
    # far leg
    far_leg = np.array([(-60, -390), (-6, -390), (-16, -200), (-26, -56), (-70, -54), (-68, -200)])
    d.fill(far_leg, P.peri, 'far_leg')
    d.begin_clip(far_leg, 'fl_clip', jitter=0)
    d.fill(np.array([(-90, -400), (10, -400), (10, -40), (-90, -40)]), P.violet, 'fl_sh', alpha=0.6)
    d.end()
    d.outline(far_leg, 'far_leg', w=3.6, breaks=2)
    far_boot = np.array([(-74, -66), (-24, -66), (-8, -30), (6, 0), (-80, 2), (-82, -34)])
    d.fill(far_boot, P.ink, 'far_boot')
    # near leg with the dark stripe
    near_leg = np.array([(-12, -396), (56, -396), (62, -210), (58, -58), (12, -56), (4, -210)])
    d.fill(near_leg, P.peri, 'near_leg')
    d.begin_clip(near_leg, 'nl_clip', jitter=0)
    d.fill(np.array([(-20, -410), (14, -410), (22, -40), (-20, -40)]), P.violet, 'nl_sh', alpha=0.45)
    d.fill(np.array([(46, -400), (54, -400), (56, -50), (48, -50)]), P.cobalt_d, 'stripe', smooth=False)
    d.end()
    d.outline(near_leg, 'near_leg', w=3.8, breaks=2)
    d.fine([(26, -170), (40, -150), (52, -160)], 'knee', w=1.5)
    near_boot = np.array([(8, -68), (60, -68), (78, -40), (106, -20), (102, 2), (4, 2), (2, -36)])
    d.fill(near_boot, P.ink, 'near_boot')
    d.fill(np.array([(58, -56), (76, -36), (96, -22), (82, -20), (62, -38)]), P.cobalt_d, 'boot_sheen')
    d.glint(84, -28, 5, 'boot_glint')
    # frock coat: chest, waist, skirt to mid-thigh
    coat = np.array([(-64, -664), (10, -686), (68, -662), (78, -560), (70, -440), (84, -300), (-70, -296),
                     (-66, -440), (-74, -560)])
    d.fill(coat, P.cobalt, 'coat')
    d.begin_clip(coat, 'coat_clip', jitter=0)
    d.fill(np.array([(-110, -700), (-14, -700), (-26, -280), (-110, -280)]), P.cobalt_d, 'coat_sh')
    tex.hard_shadow(d, 'coat_skirt_sh', coat, (-90, -420), (100, -380), (0, -200), P.cobalt_d, alpha=0.7)
    d.end()
    d.outline(coat, 'coat', w=4.0, breaks=3)
    # skirt split and the front edge
    d.ink([(26, -680), (24, -560), (26, -440), (34, -302)], 'coat_front', w=2.8, taper=(0.3, 0.3))
    # belt with brass plate
    belt = np.array([(-70, -452), (74, -458), (74, -432), (-68, -426)])
    d.fill(belt, P.ink, 'belt', smooth=False)
    plate = np.array([(16, -462), (48, -463), (48, -428), (16, -427)])
    d.fill(plate, P.ochre, 'plate', smooth=False)
    d.outline(plate, 'plate', w=2.0, breaks=1, smooth=False)
    d.glint(38, -452, 5, 'plate_glint')
    # nine brass buttons, one glint each
    for k in range(7):
        y = -662 + k * 36
        x = 36 - k * 1.2
        if -470 < y < -425:
            continue
        d.dot(x, y, 5.2, P.ochre, ('btn', k))
        d.ink(np.vstack([K.ellipse_pts(x, y, 5.2, 5.2, 0, 10), K.ellipse_pts(x, y, 5.2, 5.2, 0, 10)[:1]]),
              ('btn_ink', k), w=1.4, taper=(0.1, 0.1))
        d.glint(x + 1.5, y - 1.5, 2.6, ('btn_glint', k))
    # stand collar
    col = np.array([(-30, -694), (12, -684), (44, -700), (44, -672), (10, -660), (-30, -668)])
    d.fill(col, P.cobalt_d, 'stand_collar')
    d.outline(col, 'stand_collar', w=2.8, breaks=2)
    d.fine([(-40, -540), (-20, -520)], 'coat_fold', w=1.6)
    d.fine([(50, -600), (60, -570)], 'coat_fold2', w=1.4)


def collar(d):
    col = np.array([(-26, -700), (12, -688), (46, -706), (46, -672), (12, -660), (-26, -672)])
    d.fill(col, P.cobalt_d, 'collar_front')
    d.outline(col, 'collar_front', w=2.8, breaks=2)
    d.fine([(-20, -682), (40, -686)], 'collar_seam', w=1.2, color=P.cobalt_dd, alpha=0.9)


def shoulder_near(d):
    # captain's shoulder strap: sky-blue field, brass border, two bars
    strap = np.array([(-30, -14), (28, -18), (30, 10), (-28, 14)])
    d.fill(strap, P.peri, 'strap', smooth=False)
    d.outline(strap, 'strap', w=2.4, breaks=2, smooth=False)
    d.ink(np.vstack([strap, strap[:1]]) * 0.82, 'strap_border', w=2.0, color=P.ochre, smooth=False,
          taper=(0.0, 0.0))
    for k, x in enumerate((-18, 18)):
        d.fill(np.array([(x - 3, -10), (x + 3, -10), (x + 3, 9), (x - 3, 9)]), P.ochre, ('bar', k), smooth=False)


def arm_u(d, side):
    lit = side == 'near'
    sleeve = np.array([(-30, -18), (28, -22), (32, 80), (26, LU + 8), (-24, LU + 10), (-30, 90)])
    d.fill(sleeve, P.cobalt if lit else P.cobalt_d, ('sleeve', side))
    if lit:
        d.begin_clip(sleeve, ('sl_clip', side), jitter=0)
        d.fill(np.array([(-40, -30), (-8, -30), (-12, LU + 20), (-40, LU + 20)]), P.cobalt_d, ('sl_sh', side))
        d.end()
    d.outline(sleeve, ('sleeve', side), w=3.8, breaks=2)
    d.fine([(-10, 60), (6, 74), (16, 66)], ('fold', side), w=1.6, color=P.cobalt_dd, alpha=0.9)


def arm_l(d, side):
    lit = side == 'near'
    fore = np.array([(-27, -8), (27, -10), (26, 80), (24, LL + 8), (-24, LL + 8), (-26, 80)])
    d.fill(fore, P.cobalt if lit else P.cobalt_d, ('fore', side))
    if lit:
        d.begin_clip(fore, ('fore_clip', side), jitter=0)
        d.fill(np.array([(-36, -20), (-8, -20), (-6, LL + 20), (-36, LL + 20)]), P.cobalt_d, ('fore_sh', side))
        d.end()
    d.outline(fore, ('fore', side), w=3.6, breaks=2)
    # cuff with a single brass button
    d.ink([(-24, LL - 8), (24, LL - 10)], ('cuff_line', side), w=2.2, color=P.cobalt_dd)
    d.dot(14, LL - 22, 4.2, P.ochre, ('cuff_btn', side))
