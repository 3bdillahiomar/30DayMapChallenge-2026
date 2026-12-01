"""#30DayMapChallenge 2026 | Day 16: Collaborative map | The people who mapped Africa's big cities. Version 2 (version 1 plus Hargeisa; v1's files are kept unchanged).

OpenStreetMap is a map made by strangers. For each African city of a million or more (49 of them once neighbours within 40 km are counted as one; v2 adds Hargeisa, named as an addition on the map), a circle shows how many different mappers (OpenStreetMap
accounts) ever edited a building or a road within 20 km of the city's point, circle area in proportion; beside it ten small bars show how many mappers were active in each year from 2016 to 2025. Each city's
bars are scaled to its own busiest year, which is drawn in orange, so the bars show the shape of its history (steady, or a burst of people at once) and the circle shows its size. Where a city's busiest year
stands out (at least 50 mappers and at least 2.5 times the median of its other years) the year is written under the bars.
Fifteen cities lie along the Gulf of Guinea coast, too close to label beside their circles at the scale of the continent. They are labelled in an enlarged inset of that coast, in the empty Atlantic
(the circles stay on the main map, inside a dashed frame that is joined to the inset). Everywhere, a label is moved off its city when neighbours crowd it and joined to it by a thin line (see place_blocks).
No mapper is named and no statistic is printed except the number beside each city; the full table is written next to the picture.

Reads data/ (made by the earlier scripts): base.npz, mappers.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Africa_Mappers_Day16_Collaborative_v2.png, Africa_Mappers_By_City_v2.csv and Africa_Mappers_Key_numbers_v2.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
"""
import csv, json, math, os, textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.patches import Circle, Rectangle
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Africa_Mappers_Day16_Collaborative_v2'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', paper='#FBF8F1', terra='#C05436')
LAND, BORDER, YEARS = '#E3DAC6', '#B7AD97', list(range(2016, 2026))
INK = PAL['ink']
GULF = {'Abidjan', 'Kumasi', 'Accra', 'Lome', 'Lagos', 'Ibadan', 'Benin City', 'Ikare', 'Port Harcourt', 'Abuja', 'Kaduna', 'Kano', 'Douala', 'Yaounde', 'Ouagadougou'}   # labelled in the inset
ZOOM = 1.8                                                                                           # the inset is drawn 1.8 times larger than the main map

z = np.load(DATA / 'base.npz'); city_xy = z['city_xy']; ids = [str(i) for i in z['city_id']]
mj = json.loads((DATA / 'mappers.json').read_text(encoding='utf-8')); rows = mj['cities']
assert [r['id'] for r in rows] == ids, 'the cities in base.npz and mappers.json differ'
assert GULF <= {r['city'] for r in rows}
xy = {r['id']: tuple(float(v) for v in city_xy[i]) for i, r in enumerate(rows)}                      # LAEA metres

# ---------------------------------------------------------------- frame: the map window between the title band and the source band; Africa centred
PW, PH = 12.0, 14.0
TOP, BOT = 0.105, 1.36
WIN_T = PH * (1 - TOP); WIN_H = WIN_T - BOT
S_KM = 790.0                                                                                         # kilometres a page inch stands for on the main map
ex = z['extent']; CX, CY = (ex[0] + ex[1]) / 2, (ex[2] + ex[3]) / 2
to_pg = lambda x, y: (PW / 2 + (x - CX) / 1000.0 / S_KM, BOT + WIN_H / 2 + (y - CY) / 1000.0 / S_KM)
XL, YL = (CX - PW / 2 * S_KM * 1000, CX + PW / 2 * S_KM * 1000), (CY - WIN_H / 2 * S_KM * 1000, CY + WIN_H / 2 * S_KM * 1000)
assert ex[0] > XL[0] and ex[1] < XL[1] and ex[2] > YL[0] and ex[3] < YL[1], 'Africa does not fit the window'

