"""#30DayMapChallenge 2026 | Day 9: Urban-rural | Villages follow the road. Version 2: version 1 with the village in the zoom named.

The corridor between Hargeisa and Berbera (a strip 50 km wide along the line joining the two city centres), drawn turned so that it runs left to right: north is up and to the right. Every dot is a Google Open Buildings footprint outside the two cities: teal if it stands within 400 m of
a main road (a 5-minute walk at 80 m a minute, in a straight line), ochre if it is within 400 m of another road or track but not of a main road, terracotta if it is further from every road; the two cities are
stone-coloured and are not counted. OpenStreetMap main roads (trunk, primary, secondary, tertiary)
are the navy lines, the thin grey-brown lines are the other roads and tracks that join places, and the pale ribbon along a main road marks 400 m either side. Streets inside villages and towns are not drawn or counted
as roads (mappers draw them where the buildings already are). A zoom shows one stretch of the road. The numbers compare the share of buildings within 400 m of a main road with the share of the land within 400 m of one.

Reads data/ (made by prepare_data.py): corridor.npz and prepare_log.json. No downloads. Needs only numpy and matplotlib.
Also reads data/village_label.json (made by name_village.py): the name of the big village in the zoom, taken from GeoNames by position.
Writes outputs/Road_Villages_Day09_UrbanRural_v2.png and Road_Villages_Key_numbers_v2.json; stops if the numbers or the two CSVs of version 1 differ. The files of version 1 are not touched.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
The colours are the light palette of Day 7 and Day 8 version 2 (read from two sample maps a friend sent).
"""
import csv, io, json, math, os, textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Circle, Polygon, Rectangle
from matplotlib import patheffects as pe

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Road_Villages_Day09_UrbanRural_v2'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
DAY, PROMPT = '09', 'URBAN-RURAL'
# light palette read from two sample maps: page cream FBF8F1, land cream F0E9DF, navy ink 182A36, ochre C68A0C, teal 1E788A, terracotta C05436, stone C6C3B4, grey-brown 96907E.
# 'muted' is the sample's grey-brown made darker so small notes reach a contrast of 4.8:1 on the land cream and 5.5:1 on the page cream.
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', amber='#C68A0C', terra='#C05436', stone='#C6C3B4', brown='#96907E', ribbon='#CFE0E3')
INK = PAL['ink']
NEAR_M = 400.0                                                                                  # 5 minutes on foot at 80 m a minute
ZOOM = dict(centre_t_km=None, width_km=14.0)                                                    # the stretch shown in the zoom (centre filled in below)

z = np.load(DATA / 'corridor.npz')
log = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))
in_city = z['in_city']
d_main, d_link, d_all = z['d_main'], z['d_link'], z['d_all']
A, B, u, nvec, L, HW = z['A'], z['B'], z['u'], z['n'], float(z['L']), float(z['half_w'])
edge_a, edge_b = float(z['edge_a']), float(z['edge_b'])
corners = np.array([[0, -HW], [L, -HW], [L, HW], [0, HW]], float)
road_xy, road_off, road_cls = z['road_xy'].astype(float), z['road_off'], z['road_cls']
# everything is drawn in the corridor's own frame: x = distance along it from Hargeisa, y = distance across it (to the left of the way to Berbera)
rot = lambda x, y: ((x - A[0]) * u[0] + (y - A[1]) * u[1], (x - A[0]) * nvec[0] + (y - A[1]) * nvec[1])
bx, by = z['t'].astype(float), z['s'].astype(float)
road_xy = np.column_stack(rot(road_xy[:, 0], road_xy[:, 1]))
north = (float(u[1]), float(nvec[1]))                                                        # where north points in that frame (a unit vector)
l_main, l_link, l_all = z['land_d_main'], z['land_d_link'], z['land_d_all']
out = ~in_city
NB, NL = int(out.sum()), len(l_main)
assert NB == log['outside_the_cities'] and not np.isnan(d_main[out]).any() and np.isnan(d_main[in_city]).all() and NL == log['land_sample']

