"""Shared helpers for the exterior sets: light schemes, sky, moon, firs, water,
grass, flags, lanterns, rigging. Everything goes through the kit's ink and fills.

Sizes passed to these helpers are WORLD units (layer units at zoom 1) except ink
widths, which are screen px (the kit's pen handles them). Texture densities are
world-constant (we divide by d.pen before handing sizes to kit.tex) so a close
camera shows bigger marks, not millions of tiny ones.
"""
from types import SimpleNamespace
import numpy as np
from kit import ink as K
from kit import tex
from kit.palette import P
from kit.ink import INK, FINE


def colors(light):
    """Semantic colour scheme per light. Two flat tones per surface: lit / shadow."""
    if light in ('day', 'winter'):
        c = SimpleNamespace(
            sky=P.sky, sky_hi=P.cream, cloud=P.cream, cloud_sh=P.violet_l,
            mtn=P.lilac, mtn_sh=P.violet_l, snow=P.cream, snow_sh=P.lilac_d,
            water=P.cobalt, water_hi=P.peri, water_tick=P.cream, glint=P.cream,
            far_tree=P.peri, far_tree_sh=P.violet, tree=P.cobalt, tree_sh=P.cobalt_d,
            grass=P.ochre_l, grass_sh=P.violet_l, grass_deep=P.violet, grass_tick=P.ochre_d,
            soil=P.ochre_d, soil_sh=P.violet, clod=P.ochre, clod_sh=P.violet,
            plant=P.peri, plant_sh=P.cobalt, flower=P.lilac, flower2=P.cream,
            wood=P.ochre, wood_sh=P.violet, wood_l=P.ochre_l, wood_dark=P.ochre_d,
            log=P.ochre, log_sh=P.violet, chink=P.cream, endgrain=P.ochre_l,
            roof=P.ochre_d, roof_sh=P.violet, stone=P.cream, stone_sh=P.violet_l,
            plaster=P.cream, plaster_sh=P.violet_l, red_roof=P.red, red_roof_sh=P.red_d,
            canvas=P.cream, canvas_sh=P.violet_l, steel=P.lilac, steel_sh=P.violet,
            gravel=P.cream_d, gravel_sh=P.violet_l, sand=P.ochre_l, sand_sh=P.violet_l,
            hull=P.ink, hull_sh=P.cobalt_dd, hull_band=P.ochre_l, sail=P.cream, sail_sh=P.violet_l,
            mast=P.ochre_d, rope=INK, lamp=P.salmon_light, rim=P.cream,
            ink_far=P.violet, night=False)
        if light == 'winter':
            c.sky = P.lilac
            c.grass, c.grass_sh, c.grass_deep, c.grass_tick = P.cream, P.lilac_d, P.violet_l, P.lilac_d
            c.soil, c.clod = P.cream_d, P.cream
            c.tree, c.tree_sh = P.violet, P.cobalt_d
            c.far_tree, c.far_tree_sh = P.violet_l, P.violet
            c.water = P.cobalt_d
        return c
    if light == 'dusk':
        return SimpleNamespace(
            sky=P.violet, sky_hi=P.pink_light, cloud=P.pink_light, cloud_sh=P.violet,
            mtn=P.violet, mtn_sh=P.cobalt, snow=P.pink_light, snow_sh=P.violet_l,
            water=P.cobalt_d, water_hi=P.violet, water_tick=P.pink_light, glint=P.pink_light,
            far_tree=P.violet, far_tree_sh=P.cobalt, tree=P.cobalt_d, tree_sh=P.cobalt_dd,
            grass=P.salmon_light, grass_sh=P.cobalt, grass_deep=P.cobalt_d, grass_tick=P.red_d,
            soil=P.cobalt, soil_sh=P.cobalt_d, clod=P.salmon_light, clod_sh=P.cobalt_d,
            plant=P.cobalt_d, plant_sh=P.cobalt_dd, flower=P.pink_light, flower2=P.lilac,
            wood=P.salmon_light, wood_sh=P.cobalt, wood_l=P.pink_light, wood_dark=P.cobalt_d,
            log=P.salmon_light, log_sh=P.cobalt_d, chink=P.pink_light, endgrain=P.pink_light,
            roof=P.cobalt, roof_sh=P.cobalt_dd, stone=P.pink_light, stone_sh=P.cobalt,
            plaster=P.pink_light, plaster_sh=P.violet, red_roof=P.red, red_roof_sh=P.red_d,
            canvas=P.pink_light, canvas_sh=P.violet, steel=P.pink_light, steel_sh=P.cobalt,
            gravel=P.violet_l, gravel_sh=P.cobalt, sand=P.salmon_light, sand_sh=P.cobalt,
            hull=P.cobalt_dd, hull_sh=P.ink, hull_band=P.salmon_light, sail=P.pink_light, sail_sh=P.violet,
            mast=P.cobalt_d, rope=INK, lamp=P.ochre_l, rim=P.pink_light,
            ink_far=P.cobalt_d, night=False)
    # night
    return SimpleNamespace(
        sky=P.cobalt_d, sky_hi=P.cobalt, cloud=P.cobalt, cloud_sh=P.cobalt_dd,
        mtn=P.cobalt, mtn_sh=P.cobalt_dd, snow=P.lilac_d, snow_sh=P.cobalt,
        water=P.cobalt_dd, water_hi=P.cobalt_d, water_tick=P.lilac, glint=P.pink_light,
        far_tree=P.cobalt_d, far_tree_sh=P.cobalt_dd, tree=P.cobalt_d, tree_sh=P.cobalt_dd,
        grass=P.cobalt, grass_sh=P.cobalt_dd, grass_deep=P.cobalt_dd, grass_tick=P.cobalt_dd,
        soil=P.cobalt_d, soil_sh=P.cobalt_dd, clod=P.cobalt, clod_sh=P.cobalt_dd,
        plant=P.cobalt_d, plant_sh=P.cobalt_dd, flower=P.lilac, flower2=P.lilac,
        wood=P.salmon_light, wood_sh=P.cobalt_d, wood_l=P.pink_light, wood_dark=P.cobalt_dd,
        log=P.cobalt, log_sh=P.cobalt_dd, chink=P.lilac_d, endgrain=P.pink_light,
        roof=P.cobalt_d, roof_sh=P.cobalt_dd, stone=P.lilac_d, stone_sh=P.cobalt_d,
        plaster=P.lilac_d, plaster_sh=P.cobalt_d, red_roof=P.red_d, red_roof_sh=P.cobalt_dd,
        canvas=P.lilac_d, canvas_sh=P.cobalt_d, steel=P.pink_light, steel_sh=P.cobalt_d,
        gravel=P.cobalt, gravel_sh=P.cobalt_dd, sand=P.cobalt, sand_sh=P.cobalt_dd,
        hull=P.cobalt_dd, hull_sh=P.ink, hull_band=P.lilac_d, sail=P.lilac, sail_sh=P.violet,
        mast=P.cobalt_d, rope=INK, lamp=P.salmon_light, rim=P.pink_light,
        ink_far=P.cobalt_dd, night=True)


