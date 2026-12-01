"""#30DayMapChallenge 2026 | Day 4: Clusters | Mogadishu: how does the city connect? (still poster)

The still companion of make_animation.py: the city at one link distance (30 m, just past the tipping point), every building footprint drawn
as a polygon and coloured by the size of the cluster it belongs to. The clusters are the same exact single-linkage clusters as in the
animation (clusters_core.py). Page template as Day 3 v4: 12 x 14 in (6:7), neutral charcoal page, title band at the top and legend band at
the bottom.

Reads data/mogadishu_buildings.geojson.gz. Writes outputs/Mogadishu_Connect_Day04_Clusters_still.png (3600 x 4200 px at 300 dpi) and
outputs/Mogadishu_Connect_Still_Size_Bands.csv (the numbers in the legend). If outputs/Mogadishu_Connect_Key_numbers.json (from
make_animation.py) exists, the tipping-point numbers are checked against it. Optional environment variable MAP_DPI (default 300; 600 gives
a 7200 x 8400 px page). Needs only numpy and matplotlib; no downloads.
"""
import csv, gzip, json, os, time
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Rectangle, Circle
from matplotlib import patheffects as pe

import clusters_core as core

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
OUTPUT = ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))              # 300 gives 3600 x 4200 px, 600 gives 7200 x 8400 px
STEM = 'Mogadishu_Connect_Day04_Clusters_still'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
OUT_CSV = OUTPUT / 'Mogadishu_Connect_Still_Size_Bands.csv'
KEY_JSON = OUTPUT / 'Mogadishu_Connect_Key_numbers.json'

DAY, PROMPT, CITY = '04', 'CLUSTERS', 'MOGADISHU'
LINK = 30.0                                              # the link distance drawn, metres
PAL = dict(bg='#242424', band='#141414', ink='#F2F2F2', muted='#A0A0A0', teal='#7DD8C8', rule='#3F3F3F', amber='#F4B860')   # Day 3 v4 'neutral'

# ---------------------------------------------------------------- frame (WGS 84 / UTM 38N, metres)
X0, X1 = 523000.0, 555500.0                              # the animation's width; the city and a margin
CYM = 227850.0                                           # the animation's centre northing
TOP, BOT = 0.115, 0.190                                  # title band and legend band, as fractions of the page height
W_IN, H_IN = 12.0, 14.0                                  # 6:7 portrait
PAGE_H = H_IN / W_IN * (X1 - X0)                         # page height in metres at this scale
WIN_H = (1 - TOP - BOT) * PAGE_H                         # map window between the bands
Y0, Y1 = CYM - WIN_H / 2, CYM + WIN_H / 2
YLIM = (Y0 - BOT * PAGE_H, Y1 + TOP * PAGE_H)

# ---------------------------------------------------------------- data, exact clusters
t0 = time.time()
x, y, _ = core.load_buildings(DATA / 'mogadishu_buildings.geojson.gz')
N = len(x)
assert (x >= X0).all() and (x <= X1).all() and (y >= Y0).all() and (y <= Y1).all(), 'a footprint centre lies outside the map window'
with gzip.open(DATA / 'mogadishu_buildings.geojson.gz', 'rt', encoding='utf-8') as fh:
    feats = json.load(fh)['features']
rings, owner = [], []                                    # every outer ring, and which footprint it belongs to
for i, f in enumerate(feats):
    g = f['geometry']
    for p in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]):
        rings.append(np.asarray(p[0], float)[:, :2]); owner.append(i)
owner = np.asarray(owner)
del feats
I, J, D = core.delaunay_links(x, y)

lk = core.Linker(I, J, D, N)                             # the tipping link (first link that puts half of all buildings in one cluster)
while lk.largest < N / 2:
    ra, rb = lk._find(lk.I[lk.e]), lk._find(lk.J[lk.e])
    size_a, size_b = lk.size[ra], lk.size[rb]
    lk._union_next()
