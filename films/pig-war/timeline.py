"""The single source of truth: places every voice line, every word, every caption
chunk, every shot and every sound cue on one clock. Writes out/timeline.json and
audio/narration.wav.

  python timeline.py
"""
import json
import os
import re
import numpy as np
import soundfile as sf
import soxr

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
SR = 48000

# gap AFTER each line (seconds): very little dead air, two deliberate beats
GAP = {'L01': 0.22, 'L02': 0.14, 'L03': 0.14, 'L04': 0.12, 'L05': 0.14, 'L06': 0.14, 'L07': 0.12, 'L08': 0.14,
       'L09': 0.1, 'L10': 0.14, 'L11': 0.12, 'L12': 0.12, 'L13': 0.18,
       'L14': 0.85,                      # the held breath: music stops, reel hiss only
       'L15': 0.12, 'L16': 0.32, 'L17': 0.36, 'L18': 0.26, 'L19': 0.14, 'L20': 0.12, 'L21': 0.16,
       'L22': 0.14, 'L23': 0.42, 'L24': 1.55}
START = 0.3

# caption text (digits, as read) per line; spoken text lives in audio/lines.json
CAPTION = {
    'L02': "June 1859. San Juan Island. Britain and America both claim it.",
    'L10': "Captain George Pickett lands with 64 men.",
    'L12': "By late August: 461 Americans. 14 cannons.",
    'L13': "Against them: five warships, and over 2,000 British troops.",
    'L19': "Instead, both armies stay. For 12 years.",
    'L22': "In 1872, the German Kaiser is asked to settle it. He gives the islands to America.",
    'L07': "He offers to pay. Griffin wants $100.",
}


FUNC = {'the', 'a', 'an', 'to', 'is', 'in', 'of', 'and', 'by', 'with', 'over', 'for', 'at', 'his', 'their',
        'they', 'he', 'i', 'will', 'not', 'are', 'was', 'about', 'both'}


def split_phrase(ph):
    """Best split of a phrase into 1-4 word caption chunks (DP): balanced, never
    ending on a function word, never too wide."""
    n = len(ph)
    best = [(0.0, [])] + [(1e9, None)] * n
    for i in range(1, n + 1):
        for k in range(1, 5):
            j = i - k
            if j < 0:
                break
            part = ph[j:i]
            words = [x['w'] for x in part]
            chars = len(' '.join(words))
            cost = 0.8 + {1: 2.5 if n > 1 else 0.0, 2: 0.3, 3: 0.0, 4: 0.2}[k]
            if chars > 24:
                cost += (chars - 24) * 0.5
            if i == n and k == 4:
                cost += 0.3
            last = words[-1].strip('.,:;!?').lower()
            if i < n and last in FUNC:
                cost += 3.0
            c = best[j][0] + cost
            if c < best[i][0]:
                best[i] = (c, best[j][1] + [part])
    return best[n][1]


def caption_words(text):
    return text.split()


def main():
    lines = json.load(open(os.path.join(HERE, 'audio', 'lines.json')))
    words = json.load(open(os.path.join(HERE, 'audio', 'voice', 'words.json')))
    t = START
    out_lines, out_words = [], []
    track = np.zeros(int(SR * 90), np.float32)
    for L in lines:
        a, sr = sf.read(os.path.join(HERE, 'audio', 'voice', L['id'] + '.wav'), dtype='float32')
        if a.ndim > 1:
            a = a.mean(1)
        a = soxr.resample(a, sr, SR)
        dur = len(a) / SR
        i0 = int(round(t * SR))
        track[i0:i0 + len(a)] += a
        # spoken words with Whisper timings (clamped, monotone)
        ws = words.get(L['id'], [])
        spoken = []
        last = 0.0
        for w, s, e in ws:
            s = max(last, max(0.0, s))
            e = max(s + 0.06, min(dur, e))
            spoken.append((w, s, e))
            last = s
        # map caption words onto spoken word slots (same count -> 1:1; else spread by length)
        cap = CAPTION.get(L['id'], L['text']).split()
        if len(cap) == len(spoken):
            cw = [(c, s, e) for c, (_, s, e) in zip(cap, spoken)]
        else:
            s0 = spoken[0][1] if spoken else 0.0
            e1 = spoken[-1][2] if spoken else dur
            lens = np.array([max(2, len(re.sub(r'[^\w$]', '', c))) for c in cap], float)
            edges = s0 + np.r_[0, np.cumsum(lens)] / lens.sum() * (e1 - s0)
            cw = [(c, edges[k], edges[k + 1]) for k, c in enumerate(cap)]
        for c, s, e in cw:
            out_words.append(dict(w=c, t0=round(t + s, 3), t1=round(t + e, 3), line=L['id']))
        out_lines.append(dict(id=L['id'], t0=round(t, 3), t1=round(t + dur, 3), text=L['text'],
                              caption=CAPTION.get(L['id'], L['text']), voice=L.get('voice')))
        t += dur + GAP.get(L['id'], 0.14)
    total = round(t, 3)
    total = round(np.ceil(total * FPS) / FPS, 4)
    track = track[:int(total * SR)]
    sf.write(os.path.join(HERE, 'audio', 'narration.wav'), track, SR)
    # caption chunks: split each line into phrases at punctuation, then each phrase
    # into balanced pieces of at most 4 words (3 when the words are long)
    chunks = []
    by_line = {}
    for w in out_words:
        by_line.setdefault(w['line'], []).append(w)
    for lid, ws in by_line.items():
        phrases, cur = [], []
        for w in ws:
            cur.append(w)
            if re.search(r'[.,:;?!]$', w['w']):
                phrases.append(cur)
                cur = []
        if cur:
            phrases.append(cur)
        # glue a lone short word onto its neighbour phrase ("door," -> "next door,")
        merged = []
        for ph in phrases:
            if merged and len(ph) == 1 and len(merged[-1]) <= 3 and len(ph[0]['w']) <= 6:
                merged[-1] = merged[-1] + ph
            else:
                merged.append(ph)
        for ph in merged:
            for part in split_phrase(ph):
                chunks.append(dict(t0=part[0]['t0'], t1=part[-1]['t1'],
                                   words=[dict(w=x['w'], t0=x['t0'], t1=x['t1']) for x in part], line=lid))
    # hold each chunk until the next one starts (or +0.35 s), at least 0.5 s on screen
    for k, c in enumerate(chunks):
        nxt = chunks[k + 1]['t0'] if k + 1 < len(chunks) else total
        c['show0'] = round(max(0.0, c['t0'] - 0.04), 3)
        c['show1'] = round(min(nxt - 0.02, max(c['t1'] + 0.35, c['show0'] + 0.5)), 3)
    tl = dict(fps=FPS, dur=total, lines=out_lines, words=out_words, chunks=chunks)
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    json.dump(tl, open(os.path.join(HERE, 'out', 'timeline.json'), 'w'), indent=1)
    nw = sum(len(L['text'].replace('-', ' ').split()) for L in lines)
    print(f'duration {total:.2f}s  words {nw}  rate {nw / total:.2f} w/s  chunks {len(chunks)}')
    for L in out_lines:
        print(f"{L['id']} {L['t0']:6.2f}-{L['t1']:6.2f}  {L['caption']}")


if __name__ == '__main__':
    main()
