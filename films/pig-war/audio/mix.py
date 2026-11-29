"""The mix: narration on top, music ducked under it, one effect per event landed
on its frame (from each shot's sfx()), an ambience bed per location with J-cuts,
and an old-reel character (band-limited music and effects, hiss and crackle).
Writes audio/mix.wav (48 kHz stereo, pre-master) and audio/sfx_events.json.
"""
import json
import os
import sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.environ.get('LIB', '/home/user/lemo-opuscar')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(LIB, 'core', 'audio'))
import sfx as X        # noqa: E402
import sampler as SM   # noqa: E402

SR = 48000
SM.seed(5)
R = np.random.default_rng(1859)
TL = json.load(open(os.path.join(HERE, 'out', 'timeline.json')))
DUR = TL['dur']
N = int(DUR * SR)


def bp(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)


def lp(x, f, o=2):
    return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)


def hp(x, f, o=2):
    return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)


def tt(d):
    return np.arange(int(round(d * SR))) / SR


def env(d, a=0.005, decay=0.1):
    t = tt(d)
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / decay)


def noise(d):
    return R.standard_normal(int(round(d * SR)))


def norm(x, p=1.0):
    m = np.abs(x).max()
    return x * (p / m) if m > 0 else x


def addm(*parts):
    """Sum arrays of different lengths (pads with zeros)."""
    parts = [np.asarray(p, np.float64) for p in parts]
    n = max(len(p) for p in parts)
    out = np.zeros(n)
    for p in parts:
        out[:len(p)] += p
    return out


def samp(inst, pitch, dur=0.6, vel=0.8):
    I = SM.load(inst)
    if I.kind == 'hit':
        y = SM.hit(I, pitch, vel, dur)
    else:
        y = SM.note(I, pitch, dur, vel)
    y = np.asarray(y, np.float32)
    return y.mean(1) if y.ndim == 2 else y


def formant_voice(f0_curve, d, formants, breath=0.15):
    """Pulse train through formant band-passes (animal noises)."""
    t = tt(d)
    f0 = np.interp(t, np.linspace(0, d, len(f0_curve)), f0_curve)
    ph = np.cumsum(f0 / SR)
    pulse = (np.mod(ph, 1.0) < 0.12).astype(float) - 0.12
    src = pulse + breath * noise(d)
    out = sum(a * bp(src, f * 0.82, f * 1.18) for f, a in formants)
    return out


# ------------------------------------------------------------------ the sound library
def S_whoosh(): return norm(X.whoosh(0.32)) * 0.8
def S_whoosh_soft(): return norm(lp(X.whoosh(0.6), 3000)) * 0.6
def S_hit(): return norm(addm(X.thump(1.0, 75) * 0.8, samp('snare', 'on', 0.3, 0.7) * 0.5))
def S_pop(): return norm(X.pop()) * 0.7
def S_ding(): return norm(samp('glockenspiel', 'A#6', 1.2, 0.7))
def S_chime(): return norm(addm(samp('glockenspiel', 'F6', 1.2, 0.6), samp('glockenspiel', 'A#6', 1.2, 0.4)))
def S_ding_gold(): return norm(samp('triangle', 'open', 1.0, 0.6)) * 0.7
def S_gold_glint(): return norm(samp('glockenspiel', 'C7', 0.8, 0.5)) * 0.6
def S_wink(): return norm(samp('triangle', 'open', 1.0, 0.7)) * 0.7
def S_tick(): return norm(samp('woodblock', 'a', 0.2, 0.6)) * 0.6
def S_tut():
    a = samp('woodblock', 'b', 0.15, 0.5)
    out = np.zeros(int(0.45 * SR))
    out[:len(a)] += a[:len(out)]
    out[int(0.2 * SR):int(0.2 * SR) + len(a)] += a[:len(out) - int(0.2 * SR)]
    return norm(out) * 0.6


def S_sting():
    out = np.zeros(int(1.2 * SR))
    for inst, p, g in (('trumpet_stac', 'D5', 0.8), ('trumpet_stac', 'G#4', 0.7), ('trombone_stac', 'D3', 0.8),
                       ('timpani', 'A#1', 0.9)):
        y = samp(inst, p, 0.5, 0.9)[:len(out)]
        out[:len(y)] += y * g
    return norm(out)


def S_sting_small():
    out = np.zeros(int(0.8 * SR))
    for k, p in enumerate(('F5', 'B5')):
        y = samp('xylophone', p, 0.4, 0.8)
        i0 = int(k * 0.07 * SR)
        out[i0:i0 + len(y)] += y[:len(out) - i0]
    return norm(out) * 0.8


