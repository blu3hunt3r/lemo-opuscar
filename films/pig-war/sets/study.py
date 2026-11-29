"""Kaiser Wilhelm I's study, Berlin, October 1872, day.

A cool violet room with medallion wallpaper, cobalt wainscot and a tall window in
the left wall (seen in perspective) whose light lands as one warm cream patch,
with hard sheared edges and mullion shadows, across the back wall, the parquet and
the desk. Heavy drapes, a gilded frame holding a dark, unreadable landscape, a
plaster bust on a column. Everything inside the light is redrawn in the warm
palette with the same seeds.

World units = screen px at zoom 1. Floor (feet) at y = 0.
"""
import numpy as np
from kit import ink as K
from kit import tex
from kit.palette import P
from kit.ink import INK, FINE, FINE_A
from sets._indoor import rect, path_with_holes, planks, bar, quad, line

NAME = 'study'
LIGHTS = ('day',)
REF = (0.0, -620.0)
CHAR_SCALE = 0.7

VP = (40.0, -640.0)
CORNER_X = -480.0
RIGHT_X = 700.0
BASE = -90.0
CORNICE = -1650.0
DADO = -440.0
RAIL_Y = -1290.0
DESK = dict(x0=-280.0, x1=380.0, back=-445.0, front=-355.0, foot=70.0)

SPOTS = {
    'kaiser': (40.0, 0.0),
    'stamp': (70.0, -392.0),       # centre of the document where the stamp lands
    'window': (-740.0, -1000.0),
    'bust': (560.0, -900.0),
}


def _para(O, U, V):
    O, U, V = np.array(O, float), np.array(U, float), np.array(V, float)
    return np.array([O, O + U, O + U + V, O + V])


# the window light: a sheared window shape with a vertical mullion at u=0.3 and a transom at v=0.25
WALL_O, WALL_U, WALL_V = (-460.0, -1300.0), (300.0, -50.0), (420.0, 900.0)
FLOOR_O, FLOOR_U, FLOOR_V = (-470.0, -100.0), (330.0, -25.0), (560.0, 560.0)
DESK_PATCH = np.array([(-420.0, -500.0), (180.0, -500.0), (440.0, 160.0), (-420.0, 160.0)])


def _panes(O, U, V, mull=0.3, transom=0.25, bar=0.035):
    O, U, V = np.array(O, float), np.array(U, float), np.array(V, float)
    out = []
    for (u0, u1) in ((0.0, mull - bar / 2), (mull + bar / 2, 1.0)):
        for (v0, v1) in ((0.0, transom - bar / 2), (transom + bar / 2, 1.0)):
            out.append(np.array([O + U * u0 + V * v0, O + U * u1 + V * v0, O + U * u1 + V * v1, O + U * u0 + V * v1]))
    return out


WALL_PANES = _panes(WALL_O, WALL_U, WALL_V)
FLOOR_PANES = _panes(FLOOR_O, FLOOR_U, FLOOR_V, mull=0.3, transom=0.25, bar=0.03)

COOL = dict(wall=P.violet, pat=P.cobalt_d, pat_fill=P.violet_l, wains=P.cobalt_d, wains_l=P.cobalt, floor=P.cobalt_d,
            frame=P.ochre_d, leather=P.red_d, wood=P.cobalt_d, paper=P.lilac_d, brass=P.ochre_d)
WARM = dict(wall=P.cream, pat=P.ochre_d, pat_fill=P.ochre_l, wains=P.ochre_d, wains_l=P.ochre, floor=P.ochre,
            frame=P.ochre, leather=P.red, wood=P.ochre_d, paper=P.cream, brass=P.ochre)


def _persp(x_corner, y_corner, t):
    """Point on the left wall plane at depth factor t (1 = at the back corner)."""
    return np.array([VP[0] + t * (x_corner - VP[0]), VP[1] + t * (y_corner - VP[1])])


