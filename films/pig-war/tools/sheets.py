"""Review sheets: cast + palette, sets, and the shot list with one still per shot.

  python tools/sheets.py cast    -> sheets/cast_sheet.jpg
  python tools/sheets.py sets    -> sheets/set_sheet.jpg
  python tools/sheets.py shots   -> sheets/shot_list.jpg (middle frame of each rendered shot)
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from kit.draw import Draw
from kit import face as F
from kit.raster import rasterize, T, S
from kit.rig import CharDef, Pose, draw_character, pen_for
from kit.palette import P, LOCKED
import importlib

OUT = os.path.join(HERE, 'sheets')
os.makedirs(OUT, exist_ok=True)
FONT = os.path.join(HERE, 'fonts', 'AlfaSlabOne.ttf')
BG = (244, 231, 200)
INK = (23, 11, 8)


def font(n):
    return ImageFont.truetype(FONT, n)


def head_img(mod, ex, pen=1.0, h=260):
    M = importlib.import_module('cast.' + mod)
    d = Draw(mod + '/head', pen=pen)
    e = F.expr(ex)
    M.head(d, e)
    im = rasterize(d.svg(*M.HEAD_BOX), 1.0).convert('RGBA')
    im.thumbnail((h, h))
    return im


def fig_img(mod, h=520, pose=None):
    M = importlib.import_module('cast.' + mod)
    cd = CharDef(mod, M)
    W, H = 700, 1500
    import numpy as np
    fr = np.zeros((H, W, 4), np.uint8)
    draw_character(fr, cd, pose or Pose(), T(W / 2, H - 40) @ S(1.0), pen_for(1.0))
    im = Image.fromarray(fr, 'RGBa').convert('RGBA')
    bb = im.getbbox()
    im = im.crop(bb)
    im.thumbnail((h, h))
    return im


def cast():
    leads = [('cutlar', 'LYMAN CUTLAR', 'American settler. Tall, narrow; the nose enters first; frayed straw hat.'),
             ('griffin', 'CHARLES GRIFFIN', 'HBC farm manager. Short barrel, all jaw; bowler; one gold tooth.'),
             ('pickett', 'CAPT. GEORGE PICKETT', 'US Army. Chin up; perfumed ringlets; waxed moustache.'),
             ('baynes', 'R. ADM. ROBERT BAYNES', 'Royal Navy. Bicorne, huge white whiskers, spectacles, jowls.')]
    exprs = ['neutral', 'blink', 'anger', 'smug', 'joy', 'shock', 'fear', 'grief']
    W = 2400
    rows = []
    for mod, name, note in leads:
        row = Image.new('RGB', (W, 600), BG)
        d = ImageDraw.Draw(row)
        fig = fig_img(mod, 540)
        row.paste(fig, (30, 600 - fig.size[1] - 10), fig)
        d.text((520, 20), name, font=font(46), fill=INK)
        d.text((520, 78), note, font=font(24), fill=(77, 20, 10))
        x = 520
        for k, ex in enumerate(exprs):
            h = head_img(mod, ex, h=235)
            xx = 520 + (k % 8) * 232
            row.paste(h, (xx, 130), h)
            d.text((xx + 60, 370), ex, font=font(22), fill=INK)
        rows.append(row)
    # pig + extras strip
    row = Image.new('RGB', (W, 560), BG)
    d = ImageDraw.Draw(row)
    d.text((30, 14), 'THE BOAR  ·  EXTRAS', font=font(46), fill=INK)
    x = 30
    for mod, names, h in (('pig', ['stand', 'smug', 'shock', 'root', 'ghost'], 300),
                          ('extras', ['us_soldier_a', 'marine_a', 'officer_b', 'kaiser_b', 'fiddler_a', 'sack_red_b'], 420),
                          ('animals', ['sheep_a', 'crow_a'], 220)):
        M = importlib.import_module('cast.' + mod)
        for n in names:
            ex = M.EXTRAS[n]
            dd = Draw(f'{mod}/{n}', pen=1.0, lod=1)
            ex['draw'](dd)
            im = rasterize(dd.svg(*ex['box']), 0.7).convert('RGBA')
            bb = im.getbbox()
            if bb:
                im = im.crop(bb)
            im.thumbnail((h, h))
            row.paste(im, (x, 540 - im.size[1]), im)
            x += im.size[0] + 18
    rows.append(row)
    # palette
    row = Image.new('RGB', (W, 300), BG)
    d = ImageDraw.Draw(row)
    d.text((30, 14), 'LOCKED PALETTE', font=font(46), fill=INK)
    sw = [('Cobalt', P.cobalt, [P.cobalt_d, P.peri, P.sky, P.violet]), ('Salmon skin', P.skin, [P.skin_d, P.skin_l]),
          ('Cream', P.cream, [P.cream_d]), ('Lilac', P.lilac, [P.lilac_d]), ('Vermilion', P.red, [P.red_d]),
          ('Ochre', P.ochre, [P.ochre_d, P.ochre_l]), ('Ink', P.ink, [P.fine])]
    x = 30
    for name, c, shades in sw:
        d.rectangle([x, 90, x + 170, 210], fill=c, outline=INK, width=3)
        for k, s2 in enumerate(shades):
            d.rectangle([x + k * 42, 214, x + k * 42 + 38, 250], fill=s2, outline=INK, width=2)
        d.text((x, 258), f'{name} {c}', font=font(20), fill=INK)
        x += 330
    rows.append(row)
    H = sum(r.size[1] for r in rows)
    sheet = Image.new('RGB', (W, H), BG)
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.size[1]
    sheet.save(os.path.join(OUT, 'cast_sheet.jpg'), quality=88)
    print('sheets/cast_sheet.jpg')


def sets():
    from tools.preview import render_set
    items = [('farm', 'day', 1.0, None), ('farm', 'dusk', 1.0, None), ('map', 'day', 1.0, None),
             ('beach', 'day', 0.9, (0, -200)), ('sea', 'night', 1.0, None), ('sea', 'dusk', 1.0, None),
             ('gunport', 'night', 1.0, None), ('deck', 'night', 1.0, None), ('cabin', 'night', 1.0, None),
             ('english_camp', 'day', 1.0, None), ('english_camp', 'winter', 1.0, None), ('study', 'day', 1.0, None)]
    ims = []
    for mod, light, z, c in items:
        fr = render_set(mod, light, z, c)
        im = Image.fromarray(np.asarray(fr)[..., :3]) if isinstance(fr, np.ndarray) else fr.convert('RGB')
        im = im.resize((360, 640), Image.LANCZOS)
        lab = Image.new('RGB', (360, 700), BG)
        lab.paste(im, (0, 0))
        ImageDraw.Draw(lab).text((10, 650), f'{mod} · {light}', font=font(28), fill=INK)
        ims.append(lab)
    cols = 6
    sheet = Image.new('RGB', (cols * 360, 2 * 700), BG)
    for k, im in enumerate(ims):
        sheet.paste(im, ((k % cols) * 360, (k // cols) * 700))
    sheet.save(os.path.join(OUT, 'set_sheet.jpg'), quality=88)
    print('sheets/set_sheet.jpg')


FRAMING = {
    'S01': 'CU · cannon muzzle runs out', 'S02': 'MCU · the boar, caught', 'S03': 'INSERT · map, both claims',
    'S04': 'WIDE · nose enters first', 'S05': 'MS · the potato', 'S06': 'WIDE low · digging + reaction',
    'S07': 'MS · Griffin at the fence', 'S08': 'CU · anger', 'S09': 'WIDE · the shot', 'S10': 'INSERT · the coin',
    'S11': '2-SHOT · $100', 'S12': 'MCU · refuses', 'S13': 'INSERT · the warrant', 'S14': 'WIDE · landing',
    'S15': 'LOW MS · Pickett', 'S16': 'WIDE · warships', 'S17': 'WIDE · 461 + 14 cannons', 'S18': 'WIDE · five ships',
    'S18b': 'MS · marines', 'S19': 'INSERT · linstock (silence)', 'S20': 'INSERT · the order', 'S21': 'MS · Baynes reads',
    'S22': 'CU · refuses', 'S23': 'MCU · Baynes speaks', 'S24': 'MS · tears it; officer reacts',
    'S25': 'INSERT · dunked', 'S26': 'WIDE · 12 years', 'S27': 'MS · the toast', 'S28': 'WIDE · sack race, jig',
    'S29': 'MS · the Kaiser', 'S30': 'INSERT · the award', 'S31': 'WIDE · sailing home', 'S32': 'MS to WIDE · the ghost'}


def shots():
    import shots as SH
    import engine as E
    ims = []
    for s in SH.all_shots():
        mp4 = os.path.join(HERE, 'out', 'shots', s.id + '.mp4')
        tmp = os.path.join(OUT, f'_{s.id}.jpg')
        mid = (s.end - s.start) * (0.9 if s.id in ('S18',) else 0.55)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{mid:.2f}', '-i', mp4, '-frames:v', '1', '-q:v', '3',
                        tmp], check=True)
        im = Image.open(tmp).resize((270, 480), Image.LANCZOS)
        os.remove(tmp)
        cap = Image.new('RGB', (270, 600), BG)
        cap.paste(im, (0, 0))
        dr = ImageDraw.Draw(cap)
        dr.text((8, 486), f'{s.id}  {s.end - s.start:.1f}s  {s.set}', font=font(19), fill=INK)
        dr.text((8, 512), FRAMING.get(s.id, ''), font=font(15), fill=(77, 20, 10))
        words = [w['w'] for w in E.TL['words'] if s.start <= w['t0'] < s.end]
        txt = ' '.join(words)
        line, y = '', 536
        for w in txt.split():
            if len(line + ' ' + w) > 30:
                dr.text((8, y), line.strip(), font=font(14), fill=INK)
                y += 18
                line = ''
            line += ' ' + w
        if line:
            dr.text((8, y), line.strip(), font=font(14), fill=INK)
        ims.append(cap)
    cols = 8
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * 270, rows * 600), BG)
    for k, im in enumerate(ims):
        sheet.paste(im, ((k % cols) * 270, (k // cols) * 600))
    sheet.save(os.path.join(OUT, 'shot_list.jpg'), quality=86)
    print('sheets/shot_list.jpg')


if __name__ == '__main__':
    {'cast': cast, 'sets': sets, 'shots': shots}[sys.argv[1]]()