def S_shout_brass():
    out = np.zeros(int(0.9 * SR))
    for k, p in enumerate(('A#3', 'A3', 'G#3')):
        y = samp('trumpet_mute', p, 0.25, 0.8)
        i0 = int(k * 0.18 * SR)
        out[i0:i0 + len(y)] += y[:len(out) - i0]
    return norm(out) * 0.8


def S_gasp_brass():
    out = np.zeros(int(0.8 * SR))
    for k, p in enumerate(('F3', 'D3')):
        y = samp('trombone_stac', p, 0.3, 0.7)
        i0 = int(k * 0.2 * SR)
        out[i0:i0 + len(y)] += y[:len(out) - i0]
    return norm(out) * 0.7


def S_cannon_run():
    d = 0.7
    rumble = lp(noise(d), 180) * env(d, 0.05, 0.25) * 2.5
    wood = bp(noise(d), 300, 900) * env(d, 0.01, 0.08) * 0.6
    return norm(addm(rumble + wood, X.thump(0.8, 55)))


def S_fuse():
    d = 1.6
    crack = np.zeros(int(d * SR))
    for k in range(70):
        i = R.integers(0, len(crack) - 400)
        crack[i:i + 200] += R.standard_normal(200) * np.exp(-np.arange(200) / 40) * R.uniform(0.2, 1)
    hiss = hp(noise(d), 4000) * 0.25
    e = np.minimum(1, tt(d) / 0.1) * np.minimum(1, (d - tt(d)) / 0.3)
    return norm((hp(crack, 1500) + hiss) * e) * 0.6


def S_chew():
    out = np.zeros(int(0.9 * SR))
    for k in range(4):
        b = bp(noise(0.08), 400, 2500) * env(0.08, 0.002, 0.02)
        i0 = int(k * 0.2 * SR)
        out[i0:i0 + len(b)] += b
    return norm(out) * 0.5


def S_oink():
    d = 0.32
    f0 = [110, 150, 170, 120, 90]
    y = formant_voice(f0, d, [(600, 1.0), (1100, 0.7), (2500, 0.25)], breath=0.4)
    return norm(y * env(d, 0.02, 0.18)) * 0.9


def S_grunt():
    d = 0.45
    y = formant_voice([95, 105, 85], d, [(450, 1.0), (900, 0.6), (2200, 0.2)], breath=0.6)
    return norm(y * env(d, 0.03, 0.25)) * 0.8


def S_baa():
    d = 0.7
    t = np.linspace(0, 1, 40)
    f0 = 230 + 25 * np.sin(2 * np.pi * 7 * t * d)
    y = formant_voice(f0, d, [(700, 1.0), (1700, 0.6), (2600, 0.3)], breath=0.2)
    return norm(y * env(d, 0.04, 0.4)) * 0.6


def S_crow():
    out = np.zeros(int(0.9 * SR))
    for k in range(2):
        d = 0.22
        y = formant_voice([700, 760, 650], d, [(1200, 1.0), (2100, 0.6)], breath=0.9)
        y = y * env(d, 0.01, 0.12)
        i0 = int(k * 0.32 * SR)
        out[i0:i0 + len(y)] += y
    return norm(out) * 0.5


def S_crows():
    out = np.zeros(int(1.4 * SR))
    for k in range(5):
        y = S_crow()[:int(0.3 * SR)]
        i0 = int(R.uniform(0, 0.8) * SR)
        out[i0:i0 + len(y)] += y * R.uniform(0.5, 1)
    flut = bp(noise(1.0), 300, 2000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 14 * tt(1.0)))) * env(1.0, 0.01, 0.4)
    out[:len(flut)] += flut * 0.5
    return norm(out) * 0.8


def S_dig():
    d = 0.22
    y = bp(X.brown(d), 200, 1800) * env(d, 0.01, 0.08)
    grit = bp(noise(d), 2000, 6000) * env(d, 0.002, 0.03) * 0.3
    return norm(y + grit) * 0.6


def S_squeak():
    d = 0.35
    t = tt(d)
    f = 2400 + 400 * np.sin(2 * np.pi * 9 * t)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, 0.02, 0.15)
    return norm(y) * 0.25


def S_hop():
    d = 0.18
    return norm(lp(noise(d), 400) * env(d, 0.002, 0.04) + np.sin(2 * np.pi * 120 * tt(d)) * env(d, 0.002, 0.05)) * 0.6