# ---------------------------------------------------------------- the numbers
def share(d, m): return 100 * float((d <= m).mean())
b_near, l_near = share(d_main[out], NEAR_M), share(l_main, NEAR_M)                    # the headline: the main roads
b_link, l_link_ = share(d_link[out], NEAR_M), share(l_link, NEAR_M)                  # main roads plus the other roads and tracks that join places
b_all, l_all_ = share(d_all[out], NEAR_M), share(l_all, NEAR_M)                      # and the streets inside villages (for comparison only)
ratio, ratio_link, ratio_all = b_near / l_near, b_link / l_link_, b_all / l_all_
se_land = 100 * math.sqrt(l_near / 100 * (1 - l_near / 100) / NL)
far_2km = 100 - share(d_main[out], 1999.9)
print(f'{NB:,} buildings outside the two cities; within {NEAR_M:.0f} m of a main road: buildings {b_near:.1f}% vs land {l_near:.1f}% (x{ratio:.1f}); of any road that joins places: {b_link:.1f}% vs {l_link_:.1f}% (x{ratio_link:.1f}); '
      f'with village streets: {b_all:.1f}% vs {l_all_:.1f}% (x{ratio_all:.1f}); 2 km or more from a main road: buildings {far_2km:.1f}%')

# ---------------------------------------------------------------- frame
PW, PH = 12.0, 14.0
TOP, BOT = 0.105, 0.19
WIN_B, WIN_T = PH * BOT, PH * (1 - TOP)
MX, MW = 0.3, 11.4                                                                               # the maps use the full width
ex = (-3000.0, L + 3000.0)
ey = (-HW - 3000.0, HW + 3000.0)
S_STRIP = (ex[1] - ex[0]) / MW                                                                   # metres per inch on the corridor map
H_STRIP = (ey[1] - ey[0]) / S_STRIP
Y_STRIP = WIN_T - 0.15 - H_STRIP
ZH = 2.8                                                                                        # the zoom panel
Y_ZOOM = Y_STRIP - 0.22 - ZH
S_ZOOM = ZOOM['width_km'] * 1000 / MW
zoom_h_m = ZH * S_ZOOM
print(f'strip: {S_STRIP / 1000:.1f} km per inch, {H_STRIP:.2f} in tall; zoom: {S_ZOOM / 1000:.2f} km per inch, {ZOOM["width_km"]:.0f} km x {zoom_h_m / 1000:.1f} km')

# the stretch for the zoom: along the main road, the 14 km window with the most buildings outside the cities that stand near the main road
main_lines = [road_xy[a:b] for a, b, c in zip(road_off[:-1], road_off[1:], road_cls) if c == 0]
best = None
cands = []
for ln in main_lines:
    seg = np.hypot(*np.diff(ln, axis=0).T); cum = np.concatenate([[0], np.cumsum(seg)])
    if cum[-1] < 500:
        continue
    k = np.arange(0, cum[-1], 500.0)
    cands.append(np.column_stack([np.interp(k, cum, ln[:, 0]), np.interp(k, cum, ln[:, 1])]))
cands = np.concatenate(cands)
cands = cands[(cands[:, 0] > 20000) & (cands[:, 0] < L - 20000) & (np.abs(cands[:, 1]) < HW)]
for cx_, cy_ in cands[::2]:
    w = (np.abs(bx - cx_) <= ZOOM['width_km'] * 500) & (np.abs(by - cy_) <= zoom_h_m / 2) & out & (d_main <= NEAR_M)
    n_w = int(w.sum())
    if best is None or n_w > best[0]:
        best = (n_w, float(cx_), float(cy_))
ZCX, ZCY = best[1], best[2]
zx0, zx1, zy0, zy1 = ZCX - ZOOM['width_km'] * 500, ZCX + ZOOM['width_km'] * 500, ZCY - zoom_h_m / 2, ZCY + zoom_h_m / 2
in_zoom = (bx >= zx0) & (bx <= zx1) & (by >= zy0) & (by <= zy1) & out
zoom_near = share(d_main[in_zoom], NEAR_M)
print(f'zoom window centre {ZCX:.0f} m along, {ZCY:.0f} m across: {int(in_zoom.sum()):,} buildings, {zoom_near:.0f}% within {NEAR_M:.0f} m of the main road')

# ---------------------------------------------------------------- draw
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5)
HALO = [pe.withStroke(linewidth=3, foreground=PAL['band'])]
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
def rect(x, y, w, h, fc, ec=None, lw=0.9, z=2, alpha=1.0):
    pg.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec if ec else 'none', lw=lw, zorder=z, alpha=alpha))

