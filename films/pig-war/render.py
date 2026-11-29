"""Render CLI.

  python render.py stills [S01,S02,...|all] [--at 0.5]   one still per shot -> stills/shots/<id>.jpg
  python render.py shots  [S01,S02,...|all] [--jobs 4]   one mp4 per shot   -> out/shots/<id>.mp4
  python render.py concat                                 out/shots/*.mp4 -> out/video.mp4 (concat demuxer)
  python render.py strip <id> <lt0> <lt1> [step]          0.2 s strip of a key action -> stills/strip_<id>.jpg
"""
import os
import subprocess
import sys
import time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def _ids(arg):
    import shots as SH
    if arg in (None, 'all'):
        return [s.id for s in SH.all_shots()]
    return arg.split(',')


def _still(args):
    sid, frac = args
    import shots as SH
    import engine as E
    s = SH.get(sid)
    lt = (s.end - s.start) * frac
    os.makedirs(os.path.join(HERE, 'stills', 'shots'), exist_ok=True)
    path = os.path.join(HERE, 'stills', 'shots', f'{sid}.jpg')
    t0 = time.time()
    try:
        E.render_still(s, lt, path)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return f'{sid}: FAILED {e}'
    return f'{sid}: {time.time() - t0:.1f}s'


def _shot(sid):
    import shots as SH
    import engine as E
    s = SH.get(sid)
    out = os.path.join(HERE, 'out', 'shots', f'{sid}.mp4')
    try:
        z = E.render_shot(s, out)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return f'{sid}: FAILED {e}'
    return f'{sid}: ok ({z})'


def main():
    a = sys.argv[1:]
    cmd = a[0]
    jobs = 4
    if '--jobs' in a:
        jobs = int(a[a.index('--jobs') + 1])
    frac = 0.55
    if '--at' in a:
        frac = float(a[a.index('--at') + 1])
    if cmd == 'stills':
        ids = _ids(a[1] if len(a) > 1 and not a[1].startswith('--') else 'all')
        with Pool(min(jobs, len(ids))) as p:
            for r in p.imap_unordered(_still, [(i, frac) for i in ids]):
                print(r, flush=True)
    elif cmd == 'shots':
        ids = _ids(a[1] if len(a) > 1 and not a[1].startswith('--') else 'all')
        with Pool(min(jobs, len(ids)), maxtasksperchild=1) as p:
            for r in p.imap_unordered(_shot, ids):
                print(r, flush=True)
    elif cmd == 'concat':
        import shots as SH
        lst = os.path.join(HERE, 'out', 'shots', 'list.txt')
        with open(lst, 'w') as f:
            for s in SH.all_shots():
                f.write(f"file '{os.path.join(HERE, 'out', 'shots', s.id + '.mp4')}'\n")
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy',
                        os.path.join(HERE, 'out', 'video.mp4')], check=True)
        print('out/video.mp4')
    elif cmd == 'strip':
        import shots as SH
        import engine as E
        from PIL import Image
        sid, l0, l1 = a[1], float(a[2]), float(a[3])
        step = float(a[4]) if len(a) > 4 else 0.2
        s = SH.get(sid)
        ims = []
        lt = l0
        while lt <= l1 + 1e-6:
            p = os.path.join(HERE, 'stills', f'_strip_{sid}_{lt:.2f}.jpg')
            E.render_still(s, lt, p, captions=False)
            im = Image.open(p)
            im.thumbnail((360, 640))
            ims.append(im)
            os.remove(p)
            lt += step
        W = sum(i.size[0] for i in ims)
        sheet = Image.new('RGB', (W, ims[0].size[1]))
        x = 0
        for im in ims:
            sheet.paste(im, (x, 0))
            x += im.size[0]
        sheet.save(os.path.join(HERE, 'stills', f'strip_{sid}.jpg'), quality=88)
        print('stills/strip_' + sid + '.jpg')


if __name__ == '__main__':
    main()
