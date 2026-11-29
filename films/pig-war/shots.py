"""THE PIG WAR — the shot list as code.

Each shot starts on the first word of its clause (a few frames early), so the
picture changes with the voice. Each Shot: set + light, a camera, actors keyed to
word times, small moving things, sound cues (sfx()).
"""
import numpy as np
from kit import anim as AN
from kit.raster import T, R, S
import engine as E
from engine import Shot, Cam
from stage import Actor, pig, animal, puff, flyaway, clod, pop_in, word, line

LEAD = 0.12


def at_word(l, w):
    return word(l, w) - LEAD


# ====================================================================== helpers
def hand_pos(ctx, mod, pose, at, scale, flip=False, side='near'):
    """World position of a lead's wrist (for framing inserts)."""
    m = E.mod('cast.' + mod)
    p = ctx.at(at)
    g = pose.get
    sgn = -1 if flip else 1
    hip = np.array(m.HIP, float)
    pre = 'n' if side == 'near' else 'f'
    sh = np.array(m.SH_NEAR if side == 'near' else m.SH_FAR, float)
    M = T(p[0], p[1]) @ S(ctx.cs * scale) @ S(sgn, 1) @ T(g('x'), g('y')) @ T(*hip) @ R(g('lean')) @ T(*-hip)
    M = M @ T(*sh) @ R(-g(pre + '_sh')) @ T(0, m.LU) @ R(-g(pre + '_el')) @ T(0, m.LL)
    return M @ np.array([0, 0, 1.0])


def hand_matrix(ctx, mod, pose, at, scale, flip=False, side='near'):
    """World matrix of a lead's hand frame (wrist origin, fingers along +x)."""
    m = E.mod('cast.' + mod)
    p = ctx.at(at)
    g = pose.get
    sgn = -1 if flip else 1
    hip = np.array(m.HIP, float)
    pre = 'n' if side == 'near' else 'f'
    sh = np.array(m.SH_NEAR if side == 'near' else m.SH_FAR, float)
    M = T(p[0], p[1]) @ S(ctx.cs * scale) @ S(sgn, 1) @ T(g('x'), g('y')) @ T(*hip) @ R(g('lean')) @ T(*-hip)
    M = M @ S(g('sx'), g('sy'))
    return M @ T(*sh) @ R(-g(pre + '_sh')) @ T(0, m.LU) @ R(-g(pre + '_el')) @ T(0, m.LL) @ R(np.pi / 2 - g(pre + '_wr'))


def flake_draw(d):
    from kit.palette import P
    d.dot(0, 0, 7, P.cream, 'flake')


def snow(ctx, t, t0, ref, n=46, speed=230, spread=(1500, 2300)):
    for k in range(n):
        rk = np.random.default_rng(1000 + k)
        x0 = ref[0] - spread[0] / 2 + rk.uniform(0, spread[0])
        y0 = ref[1] - spread[1] / 2 + ((rk.uniform(0, spread[1]) + (t - t0) * speed * rk.uniform(0.7, 1.3)) % spread[1])
        ctx.drawing(('flake',), flake_draw, (-10, -10, 10, 10), (0, 0), (x0 + 24 * np.sin(t * 1.7 + k), y0),
                    scale=rk.uniform(0.7, 1.6) / ctx.cs, depth=1.0)


def farm_scale(y):
    import sets.farm as FM
    return FM.scale_at(y)


def muzzle_draw(d):
    """A cannon seen muzzle-on, poking out of the gunport toward the lens."""
    from kit import ink as K
    from kit.palette import P
    R0 = 150
    d.fill(K.ellipse_pts(0, 0, R0 * 1.0, R0 * 0.96, 0, 40), P.cobalt_dd, 'ring')
    d.fill(K.ellipse_pts(-12, -14, R0 * 0.9, R0 * 0.86, 0, 40), P.cobalt_d, 'ring_lit')
    # salmon rim light from the lantern, hard edged
    d.begin_clip(K.ellipse_pts(0, 0, R0, R0 * 0.96, 0, 40), 'rimclip', jitter=0)
    d.fill(np.array([(40, -400), (400, -400), (400, 400), (150, 400), (60, 60)]), P.salmon_light, 'rim', alpha=0.85)
    d.end()
    d.outline(K.ellipse_pts(0, 0, R0, R0 * 0.96, 0, 40), 'ring', w=4.2, breaks=2)
    d.fill(K.ellipse_pts(4, 6, R0 * 0.62, R0 * 0.6, 0, 36), P.cobalt_dd, 'face')
    d.outline(K.ellipse_pts(4, 6, R0 * 0.62, R0 * 0.6, 0, 36), 'face', w=3.0, breaks=2)
    d.fill(K.ellipse_pts(8, 10, R0 * 0.42, R0 * 0.4, 0, 32), P.ink, 'bore')
    d.fine(K.arc_pts(4, 6, R0 * 0.8, R0 * 0.78, 3.6, 5.6, 14), 'band', w=1.8)
    d.glint(70, -78, 18, 'glint', color=P.pink_light)


# ====================================================================== S01 hook: cannon
class S01(Shot):
    id = 'S01'
    set = 'gunport'
    light = 'night'
    whip_out = ('zoom', +1)

    def setup(self):
        sm = self.setmod
        mz = np.array(sm.SPOTS['muzzle'], float)
        self.mz = mz
        self.t_run = word('L01', 'empires') - self.start
        self.t_war = word('L01', 'war') - self.start
        self.c = Cam(mz[0] - 30, mz[1] - 60, 1.45, -0.04).key(self.t_run, mode='snap', z=1.95, cx=mz[0] - 10,
                                                             cy=mz[1] - 30, r=0.0, amp=0.12).key(
            self.t_war, mode='snap', z=2.45, cx=mz[0], cy=mz[1] - 10, amp=0.14).shake(self.t_war, 10, 0.3).drift_by(4, 3, 0.6)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        mz = self.mz
        x = lt - self.t_run
        if x < 0:
            run = 0.35
        else:
            run = 1.0 + 0.16 * np.exp(-x / 0.09) * np.cos(2 * np.pi * x / 0.3)
            run = 0.35 + 0.65 * min(1.0, x / 0.06) * run if x < 0.06 else run
        ctx.drawing(('muzzle',), muzzle_draw, (-170, -170, 170, 170), (0, 0), mz + np.array([0, 6 * (1 - run)]),
                    scale=(0.62 + 0.55 * run) / ctx.cs)
        ls = ctx.at('linstock')
        sway = np.array([6 * np.sin(lt * 5), 5 * np.sin(lt * 3.3)])
        Ml = ctx.prop('linstock', ls + sway + np.array([30, 40]), scale=1.0, rot=-0.15)
        # sparks and a smoke wisp from the slow-match
        import cast.extras  # noqa: F401  (warm import)
        em = ls + sway + np.array([30, 40]) + np.array([36 * 0.7, -336 * 0.7])
        for k in range(5):
            rk = np.random.default_rng(int(t * 15) * 7 + k)
            ph = (lt * 2.5 + k / 5) % 1.0
            ctx.drawing(('spark',), lambda d: d.dot(0, 0, 4, '#f6b3a0', 'sp'), (-6, -6, 6, 6), (0, 0),
                        em + np.array([rk.uniform(-30, 30) * ph, -90 * ph + 40 * ph * ph]), scale=1 / ctx.cs,
                        alpha=1 - ph)
        puff(ctx, t, self.start + 0.05, em + np.array([0, -20]), scale=0.35, drift=(40, -220), life=1.6, kind='steam')
        if 'lantern' in ctx.sm.SPOTS:
            ctx.prop('lantern', 'lantern', scale=1.0, rot=0.12 * np.sin(lt * 2.6))

    def sfx(self):
        return [(self.start + self.t_run, 'cannon_run', 1.0, -0.1), (self.end - 0.12, 'whoosh', 0.8, 0.0)]


# ====================================================================== S02 the pig
class S02(Shot):
    id = 'S02'
    set = 'farm'
    light = 'day'
    whip_in = ('zoom', +1)
    whip_out = ('blur', (0, -900))

    def setup(self):
        self.tp = word('L01', 'pig')
        lt_pig = self.tp - self.start
        self.c = Cam(40, 380, 1.4).key(lt_pig, mode='snap', cx=90, cy=330, z=1.8, amp=0.12).drift_by(6, 5, 0.5)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        sc = farm_scale(760)
        caught = t >= self.tp
        chew = 0.32 * (0.5 + 0.5 * np.sin(2 * np.pi * 4.0 * AN.twos(t))) if not caught else 0.0
        expr = 'shock' if caught else ('blink' if 0.42 < lt < 0.52 else 'neutral')
        pig(ctx, (-350, 700), t, 'stand', expr, potato=True, scale=sc, head_rot=-0.16 if caught else -0.08,
            open=(0.95 if caught else chew), gaze=(-0.3, -0.1), ear_flick=(0.3 if 0.2 < lt < 0.3 else 0.0))

    def sfx(self):
        return [(self.tp, 'oink', 1.0, 0.1), (self.end - 0.12, 'whoosh', 0.8, 0)]


