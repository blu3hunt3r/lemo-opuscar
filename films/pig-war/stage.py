"""Staging helpers: acting leads (pose tracks + automatic face life), the boar
sub-rig, and small moving things (smoke, birds, clods, glints, snow)."""
import numpy as np
from kit import anim as AN
from kit import face as F
from kit import ink as K
from kit.rig import Pose
from kit.raster import T, R, S
import engine as E


class Actor:
    """A lead's performance: a PoseTrack keyed on words + automatic life:
    breathing, blinks, a face change every 0.3-0.8 s, emotion behaviours."""

    def __init__(self, name, seed, t0, t1, cadence=True, blink=True, **base):
        self.name = name
        self.seed = seed
        b = dict(expr='neutral')
        b.update(base)
        self.pt = AN.PoseTrack(**b)
        self.blinks = AN.blinks(seed, t0, t1) if blink else []
        self.cad = AN.face_cadence(seed, t0, t1) if cadence else [t0]
        self.events = []          # (t, kind, args) for chuckles / shakes
        self.lip = None           # (t0, per-frame open curve)

    def key(self, t, mode='snap', dur=0.3, **kw):
        self.pt.key(t, mode, dur, **kw)
        return self

    def chuckle(self, t, dur=0.6):
        self.events.append((t, 'chuckle', dur))
        return self

    def shake(self, t, dur=0.6, amp=0.09):
        self.events.append((t, 'shake', (dur, amp)))
        return self

    def nod(self, t, dur=0.4, amp=0.07):
        self.events.append((t, 'nod', (dur, amp)))
        return self

    def lipsync(self, t0, curve):
        self.lip = (t0, curve)
        return self

    def pose(self, t):
        tt = AN.twos(t)
        p = self.pt(tt)
        name = p.get('expr', 'neutral')
        face_over = {k[2:]: v for k, v in p.items() if k.startswith('f_')}
        e = F.expr(name)
        # a face change every 0.3-0.8 s: small gaze / brow variations
        k = max(0, int(np.searchsorted(self.cad, tt, side='right')) - 1)
        if name not in ('shock', 'blink'):
            m = AN.micro(self.seed, k)
            if 'gaze' not in face_over:
                e['gaze'] = (round(e['gaze'][0] * 0.5 + m['gaze'][0], 1), round(e['gaze'][1] * 0.5 + m['gaze'][1], 1))
            e['brow_in'] = round(e['brow_in'] + m['brow_in'] * 0.6, 2)
            e['brow_out'] = round(e['brow_out'] + m['brow_out'] * 0.6, 2)
        e.update(face_over)
        if self.blinks and name not in ('shock', 'blink') and AN.in_any(tt, self.blinks):
            e['blink'] = True
        if self.lip is not None:
            t0, curve = self.lip
            i = int(round((tt - t0) * AN.FPS))
            if 0 <= i < len(curve):
                o = float(curve[i])
                if o > 0.01:
                    e['mouth'] = 'open'
                    e['open'] = o
                    e['teeth'] = 0.8
                else:
                    e['mouth'] = 'closed'
                    e['open'] = 0.0
        p['face'] = e
        # behaviours
        sy = p.get('sy', 1.0) * AN.breathe(t, 0.27, 0.007, phase=self.seed % 5 / 5)
        if name == 'anger':
            sy *= AN.heave(t, 1.7, 0.014)
        p['sy'] = sy
        y = p.get('y', 0.0)
        head = p.get('head', 0.0)
        for (te, kind, arg) in self.events:
            x = tt - te
            if kind == 'chuckle':
                y += AN.chuckle(tt, te, arg, 7.5, 7.0)
            elif kind == 'shake' and 0 <= x < arg[0]:
                head += arg[1] * np.sin(2 * np.pi * 3.0 * x) * np.sin(np.pi * x / arg[0])
            elif kind == 'nod' and 0 <= x < arg[0]:
                head += arg[1] * np.sin(2 * np.pi * x / arg[0])
        p['y'] = y
        p['head'] = head
        return Pose(p)


def face_key(e):
    return tuple(sorted((a, (tuple(b) if isinstance(b, (list, tuple)) else b)) for a, b in e.items()))


