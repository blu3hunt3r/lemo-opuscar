"""Original score for THE PIG WAR, built on the film's own clock.

2/4 fife-and-drum march at 112.5 bpm (one beat = 16 frames at 30 fps), a bassoon
"pig" motif, brass for the British fleet, a dead stop on "Everyone waits for one
order", silence under the admiral, a glockenspiel peace waltz, a pompous brass
chorale for the Kaiser, a lone fife going home, and a tuba "wah" on the last pig.
Writes audio/music.wav (48 kHz stereo).
"""
import json
import os
import sys
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.environ.get('LIB', '/home/user/lemo-opuscar')
sys.path.insert(0, os.path.join(LIB, 'core', 'audio'))
import sampler as SM  # noqa: E402

SM.seed(11)
TL = json.load(open(os.path.join(HERE, 'out', 'timeline.json')))
BEAT = 16 / 30          # 0.5333 s
E8 = BEAT / 2
S16 = BEAT / 4


def word(line, w, which='t0'):
    ws = [x for x in TL['words'] if x['line'] == line]
    if isinstance(w, int):
        return ws[w][which]
    for x in ws:
        if x['w'].strip('.,:;!?').lower() == w.lower():
            return x[which]
    raise KeyError((line, w))


def line(lid, which='t0'):
    return next(L[which] for L in TL['lines'] if L['id'] == lid)


def grid(t, origin=0.0, step=BEAT):
    """Snap t to the beat grid."""
    return origin + round((t - origin) / step) * step


EV = []


def n(t, inst, pitch, dur, vel=0.7, pan=0.0, gain=1.0):
    EV.append((t, inst, pitch, dur, vel, pan, gain))


# ------------------------------------------------------------------ material
MARCH = [  # (eighth-note steps) piccolo melody, Bb major, 8 bars x 4 eighths
    'Bb5', 'D6', 'F6', 'D6', 'Eb6', 'C6', 'A5', 'F6',
    'Bb5', 'D6', 'F6', 'Bb6', 'A6', 'F6', 'F6', None,
    'G6', 'Eb6', 'C6', 'A5', 'Bb5', 'D6', 'C6', 'A5',
    'Bb5', 'F6', 'D6', 'F6', 'Bb6', None, 'Bb5', None]
MARCH_B = [  # second strain, more swagger
    'F6', 'F6', 'G6', 'F6', 'D6', 'Bb5', 'D6', 'F6',
    'Eb6', 'Eb6', 'F6', 'Eb6', 'C6', 'A5', 'C6', 'Eb6',
    'D6', 'F6', 'Bb6', 'A6', 'G6', 'Eb6', 'C6', 'A5',
    'Bb5', 'D6', 'C6', 'A5', 'Bb5', None, None, None]
CHORDS = ['Bb', 'F', 'Bb', 'F', 'Eb', 'Bb', 'F', 'Bb']
ROOT = {'Bb': ('A#1', 'F2'), 'F': ('F1', 'C2'), 'Eb': ('D#2', 'A#1'), 'C': ('C2', 'G1'), 'G': ('G1', 'D2')}


def march(t0, bars, melody=MARCH, vel=0.62, picc=True, brass=False, drums=1.0, tuba=True):
    for b in range(bars):
        tb = t0 + b * 2 * BEAT
        ch = CHORDS[b % 8]
        if tuba:
            r, f = ROOT[ch]
            n(tb, 'tuba_stac', r, 0.3, 0.78 * drums + 0.1, -0.1)
            n(tb + BEAT, 'tuba_stac', f, 0.25, 0.6 * drums + 0.1, -0.1)
        if drums > 0:
            n(tb, 'bass_drum', None, 0.6, 0.55 * drums, 0.0)
            for k, (dt, v) in enumerate(((0, .7), (E8, .45), (E8 + S16, .4), (BEAT, .6), (BEAT + E8, .45))):
                n(tb + dt, 'snare', 'on', 0.2, v * drums, 0.15)
        if picc:
            for k in range(4):
                p = melody[(b * 4 + k) % len(melody)]
                if p:
                    n(tb + k * E8, 'piccolo', p, E8 * 0.85, vel, 0.1)
        if brass:
            n(tb, 'trumpet_stac', {'Bb': 'D5', 'F': 'C5', 'Eb': 'Eb5'}.get(ch, 'D5'), 0.2, 0.45, -0.25)
            n(tb + BEAT, 'trumpet_stac', {'Bb': 'F4', 'F': 'A4', 'Eb': 'G4'}.get(ch, 'F4'), 0.2, 0.4, -0.25)


def pig_motif(t_end, vel=0.75):
    """Three bassoon grunts landing on t_end."""
    for k, p in enumerate(('A#2', 'F2', 'A#1')):
        n(t_end - (2 - k) * E8, 'bassoon_stac', p, 0.22, vel, 0.2)


def wah(t, pitches=('F3', 'E3', 'D#3', 'D3'), vel=0.6):
    for k, p in enumerate(pitches):
        n(t + k * 0.16, 'trumpet_mute', p, 0.18 if k < len(pitches) - 1 else 0.5, vel, -0.15)