def road_segments(x0, x1, y0, y1, cls):
    segs = []
    for a, b, c in zip(road_off[:-1], road_off[1:], road_cls):
        if c != cls:
            continue
        ln = road_xy[a:b]
        if ln[:, 0].max() < x0 or ln[:, 0].min() > x1 or ln[:, 1].max() < y0 or ln[:, 1].min() > y1:
            continue
        segs.append(ln)
    return segs

def draw_map(ax, x0, x1, y0, y1, s_m, dot, zoom=False):
    """one map panel: ribbons along the main roads, other roads, dots, main roads; s_m = metres per inch"""
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect('equal'); ax.set_axis_off()
    ribbon_lw = 2 * NEAR_M / s_m * 72                                                         # 400 m either side of a main road, in points
    other, main = road_segments(x0, x1, y0, y1, 1), road_segments(x0, x1, y0, y1, 0)
    ax.add_collection(LineCollection(main, colors=PAL['ribbon'], linewidths=ribbon_lw, capstyle='round', joinstyle='round', zorder=1))
    ax.add_collection(LineCollection(other, colors=PAL['brown'], linewidths=0.8 if zoom else 0.25, alpha=0.9, zorder=2))
    w = (bx >= x0) & (bx <= x1) & (by >= y0) & (by <= y1)
    near, mid, city = w & out & (d_main <= NEAR_M), w & out & (d_main > NEAR_M) & (d_link <= NEAR_M), w & in_city
    far = w & out & (d_link > NEAR_M)
    ax.scatter(bx[city], by[city], s=dot * 0.7, c=PAL['stone'], linewidths=0, zorder=3, rasterized=True)
    ax.scatter(bx[far], by[far], s=dot, c=PAL['terra'], linewidths=0, zorder=4, rasterized=True)
    ax.scatter(bx[mid], by[mid], s=dot, c=PAL['amber'], linewidths=0, zorder=4.5, rasterized=True)
    ax.scatter(bx[near], by[near], s=dot, c=PAL['teal'], linewidths=0, zorder=5, rasterized=True)
    ax.add_collection(LineCollection(main, colors=INK, linewidths=1.9 if zoom else 0.8, capstyle='round', zorder=6))
    return int(near.sum()), int(mid.sum()), int(far.sum()), int(city.sum())

# ---- the corridor strip
rect(MX - 0.04, Y_STRIP - 0.04, MW + 0.08, H_STRIP + 0.08, 'none', PAL['rule'], z=6)                                  # the frame; the map axes below fill the panel
ax1 = fig.add_axes([MX / PW, Y_STRIP / PH, MW / PW, H_STRIP / PH], facecolor=PAL['band']); ax1.set_zorder(2)
n1 = draw_map(ax1, ex[0], ex[1], ey[0], ey[1], S_STRIP, dot=0.45)
ax1.add_patch(Polygon(corners, closed=True, fc='none', ec=INK, lw=0.6, ls=(0, (4, 3)), zorder=7))                    # the corridor that was measured
for cc, ee in (((0.0, 0.0), edge_a), ((L, 0.0), edge_b)):
    ax1.add_patch(Circle((cc[0], cc[1]), ee, fc='none', ec=PAL['brown'], lw=0.7, ls=':', zorder=7))
ax1.add_patch(Rectangle((zx0, zy0), zx1 - zx0, zy1 - zy0, fc='none', ec=INK, lw=1.1, zorder=8))
for nm, cc, dx, dy, ha_ in (('HARGEISA', (0.0, 0.0), -2500, edge_a + 3200, 'left'), ('BERBERA', (L, 0.0), 2500, edge_b + 3200, 'right')):
    ax1.text(cc[0] + dx, cc[1] + dy, nm, color=INK, fontsize=10.5, fontweight='bold', ha=ha_, va='bottom', zorder=9, path_effects=HALO)
ax1.text(ZCX, zy0 - 1200, 'zoom below', color=INK, fontsize=8.6, ha='center', va='top', zorder=9, path_effects=HALO)
sbx, sby = ex[0] + 4500, ey[0] + 4200                                                                             # 20 km scale bar
ax1.plot([sbx, sbx + 20000], [sby, sby], color=INK, lw=2.0, solid_capstyle='butt', zorder=9)
for xx in (sbx, sbx + 20000):
    ax1.plot([xx, xx], [sby - 900, sby + 900], color=INK, lw=1.1, zorder=9)