def wu(d):
    """World-units-per-texture factor: multiply world sizes by this before passing
    them to kit.tex (which multiplies by pen)."""
    return 1.0 / d.pen


def rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def box_fill(d, x0, y0, x1, y1, color, alpha=1.0):
    d.fill_exact(rect(x0, y0, x1, y1), color, alpha)


# ---------------------------------------------------------------- sky
def sky_bands(d, key, box, bands):
    """Flat horizontal bands with hand-cut jittered edges: bands = [(y_top, color), ...]
    from top to bottom; each fills down to the next band (no gradients)."""
    x0, y0, x1, y1 = box
    box_fill(d, x0, y0, x1, y1, bands[0][1])
    r = d.r(key, 'bands')
    for i, (yb, col) in enumerate(bands[1:]):
        xs = np.linspace(x0 - 20, x1 + 20, 24)
        ys = yb + r.uniform(-6, 6, len(xs)) + np.sin(xs / 260.0 + i) * 9
        top = np.c_[xs, ys]
        poly = np.vstack([top, [(x1 + 20, y1 + 20), (x0 - 20, y1 + 20)]])
        d.fill(poly, col, (key, 'band', i), jitter=1.2, step=10 * wu(d), smooth=False)


def cloud(d, key, x, y, w, h, c, ink=False, flat_bottom=True):
    """Puffy top, flat bottom; underside in shadow with a hard edge."""
    r = d.r(key, 'cloud')
    n = max(4, int(w / max(h * 0.6, 1)))
    pts = []
    xs = np.linspace(x - w / 2, x + w / 2, n + 1)
    for i in range(n):
        cx = (xs[i] + xs[i + 1]) / 2
        bump = h * r.uniform(0.55, 1.0) * (1 - abs(cx - x) / (w * 0.75))
        for a in np.linspace(np.pi, 2 * np.pi, 5)[:-1]:
            pts.append((cx + np.cos(a) * (xs[1] - xs[0]) * 0.62, y + np.sin(a) * max(bump, h * 0.25)))
    pts.append((x + w / 2, y))
    pts.append((x + w / 2 - w * 0.05, y + h * 0.12))
    pts.append((x - w / 2 + w * 0.05, y + h * 0.12))
    pts.append((x - w / 2, y))
    poly = np.array(pts)
    d.fill(poly, c.cloud, (key, 'f'), jitter=0.8)
    d.begin_clip(poly, (key, 'c'), jitter=0)
    d.fill(np.array([(x - w, y - h * 0.18), (x + w, y - h * 0.38), (x + w, y + h), (x - w, y + h)]), c.cloud_sh,
           (key, 'sh'), smooth=False)
    d.end()
    if ink:
        d.ink(poly[:-4], (key, 'ink'), w=2.0, color=c.ink_far, alpha=0.6, taper=(0.4, 0.4))


