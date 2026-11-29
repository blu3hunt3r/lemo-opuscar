"""SVG document builder that only knows filled polygons.

Draw(ns, pen) collects elements; every mark takes a `key`, and its random
generator is seeded from (ns, key) -- so each part and sub-part reseeds and
redraws identically no matter what else changed in the drawing.
"""
import numpy as np
from . import ink as K
from .ink import INK, FINE, FINE_A


class Draw:
    def __init__(self, ns, pen=1.0, lod=2, wscale=1.0):
        self.ns = ns
        self.pen = pen          # design units per screen px
        self.lod = lod          # 0 extras / far, 1 medium, 2 full detail
        self.wscale = wscale    # extra width scale (extras drawn with a lighter pen)
        self.els = []
        self.defs = []
        self._cid = 0
        self._open_groups = 0

    # -------------------------------------------------- randomness
    def r(self, *key):
        return K.rng(self.ns, *key)

    # -------------------------------------------------- raw
    def raw(self, s):
        self.els.append(s)

    def path(self, d, color, alpha=1.0, rule=None):
        if not d:
            return
        a = f' fill-opacity="{alpha:.3f}"' if alpha < 0.999 else ''
        fr = f' fill-rule="{rule}"' if rule else ''
        self.els.append(f'<path d="{d}" fill="{color}"{a}{fr}/>')

    # -------------------------------------------------- groups / clipping
    def begin_clip(self, pts, key='clip', jitter=0.4, smooth=True):
        self._cid += 1
        cid = f'c{self._cid}'
        if isinstance(pts, str):
            d = pts
        else:
            d = K.poly_d(K.blob(pts, self.pen, self.r(key, 'clip'), jitter=jitter, smooth=smooth))
        self.defs.append(f'<clipPath id="{cid}" clipPathUnits="userSpaceOnUse"><path d="{d}"/></clipPath>')
        self.els.append(f'<g clip-path="url(#{cid})">')
        self._open_groups += 1
        return cid

    def begin_clip_d(self, d):
        return self.begin_clip(d)

    def begin_group(self, transform=None, opacity=None):
        t = f' transform="{transform}"' if transform else ''
        o = f' opacity="{opacity:.3f}"' if opacity is not None else ''
        self.els.append(f'<g{t}{o}>')
        self._open_groups += 1

    def end(self):
        self.els.append('</g>')
        self._open_groups -= 1

    # -------------------------------------------------- fills
    def fill(self, pts, color, key, alpha=1.0, jitter=0.45, smooth=True, step=2.5):
        P = K.blob(pts, self.pen, self.r(key, 'fill'), jitter=jitter, smooth=smooth, step=step)
        self.path(K.poly_d(P), color, alpha)
        return P

    def fill_exact(self, P, color, alpha=1.0):
        self.path(K.poly_d(P), color, alpha)

    def fill_d(self, d, color, alpha=1.0, rule=None):
        self.path(d, color, alpha, rule)

    # -------------------------------------------------- ink
    def ink(self, pts, key, w=4.0, color=INK, alpha=1.0, **kw):
        poly = K.stroke_poly(pts, w * self.wscale, self.pen, self.r(key, 'ink'), **kw)
        if poly is None:
            return
        if isinstance(poly, tuple):
            self.path(K.ring_d(*poly), color, alpha, rule='evenodd')
        else:
            self.path(K.poly_d(poly), color, alpha)

    def fine(self, pts, key, w=1.5, color=FINE, alpha=FINE_A, **kw):
        kw.setdefault('swell', 0.3)
        kw.setdefault('wobble', 0.25)
        kw.setdefault('jitter', 0.12)
        self.ink(pts, key, w=w, color=color, alpha=alpha, **kw)

    def outline(self, pts, key, w=4.0, color=INK, breaks=2, overlap=0.04, gap=0.0, alpha=1.0,
                smooth=True, skip=None, **kw):
        """Hand-drawn outline of a closed shape: a few overlapping tapered strokes.
        skip = (u0, u1) leaves part of the contour undrawn (lost edge in light)."""
        P = np.asarray(pts, float)
        C = K.catmull_rom(P, closed=True) if smooth and len(P) > 2 else np.vstack([P, P[:1]])
        C, s, L = K.resample(C, 1.5 * self.pen, closed=True)
        if L < 1e-6:
            return
        n = len(C)
        r = self.r(key, 'outline')
        start = r.uniform(0, 1)
        cuts = np.sort((start + np.arange(breaks) / breaks + r.uniform(-0.08, 0.08, breaks)) % 1.0)
        for i in range(breaks):
            u0 = cuts[i] - overlap
            u1 = (cuts[(i + 1) % breaks] + (1.0 if i == breaks - 1 else 0.0)) + overlap - gap
            if u1 <= u0:
                continue
            uu = np.linspace(u0, u1, max(4, int((u1 - u0) * n)))
            if skip is not None:
                a, b = skip
                keep = ~(((uu % 1) > a) & ((uu % 1) < b))
                # split on skipped parts
                runs, cur = [], []
                for k, ok in zip(uu, keep):
                    if ok:
                        cur.append(k)
                    elif cur:
                        runs.append(cur); cur = []
                if cur:
                    runs.append(cur)
            else:
                runs = [list(uu)]
            for j, run in enumerate(runs):
                if len(run) < 3:
                    continue
                idx = (np.array(run) % 1.0) * n
                i0 = np.floor(idx).astype(int) % n
                f = (idx - np.floor(idx))[:, None]
                seg = C[i0] * (1 - f) + C[(i0 + 1) % n] * f
                kw2 = dict(kw)
                kw2.setdefault('taper', (0.35, 0.45))
                self.ink(seg, (key, 'seg', i, j), w=w, color=color, alpha=alpha, smooth=False, **kw2)

    def shape(self, pts, color, key, w=4.0, ink_color=INK, breaks=2, jitter=0.45, skip=None,
              alpha=1.0, smooth=True, **kw):
        """Flat fill + hand outline."""
        P = self.fill(pts, color, key, alpha=alpha, jitter=jitter, smooth=smooth)
        if w > 0:
            self.outline(pts, key, w=w, color=ink_color, breaks=breaks, skip=skip, smooth=smooth, **kw)
        return P

    def dot(self, x, y, rr, color, key, alpha=1.0, n=10):
        r = self.r(key, 'dot')
        P = K.ellipse_pts(x, y, rr, rr * r.uniform(0.85, 1.1), r.uniform(0, 3.1), n=n, wob=0.12, r=r)
        self.path(K.poly_d(P), color, alpha)

    def glint(self, x, y, size, key, color='#fffaf0', alpha=1.0, ang=0.35):
        """A single four-point glint (lamp, coin, blade, eye)."""
        r = self.r(key, 'glint')
        s = size
        a = ang + r.uniform(-0.1, 0.1)
        pts = []
        for k in range(8):
            th = a + k * np.pi / 4
            rad = s if k % 2 == 0 else s * 0.22
            if k in (2, 6):
                rad *= 0.62
            pts.append((x + np.cos(th) * rad, y + np.sin(th) * rad))
        self.path(K.poly_d(np.array(pts)), color, alpha)

    # -------------------------------------------------- output
    def svg(self, x0, y0, x1, y1):
        while self._open_groups > 0:
            self.end()
        w, h = x1 - x0, y1 - y0
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.2f}" height="{h:.2f}" '
                f'viewBox="{x0:.2f} {y0:.2f} {w:.2f} {h:.2f}">')
        defs = '<defs>' + ''.join(self.defs) + '</defs>' if self.defs else ''
        return head + defs + ''.join(self.els) + '</svg>'