seg = lambda a, off, keep=None: [a[off[i]:off[i + 1]] for i in range(len(off) - 1) if keep is None or keep[i]]
land_rings = seg(z['land_xy'], z['land_off']); bc = z['border_class']
def draw_base(a, scale=1.0):
    a.add_collection(PolyCollection(land_rings, facecolors=LAND, edgecolors='none', zorder=2))
    a.add_collection(PolyCollection(seg(z['lake_xy'], z['lake_off']), facecolors=PAL['bg'], edgecolors='none', zorder=3))
    a.add_collection(LineCollection(seg(z['border_xy'], z['border_off'], bc == 0), colors=BORDER, linewidths=0.4 * scale, zorder=4))
    a.add_collection(LineCollection(seg(z['border_xy'], z['border_off'], bc > 0), colors=BORDER, linewidths=0.45 * scale, linestyles=[(0, (3.0, 2.2))], zorder=4))
    a.add_collection(LineCollection(seg(z['coast_xy'], z['coast_off']), colors=INK, linewidths=0.4 * scale, capstyle='round', joinstyle='round', zorder=5))

plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
ax = fig.add_axes([0, BOT / PH, 1, WIN_H / PH]); ax.set_axis_off(); ax.set_xlim(*XL); ax.set_ylim(*YL); ax.set_aspect('equal', adjustable='box'); draw_base(ax)

# ---------------------------------------------------------------- the inset: where it is, and which part of the main map it enlarges
gx = [xy[r['id']] for r in rows if r['city'] in GULF]
IX0, IX1 = min(p[0] for p in gx) - 200e3, max(p[0] for p in gx) + 200e3; IY0, IY1 = min(p[1] for p in gx) - 300e3, max(p[1] for p in gx) + 150e3     # the enlarged region, LAEA metres
assert not any(IX0 < xy[r['id']][0] < IX1 and IY0 < xy[r['id']][1] < IY1 for r in rows if r['city'] not in GULF), 'a city outside the list lies inside the enlarged region'
KM_IN = S_KM / ZOOM; IW, IH = (IX1 - IX0) / 1000 / KM_IN, (IY1 - IY0) / 1000 / KM_IN
INX, INY = 0.30, BOT + 2.13                                                                           # lower left corner of the inset on the page, inches (above the legend)
iax = fig.add_axes([INX / PW, INY / PH, IW / PW, IH / PH]); iax.set_xlim(IX0, IX1); iax.set_ylim(IY0, IY1); iax.set_aspect('equal', adjustable='box'); iax.set_facecolor(PAL['bg'])
iax.set_xticks([]); iax.set_yticks([])
for sp in iax.spines.values(): sp.set_color(INK); sp.set_linewidth(0.7)
draw_base(iax, 1.0)
to_in = lambda x, y: (INX + (x - IX0) / 1000 / KM_IN, INY + (y - IY0) / 1000 / KM_IN)
bx0, by0 = to_pg(IX0, IY0); bx1, by1 = to_pg(IX1, IY1)                                                # the same region on the main map

pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
def rect(x, y, w, h, fc, ec=None, lw=0.9, zo=2):
    pg.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec if ec else 'none', lw=lw, zorder=zo))

# ---------------------------------------------------------------- circles and blocks (name, number, ten bars)
n_max = max(r['mappers_ever'] for r in rows); R_MAX, R_MIN = 0.30, 0.028
rad = {r['id']: max(R_MIN, R_MAX * math.sqrt(r['mappers_ever'] / n_max)) for r in rows}
pos_main = {r['id']: to_pg(*xy[r['id']]) for r in rows}; pos_in = {r['id']: to_in(*xy[r['id']]) for r in rows if r['city'] in GULF}
FS_NAME, FS_NUM, FS_YEAR = 6.9, 6.4, 5.6
BAR_W, BAR_GAP, BAR_H, TXT_H, YEAR_H, PAD = 0.043, 0.011, 0.21, 0.115, 0.095, 0.02
BARS_W = 10 * BAR_W + 9 * BAR_GAP
MDPI = 300                                                                                           # the texts are measured at a fixed resolution so that the layout is the same at every output size
mfig = plt.figure(figsize=(PW, PH), dpi=MDPI); mpg = mfig.add_axes([0, 0, 1, 1]); meas = {}
for r in rows:
    meas[r['id']] = (mpg.text(0, 0, r['city'], fontsize=FS_NAME, fontweight='bold'), mpg.text(0, 0, f"{r['mappers_ever']:,}", fontsize=FS_NUM))
mfig.canvas.draw(); mrnd = mfig.canvas.get_renderer(); blk = {}
for r in rows:
    a, b = meas[r['id']]; wn, wc = a.get_window_extent(mrnd).width / MDPI, b.get_window_extent(mrnd).width / MDPI
    blk[r['id']] = dict(w=max(wn + 0.05 + wc, BARS_W) + 2 * PAD, h=TXT_H + 0.025 + BAR_H + (YEAR_H if r['wave'] else 0) + 2 * PAD, wn=wn)
