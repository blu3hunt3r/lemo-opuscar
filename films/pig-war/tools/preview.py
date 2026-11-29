"""Preview renders for builders (cast, extras, pig, props, sets).

  python tools/preview.py head <castmod> [expr,expr,...] [pen]      -> stills/head_<mod>.png
  python tools/preview.py fig <castmod>                             -> stills/fig_<mod>.png (4 poses, large)
  python tools/preview.py extras <module> [name,name]               -> stills/extras_<module>.png
  python tools/preview.py props                                     -> stills/props.png
  python tools/preview.py set <setmod> <light> [zoom] [cx,cy]       -> stills/set_<mod>_<light>.png (1080x1920)
Run from the film folder with the library venv python.
"""
import importlib
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image
from kit.draw import Draw
from kit import face as F
from kit.raster import rasterize, new_frame, T, S, draw_image, level_for, Part
from kit.rig import CharDef, Pose, draw_character, pen_for
from kit.palette import P

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'stills')
os.makedirs(OUT, exist_ok=True)


def sheet(ims, cols, bg=(255, 255, 255, 255)):
    w = max(i.size[0] for i in ims)
    h = max(i.size[1] for i in ims)
    rows = (len(ims) + cols - 1) // cols
    sh = Image.new('RGBA', (w * cols, h * rows), bg)
    for i, im in enumerate(ims):
        sh.paste(im, ((i % cols) * w, (i // cols) * h))
    return sh


def cmd_head(mod, exprs=None, pen=1.0):
    M = importlib.import_module('cast.' + mod)
    exprs = exprs or ['neutral', 'blink', 'anger', 'smug', 'joy', 'shock', 'fear', 'grief']
    ims = []
    for ex in exprs:
        d = Draw(mod + '/head', pen=pen)
        x0, y0, x1, y1 = M.HEAD_BOX
        d.fill_d(f'M{x0} {y0}H{x1}V{y1}H{x0}Z', P.cream)
        if ex.startswith('talk'):
            e = F.expr('neutral', mouth='open', open=float(ex[4:] or 0.6))
        else:
            e = F.expr(ex)
        M.head(d, e)
        ims.append(rasterize(d.svg(*M.HEAD_BOX), 1.0 / pen).convert('RGBA'))
    sheet(ims, 4).save(os.path.join(OUT, f'head_{mod}.png'))


def cmd_fig(mod):
    M = importlib.import_module('cast.' + mod)
    cd = CharDef(mod, M)
    W, H = 1080, 1920
    poses = [Pose(),
             Pose(n_sh=1.2, n_el=1.0, n_hand='point', expr='anger', head=0.12, head_dx=12),
             Pose(n_sh=-0.3, n_el=0.4, n_hand='fist', f_sh=0.5, f_el=1.2, f_hand='open', expr='shock', head=-0.15,
                  lean=-0.05),
             Pose(n_sh=0.5, n_el=1.6, n_hand='offer', expr='smug', head=-0.1, lean=0.03)]
    frames = []
    scale = 1.0
    for ps in poses:
        fr = new_frame(W, H)
        fr.paste(Image.new('RGBa', (W, H), (197, 209, 241, 255)))
        draw_character(fr, cd, ps, T(W / 2, H - 60) @ S(scale), pen_for(scale))
        frames.append(fr.convert('RGBA').resize((W // 2, H // 2), Image.LANCZOS))
    sheet(frames, 4).save(os.path.join(OUT, f'fig_{mod}.png'))


def cmd_extras(mod, names=None):
    M = importlib.import_module('cast.' + mod)
    names = names or list(M.EXTRAS.keys())
    ims = []
    for n in names:
        ex = M.EXTRAS[n]
        d = Draw(f'{mod}/{n}', pen=1.0, lod=1)
        x0, y0, x1, y1 = ex['box']
        d.fill_d(f'M{x0} {y0}H{x1}V{y1}H{x0}Z', P.sky)
        ex['draw'](d)
        im = rasterize(d.svg(*ex['box']), 0.7).convert('RGBA')
        ims.append(im)
    sheet(ims, min(5, len(ims))).save(os.path.join(OUT, f'extras_{mod}.png'))


def cmd_props():
    M = importlib.import_module('props.props')
    ims = []
    for n, pr in M.PROPS.items():
        d = Draw(f'props/{n}', pen=1.0)
        x0, y0, x1, y1 = pr['box']
        d.fill_d(f'M{x0} {y0}H{x1}V{y1}H{x0}Z', P.cream)
        pr['draw'](d)
        im = rasterize(d.svg(*pr['box']), 1.0).convert('RGBA')
        im.thumbnail((420, 420))
        ims.append(im)
    sheet(ims, 5).save(os.path.join(OUT, 'props.png'))


def render_set(mod, light, zoom=1.0, center=None, W=1080, H=1920, chars=()):
    M = importlib.import_module('sets.' + mod)
    ref = np.array(M.REF, float)
    c = ref if center is None else np.array(center, float)
    fr = new_frame(W, H, (0, 0, 0, 255))
    for L in M.LAYERS:
        k = L['depth']
        ck = ref + (c - ref) * k
        zk = zoom ** k
        Mk = T(W / 2, H / 2) @ S(zk) @ T(-ck[0], -ck[1])
        # visible rect in layer coords
        hw, hh = W / 2 / zk, H / 2 / zk
        bx0, by0, bx1, by1 = L['box']
        vx0, vy0 = max(bx0, ck[0] - hw - 40), max(by0, ck[1] - hh - 40)
        vx1, vy1 = min(bx1, ck[0] + hw + 40), min(by1, ck[1] + hh + 40)
        if vx1 - vx0 < 4 or vy1 - vy0 < 4:
            continue
        pen = pen_for(zk)

        def build(pen, L=L):
            d = Draw(f'set/{mod}/{L["name"]}', pen=pen)
            L['draw'](d, light)
            return d
        part = Part(f'{mod}/{L["name"]}', build, (vx0, vy0, vx1, vy1))
        img, z = part.image(zk, pen)
        draw_image(fr, img, Mk @ T(vx0, vy0) @ S(1.0 / z))
    return fr


def cmd_set(mod, light, zoom=1.0, center=None):
    t = time.time()
    fr = render_set(mod, light, zoom, center)
    print('set render', round(time.time() - t, 2), 's')
    fr.convert('RGB').save(os.path.join(OUT, f'set_{mod}_{light}.png'))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'head':
        cmd_head(a[1], a[2].split(',') if len(a) > 2 and a[2] else None, float(a[3]) if len(a) > 3 else 1.0)
    elif a[0] == 'fig':
        cmd_fig(a[1])
    elif a[0] == 'extras':
        cmd_extras(a[1], a[2].split(',') if len(a) > 2 else None)
    elif a[0] == 'props':
        cmd_props()
    elif a[0] == 'set':
        cmd_set(a[1], a[2], float(a[3]) if len(a) > 3 else 1.0,
                [float(v) for v in a[4].split(',')] if len(a) > 4 else None)
