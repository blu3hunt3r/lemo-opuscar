"""Two-pass loudnorm to -14 LUFS / -1.2 dBTP (ffmpeg), length-checked.
  python audio/master.py   -> audio/master.wav
"""
import json
import os
import re
import subprocess
import soundfile as sf

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(HERE, 'audio', 'mix.wav')
dst = os.path.join(HERE, 'audio', 'master.wav')
I, TP, LRA = -14.0, -1.2, 11.0

p = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', src, '-af',
                    f'loudnorm=I={I}:TP={TP}:LRA={LRA}:print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True)
m = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', p.stderr, re.S).group(0))
af = (f"loudnorm=I={I}:TP={TP}:LRA={LRA}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
      f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-i', src, '-af', af, '-ar', '48000',
                '-c:a', 'pcm_s16le', dst], check=True)
a, sr = sf.read(src)
b, sr2 = sf.read(dst)
print('in', round(len(a) / sr, 3), 's  out', round(len(b) / sr2, 3), 's')
q = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', dst, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
summ = q[q.rfind('Summary:'):]
print(' '.join(summ.split()))
