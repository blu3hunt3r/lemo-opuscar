"""Shot engine: camera, layers, cast, props, FX, whips, reel finish, captions,
one mp4 per shot (libx264 CRF 17).

Every frame: pose the joints, apply the camera and draw each layer to the final
size in ONE transform; run the old-cartoon finish on the whole frame; burn the
captions on top.
"""
import importlib
import json
import os
import subprocess
import sys
import time
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit.raster import Part, draw_image, new_frame, T, R, S, scale_of, A as Aff
from kit.rig import CharDef, Pose, draw_character, pen_for, head_box_screen
from kit.draw import Draw
from kit.finish import Reel
from kit.captions import Captioner, ZONES
from kit import anim as AN

W, H, FPS = 1080, 1920, 30
TL = json.load(open(os.path.join(HERE, 'out', 'timeline.json')))
WHIP = 3          # frames on each side of a cut (4-6 frame whips in total)

_mods = {}


def mod(path):
    if path not in _mods:
        _mods[path] = importlib.import_module(path)
    return _mods[path]


def word_t(line, idx_or_word, which='t0'):
    ws = [w for w in TL['words'] if w['line'] == line]
    if isinstance(idx_or_word, int):
        return ws[idx_or_word][which]
    for w in ws:
        if w['w'].strip('.,:;!?').lower() == idx_or_word.lower():
            return w[which]
    raise KeyError(f'{line}:{idx_or_word}')


def line_t(line, which='t0'):
    for L in TL['lines']:
        if L['id'] == line:
            return L[which]
    raise KeyError(line)


# ------------------------------------------------------------------ camera
class Cam:
    """Keyed camera: keys (lt, cx, cy, z, roll, mode, dur). Modes: 'ease' or 'snap'."""

    def __init__(self, cx, cy, z=1.0, r=0.0):
        self.tr = {k: AN.Track(v) for k, v in (('cx', cx), ('cy', cy), ('z', z), ('r', r))}
        self.drift = (0.0, 0.0, 0.0)
        self.shakes = []

    def key(self, lt, mode='ease', dur=0.6, amp=0.1, **kw):
        for k, v in kw.items():
            self.tr[k].key(lt, v, mode, dur, amp)
        return self

    def drift_by(self, ax=6.0, ay=4.0, rate=0.15):
        self.drift = (ax, ay, rate)
        return self

    def shake(self, lt, amp=14.0, dur=0.35):
        self.shakes.append((lt, amp, dur))
        return self

    def __call__(self, lt):
        cx, cy, z, r = (self.tr[k](lt) for k in ('cx', 'cy', 'z', 'r'))
        ax, ay, rate = self.drift
        cx += ax * np.sin(2 * np.pi * rate * lt)
        cy += ay * np.sin(2 * np.pi * rate * 0.7 * lt + 1.3)
        for t0, amp, dur in self.shakes:
            x = lt - t0
            if 0 <= x < dur:
                e = (1 - x / dur) ** 2
                cx += amp * e * np.sin(x * 83.0)
                cy += amp * e * np.cos(x * 61.0)
        return dict(cx=cx, cy=cy, z=z, r=r)


# ------------------------------------------------------------------ shot
class Shot:
    id = 'S00'
    set = None
    light = 'day'
    start = 0.0              # absolute seconds (set by shots.py from words)
    end = None
    whip_in = None           # ('blur', (dx, dy)) or ('zoom', +1/-1)
    whip_out = None
    zone = 'auto'
    reel_seed = 'pigwar'

    def cam(self, lt):
        return dict(cx=self.setmod.REF[0], cy=self.setmod.REF[1], z=1.0, r=0.0)

    def setup(self):
        pass

    def actors(self, ctx, t, lt):
        pass

    def overlay(self, ctx, t, lt):
        pass

    @property
    def setmod(self):
        return mod('sets.' + self.set)