# ====================================================================== S03 the map
class S03(Shot):
    id = 'S03'
    set = 'map'
    light = 'day'
    whip_in = ('blur', (0, -900))
    whip_out = ('zoom', +1)

    def setup(self):
        sm = self.setmod
        isl = np.array(sm.SPOTS['island'], float)
        self.isl = isl
        tsj = at_word('L02', 'San') - self.start
        self.tb = word('L02', 'Britain')
        self.ta = word('L02', 'America')
        self.c = Cam(isl[0], isl[1] + 60, 0.95).key(tsj, mode='snap', z=1.45, cx=isl[0], cy=isl[1], amp=0.1).key(
            self.tb - self.start, mode='ease', dur=1.4, z=1.6).drift_by(5, 5, 0.3)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        sm = ctx.sm
        ctx.draw_layers(None)
        # both claims ink themselves: Britain's line in Rosario Strait, America's in Haro Strait
        if hasattr(sm, 'border') and not ctx.dry:
            from kit.draw import Draw
        for which, t0 in (('rosario', self.tb), ('haro', self.ta)):
            prog = float(np.clip((t - t0) / 0.9, 0, 1))
            if prog > 0:
                ctx.drawing(('mapborder', which, round(prog, 2)),
                            lambda d, w=which, p=round(prog, 2): sm.border(d, w, p),
                            sm.LAYERS[-1]['box'] if False else _map_box(sm), (0, 0), (0, 0), scale=1 / ctx.cs)
        for name, t0, spot in (('pin_uk', self.tb, 'pin_uk'), ('pin_us', self.ta, 'pin_us')):
            s = pop_in(t, t0)
            if s > 0:
                wob = 0.12 * np.sin((t - t0) * 9) * np.exp(-(t - t0) * 2.5)
                ctx.prop(name, spot, scale=s / ctx.cs * 1.15, rot=wob - (0.12 if name == 'pin_uk' else -0.1))

    def sfx(self):
        return [(self.tb, 'pin', 1.0, -0.2), (self.ta, 'pin', 1.0, 0.2), (self.end - 0.12, 'whoosh', 0.8, 0)]


def _map_box(sm):
    xs = [L['box'] for L in sm.LAYERS]
    return (min(b[0] for b in xs), min(b[1] for b in xs), max(b[2] for b in xs), max(b[3] for b in xs))


# ====================================================================== S04 Cutlar enters, nose first
class S04(Shot):
    id = 'S04'
    set = 'farm'
    light = 'day'
    whip_in = ('zoom', -1)
    whip_out = ('blur', (0, 260))

    def setup(self):
        t0, t1 = self.start, self.end
        self.hop = word('L03', 'Cutlar')
        a = self.a = Actor('cutlar', 4, t0, t1, x=-640.0, lean=0.0, n_sh=0.62, n_el=2.35, n_wr=0.25, n_hand='grip',
                           f_sh=-0.12, f_el=0.25, f_hand='relaxed', expr='neutral')
        a.key(word('L03', 'Lyman') - 0.05, lean=0.16, head=0.1, head_dx=10)
        a.key(self.hop, x=-300.0, lean=0.0, head=0.0, head_dx=0.0, expr='joy', f_sh=-0.25, f_el=0.6)
        a.key(word('L03', 'American'), expr='smug', head=-0.12, sy=1.03, f_sh=-0.5, f_el=1.9, f_hand='fist')
        a.key(word('L03', 'settler'), expr='joy', head=-0.05)
        a.chuckle(word('L03', 'settler') + 0.1)
        lt_hop = self.hop - t0
        self.c = Cam(120, -170, 0.98).key(lt_hop, mode='ease', dur=0.55, cx=-170, cy=-190, z=1.08).drift_by(7, 4, 0.25)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        p = self.a.pose(t)
        ctx.char('cutlar', p, (p.get('x'), 300), held={'near': ctx.held('hoe', 30, -5, -0.72, 1.0, under=True)})
        flyaway(ctx, t, 99, (430, -292), (0, 0), seed=1, scale=0.55, flip=True)
        flyaway(ctx, t, 99, (20, -292), (0, 0), seed=2, scale=0.5)

    def sfx(self):
        return [(self.end - 0.12, 'whoosh', 0.7, 0)]


# ====================================================================== S05 the potato
class S05(Shot):
    id = 'S05'
    set = 'farm'
    light = 'day'
    whip_in = ('blur', (0, 260))
    whip_out = ('blur', (420, 0))

    def setup(self):
        t0, t1 = self.start, self.end
        a = self.a = Actor('cutlar', 5, t0, t1, n_sh=0.25, n_el=0.5, n_hand='pinch', f_sh=-0.35, f_el=1.7,
                           f_hand='fist', expr='neutral', head=0.08)
        a.key(word('L03', 'one'), n_sh=0.95, n_el=1.7, head=-0.04, expr='joy')
        a.key(word('L03', 'thing'), n_sh=0.9, n_el=2.0, expr='smug', head=-0.1)
        a.key(word('L03', 'his'), n_sh=0.35, n_el=2.45, n_wr=0.4, expr='joy', head=0.06)
        a.key(word('L03', 'potato'), n_sh=0.42, n_el=2.3, n_wr=0.1)
        a.key(word('L03', 'patch') + 0.1, n_sh=0.95, n_el=1.9, n_wr=-0.2, expr='joy', f_squint=0.7, head=-0.1)
        a.chuckle(word('L03', 'patch'), 0.7)
        self.c = Cam(20, -260, 1.62).key(t1 - t0, mode='ease', dur=t1 - t0, z=1.85, cy=-290, cx=40).drift_by(5, 4, 0.3)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        p = self.a.pose(t)
        # polishing: a little circle while the hand is at the chest
        if word('L03', 'his') <= t < word('L03', 'patch'):
            ph = (t - word('L03', 'his')) * 2 * np.pi * 3.2
            p['n_sh'] += 0.06 * np.sin(ph)
            p['n_el'] += 0.08 * np.cos(ph)
        ctx.char('cutlar', p, (0, 300), held={'near': ctx.held('potato_a', 52, 0, 0.3, 1.0)})

    def sfx(self):
        return [(word('L03', 'patch'), 'ding', 0.5, 0.1), (self.end - 0.12, 'whoosh', 0.7, 0)]


# ====================================================================== S06 the pig digs; Cutlar reacts
class S06(Shot):
    id = 'S06'
    set = 'farm'
    light = 'day'
    zone = 'bottom'
    whip_in = ('blur', (420, 0))
    whip_out = ('blur', (520, 0))

    def setup(self):
        t0, t1 = self.start, self.end
        a = self.a = Actor('cutlar', 6, t0, t1, n_sh=0.2, n_el=0.4, f_sh=-0.2, f_el=0.3, expr='neutral')
        a.key(word('L04', 'pig'), expr='shock', head=-0.22, head_dy=-12, n_sh=2.3, n_el=0.6, n_hand='open',
              f_sh=2.0, f_el=0.8, f_hand='open', lean=-0.06)
        a.key(word('L04', 'digging'), expr='anger', head=0.12, head_dx=14, head_dy=0, lean=0.08, n_sh=1.1, n_el=1.9,
              n_hand='fist', f_sh=0.3, f_el=1.6, f_hand='fist')
        self.c = Cam(-40, 260, 1.02).key(t1 - t0, mode='ease', dur=t1 - t0, z=1.12, cy=300).drift_by(6, 4, 0.4)
        self.digs = [t0 + 0.15 + k * 0.27 for k in range(6)]

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        p = self.a.pose(t)
        ctx.char('cutlar', p, (-330, 170), scale=farm_scale(170))
        sc = farm_scale(760) * 0.92
        bob = 0.12 * np.sin(2 * np.pi * 3.6 * AN.twos(t))
        pig(ctx, (-170, 790), t, 'root', 'neutral', potato=False, scale=sc, head_rot=bob, open=0.3 + 0.2 * bob)
        for k, td in enumerate(self.digs):
            clod(ctx, t, td, (250 + 30 * (k % 2), 700), (120 + 90 * (k % 3), -1000 - 120 * (k % 2)),
                 'dirt_a' if k % 2 else 'dirt_b', scale=0.75, spin=3 + k)

    def sfx(self):
        return [(word('L04', 'pig'), 'sting_small', 0.7, -0.2), (self.end - 0.12, 'whoosh', 0.7, 0)]


