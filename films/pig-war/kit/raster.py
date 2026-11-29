"""rsvg-convert rasterising with a disk cache, and affine drawing of parts.

A Part is one transparent layer: an SVG drawn in design units, a padded box and a
pivot. It is rasterised by rsvg-convert at a zoom level a little above the size it
will be shown at (levels in half-octaves, so the final transform only ever shrinks
by <= 1.41x), then drawn into the frame with ONE affine transform
(pose x camera), premultiplied to avoid dark fringes.
"""
import hashlib
import io
import os
import subprocess
import threading
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'cache', 'raster')
os.makedirs(CACHE, exist_ok=True)

LEVELS = [2 ** (k / 2) for k in range(-8, 9)]   # 0.0625 .. 16
_mem = {}
_lock = threading.Lock()
MEM_MAX = 900


def level_for(S, boost=1.0):
    S = S * boost
    for z in LEVELS:
        if z >= S * 0.999:
            return z
    return LEVELS[-1]


def rasterize(svg, zoom):
    key = hashlib.sha1((svg + f'@{zoom:.5f}').encode()).hexdigest()
    with _lock:
        im = _mem.get(key)
    if im is not None:
        return im
    path = os.path.join(CACHE, key[:2], key + '.png')
    if os.path.exists(path):
        im = Image.open(path)
        im.load()
    else:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        p = subprocess.run(['rsvg-convert', '-z', f'{zoom:.5f}', '-f', 'png'], input=svg.encode(),
                           capture_output=True)
        if p.returncode != 0:
            raise RuntimeError('rsvg-convert failed: ' + p.stderr.decode()[:400])
        im = Image.open(io.BytesIO(p.stdout))
        im.load()
        tmp = path + f'.{os.getpid()}.tmp'
        im.save(tmp, format='PNG', compress_level=1)
        os.replace(tmp, path)
    im = im.convert('RGBA').convert('RGBa')
    with _lock:
        if len(_mem) > MEM_MAX:
            for k in list(_mem.keys())[:MEM_MAX // 3]:
                _mem.pop(k, None)
        _mem[key] = im
    return im


class Part:
    """svg_fn(pen) -> (svg_string_without_wrapper_bbox handled here)."""

    def __init__(self, name, build, box, pivot=(0, 0)):
        self.name = name
        self.build = build          # function(pen) -> Draw (already filled)
        self.box = box              # (x0, y0, x1, y1) design units, padded
        self.pivot = np.array(pivot, float)
        self._svg = {}

    def svg(self, pen):
        k = round(pen, 4)
        if k not in self._svg:
            d = self.build(pen)
            self._svg[k] = d.svg(*self.box)
        return self._svg[k]

    def image(self, S, pen):
        z = level_for(S)
        return rasterize(self.svg(pen), z), z


# ------------------------------------------------------------ affine helpers
def A(a=1, b=0, c=0, d=0, e=1, f=0):
    return np.array([[a, b, c], [d, e, f], [0, 0, 1]], float)


def T(x, y):
    return A(1, 0, x, 0, 1, y)


def R(ang):
    c, s = np.cos(ang), np.sin(ang)
    return A(c, -s, 0, s, c, 0)


def S(sx, sy=None):
    return A(sx, 0, 0, 0, sx if sy is None else sy, 0)


def scale_of(M):
    return float(np.sqrt(abs(np.linalg.det(M[:2, :2]))))


def draw_image(frame, img, M, resample=Image.BICUBIC, alpha=1.0):
    """Composite premultiplied `img` into `frame` (numpy HxWx4 uint8 premultiplied,
    or a PIL RGBa image) with M: img pixel -> frame pixel."""
    if isinstance(frame, np.ndarray):
        H, W = frame.shape[:2]
    else:
        W, H = frame.size
    w, h = img.size
    pts = M @ np.array([[0, w, 0, w], [0, 0, h, h], [1, 1, 1, 1]], float)
    x0 = int(np.floor(pts[0].min())) - 1
    y0 = int(np.floor(pts[1].min())) - 1
    x1 = int(np.ceil(pts[0].max())) + 1
    y1 = int(np.ceil(pts[1].max())) + 1
    x0c, y0c, x1c, y1c = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
    if x1c <= x0c or y1c <= y0c:
        return
    Minv = np.linalg.inv(M) @ T(x0c, y0c)
    data = tuple(Minv[0]) + tuple(Minv[1])
    out = img.transform((x1c - x0c, y1c - y0c), Image.AFFINE, data, resample=resample)
    _over(frame, out, x0c, y0c, alpha)


def _over(frame, src, x, y, alpha=1.0):
    """Premultiplied 'over' of src (RGBa) onto frame at (x, y)."""
    s = np.asarray(src)
    if alpha < 0.999:
        s = (s.astype(np.uint16) * int(round(alpha * 256)) >> 8).astype(np.uint8)
    h, w = s.shape[:2]
    if isinstance(frame, np.ndarray):
        d = frame[y:y + h, x:x + w]
        sa = s[..., 3:4].astype(np.uint16)
        frame[y:y + h, x:x + w] = (s.astype(np.uint16) + (d.astype(np.uint16) * (255 - sa) + 127) // 255).astype(np.uint8)
        return
    box = (x, y, x + w, y + h)
    d = np.asarray(frame.crop(box)).astype(np.uint16)
    sa = s[..., 3:4].astype(np.uint16)
    res = (s.astype(np.uint16) + (d * (255 - sa) + 127) // 255).astype(np.uint8)
    frame.paste(Image.fromarray(res, 'RGBa'), box)


def new_frame(W, H, color=(0, 0, 0, 0)):
    return Image.new('RGBa', (W, H), color)