def pig(ctx, at, t, frame='stand', expr='neutral', potato=True, ghost=False, scale=1.0, flip=False, head_rot=0.0,
        tail_wag=True, alpha=1.0, rot=0.0, depth=1.0, record='face', **over):
    import cast.pig as PG
    tt = AN.twos(t)
    e = F.expr(expr, **over)
    p = ctx.at(at)
    body = ctx.drawing(('pig', 'body', frame, ghost), lambda d, fr=frame, g=ghost: PG.body(d, fr, g), PG.BODY_BOX,
                       (0, 0), p, scale, rot, flip, alpha * (0.85 if ghost else 1.0), depth)
    wag = 0.25 * np.sin(2 * np.pi * 2.2 * tt) if tail_wag else 0.0
    ctx.attach(('pig', 'tail', ghost), lambda d, g=ghost: PG.tail(d, g), PG.TAIL_BOX, (0, 0), body,
               T(*PG.TAIL[frame]) @ R(wag), pen_scale=scale, alpha=alpha, depth=depth)
    fk = face_key(e)
    ctx.attach(('pig', 'head', fk, potato, ghost), lambda d, e=e, po=potato, g=ghost: PG.head(d, e, po, g),
               PG.HEAD_BOX, PG.HEAD_PIVOT, body, T(*PG.NECK[frame]) @ R(PG.HEAD_ROT[frame] + head_rot),
               pen_scale=scale, alpha=alpha * (0.85 if ghost else 1.0), depth=depth, record=record)
    if ghost:
        hx, hy = PG.HALO_OFFSET
        nx, ny = PG.NECK[frame]
        ctx.attach(('pig', 'halo'), PG.halo, PG.HALO_BOX, (0, 0), body, T(nx + hx, ny + hy + 6 * np.sin(tt * 4)),
                   pen_scale=scale, alpha=alpha, depth=depth)
    return body


def animal(ctx, name, at, t, scale=1.0, flip=False, rot=0.0, alpha=1.0, bob=0.0, depth=1.0):
    return ctx.extra(name, at, scale=scale, flip=flip, rot=rot, alpha=alpha, module='animals', bob=bob, t=t,
                     depth=depth)


def puff(ctx, t, t0, at, scale=1.0, drift=(30, -120), life=1.2, depth=1.0, kind='smoke'):
    """A cartoon smoke puff growing through three drawings and drifting off."""
    x = t - t0
    if x < 0 or x > life:
        return
    p = ctx.at(at) + np.array(drift) * (x / life)
    if kind == 'smoke':
        name = 'smoke_a' if x < 0.12 else ('smoke_b' if x < 0.32 else 'smoke_c')
    else:
        name = 'steam_a' if x < 0.3 else 'steam_b'
    sc = scale * (0.7 + 0.6 * AN.ease_out(x / life))
    al = 1.0 if x < life * 0.6 else max(0.0, 1 - (x - life * 0.6) / (life * 0.4))
    ctx.prop(name, p, scale=sc, alpha=al, depth=depth)


def flyaway(ctx, t, t0, start, vec, name='crow', scale=0.6, flip=False, depth=1.0, seed=0, perch=True):
    """A bird on a perch that bursts away at t0 along vec (world units per second)."""
    r = K.rng('bird', seed)
    if t < t0:
        if perch:
            ctx.extra('crow_perch', start, scale=scale, flip=flip, module='animals', t=t,
                      bob=3 * abs(np.sin((t + r.uniform(0, 3)) * 3)))
        return
    x = t - t0
    if x > 2.5:
        return
    jitter = np.array([np.sin(x * 9 + seed) * 12, np.cos(x * 7 + seed) * 10])
    p = np.array(start, float) + np.array(vec) * x + np.array([0, -90]) * x * x + jitter
    frame = 'a' if int((t * 30) // 2 + seed) % 2 == 0 else 'b'
    ctx.extra(f'{name}_{frame}', p, scale=scale * (1 + 0.25 * x), flip=flip, module='animals', t=t, breathe=False)


def clod(ctx, t, t0, at, vel, name='dirt_a', scale=0.6, g=1600.0, spin=4.0, depth=1.0):
    x = t - t0
    if x < 0 or x > 1.2:
        return
    p = ctx.at(at) + np.array(vel) * x + np.array([0, 0.5 * g * x * x])
    ctx.prop(name, p, scale=scale, rot=spin * x, depth=depth)


def pop_in(t, t0, dur=0.22):
    """Scale for a snap-in with overshoot."""
    x = t - t0
    if x < 0:
        return 0.0
    if x > dur * 3:
        return 1.0
    return float(1 + AN.spring(x, 0.25, 0.08, 0.3) * -1 if x > 0.0 else 0.0) if False else \
        float(min(1.0, x / 0.05) * (1 + 0.25 * np.exp(-x / 0.09) * np.cos(2 * np.pi * x / 0.3)))


def word(line, w, which='t0'):
    return E.word_t(line, w, which)


def line(lid, which='t0'):
    return E.line_t(lid, which)
