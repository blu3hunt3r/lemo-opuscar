"""Rear-Admiral Baynes's great cabin aboard HMS Ganges, night, August 1859.

A cool cobalt cabin: horizontal plank bulkhead, deck beams receding overhead, a
stern window gallery onto the night sea (lilac moon, soft halo, a distant ship),
a painted checkerboard floorcloth, a door on the left where a young officer
stands. The single warm source is the oil lamp on the desk: it throws a
hard-edged diagonal salmon patch across the bulkhead behind Baynes's head and
across the desk top. Everything inside the patch is redrawn in the warm palette
with the same seeds, so the two flat tones meet on a crisp line.

World units = screen px at zoom 1. Floor (feet) at y = 0.
"""
import numpy as np
from kit import ink as K
from kit import tex
from kit.palette import P
from kit.ink import INK, FINE, FINE_A
from sets._indoor import (rect, path_with_holes, planks, wave_field, stars, moon, bar, quad, line,
                          glass_streaks)

NAME = 'cabin'
LIGHTS = ('night',)
REF = (0.0, -620.0)
CHAR_SCALE = 0.7

WALL_BASE = -80.0
WALL_TOP = -1450.0
SILL = -760.0
LINTEL = -1225.0
WIN_W, WIN_GAP = 150.0, 34.0
WIN_X0 = 40.0 - (4 * WIN_W + 3 * WIN_GAP) / 2          # 4 stern windows centred on x = 40
DOOR = (-560.0, -880.0, -220.0, WALL_BASE)             # x0, y0, x1, y1 (opening incl. frame)
DESK = dict(x0=-230.0, x1=380.0, back=-420.0, front=-330.0, foot=60.0)
LAMP = (270.0, -385.0)                                  # base sits on the desk top
VP = (40.0, -640.0)                                     # vanishing point for the floor and deckhead

SPOTS = {
    'baynes': (60.0, 0.0),
    'officer': (-390.0, 0.0),
    'desk': (110.0, -352.0),       # where the letter lands (bare lit wood, front of the desk top)
    'lamp': (270.0, -505.0),       # the flame
    'window': (40.0, -990.0),
    'door': (-390.0, -480.0),
}

# the lamp's hard-edged patch on the bulkhead (two diagonal edges)
PATCH_WALL = np.array([(-190.0, WALL_BASE + 2), (-60.0, -1110.0), (560.0, -1300.0), (760.0, WALL_BASE + 2)])
# and on the desk top: the warm side is toward the lamp
PATCH_DESK = np.array([(-40.0, -440.0), (520.0, -440.0), (520.0, -280.0), (20.0, -280.0)])

COOL = dict(wall=P.cobalt, wood=P.cobalt_d, dark=P.cobalt_dd, seam=INK, frame=P.cobalt_d, sill=P.cobalt_d,
            brass=P.ochre_d, paper=P.lilac_d, check_a=P.cobalt_d, check_b=P.violet, door=P.cobalt_dd,
            leaf=P.cobalt_d, beam=P.cobalt_d, deck=P.cobalt_dd, chart=P.lilac_d)
WARM = dict(wall=P.salmon_light, wood=P.skin_d, dark=P.red_d, seam=INK, frame=P.red_l, sill=P.red_l,
            brass=P.ochre, paper=P.cream, check_a=P.red_d, check_b=P.pink_light, door=P.red_d,
            leaf=P.skin_d, beam=P.red_d, deck=P.red_d, chart=P.cream)