plt.close(mfig)

LEG = (0.30, BOT + 0.18, 3.55, 1.62)                                                                 # legend: x, y, width, height (south-west sea)
SCALE_KM = 1000.0; SB = SCALE_KM / S_KM; SCX, SCY = PW - 0.55 - SB, BOT + 0.28                         # scale bar (south-east sea)
INSET_BOX = (INX - 0.05, INY - 0.36, IW + 0.1, IH + 0.41)                                             # the inset with its caption and scale bar below it
BRACKET = (bx0 - 0.06, by0 - 0.06, bx1 - bx0 + 0.12, by1 - by0 + 0.12)                                # the enlarged region on the main map: no label may sit on it
KEEP_MAIN = [LEG, (SCX - 0.15, SCY - 0.15, SB + 0.3, 0.6), INSET_BOX, BRACKET]
KEEP_IN = []
WIN_MAIN = (0.12, BOT + 0.08, PW - 0.12, WIN_T - 0.08); WIN_IN = (INX + 0.05, INY + 0.05, INX + IW - 0.05, INY + IH - 0.05)

def circ_rect(cx, cy, r, x, y, w, h):
    nx, ny = min(max(cx, x), x + w), min(max(cy, y), y + h)
    return (cx - nx) ** 2 + (cy - ny) ** 2 < r * r
def rect_rect(a, b, m=0.0):
    return not (a[0] + a[2] + m <= b[0] or b[0] + b[2] + m <= a[0] or a[1] + a[3] + m <= b[1] or b[1] + b[3] + m <= a[1])
def seg_rect(p, q, rc, m=0.0):
    """Does the segment p-q cross the rectangle rc (x, y, w, h), grown by m? (Liang-Barsky)"""
    x0, y0, x1, y1 = rc[0] - m, rc[1] - m, rc[0] + rc[2] + m, rc[1] + rc[3] + m; dx, dy = q[0] - p[0], q[1] - p[1]; t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, p[0] - x0), (dx, x1 - p[0]), (-dy, p[1] - y0), (dy, y1 - p[1])):
        if pp == 0:
            if qq < 0: return False
        else:
            t = qq / pp
            if pp < 0: t0 = max(t0, t)
            else: t1 = min(t1, t)
            if t0 > t1: return False
    return True
def seg_seg(a, b, c, d):
    o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0
def seg_circle(a, b, c, r):
    dx, dy = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dy * dy
    t = max(0.0, min(1.0, ((c[0] - a[0]) * dx + (c[1] - a[1]) * dy) / L2)) if L2 else 0.0
    return math.hypot(a[0] + t * dx - c[0], a[1] + t * dy - c[1]) < r
def leader_of(i, cand, pos):
    cx, cy = pos[i]; x, y, w, h = cand; nx, ny = min(max(cx, x), x + w), min(max(cy, y), y + h); dist = math.hypot(nx - cx, ny - cy)
    if dist <= rad[i] + 0.035: return None                                                          # the block touches the circle: no line
    return ((cx + (nx - cx) / dist * rad[i], cy + (ny - cy) / dist * rad[i]), (nx, ny))