def S_thump_soft(): return norm(X.thump(0.6, 90)) * 0.5
def S_trot(): return norm(samp('woodblock', 'c', 0.15, 0.35)) * 0.4
def S_tip(): return norm(bp(noise(0.2), 800, 4000) * env(0.2, 0.02, 0.06)) * 0.3
def S_growl(): return norm(lp(noise(0.5), 220) * env(0.5, 0.05, 0.2)) * 0.5
def S_click(): return norm(X.click(0.7)) * 0.5


def S_bang():
    d = 1.4
    crack = hp(noise(0.05), 1500) * env(0.05, 0.0005, 0.01) * 3
    boom = lp(noise(d), 300) * env(d, 0.002, 0.18) * 3
    tail = bp(noise(d), 200, 3000) * env(d, 0.05, 0.5) * 0.4
    out = boom + tail
    out[:len(crack)] += crack
    return norm(out)


def S_coin():
    d = 1.0
    t = tt(d)
    y = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / tau) for f, a, tau in
            [(3150, 1, 0.5), (4720, 0.6, 0.3), (6890, 0.4, 0.2), (2210, 0.3, 0.6)])
    return norm(y) * 0.5


def S_clink():
    d = 0.8
    t = tt(d)
    y = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / tau) for f, a, tau in
            [(1850, 1, 0.25), (2740, 0.6, 0.18), (4100, 0.3, 0.1)])
    return norm(y) * 0.5


def S_whump():
    return norm(lp(noise(0.25), 500) * env(0.25, 0.005, 0.06)) * 0.5


def S_slap():
    d = 0.3
    y = bp(noise(d), 900, 5000) * env(d, 0.001, 0.03) + lp(noise(d), 200) * env(d, 0.002, 0.06) * 0.8
    return norm(y)


def S_paper():
    d = 0.6
    am = np.abs(lp(noise(d), 30))
    return norm(bp(noise(d), 1500, 7000) * am) * 0.35


def S_scratch():
    d = 0.7
    am = (np.abs(lp(noise(d), 60)) > 0.6).astype(float)
    return norm(bp(noise(d), 2500, 8000) * lp(am, 200)) * 0.3


def S_pin():
    return norm(addm(samp('woodblock', 'a', 0.2, 0.8), S_coin()[:int(0.2 * SR)] * 0.3)) * 0.8


def S_boat_grind():
    d = 0.9
    g = np.zeros(int(d * SR))
    for k in range(90):
        i = R.integers(0, len(g) - 300)
        g[i:i + 240] += R.standard_normal(240) * np.exp(-np.arange(240) / 60)
    return norm(bp(g, 300, 4000) * env(d, 0.02, 0.4) + lp(noise(d), 150) * env(d, 0.01, 0.3)) * 0.8


def S_oars():
    d = 1.2
    out = np.zeros(int(d * SR))
    for k in range(2):
        s = lp(noise(0.4), 1200) * env(0.4, 0.05, 0.15)
        i0 = int(k * 0.55 * SR)
        out[i0:i0 + len(s)] += s
    return norm(out) * 0.5


def S_boot():
    d = 0.2
    g = np.zeros(int(d * SR))
    for k in range(25):
        i = R.integers(0, len(g) - 200)
        g[i:i + 150] += R.standard_normal(150) * np.exp(-np.arange(150) / 40)
    return norm(bp(g, 400, 5000) * env(d, 0.003, 0.06)) * 0.4


def S_march_feet():
    out = np.zeros(int(1.6 * SR))
    for k in range(6):
        b = S_boot()
        i0 = int(k * (16 / 30) / 2 * SR)
        out[i0:i0 + len(b)] += b
    return norm(out) * 0.6


def S_shing():
    d = 1.4
    t = tt(d)
    y = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / tau) for f, a, tau in
            [(2600, 1, 0.6), (3900, 0.6, 0.4), (5300, 0.4, 0.3), (7100, 0.2, 0.2)])
    sw = bp(noise(0.25), 2000, 8000) * env(0.25, 0.1, 0.08)
    y = addm(y, sw)
    return norm(y) * 0.5


def S_flag():
    d = 1.2
    am = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 9 * tt(d)))
    return norm(bp(noise(d), 300, 2500) * lp(am, 40) * env(d, 0.2, 0.6)) * 0.3


def S_bell(): return norm(samp('tubular_bells', 'C5', 2.0, 0.6)) * 0.7
def S_bell_small(): return norm(samp('tubular_bells', 'G4', 1.2, 0.4)) * 0.5
def S_creak(): return norm(X.creak(0.6)) * 0.4


def S_cannon_pop():
    return norm(addm(X.pop() * 0.6, X.thump(0.7, 60))) * 0.6