# ====================================================================== S07 Griffin at the fence
class S07(Shot):
    id = 'S07'
    set = 'farm'
    light = 'day'
    whip_in = ('blur', (520, 0))
    whip_out = ('zoom', +1)

    def setup(self):
        t0, t1 = self.start, self.end
        g = self.g = Actor('griffin', 7, t0, t1, n_sh=0.5, n_el=1.25, n_hand='relaxed', f_sh=0.6, f_el=1.2,
                           f_hand='relaxed', lean=0.06, expr='neutral')
        g.key(word('L05', 'British'), expr='smug', head=-0.12)
        g.key(word('L05', 'next'), n_sh=-0.6, n_el=1.7, n_hand='point', n_wr=0.3)
        g.key(word('L05', 'managed'), n_sh=2.7, n_el=1.45, n_hand='relaxed', head=-0.05, expr='smug')
        g.key(word('L05', 'Griffin'), expr='joy', head=-0.16, n_sh=0.5, n_el=1.25)
        g.chuckle(word('L05', 'Griffin') + 0.05, 0.8)
        self.c = Cam(500, -240, 2.05, -0.02).key(t1 - t0, mode='ease', dur=t1 - t0, cx=540, cy=-260, z=2.3,
                                                 r=0.015).drift_by(5, 4, 0.3)
        self.trot0 = t0 + 0.35
        self.trot1 = t0 + 1.35

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        ctx.draw_layers('pasture')
        animal(ctx, 'sheep_b', (700, -150), t, scale=0.5 * farm_scale(-150) / 0.5, flip=True,
               bob=4 * abs(np.sin(t * 2.2)))
        animal(ctx, 'sheep_a', (240, -190), t, scale=0.45, bob=3 * abs(np.sin(t * 1.7 + 1)))
        gp = self.g.pose(t)
        ctx.char('griffin', gp, (590, 6), scale=farm_scale(6), flip=True)
        ctx.draw_layers('mid')
        x = float(np.interp(t, [self.trot0, self.trot1], [-160, 60]))
        moving = self.trot0 <= t < self.trot1
        fr = ('trot_a' if int(t * 15) % 2 == 0 else 'trot_b') if moving else 'stand'
        expr = 'joy' if t > self.trot1 else 'neutral'
        pig(ctx, (x, 120), t, fr, expr, potato=True, scale=farm_scale(120) * 0.85, head_rot=(-0.3 if t > self.trot1 else 0))

    def sfx(self):
        return [(word('L05', 'Griffin'), 'ding_gold', 0.6, 0.25), (self.end - 0.12, 'whoosh', 0.7, 0)]


# ====================================================================== S08 Cutlar loses it (CU)
class S08(Shot):
    id = 'S08'
    set = 'farm'
    light = 'day'
    whip_in = ('zoom', +1)
    whip_out = ('blur', (0, 500))

    def setup(self):
        t0, t1 = self.start, self.end
        self.tl = word('L06', 'loses')
        a = self.a = Actor('cutlar', 8, t0, t1, expr='neutral', n_sh=0.15, n_el=0.3)
        a.key(word('L06', 'morning'), expr='neutral', f_lid=0.55, head=0.04)
        a.key(self.tl, expr='anger', head=0.13, head_dx=18, n_sh=1.5, n_el=1.7, n_hand='fist', lean=0.04)
        a.key(word('L06', 'it'), n_sh=1.7, n_el=1.5, head=0.16)
        self.c = Cam(20, -330, 2.35).key(self.tl - t0, mode='snap', z=2.85, cy=-345, cx=30, amp=0.12).drift_by(4, 3, 0.5)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        ctx.blur_bg(7)
        ctx.char('cutlar', self.a.pose(t), (-40, 300))

    def sfx(self):
        return [(self.tl, 'sting', 0.8, 0), (self.end - 0.1, 'whoosh', 0.7, 0)]


# ====================================================================== S09 the shot
class S09(Shot):
    id = 'S09'
    set = 'farm'
    light = 'day'
    whip_in = ('blur', (0, 500))
    whip_out = ('blur', (-500, 0))

    def setup(self):
        t0, t1 = self.start, self.end
        self.bang = word('L06', 'pig')
        a = self.a = Actor('cutlar', 9, t0, t1, expr='anger', n_sh=1.3, n_el=0.25, n_wr=0.0, n_hand='grip',
                           f_sh=1.45, f_el=0.15, f_hand='grip', head=0.14, lean=0.05, f_squint=0.6)
        a.key(self.bang, lean=-0.14, head=-0.2, n_sh=1.85, f_sh=1.6, expr='shock')
        a.key(self.bang + 0.35, lean=0.0, head=0.0, n_sh=1.3, f_sh=1.15, expr='smug', mode='ease', dur=0.4)
        self.c = Cam(-40, -120, 1.12).shake(self.bang - t0, 22, 0.45).drift_by(5, 4, 0.4)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        p = self.a.pose(t)
        Mw = ctx.char('cutlar', p, (-260, 300), held={'near': ctx.held('rifle', 40, 0, 0.02, 1.0, under=True)})
        pa = self.a.pose(self.bang - 0.02)
        Mh = hand_matrix(ctx, 'cutlar', pa, (-260, 300), 1.0)
        part = ctx.prop_part('rifle')
        mzl = Mh @ T(40, 0) @ R(0.02) @ T(-part.pivot[0], -part.pivot[1]) @ np.array([612.0, -20.0, 1.0])
        puff(ctx, t, self.bang, (mzl[0] + 30, mzl[1] - 10), scale=1.3, drift=(150, -170), life=1.0)
        for k, (sx, sy) in enumerate(((-280, -292), (20, -292), (420, -292))):
            flyaway(ctx, t, self.bang + 0.04 * k, (sx, sy), (300 + 140 * k, -500 - 80 * k), seed=10 + k,
                    scale=0.55, flip=(k == 1))

    def sfx(self):
        return [(self.bang, 'bang', 1.0, 0.2), (self.end - 0.1, 'whoosh', 0.7, 0)]


# ====================================================================== S10 the coin (insert)
class S10(Shot):
    id = 'S10'
    set = 'farm'
    light = 'day'
    whip_in = ('blur', (-500, 0))
    whip_out = ('zoom', -1)

    def setup(self):
        t0, t1 = self.start, self.end
        a = self.a = Actor('cutlar', 10, t0, t1, expr='fear', n_sh=1.15, n_el=0.55, n_wr=-0.45, n_hand='offer')
        a.key(word('L07', 'offers'), n_sh=1.32, n_el=0.4, n_wr=-0.5)
        a.key(word('L07', 'pay'), n_sh=1.28, n_el=0.45, n_wr=-0.35)
        self.c = None

    def cam(self, lt):
        if self.c is None:
            return dict(cx=200, cy=-120, z=3.0, r=0.0)
        return self.c(lt)

    def actors(self, ctx, t, lt):
        p = self.a.pose(t)
        if self.c is None:
            hp = hand_pos(ctx, 'cutlar', self.a.pose(self.start + 0.5), (-160, 300), 1.0)
            self.c = Cam(hp[0] + 40, hp[1] + 10, 3.1).key(self.end - self.start, mode='ease', dur=self.end - self.start,
                                                          z=3.45).drift_by(4, 3, 0.6)
        ctx.blur_bg(9)
        nerv = 0.05 * np.sin(t * 31) * (t > word('L07', 'pay'))
        p['n_wr'] = p['n_wr'] + nerv
        ctx.char('cutlar', p, (-160, 300), held={'near': ctx.held('coin', 46, -28, 0.0, 1.0)})

    def sfx(self):
        return [(word('L07', 'offers') + 0.05, 'coin', 0.9, 0.1), (self.end - 0.1, 'whoosh', 0.6, 0)]