TIP = lk.D[lk.e - 1]
size_a, size_b = max(size_a, size_b), min(size_a, size_b)
bi, bj = lk.I[lk.e - 1], lk.J[lk.e - 1]
BRIDGE = ((x[bi] + x[bj]) / 2, (y[bi] + y[bj]) / 2)
assert TIP < LINK
part_lk = core.Linker(I, J, D, N)                        # the two big clusters just before the tipping link, and the pairs of buildings that bridge them
part_lk.advance(TIP)
part_root = part_lk.roots()
mA, mB = part_root == part_root[bi], part_root == part_root[bj]
gap = core.pairs_between(x[mA], y[mA], x[mB], y[mB], 60.0)
T_NOTE = 27                                              # metres: the note counts the pairs of buildings that bridge the two parts within this distance
n_bridge = int((gap < T_NOTE).sum())
assert abs(gap[0] - TIP) < 1e-6
if KEY_JSON.exists():                                    # same numbers as the animation
    kj = json.loads(KEY_JSON.read_text())['tipping_point']
    assert (round(float(TIP), 3), [int(size_a), int(size_b)], [round(BRIDGE[0]), round(BRIDGE[1])]) == \
           (kj['link_m'], kj['joins_clusters_of'], kj['link_midpoint_e_n_m']), 'tipping point differs from the animation'
    assert n_bridge == kj['pairs_of_buildings_between_the_two_clusters_closer_than'][f'{T_NOTE} m'], 'bridging pairs differ from the animation'

grid = np.arange(0.0, core.MAX_LINK + 1e-9, 0.25)         # the curve of the chart
lk = core.Linker(I, J, D, N)
curve = []
for d in grid:
    lk.advance(d)
    curve.append(lk.largest)
share_curve = 100 * np.asarray(curve) / N
lk = core.Linker(I, J, D, N)
lk.advance(LINK)
sizes, live = lk.cluster_sizes()
BIGGEST = int(live.max())
share_link = 100 * BIGGEST / N
if KEY_JSON.exists():
    kc = json.loads(KEY_JSON.read_text())['at_card_distance']
    assert (kc['link_m'], kc['clusters'], kc['largest']) == (LINK, lk.clusters, BIGGEST), 'the numbers at the drawn distance differ from the animation'

BANDS = [('1–9 buildings', 1, 9), ('10–99 buildings', 10, 99), ('100–999 buildings', 100, 999), ('1,000–9,999 buildings', 1000, 9999),
         ('10,000–99,999 buildings', 10000, 99999), ('100,000 or more buildings', 100000, 10 ** 9)]
band = np.digitize(sizes, [b[1] for b in BANDS[1:]])
band_rgb = core.ramp_colours(np.array([3, 32, 316, 3162, 31623, BIGGEST]))     # each band in the animation's colour at the middle of its range (log scale)
rows = []
for k, (label, lo, hi) in enumerate(BANDS):
    rows.append(dict(label=label, lo=lo, hi=hi, clusters=int(((live >= lo) & (live <= hi)).sum()), buildings=int((band == k).sum()),
                     colour='#%02X%02X%02X' % tuple(int(round(c * 255)) for c in band_rgb[k])))
assert sum(r['buildings'] for r in rows) == N and sum(r['clusters'] for r in rows) == lk.clusters
assert all(r['buildings'] == int(live[(live >= r['lo']) & (live <= r['hi'])].sum()) for r in rows)
n_alone = int((sizes == 1).sum())
with open(OUT_CSV, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['link_distance_m', 'size_band', 'cluster_size_min', 'cluster_size_max', 'clusters', 'buildings', 'buildings_share_pct', 'colour'])
    for r in rows:
        w.writerow([f'{LINK:.0f}', r['label'], r['lo'], r['hi'] if r['hi'] < 10 ** 9 else '', r['clusters'], r['buildings'], f"{100 * r['buildings'] / N:.2f}", r['colour']])
print(f'{N:,} footprints ({len(rings):,} rings), {len(D):,} links; at {LINK:.0f} m: {lk.clusters:,} clusters, biggest {BIGGEST:,} ({share_link:.1f}%), '
      f'{n_alone:,} buildings alone; tipping link {TIP:.2f} m joins {size_a:,} + {size_b:,} ({time.time() - t0:.1f} s)', flush=True)

# ---------------------------------------------------------------- draw
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(W_IN, H_IN), dpi=DPI, facecolor=PAL['bg'])
ax = fig.add_axes([0, 0, 1, 1])
ax.set_axis_off()
TA = ax.transAxes
ax.set_xlim(X0, X1); ax.set_ylim(*YLIM); ax.set_aspect('equal')
BG = np.array([int(PAL['bg'][i:i + 2], 16) / 255 for i in (1, 3, 5)])

# glow under the footprints (as in the animation, dimmed), so that the small outlying clusters show; clusters of 10,000 buildings or more are
# solid footprints at this scale, so they get no glow (the haze would fill their gaps)
outlying = sizes < 10000
cv = core.Canvas(x[outlying], y[outlying], X0, X1, Y0, Y1, 32.5)
hue, bright = core.soft_compress(cv.light(core.ramp_colours(sizes[outlying]), LINK))
glow = BG + 0.6 * (hue * bright) * (1 - BG)
ax.imshow(np.clip(glow, 0, 1), extent=(X0, X1, Y0, Y1), origin='upper', interpolation='bilinear', zorder=2)