# ======================================================================== outside (through the window)
def outside(d, light):
    x0, y0, x1, y1 = -1700, -2800, 400, 900
    d.fill_exact(rect(x0, y0, x1, y1), P.sky)
    for k, (cx, cy, w, h) in enumerate(((-1100, -1650, 260, 70), (-820, -1980, 200, 52), (-1400, -1250, 220, 60))):
        cl = np.array([(cx - w, cy + h * 0.4), (cx - w * 0.6, cy - h * 0.2), (cx - w * 0.2, cy - h * 0.6),
                       (cx + w * 0.3, cy - h * 0.5), (cx + w * 0.7, cy - h * 0.1), (cx + w, cy + h * 0.4)])
        d.fill(cl, P.cream, ('cloud', k), jitter=1.0)
        d.ink(cl[1:-1], ('cloud', k), w=1.8, alpha=0.6, taper=(0.4, 0.4))
    # Berlin roofs: flat periwinkle silhouettes, one dome, chimneys
    roof = [(-1700, -700), (-1560, -760), (-1500, -760), (-1460, -840), (-1330, -840), (-1300, -720),
            (-1180, -720), (-1150, -900), (-1110, -900), (-1100, -980), (-1060, -1040), (-1020, -980),
            (-1010, -900), (-980, -900), (-960, -760), (-840, -760), (-820, -800), (-700, -800), (-690, -720),
            (-560, -720), (-540, -820), (-460, -820), (-440, -700), (400, -700), (400, 900), (-1700, 900)]
    d.fill(np.array(roof), P.peri, 'roofs', jitter=0.6, smooth=False)
    d.ink(np.array(roof[:-3]), 'roofs_ink', w=2.2, smooth=False, taper=(0.05, 0.05))
    dome_c = (-1060.0, -1040.0)
    dome = K.arc_pts(dome_c[0], dome_c[1] + 60, 70, 90, np.pi, 2 * np.pi, 16)
    d.fill(np.vstack([dome, [(-990, -950), (-1130, -950)]]), P.violet, 'dome', jitter=0.4)
    d.ink(dome, 'dome_ink', w=2.0)
    line(d, 'lantern_spire', [(-1060, -1100), (-1060, -1170)], w=2.0)
    for k, cx in enumerate((-1520, -1340, -880, -620)):
        bar(d, ('chimney', k), cx - 12, -880 + (k % 2) * 60, cx + 12, -780 + (k % 2) * 60, P.violet, w=2.0)
    for k in range(8):
        cx = -1600 + k * 140
        d.fine([(cx, -680), (cx + 60, -676)], ('roofline', k), w=1.2, alpha=0.6)