class Ctx:
    def __init__(self, shot):
        self.shot = shot
        self.sm = shot.setmod
        self.cs = getattr(self.sm, 'CHAR_SCALE', 0.7)
        self.ref = np.array(self.sm.REF, float)
        self.chars = {}
        self.parts = {}
        self.dry = False
        self.boxes = []
        self.zref = 1.0
        self.frame = None
        self.cam = None
        self.layers = []
        self.drawn = set()
        self.explicit = False
        self.bg_blur = 0.0
        self.blurred = {}

    # ---------------------------------------------- transforms
    def M(self, depth=1.0, cam=None):
        c = cam or self.cam
        ck = self.ref + (np.array([c['cx'], c['cy']]) - self.ref) * depth
        zk = c['z'] ** depth
        return T(W / 2, H / 2) @ R(c['r']) @ S(zk) @ T(-ck[0], -ck[1])

    def spot(self, name):
        return np.array(self.sm.SPOTS[name], float)

    def at(self, p):
        if isinstance(p, str):
            return self.spot(p)
        return np.array(p, float)

    # ---------------------------------------------- layers
    def draw_layers(self, upto=None):
        """Draw the set's non-front layers in order up to (and including) `upto`."""
        self.explicit = True
        if self.dry:
            return
        for i, (L, part, pen) in enumerate(self.layers):
            if L.get('front') or i in self.drawn:
                continue
            if part is not None:
                self._place(part, self.M(L['depth']), pen, layer=True)
            self.drawn.add(i)
            if upto is not None and L['name'] == upto:
                break

    def _ensure(self):
        if not self.explicit and not self.dry:
            self.draw_layers(None)

    # ---------------------------------------------- drawing
    def place(self, part, Mpart, pen, alpha=1.0):
        if self.dry:
            return
        self._ensure()
        self._place(part, Mpart, pen, alpha)

    def _place(self, part, Mpart, pen, alpha=1.0, layer=False):
        Sx = scale_of(Mpart)
        img, z = part.image(Sx, pen)
        if layer and self.bg_blur > 0:
            k = (id(img), self.bg_blur)
            if k not in self.blurred:
                from PIL import ImageFilter
                self.blurred[k] = img.filter(ImageFilter.GaussianBlur(self.bg_blur * z / max(Sx, 1e-6)))
            img = self.blurred[k]
        draw_image(self.frame, img, Mpart @ T(part.box[0], part.box[1]) @ S(1.0 / z), alpha=alpha,
                   resample=Image.BILINEAR if layer else Image.BICUBIC)

    def char(self, name, pose, at, scale=1.0, flip=False, held=None, depth=1.0):
        if name not in self.chars:
            self.chars[name] = CharDef(name, mod('cast.' + name))
        cd = self.chars[name]
        p = self.at(at)
        Mw = self.M(depth) @ T(p[0], p[1]) @ S(self.cs * scale)
        pen = pen_for(self.zref ** depth * self.cs * scale)
        if not isinstance(pose, Pose):
            pose = Pose(pose)
        hb = head_box_screen(cd, pose, Mw, flip)
        self.boxes.append(('head', name, hb))
        m = cd.m
        g = pose.get
        Mf = Mw @ (S(-1, 1) if flip else np.eye(3)) @ T(g('x'), g('y'))
        hip = np.array(m.HIP, float)
        Mb = Mf @ T(*hip) @ R(g('lean')) @ T(*-hip) @ S(g('sx'), g('sy'))
        for pre, sh in (('n', m.SH_NEAR), ('f', m.SH_FAR)):
            Mh = Mb @ T(*sh) @ R(-g(pre + '_sh')) @ T(0, m.LU) @ R(-g(pre + '_el')) @ T(0, m.LL)
            c = Mh @ np.array([0.0, 0.0, 1.0])
            tip = Mh @ np.array([0.0, m.HAND_U * 0.9, 1.0])
            rr = scale_of(Mw) * m.HAND_U * 0.55
            xs = [c[0], tip[0]]
            ys = [c[1], tip[1]]
            self.boxes.append(('hand', name, (min(xs) - rr, min(ys) - rr, max(xs) + rr, max(ys) + rr)))
        if not self.dry:
            self._ensure()
            draw_character(self.frame, cd, pose, Mw, pen, flip=flip, held=held)
        return Mw

    def _simple(self, key, fn, box, pivot):
        if key not in self.parts:
            def build(pen, fn=fn, key=key):
                d = Draw('/'.join(map(str, key)), pen=pen, lod=1 if pen > 0.8 else 2)
                fn(d)
                return d
            self.parts[key] = Part(key, build, box, pivot)
        return self.parts[key]

    def drawing(self, key, fn, box, pivot, at, scale=1.0, rot=0.0, flip=False, alpha=1.0, depth=1.0,
                sx=1.0, sy=1.0, record=None, pen_scale=None):
        part = self._simple(key, fn, box, pivot)
        p = self.at(at)
        Mw = (self.M(depth) @ T(p[0], p[1]) @ S(self.cs * scale) @ (S(-1, 1) if flip else np.eye(3)) @ R(rot)
              @ S(sx, sy) @ T(-part.pivot[0], -part.pivot[1]))
        pen = pen_for(self.zref ** depth * self.cs * (pen_scale or scale))
        if record:
            x0, y0, x1, y1 = box
            pts = Mw @ np.array([[x0, x1, x0, x1], [y0, y0, y1, y1], [1, 1, 1, 1]])
            self.boxes.append((record, key, (pts[0].min(), pts[1].min(), pts[0].max(), pts[1].max())))
        self.place(part, Mw, pen, alpha)
        return Mw

    def attach(self, key, fn, box, pivot, Mparent, local=None, pen_scale=1.0, alpha=1.0, depth=1.0, record=None):
        """Place a part with an explicit parent matrix (sub-rigs: pig head/tail, ship parts)."""
        part = self._simple(key, fn, box, pivot)
        M = Mparent @ (local if local is not None else np.eye(3)) @ T(-part.pivot[0], -part.pivot[1])
        pen = pen_for(self.zref ** depth * self.cs * pen_scale)
        if record:
            x0, y0, x1, y1 = box
            pts = M @ np.array([[x0, x1, x0, x1], [y0, y0, y1, y1], [1, 1, 1, 1]])
            self.boxes.append((record, key, (pts[0].min(), pts[1].min(), pts[0].max(), pts[1].max())))
        self.place(part, M, pen, alpha)
        return M

    def blur_bg(self, radius=6.0):
        """Soften the set behind a close-up (layers are blurred once per shot, then reused)."""
        if self.dry:
            return
        if not self.drawn:
            self.bg_blur = radius
            self._ensure()
            return
        from PIL import ImageFilter
        img = Image.fromarray(self.frame, 'RGBa').filter(ImageFilter.GaussianBlur(radius))
        self.frame[:] = np.asarray(img)

    def extra(self, name, at, scale=1.0, flip=False, bob=0.0, rot=0.0, alpha=1.0, module='extras', depth=1.0,
              record=None, t=0.0, breathe=True):
        ex = mod('cast.' + module).EXTRAS[name]
        sy = AN.breathe(t, 0.3, 0.008, phase=hash(name) % 7 / 7) if breathe else 1.0
        p = self.at(at) + np.array([0, -bob])
        return self.drawing((module, name), ex['draw'], ex['box'], ex.get('pivot', (0, 0)), p, scale, rot, flip,
                            alpha, depth, 1.0, sy, record=record)

    def prop(self, name, at, scale=1.0, rot=0.0, flip=False, alpha=1.0, depth=1.0, sx=1.0, sy=1.0, record=None):
        pr = mod('props.props').PROPS[name]
        return self.drawing(('props', name), pr['draw'], pr['box'], pr.get('pivot', (0, 0)), at, scale, rot, flip,
                            alpha, depth, sx, sy, record=record)

    def prop_part(self, name):
        pr = mod('props.props').PROPS[name]
        return self._simple(('props', name), pr['draw'], pr['box'], pr.get('pivot', (0, 0)))

    def held(self, name, dx=0.0, dy=0.0, rot=0.0, scale=1.0, under=False):
        """A prop attached to a hand: hand space -> prop pivot."""
        part = self.prop_part(name)
        lm = T(dx, dy) @ R(rot) @ S(scale) @ T(-part.pivot[0], -part.pivot[1])
        return (part, lm, 'under') if under else (part, lm)