for k in range(len(BANDS)):                              # small clusters first, the biggest on top
    js = np.flatnonzero(band[owner] == k)
    ax.add_collection(PolyCollection([rings[j] for j in js], facecolors=[band_rgb[k]], edgecolors=[band_rgb[k]], linewidths=0.10,
                                     antialiaseds=True, zorder=3 + k * 0.1))

def to_xy(fx, fy):                                       # page fractions -> map metres
    return X0 + fx * (X1 - X0), YLIM[0] + fy * PAGE_H

def covered(rect):                                       # footprint centres under a page rectangle (fx, fy, w, h)
    xa, ya = to_xy(rect[0], rect[1]); xb, yb = to_xy(rect[0] + rect[2], rect[1] + rect[3])
    return int(((x >= xa) & (x <= xb) & (y >= ya) & (y <= yb)).sum())

# the tipping link: a ring at its midpoint and a label
ax.add_patch(Circle(BRIDGE, 650, fill=False, ec='white', lw=1.5, zorder=9))
ax.text(BRIDGE[0] + 1000, BRIDGE[1], 'where they join', color='white', ha='left', va='center', fontsize=10.5, fontweight='bold', zorder=10,
        path_effects=[pe.withStroke(linewidth=3, foreground=PAL['bg'])])

# tipping-point caption, upper left of the map window (empty ground inland of the city)
cap_y = 1 - TOP - 0.026
for k, (s, fs, fw) in enumerate([(f'tipping point  ·  {TIP:.0f} m', 13, 'bold'), ("the city's two big parts join up", 11.5, 'normal'),
                                 (f'{round(size_a, -3):,} + {round(size_b, -3):,} buildings', 11.5, 'normal')]):
    ax.text(0.045, cap_y - k * 0.021, s, transform=TA, ha='left', va='top', fontsize=fs, fontweight=fw, color=PAL['amber'], zorder=11)
n_under_caption = covered([0.035, 1 - TOP - 0.07, 0.30, 0.07])

# scale bar (5 km, lower left, below the city's south-western tip) and north arrow (upper right)
sx, sy = X0 + 1500, Y0 + 900
ax.plot([sx, sx + 5000], [sy, sy], color='white', lw=2.2, solid_capstyle='butt', zorder=11)
for xx in (sx, sx + 5000):
    ax.plot([xx, xx], [sy - 220, sy + 220], color='white', lw=1.2, zorder=11)
ax.text(sx + 2500, sy + 420, '5 km', ha='center', va='bottom', fontsize=9.5, color='white', zorder=11)
ax.annotate('', xy=(0.955, 1 - TOP - 0.018), xytext=(0.955, 1 - TOP - 0.058), xycoords=TA, zorder=11,
            arrowprops=dict(arrowstyle='-|>', color='white', lw=1.4, mutation_scale=14))
ax.text(0.955, 1 - TOP - 0.064, 'N', transform=TA, ha='center', va='top', fontsize=10, color='white', zorder=11)

# chart inset, lower right of the map window (open sea): share of buildings in the biggest cluster against link distance
CH = [0.630, BOT + 0.045, 0.300, 0.090]
n_under_chart = covered([CH[0] - 0.030, CH[1] - 0.034, CH[2] + 0.045, CH[3] + 0.070])
axc = fig.add_axes(CH, facecolor=PAL['bg'])
axc.set_xlim(0, core.MAX_LINK); axc.set_ylim(0, 100); axc.set_xticks([0, 50, 100, 150, 200]); axc.set_yticks([0, 50, 100]); axc.set_yticklabels(['0', '50', '100%'])
axc.tick_params(colors=PAL['muted'], labelsize=8.5, length=2.5, pad=2)
for s in axc.spines.values():
    s.set_color(PAL['rule'])
axc.set_zorder(20)
axc.set_xlabel('link distance (m)', color=PAL['muted'], fontsize=8.5, labelpad=1.5)
fig.text(CH[0], CH[1] + CH[3] + 0.008, 'share of buildings in the biggest cluster', color=PAL['muted'], fontsize=9.5, ha='left', va='bottom', zorder=21)
axc.axhline(50, color=PAL['rule'], lw=0.9, ls=':')
axc.axvline(TIP, color=PAL['amber'], lw=1.0, ls=':')
axc.plot(grid, share_curve, color=PAL['amber'], lw=2.0)
axc.plot([LINK], [share_link], 'o', color='white', ms=6)
axc.text(TIP - 3, 78, f'{TIP:.0f} m', color=PAL['amber'], fontsize=9, fontweight='bold', ha='right', va='center')
axc.text(LINK + 6, share_link - 16, f'{LINK:.0f} m: {share_link:.1f}%', color='white', fontsize=8.5, ha='left', va='center')