# ====================================================================== S11 Griffin wants $100 (two-shot)
class S11(Shot):
    id = 'S11'
    set = 'farm'
    light = 'day'
    whip_in = ('zoom', -1)
    whip_out = ('blur', (-420, 0))

    def setup(self):
        t0, t1 = self.start, self.end
        tw = word('L07', 'wants')
        th = word('L07', '$100')
        g = self.g = Actor('griffin', 11, t0, t1, expr='anger', n_sh=0.6, n_el=1.2, f_sh=0.6, f_el=1.2, lean=0.08)
        g.key(tw, f_mouth='open', f_open=0.75, f_teeth=1.0, n_sh=2.4, n_el=0.5, n_hand='fist', head=0.08)
        g.key(th, f_open=1.0, head=-0.08, n_sh=2.6, n_el=0.35, n_hand='open', lean=0.12)
        g.key(th + 0.5, f_open=0.4, head=0.05)
        c = self.c_ = Actor('cutlar', 12, t0, t1, expr='neutral', n_sh=0.9, n_el=0.6, n_hand='offer', head=0.05)
        c.key(tw, expr='fear', lean=-0.08, head=-0.12)
        c.key(th, expr='shock', lean=-0.14, head=-0.22, n_sh=2.2, n_el=0.4, n_hand='open', f_sh=1.8, f_el=0.6,
              f_hand='open')
        self.c = Cam(300, -210, 1.32).key(th - t0, mode='snap', z=1.55, cx=330, cy=-230, amp=0.1).drift_by(5, 4, 0.4)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        ctx.draw_layers('pasture')
        gp = self.g.pose(t)
        shake = 0.12 * np.sin(t * 40) if t > word('L07', 'wants') else 0
        gp['n_sh'] += shake
        ctx.char('griffin', gp, (600, 6), scale=farm_scale(6) * 1.15, flip=True)
        ctx.draw_layers('mid')
        ctx.char('cutlar', self.c_.pose(t), (110, 230), scale=farm_scale(230))

    def sfx(self):
        return [(word('L07', '$100'), 'hit', 0.8, 0.2), (self.end - 0.1, 'whoosh', 0.6, 0)]


# ====================================================================== S12 Cutlar refuses
class S12(Shot):
    id = 'S12'
    set = 'farm'
    light = 'day'
    whip_in = ('blur', (-420, 0))
    whip_out = ('zoom', +1)

    def setup(self):
        t0, t1 = self.start, self.end
        tr = word('L08', 'refuses')
        a = self.a = Actor('cutlar', 13, t0, t1, expr='neutral', n_sh=0.3, n_el=0.5, f_sh=0.2, f_el=0.5)
        a.key(word('L08', 'Cutlar'), n_sh=1.15, n_el=1.15, n_wr=0.55, n_hand='open', f_sh=0.2, f_el=1.7,
              f_hand='fist', expr='smug', head=-0.13)
        a.shake(tr, 0.7, 0.1)
        a.key(tr + 0.4, f_lid=0.75, head=-0.18)
        self.c = Cam(10, -300, 2.0).key(t1 - t0, mode='ease', dur=t1 - t0, z=2.15).drift_by(5, 3, 0.5)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        ctx.blur_bg(5)
        ctx.char('cutlar', self.a.pose(t), (-30, 300))

    def sfx(self):
        return [(self.end - 0.1, 'whoosh', 0.6, 0)]


# ====================================================================== S13 the warrant
class S13(Shot):
    id = 'S13'
    set = 'farm'
    light = 'day'
    whip_in = ('zoom', +1)
    whip_out = ('blur', (0, -700))

    def setup(self):
        t0, t1 = self.start, self.end
        self.slap = word('L08', 'threaten')
        self.peek = word('L08', 'arrest')
        pf = np.array(self.setmod.SPOTS['post_face'], float)
        self.pf = pf
        a = self.a = Actor('cutlar', 14, t0, t1, expr='fear', head=0.1, n_sh=0.3, n_el=1.9, n_hand='open')
        a.key(self.peek, expr='shock', head=-0.15, n_sh=0.5, n_el=2.3)
        self.c = Cam(pf[0], pf[1] + 10, 2.4).key(self.slap - t0, mode='snap', z=2.65, amp=0.12).key(
            self.peek - t0, mode='ease', dur=0.5, z=1.85, cx=pf[0] - 140, cy=pf[1] - 30).drift_by(4, 3, 0.5)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        pf = self.pf
        x = float(np.clip((t - self.start) / max(0.2, self.slap - self.start), 0, 1)) ** 1.6
        if x > 0:
            p0 = pf + np.array([520, -620])
            pos = p0 + (pf - p0) * AN.ease(x)
            rot = 0.9 * (1 - x) - 0.05
            sc = 1.0 / ctx.cs * (1 + (0.18 * np.exp(-(t - self.slap) / 0.08) if t >= self.slap else 0))
            ctx.prop('warrant', pos, scale=sc, rot=rot)
        puff(ctx, t, self.slap, pf + np.array([-60, 80]), scale=0.4, drift=(-60, -40), life=0.5)
        if t > self.peek - 0.25:
            y = float(np.interp(t, [self.peek - 0.25, self.peek], [520, 300]))
            ctx.char('cutlar', self.a.pose(t), (pf[0] - 420, y + 140), scale=0.85)

    def sfx(self):
        return [(self.slap, 'slap', 1.0, 0.2), (self.end - 0.1, 'whoosh', 0.7, 0)]


# ====================================================================== S14 soldiers land
class S14(Shot):
    id = 'S14'
    set = 'beach'
    light = 'day'
    whip_in = ('blur', (0, -700))
    whip_out = ('blur', (0, 400))

    def setup(self):
        t0, t1 = self.start, self.end
        b = np.array(self.setmod.SPOTS['boat'], float)
        self.b = b
        self.land = t0 + 0.45
        self.c = Cam(b[0] + 120, b[1] - 420, 1.0).key(t1 - t0, mode='ease', dur=t1 - t0, cy=b[1] - 640,
                                                    z=0.92).drift_by(6, 4, 0.4)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        b = self.b
        x = float(np.interp(t, [self.start, self.land], [b[0] - 520, b[0]]))
        bump = -6 * np.exp(-(t - self.land) / 0.1) * np.sin((t - self.land) * 40) if t > self.land else 0
        ctx.prop('rowboat', (x, b[1] + bump), scale=1.0)
        for k in range(5):
            tk = self.land + 0.12 + k * 0.18
            if t < tk:
                continue
            u = min(1.0, (t - tk) / 1.1)
            px = b[0] - 300 + 140 * k + 380 * u
            py = b[1] - 30 - 520 * u
            fr = 'us_soldier_b' if int(t * 15 + k) % 2 else 'us_soldier_a'
            sc = 0.78 * (1 - 0.28 * u)
            ctx.extra(fr, (px, py), scale=sc, bob=10 * abs(np.sin((t - tk) * 7)), t=t)
        if hasattr(ctx.sm, 'flag') and 'flag' in ctx.sm.SPOTS:
            f = ctx.at('flag')
            ctx.drawing(('flag', 'us', round(AN.twos(t), 3)), lambda d, tt=AN.twos(t): ctx.sm.flag(d, tt, 0, 0, 'us'),
                        (-60, -620, 420, 60), (0, 0), f, scale=1 / ctx.cs)

    def sfx(self):
        return [(self.land, 'boat_grind', 1.0, -0.1), (self.end - 0.1, 'whoosh', 0.6, 0)]


# ====================================================================== S15 Pickett
class S15(Shot):
    id = 'S15'
    set = 'beach'
    light = 'day'
    whip_in = ('blur', (0, 400))
    whip_out = ('zoom', +1)

    def setup(self):
        t0, t1 = self.start, self.end
        a = self.a = Actor('pickett', 15, t0, t1, expr='smug', head=-0.12, n_sh=0.25, n_el=0.4, f_sh=-0.4,
                           f_el=1.9, f_hand='fist')
        a.key(word('L10', 'Pickett'), n_sh=2.75, n_el=0.15, n_hand='point', head=-0.2, expr='joy')
        a.key(word('L10', 'lands'), n_sh=2.6, n_el=0.3, expr='smug')
        a.key(word('L10', '64'), n_sh=1.6, n_el=0.4, n_hand='point', head=-0.15)
        a.chuckle(word('L10', 'men') + 0.05, 0.6)
        p = np.array(self.setmod.SPOTS['pickett'], float)
        self.p = p
        self.c = Cam(p[0] + 20, p[1] - 470, 1.45, 0.02).key(t1 - t0, mode='ease', dur=t1 - t0, z=1.7,
                                                           cy=p[1] - 500, r=-0.01).drift_by(4, 4, 0.35)
        self.pops = [word('L10', '64') + k * 0.09 for k in range(6)]

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        p = self.p
        for k, tk in enumerate(self.pops):
            s = pop_in(t, tk)
            if s <= 0:
                continue
            ctx.extra('us_soldier_a', (p[0] - 520 + 210 * k - (40 if k > 2 else 0), p[1] - 120 - 30 * (k % 2)),
                      scale=0.62 * s, t=t, flip=(k % 2 == 1))
        if hasattr(ctx.sm, 'flag'):
            ctx.drawing(('flag', 'us', round(AN.twos(t), 3)), lambda d, tt=AN.twos(t): ctx.sm.flag(d, tt, 0, 0, 'us'),
                        (-60, -620, 420, 60), (0, 0), (p[0] + 380, p[1] - 160), scale=1.2 / ctx.cs)
        ctx.char('pickett', self.a.pose(t), p, scale=1.0)

    def sfx(self):
        return [(word('L10', 'Pickett'), 'shing', 0.7, 0.1), (self.end - 0.1, 'whoosh', 0.7, 0)]