# ------------------------------------------------------------------ layers
def layer_parts(shot, ctx, cams):
    """One Part per layer covering the union of what the shot's camera sees."""
    sm = shot.setmod
    out = []
    zs = []
    for L in sm.LAYERS:
        k = L['depth']
        rects = []
        for c in cams:
            ck = ctx.ref + (np.array([c['cx'], c['cy']]) - ctx.ref) * k
            zk = c['z'] ** k
            hw, hh = W / 2 / zk, H / 2 / zk
            ang = abs(c['r'])
            hw, hh = hw * np.cos(ang) + hh * np.sin(ang), hh * np.cos(ang) + hw * np.sin(ang)
            rects.append((ck[0] - hw, ck[1] - hh, ck[0] + hw, ck[1] + hh))
            zs.append(zk)
        rects = np.array(rects)
        bx0, by0, bx1, by1 = L['box']
        x0 = max(bx0, rects[:, 0].min() - 60)
        y0 = max(by0, rects[:, 1].min() - 60)
        x1 = min(bx1, rects[:, 2].max() + 60)
        y1 = min(by1, rects[:, 3].max() + 60)
        light = shot.light
        if x1 - x0 < 4 or y1 - y0 < 4:
            out.append((L, None, 1.0))
            continue

        def build(pen, L=L, light=light):
            d = Draw(f'set/{sm.NAME}/{L["name"]}', pen=pen, lod=2 if pen <= 1.05 else 1)
            L['draw'](d, light)
            return d
        part = Part((sm.NAME, L['name'], light, round(x0), round(y0), round(x1), round(y1)), build, (x0, y0, x1, y1))
        zmed = float(np.median([c['z'] ** k for c in cams]))
        out.append((L, part, pen_for(zmed)))
    return out