ax1.text(sbx + 10000, sby + 1500, '20 km', color=INK, ha='center', va='bottom', fontsize=8.6, zorder=9, path_effects=HALO)
def north_arrow(x, y, label_gap=0.16):                                                              # the arrow tail is at (x, y) inches; it points to north in the corridor's frame
    tip = (x + 0.5 * north[0], y + 0.5 * north[1])
    pg.annotate('', xy=tip, xytext=(x, y), zorder=9, arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.3, mutation_scale=13, path_effects=[pe.Stroke(linewidth=3.2, foreground=PAL['band']), pe.Normal()]))
    T(tip[0] + label_gap * north[0], tip[1] + label_gap * north[1], 'N', ha='center', va='center', fontsize=9.5, path_effects=HALO)
north_arrow(MX + 0.35, Y_STRIP + H_STRIP - 0.95)

# ---- the zoom
rect(MX - 0.04, Y_ZOOM - 0.04, MW + 0.08, ZH + 0.08, 'none', PAL['rule'], z=6)
ax2 = fig.add_axes([MX / PW, Y_ZOOM / PH, MW / PW, ZH / PH], facecolor=PAL['band']); ax2.set_zorder(2)
n2 = draw_map(ax2, zx0, zx1, zy0, zy1, S_ZOOM, dot=3.2, zoom=True)
sbx, sby = zx0 + 700, zy0 + 450                                                                                   # 2 km scale bar
ax2.plot([sbx, sbx + 2000], [sby, sby], color=INK, lw=2.0, solid_capstyle='butt', zorder=9, path_effects=[pe.Stroke(linewidth=4.4, foreground=PAL['band']), pe.Normal()])
for xx in (sbx, sbx + 2000):
    ax2.plot([xx, xx], [sby - 120, sby + 120], color=INK, lw=1.1, zorder=9)
ax2.text(sbx + 1000, sby + 200, '2 km', color=INK, ha='center', va='bottom', fontsize=8.6, zorder=9, path_effects=HALO)
north_arrow(MX + 0.35, Y_ZOOM + ZH - 0.75)
vl = json.loads((DATA / 'village_label.json').read_text(encoding='utf-8'))
VX, VY = vl['cluster']['centre_along_across_corridor_m']
assert zx0 <= VX <= zx1 and zy0 <= VY <= zy1, 'the named village is outside the zoom window'
ax2.text(VX - 1900, VY + 150, vl['name'], color=INK, fontsize=10.5, fontweight='bold', ha='right', va='center', zorder=9, path_effects=HALO)                  # left of the cluster, in the clear
T(MX, Y_ZOOM + ZH + 0.13, f'ONE STRETCH OF THE ROAD, {ZOOM["width_km"]:.0f} KM LONG', fontsize=8.4, fontweight='bold', color=PAL['teal'])

# ---- the numbers
NY = 3.95
cols = ((2.1, f'{b_near:.0f}%', PAL['teal'], ('of the buildings outside the two cities', f'stand within {NEAR_M:.0f} m of the main road')),
        (6.0, f'{l_near:.0f}%', PAL['muted'], ('of the land in the corridor', f'lies within {NEAR_M:.0f} m of the main road')),
        (9.9, f'{ratio:.1f} times', '#9A6400', ('as likely to be near it:', 'a building compared with a random spot')))
for x, big, colr, lines in cols:
    T(x, NY + 0.42, big, fontsize=40 if len(big) < 5 else 34, fontweight='bold', ha='center', color=colr)
    for k_, s_ in enumerate(lines):
        T(x, NY - 0.28 - 0.26 * k_, s_, fontsize=11, ha='center')
T(PW / 2, 2.95, f'Counting the other roads and tracks that join places too: {b_link:.0f}% of the buildings, {l_link_:.0f}% of the land ({ratio_link:.1f} times).', fontsize=10, ha='center', color=PAL['muted'])