# ======================================================================== night sea (seen through the windows)
def sea(d, light):
    x0, y0, x1, y1 = -1500, -2600, 1500, 900
    horizon = -905.0
    d.fill_exact(rect(x0, y0, x1, horizon + 2), P.cobalt_d)
    # a faint lighter band of sky near the horizon (flat, hard-edged)
    d.fill_exact(rect(x0, horizon - 120, x1, horizon + 2), P.cobalt, alpha=0.55)
    stars(d, 'stars', rect(x0, y0, x1, horizon - 140), per_10k_px=0.35)
    moon(d, 'moon', 205.0, -1085.0, 44.0)
    d.fill_exact(rect(x0, horizon, x1, y1), P.cobalt_dd)
    # moon path: pink glints on the water under the moon
    path = np.array([(150, horizon + 6), (260, horizon + 6), (420, y1), (-20, y1)])
    r = d.r('moonpath')
    for i in range(70):
        u = r.uniform(0, 1) ** 1.6
        y = horizon + 8 + u * 650
        half = 40 + u * 170
        x = 205 + r.uniform(-half, half)
        L = (10 + 30 * u) * r.uniform(0.6, 1.3)
        d.ink([(x - L / 2, y), (x + L / 2, y + 0.5)], ('glint', i), w=1.6 + 1.4 * u, color=P.pink_light,
              alpha=0.85, taper=(0.5, 0.5), swell=0.2, wobble=0.0, smooth=False)
    wave_field(d, 'waves', rect(x0, horizon + 10, x1, y1), per_10k_px=1.2, length=16, color=P.cobalt, alpha=0.9,
               w=1.6)
    # a distant British ship at anchor, flat silhouette with one lantern
    sx, sy = -230.0, horizon + 4
    hull = np.array([(sx - 120, sy - 22), (sx + 118, sy - 26), (sx + 100, sy + 6), (sx - 104, sy + 6)])
    d.fill(hull, P.cobalt_dd, 'ship_hull', jitter=0.4, smooth=False)
    d.outline(hull, 'ship_hull', w=2.0, breaks=2, smooth=False)
    for k, (mx, mh) in enumerate(((-70, 190), (0, 230), (66, 170))):
        line(d, ('mast', k), [(sx + mx, sy - 24), (sx + mx + 2, sy - 24 - mh)], w=2.0)
        for j in range(3):
            yy = sy - 24 - mh * (0.35 + 0.22 * j)
            span = 46 - 12 * j
            line(d, ('yard', k, j), [(sx + mx - span, yy), (sx + mx + span, yy + 1)], w=1.4)
    line(d, 'bowsprit', [(sx + 116, sy - 24), (sx + 190, sy - 70)], w=1.6)
    d.dot(sx + 96, sy - 34, 3.2, P.salmon_light, 'ship_lamp')
    d.fill(K.ellipse_pts(sx + 96, sy - 34, 11, 11, 0, 16), P.salmon_light, 'ship_lamp_halo', alpha=0.25)


# ======================================================================== the room (mid layer)
def _windows():
    panes = []
    frames = []
    for i in range(4):
        x0 = WIN_X0 + i * (WIN_W + WIN_GAP)
        x1 = x0 + WIN_W
        frames.append((x0, LINTEL, x1, SILL))
        # 2 columns x 3 rows of panes inside a 14-unit frame, 8-unit mullions
        fx0, fy0, fx1, fy1 = x0 + 14, LINTEL + 14, x1 - 14, SILL - 14
        cw = (fx1 - fx0 - 8) / 2
        rh = (fy1 - fy0 - 16) / 3
        for c in range(2):
            for rr in range(3):
                px0 = fx0 + c * (cw + 8)
                py0 = fy0 + rr * (rh + 8)
                panes.append(rect(px0, py0, px0 + cw, py0 + rh))
    return frames, panes


FRAMES, PANES = _windows()


def _wall_path():
    return path_with_holes(rect(-1000, WALL_TOP, 1000, WALL_BASE), PANES + [rect(DOOR[0] + 34, DOOR[1] + 34,
                                                                                    DOOR[2] - 34, WALL_BASE)])