# ======================================================================== room
def _back_wall_pass(d, c, tag):
    wall = rect(CORNER_X, CORNICE, 1100, BASE)
    d.fill(wall, c['wall'], ('wall', tag), jitter=0.2, smooth=False)
    paper = rect(CORNER_X, RAIL_Y + 14, 1100, DADO - 30)
    tex.medallions(d, ('paper', tag), paper, spacing=76 / d.pen, color=c['pat'], fill=c['pat_fill'], w=1.2,
                   alpha=0.7, petals=8)
    # thin vertical stripe pairs between medallion columns (brocade rhythm)
    for k in range(-8, 22):
        x = CORNER_X + 38 + k * 76
        if x < CORNER_X or x > 1100:
            continue
        line(d, ('stripe', tag, k), [(x, RAIL_Y + 18), (x, DADO - 34)], w=1.0, color=c['pat'], alpha=0.45,
             taper=(0.02, 0.02), wobble=0.2)
    # plain frieze above the picture rail (a calm band for captions), and the rail itself
    quad(d, ('pic_rail', tag), rect(CORNER_X, RAIL_Y - 8, 1100, RAIL_Y + 14), c['wains_l'], w=2.4)
    # cornice with dentils
    cor = rect(CORNER_X, CORNICE - 6, 1100, CORNICE + 58)
    quad(d, ('cornice', tag), cor, c['wains_l'], w=3.0)
    for k in range(int((1100 - CORNER_X) / 34)):
        x = CORNER_X + 8 + k * 34
        bar(d, ('dentil', tag, k), x, CORNICE + 30, x + 18, CORNICE + 54, c['wains'], w=1.2, jitter=0.2)
    # dado rail and wainscot panels
    rail = rect(CORNER_X, DADO - 30, 1100, DADO + 4)
    quad(d, ('rail', tag), rail, c['wains_l'], w=3.0)
    wain = rect(CORNER_X, DADO + 4, 1100, BASE)
    d.fill(wain, c['wains'], ('wain', tag), jitter=0.2, smooth=False)
    for k in range(int((1100 - CORNER_X) / 230) + 1):
        x0 = CORNER_X + 30 + k * 230
        pan = rect(x0, DADO + 40, x0 + 180, BASE - 40)
        quad(d, ('panel', tag, k), pan, c['wains_l'], w=2.2, jitter=0.3)
        inner = rect(x0 + 16, DADO + 56, x0 + 164, BASE - 56)
        d.outline(inner, ('panel_in', tag, k), w=1.4, breaks=2, smooth=False, gap=0.04)
    line(d, ('skirting', tag), [(CORNER_X, BASE - 22), (1100, BASE - 22)], w=2.2)
    # gilded frame with a dark, unreadable landscape
    fx0, fy0, fx1, fy1 = 180.0, -1200.0, 520.0, -780.0
    outer = rect(fx0, fy0, fx1, fy1)
    inner = rect(fx0 + 34, fy0 + 34, fx1 - 34, fy1 - 34)
    d.fill_d(path_with_holes(outer, [inner]), c['frame'])
    d.outline(outer, ('frame', tag), w=3.2, breaks=2, smooth=False)
    d.outline(inner, ('frame_in', tag), w=2.2, breaks=2, smooth=False)
    tex.scrolls(d, ('frame_orn', tag), np.vstack([outer[:2], inner[1::-1]]), spacing=34 / d.pen, color=INK, w=1.0,
                alpha=0.5)
    d.fill_exact(inner, P.cobalt_dd)
    hz = fy0 + 34 + (fy1 - fy0 - 68) * 0.62
    d.fill(np.array([(fx0 + 34, hz), (fx0 + 120, hz - 30), (fx0 + 210, hz - 12), (fx1 - 34, hz - 40), (fx1 - 34, fy1 - 34),
                     (fx0 + 34, fy1 - 34)]), P.cobalt_d, ('painting_land', tag), jitter=0.6)
    d.fill(K.ellipse_pts(fx0 + 230, fy0 + 120, 28, 28, 0, 18), P.violet, ('painting_sun', tag), alpha=0.5)
    # cord and nail
    line(d, ('cord_l', tag), [(fx0 + 60, fy0), ((fx0 + fx1) / 2, RAIL_Y + 10)], w=1.4)
    line(d, ('cord_r', tag), [(fx1 - 60, fy0), ((fx0 + fx1) / 2, RAIL_Y + 10)], w=1.4)
    d.dot((fx0 + fx1) / 2, RAIL_Y + 6, 6, c['brass'], ('hook', tag))