def place_once(group, pos, win, keep, order):
    """Place the blocks one city at a time in the given order. For each: among 16 directions at eight distances, the free spot with the lowest cost. A spot is free when it is inside the window win, clear of the
    keep-out rectangles, of every circle of the group and of every placed block. Cost = how far the block is from its circle, plus a heavy price for a line that would cross another block and a smaller one for
    crossing another line or another circle. Returns None if some city finds no free spot."""
    placed, leads, total = {}, {}, 0.0; g = {r['id'] for r in group}
    for r in order:
        i = r['id']; cx, cy = pos[i]; b = blk[i]; best = None
        for d in (0.03, 0.2, 0.4, 0.65, 0.95, 1.3, 1.7, 2.2):
            for k in range(24):
                th = math.radians(15.0 * k); ax_, ay_ = cx + (rad[i] + d) * math.cos(th), cy + (rad[i] + d) * math.sin(th)
                x, y = ax_ - b['w'] / 2 + math.cos(th) * b['w'] / 2, ay_ - b['h'] / 2 + math.sin(th) * b['h'] / 2
                cand = (x, y, b['w'], b['h'])
                if x < win[0] or x + b['w'] > win[2] or y < win[1] or y + b['h'] > win[3]: continue
                if any(rect_rect(cand, kp, 0.04) for kp in keep): continue
                if any(circ_rect(pos[j][0], pos[j][1], rad[j] + 0.02, *cand) for j in g): continue
                if any(rect_rect(cand, q, 0.035) for q in placed.values()): continue
                ld = leader_of(i, cand, pos)
                cost = math.hypot(x + b['w'] / 2 - cx, y + b['h'] / 2 - cy) + 0.06 * d
                cost += 20.0 * sum(1 for l2 in leads.values() if l2 and seg_rect(*l2, cand, 0.01))                    # an earlier line would run through this block
                if ld:
                    cost += 20.0 * sum(1 for q in placed.values() if seg_rect(*ld, q, 0.01)) + 0.8 * sum(1 for l2 in leads.values() if l2 and seg_seg(*ld, *l2)) + 2.0 * sum(1 for j in g if j != i and seg_circle(*ld, pos[j], rad[j]))
                if best is None or cost < best[0]: best = (cost, cand, ld)
        if best is None: return None
        placed[i], leads[i] = best[1], best[2]; total += best[0]
    return placed, leads, total
def place_blocks(group, pos, win, keep, trials):
    """Try the order 'most crowded first' (most other circles within 0.9 in, then the biggest circle), then 'nearest the window edge first', then `trials` shuffled orders (a fixed random seed, so the result is the
    same every time); keep the layout with the lowest total cost."""
    import random
    g = {r['id'] for r in group}
    crowd = {i: sum(1 for j in g if j != i and math.hypot(pos[i][0] - pos[j][0], pos[i][1] - pos[j][1]) < 0.9) for i in g}
    edge = {r['id']: min(pos[r['id']][0] - win[0], win[2] - pos[r['id']][0], pos[r['id']][1] - win[1], win[3] - pos[r['id']][1]) for r in group}
    orders = [sorted(group, key=lambda r: (-crowd[r['id']], -r['mappers_ever'])), sorted(group, key=lambda r: edge[r['id']])]
    rnd = random.Random(16)
    for _ in range(trials):
        o = list(group); rnd.shuffle(o); orders.append(o)
    best = None
    for o in orders:
        res = place_once(group, pos, win, keep, o)
        if res and (best is None or res[2] < best[2]): best = res
    assert best is not None, 'no order of the cities leaves room for every block'
    return best[0], best[1]
main_rows = [r for r in rows if r['city'] not in GULF]; gulf_rows = [r for r in rows if r['city'] in GULF]
P, LEAD = place_blocks(main_rows, pos_main, WIN_MAIN, KEEP_MAIN, 150)
Pg, LEADg = place_blocks(gulf_rows, pos_in, WIN_IN, KEEP_IN, 400)
# an independent pass over the finished layout: inside the window, clear of the keep-out rectangles, of every circle and of every other block; lines counted
def verify(group, pos, Pm, Ld, win, keep, circles):
    for r1 in group:
        x, y, w, h = Pm[r1['id']]
        assert win[0] <= x and x + w <= win[2] and win[1] <= y and y + h <= win[3], r1['city']
        assert not any(rect_rect((x, y, w, h), kp) for kp in keep), r1['city']
        assert not any(circ_rect(pos[j][0], pos[j][1], rad[j], x, y, w, h) for j in circles), r1['city']
        assert not any(rect_rect((x, y, w, h), Pm[r2['id']]) for r2 in group if r2['id'] != r1['id']), r1['city']
    through = sum(1 for r1 in group if Ld[r1['id']] for r2 in group if r2['id'] != r1['id'] and seg_rect(*Ld[r1['id']], Pm[r2['id']], 0.0))
    cross = sum(1 for a_ in group for b_ in group if a_['id'] < b_['id'] and Ld[a_['id']] and Ld[b_['id']] and seg_seg(*Ld[a_['id']], *Ld[b_['id']]))
    over_l = [(r1['city'], next(r['city'] for r in rows if r['id'] == j)) for r1 in group if Ld[r1['id']] for j in circles if j != r1['id'] and seg_circle(*Ld[r1['id']], pos[j], rad[j])]
    over = len(over_l)
    if over_l: print('line across another circle:', over_l)
    return through, cross, over
