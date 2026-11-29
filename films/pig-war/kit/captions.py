"""Burned-in captions, drawn AFTER the reel finish so they stay crisp.

Cream slab letters with a sepia-black ink outline and a soft drop shadow; the word
being spoken lifts to ochre. Two to four words per chunk; each shot puts them in a
top or bottom band that clears faces and hands.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(HERE, 'fonts', 'AlfaSlabOne.ttf')
CREAM = (244, 231, 200)
OCHRE = (240, 186, 80)
INK = (23, 11, 8)
ZONES = {'top': 300, 'bottom': 1585, 'mid': 960}


class Captioner:
    def __init__(self, size=76, max_w=960):
        self.size = size
        self.max_w = max_w
        self.fonts = {}

    def font(self, size):
        if size not in self.fonts:
            self.fonts[size] = ImageFont.truetype(FONT, size)
        return self.fonts[size]

    def layout(self, words):
        size = self.size
        while True:
            f = self.font(size)
            space = f.getlength(' ')
            widths = [f.getlength(w) for w in words]
            total = sum(widths) + space * (len(words) - 1)
            if total <= self.max_w or size <= 52:
                return f, size, widths, space, total
            size -= 4

    def bbox(self, chunk, zone):
        words = [w['w'] for w in chunk['words']]
        f, size, widths, space, total = self.layout(words)
        cy = ZONES[zone]
        return (540 - total / 2 - 12, cy - size * 0.75, 540 + total / 2 + 12, cy + size * 0.6)

    def draw(self, img, chunk, t, zone):
        """img: PIL RGB (modified copy returned)."""
        words = [w['w'] for w in chunk['words']]
        f, size, widths, space, total = self.layout(words)
        age = t - chunk['show0']
        rise = max(0.0, 1 - age / 0.1) * 10       # quick pop up, 3 frames
        alpha = min(1.0, age / 0.07 + 0.25)
        cy = ZONES[zone] + rise
        layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
        shadow = Image.new('RGBA', img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        ds = ImageDraw.Draw(shadow)
        x = 540 - total / 2
        sw = max(5, int(size * 0.1))
        for w, wd, wobj in zip(words, widths, chunk['words']):
            speaking = wobj['t0'] - 0.02 <= t < max(wobj['t1'], wobj['t0'] + 0.12)
            col = OCHRE if speaking else CREAM
            y = cy - size * 0.62 - (3 if speaking else 0)
            ds.text((x + 3, y + 7), w, font=f, fill=INK + (150,), stroke_width=sw, stroke_fill=INK + (150,))
            d.text((x, y), w, font=f, fill=col + (255,), stroke_width=sw, stroke_fill=INK + (255,))
            x += wd + space
        bx = (0, max(0, int(cy - size * 1.6)), img.size[0], min(img.size[1], int(cy + size * 1.4)))
        shadow.paste(shadow.crop(bx).filter(ImageFilter.GaussianBlur(3)), bx[:2])
        base = img.convert('RGBA')
        if alpha < 1:
            layer.putalpha(Image.fromarray((np.asarray(layer.split()[3], np.float32) * alpha).astype(np.uint8)))
            shadow.putalpha(Image.fromarray((np.asarray(shadow.split()[3], np.float32) * alpha).astype(np.uint8)))
        base = Image.alpha_composite(base, shadow)
        base = Image.alpha_composite(base, layer)
        return base.convert('RGB')