def clamp_cam(ctx, c):
    """Keep the view inside the mid layer box."""
    sm = ctx.sm
    mids = [L for L in sm.LAYERS if not L.get('front')]
    if not mids:
        return c
    bx0 = min(L['box'][0] for L in mids)
    by0 = min(L['box'][1] for L in mids)
    bx1 = max(L['box'][2] for L in mids)
    by1 = max(L['box'][3] for L in mids)
    hw, hh = W / 2 / c['z'], H / 2 / c['z']
    cx = np.clip(c['cx'], bx0 + hw, bx1 - hw) if bx1 - bx0 > 2 * hw else (bx0 + bx1) / 2
    cy = np.clip(c['cy'], by0 + hh, by1 - hh) if by1 - by0 > 2 * hh else (by0 + by1) / 2
    return dict(c, cx=float(cx), cy=float(cy))


def whip_state(shot, fi, f0, f1):
    """Returns (kind, x in 0..1 strength, sign) for whip frames."""
    if shot.whip_out and fi >= f1 - WHIP:
        x = (fi - (f1 - WHIP) + 1) / WHIP
        return shot.whip_out, x, +1
    if shot.whip_in and fi < f0 + WHIP:
        x = (f0 + WHIP - fi) / WHIP
        return shot.whip_in, x, -1
    return None, 0.0, 0


def apply_whip_cam(c, whip, x, sign):
    if whip is None:
        return c
    kind, arg = whip
    c = dict(c)
    if kind == 'blur':
        dx, dy = arg
        k = sign * x * x * 1.0
        c['cx'] += dx * k / c['z']
        c['cy'] += dy * k / c['z']
    elif kind == 'zoom':
        c['z'] *= (1 + 0.55 * x * x) if (arg > 0) == (sign > 0) else 1 / (1 + 0.45 * x * x)
    return c


def whip_blur(img, whip, x):
    kind, arg = whip
    a = np.asarray(img, dtype=np.float32)
    n = 10
    if kind == 'blur':
        dx, dy = arg
        L = np.hypot(dx, dy) * 0.35 * x
        ux, uy = (dx / max(np.hypot(dx, dy), 1e-6), dy / max(np.hypot(dx, dy), 1e-6))
        pad = int(L) + 2
        P = np.pad(a, ((pad, pad), (pad, pad), (0, 0)), mode='edge')
        acc = np.zeros_like(a)
        for i in range(n):
            s = (i / (n - 1) - 0.5) * L
            ox, oy = int(round(ux * s)), int(round(uy * s))
            acc += P[pad + oy:pad + oy + H, pad + ox:pad + ox + W]
        a = acc / n
    else:
        acc = np.zeros_like(a)
        k = 0.22 * x
        for i in range(n):
            sc = 1 + k * i / (n - 1)
            im2 = img.transform((W, H), Image.AFFINE,
                                (1 / sc, 0, W / 2 - W / 2 / sc, 0, 1 / sc, H / 2 - H / 2 / sc), resample=Image.BILINEAR)
            acc += np.asarray(im2, dtype=np.float32)
        a = acc / n
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB')


# ------------------------------------------------------------------ captions
def chunks_in(t0, t1):
    return [c for c in TL['chunks'] if c['show1'] > t0 and c['show0'] < t1]