def _left_wall(d):
    """The window wall in perspective, its drapes, the glass left open for the outside layer."""
    t0, t1 = 1.0, 2.6
    wall = np.array([_persp(CORNER_X, CORNICE, t0), _persp(CORNER_X, CORNICE, t1),
                     _persp(CORNER_X, BASE, t1), _persp(CORNER_X, BASE, t0)])
    # window opening on this plane
    ta, tb = 1.25, 1.78
    sill_y = BASE - 347.0
    top_y = CORNICE + 215.0
    win = np.array([_persp(CORNER_X, top_y, ta), _persp(CORNER_X, top_y, tb), _persp(CORNER_X, sill_y, tb),
                    _persp(CORNER_X, sill_y, ta)])
    d.fill_d(path_with_holes(wall, [win]), P.cobalt)
    # wainscot band and dado line on the side wall
    dado = np.array([_persp(CORNER_X, DADO - 30, t0), _persp(CORNER_X, DADO - 30, t1)])
    base = np.array([_persp(CORNER_X, BASE, t0), _persp(CORNER_X, BASE, t1)])
    d.fill_exact(np.array([dado[0], dado[1], base[1], base[0]]), P.cobalt_d)
    line(d, 'lw_dado', dado, w=2.6)
    # window frame: jambs, mullion, transom (bars on the plane)
    def plane_bar(tA, tB, yA, yB, key, col=P.cobalt_d, w=2.4):
        q = np.array([_persp(CORNER_X, yA, tA), _persp(CORNER_X, yA, tB), _persp(CORNER_X, yB, tB),
                      _persp(CORNER_X, yB, tA)])
        quad(d, key, q, col, w=w, jitter=0.3)
    plane_bar(ta - 0.03, ta, top_y, sill_y, 'jamb_a')
    plane_bar(tb, tb + 0.04, top_y, sill_y, 'jamb_b')
    tm = ta + (tb - ta) * 0.3
    plane_bar(tm - 0.012, tm + 0.012, top_y, sill_y, 'mullion')
    yt = top_y + (sill_y - top_y) * 0.25
    plane_bar(ta, tb, yt - 14, yt + 14, 'transom')
    plane_bar(ta - 0.03, tb + 0.04, sill_y - 6, sill_y + 30, 'sill', col=P.cobalt_d)
    d.outline(wall, 'lw', w=3.2, breaks=2, smooth=False)
    # drapes either side of the window, tied back, with a valance
    for k, (tA, tB, tie) in enumerate(((ta - 0.16, ta + 0.04, ta - 0.04), (tb - 0.05, tb + 0.24, tb + 0.12))):
        top_a, top_b = _persp(CORNER_X, top_y - 60, tA), _persp(CORNER_X, top_y - 60, tB)
        tie_p = _persp(CORNER_X, BASE - 700, tie)
        bot_a, bot_b = _persp(CORNER_X, BASE - 20, tA - 0.02), _persp(CORNER_X, BASE - 20, tB + 0.02)
        drape = np.array([top_a, top_b, tie_p + np.array([30, 0]), bot_b, bot_a, tie_p - np.array([30, 0])])
        d.fill(drape, P.cobalt_d, ('drape', k), jitter=0.8)
        d.outline(drape, ('drape', k), w=3.4, breaks=2)
        for j in range(4):
            u = (j + 1) / 5
            pa = top_a + (top_b - top_a) * u
            pb = bot_a + (bot_b - bot_a) * u
            d.ink([pa, tie_p + (pa - tie_p) * 0.05, pb], ('fold', k, j), w=1.8, alpha=0.8, taper=(0.3, 0.5))
        tassel = K.ellipse_pts(tie_p[0], tie_p[1], 26, 16, 0.2, 14)
        d.fill(tassel, P.ochre, ('tassel', k))
        d.outline(tassel, ('tassel', k), w=1.8, breaks=2)
        for j in range(6):
            d.ink([tie_p + np.array([-14 + j * 6, 12]), tie_p + np.array([-16 + j * 6.4, 58])], ('fringe', k, j),
                  w=1.3, color=P.ochre_d, taper=(0.1, 0.6))
    val = np.array([_persp(CORNER_X, top_y - 140, ta - 0.18), _persp(CORNER_X, top_y - 140, tb + 0.26),
                    _persp(CORNER_X, top_y - 20, tb + 0.26), _persp(CORNER_X, top_y + 40, (ta + tb) / 2),
                    _persp(CORNER_X, top_y - 20, ta - 0.18)])
    d.fill(val, P.cobalt_d, 'valance', jitter=0.6)
    d.outline(val, 'valance', w=3.0, breaks=2)
    tex.dash_rows(d, 'valance_fringe', np.array([val[4], val[3], val[2], val[2] + np.array([0, 30]),
                                                 val[3] + np.array([0, 30]), val[4] + np.array([0, 30])]),
                  spacing=7, dash=10, ang=1.57, w=1.2, color=P.ochre, alpha=0.85)


def _right_wall(d):
    wall = np.array([(RIGHT_X, CORNICE), (1500, -2700), (1500, 900), (RIGHT_X, BASE)])
    quad(d, 'rw', wall, P.cobalt, w=3.2)
    for j in range(1, 6):
        t = j / 6
        line(d, ('rw_seam', j), [(RIGHT_X, CORNICE + (BASE - CORNICE) * t), (1500, -2700 + 3600 * t)], w=1.2,
             alpha=0.5)


