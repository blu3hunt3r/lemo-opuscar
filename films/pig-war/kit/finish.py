"""The old-cartoon-reel finish, run on the whole frame before captions.

Gate weave, flicker, a slightly lifted warm print, vignette, a touch of softness,
dust specks (dark and light), the odd hair, a drifting vertical scratch, and
coarse grain. Everything is seeded by frame index: any frame renders alone.
"""
import numpy as np
from PIL import Image, ImageFilter
from . import ink as K


class Reel:
    def __init__(self, W=1080, H=1920, seed='reel', grain=3.0, dust=2.0):
        self.W, self.H = W, H
        self.seed = seed
        self.grain = grain
        self.dust = dust
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx = (xx - W / 2) / (W / 2)
        ny = (yy - H / 2) / (H / 2)
        r2 = (nx ** 2) * 0.9 + (ny ** 2) * 0.75
        self.vig = (1 - 0.2 * np.clip(r2 - 0.25, 0, None) ** 1.25)[..., None].astype(np.float32)
        # slow noise tables for weave / flicker
        r = K.rng(seed, 'slow')
        self.wx = r.uniform(-1, 1, 4000)
        self.wy = r.uniform(-1, 1, 4000)
        self.fl = r.uniform(-1, 1, 4000)

    def _slow(self, tab, fi, period):
        u = fi / period
        i = int(np.floor(u))
        f = u - i
        f = f * f * (3 - 2 * f)
        return tab[i % len(tab)] * (1 - f) + tab[(i + 1) % len(tab)] * f

    def __call__(self, img, fi):
        """img: PIL RGB -> PIL RGB."""
        W, H = self.W, self.H
        r = K.rng(self.seed, 'frame', fi)
        # gate weave (sub-pixel) + a rare jump
        dx = 0.9 * self._slow(self.wx, fi, 11) + 0.25 * r.uniform(-1, 1)
        dy = 1.2 * self._slow(self.wy, fi, 13) + 0.25 * r.uniform(-1, 1)
        if r.uniform() < 0.006:
            dy += r.choice([-1, 1]) * 3.0
        img = img.transform((W, H), Image.AFFINE, (1, 0, dx, 0, 1, dy), resample=Image.BILINEAR,
                            fillcolor=(23, 11, 8))
        img = img.filter(ImageFilter.SMOOTH)
        a = np.asarray(img, dtype=np.float32)
        # print: warm lifted blacks, gentle contrast, flicker
        gain = 1 + 0.022 * self._slow(self.fl, fi, 5) + 0.012 * r.uniform(-1, 1)
        a = a * (0.955 * gain) + np.array([11.0, 7.0, 4.0], np.float32)
        a *= self.vig
        # dust: dark specks (ink) and light specks (emulsion holes)
        n = r.poisson(self.dust)
        for k in range(n):
            x, y = int(r.uniform(10, W - 10)), int(r.uniform(10, H - 10))
            rad = r.uniform(0.8, 3.2)
            light = r.uniform() < 0.3
            col = np.array([240, 228, 205] if light else [26, 14, 10], np.float32)
            al = r.uniform(0.45, 0.9)
            R = int(np.ceil(rad + 2))
            yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
            ang = np.arctan2(yy, xx)
            edge = rad * (1 + 0.35 * np.sin(3 * ang + r.uniform(0, 6)))
            m = np.clip(edge - np.hypot(xx, yy) + 0.5, 0, 1)[..., None] * al
            ys, xs = slice(y - R, y + R + 1), slice(x - R, x + R + 1)
            a[ys, xs] = a[ys, xs] * (1 - m) + col * m
        # hair: rare, lasts a few frames
        hz = K.rng(self.seed, 'hair', fi // 4)
        if hz.uniform() < 0.05:
            x0, y0 = hz.uniform(60, W - 60), hz.uniform(60, H - 60)
            pts = [(x0, y0)]
            ang = hz.uniform(0, 6.28)
            for s in range(14):
                ang += hz.uniform(-0.5, 0.5)
                pts.append((pts[-1][0] + np.cos(ang) * 7, pts[-1][1] + np.sin(ang) * 7))
            for (xa, ya), (xb, yb) in zip(pts[:-1], pts[1:]):
                for u in np.linspace(0, 1, 8):
                    xi, yi = int(xa + (xb - xa) * u), int(ya + (yb - ya) * u)
                    if 1 <= xi < W - 1 and 1 <= yi < H - 1:
                        a[yi, xi] = a[yi, xi] * 0.35 + np.array([26, 14, 10]) * 0.65
        # scratch: drifting vertical light line, present in some stretches
        sc = K.rng(self.seed, 'scratch', fi // 45)
        if sc.uniform() < 0.45:
            x = sc.uniform(80, W - 80) + 6 * np.sin(fi * 0.21)
            xi = int(x)
            seg = K.rng(self.seed, 'scratchseg', fi)
            y0 = int(seg.uniform(0, H * 0.3))
            y1 = int(seg.uniform(H * 0.6, H))
            if 1 <= xi < W - 1:
                a[y0:y1, xi] = a[y0:y1, xi] * 0.72 + np.array([235, 222, 200]) * 0.28
        # coarse grain at half resolution
        if self.grain > 0:
            g = r.normal(0, self.grain, (H // 2, W // 2)).astype(np.float32)
            g = np.asarray(Image.fromarray(g).resize((W, H), Image.BILINEAR))
            a += g[..., None]
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB')