def _room_pass(d, c, tag):
    """Everything on the back wall, in palette c. Called twice (cool, then warm in the patch)."""
    # bulkhead with the window holes and the door opening left open
    wall_d = _wall_path()
    d.begin_clip(wall_d)
    d.fill_exact(rect(-1000, WALL_TOP, 1000, WALL_BASE + 2), c['wall'])
    planks(d, ('bulk', tag), rect(-1000, WALL_TOP, 1000, WALL_BASE), 62, ang=0.0, w=2.0, grain=1.2, knots=0.06,
           seam_color=c['seam'])
    d.end()
    # door: opening (dark), open leaf, frame
    dx0, dy0, dx1, dy1 = DOOR
    d.fill_exact(rect(dx0 + 34, dy0 + 34, dx1 - 34, dy1), c['door'])
    leaf = np.array([(dx0 + 34, dy0 + 34), (dx0 + 92, dy0 + 70), (dx0 + 92, dy1 - 10), (dx0 + 34, dy1)])
    quad(d, ('leaf', tag), leaf, c['leaf'], w=2.6)
    for k in range(3):
        line(d, ('leafseam', tag, k), [(dx0 + 52 + k * 13, dy0 + 70 + k * 6), (dx0 + 52 + k * 13, dy1 - 12)],
             w=1.2, color=c['seam'], alpha=0.7)
    d.dot(dx0 + 80, (dy0 + dy1) / 2, 5.5, c['brass'], ('knob', tag))
    bar(d, ('jamb_l', tag), dx0, dy0, dx0 + 34, dy1, c['frame'])
    bar(d, ('jamb_r', tag), dx1 - 34, dy0, dx1, dy1, c['frame'])
    bar(d, ('lintel_d', tag), dx0 - 12, dy0 - 6, dx1 + 12, dy0 + 34, c['frame'])
    # window gallery: lintel, sill, frames, mullions, carved pilasters
    bar(d, ('win_lintel', tag), WIN_X0 - 30, LINTEL - 36, WIN_X0 + 4 * WIN_W + 3 * WIN_GAP + 30, LINTEL + 2,
        c['sill'])
    for k, (x0, y0, x1, y1) in enumerate(FRAMES):
        outer = rect(x0, y0, x1, y1)
        inner = [rect(x0 + 14, y0 + 14, x1 - 14, y1 - 14)]
        d.fill_d(path_with_holes(outer, inner), c['frame'])
        d.outline(outer, ('wf', tag, k), w=3.0, breaks=2, smooth=False, gap=0.02)
        d.outline(inner[0], ('wfi', tag, k), w=2.0, breaks=2, smooth=False, gap=0.03)
        mx = (x0 + x1) / 2
        bar(d, ('mull_v', tag, k), mx - 4, y0 + 14, mx + 4, y1 - 14, c['frame'], w=1.6, jitter=0.2)
        fy0, fy1 = y0 + 14, y1 - 14
        rh = (fy1 - fy0 - 16) / 3
        for j in range(2):
            yy = fy0 + (j + 1) * rh + j * 8
            bar(d, ('mull_h', tag, k, j), x0 + 14, yy, x1 - 14, yy + 8, c['frame'], w=1.6, jitter=0.2)
        if k < 3:
            px = x1
            pil = rect(px + 2, LINTEL + 4, px + WIN_GAP - 2, SILL)
            quad(d, ('pil', tag, k), pil, c['wood'], w=2.4)
            cap = rect(px - 4, LINTEL + 4, px + WIN_GAP + 4, LINTEL + 26)
            quad(d, ('pilcap', tag, k), cap, c['frame'], w=2.0)
            for j in range(2):
                cx = px + WIN_GAP / 2
                th = np.linspace(0, 1.6 * np.pi, 8)
                rr = 7 * (1 - th / (2.4 * np.pi))
                sg = -1 if j == 0 else 1
                d.fine(np.c_[cx + sg * 6 - sg * rr * np.cos(th), LINTEL + 40 + j * 0 - rr * np.sin(th)],
                       ('scroll', tag, k, j), w=1.3)
    sill = np.array([(WIN_X0 - 40, SILL - 4), (WIN_X0 + 4 * WIN_W + 3 * WIN_GAP + 40, SILL - 4),
                     (WIN_X0 + 4 * WIN_W + 3 * WIN_GAP + 54, SILL + 26), (WIN_X0 - 54, SILL + 26)])
    quad(d, ('sill', tag), sill, c['sill'], w=3.0)
    # a small framed sketch of a ship above the door
    fr = rect(-500, -1240, -290, -1010)
    quad(d, ('pic', tag), fr, c['frame'], w=2.6)
    d.fill_exact(rect(-486, -1226, -304, -1024), c['paper'])
    line(d, ('pic_sea', tag), [(-480, -1060), (-420, -1056), (-360, -1062), (-310, -1058)], w=1.4)
    line(d, ('pic_hull', tag), [(-450, -1068), (-350, -1070), (-362, -1052), (-440, -1050), (-450, -1068)], w=1.6)
    for k, (mx, mh) in enumerate(((-420, 110), (-392, 130), (-366, 100))):
        line(d, ('pic_mast', tag, k), [(mx, -1070), (mx, -1070 - mh)], w=1.2)
        line(d, ('pic_sail', tag, k), [(mx - 18, -1070 - mh * 0.75), (mx + 18, -1070 - mh * 0.7),
                                         (mx + 16, -1070 - mh * 0.35), (mx - 16, -1070 - mh * 0.35)], w=1.1)
    # brass barometer on the right of the gallery
    bx = WIN_X0 + 4 * WIN_W + 3 * WIN_GAP + 120
    quad(d, ('baro', tag), np.array([(bx - 18, -1220), (bx + 18, -1220), (bx + 14, -930), (bx - 14, -930)]),
         c['wood'], w=2.4)
    d.fill(K.ellipse_pts(bx, -1150, 30, 30, 0, 24), c['brass'], ('baro_dial', tag))
    d.outline(K.ellipse_pts(bx, -1150, 30, 30, 0, 24), ('baro_dial', tag), w=2.2, breaks=2)
    d.fill(K.ellipse_pts(bx, -1150, 21, 21, 0, 20), c['paper'], ('baro_face', tag))
    line(d, ('baro_hand', tag), [(bx, -1150), (bx + 12, -1162)], w=1.6)
    for k in range(10):
        a = np.pi * (0.9 + 1.2 * k / 9)
        d.fine([(bx + np.cos(a) * 15, -1150 + np.sin(a) * 15), (bx + np.cos(a) * 19, -1150 + np.sin(a) * 19)],
               ('baro_tick', tag, k), w=1.0)
    # chair, pushed back on the right
    chx = 470.0
    back = np.array([(chx - 70, -640), (chx + 60, -650), (chx + 70, -330), (chx - 64, -320)])
    quad(d, ('chair_back', tag), back, c['wood'], w=3.0)
    d.fill(np.array([(chx - 44, -610), (chx + 36, -616), (chx + 42, -380), (chx - 40, -372)]), c['dark'],
           ('chair_pad', tag), jitter=0.5)
    tex.medallions(d, ('chair_med', tag), np.array([(chx - 44, -610), (chx + 36, -616), (chx + 42, -380),
                                                     (chx - 40, -372)]), spacing=34 / d.pen, color=c['seam'],
                   w=1.1, alpha=0.5, petals=6)
    seat = np.array([(chx - 96, -330), (chx + 86, -340), (chx + 104, -280), (chx - 104, -268)])
    quad(d, ('chair_seat', tag), seat, c['wood'], w=3.0)
    for k, lx in enumerate((chx - 92, chx + 92)):
        bar(d, ('chair_leg', tag, k), lx - 9, -272, lx + 9, -12, c['wood'], w=2.4)