def choose_zone(shot, ctx, f0, f1, cap):
    if shot.zone != 'auto':
        return shot.zone
    scores = {'top': 0.0, 'bottom': 0.0}
    sample = range(f0, f1, 3)
    for fi in sample:
        t = fi / FPS
        lt = t - shot.start
        ctx.boxes = []
        ctx.cam = clamp_cam(ctx, shot.cam(lt))
        ctx.dry = True
        shot.actors(ctx, t, lt)
        ctx.dry = False
        for z in scores:
            for ch in chunks_in(t, t + 1 / FPS):
                bx = cap.bbox(ch, z)
                for kind, name, hb in ctx.boxes:
                    if kind not in ('head', 'hand', 'face'):
                        continue
                    ix = max(0, min(bx[2], hb[2]) - max(bx[0], hb[0]))
                    iy = max(0, min(bx[3], hb[3]) - max(bx[1], hb[1]))
                    scores[z] += ix * iy
    best = min(scores, key=lambda z: (scores[z], z != 'bottom'))
    return best


# ------------------------------------------------------------------ render
def frame_range(shot):
    f0 = int(round(shot.start * FPS))
    f1 = int(round(shot.end * FPS))
    return f0, f1


def render_frame(shot, ctx, layers, fi, f0, f1, reel, cap, zone, finish=True, captions=True):
    t = fi / FPS
    lt = t - shot.start
    whip, x, sign = whip_state(shot, fi, f0, f1)
    c = shot.cam(lt)
    c = apply_whip_cam(c, whip, x, sign)
    c = clamp_cam(ctx, c)
    ctx.cam = c
    ctx.boxes = []
    frame = np.zeros((H, W, 4), np.uint8)
    frame[..., 3] = 255
    ctx.frame = frame
    ctx.layers = layers
    ctx.drawn = set()
    ctx.explicit = False
    ctx.bg_blur = 0.0
    shot.actors(ctx, t, lt)
    ctx.explicit = True
    ctx.draw_layers(None)
    for L, part, pen in layers:
        if not L.get('front') or part is None:
            continue
        ctx._place(part, ctx.M(L['depth']), pen, layer=True)
    shot.overlay(ctx, t, lt)
    img = Image.fromarray(np.ascontiguousarray(frame[..., :3]), 'RGB')
    if whip is not None and x > 0:
        img = whip_blur(img, whip, x)
    if finish:
        img = reel(img, fi)
    if captions:
        for ch in chunks_in(t, t + 1e-4):
            if ch['show0'] <= t < ch['show1']:
                img = cap.draw(img, ch, t, zone)
    return img


def prepare(shot):
    shot.setup()
    ctx = Ctx(shot)
    f0, f1 = frame_range(shot)
    cams = []
    for fi in list(range(f0, f1, 4)) + [f1 - 1]:
        lt = fi / FPS - shot.start
        w, x, sgn = whip_state(shot, fi, f0, f1)
        c = clamp_cam(ctx, apply_whip_cam(shot.cam(lt), w, x, sgn))
        cams.append(c)
    ctx.zref = float(np.median([c['z'] for c in cams]))
    layers = layer_parts(shot, ctx, cams)
    return ctx, layers, f0, f1


def render_shot(shot, out_mp4, log=True):
    ctx, layers, f0, f1 = prepare(shot)
    reel = Reel(W, H, shot.reel_seed)
    cap = Captioner()
    zone = choose_zone(shot, ctx, f0, f1, cap)
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    tmp = out_mp4 + '.part.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                          '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium',
                          '-crf', '17', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-movflags', '+faststart', tmp],
                         stdin=subprocess.PIPE)
    t0 = time.time()
    for fi in range(f0, f1):
        img = render_frame(shot, ctx, layers, fi, f0, f1, reel, cap, zone)
        p.stdin.write(img.tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError('ffmpeg failed for ' + shot.id)
    os.replace(tmp, out_mp4)
    if log:
        print(f'{shot.id}: {f1 - f0} frames in {time.time() - t0:.1f}s zone={zone}', flush=True)
    return zone


def render_still(shot, lt, path, finish=True, captions=True):
    ctx, layers, f0, f1 = prepare(shot)
    cap = Captioner()
    zone = choose_zone(shot, ctx, f0, f1, cap) if captions else 'bottom'
    fi = int(round((shot.start + lt) * FPS))
    fi = min(max(fi, f0), f1 - 1)
    img = render_frame(shot, ctx, layers, fi, f0, f1, Reel(W, H, shot.reel_seed), cap, zone, finish, captions)
    img.save(path, quality=92)
    return path