# title band
ax.add_patch(Rectangle((0, 1 - TOP), 1, TOP, transform=TA, fc=PAL['band'], ec='none', zorder=12))
ax.plot([0, 1], [1 - TOP] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
ax.text(0.5, 1 - 0.022, f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', transform=TA, ha='center', va='center', fontsize=11,
        fontweight='bold', color=PAL['teal'], zorder=13)
ax.text(0.5, 1 - 0.058, ' '.join(CITY), transform=TA, ha='center', va='center', fontsize=54, fontweight='bold', color=PAL['ink'], zorder=13)
ax.text(0.5, 1 - 0.096, f'How does the city connect?  ·  buildings closer than {LINK:.0f} m are linked', transform=TA, ha='center', va='center',
        fontsize=15, color=PAL['muted'], zorder=13)

# legend and notes band
ax.add_patch(Rectangle((0, 0), 1, BOT, transform=TA, fc=PAL['band'], ec='none', zorder=12))
ax.plot([0, 1], [BOT] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
ax.text(0.045, BOT - 0.019, 'CLUSTER SIZE  ·  buildings in the cluster each building belongs to', transform=TA, ha='left', va='center', fontsize=9.5,
        fontweight='bold', color=PAL['teal'], zorder=13)
ax.text(0.955, BOT - 0.019, f'{lk.clusters:,} clusters in all  ·  the biggest holds {BIGGEST:,} buildings ({share_link:.1f}%)', transform=TA, ha='right',
        va='center', fontsize=9.5, color=PAL['muted'], zorder=13)
cols, ys = (0.045, 0.375, 0.705), (BOT - 0.050, BOT - 0.092)
SW, SH = 0.026, 0.026 * 12 / 14                          # square swatch, equal sides on the page
for k, r in enumerate(rows):
    x0, yy = cols[k % 3], ys[k // 3]
    ax.add_patch(Rectangle((x0, yy - SH / 2 - 0.004), SW, SH, transform=TA, fc=r['colour'], ec='none', zorder=13))
    ax.text(x0 + 0.040, yy, r['label'], transform=TA, ha='left', va='center', fontsize=11.5, color='white', zorder=13)
    ax.text(x0 + 0.040, yy - 0.0135, f"{r['clusters']:,} cluster{'s' if r['clusters'] != 1 else ''}  ·  {r['buildings']:,} buildings  ·  {100 * r['buildings'] / N:.1f}%",
            transform=TA, ha='left', va='center', fontsize=9, color=PAL['muted'], zorder=13)
ax.plot([0.045, 0.955], [0.0715] * 2, transform=TA, color=PAL['rule'], lw=0.8, zorder=13)
hidden = ('No footprint is hidden by the chart or the caption.' if n_under_chart == 0 and n_under_caption == 0
          else f'The chart hides {n_under_chart} footprints and the caption {n_under_caption}.')
notes = (
    f'A building is linked to every neighbour closer than {LINK:.0f} m, centre to centre; a cluster is every building joined through such links (exact single linkage).',
    f'The city fuses at {TIP:.0f} m, where its two big parts ({size_a:,} and {size_b:,} buildings) first come that close; {n_bridge} pairs of buildings bridge the gap within {T_NOTE} m.',
    f'Footprints are machine-detected from satellite imagery, not a cadastre; closeness does not mean shared roads, water or power. {hidden}',
    f'BUILDINGS  Google Open Buildings ({N:,} footprints, all inside the frame)  ·  WGS 84 / UTM zone 38N (EPSG:32638)  ·  #30DayMapChallenge 2026 | Day 4: Clusters',
)
for txt, yy in zip(notes, (0.0555, 0.0405, 0.0255, 0.0105)):
    ax.text(0.045, yy, txt, transform=TA, ha='left', va='center', fontsize=8.2, color=PAL['muted'], zorder=13)

fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT, f'({DPI} dpi, {int(W_IN * DPI)} x {int(H_IN * DPI)} px)')
print(f'footprints under the chart inset: {n_under_chart}; under the caption: {n_under_caption}; tipping link midpoint E {BRIDGE[0]:.0f} N {BRIDGE[1]:.0f}')
for r in rows:
    print(f"  {r['label']:<28} {r['clusters']:>5,} clusters {r['buildings']:>8,} buildings {100 * r['buildings'] / N:5.1f}%  {r['colour']}")