def moon(d, key, x, y, rad, halo=True, col=P.lilac, halo_col=P.lilac):
    if halo:
        for i, (k, a) in enumerate(((3.2, 0.06), (2.4, 0.09), (1.75, 0.13), (1.35, 0.18))):
            d.fill(K.ellipse_pts(x, y, rad * k, rad * k, 0, 48), halo_col, (key, 'halo', i), alpha=a, jitter=0.6)
    d.fill(K.ellipse_pts(x, y, rad, rad, 0, 40), col, (key, 'disc'), jitter=0.3)
    # a few soft maria in lilac_d, small
    r = d.r(key, 'maria')
    for i in range(4):
        a = r.uniform(0, 2 * np.pi)
        rr = rad * r.uniform(0.15, 0.55)
        d.fill(K.ellipse_pts(x + np.cos(a) * rr, y + np.sin(a) * rr, rad * r.uniform(0.12, 0.24),
                             rad * r.uniform(0.1, 0.2), r.uniform(0, 3), 12), P.lilac_d, (key, 'm', i), alpha=0.7)
    d.ink(np.vstack([K.arc_pts(x, y, rad, rad, 2.2, 5.2, 24)]), (key, 'ink'), w=2.2, color=P.cobalt_d, alpha=0.8,
          taper=(0.4, 0.4))


def sun(d, key, x, y, rad, c, horizon_y=None):
    for i, (k, a) in enumerate(((2.8, 0.07), (2.0, 0.11), (1.45, 0.16))):
        d.fill(K.ellipse_pts(x, y, rad * k, rad * k, 0, 40), P.pink_light, (key, 'halo', i), alpha=a, jitter=0.6)
    disc = K.ellipse_pts(x, y, rad, rad, 0, 36)
    if horizon_y is not None:
        disc[:, 1] = np.minimum(disc[:, 1], horizon_y)
    d.fill(disc, P.cream, (key, 'disc'), jitter=0.3)


def stars(d, key, box, n):
    x0, y0, x1, y1 = box
    r = d.r(key, 'stars')
    for i in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        if r.uniform() < 0.18:
            d.glint(x, y, r.uniform(5, 9), (key, i), color=P.lilac, alpha=0.9)
        else:
            d.dot(x, y, r.uniform(1.2, 2.4), P.lilac, (key, i), alpha=r.uniform(0.5, 0.95), n=6)