# ====================================================================== S16 warships
class S16(Shot):
    id = 'S16'
    set = 'sea'
    light = 'night'
    whip_in = ('zoom', +1)
    whip_out = ('blur', (-600, 0))

    def setup(self):
        t0, t1 = self.start, self.end
        ref = np.array(self.setmod.REF, float)
        self.ref = ref
        self.c = Cam(ref[0], ref[1], 1.0).key(t1 - t0, mode='ease', dur=t1 - t0, z=1.12, cx=ref[0] - 60).drift_by(5, 3, 0.3)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        sm = ctx.sm
        spots = [sm.SPOTS.get(f'ship_{k}') for k in (3, 4, 5)]
        for k, sp in enumerate(spots):
            if sp is None:
                continue
            arrive = self.start + 0.25 * k
            u = AN.ease_out(np.clip((t - arrive) / 0.9, 0, 1))
            pos = np.array(sp, float) + np.array([700 * (1 - u), 0])
            roll = 0.025 * np.sin(t * 1.8 + k)
            kind = 'frigate' if k != 1 else 'sloop'
            sc = getattr(sm, 'SHIP_SCALES', {}).get(f'ship_{k + 3}', 0.5)
            ctx.drawing(('ship', kind, 'night'), lambda d, kk=kind: sm.ship(d, kk, 'night'), sm.SHIP_BOX[kind], (0, 0),
                        pos, scale=sc / ctx.cs, rot=roll, depth=1.0)

    def sfx(self):
        return [(self.end - 0.1, 'whoosh', 0.7, 0)]