def _deckhead(d):
    # underside of the deck above, receding toward the camera (up the screen), beams thickening
    d.fill_exact(rect(-1000, -2000, 1000, WALL_TOP + 2), P.cobalt_dd)
    for k in range(-16, 17):
        x_far = VP[0] + k * 64
        x_near = VP[0] + (x_far - VP[0]) * 2.4
        line(d, ('deckseam', k), [(x_far, WALL_TOP), (x_near, -2000)], w=1.4, color=INK, alpha=0.7)
    beams = [(-1470.0, 34.0), (-1560.0, 48.0), (-1700.0, 70.0), (-1900.0, 98.0)]
    for k, (y, th) in enumerate(beams):
        q = np.array([(-1000, y - th), (1000, y - th), (1000, y), (-1000, y)])
        quad(d, ('beam', k), q, P.cobalt_d, w=3.2 + k * 0.4)
        d.fill_exact(np.array([(-1000, y - th * 0.38), (1000, y - th * 0.38), (1000, y), (-1000, y)]),
                     P.cobalt_dd, alpha=0.55)
        for j in range(int(2000 / 260)):
            gx = -940 + j * 260 + (k * 70) % 260
            d.fine([(gx, y - th * 0.65), (gx + 22, y - th * 0.7), (gx + 44, y - th * 0.62)], ('bgrain', k, j),
                   w=1.2)
    # hanging knees (brackets) at the bulkhead top
    for k, kx in enumerate((-620.0, 700.0)):
        knee = np.array([(kx - 40, WALL_TOP - 10), (kx + 40, WALL_TOP - 10), (kx + 40, WALL_TOP + 180),
                         (kx + 6, WALL_TOP + 180), (kx - 40, WALL_TOP + 60)])
        quad(d, ('knee', k), knee, P.cobalt_d, w=3.0)