vm = verify(main_rows, pos_main, P, LEAD, WIN_MAIN, KEEP_MAIN, [r['id'] for r in rows])
vg = verify(gulf_rows, pos_in, Pg, LEADg, WIN_IN, KEEP_IN, [r['id'] for r in gulf_rows])
print(f'main map: {sum(1 for v in LEAD.values() if v)} lines, through another block {vm[0]}, crossing lines {vm[1]}, across another circle {vm[2]}; inset: {sum(1 for v in LEADg.values() if v)} lines, through another block {vg[0]}, crossing lines {vg[1]}, across another circle {vg[2]}')

def draw_circle(i, pos):
    pg.add_patch(Circle(pos[i], rad[i], fc=PAL['teal'], ec=PAL['teal'], lw=0.5, alpha=0.5, zorder=6))
def draw_block(r, pos, Pm, Ld):
    i = r['id']; cx, cy = pos[i]; x, y, w, h = Pm[i]
    if Ld[i]:                                                                                       # a thin line from the circle's edge to the block
        (lx0, ly0), (lx1, ly1) = Ld[i]; pg.plot([lx0, lx1], [ly0, ly1], color=INK, lw=0.4, alpha=0.7, zorder=7, solid_capstyle='round')
    pg.add_patch(Circle((cx, cy), 0.014, fc=INK, ec='none', zorder=8))
    rect(x, y, w, h, PAL['band'], ec=PAL['rule'], lw=0.5, zo=7)
    top = y + h - PAD
    T(x + PAD, top - TXT_H / 2 + 0.005, r['city'], fontsize=FS_NAME, fontweight='bold', zorder=9)
    T(x + PAD + blk[i]['wn'] + 0.05, top - TXT_H / 2 + 0.005, f"{r['mappers_ever']:,}", fontsize=FS_NUM, color=PAL['muted'], zorder=9)
    base = y + PAD + (YEAR_H if r['wave'] else 0); per = r['mappers_per_year_2016_2025']; peak = max(per); pk = per.index(peak)
    for k, v in enumerate(per):
        rect(x + PAD + k * (BAR_W + BAR_GAP), base, BAR_W, max(0.008, BAR_H * v / peak), PAL['terra'] if k == pk else PAL['teal'], zo=9)
    pg.plot([x + PAD, x + PAD + BARS_W], [base, base], color=INK, lw=0.4, zorder=9)
    if r['wave']:
        T(x + PAD + pk * (BAR_W + BAR_GAP) + BAR_W / 2, base - 0.045, str(YEARS[pk]), fontsize=FS_YEAR, color=PAL['terra'], fontweight='bold', ha='center', zorder=9)
for r in sorted(rows, key=lambda r: -r['mappers_ever']):                                             # main map: big circles first, small ones on top
    draw_circle(r['id'], pos_main)
for r in main_rows:
    draw_block(r, pos_main, P, LEAD)
for r in sorted(gulf_rows, key=lambda r: -r['mappers_ever']):                                        # inset
    draw_circle(r['id'], pos_in)
for r in gulf_rows:
    draw_block(r, pos_in, Pg, LEADg)
for r in gulf_rows:                                                                                  # on the main map the Gulf of Guinea circles keep a small dot at the city point
    pg.add_patch(Circle(pos_main[r['id']], 0.014, fc=INK, ec='none', zorder=8))
pg.add_patch(Rectangle((bx0, by0), bx1 - bx0, by1 - by0, fc='none', ec=INK, lw=0.7, ls=(0, (4, 2.5)), zorder=8))
for (px_, py_), (qx_, qy_) in (((bx0, by0), (INX, INY + IH)), ((bx1, by0), (INX + IW, INY + IH))):
    pg.plot([px_, qx_], [py_, qy_], color=INK, lw=0.5, alpha=0.55, zorder=7)
T(INX + 0.02, INY - 0.16, 'THE GULF OF GUINEA COAST, ENLARGED', fontsize=7.4, fontweight='bold', color=PAL['teal'])
ISB = 500.0 / KM_IN; isx, isy = INX + IW - 0.04 - ISB, INY - 0.16                                     # the inset's scale bar sits on its caption line, below the frame
pg.plot([isx, isx + ISB], [isy, isy], color=INK, lw=1.6, solid_capstyle='butt', zorder=9)
for xx in (isx, isx + ISB): pg.plot([xx, xx], [isy - 0.05, isy + 0.05], color=INK, lw=1.0, zorder=9)
T(isx - 0.07, isy, '500 km', fontsize=7.2, ha='right')