# ---- title band, legend and notes band
rect(0, PH * (1 - TOP), PW, PH * TOP, PAL['band'], z=12)
pg.plot([0, PW], [PH * (1 - TOP)] * 2, color=PAL['rule'], lw=1.0, zorder=13)
T(PW / 2, PH * (1 - 0.0286), f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
T(PW / 2, PH * (1 - 0.068), 'V I L L A G E S   F O L L O W   T H E   R O A D', ha='center', fontsize=28, fontweight='bold', zorder=13)
rect(0, 0, PW, PH * BOT, PAL['band'], z=12)
pg.plot([0, PW], [PH * BOT] * 2, color=PAL['rule'], lw=1.0, zorder=13)
yA = PH * BOT
T(0.63, yA - 0.21, f'THE CORRIDOR BETWEEN HARGEISA AND BERBERA  ·  {2 * HW / 1000:.0f} KM WIDE  ·  EACH DOT IS ONE BUILDING OUTSIDE THE TWO CITIES', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
yL = yA - 0.58
for x0, kind, lab in ((0.63, 'near', f'within {NEAR_M:.0f} m of the main road'), (3.6, 'mid', 'near another road or track'), (6.2, 'far', 'far from every road'), (8.3, 'city', 'inside a city (not counted)')):
    pg.scatter([x0 + 0.1], [yL], s=26, c={'near': PAL['teal'], 'mid': PAL['amber'], 'far': PAL['terra'], 'city': PAL['stone']}[kind], linewidths=0, zorder=13)
    T(x0 + 0.3, yL, lab, fontsize=9, zorder=13)
yL2 = yL - 0.34
pg.add_patch(Rectangle((0.63, yL2 - 0.07), 0.4, 0.14, fc=PAL['ribbon'], ec='none', zorder=13)); T(1.15, yL2, f'pale ribbon: {NEAR_M:.0f} m either side of a main road (5 minutes on foot)', fontsize=9, zorder=13)
pg.plot([6.2, 6.6], [yL2, yL2], color=INK, lw=1.9, solid_capstyle='round', zorder=13); T(6.72, yL2, 'main road', fontsize=9, zorder=13)
pg.plot([7.9, 8.3], [yL2, yL2], color=PAL['brown'], lw=0.9, zorder=13); T(8.42, yL2, 'other roads', fontsize=9, zorder=13)
pg.plot([9.65, 10.05], [yL2, yL2], color=INK, lw=0.6, ls=(0, (4, 3)), zorder=13); T(10.17, yL2, 'the corridor', fontsize=9, zorder=13)
notes = (
    "Buildings: Google Open Buildings v3 (machine-detected footprints, not a survey). Roads: OpenStreetMap contributors (ODbL 1.0), an export of 22 June 2026. Main roads are trunk, primary, secondary and tertiary roads; other roads are unclassified roads and tracks. "
    "Footpaths, planned roads and the streets inside villages and towns are not counted: mappers draw village streets where the buildings already are, which would put every building near a road.",
    "A road missing from OpenStreetMap looks like empty land here, and roads are often mapped from the buildings seen in imagery, so part of the link is built into the data. A building far from a mapped road may stand on an unmapped track.",
    "The village name is the nearest populated place in GeoNames (CC BY 4.0) to the dense cluster, matched by position only. The two cities are left out (everything within the distance that holds 99 in 100 of their buildings, as on the city-edge map). The share of land comes from 600,000 random spots. 5 minutes on foot is 400 m at 80 m a minute; distances are straight lines, right to about 12 m.",
    "Not checked: the roads against another source or the ground, the footprints against a survey, and display on LinkedIn and Facebook.",
)
yy = 1.42
for txt_ in notes:
    for line in textwrap.wrap(txt_, 196):
        T(0.63, yy, line, fontsize=7.3, color=PAL['muted'], zorder=13); yy -= 0.14
    yy -= 0.05
assert yy > 0.04, yy
fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)

# ---------------------------------------------------------------- tables
class Cmp:
    """Collects what would be written and compares it with version 1's file."""
    def __init__(self, path): self.path, self.buf = path, io.StringIO(newline='')
    def __enter__(self): return self.buf
    def __exit__(self, et, ev, tb):
        if et is None:
            assert self.path.read_bytes() == self.buf.getvalue().encode('utf-8'), f'{self.path.name} differs from version 1: naming the village must not change any number'
            print(f'{self.path.name} identical to version 1')
D = (100, 200, 400, 800, 1600, 3200)
with Cmp(OUTPUT / 'Road_Villages_Shares.csv') as fh:
    w = csv.writer(fh)
    w.writerow(['distance_m'] + [f'{k}_{v}' for k in ('main_road', 'roads_joining_places', 'with_village_streets') for v in ('buildings_pct', 'land_pct', 'ratio')])
    for m in D:
        row = [m]
        for db, dl in ((d_main, l_main), (d_link, l_link), (d_all, l_all)):
            bo, lo = share(db[out], m), share(dl, m)
            row += [f'{bo:.1f}', f'{lo:.1f}', f'{bo / lo:.2f}']
        w.writerow(row)
with Cmp(OUTPUT / 'Road_Villages_Sensitivity.csv') as fh:                  # does the answer depend on how wide the corridor is, or how close "near" is?
    w = csv.writer(fh)
    w.writerow(['corridor_half_width_km', 'near_m', 'buildings_outside_cities', 'main_road_buildings_pct', 'main_road_land_pct', 'ratio', 'roads_joining_places_buildings_pct', 'roads_joining_places_land_pct', 'ratio_roads'])
    for hw_km in (10, 15, 20, 25):
        bs, ls_ = out & (np.abs(z['s']) <= hw_km * 1000), np.abs(z['land_s']) <= hw_km * 1000
        for m_ in (200, 400, 800):
            bm, lm, bl, ll_ = share(d_main[bs], m_), share(l_main[ls_], m_), share(d_link[bs], m_), share(l_link[ls_], m_)
            w.writerow([hw_km, m_, int(bs.sum()), f'{bm:.1f}', f'{lm:.1f}', f'{bm / lm:.2f}', f'{bl:.1f}', f'{ll_:.1f}', f'{bl / ll_:.2f}'])
key = dict(
    dpi=DPI, png=OUT.name, near_m=NEAR_M, corridor_km=[round(L / 1000, 1), 2 * HW / 1000], buildings_outside_cities=NB, buildings_in_cities_not_counted=int(in_city.sum()), land_sample=NL,
    buildings_pct_near_main_road=round(b_near, 2), buildings_pct_near_other_road_only=round(b_link - b_near, 2), buildings_pct_far_from_every_road=round(100 - b_link, 2),
    main_road=dict(buildings_pct=round(b_near, 2), land_pct=round(l_near, 2), ratio=round(ratio, 2), land_pct_standard_error=round(se_land, 3)),
    roads_joining_places=dict(buildings_pct=round(b_link, 2), land_pct=round(l_link_, 2), ratio=round(ratio_link, 2)),
    with_village_streets=dict(buildings_pct=round(b_all, 2), land_pct=round(l_all_, 2), ratio=round(ratio_all, 2)),
    buildings_pct_2km_or_more_from_a_main_road=round(far_2km, 2), median_distance_to_main_road_m=dict(buildings=round(float(np.median(d_main[out]))), land='4000 or more: more than half of the land is at least 4 km from a main road, and distances are capped at 4 km'),
    zoom=dict(centre_along_across_corridor_m=[round(ZCX), round(ZCY)], width_km=ZOOM['width_km'], height_km=round(zoom_h_m / 1000, 2), buildings=int(in_zoom.sum()), pct_within_near=round(zoom_near, 1),
              rule='the 14 km window along the main road with the most buildings outside the cities that stand near the main road'),
    dots_drawn_strip=dict(near_main=n1[0], near_other_road_only=n1[1], far=n1[2], city=n1[3]), strip_km_per_inch=round(S_STRIP / 1000, 2), corridor_bearing_deg=round(math.degrees(math.atan2(u[0], u[1])), 1), crs='EPSG:32638 (drawn turned to the corridor)')
key1 = json.loads((OUTPUT / 'Road_Villages_Key_numbers.json').read_text(encoding='utf-8'))
assert {k: v for k, v in json.loads(json.dumps(key)).items() if k not in ('dpi', 'png')} == {k: v for k, v in key1.items() if k not in ('dpi', 'png')}, 'the key numbers differ from version 1'
print('key numbers identical to version 1')
(OUTPUT / 'Road_Villages_Key_numbers_v2.json').write_text(json.dumps(dict(key, version=2, village_label=dict(name=vl['name'], alternate_names=vl['alternate_names'], geonameid=vl['geonameid'], distance_to_cluster_centre_km=vl['distance_to_cluster_centre_km'])), indent=2, ensure_ascii=False), encoding='utf-8')