def _side_walls(d):
    for k, s in enumerate((-1, 1)):
        xb = s * 640.0
        wall = np.array([(xb, WALL_TOP), (xb, WALL_BASE), (s * 1000, 520), (s * 1000, -2000)])
        quad(d, ('side', k), wall, P.cobalt_d, w=3.2)
        # plank seams in perspective (toward VP)
        for j in range(1, 14):
            t = j / 14
            ya = WALL_TOP + (WALL_BASE - WALL_TOP) * t
            yb = -2000 + (520 + 2000) * t
            line(d, ('sideseam', k, j), [(xb, ya), (s * 1000, yb)], w=1.3, alpha=0.75)
    # a round porthole on the right side wall with a lilac glow
    cx, cy = 820.0, -980.0
    d.fill(K.ellipse_pts(cx, cy, 52, 70, 0.0, 28), P.ochre_d, 'port_ring')
    d.fill(K.ellipse_pts(cx, cy, 38, 54, 0.0, 26), P.cobalt_dd, 'port_glass')
    d.fill(K.ellipse_pts(cx - 8, cy - 12, 22, 30, 0.0, 20), P.lilac, 'port_glow', alpha=0.35)
    d.outline(K.ellipse_pts(cx, cy, 52, 70, 0.0, 28), 'port_ring', w=2.6, breaks=2)
    d.outline(K.ellipse_pts(cx, cy, 38, 54, 0.0, 26), 'port_in', w=2.0, breaks=2)