def S_gunport():
    return norm(addm(samp('woodblock', 'c', 0.2, 0.6), X.thump(0.5, 110) * 0.5)) * 0.5


def S_stomp():
    d = 0.5
    return norm(lp(noise(d), 300) * env(d, 0.002, 0.07) * 2 + bp(noise(d), 500, 3000) * env(d, 0.002, 0.03)) * 0.9


def S_tear():
    d = 0.5
    g = np.zeros(int(d * SR))
    for k in range(160):
        i = int(k / 160 * (len(g) - 200)) + R.integers(0, 80)
        g[i:i + 120] += R.standard_normal(120) * np.exp(-np.arange(120) / 25) * R.uniform(0.3, 1)
    return norm(bp(g, 1200, 9000) * np.minimum(1, (d - tt(d)) / 0.1)) * 0.8


def S_fizz():
    d = 1.4
    hiss = hp(noise(d), 3000) * env(d, 0.005, 0.5)
    bub = np.zeros(len(hiss))
    for k in range(20):
        i = R.integers(0, len(bub) - 2000)
        f = R.uniform(600, 1500)
        bub[i:i + 1500] += np.sin(2 * np.pi * np.linspace(f, f * 1.6, 1500) * np.arange(1500) / SR) * np.exp(
            -np.arange(1500) / 300) * 0.3
    return norm(hiss + bub) * 0.7


def S_firework():
    d = 1.0
    out = addm(X.pop() * 0.8, np.zeros(int(d * SR)))
    for k in range(40):
        i = R.integers(int(0.1 * SR), len(out) - 200)
        out[i:i + 120] += R.standard_normal(120) * np.exp(-np.arange(120) / 20) * 0.3
    return norm(out) * 0.6


def S_fiddle_flourish():
    out = np.zeros(int(0.9 * SR))
    for k, p in enumerate(('F5', 'G5', 'A5', 'A#5', 'C6', 'D6')):
        y = samp('xylophone', p, 0.25, 0.6)
        i0 = int(k * 0.06 * SR)
        out[i0:i0 + len(y)] += y[:len(out) - i0]
    return norm(out) * 0.6


def S_stamp():
    return norm(addm(X.thump(1.0, 70) * 1.2, samp('woodblock', 'c', 0.2, 0.9)))


def S_wave():
    d = 1.6
    return norm(lp(noise(d), 900) * np.sin(np.pi * tt(d) / d) ** 2) * 0.5


def S_ghost():
    out = np.zeros(int(2.5 * SR))
    for k, p in enumerate(('D6', 'F6', 'A#6')):
        y = samp('vibraphone_bowed', p, 1.6, 0.4)
        i0 = int(k * 0.25 * SR)
        out[i0:i0 + len(y)] += y[:len(out) - i0]
    return norm(out) * 0.5


LIB_FX = {k[2:]: v for k, v in globals().items() if k.startswith('S_') and callable(v)}
_cache = {}


def fx(name):
    if name not in _cache:
        if name not in LIB_FX:
            print('missing sfx', name)
            return np.zeros(10)
        _cache[name] = np.asarray(LIB_FX[name](), np.float32)
    return _cache[name]


# ------------------------------------------------------------------ ambience beds per location
def bed(kind, d):
    n = int(d * SR)
    if kind == 'farm':
        wind = lp(X.brown(d), 500) * 0.25
        out = wind
        for k in range(int(d * 1.3)):
            i = R.integers(0, max(1, n - 8000))
            f = R.uniform(2800, 4200)
            ch = np.sin(2 * np.pi * np.linspace(f, f * 1.2, 2500) * np.arange(2500) / SR) * np.exp(-np.arange(2500) / 700)
            out[i:i + 2500] += ch * 0.05
        return out
    if kind in ('sea', 'gunport', 'deck', 'beach'):
        surf = lp(noise(d), 700) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.18 * tt(d))) * 0.25
        return surf
    if kind == 'cabin':
        return addm(lp(X.brown(d), 300) * 0.12, hp(noise(d), 6000) * 0.01)
    if kind == 'english_camp':
        murmur = bp(noise(d), 250, 1200) * (0.6 + 0.4 * lp(np.abs(noise(d)), 3) * 6) * 0.08
        return addm(murmur, lp(X.brown(d), 400) * 0.1)
    if kind == 'study':
        out = lp(X.brown(d), 250) * 0.08
        for k in range(int(d)):
            y = fx('tick') * 0.25
            i = int(k * SR)
            out[i:i + len(y)] += y[:len(out) - i]
        return out
    if kind == 'map':
        return lp(X.brown(d), 300) * 0.06
    return np.zeros(n)