# ---------------------------------------------------------------- legend (south-west sea) and scale bar (south-east sea)
lx, ly, lw_, lh_ = LEG
rect(lx, ly, lw_, lh_, PAL['band'], ec=PAL['rule'], lw=0.6, zo=7)
T(lx + 0.15, ly + lh_ - 0.17, 'HOW TO READ IT', fontsize=8.0, fontweight='bold', color=PAL['teal'])
rr1, rr2 = R_MAX * math.sqrt(2500 / n_max), R_MAX * math.sqrt(500 / n_max); cy0 = ly + lh_ - 0.17 - 0.12 - rr1 - 0.06
pg.add_patch(Circle((lx + 0.15 + rr1, cy0), rr1, fc=PAL['teal'], ec=PAL['teal'], lw=0.5, alpha=0.5, zorder=8)); pg.add_patch(Circle((lx + 0.15 + 2 * rr1 + 0.2 + rr2, cy0 - rr1 + rr2), rr2, fc=PAL['teal'], ec=PAL['teal'], lw=0.5, alpha=0.5, zorder=8))
T(lx + 0.15 + 2 * rr1 + 0.2 + 2 * rr2 + 0.12, cy0 + 0.05, '2,500 and 500 mappers', fontsize=7.4)
T(lx + 0.15 + 2 * rr1 + 0.2 + 2 * rr2 + 0.12, cy0 - 0.14, 'circle area = mappers who ever', fontsize=6.9, color=PAL['muted'])
T(lx + 0.15 + 2 * rr1 + 0.2 + 2 * rr2 + 0.12, cy0 - 0.27, 'edited a building or a road', fontsize=6.9, color=PAL['muted'])
by = cy0 - rr1 - 0.46; ex_per = [3, 4, 3, 5, 4, 14, 6, 4, 5, 4]
for k, v in enumerate(ex_per):
    rect(lx + 0.15 + k * (BAR_W + BAR_GAP), by, BAR_W, 0.3 * v / 14, PAL['terra'] if k == 5 else PAL['teal'], zo=9)
pg.plot([lx + 0.15, lx + 0.15 + BARS_W], [by, by], color=INK, lw=0.4, zorder=9)
T(lx + 0.15, by - 0.1, '2016', fontsize=6.2, color=PAL['muted']); T(lx + 0.15 + BARS_W, by - 0.1, '2025', fontsize=6.2, color=PAL['muted'], ha='right')
for k, line in enumerate(('one bar a year: mappers active that year;', 'the orange bar is the busiest year.', 'Each city has its own scale.')):
    T(lx + 0.15 + BARS_W + 0.15, by + 0.26 - 0.15 * k, line, fontsize=6.9, color=PAL['muted'] if k else INK)
pg.plot([SCX, SCX + SB], [SCY, SCY], color=INK, lw=2.0, solid_capstyle='butt', zorder=9)
for xx in (SCX, SCX + SB): pg.plot([xx, xx], [SCY - 0.06, SCY + 0.06], color=INK, lw=1.1, zorder=9)
T(SCX + SB / 2, SCY + 0.17, f'{SCALE_KM:,.0f} km', fontsize=8.6, ha='center')

# the legend, the scale bar and the inset must lie over sea: no point of a grid laid over any of them may fall inside a land ring (checked in page inches)
land_pg = [MPath(np.column_stack(to_pg(a[:, 0].astype(float), a[:, 1].astype(float)))) for a in land_rings]
over_land = lambda x, y: any(pth.contains_point((x, y)) for pth in land_pg)
for name, (x, y, w, h) in (('legend', LEG), ('scale bar', (SCX - 0.1, SCY - 0.1, SB + 0.2, 0.45)), ('inset', (INX, INY - 0.3, IW, IH + 0.2))):
    assert not any(over_land(px, py) for px in np.linspace(x, x + w, 25) for py in np.linspace(y, y + h, 15)), f'the {name} is over land on the main map'