# ------------------------------------------------------------------ cues
pig1 = word('L01', 'pig', 't0')
# HOOK: a timpani hit with the cannon, a snare roll, the pig motif on "pig"
n(0.30, 'timpani', 'F2', 1.2, 0.7)
n(0.30, 'bass_drum', None, 1.0, 0.7)
n(0.55, 'snare', 'roll', 1.1, 0.35, 0.1)
n(1.62, 'crash', None, 1.0, 0.35, -0.2)
pig_motif(pig1 + 0.02)

# MARCH from line 2 to line 5 (A strain), pig motifs on "pig"
mA = grid(line('L02') - 0.05)
march(mA, 12, MARCH, vel=0.55)
pig_motif(word('L04', 'pig') + 0.02, 0.7)
pig_motif(word('L05', 'pig') + 0.02, 0.6)

# L06: "Cutlar loses it" — tension: drop the melody, roll; "He shoots the pig" — stop + bang
t6 = line('L06')
mstop = word('L06', 'shoots')
n(t6, 'snare', 'roll', mstop - t6, 0.4, 0.1)
for k in range(int((mstop - t6) / E8)):
    n(t6 + k * E8, 'tuba_stac', ['A#1', 'B1', 'C2', 'C#2', 'D2', 'D#2', 'E2', 'F2'][min(k, 7)], 0.2, 0.55, -0.1)
n(word('L06', 'pig'), 'crash', None, 1.2, 0.45)
n(word('L06', 'pig'), 'timpani', 'A#1', 1.0, 0.8)

# L07: sheepish bassoon on "offers to pay"; Griffin's hundred: muted trumpet wah
t7 = line('L07')
for k, p in enumerate(('D3', 'C3', 'A#2', 'C3', 'A#2')):
    n(t7 + 0.1 + k * E8, 'bassoon_stac', p, 0.2, 0.55, 0.2)
wah(word('L07', 'Griffin'), ('A#3', 'A3', 'G#3', 'G3'), 0.55)

# L08-L10: B strain with brass, fanfare for the soldiers
mB = grid(line('L08') - 0.05, mA)
march(mB, 9, MARCH_B, vel=0.55, brass=True)
tf = word('L09', 'soldiers', 't0')
for k, p in enumerate(('A#4', 'D5', 'F5', 'A#5')):
    n(tf - 0.4 + k * S16 * 1.2, 'trumpet_stac', p, 0.15, 0.6, -0.2)

# L11: Britain answers: horns and trombones, timpani
t11 = grid(line('L11') - 0.05, mA)
for k, (h, tb) in enumerate((('A#3', 'D3'), ('F3', 'A#2'), ('G3', 'D#3'), ('F3', 'C3'))):
    n(t11 + k * BEAT, 'horn', h, BEAT * 0.95, 0.6, 0.2)
    n(t11 + k * BEAT, 'trombone_stac', tb, BEAT * 0.6, 0.55, 0.25)
    n(t11 + k * BEAT, 'timpani', 'A#1' if k % 2 == 0 else 'F2', 0.5, 0.45)

# L12-L13: everything stacked, building; cannons pop on beats (foley follows the same grid)
m12 = grid(line('L12') - 0.05, mA)
bars12 = int((line('L14') - m12) / (2 * BEAT))
march(m12, bars12, MARCH, vel=0.6, brass=True, drums=1.25)
for b in range(bars12):
    n(m12 + b * 2 * BEAT, 'horn', 'A#2' if b % 2 == 0 else 'F2', 2 * BEAT * 0.9, 0.35 + 0.04 * b, 0.25)
# the dead stop: one big hit as line 14 begins, then nothing
stop = line('L14') - 0.06
n(stop, 'crash', None, 1.0, 0.55)
n(stop, 'timpani', 'A#1', 0.8, 0.85)
n(stop, 'bass_drum', None, 0.8, 0.8)

# L15-L16: a quiet timpani roll creeping up, cut dead on "refuses"
t15 = line('L15')
ref = word('L16', 'refuses', 't1')
k = 0
tt = t15
while tt < ref - 0.05:
    n(tt, 'timpani', 'D2', 0.12, 0.12 + 0.25 * (tt - t15) / (ref - t15), 0.0)
    tt += 0.085
    k += 1
# L17: no music under the admiral; the sting lands on "pig"
pig17 = word('L17', 'pig', 't0')
n(pig17 + 0.05, 'tuba_stac', 'A#1', 0.5, 0.8, -0.1)
n(pig17 + 0.05, 'bassoon_stac', 'A#2', 0.3, 0.7, 0.2)
n(pig17 + 0.05, 'glockenspiel', 'F6', 1.2, 0.6, 0.2)

# L18: relief chime
n(word('L18', 'fired', 't0'), 'glockenspiel', 'A#6', 1.5, 0.55, 0.15)
n(word('L18', 'fired', 't0') + 0.18, 'glockenspiel', 'F6', 1.5, 0.45, 0.15)