# ------------------------------------------------------------------ build
def main():
    import shots as SH
    shots = SH.all_shots()
    events = []
    for s in shots:
        s.setup()
        for e in s.sfx():
            events.append(dict(t=float(e[0]), name=e[1], gain=float(e[2]), pan=float(e[3]), shot=s.id))
    events.sort(key=lambda e: e['t'])
    json.dump(events, open(os.path.join(HERE, 'audio', 'sfx_events.json'), 'w'), indent=0)

    fxbus = np.zeros((N, 2), np.float32)
    for e in events:
        y = fx(e['name'])
        i0 = int(round(e['t'] * SR))
        if i0 >= N:
            continue
        y = y[:N - i0]
        L = np.sqrt(0.5 * (1 - e['pan']))
        Rr = np.sqrt(0.5 * (1 + e['pan']))
        fxbus[i0:i0 + len(y), 0] += y * e['gain'] * L
        fxbus[i0:i0 + len(y), 1] += y * e['gain'] * Rr

    amb = np.zeros(N, np.float32)
    for k, s in enumerate(shots):
        a = max(0.0, s.start - 0.25)              # J-cut: the next place is heard a moment early
        b = min(DUR, s.end + 0.15)
        d = b - a
        if d <= 0.05:
            continue
        y = bed(s.set, d)
        y = np.asarray(y, np.float64)[:int(round(d * SR))]
        fade = int(0.2 * SR)
        e = np.ones(len(y))
        e[:fade] = np.linspace(0, 1, fade)
        e[-fade:] = np.minimum(e[-fade:], np.linspace(1, 0, fade))
        i0 = int(a * SR)
        amb[i0:i0 + len(y)] += (y * e)[:N - i0]

    voice, vsr = sf.read(os.path.join(HERE, 'audio', 'narration.wav'), dtype='float32')
    voice = voice[:N] if len(voice) >= N else np.pad(voice, (0, N - len(voice)))
    voice = hp(voice, 75)
    voice = X.compress(voice / (np.abs(voice).max() + 1e-9) * 0.9, thr=0.22, ratio=3.2)
    music, msr = sf.read(os.path.join(HERE, 'audio', 'music.wav'), dtype='float32')
    music = music[:N] if len(music) >= N else np.pad(music, ((0, N - len(music)), (0, 0)))

    # ducking envelope from the voice
    win = int(0.03 * SR)
    venv = np.sqrt(np.convolve(voice ** 2, np.ones(win) / win, mode='same'))
    act = (venv > 0.02).astype(float)
    k = int(0.18 * SR)
    act = np.convolve(act, np.ones(k) / k, mode='same')
    act = np.clip(act * 1.6, 0, 1)
    duck_m = 1 - 0.62 * act          # about -8.4 dB under the voice
    duck_f = 1 - 0.3 * act

    # old-reel character on music + effects: band-limited, a touch of saturation
    def reel(x):
        y = np.stack([lp(hp(x[:, c], 85), 8500) for c in range(2)], 1)
        return np.tanh(y * 1.4) / 1.4

    music = reel(music) * duck_m[:, None]
    fxbus = reel(fxbus) * duck_f[:, None]
    hiss = (hp(noise(DUR), 2500) * 0.012).astype(np.float32)
    crack = np.zeros(N, np.float32)
    for k in range(int(DUR * 6)):
        i = R.integers(0, N - 100)
        crack[i:i + 60] += R.standard_normal(60) * np.exp(-np.arange(60) / 10) * R.uniform(0.01, 0.05)

    # balance (RMS): voice clearly on top
    def rms(x):
        return float(np.sqrt(np.mean(np.asarray(x, np.float64) ** 2) + 1e-12))

    v = voice * (0.2 / rms(voice[np.abs(voice) > 0.01]) if np.any(np.abs(voice) > 0.01) else 1)
    mix = np.zeros((N, 2), np.float32)
    mix += v[:, None] * 1.0
    mix += music * 0.42
    mix += fxbus * 0.5
    mix += (amb * 0.55)[:, None]
    mix += (hiss + crack)[:, None]
    peak = np.abs(mix).max()
    mix = mix / peak * 0.89
    sf.write(os.path.join(HERE, 'audio', 'mix.wav'), mix, SR)
    print('mix', round(DUR, 2), 's; events', len(events), '; per 10 s', round(len(events) / DUR * 10, 1))
    missing = sorted({e['name'] for e in events if e['name'] not in LIB_FX})
    if missing:
        print('MISSING', missing)


if __name__ == '__main__':
    main()