# ---------------------------------------------------------------- title band and source band
rect(0, WIN_T, PW, PH - WIN_T, PAL['band'], zo=12); pg.plot([0, PW], [WIN_T] * 2, color=PAL['rule'], lw=1.0, zorder=13)
T(PW / 2, PH * (1 - 0.0286), '#30DAYMAPCHALLENGE 2026  ·  DAY 16  ·  COLLABORATIVE MAP', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
title = '   '.join(' '.join(w) for w in "THE PEOPLE WHO MAPPED AFRICA'S BIG CITIES".split())
t_title = T(PW / 2, 13.13, title, ha='center', fontsize=17.5, fontweight='bold', zorder=13)
big_rows, extra_rows = [r for r in rows if not r['extra']], [r for r in rows if r['extra']]
extra_names = ' and '.join(r['city'] for r in extra_rows)
t_sub = T(PW / 2, 12.78, f"{len(big_rows)} African cities of a million or more{', and ' + extra_names if extra_rows else ''}: the OpenStreetMap mappers of each, and how many were active every year, 2016 to 2025.", ha='center', fontsize=10.2, color=PAL['muted'], zorder=13)
rect(0, 0, PW, BOT, PAL['band'], zo=12); pg.plot([0, PW], [BOT] * 2, color=PAL['rule'], lw=1.0, zorder=13)
merged = '; '.join(f"{r['city']} with {', '.join(r['merged_in'])}" for r in rows if r['merged_in'])
SOURCES = (('Mappers', "OpenStreetMap, counted with the ohsome API (HeiGIT): accounts that edited a building or a road within 20 km of each city's point, 2007 to 2025. An account is not always one person, "
                       "and imports count. © OpenStreetMap contributors (ODbL)."),
           ('Cities, base', f"Natural Earth 1:10m. Cities of a million or more{', plus ' + ', '.join(f"{r['city']} (Natural Earth: {r['pop_max']:,})" for r in extra_rows) if extra_rows else ''}; those within 40 km count as one ({merged}). Coast, borders, lakes: Natural Earth."))
T(0.63, BOT - 0.2, 'SOURCES', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
yy = BOT - 0.43
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.8, fontweight='bold', zorder=13)
    for line in textwrap.wrap(txt_, 135):
        T(1.75, yy, line, fontsize=8.8, color=PAL['muted'], zorder=13); last = yy; yy -= 0.19
    yy -= 0.07
assert last > 0.1, last
fig.canvas.draw()
for tx in (t_title, t_sub):
    bb = tx.get_window_extent(fig.canvas.get_renderer())
    assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4, (tx.get_text()[:30], bb.x0 / DPI, bb.x1 / DPI)
fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)

# ---------------------------------------------------------------- tables
head = ['id', 'city', 'country', 'adm0_a3', 'natural_earth_pop_max', 'lat', 'lon', 'mappers_ever'] + [f'active_{y}' for y in YEARS] + ['busiest_year', 'busiest_year_mappers', 'median_of_other_years', 'wave', 'buildings_2026', 'buildings_per_mapper', 'merged_in', 'added_below_the_million_cutoff']
with open(OUTPUT / 'Africa_Mappers_By_City_v2.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(head)
    for r in sorted(rows, key=lambda r: -r['mappers_ever']):
        w.writerow([r['id'], r['city'], r['country'], r['adm0_a3'], r['pop_max'], r['lat'], r['lon'], r['mappers_ever']] + r['mappers_per_year_2016_2025'] + [r['busiest_year'], r['busiest_year_mappers'], r['median_of_other_years'], r['wave'], r['buildings_2026'], r['buildings_per_mapper'], '; '.join(r['merged_in']), r['extra']])
(OUTPUT / 'Africa_Mappers_Key_numbers_v2.json').write_text(json.dumps(dict(
    cities=len(rows), cities_of_a_million_or_more=len(big_rows), extra_cities=[{'city': r['city'], 'natural_earth_pop_max': r['pop_max'], 'mappers_ever': r['mappers_ever']} for r in extra_rows], km_per_inch_main=S_KM, km_per_inch_inset=round(KM_IN, 2), inset_cities=sorted(GULF), circle_radius_in_for_the_largest=R_MAX, largest=max(rows, key=lambda r: r['mappers_ever'])['city'],
    waves=[[r['city'], r['busiest_year'], r['busiest_year_mappers']] for r in rows if r['wave']], merged={r['city']: r['merged_in'] for r in rows if r['merged_in']}, service=mj['service'],
    lines_through_another_block={'main': vm[0], 'inset': vg[0]}, lines_crossing_lines={'main': vm[1], 'inset': vg[1]}, lines_across_another_circle={'main': vm[2], 'inset': vg[2]},
    block_positions_in={r['city']: [round(v, 3) for v in (P.get(r['id']) or Pg[r['id']])] for r in rows}), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