# L19-L21: the peace waltz (3/4 on the same beat): glockenspiel + flute over pizzicato
tw = grid(line('L19') - 0.05, 0.0)
WALTZ = ['D6', 'F6', 'A#6', 'A6', 'F6', 'C6', 'D6', 'F6', 'D6', 'C6', 'A5', 'F5',
         'G5', 'A#5', 'D6', 'C6', 'A5', 'F5', 'A#5', None, None, 'F5', 'A5', 'C6']
WCH = ['Bb', 'F', 'Bb', 'F', 'Eb', 'Bb', 'F', 'Bb']
bars_w = int((line('L22') - tw) / (3 * BEAT)) + 1
for b in range(bars_w):
    tb = tw + b * 3 * BEAT
    ch = WCH[b % 8]
    r, f = ROOT[ch]
    n(tb, 'cellos_pizz', {'Bb': 'A#2', 'F': 'F2', 'Eb': 'D#2'}[ch], 0.5, 0.7, -0.2)
    for kk in (1, 2):
        for p in {'Bb': ('D4', 'F4'), 'F': ('C4', 'A3'), 'Eb': ('D#4', 'G4')}[ch]:
            n(tb + kk * BEAT, 'violins_pizz', p, 0.3, 0.45, 0.15)
    for kk in range(3):
        p = WALTZ[(b * 3 + kk) % len(WALTZ)]
        if p:
            n(tb + kk * BEAT, 'glockenspiel', p, 0.8, 0.42, 0.25)
            if b >= 2:
                n(tb + kk * BEAT, 'flute_stac', p, 0.3, 0.35, -0.1)
    if b >= 3:
        n(tb, 'xylophone', {'Bb': 'A#5', 'F': 'C6', 'Eb': 'D#6'}[ch], 0.3, 0.3, 0.3)

# L22: the Kaiser's chorale (pompous, slow), stamp on "America" gets a timpani
t22 = grid(line('L22') - 0.05, tw)
CHOR = [('A#3', 'F3', 'D3', 'A#1'), ('C4', 'A3', 'F3', 'F1'), ('D4', 'A#3', 'F3', 'A#1'),
        ('D#4', 'A#3', 'G3', 'D#2'), ('D4', 'A#3', 'F3', 'F1'), ('C4', 'A3', 'F3', 'F1'),
        ('A#3', 'F3', 'D3', 'A#1'), ('A#3', 'F3', 'D3', 'A#1')]
for k, (a, b2, c, d) in enumerate(CHOR):
    tt = t22 + k * 2 * BEAT * 0.55
    if tt > line('L23') - 0.2:
        break
    n(tt, 'horn', a, 1.0, 0.5, 0.2)
    n(tt, 'horn', b2, 1.0, 0.45, 0.25)
    n(tt, 'trombone_stac', c, 0.5, 0.45, -0.2)
    n(tt, 'tuba', d, 1.0, 0.5, -0.1)
n(word('L22', 'gives', 't0'), 'timpani', 'A#1', 1.0, 0.7)
n(word('L22', 'America', 't0'), 'glockenspiel', 'A#6', 1.0, 0.4)

# L23: the lone fife going home (the march tune, slow, wistful)
t23 = line('L23') - 0.1
for k, p in enumerate(('A#5', 'D6', 'F6', 'D6', 'D#6', 'C6')):
    n(t23 + k * E8 * 1.35, 'flute', p, E8 * 1.3, 0.5, 0.1)

# L24: the landing: hush, then the button on "pig"
pig24 = word('L24', 'pig', 't0')
n(line('L24'), 'glockenspiel', 'D6', 1.0, 0.3, 0.2)
n(line('L24') + BEAT, 'glockenspiel', 'F6', 1.0, 0.3, 0.2)
n(pig24, 'tuba_stac', 'F2', 0.35, 0.75, -0.1)
n(pig24 + 0.28, 'tuba', 'A#1', 0.9, 0.7, -0.1)
n(pig24 + 0.02, 'glockenspiel', 'A#6', 2.0, 0.6, 0.2)
n(pig24 + 0.28, 'horn', 'A#2', 1.6, 0.4, 0.2)
n(pig24 + 0.28, 'horn', 'F3', 1.6, 0.35, 0.25)
n(pig24 + 0.28, 'horn', 'D4', 1.6, 0.3, 0.25)

DUR = TL['dur'] + 0.5
buf = SM.render(EV, dur=DUR + 3)
buf = SM.room(buf, size=0.28, mix=0.16)
buf = buf[:int(TL['dur'] * SM.SR)]
sf.write(os.path.join(HERE, 'audio', 'music.wav'), buf, SM.SR)
print('music', round(len(buf) / SM.SR, 2), 's,', len(EV), 'notes; peak', round(float(np.abs(buf).max()), 3))
used = sorted(set(e[1] for e in EV))
open(os.path.join(HERE, 'audio', 'instruments_used.json'), 'w').write(json.dumps(used))