def _floor(d):
    """Painted checkerboard floorcloth in perspective, cool."""
    y0, y1 = WALL_BASE, 800.0
    d.fill_exact(rect(-1000, y0 - 2, 1000, y1), P.cobalt_d)
    # perspective rows: depth u in (0, 1], screen y = VP_y + (y0 - VP_y) / u
    rows = []
    for k in range(0, 14):
        u = 1.0 / (1.0 + 0.42 * k)
        rows.append(VP[1] + (y0 - VP[1]) / u)
    rows = [y for y in rows if y <= y1 + 200]
    cols = np.arange(-30, 31) * 110.0
    for i in range(len(rows) - 1):
        ya, yb = rows[i], rows[i + 1]
        sa = (ya - VP[1]) / (y0 - VP[1])
        sb = (yb - VP[1]) / (y0 - VP[1])
        for j in range(len(cols) - 1):
            if (i + j) % 2:
                continue
            xa0, xa1 = VP[0] + cols[j] * sa, VP[0] + cols[j + 1] * sa
            xb0, xb1 = VP[0] + cols[j] * sb, VP[0] + cols[j + 1] * sb
            if max(xa1, xb1) < -1100 or min(xa0, xb0) > 1100:
                continue
            d.fill_exact(np.array([(xa0, ya), (xa1, ya), (xb1, yb), (xb0, yb)]), P.violet, alpha=0.5)
    # worn edges / scuffs, fine
    r = d.r('scuffs')
    for k in range(26):
        x = r.uniform(-900, 900)
        y = r.uniform(y0 + 40, y1 - 40)
        L = r.uniform(10, 30)
        d.fine([(x, y), (x + L, y + r.uniform(-3, 3))], ('scuff', k), w=1.2, alpha=0.45)
    line(d, 'wall_base', [(-1000, y0), (1000, y0)], w=3.4)
    # floorcloth edge
    line(d, 'cloth_edge', [(-1000, y0 + 26), (1000, y0 + 26)], w=1.6, alpha=0.6)


def room(d, light):
    _deckhead(d)
    _side_walls(d)
    _room_pass(d, COOL, 'c')
    # warm patch: redraw the bulkhead elements in the warm palette, clipped to the patch
    d.begin_clip(PATCH_WALL, 'patch', jitter=0.0, smooth=False)
    _room_pass(d, WARM, 'c')
    d.end()
    # glass reflections, on top of everything (the sea shows through the panes)
    for k, pane in enumerate(PANES):
        if k % 3 != 1:
            glass_streaks(d, ('streak', k), pane, alpha=0.16)
    _floor(d)


# ======================================================================== the desk (front layer, depth 1.0)
def _desk_pass(d, c, tag):
    x0, x1, yb, yf, foot = DESK['x0'], DESK['x1'], DESK['back'], DESK['front'], DESK['foot']
    top = np.array([(x0 + 26, yb), (x1 - 26, yb), (x1, yf), (x0, yf)])
    quad(d, ('top', tag), top, c['wood'], w=3.0)
    planks(d, ('topgrain', tag), top, 48, ang=0.0, w=1.3, grain=1.0, knots=0.05, seam_color=c['seam'])
    edge = np.array([(x0 - 8, yf), (x1 + 8, yf), (x1 + 8, yf + 30), (x0 - 8, yf + 30)])
    quad(d, ('edge', tag), edge, c['wood'], w=3.0)
    tex.scrolls(d, ('edge_scroll', tag), edge, spacing=46 / d.pen, color=c['seam'], w=1.1, alpha=0.55)
    # front: two pedestals with drawers, a dark kneehole between them
    py = yf + 30
    kx0, kx1 = -50.0, 200.0
    d.fill_exact(rect(kx0, py, kx1, foot - 26), P.cobalt_dd)
    line(d, ('knee_top', tag), [(kx0, py + 40), (kx1, py + 40)], w=2.0, alpha=0.7)
    for k, (px0, px1) in enumerate(((x0, kx0), (kx1, x1))):
        ped = rect(px0, py, px1, foot - 26)
        quad(d, ('ped', tag, k), ped, c['wood'], w=3.2)
        nd = 3
        hgt = (foot - 26 - py - 24) / nd
        for j in range(nd):
            dy0 = py + 12 + j * hgt
            dr = rect(px0 + 16, dy0 + 6, px1 - 16, dy0 + hgt - 6)
            quad(d, ('drawer', tag, k, j), dr, c['dark'] if j == 1 else c['wood'], w=2.2)
            hx = (px0 + px1) / 2
            hy = dy0 + hgt / 2
            d.fill(K.ellipse_pts(hx, hy, 13, 9, 0, 14), c['brass'], ('handle', tag, k, j))
            d.outline(K.ellipse_pts(hx, hy, 13, 9, 0, 14), ('handle', tag, k, j), w=1.6, breaks=2)
        # bun feet
        for j, fx in enumerate((px0 + 26, px1 - 26)):
            ft = K.ellipse_pts(fx, foot - 14, 26, 16, 0, 16)
            d.fill(ft, c['wood'], ('foot', tag, k, j))
            d.outline(ft, ('foot', tag, k, j), w=2.4, breaks=2)