def _floor_pass(d, c, tag):
    y0, y1 = BASE, 900.0
    d.fill_exact(rect(-1700, y0 - 2, 1700, y1), c['floor'])
    # parquet: boards converging on the vanishing point, with cross joints
    for k in range(-30, 31):
        xb = VP[0] + k * 60.0
        s = (y1 - VP[1]) / (y0 - VP[1])
        line(d, ('board', tag, k), [(xb, y0), (VP[0] + (xb - VP[0]) * s, y1)], w=1.3, alpha=0.7, wobble=0.2)
    r = d.r('joints', tag)
    for k in range(90):
        u = r.uniform(0.05, 1)
        y = y0 + (y1 - y0) * u ** 1.6
        s = (y - VP[1]) / (y0 - VP[1])
        col = r.integers(-30, 30)
        xa = VP[0] + (col * 60.0) * s
        xb = VP[0] + ((col + 1) * 60.0) * s
        line(d, ('joint', tag, k), [(xa, y), (xb, y)], w=1.1, alpha=0.6, taper=(0.1, 0.1))
    line(d, ('floor_edge', tag), [(-1700, y0), (1700, y0)], w=3.2)


def room(d, light):
    # ceiling
    d.fill_exact(rect(-1700, -2800, 1700, CORNICE + 2), P.cobalt_d)
    for k in range(-10, 11):
        xa = VP[0] + k * 120.0
        line(d, ('ceil', k), [(xa, CORNICE), (VP[0] + (xa - VP[0]) * 2.4, -2800)], w=1.1, alpha=0.45)
    _right_wall(d)
    _back_wall_pass(d, COOL, 'c')
    d.begin_clip(_clip_union(WALL_PANES))
    _back_wall_pass(d, WARM, 'c')
    d.end()
    _floor_pass(d, COOL, 'f')
    d.begin_clip(_clip_union(FLOOR_PANES))
    _floor_pass(d, WARM, 'f')
    d.end()
    _bust(d)
    _left_wall(d)


def _clip_union(panes):
    return ''.join(K.poly_d(np.asarray(p, float)) for p in panes)


def _bust(d):
    """A plaster bust of nobody in particular, on a fluted column, in the cool side of the room."""
    cx = 600.0
    col = np.array([(cx - 70, -560), (cx + 70, -560), (cx + 62, BASE + 30), (cx - 62, BASE + 30)])
    quad(d, 'col', col, P.lilac_d, w=3.0)
    for k in range(5):
        x = cx - 44 + k * 22
        line(d, ('flute', k), [(x, -540), (x, BASE + 10)], w=1.3, alpha=0.6)
    quad(d, 'col_cap', rect(cx - 92, -600, cx + 92, -556), P.lilac, w=2.6)
    quad(d, 'col_base', rect(cx - 90, BASE - 10, cx + 90, BASE + 34), P.lilac, w=2.6)
    sh = np.array([(cx - 110, -600), (cx - 80, -690), (cx - 40, -720), (cx + 40, -720), (cx + 80, -690),
                   (cx + 112, -600)])
    d.fill(sh, P.lilac, 'bust_sh')
    d.outline(sh, 'bust_sh', w=3.0, breaks=2)
    head = np.array([(cx - 50, -720), (cx - 64, -800), (cx - 56, -880), (cx - 10, -912), (cx + 40, -900),
                     (cx + 66, -850), (cx + 76, -812), (cx + 60, -800), (cx + 60, -770), (cx + 40, -726)])
    d.fill(head, P.lilac, 'bust_head')
    d.fill(np.array([(cx - 70, -900), (cx - 6, -900), (cx - 20, -700), (cx - 70, -700)]), P.lilac_d, 'bust_shade',
           alpha=0.8, smooth=False)
    d.outline(head, 'bust_head', w=3.0, breaks=2)
    # laurel ticks on the crown
    for k in range(7):
        a = np.pi * (1.1 + 0.11 * k)
        p = (cx + 4 + np.cos(a) * 62, -830 + np.sin(a) * 62)
        d.fine([p, (p[0] + 9, p[1] - 6)], ('laurel', k), w=1.5)
    d.fine([(cx + 40, -820), (cx + 50, -812)], 'bust_eye', w=1.6)