# ====================================================================== S17 the American camp: 461 / 14 cannons
class S17(Shot):
    id = 'S17'
    set = 'beach'
    light = 'day'
    whip_in = ('blur', (-600, 0))
    whip_out = ('zoom', -1)

    def setup(self):
        t0, t1 = self.start, self.end
        sp = self.setmod.SPOTS
        self.camp = np.array(sp['camp'], float)
        self.slots = [np.array(sp[f'cannon_{k}'], float) for k in range(1, 8) if f'cannon_{k}' in sp]
        tc = word('L12', '14')
        self.pops = [tc - 0.05 + k * 0.085 for k in range(14)]
        self.tsold = word('L12', '461')
        a = self.a = Actor('pickett', 17, t0, t1, expr='smug', head=-0.12, f_sh=-0.4, f_el=1.9, f_hand='fist',
                           n_sh=-0.3, n_el=1.9, n_hand='fist')
        a.key(tc, expr='joy', n_sh=2.6, n_el=0.3, n_hand='open')
        a.chuckle(word('L12', 'cannons'), 0.7)
        c = self.camp
        self.c = Cam(c[0] - 260, c[1] - 120, 0.95).key(t1 - t0, mode='ease', dur=t1 - t0, cx=c[0] + 260,
                                                     z=1.02).drift_by(5, 3, 0.3)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        c = self.camp
        # soldiers fill the slope: rows pop in on "461"
        r = 0
        for row in range(3):
            for k in range(7):
                tk = self.tsold + 0.03 * (row * 7 + k)
                s = pop_in(t, tk)
                if s <= 0:
                    continue
                x = c[0] - 760 + 230 * k + 90 * row
                y = c[1] + 40 + 90 * row
                ctx.extra('us_soldier_a' if (k + row) % 3 else 'us_soldier_b', (x, y), scale=(0.45 + 0.05 * row) * s,
                          t=t, flip=(k % 2 == 0))
        for k, tk in enumerate(self.pops):
            s = pop_in(t, tk)
            if s <= 0 or not self.slots:
                continue
            base = self.slots[k % len(self.slots)] + np.array([60 * (k // len(self.slots)), -20 * (k // len(self.slots))])
            ctx.prop('cannon_field', base, scale=0.55 * s, flip=True)
        px = float(np.interp(t, [self.start, self.end], [c[0] - 380, c[0] + 380]))
        ctx.char('pickett', self.a.pose(t), (px, c[1] + 330), scale=0.85)

    def sfx(self):
        return [(self.pops[0], 'cannon_pop', 0.6, -0.2), (self.end - 0.1, 'whoosh', 0.6, 0)]


# ====================================================================== S18 five warships
class S18(Shot):
    id = 'S18'
    set = 'sea'
    light = 'night'
    whip_in = ('zoom', -1)
    whip_out = ('blur', (0, 600))

    def setup(self):
        t0, t1 = self.start, self.end
        ref = np.array(self.setmod.REF, float)
        self.ref = ref
        self.pops = [word('L13', 'five') - 0.1 + k * 0.1 for k in range(5)]
        self.c = Cam(ref[0], ref[1], 0.9).key(t1 - t0, mode='ease', dur=t1 - t0, z=1.0).drift_by(5, 3, 0.3)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        sm = ctx.sm
        for k, tk in enumerate(self.pops):
            sp = sm.SPOTS.get(f'ship_{k + 1}')
            if sp is None:
                continue
            s = pop_in(t, tk)
            if s <= 0:
                continue
            kind = 'frigate' if k % 2 == 0 else 'sloop'
            sc = getattr(sm, 'SHIP_SCALES', {}).get(f'ship_{k + 1}', 0.4)
            ctx.drawing(('ship', kind, 'night'), lambda d, kk=kind: sm.ship(d, kk, 'night'), sm.SHIP_BOX[kind], (0, 0),
                        sp, scale=sc * s / ctx.cs, rot=0.02 * np.sin(t * 1.7 + k))

    def sfx(self):
        return [(self.end - 0.1, 'whoosh', 0.6, 0)]


class S18b(Shot):
    id = 'S18b'
    set = 'deck'
    light = 'night'
    whip_in = ('blur', (0, 600))
    whip_out = ('zoom', +1)

    def setup(self):
        t0, t1 = self.start, self.end
        sp = self.setmod.SPOTS
        self.marines = [np.array(sp[f'marine_{k}'], float) for k in range(1, 9) if f'marine_{k}' in sp]
        self.guns = [np.array(sp[f'gun_{k}'], float) for k in range(1, 6) if f'gun_{k}' in sp]
        self.stamp = word('L13', 'troops')
        ref = np.array(self.setmod.REF, float)
        self.c = Cam(ref[0] - 200, ref[1], 1.05).key(t1 - t0, mode='ease', dur=t1 - t0, cx=ref[0] + 200).drift_by(4, 3, 0.4)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        for k, m in enumerate(self.marines):
            tk = self.start + 0.05 * k
            s = pop_in(t, tk)
            if s <= 0:
                continue
            nm = 'marine_a' if k % 3 else 'marine_b'
            stomp = -14 * np.exp(-(t - self.stamp) / 0.08) if t >= self.stamp else 0
            ctx.extra(nm, m + np.array([0, stomp]), scale=0.7 * s, t=t)

    def sfx(self):
        return [(self.stamp, 'stomp', 0.9, 0), (self.end - 0.1, 'whoosh', 0.6, 0)]


# ====================================================================== S19 the linstock (silence)
class S19(Shot):
    id = 'S19'
    set = 'gunport'
    light = 'night'
    whip_in = ('zoom', +1)
    whip_out = ('blur', (0, -500))

    def setup(self):
        t0, t1 = self.start, self.end
        sp = self.setmod.SPOTS
        self.ls = np.array(sp.get('linstock', sp['muzzle']), float)
        self.c = Cam(self.ls[0], self.ls[1] - 40, 1.7).key(t1 - t0, mode='ease', dur=t1 - t0, z=2.3).drift_by(3, 3, 0.25)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        ls = self.ls
        tremble = np.array([2.5 * np.sin(t * 23), 2 * np.sin(t * 17)])
        ctx.drawing(('muzzle',), muzzle_draw, (-170, -170, 170, 170), (0, 0), ctx.at('muzzle'), scale=1.05 / ctx.cs)
        ctx.prop('linstock', ls + np.array([60, 60]) + tremble, scale=1.0, rot=-0.08)
        if 'lantern' in ctx.sm.SPOTS:
            ctx.prop('lantern', 'lantern', scale=1.0, rot=0.06 * np.sin(lt * 2.0))

    def sfx(self):
        return [(self.start + 0.05, 'fuse', 0.8, 0.1)]


# ====================================================================== S20 the order lands on the desk
class S20(Shot):
    id = 'S20'
    set = 'cabin'
    light = 'night'
    whip_in = ('blur', (0, -500))
    whip_out = ('zoom', -1)

    def setup(self):
        t0, t1 = self.start, self.end
        dk = np.array(self.setmod.SPOTS['desk'], float)
        self.dk = dk
        self.slap = word('L15', 'marines')
        self.c = Cam(dk[0], dk[1] - 60, 2.3).key(self.slap - t0, mode='snap', z=2.6, amp=0.12).drift_by(3, 3, 0.4)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        ctx.draw_layers(None)
        dk = self.dk
        x = float(np.clip((t - self.start) / max(0.2, self.slap - self.start), 0, 1)) ** 1.6
        if x > 0:
            p0 = dk + np.array([-700, -420])
            pos = p0 + (dk - p0) * AN.ease(x)
            sc = (1.25 + (0.15 * np.exp(-(t - self.slap) / 0.08) if t >= self.slap else 0)) / ctx.cs
            ctx.prop('order', pos + np.array([0, -20]), scale=sc, rot=0.6 * (1 - x) + 0.08)
        puff(ctx, t, self.slap, dk + np.array([0, -20]), scale=0.35, drift=(-30, -40), life=0.45)

    def sfx(self):
        return [(self.slap, 'slap', 1.0, 0), (self.end - 0.1, 'whoosh', 0.5, 0)]


# ====================================================================== S21 Baynes reads
class S21(Shot):
    id = 'S21'
    set = 'cabin'
    light = 'night'
    whip_in = ('zoom', -1)
    whip_out = ('zoom', +1)

    def setup(self):
        t0, t1 = self.start, self.end
        b = np.array(self.setmod.SPOTS['baynes'], float) + np.array([0, -125])
        self.b = b
        tl = word('L16', 'looks')
        a = self.a = Actor('baynes', 21, t0, t1, expr='neutral', n_sh=0.75, n_el=1.95, n_wr=-0.3, n_hand='pinch',
                           f_sh=0.6, f_el=1.9, f_hand='pinch', head=0.12, f_gaze=(0.25, 0.55))
        a.key(word('L16', 'Admiral'), f_gaze=(0.3, 0.6), head=0.14)
        a.key(tl, head=-0.06, head_dx=-6, f_gaze=(-0.6, -0.1), mode='ease', dur=0.35)
        a.key(word('L16', 'island'), expr='smug', f_gaze=(-0.7, -0.1))
        self.c = Cam(b[0] - 140, b[1] - 520, 1.55, -0.015).key(t1 - t0, mode='ease', dur=t1 - t0, cx=b[0] - 60,
                                                               z=1.72, r=0.012).drift_by(4, 3, 0.3)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        ctx.draw_layers('room')
        ofr = 'officer_a'
        ctx.extra(ofr, 'officer', scale=0.92, t=t, record='face')
        ctx.char('baynes', self.a.pose(t), self.b, scale=1.12,
                 held={'near': ctx.held('order', 70, 20, -1.45, 1.0)})

    def sfx(self):
        return [(self.end - 0.1, 'whoosh', 0.5, 0)]


# ====================================================================== S22 "and refuses" (CU)
class S22(Shot):
    id = 'S22'
    set = 'cabin'
    light = 'night'
    whip_in = ('zoom', +1)
    whip_out = ('blur', (0, 300))

    def setup(self):
        t0, t1 = self.start, self.end
        b = np.array(self.setmod.SPOTS['baynes'], float) + np.array([0, -125])
        self.b = b
        tr = word('L16', 'refuses')
        a = self.a = Actor('baynes', 22, t0, t1, expr='neutral', n_sh=0.75, n_el=1.95, n_wr=-0.3, n_hand='pinch',
                           head=-0.04)
        a.key(word('L16', 'and'), n_sh=0.25, n_el=1.0, expr='smug', f_lid=0.72, head=-0.08)
        a.shake(tr, 0.75, 0.09)
        a.chuckle(tr + 0.35, 0.6)
        self.c = Cam(b[0] + 30, b[1] - 640, 2.35).key(tr - t0, mode='snap', z=2.6, amp=0.1).drift_by(3, 3, 0.4)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        ctx.draw_layers('room')
        ctx.blur_bg(6)
        ctx.char('baynes', self.a.pose(t), self.b, scale=1.12, held={'near': ctx.held('order', 70, 20, -1.45, 1.0)})

    def sfx(self):
        return [(word('L16', 'refuses'), 'tut', 0.6, 0.1), (self.end - 0.1, 'whoosh', 0.4, 0)]


# ====================================================================== S23 Baynes speaks
def _baynes_lip():
    import soundfile as sf
    import os
    a, sr = sf.read(os.path.join(E.HERE, 'audio', 'voice', 'L17.wav'), dtype='float32')
    return AN.lipsync_curve(a, sr)


class S23(Shot):
    id = 'S23'
    set = 'cabin'
    light = 'night'
    whip_in = ('blur', (0, 300))
    whip_out = ('zoom', -1)

    def setup(self):
        t0, t1 = self.start, self.end
        b = np.array(self.setmod.SPOTS['baynes'], float) + np.array([0, -125])
        self.b = b
        a = self.a = Actor('baynes', 23, t0, t1, expr='neutral', n_sh=0.3, n_el=1.0, n_hand='pinch', head=-0.06,
                           f_lid=0.55)
        a.lipsync(line('L17'), _baynes_lip())
        a.key(word('L17', 'not'), n_sh=1.6, n_el=1.5, n_hand='point', head=0.06, f_brow_in=0.35)
        a.key(word('L17', 'two'), n_sh=1.2, n_el=1.0, n_hand='offer', head=-0.04, f_brow_in=-0.2, f_brow_out=-0.3)
        a.key(word('L17', 'nations'), n_sh=1.45, n_el=0.8, head=-0.1)
        a.key(word('L17', 'war'), n_sh=1.1, n_el=1.7, n_hand='fist', head=0.04, f_brow_in=0.3)
        self.c = Cam(b[0] + 40, b[1] - 600, 2.0).key(t1 - t0, mode='ease', dur=t1 - t0, z=2.25, cy=b[1] - 640).drift_by(4, 3, 0.3)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        ctx.draw_layers('room')
        ctx.blur_bg(5)
        ctx.char('baynes', self.a.pose(t), self.b, scale=1.12)

    def sfx(self):
        return [(self.end - 0.1, 'whoosh_soft', 0.4, 0)]


# ====================================================================== S24 tears the order; officer reacts
class S24(Shot):
    id = 'S24'
    set = 'cabin'
    light = 'night'
    whip_in = ('zoom', -1)
    whip_out = ('blur', (0, -500))

    def setup(self):
        t0, t1 = self.start, self.end
        b = np.array(self.setmod.SPOTS['baynes'], float) + np.array([0, -125])
        self.b = b
        self.rip = word('L17', 'squabble')
        self.tp = word('L17', 'pig')
        a = self.a = Actor('baynes', 24, t0, t1, expr='neutral', n_sh=0.85, n_el=1.9, n_hand='pinch', f_sh=0.75,
                           f_el=1.9, f_hand='pinch', head=-0.05)
        a.lipsync(line('L17'), _baynes_lip())
        a.key(self.rip, n_sh=1.25, n_el=1.2, f_sh=0.2, f_el=1.4, head=0.06)
        a.key(self.tp, expr='smug', head=-0.12, f_lid=0.7)
        a.chuckle(self.tp + 0.2, 0.6)
        self.c = Cam(b[0] - 170, b[1] - 520, 1.45).key(self.tp - t0, mode='snap', z=1.85, cx=b[0] - 60, cy=b[1] - 560,
                                                     amp=0.12).drift_by(4, 3, 0.35)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        ctx.draw_layers('room')
        ofr = 'officer_a' if t < self.rip else ('officer_b' if t < self.tp + 0.15 else 'officer_c')
        ctx.extra(ofr, 'officer', scale=0.92, t=t, record='face')
        torn = t >= self.rip
        held = ({'near': ctx.held('order_torn_r', 60, 10, -1.4, 1.0), 'far': ctx.held('order_torn_l', 60, 10, -1.6, 1.0)}
                if torn else {'near': ctx.held('order', 70, 20, -1.45, 1.0)})
        ctx.char('baynes', self.a.pose(t), self.b, scale=1.12, held=held)

    def sfx(self):
        return [(self.rip, 'tear', 1.0, 0.1), (self.end - 0.1, 'whoosh', 0.5, 0)]


# ====================================================================== S25 the linstock goes in the bucket
class S25(Shot):
    id = 'S25'
    set = 'gunport'
    light = 'night'
    whip_in = ('blur', (0, -500))
    whip_out = ('zoom', -1)

    def setup(self):
        t0, t1 = self.start, self.end
        sp = self.setmod.SPOTS
        self.ls = np.array(sp.get('linstock', sp['muzzle']), float)
        self.bk = np.array(sp.get('bucket', (self.ls[0] + 120, self.ls[1] + 520)), float)
        self.dunk = word('L18', 'fired')
        self.c = Cam(self.bk[0] - 40, self.bk[1] - 300, 1.5).key(self.dunk - t0, mode='snap', z=1.75,
                                                               amp=0.1).drift_by(3, 3, 0.4)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        bk = self.bk
        u = AN.ease(np.clip((t - (self.dunk - 0.35)) / 0.35, 0, 1))
        top = bk + np.array([-10, -560])
        pos = top + np.array([0, 360]) * u
        ctx.prop('linstock', pos, scale=1.0, rot=-0.05 * (1 - u))
        ctx.prop('bucket', bk, scale=1.0)
        puff(ctx, t, self.dunk, bk + np.array([0, -300]), scale=1.0, drift=(10, -260), life=1.1, kind='steam')

    def sfx(self):
        return [(self.dunk, 'fizz', 1.0, 0), (self.end - 0.1, 'whoosh', 0.5, 0)]


# ====================================================================== S26 twelve years
class S26(Shot):
    id = 'S26'
    set = 'english_camp'
    light = 'day'
    whip_in = ('zoom', -1)
    whip_out = ('zoom', +1)

    def setup(self):
        t0, t1 = self.start, self.end
        ref = np.array(self.setmod.REF, float)
        self.ref = ref
        self.c = Cam(ref[0] - 120, ref[1] - 200, 0.98).key(t1 - t0, mode='ease', dur=t1 - t0, cx=ref[0] + 60,
                                                         cy=ref[1] - 120, z=1.06).drift_by(5, 3, 0.3)
        self.stay = word('L19', 'stay')

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        ctx.draw_layers(None)
        sm = ctx.sm
        for kind, key, flip in (('us', 'flag_us', False), ('uk', 'flag_uk', True)):
            if key in sm.SPOTS and hasattr(sm, 'flag'):
                p = sm.SPOTS[key]
                ctx.drawing(('ecflag', kind, round(AN.twos(t), 3)),
                            lambda d, tt=AN.twos(t), kd=kind, fl=flip: sm.flag(d, tt, 0, 0, kd, flip=fl),
                            (-480, -760, 480, 80), (0, 0), p, scale=1 / ctx.cs)
        # a red sentry and a blue sentry plant their feet on "stay"
        s1 = -16 * np.exp(-(t - self.stay) / 0.08) if t >= self.stay else 0
        ctx.extra('marine_a', (260, 560 + s1), scale=0.62, flip=True, t=t)
        ctx.extra('us_soldier_a', (-260, 560 + s1), scale=0.62, t=t)

    def sfx(self):
        return [(self.stay, 'stomp', 0.6, 0), (self.end - 0.1, 'whoosh', 0.5, 0)]


class S26w(Shot):
    id = 'S26w'
    set = 'english_camp'
    light = 'winter'
    whip_in = ('zoom', +1)
    whip_out = ('blur', (500, 0))

    def setup(self):
        t0, t1 = self.start, self.end
        ref = np.array(self.setmod.REF, float)
        self.ref = ref
        self.c = Cam(ref[0] + 40, ref[1] - 60, 1.1).key(t1 - t0, mode='ease', dur=t1 - t0, z=0.98,
                                                      cy=ref[1] - 160).drift_by(5, 3, 0.3)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        ctx.draw_layers(None)
        ctx.extra('marine_a', (260, 560), scale=0.62, flip=True, t=t)
        ctx.extra('us_soldier_a', (-260, 560), scale=0.62, t=t)
        snow(ctx, t, self.start, self.ref + np.array([0, -200]))

    def sfx(self):
        return [(self.start + 0.1, 'whoosh_soft', 0.6, 0), (self.end - 0.1, 'whoosh', 0.5, 0)]


# ====================================================================== S27 shared holidays
class S27(Shot):
    id = 'S27'
    set = 'english_camp'
    light = 'day'
    whip_in = ('blur', (500, 0))
    whip_out = ('blur', (500, 0))

    def setup(self):
        t0, t1 = self.start, self.end
        sp = self.setmod.SPOTS
        self.r = np.array(sp['toast_red'], float)
        self.b = np.array(sp['toast_blue'], float)
        self.clinks = [word('L20', 'Christmas'), word('L20', 'Fourth'), word('L20', "Queen's")]
        self.fw = word('L20', 'Fourth')
        m = (self.r + self.b) / 2
        self.c = Cam(m[0], m[1] - 480, 1.4, -0.01).key(t1 - t0, mode='ease', dur=t1 - t0, z=1.55, r=0.012).drift_by(4, 3, 0.35)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        up = any(0 <= t - c < 0.3 for c in self.clinks)
        if t >= self.fw:
            for k in range(3):
                tk = self.fw + 0.25 * k
                x = t - tk
                if 0 <= x < 0.9:
                    m = (self.r + self.b) / 2
                    ctx.prop('firework_a' if x < 0.3 else 'firework_b', m + np.array([-300 + 300 * k, -1150 + 60 * k]),
                             scale=(0.8 + 0.8 * x) / ctx.cs * 0.9, alpha=max(0, 1 - x / 0.9))
        if 'bunting_y' in ctx.sm.SPOTS:
            by = ctx.sm.SPOTS['bunting_y']
            by = by[1] if isinstance(by, (tuple, list)) else by
            m = (self.r + self.b) / 2
            ctx.prop('bunting', (m[0] - 800, by), scale=1.0 / ctx.cs, rot=0.01 * np.sin(t * 2))
        ctx.extra('marine_toast_b' if up else 'marine_toast_a', self.r + np.array([-20, 0]), scale=0.95, flip=True, t=t,
                  record='face')
        ctx.extra('us_toast_b' if up else 'us_toast_a', self.b + np.array([20, 0]), scale=0.95, t=t, record='face')

    def sfx(self):
        return [(self.clinks[0] + 0.05, 'clink', 0.8, 0), (self.end - 0.1, 'whoosh', 0.5, 0)]


# ====================================================================== S28 sack races and dances
class S28(Shot):
    id = 'S28'
    set = 'english_camp'
    light = 'day'
    whip_in = ('blur', (500, 0))
    whip_out = ('zoom', +1)

    def setup(self):
        t0, t1 = self.start, self.end
        sp = self.setmod.SPOTS
        self.r1 = np.array(sp['race_1'], float)
        self.r2 = np.array(sp['race_2'], float)
        self.j1 = np.array(sp['jig_1'], float)
        self.j2 = np.array(sp['jig_2'], float)
        self.fid = np.array(sp['fiddler'], float)
        self.td = word('L21', 'They', ) if False else at_word('L21', 'throw')
        m2 = (self.j1 + self.j2) / 2
        self.c = Cam(-430, 520, 1.12).key(self.td - t0 - 0.35, mode='ease', dur=0.6, cx=m2[0] + 120, cy=m2[1] - 380,
                                          z=1.2).drift_by(5, 3, 0.35)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        hop_t = AN.twos(t)
        for k, (nm, base) in enumerate((('sack_red', self.r1), ('sack_blue', self.r2))):
            ph = hop_t * 4.2 + k * 0.5
            air = abs(np.sin(np.pi * ph))
            x = base[0] + 160 + (t - self.start) * (260 + 30 * k)
            ctx.extra(f'{nm}_{"b" if air > 0.5 else "a"}', (x, base[1]), scale=0.78, bob=120 * air, t=t, breathe=False)
        step = int(t * 15 / 2) % 2
        ctx.extra('fiddler_a' if step else 'fiddler_b', self.fid, scale=0.78, t=t)
        ctx.extra('jig_red_a' if step else 'jig_red_b', self.j1, scale=0.82, t=t, bob=18 * abs(np.sin(t * 8)))
        ctx.extra('jig_blue_b' if step else 'jig_blue_a', self.j2, scale=0.82, t=t, flip=True, bob=18 * abs(np.cos(t * 8)))

    def sfx(self):
        hops = [self.start + 0.12 + k * 0.24 for k in range(int((self.td - self.start) / 0.24))]
        return [(h, 'hop', 0.4, -0.2) for h in hops] + [(self.td, 'fiddle_flourish', 0.4, 0.2),
                                                       (self.end - 0.1, 'whoosh', 0.5, 0)]


# ====================================================================== S29 the Kaiser
class S29(Shot):
    id = 'S29'
    set = 'study'
    light = 'day'
    whip_in = ('zoom', +1)
    whip_out = ('zoom', +1)

    def setup(self):
        t0, t1 = self.start, self.end
        k = np.array(self.setmod.SPOTS['kaiser'], float) + np.array([0, -115])
        self.k = k
        self.ts = word('L22', 'settle')
        self.c = Cam(k[0] + 30, k[1] - 560, 1.35).key(t1 - t0, mode='ease', dur=t1 - t0, z=1.62, cy=k[1] - 600).drift_by(4, 3, 0.3)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        ctx.draw_layers('room')
        nm = 'kaiser_b' if t >= self.ts else 'kaiser_a'
        lift = -16 * np.exp(-(t - self.ts) / 0.1) if t >= self.ts else 0
        ctx.extra(nm, self.k + np.array([0, lift]), scale=1.1, t=t, record='face')

    def sfx(self):
        return [(self.end - 0.1, 'whoosh', 0.5, 0)]


# ====================================================================== S30 the islands go to America (map)
class S30(Shot):
    id = 'S30'
    set = 'map'
    light = 'day'
    whip_in = ('zoom', +1)
    whip_out = ('blur', (-600, 0))

    def setup(self):
        t0, t1 = self.start, self.end
        isl = np.array(self.setmod.SPOTS['island'], float)
        self.isl = isl
        self.tg = word('L22', 'gives')
        self.ta = word('L22', 'America')
        self.c = Cam(isl[0], isl[1], 1.35).key(self.tg - t0, mode='snap', z=1.55, amp=0.12).drift_by(4, 3, 0.3)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        sm = ctx.sm
        ctx.draw_layers(None)
        prog = float(np.clip((t - self.tg) / 0.8, 0, 1))
        ctx.drawing(('mapborder', 'haro', 1.0), lambda d: sm.border(d, 'haro', 1.0), _map_box(sm), (0, 0), (0, 0),
                    scale=1 / ctx.cs)
        if prog < 1:
            ctx.drawing(('mapborder', 'rosario', 1.0), lambda d: sm.border(d, 'rosario', 1.0), _map_box(sm), (0, 0),
                        (0, 0), scale=1 / ctx.cs, alpha=1 - prog)
        # the stamp comes down
        x = t - self.tg
        if -0.25 < x < 0.7:
            h = max(0.0, -x / 0.25) * 400 if x < 0 else 0
            ctx.prop('stamp', self.isl + np.array([180, 140 - h]), scale=1.4 / ctx.cs,
                     alpha=1.0 if x < 0.45 else max(0, 1 - (x - 0.45) / 0.25))
        ctx.prop('pin_us', 'pin_us', scale=1.15 / ctx.cs, rot=0.1)
        if t < self.ta:
            ctx.prop('pin_uk', 'pin_uk', scale=1.15 / ctx.cs, rot=-0.12)
        else:
            y = t - self.ta
            p = np.array(sm.SPOTS['pin_uk'], float) + np.array([-500 * y, -900 * y + 1400 * y * y])
            ctx.prop('pin_uk', p, scale=1.15 / ctx.cs, rot=-0.12 - 9 * y)

    def sfx(self):
        return [(self.tg, 'stamp', 1.0, 0), (self.end - 0.1, 'whoosh', 0.5, 0)]


# ====================================================================== S31 the British sail home
class S31(Shot):
    id = 'S31'
    set = 'sea'
    light = 'dusk'
    whip_in = ('blur', (-600, 0))
    whip_out = ('zoom', -1)

    def setup(self):
        t0, t1 = self.start, self.end
        ref = np.array(self.setmod.REF, float)
        self.ref = ref
        self.c = Cam(ref[0], ref[1] + 80, 1.05).key(t1 - t0, mode='ease', dur=t1 - t0, cx=ref[0] - 80).drift_by(4, 3, 0.3)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        sm = ctx.sm
        sp = np.array(sm.SPOTS.get('ship_3', self.ref), float)
        sc = getattr(sm, 'SHIP_SCALES', {}).get('ship_3', 0.3)
        x = sp[0] + 160 - 140 * (t - self.start)
        Mship = ctx.drawing(('ship', 'frigate', 'dusk'), lambda d: sm.ship(d, 'frigate', 'dusk'), sm.SHIP_BOX['frigate'], (0, 0),
                            (x, sp[1]), scale=sc / ctx.cs, rot=0.02 * np.sin(t * 1.6), flip=True)
        hz = sm.SPOTS.get('horizon_y', self.ref[1])
        hz = hz[1] if isinstance(hz, (tuple, list)) else hz
        ctx.char('cutlar', _waver(t), (self.ref[0] - 300, self.ref[1] + 900), scale=1.1)

    def sfx(self):
        return [(self.end - 0.1, 'whoosh', 0.5, 0)]


_W = None


def _waver(t):
    global _W
    if _W is None:
        _W = Actor('cutlar', 31, line('L23') - 0.2, line('L24'), expr='joy', n_sh=2.7, n_el=0.5, n_hand='open',
                   head=-0.05)
    p = _W.pose(t)
    p['n_el'] += 0.35 * np.sin(t * 9)
    return p


# ====================================================================== S32 the only casualty
class S32(Shot):
    id = 'S32'
    set = 'farm'
    light = 'dusk'
    whip_in = ('zoom', -1)

    def setup(self):
        t0, t1 = self.start, self.end
        g = np.array(self.setmod.SPOTS['grave'], float)
        self.g = g
        self.tp = word('L24', 'pig')
        self.c = Cam(g[0] - 40, g[1] - 300, 1.55).key(t1 - t0, mode='ease', dur=t1 - t0, z=1.2, cy=g[1] - 380).drift_by(4, 3, 0.25)

    def cam(self, lt):
        return self.c(lt)

    def actors(self, ctx, t, lt):
        g = self.g
        sc = farm_scale(g[1])
        ctx.prop('grave', g, scale=sc)
        rise = AN.ease(np.clip((t - (self.start + 0.5)) / 1.4, 0, 1))
        if rise > 0:
            y = g[1] - 90 - 210 * rise + 10 * np.sin(t * 3)
            expr = 'smug' if t >= self.tp else 'neutral'
            over = dict(smirk=0.9) if t >= self.tp else {}
            pig(ctx, (g[0] - 150, y), t, 'stand', expr, potato=True, ghost=True, scale=sc * 0.62, alpha=min(1, rise * 1.4),
                open=(0.25 * (0.5 + 0.5 * np.sin(t * 20)) if t < self.tp else 0.0), **over)

    def sfx(self):
        return [(self.tp, 'wink', 0.6, 0.1)]


# ====================================================================== timing
ORDER = [
    (S01, lambda: 0.0),
    (S02, lambda: at_word('L01', 'Over')),
    (S03, lambda: line('L02') - LEAD),
    (S04, lambda: line('L03') - LEAD),
    (S05, lambda: at_word('L03', 'wants')),
    (S06, lambda: line('L04') - LEAD),
    (S07, lambda: line('L05') - LEAD),
    (S08, lambda: line('L06') - LEAD),
    (S09, lambda: at_word('L06', 'He')),
    (S10, lambda: line('L07') - LEAD),
    (S11, lambda: at_word('L07', 'Griffin')),
    (S12, lambda: line('L08') - LEAD),
    (S13, lambda: at_word('L08', 'British')),
    (S14, lambda: line('L09') - LEAD),
    (S15, lambda: line('L10') - LEAD),
    (S16, lambda: line('L11') - LEAD),
    (S17, lambda: line('L12') - LEAD),
    (S18, lambda: line('L13') - LEAD),
    (S18b, lambda: at_word('L13', 'and')),
    (S19, lambda: line('L14') - LEAD),
    (S20, lambda: line('L15') - LEAD),
    (S21, lambda: line('L16') - LEAD),
    (S22, lambda: at_word('L16', 'and')),
    (S23, lambda: line('L17') - 0.15),
    (S24, lambda: at_word('L17', 'over')),
    (S25, lambda: line('L18') - LEAD),
    (S26, lambda: line('L19') - LEAD),
    (S26w, lambda: at_word('L19', 'For')),
    (S27, lambda: line('L20') - LEAD),
    (S28, lambda: line('L21') - LEAD),
    (S29, lambda: line('L22') - LEAD),
    (S30, lambda: at_word('L22', 'He')),
    (S31, lambda: line('L23') - LEAD),
    (S32, lambda: line('L24') - 0.25),
]


def build():
    shots = []
    starts = [round(f() * 30) / 30 for _, f in ORDER]
    for i, (cls, _) in enumerate(ORDER):
        s = cls()
        s.start = starts[i]
        s.end = starts[i + 1] if i + 1 < len(ORDER) else E.TL['dur']
        shots.append(s)
    return shots


SHOTS = None


def get(sid):
    global SHOTS
    if SHOTS is None:
        SHOTS = build()
    for s in SHOTS:
        if s.id == sid:
            return s
    raise KeyError(sid)


def all_shots():
    global SHOTS
    if SHOTS is None:
        SHOTS = build()
    return SHOTS
