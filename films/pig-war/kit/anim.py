"""Timing: snap-overshoot-settle keys, eased keys, emotion behaviours, blinks,
face cadence and lip sync.

A Track holds keys (t, value, mode, dur). Modes:
  'snap'  jump to the target in ONE frame, overshoot ~14 %, settle (damped spring)
  'ease'  smooth ease in/out over `dur` (grief, slow turns)
  'hold'  step change (discrete values: hand shapes, expression names)
Characters are sampled on twos (15 fps); the camera on ones.
"""
import numpy as np
from . import ink as K

FPS = 30


def twos(t, fps=FPS):
    return np.floor(t * fps / 2) * 2 / fps


def spring(tau, amp=0.14, decay=0.085, period=0.27):
    return amp * np.exp(-tau / decay) * np.cos(2 * np.pi * tau / period)


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = np.clip(x, 0, 1)
    return 1 - (1 - x) ** 3


class Track:
    def __init__(self, v0):
        self.keys = [(-1e9, v0, 'hold', 0.0, 0.14)]

    def key(self, t, v, mode='snap', dur=0.3, amp=0.14):
        self.keys.append((t, v, mode, dur, amp))
        self.keys.sort(key=lambda k: k[0])
        return self

    def _f(self, j, start, x):
        tk, v, mode, dur, amp = self.keys[j]
        num = isinstance(v, (int, float, np.floating)) and not isinstance(v, bool)
        if not num or not isinstance(start, (int, float, np.floating)) or isinstance(start, bool):
            return v
        if mode == 'snap':
            return v + (v - start) * spring(max(0.0, x - tk), amp)
        if mode == 'ease':
            return start + (v - start) * ease((x - tk) / max(dur, 1e-6))
        return v

    def __call__(self, t):
        start = self.keys[0][1]
        jl = 0
        for j in range(1, len(self.keys)):
            if self.keys[j][0] > t:
                break
            start = self._f(j - 1, start, self.keys[j][0])
            jl = j
        return self._f(jl, start, t)


class PoseTrack:
    """Per-parameter tracks; key(t, mode=..., **params)."""

    def __init__(self, **base):
        self.base = dict(base)
        self.tracks = {}

    def key(self, t, mode='snap', dur=0.3, amp=0.14, **params):
        for k, v in params.items():
            if k not in self.tracks:
                self.tracks[k] = Track(self.base.get(k, v))
            m = mode if isinstance(v, (int, float)) and not isinstance(v, bool) else 'hold'
            self.tracks[k].key(t, v, m, dur, amp)
        return self

    def __call__(self, t):
        out = dict(self.base)
        for k, tr in self.tracks.items():
            out[k] = tr(t)
        return out


# ---------------------------------------------------------------- behaviours
def breathe(t, rate=0.28, amp=0.008, phase=0.0):
    return 1 + amp * np.sin(2 * np.pi * (rate * t + phase))


def chuckle(t, t0, dur=0.6, rate=7.0, amp=7.0):
    """Silent chuckle: quick shoulder/body bounces (design units, y)."""
    x = t - t0
    if x < 0 or x > dur:
        return 0.0
    env = np.sin(np.pi * x / dur)
    return -abs(np.sin(2 * np.pi * rate * x)) * amp * env


def heave(t, rate=1.6, amp=0.02):
    """Angry chest heaving."""
    return 1 + amp * max(0, np.sin(2 * np.pi * rate * t))


def blinks(seed, t0, t1, every=(1.8, 3.6), length=0.1):
    """Blink intervals between t0 and t1."""
    r = K.rng('blink', seed)
    out = []
    t = t0 + r.uniform(0.3, 1.2)
    while t < t1:
        out.append((t, t + length))
        t += r.uniform(*every)
    return out


def in_any(t, spans):
    return any(a <= t < b for a, b in spans)


def face_cadence(seed, t0, t1, lo=0.3, hi=0.8):
    """Change points where the face gets a new micro-variation."""
    r = K.rng('cadence', seed)
    pts = [t0]
    t = t0
    while t < t1:
        t += r.uniform(lo, hi)
        pts.append(t)
    return pts


def micro(seed, k):
    """A small face variation (gaze, brow, smile) for cadence step k."""
    r = K.rng('micro', seed, k)
    gx = float(np.round(r.uniform(-0.35, 0.45), 1))
    gy = float(np.round(r.uniform(-0.15, 0.25), 1))
    return dict(gaze=(gx, gy), brow_in=float(np.round(r.uniform(-0.15, 0.15), 2)),
                brow_out=float(np.round(r.uniform(-0.2, 0.1), 2)))


def lipsync_curve(wav, sr, fps=FPS, smooth=0.05):
    """Per-frame mouth opening 0..1 from a voice clip's envelope."""
    hop = int(sr / fps)
    n = int(np.ceil(len(wav) / hop))
    env = np.array([np.sqrt(np.mean(wav[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
    env = env / (np.percentile(env, 95) + 1e-9)
    k = max(1, int(smooth * fps))
    env = np.convolve(env, np.ones(k) / k, mode='same')
    levels = np.array([0.0, 0.32, 0.62, 0.95])
    q = levels[np.argmin(np.abs(env[:, None] * 0.95 - levels[None, :]), axis=1)]
    return q