# ======================================================================== desk (front layer)
def _desk_pass(d, c, tag):
    x0, x1, yb, yf, foot = DESK['x0'], DESK['x1'], DESK['back'], DESK['front'], DESK['foot']
    top = np.array([(x0 + 28, yb), (x1 - 28, yb), (x1, yf), (x0, yf)])
    quad(d, ('top', tag), top, c['wood'], w=3.0)
    inlay = np.array([(x0 + 60, yb + 12), (x1 - 60, yb + 12), (x1 - 40, yf - 10), (x0 + 40, yf - 10)])
    d.fill(inlay, c['leather'], ('inlay', tag), jitter=0.3, smooth=False)
    d.outline(inlay, ('inlay_rule', tag), w=1.4, color=P.ochre, breaks=2, smooth=False, gap=0.02)
    edge = np.array([(x0 - 10, yf), (x1 + 10, yf), (x1 + 10, yf + 32), (x0 - 10, yf + 32)])
    quad(d, ('edge', tag), edge, c['wood'], w=3.0)
    tex.scrolls(d, ('edge_scroll', tag), edge, spacing=44 / d.pen, color=c['brass'], w=1.2, alpha=0.8)
    py = yf + 32
    front = rect(x0, py, x1, foot - 30)
    quad(d, ('front', tag), front, c['wood'], w=3.2)
    # three carved panels with medallions, brass corner mounts
    pw = (x1 - x0 - 80) / 3
    for k in range(3):
        px0 = x0 + 20 + k * (pw + 20)
        pan = rect(px0, py + 26, px0 + pw, foot - 60)
        quad(d, ('fpanel', tag, k), pan, c['wood'], w=2.2)
        cxp, cyp = px0 + pw / 2, (py + 26 + foot - 60) / 2
        med = K.ellipse_pts(cxp, cyp, 46, 62, 0, 26)
        d.fill(med, c['brass'], ('fmed', tag, k), alpha=0.9)
        d.outline(med, ('fmed', tag, k), w=2.0, breaks=2)
        d.fill(K.ellipse_pts(cxp, cyp, 26, 38, 0, 20), c['wood'], ('fmed_in', tag, k))
        for j in range(8):
            a = 2 * np.pi * j / 8
            d.fine([(cxp + np.cos(a) * 30, cyp + np.sin(a) * 44), (cxp + np.cos(a) * 42, cyp + np.sin(a) * 58)],
                   ('fmed_ray', tag, k, j), w=1.1)
    for k, (mx, my) in enumerate(((x0 + 6, py + 6), (x1 - 6, py + 6), (x0 + 6, foot - 36), (x1 - 6, foot - 36))):
        m = K.ellipse_pts(mx, my, 16, 16, 0, 12)
        d.fill(m, c['brass'], ('mount', tag, k))
        d.outline(m, ('mount', tag, k), w=1.6, breaks=2)
    for k, fx in enumerate((x0 + 30, x1 - 30)):
        paw = np.array([(fx - 32, foot - 34), (fx + 32, foot - 34), (fx + 40, foot - 4), (fx + 20, foot + 6),
                        (fx - 20, foot + 6), (fx - 40, foot - 4)])
        quad(d, ('paw', tag, k), paw, c['brass'], w=2.4)
        for j in range(3):
            d.fine([(fx - 18 + j * 18, foot - 6), (fx - 18 + j * 18, foot + 4)], ('toe', tag, k, j), w=1.2)