# ---------------------------------------------------------------- land
def mountain(d, key, cx, base_y, peak_y, half_w, c, snow_frac=0.42, ink=True, light_from=-1):
    """Snowy cone: lit side + shadow side split by a hard diagonal from the peak."""
    r = d.r(key, 'mtn')
    n = 14
    xs = np.linspace(cx - half_w, cx + half_w, n)
    prof = []
    for i, x in enumerate(xs):
        u = abs(x - cx) / half_w
        yy = base_y - (base_y - peak_y) * (1 - u) ** 1.35 + r.uniform(-1, 1) * (base_y - peak_y) * 0.03
        prof.append((x, yy))
    prof[n // 2] = (cx + half_w * 0.02, peak_y)
    poly = np.vstack([prof, [(cx + half_w, base_y + 40), (cx - half_w, base_y + 40)]])
    d.fill(poly, c.mtn, (key, 'f'), jitter=0.8, smooth=False, step=6 * wu(d))
    d.begin_clip(poly, (key, 'clip'), jitter=0)
    # shadow side
    sx = 1 if light_from < 0 else -1
    d.fill(np.array([(cx + half_w * 0.02, peak_y - 10), (cx + sx * half_w * 1.3, peak_y - 10),
                     (cx + sx * half_w * 1.3, base_y + 60), (cx + sx * half_w * 0.18, base_y + 60)]), c.mtn_sh,
           (key, 'sh'), smooth=False)
    # snow cap with a jagged lower edge
    sy = peak_y + (base_y - peak_y) * snow_frac
    jag = []
    xs2 = np.linspace(cx - half_w * 0.9, cx + half_w * 0.9, 22)
    for i, x in enumerate(xs2):
        jag.append((x, sy + (25 if i % 2 else -10) * r.uniform(0.6, 1.4) + abs(x - cx) / half_w * 40))
    snow = np.vstack([[(cx - half_w * 1.2, peak_y - 60), (cx + half_w * 1.2, peak_y - 60)], jag[::-1]])
    d.fill(snow, c.snow, (key, 'snow'), jitter=0.6, smooth=False)
    d.begin_clip(snow, (key, 'snowclip'), jitter=0, smooth=False)
    d.fill(np.array([(cx + half_w * 0.02, peak_y - 10), (cx + sx * half_w * 1.3, peak_y - 10),
                     (cx + sx * half_w * 1.3, base_y + 60), (cx + sx * half_w * 0.18, base_y + 60)]), c.snow_sh,
           (key, 'snowsh'), smooth=False)
    d.end()
    # a few ridge marks
    for i in range(5):
        x = cx + r.uniform(-0.6, 0.6) * half_w
        y = sy + r.uniform(0, 1) * (base_y - sy) * 0.6
        d.fine([(x, y), (x + r.uniform(-30, 30), y + r.uniform(40, 90))], (key, 'ridge', i), w=1.2,
               color=c.ink_far, alpha=0.5)
    d.end()
    if ink:
        d.ink(np.array(prof), (key, 'ink'), w=2.2, color=c.ink_far, alpha=0.8, taper=(0.3, 0.3))


def fir(d, key, x, base_y, h, c, tone='near', ink=True, lean=0.0, light_from=-1):
    """Cobalt fir: drooping tiers with barbed branch tips, lit half + shadow half."""
    r = d.r(key, 'fir')
    fill, shade = (c.tree, c.tree_sh) if tone == 'near' else (c.far_tree, c.far_tree_sh)
    tiers = max(4, int(h / 70))
    w0 = h * 0.36
    left, right = [], []
    for i in range(tiers + 1):
        u = i / tiers                       # 0 top .. 1 bottom
        y = base_y - h + h * 0.97 * u
        wid = w0 * (0.08 + 0.92 * u) * r.uniform(0.85, 1.12)
        xc = x + lean * (1 - u) * h * 0.1
        # tier tip (drooping) and inner notch
        left.append((xc - wid, y + h * 0.045))
        left.append((xc - wid * 0.42, y - h * 0.01))
        right.append((xc + wid, y + h * 0.045))
        right.append((xc + wid * 0.42, y - h * 0.01))
    top = (x + lean * h * 0.1, base_y - h - h * 0.04)
    poly = np.vstack([[top], right, [(x + w0 * 0.15, base_y), (x - w0 * 0.15, base_y)], left[::-1]])
    d.fill(poly, fill, (key, 'f'), jitter=0.9, smooth=False, step=4 * wu(d))
    d.begin_clip(poly, (key, 'clip'), jitter=0, smooth=False)
    sx = 1 if light_from < 0 else -1
    d.fill(np.array([(top[0] - 4 * sx, top[1] - 20), (x + sx * w0 * 2, top[1] - 20), (x + sx * w0 * 2, base_y + 20),
                     (x + sx * w0 * 0.05, base_y + 20)]), shade, (key, 'sh'), smooth=False)
    d.end()
    if tone == 'near' and d.lod >= 1 and h > 160:
        # needle dashes on the lit side, few
        sub = np.array([(top[0], top[1] + h * 0.15), (x - w0 * 0.7, base_y - h * 0.1), (x, base_y - h * 0.1)])
        tex.dash_rows(d, (key, 'needles'), sub, spacing=max(9.0, h / 16) * wu(d), dash=max(6.0, h / 26) * wu(d),
                      ang=0.6, w=1.1, color=shade, alpha=0.75, clip=False, lod_skip=False)
    if ink:
        d.ink(poly, (key, 'ink'), w=2.2 if tone == 'near' else 1.6, color=INK if tone == 'near' else c.ink_far,
              alpha=0.85 if tone == 'near' else 0.6, taper=(0.1, 0.1), smooth=False)
    # trunk peeking
    tr = np.array([(x - w0 * 0.05, base_y - h * 0.06), (x + w0 * 0.05, base_y - h * 0.06), (x + w0 * 0.07, base_y),
                   (x - w0 * 0.07, base_y)])
    d.fill(tr, c.tree_sh, (key, 'trunk'), smooth=False)


def fir_row(d, key, x0, x1, base_y, hmin, hmax, c, tone='near', spacing=0.42, ink=True, ground=None, jitter_y=20):
    r = d.r(key, 'row')
    x = x0
    i = 0
    items = []
    while x < x1:
        h = r.uniform(hmin, hmax)
        items.append((x + r.uniform(-10, 10), base_y + r.uniform(-jitter_y, jitter_y), h))
        x += h * spacing * r.uniform(0.6, 1.0)
        i += 1
    # back to front: taller first so overlaps read
    if ground is not None:
        d.fill(ground, c.far_tree_sh if tone != 'near' else c.tree_sh, (key, 'ground'), jitter=0.8, smooth=False, step=8 * wu(d))
    for j, (xx, yy, h) in enumerate(sorted(items, key=lambda t: t[1])):
        fir(d, (key, j), xx, yy, h, c, tone=tone, ink=ink)


def water_band(d, key, poly, c, n_ticks=60, tick_len=26, glint_n=0, glint_zone=None, alpha=0.55):
    d.fill(poly, c.water, (key, 'w'), jitter=0.6, step=10 * wu(d), smooth=False)
    tex.wave_ticks(d, (key, 'ticks'), poly, n_ticks, length=tick_len * wu(d), w=1.6, color=c.water_tick, alpha=alpha)
    if glint_n and glint_zone is not None:
        r = d.r(key, 'glints')
        pts = tex.scatter(r, glint_zone, glint_n)
        for i, (x, y) in enumerate(pts):
            L = r.uniform(10, 34)
            d.ink([(x - L / 2, y), (x + L / 2, y)], (key, 'g', i), w=2.4, color=c.glint, alpha=0.85,
                  taper=(0.5, 0.5), wobble=0, smooth=False)


def grass_tufts(d, key, poly, n, c, h=26, w=1.3, color=None, alpha=0.8):
    """Dry grass: little fans of 3 tapered blades."""
    r = d.r(key, 'tufts')
    pts = tex.scatter(r, poly, n)
    col = color or c.grass_tick
    for i, (x, y) in enumerate(pts):
        hh = h * r.uniform(0.6, 1.3)
        for k, a in enumerate((-0.35, 0.0, 0.35)):
            a2 = -np.pi / 2 + a + r.uniform(-0.15, 0.15)
            d.ink([(x, y), (x + np.cos(a2) * hh * 0.5 + a * 4, y + np.sin(a2) * hh * 0.5),
                   (x + np.cos(a2) * hh, y + np.sin(a2) * hh)], (key, i, k), w=w, color=col, alpha=alpha,
                  taper=(0.05, 0.9), swell=0.1, wobble=0)


def shadow_band(d, key, clip_poly, p0, p1, width, color, alpha=1.0):
    """A long cast shadow: band of `width` along the line p0->p1, clipped."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    dv = (p1 - p0) / max(np.hypot(*(p1 - p0)), 1e-9)
    nv = np.array([-dv[1], dv[0]]) * width / 2
    quad = np.array([p0 + nv, p1 + nv * 1.15, p1 - nv * 1.15, p0 - nv])
    d.begin_clip(clip_poly, (key, 'clip'), jitter=0, smooth=False)
    d.fill(quad, color, (key, 'f'), alpha=alpha, smooth=False, jitter=1.0, step=8 * wu(d))
    d.end()


# ---------------------------------------------------------------- props shared by sets
def lantern(d, key, x, y, size, c, glow=True, hang=None):
    """A ship / camp lantern: salmon glow, iron frame, ONE glint."""
    if hang is not None:
        d.ink([(x, y - size * 0.9), hang], (key, 'hang'), w=1.8, taper=(0.1, 0.1))
    if glow:
        for i, (k, a) in enumerate(((5.2, 0.07), (3.6, 0.11), (2.4, 0.16))):
            d.fill(K.ellipse_pts(x, y, size * k, size * k, 0, 32), P.salmon_light, (key, 'glow', i), alpha=a,
                   jitter=0.6)
    body = np.array([(x - size * 0.5, y - size * 0.6), (x + size * 0.5, y - size * 0.6), (x + size * 0.42, y + size * 0.6),
                     (x - size * 0.42, y + size * 0.6)])
    d.fill(body, P.ochre_l, (key, 'pane'), smooth=False)
    d.fill(K.ellipse_pts(x, y + size * 0.05, size * 0.2, size * 0.32, 0, 10), P.cream, (key, 'flame'))
    d.outline(body, (key, 'frame'), w=2.2, breaks=2, smooth=False)
    cap = np.array([(x - size * 0.62, y - size * 0.6), (x + size * 0.62, y - size * 0.6), (x, y - size * 1.05)])
    d.fill(cap, P.ink, (key, 'cap'), smooth=False)
    d.ink([(x, y - size * 0.6), (x, y + size * 0.6)], (key, 'bar'), w=1.4, smooth=False)
    d.glint(x + size * 0.18, y - size * 0.15, size * 0.55, (key, 'glint'))


def rope(d, key, p0, p1, sag=0.04, w=1.3, color=INK, alpha=0.85):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    m = (p0 + p1) / 2 + np.array([0, np.hypot(*(p1 - p0)) * sag])
    d.ink([p0, m, p1], key, w=w, color=color, alpha=alpha, taper=(0.05, 0.05), swell=0.15, wobble=0.2)


# ---------------------------------------------------------------- flags (animated by the shot code)
FLAG_KINDS = ('us', 'uk')


def _flag_mesh(t, L, H, nx=14, ny=8, amp=0.09, phase=0.0, wind=1.0):
    u = np.linspace(0, 1, nx)
    v = np.linspace(0, 1, ny)
    U, V = np.meshgrid(u, v)
    wave = np.sin(2 * np.pi * (U * 1.3 - t * 1.6 * wind) + phase) * amp * H * U ** 0.8
    wave2 = np.sin(2 * np.pi * (U * 2.3 - t * 2.3 * wind) + 1.3 + phase) * amp * 0.35 * H * U
    X = U * L * (1 - 0.06 * U * np.abs(np.sin(2 * np.pi * (U - t * 1.6 * wind))))
    Y = V * H + wave + wave2
    slope = np.gradient(wave, axis=1)
    return X, Y, slope


def flag(d, t, x, y, kind='us', size=1.0, light='day', pole_h=None, key='flag', phase=0.0, wind=1.0, pole=True,
         flip=False):
    """Waving flag on a pole. (x, y) = pole foot on the ground; the flag hangs at the top.
    size 1.0 -> flag 300 x 190 world units, pole 900. flip=True flies it to the left."""
    c = colors(light)
    L, H = 300 * size, 190 * size
    ph = pole_h if pole_h is not None else 900 * size
    top = (x, y - ph)
    if pole:
        pp = np.array([(x - 6 * size, y), (x - 4 * size, y - ph), (x + 4 * size, y - ph), (x + 6 * size, y)])
        d.fill(pp, c.wood_dark, (key, 'pole'), smooth=False)
        d.ink([(x - 5 * size, y), (x - 4 * size, y - ph)], (key, 'pole_ink'), w=2.0, taper=(0.05, 0.3))
        d.fill(K.ellipse_pts(x, y - ph - 10 * size, 11 * size, 11 * size, 0, 12), P.ochre, (key, 'finial'))
        d.glint(x + 3 * size, y - ph - 13 * size, 7 * size, (key, 'finial_glint'))
    X, Y, slope = _flag_mesh(t, L, H, phase=phase, wind=wind)
    ox, oy = x + 4 * size, y - ph + 8 * size
    X = X + ox
    Y = Y + oy
    if flip:
        X = 2 * x - X
        X = X[:, :]
    ny, nx = X.shape

    def strip(v0, v1, u0=0.0, u1=1.0):
        """polygon of the mesh between row params v0..v1 and column params u0..u1"""
        cols = np.linspace(u0, u1, 10)
        top_pts, bot_pts = [], []
        for u in cols:
            fx = u * (nx - 1)
            i0 = int(np.clip(np.floor(fx), 0, nx - 2))
            fu = fx - i0
            for vv, acc in ((v0, top_pts), (v1, bot_pts)):
                fy = vv * (ny - 1)
                j0 = int(np.clip(np.floor(fy), 0, ny - 2))
                fv = fy - j0
                px = (X[j0, i0] * (1 - fu) + X[j0, i0 + 1] * fu) * (1 - fv) + (X[j0 + 1, i0] * (1 - fu) + X[j0 + 1, i0 + 1] * fu) * fv
                py = (Y[j0, i0] * (1 - fu) + Y[j0, i0 + 1] * fu) * (1 - fv) + (Y[j0 + 1, i0] * (1 - fu) + Y[j0 + 1, i0 + 1] * fu) * fv
                acc.append((px, py))
        return np.vstack([top_pts, bot_pts[::-1]])

    outline = strip(0, 1)
    night = light == 'night'
    red, white, blue = (P.red_d if night else P.red), (P.lilac_d if night else P.cream), (P.cobalt_dd if night else P.cobalt_d)
    if kind == 'us':
        d.fill_exact(outline, white)
        for k in range(7):
            v0 = k / 7 * 1.0
            if k % 2 == 0:
                d.fill_exact(strip(v0, v0 + 1 / 7 * 0.999), red)
        d.fill_exact(strip(0, 4 / 7, 0, 0.42), blue)
        # a few stars as dots in the canton
        for j in range(3):
            for i in range(4):
                u = 0.05 + i * 0.1
                v = 0.08 + j * 0.16
                fx, fy = u * (nx - 1), v * (ny - 1)
                i0, j0 = int(fx), int(fy)
                d.dot(X[j0, i0], Y[j0, i0], 5 * size, white, (key, 'star', i, j), n=6)
    else:  # uk: blue field, white + red saltires and crosses
        d.fill_exact(outline, blue)
        for (u0, v0, u1, v1), col, wdt in (((0, 0, 1, 1), white, 0.17), ((0, 1, 1, 0), white, 0.17),
                                            ((0, 0, 1, 1), red, 0.06), ((0, 1, 1, 0), red, 0.06)):
            pts = []
            for s in np.linspace(0, 1, 9):
                uu = u0 + (u1 - u0) * s
                vv = v0 + (v1 - v0) * s
                fx, fy = uu * (nx - 1), vv * (ny - 1)
                i0 = int(np.clip(np.floor(fx), 0, nx - 2)); j0 = int(np.clip(np.floor(fy), 0, ny - 2))
                pts.append((X[j0, i0], Y[j0, i0]))
            d.ink(np.array(pts), (key, 'salt', u0, v0, col), w=wdt * H / d.pen, color=col, taper=(0.0, 0.0),
                  swell=0.0, wobble=0, nib=0.0)
        d.fill_exact(strip(0.38, 0.62), white)
        d.fill_exact(strip(0, 1, 0.43, 0.57), white)
        d.fill_exact(strip(0.43, 0.57), red)
        d.fill_exact(strip(0, 1, 0.465, 0.535), red)
    # fold shading: where the wave slope dips, a translucent cobalt band
    for i in range(nx - 1):
        s = slope[ny // 2, i]
        if s < -0.002 * H:
            d.fill_exact(strip(0, 1, i / (nx - 1), (i + 1) / (nx - 1)), P.cobalt_dd, alpha=min(0.35, -s / H * 2.2))
    d.ink(np.vstack([outline, outline[:1]]), (key, 'ink'), w=2.2, smooth=False, taper=(0.0, 0.0), closed=False)


def bunting(d, t, x0, x1, y, sag=60, light='day', n=None, key='bunting'):
    """A sagging string of pennants alternating red / cream / blue (both nations)."""
    c = colors(light)
    n = n or max(6, int((x1 - x0) / 70))
    xs = np.linspace(x0, x1, n + 1)
    def yat(x):
        u = (x - x0) / (x1 - x0)
        return y + 4 * sag * u * (1 - u)
    d.ink(np.c_[xs, [yat(x) for x in xs]], (key, 'string'), w=1.6, taper=(0.05, 0.05))
    cols = [P.red, P.cream, P.cobalt]
    for i in range(n):
        a, b = xs[i] + 6, xs[i + 1] - 6
        sw = np.sin(t * 3.1 + i * 0.9) * 8
        tip = ((a + b) / 2 + sw, (yat(a) + yat(b)) / 2 + 58)
        tri = np.array([(a, yat(a)), (b, yat(b)), tip])
        d.fill(tri, cols[i % 3], (key, 'p', i), smooth=False, jitter=0.4)
        d.ink(np.vstack([tri, tri[:1]]), (key, 'pi', i), w=1.4, smooth=False, taper=(0.0, 0.0))


def half(poly, p0, p1, side_pt):
    """Clip a (convex-ish) polygon to the half-plane of line p0-p1 that contains side_pt
    (Sutherland-Hodgman, one plane). Lets us draw a hard-edged shadow without a clip path."""
    poly = np.asarray(poly, float)
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    n = np.array([-(p1 - p0)[1], (p1 - p0)[0]])
    if np.dot(np.asarray(side_pt, float) - p0, n) < 0:
        n = -n
    dist = (poly - p0) @ n
    out = []
    m = len(poly)
    for i in range(m):
        a, b = poly[i], poly[(i + 1) % m]
        da, db = dist[i], dist[(i + 1) % m]
        if da >= 0:
            out.append(a)
        if (da >= 0) != (db >= 0):
            t = da / (da - db)
            out.append(a + (b - a) * t)
    return np.array(out) if len(out) >= 3 else None


def two_tone(d, key, poly, lit, shade, p0, p1, side_pt, jitter=0.45):
    """Fill a shape lit, then its shadow part (beyond the line p0-p1 on side_pt's side)
    with a hard edge, without clip paths."""
    P = K.blob(poly, d.pen, d.r(key, 'tt'), jitter=jitter, smooth=False, step=max(3.0, 2.5 / d.pen))
    d.fill_exact(P, lit)
    h = half(P, p0, p1, side_pt)
    if h is not None:
        d.fill_exact(h, shade)
    return P