def _desk_props(d):
    yb, yf = DESK['back'], DESK['front']
    # spread chart (perspective quad), coastline scribbles
    ch = np.array([(-196, yb + 14), (66, yb + 8), (84, yf - 10), (-210, yf - 4)])
    d.fill(ch, P.lilac_d, 'chart', jitter=0.4, smooth=False)
    d.begin_clip(PATCH_DESK, 'chart_patch', jitter=0.0, smooth=False)
    d.fill(ch, P.cream, 'chart', jitter=0.4, smooth=False)
    d.end()
    d.outline(ch, 'chart', w=2.0, breaks=2, smooth=False)
    line(d, 'chart_coast1', [(-180, yb + 40), (-140, yb + 34), (-110, yb + 52), (-60, yb + 46), (-20, yb + 60)],
         w=1.3, alpha=0.8)
    line(d, 'chart_coast2', [(-150, yf - 20), (-100, yf - 30), (-40, yf - 24), (20, yf - 34)], w=1.3, alpha=0.8)
    for k in range(9):
        d.fine([(-170 + k * 22, yb + 66 + (k % 3) * 4), (-162 + k * 22, yb + 64 + (k % 3) * 4)], ('chart_t', k),
               w=1.0)
    # rolled chart along the back edge
    roll = np.array([(-226, yb - 22), (-40, yb - 30), (-36, yb + 4), (-222, yb + 10)])
    quad(d, 'roll', roll, P.lilac_d, w=2.4)
    d.fill(K.ellipse_pts(-226, yb - 6, 10, 16, 0, 14), P.cream_d, 'roll_end')
    d.outline(K.ellipse_pts(-226, yb - 6, 10, 16, 0, 14), 'roll_end', w=1.8, breaks=2)
    d.fine([(-232, yb - 8), (-224, yb - 2), (-220, yb - 10)], 'roll_spiral', w=1.0)
    # inkwell + quill
    iw = np.array([(176, yb - 8), (216, yb - 8), (221, yb + 24), (171, yb + 24)])
    quad(d, 'inkwell', iw, P.ink, w=2.0)
    d.fill(K.ellipse_pts(196, yb - 8, 21, 5, 0, 14), P.cobalt_dd, 'inkwell_top')
    line(d, 'quill_shaft', [(198, yb - 10), (176, yb - 100), (166, yb - 158)], w=2.0)
    vane = np.array([(178, yb - 70), (160, yb - 128), (160, yb - 178), (176, yb - 140), (186, yb - 90)])
    d.fill(vane, P.cream, 'quill_vane', jitter=0.6)
    d.outline(vane, 'quill_vane', w=1.6, breaks=2)
    tex.ticks(d, 'quill_barbs', vane, 10, length=6, ang=-2.2, ang_jit=0.2, w=1.0)


