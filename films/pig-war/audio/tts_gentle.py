"""Kokoro TTS with a gentle trim that keeps soft initial consonants (k, t, p).
usage: python tts_gentle.py lines.json out_dir  (same lines.json as core/tts/tts.py)"""
import sys, json, os
import numpy as np, soundfile as sf
LIB = os.environ.get('LIB', '/home/user/lemo-opuscar')
from kokoro_onnx import Kokoro
lines, out = json.load(open(sys.argv[1])), sys.argv[2]
only = set(sys.argv[3].split(',')) if len(sys.argv) > 3 else None
k = Kokoro(os.path.join(LIB, 'core/tts/kokoro-v1.0.onnx'), os.path.join(LIB, 'core/tts/voices-v1.0.bin'))
os.makedirs(out, exist_ok=True)
dpath = os.path.join(out, 'dur.json')
dur = json.load(open(dpath)) if os.path.exists(dpath) else {}
for L in lines:
    if only and L['id'] not in only:
        continue
    a, sr = k.create(L['text'], voice=L.get('voice', 'af_heart'), speed=L.get('speed', 1.0), lang=L.get('lang', 'en-us'))
    env = np.convolve(np.abs(a), np.ones(int(0.01 * sr)) / int(0.01 * sr), mode='same')
    thr = env.max() * 0.006
    nz = np.where(env > thr)[0]
    if len(nz):
        a = a[max(0, nz[0] - int(0.06 * sr)): nz[-1] + int(0.1 * sr)]
    fade = int(0.008 * sr)
    a[:fade] *= np.linspace(0, 1, fade)
    a[-fade:] *= np.linspace(1, 0, fade)
    sf.write(os.path.join(out, L['id'] + '.wav'), a, sr)
    dur[L['id']] = round(len(a) / sr, 3)
    print(L['id'], dur[L['id']])
json.dump(dur, open(dpath, 'w'), indent=1)