def _desk_props(d):
    yb, yf = DESK['back'], DESK['front']
    # big map on the left, cool paper with a lit part (two tones)
    mp = np.array([(-262, yb + 4), (-10, yb - 8), (8, yf - 6), (-276, yf + 2)])
    d.fill(mp, P.lilac_d, 'map', jitter=0.4, smooth=False)
    d.begin_clip(DESK_PATCH, 'map_patch', jitter=0.0, smooth=False)
    d.fill(mp, P.cream, 'map', jitter=0.4, smooth=False)
    d.end()
    d.outline(mp, 'map', w=2.0, breaks=2, smooth=False)
    line(d, 'map_c1', [(-240, yb + 30), (-200, yb + 22), (-170, yb + 40), (-130, yb + 30), (-80, yb + 46)], w=1.2)
    line(d, 'map_c2', [(-200, yf - 22), (-150, yf - 36), (-100, yf - 26), (-40, yf - 40)], w=1.2)
    isl = np.array([(-150, yb + 52), (-120, yb + 46), (-104, yb + 60), (-126, yb + 72), (-152, yb + 66)])
    d.fill(isl, P.ochre_l, 'map_island', jitter=0.3)
    d.outline(isl, 'map_island', w=1.3, breaks=1)
    # the decision: a cream sheet with lines of script and an empty place for the stamp
    sx, sy = SPOTS['stamp']
    doc = np.array([(sx - 92, sy - 40), (sx + 84, sy - 46), (sx + 96, sy + 34), (sx - 98, sy + 40)])
    d.fill(doc, P.cream, 'doc', jitter=0.3, smooth=False)
    d.outline(doc, 'doc', w=2.0, breaks=2, smooth=False)
    r = d.r('script')
    for k in range(5):
        y = sy - 30 + k * 11
        x = sx - 80
        while x < sx + 70:
            L = r.uniform(10, 26)
            d.fine([(x, y), (x + L * 0.5, y - 2), (x + L, y)], ('script', k, x), w=1.0, alpha=0.7)
            x += L + r.uniform(4, 8)
    # stack of documents, back right; inkwell and quill in bronze
    for k in range(4):
        st = np.array([(236 + k * 2, yb - 10 - k * 7), (338 + k * 2, yb - 14 - k * 7), (344 + k * 2, yb + 24 - k * 7),
                       (232 + k * 2, yb + 28 - k * 7)])
        quad(d, ('stack', k), st, P.cream if k % 2 else P.lilac_d, w=1.6)
    iw = np.array([(150, yb - 16), (196, yb - 16), (204, yb + 20), (142, yb + 20)])
    quad(d, 'inkwell', iw, P.ochre_d, w=2.0)
    d.fill(K.ellipse_pts(173, yb - 16, 24, 6, 0, 14), P.ink, 'ink_top')
    line(d, 'quill', [(176, yb - 18), (150, yb - 110), (138, yb - 170)], w=2.0)
    vane = np.array([(152, yb - 80), (132, yb - 140), (130, yb - 190), (148, yb - 150), (160, yb - 100)])
    d.fill(vane, P.cream, 'vane', jitter=0.5)
    d.outline(vane, 'vane', w=1.6, breaks=2)


def desk(d, light):
    _desk_pass(d, COOL, 'd')
    d.begin_clip(DESK_PATCH, 'desk_patch', jitter=0.0, smooth=False)
    _desk_pass(d, WARM, 'd')
    d.end()
    _desk_props(d)


# ======================================================================== foreground drape (depth 1.4)
def fore(d, light):
    dr = np.array([(540, -2900), (1500, -2900), (1500, 1300), (600, 1300), (540, 400), (470, -400), (500, -1600)])
    d.fill(dr, P.cobalt_dd, 'fdrape', jitter=1.0)
    d.outline(dr, 'fdrape', w=4.2, breaks=2)
    for k in range(5):
        x = 600 + k * 150
        d.ink([(x, -2800), (x - 40 + k * 6, -700), (x + 30, 1200)], ('ffold', k), w=2.2, alpha=0.8, taper=(0.2, 0.5))
    tassel = K.ellipse_pts(500, -420, 34, 22, 0.3, 16)
    d.fill(tassel, P.ochre, 'ftassel')
    d.outline(tassel, 'ftassel', w=2.2, breaks=2)
    for j in range(8):
        d.ink([(482 + j * 6, -402), (476 + j * 7, -330)], ('ffringe', j), w=1.6, color=P.ochre_d, taper=(0.1, 0.6))


LAYERS = [
    dict(name='outside', depth=0.2, box=(-1700, -2800, 400, 900), draw=outside),
    dict(name='room', depth=1.0, box=(-1700, -2800, 1500, 900), draw=room),
    dict(name='desk', depth=1.0, box=(-330, -720, 440, 140), draw=desk, front=True),
    dict(name='fore', depth=1.4, box=(400, -2900, 1500, 1300), draw=fore, front=True),
]