def _lamp(d):
    lx, ly = LAMP
    # soft glow around the flame: flat translucent discs
    fx, fy = lx, ly - 120
    for k, (rr, a) in enumerate(((120, 0.08), (82, 0.12), (52, 0.18))):
        d.fill(K.ellipse_pts(fx, fy, rr, rr * 1.05, 0, 30), P.pink_light, ('glow', k), alpha=a, jitter=0.6)
    base = np.array([(lx - 46, ly + 4), (lx + 46, ly + 4), (lx + 34, ly - 16), (lx - 34, ly - 16)])
    quad(d, 'lamp_base', base, P.ochre, w=2.6)
    stem = np.array([(lx - 9, ly - 16), (lx + 9, ly - 16), (lx + 7, ly - 52), (lx - 7, ly - 52)])
    quad(d, 'lamp_stem', stem, P.ochre_d, w=2.0)
    font = K.ellipse_pts(lx, ly - 70, 32, 22, 0, 24)
    d.fill(font, P.ochre, 'lamp_font')
    d.fill(np.array([(lx - 40, ly - 72), (lx - 6, ly - 72), (lx - 10, ly - 46), (lx - 40, ly - 50)]), P.ochre_d,
           'lamp_font_sh', alpha=0.9, smooth=False)
    d.outline(font, 'lamp_font', w=2.4, breaks=2)
    collar = rect(lx - 18, ly - 98, lx + 18, ly - 88)
    quad(d, 'lamp_collar', collar, P.ochre_d, w=1.8)
    # glass chimney: translucent pink with an ink outline
    chim = np.array([(lx - 16, ly - 98), (lx + 16, ly - 98), (lx + 24, ly - 124), (lx + 12, ly - 160),
                     (lx + 12, ly - 196), (lx - 12, ly - 196), (lx - 12, ly - 160), (lx - 24, ly - 124)])
    d.fill(chim, P.pink_light, 'chimney', alpha=0.55, jitter=0.3)
    d.outline(chim, 'chimney', w=2.0, breaks=2)
    flame = np.array([(lx, ly - 150), (lx + 8, ly - 126), (lx + 4, ly - 110), (lx - 4, ly - 110), (lx - 8, ly - 126)])
    d.fill(flame, P.ochre_l, 'flame', jitter=0.2)
    d.fill(np.array([(lx, ly - 138), (lx + 3, ly - 122), (lx - 3, ly - 122)]), P.cream, 'flame_core', jitter=0.1)
    # the lamp's one glint, on the brass font
    d.glint(lx + 14, ly - 80, 11, 'lamp_glint')


def desk(d, light):
    _desk_pass(d, COOL, 'd')
    d.begin_clip(PATCH_DESK, 'desk_patch', jitter=0.0, smooth=False)
    _desk_pass(d, WARM, 'd')
    d.end()
    _desk_props(d)
    _lamp(d)


# ======================================================================== foreground (depth 1.35)
def fore(d, light):
    # a heavy beam across the top edge and an unlit hanging lantern on the left
    beam = np.array([(-1300, -2300), (1300, -2300), (1300, -1610), (-1300, -1580)])
    quad(d, 'fbeam', beam, P.cobalt_dd, w=4.4)
    for j in range(9):
        gx = -1200 + j * 290
        d.fine([(gx, -1640), (gx + 40, -1650), (gx + 80, -1636)], ('fbg', j), w=1.4)
    lx = -560.0
    line(d, 'lantern_chain', [(lx, -1600), (lx + 2, -1420)], w=2.2)
    cage = np.array([(lx - 30, -1420), (lx + 30, -1420), (lx + 40, -1300), (lx + 26, -1250), (lx - 26, -1250),
                     (lx - 40, -1300)])
    quad(d, 'lantern', cage, P.cobalt_d, w=3.2)
    for k in range(3):
        line(d, ('lantern_bar', k), [(lx - 24 + k * 24, -1416), (lx - 30 + k * 30, -1254)], w=1.6)
    # the dark curve of an armchair back, bottom-left corner
    ch = np.array([(-1300, 260), (-760, 210), (-600, 320), (-560, 1100), (-1300, 1100)])
    quad(d, 'fchair', ch, P.cobalt_dd, w=4.0)
    for k in range(4):
        d.fine([(-1150 + k * 120, 330), (-1110 + k * 120, 560)], ('fchair_tuft', k), w=1.6)


LAYERS = [
    dict(name='sea', depth=0.15, box=(-1500, -2600, 1500, 900), draw=sea),
    dict(name='room', depth=1.0, box=(-1000, -2000, 1000, 800), draw=room),
    dict(name='desk', depth=1.0, box=(-280, -720, 560, 140), draw=desk, front=True),
    dict(name='fore', depth=1.35, box=(-1300, -2300, 1300, 1100), draw=fore, front=True),
]
