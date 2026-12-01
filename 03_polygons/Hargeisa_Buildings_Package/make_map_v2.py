"""#30DayMapChallenge 2026 | Day 3: Polygons | Hargeisa building footprints, version 2.

v2 = v1 plus two more insets, west and east of the city, beside the central one. Data, frame, size
classes and legend are unchanged. Reads data/hargeisa_buildings.geojson.gz and data/hargeisa_airport.geojson,
writes outputs/Hargeisa_Buildings_Day03_Polygons_v2.png and outputs/Hargeisa_Buildings_Insets_v2.csv.
The v1 script and its outputs are not touched. Needs only numpy and matplotlib; no downloads.
"""
import csv, gzip, json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Rectangle
from matplotlib import patheffects as pe

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
OUTPUT = ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
OUT = OUTPUT / 'Hargeisa_Buildings_Day03_Polygons_v2.png'
OUT_INSETS = OUTPUT / 'Hargeisa_Buildings_Insets_v2.csv'
V1_STATS = OUTPUT / 'Hargeisa_Buildings_Stats.csv'      # written by make_map.py; v2 reads it as a cross-check only

DAY, PROMPT = '03', 'POLYGONS'       # official 2026 list: Day 3 = Polygons
CITY = 'HARGEISA'
N_EXPECTED = 190035                  # feature count of the supplied shapefile

# ---------------------------------------------------------------- frame (WGS 84 / UTM 38N, metres)
CRS_EPSG = 32638
CX, CY = 397000.0, 1055636.2         # the same frame as Day 2 (Hargeisa roads), so the two maps pair up
W = 27000.0
H = W * 7 / 6                        # 6:7 portrait = 3600 x 4200 px at 300 dpi, as Days 1 and 2
XLIM = (CX - W / 2, CX + W / 2)
YLIM = (CY - H / 2, CY + H / 2)
TOP, BOT = 0.115, 0.135              # title band and legend band, as fractions of the page height
VIEW = (XLIM[0], XLIM[1], YLIM[0] + H * BOT, YLIM[1] - H * TOP)   # the map window between the bands

PAL = dict(bg='#0B2436', band='#06141E', ink='#F2F5EF', muted='#8FA8B8', teal='#7DD8C8', rule='#2A4557')

# footprint size classes (m2, from the source field area_in_meters): label, lower bound, colour
CLASSES = [
    ('Under 25 m²',   0,   '#3A6B83'),
    ('25–50 m²',  25,  '#4C93A6'),
    ('50–100 m²', 50,  '#5FBDB6'),
    ('100–200 m²', 100, '#9BE0CB'),
    ('200–500 m²', 200, '#F4B860'),
    ('500 m² and over', 500, '#F0836B'),
]
LOWER = [c[1] for c in CLASSES]
INSET_M = 1000.0                     # every inset is a 1 km square
CELL = 250.0                         # grid used to find the densest squares
WEST_LIMIT, EAST_LIMIT = 392000.0, 402000.0   # west / east insets must lie wholly beyond these eastings

# ---------------------------------------------------------------- data + checks (as v1)
with gzip.open(DATA / 'hargeisa_buildings.geojson.gz', 'rt', encoding='utf-8') as fh:
    gj = json.load(fh)
assert str(CRS_EPSG) in json.dumps(gj['crs']), gj.get('crs')
feats = gj['features']
N = len(feats)
assert N == N_EXPECTED, f'expected {N_EXPECTED} footprints, found {N}'

def shoelace(r):
    return 0.5 * abs(np.dot(r[:-1, 0], r[1:, 1]) - np.dot(r[1:, 0], r[:-1, 1]))

outer, outer_feat, holes = [], [], []
area_geom = np.zeros(N)
area_src = np.empty(N)
conf = np.empty(N)
codes = []
n_multi = 0
for i, f in enumerate(feats):
    g = f['geometry']
    polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    n_multi += g['type'] == 'MultiPolygon'
    a = 0.0
    for rings in polys:
        for k, r in enumerate(rings):
            r = np.asarray(r, float)[:, :2]
            assert np.allclose(r[0], r[-1]), 'unclosed ring'
            s = shoelace(r)
            if k == 0:
                outer.append(r); outer_feat.append(i); a += s
            else:
                holes.append(r); a -= s
    area_geom[i] = a
    p = f['properties']
    area_src[i], conf[i] = p['area_in_me'], p['confidence']
    codes.append(p['full_plus_'])
del gj, feats
assert (area_geom > 0).all(), 'zero or negative footprint area'
assert not (np.isnan(area_src).any() or np.isnan(conf).any())
ratio = float(np.median(area_geom / area_src))
assert 0.98 < ratio < 1.02, ratio                      # source area field agrees with the geometry

outer_feat = np.asarray(outer_feat)
bb = np.array([[r[:, 0].min(), r[:, 0].max(), r[:, 1].min(), r[:, 1].max()] for r in outer])
cx = np.zeros(N); cy = np.zeros(N)
first = {}
for j, i in enumerate(outer_feat):
    first.setdefault(i, j)
for i, j in first.items():
    cx[i], cy[i] = (bb[j, 0] + bb[j, 1]) / 2, (bb[j, 2] + bb[j, 3]) / 2

# "in view" = bounding-box centre inside the map window between the bands (as v1)
in_view = (cx > VIEW[0]) & (cx < VIEW[1]) & (cy > VIEW[2]) & (cy < VIEW[3])
N_VIEW = int(in_view.sum())
N_OUT = N - N_VIEW

cls = np.digitize(area_src, LOWER[1:])                 # 0..5
counts = np.bincount(cls[in_view], minlength=len(CLASSES))
assert counts.sum() == N_VIEW
median_m2 = float(np.median(area_src[in_view]))
n_dup_codes = N - len(set(codes))

if V1_STATS.exists():                                  # the data must be exactly what v1 was built from
    with open(V1_STATS, encoding='utf-8') as fh:
        v1 = list(csv.DictReader(fh))
    assert [int(r['buildings']) for r in v1[:len(CLASSES)]] == counts.tolist(), 'class counts differ from v1'
    assert int(v1[len(CLASSES)]['buildings']) == N_VIEW, 'in-view count differs from v1'

# ---------------------------------------------------------------- the three insets
ex = np.arange(np.floor(cx[in_view].min() / CELL) * CELL, cx[in_view].max() + CELL, CELL)
ey = np.arange(np.floor(cy[in_view].min() / CELL) * CELL, cy[in_view].max() + CELL, CELL)
Hh, _, _ = np.histogram2d(cx[in_view], cy[in_view], bins=[ex, ey])
m = int(INSET_M / CELL)
S = np.zeros((Hh.shape[0] - m + 1, Hh.shape[1] - m + 1))
for di in range(m):
    for dj in range(m):
        S += Hh[di:di + S.shape[0], dj:dj + S.shape[1]]
GX, GY = np.meshgrid(ex[:S.shape[0]], ey[:S.shape[1]], indexing='ij')   # south-west corner of each candidate square

def densest(mask):
    Sm = np.where(mask, S, -1)
    i, j = np.unravel_index(np.argmax(Sm), S.shape)
    return float(GX[i, j]), float(GY[i, j]), int(S[i, j])

SQUARES = []
for name, mask in (('Centre', np.ones(S.shape, bool)),     # densest overall: the v1 inset
                   ('West', GX + INSET_M < WEST_LIMIT),     # densest wholly west of E 392,000
                   ('East', GX > EAST_LIMIT)):              # densest wholly east of E 402,000
    x, y, n = densest(mask)
    inside = in_view & (cx >= x) & (cx < x + INSET_M) & (cy >= y) & (cy < y + INSET_M)
    assert int(inside.sum()) == n, (name, int(inside.sum()), n)
    a = area_src[inside]
    SQUARES.append(dict(name=name, x=x, y=y, n=n, median=float(np.median(a)),
                        p200=100 * float((a >= 200).mean()), p500=100 * float((a >= 500).mean())))
    assert VIEW[0] < x and x + INSET_M < VIEW[1] and VIEW[2] < y and y + INSET_M < VIEW[3]
assert (SQUARES[0]['x'], SQUARES[0]['y'], SQUARES[0]['n']) == (397250.0, 1057500.0, 4942), 'central inset differs from v1'
for a_, b_ in ((0, 1), (0, 2), (1, 2)):                    # the squares must not overlap each other
    A_, B_ = SQUARES[a_], SQUARES[b_]
    assert abs(A_['x'] - B_['x']) >= INSET_M or abs(A_['y'] - B_['y']) >= INSET_M, 'insets overlap'

air = json.loads((DATA / 'hargeisa_airport.geojson').read_text())['features'][0]
AX, AY = air['geometry']['coordinates']
ap = air['properties']
assert VIEW[0] < AX < VIEW[1] and VIEW[2] < AY < VIEW[3]

# ---------------------------------------------------------------- draw
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(12, 14), dpi=300, facecolor=PAL['bg'])
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(*XLIM); ax.set_ylim(*YLIM)
ax.set_aspect('equal')
ax.set_axis_off()
TA = ax.transAxes

for k, (label, lo, colour) in enumerate(CLASSES):            # small first, large on top
    polys = [outer[j] for j in np.flatnonzero((cls[outer_feat] == k) & in_view[outer_feat])]
    ax.add_collection(PolyCollection(polys, facecolors=colour, edgecolors=colour, linewidths=0.10,
                                     antialiaseds=True, zorder=3 + k * 0.1))
ax.add_collection(PolyCollection([h for h in holes if VIEW[0] < h[:, 0].mean() < VIEW[1] and VIEW[2] < h[:, 1].mean() < VIEW[3]],
                                 facecolors=PAL['bg'], edgecolors='none', zorder=4))   # courtyards

# airport
ax.scatter([AX], [AY], s=70, marker='o', facecolor='white', edgecolor=PAL['band'], linewidth=1.6, zorder=9)
ax.annotate(f"{ap['air_name']}\n{ap['rwy_len_m']:,.0f} m paved runway", xy=(AX, AY), xytext=(38, -30),
            textcoords='offset points', ha='left', va='center', fontsize=8.6, color='white', linespacing=1.25,
            zorder=10, bbox=dict(boxstyle='square,pad=0.35', fc=PAL['band'], ec='none'),
            arrowprops=dict(arrowstyle='-', color='white', lw=0.7, alpha=0.7, shrinkA=0, shrinkB=4))

# insets: each is the densest 1 km square of its area, drawn at large scale in the page corner nearest to it
IW, IH = 2.9 / 12, 2.9 / 14                                   # 2.9 in square, as page fractions
MX = 0.02                                                     # page margin
LAYOUT = {'Centre': (MX, BOT + 0.065),                        # lower left
          'West':   (MX, 1 - TOP - 0.075 - IH),               # upper left
          'East':   (1 - MX - IW, 1 - TOP - 0.075 - IH)}      # upper right

def to_page(x, y):
    return (x - XLIM[0]) / W, (y - YLIM[0]) / H

for sq in SQUARES:
    x0, y0 = LAYOUT[sq['name']]
    SX, SY = sq['x'], sq['y']
    ax.add_patch(Rectangle((SX, SY), INSET_M, INSET_M, fill=False, ec='white', lw=1.1, zorder=11))
    # connector: nearest pair of corners, square on the map -> inset on the page
    best = None
    for sxc, syc in ((SX, SY), (SX + INSET_M, SY), (SX, SY + INSET_M), (SX + INSET_M, SY + INSET_M)):
        px_, py_ = to_page(sxc, syc)
        for ix, iy in ((x0, y0), (x0 + IW, y0), (x0, y0 + IH), (x0 + IW, y0 + IH)):
            d = np.hypot((px_ - ix) * 12, (py_ - iy) * 14)
            if best is None or d < best[0]:
                best = (d, (sxc, syc), (ix, iy))
    ax.annotate('', xy=best[1], xycoords='data', xytext=best[2], textcoords=TA, zorder=11,
                arrowprops=dict(arrowstyle='-', color='white', lw=0.8, alpha=0.65, shrinkA=0, shrinkB=0))

    axi = fig.add_axes([x0, y0, IW, IH], facecolor=PAL['bg'])
    axi.set_xlim(SX, SX + INSET_M); axi.set_ylim(SY, SY + INSET_M); axi.set_aspect('equal')
    axi.set_xticks([]); axi.set_yticks([]); axi.set_zorder(20)
    for s in axi.spines.values():
        s.set_edgecolor('white'); s.set_linewidth(1.4)
    sel = np.flatnonzero((bb[:, 1] > SX) & (bb[:, 0] < SX + INSET_M) & (bb[:, 3] > SY) & (bb[:, 2] < SY + INSET_M))
    sq['drawn'] = len(sel)
    for k, (label, lo, colour) in enumerate(CLASSES):
        polys = [outer[j] for j in sel if cls[outer_feat[j]] == k]
        axi.add_collection(PolyCollection(polys, facecolors=colour, edgecolors=PAL['bg'], linewidths=0.35, zorder=3))
    hsel = [h for h in holes if SX < h[:, 0].mean() < SX + INSET_M and SY < h[:, 1].mean() < SY + INSET_M]
    axi.add_collection(PolyCollection(hsel, facecolors=PAL['bg'], edgecolors='none', zorder=4))
    axi.plot([SX + 40, SX + 240], [SY + 45] * 2, color='white', lw=2.0, solid_capstyle='butt', zorder=6,
             path_effects=[pe.Stroke(linewidth=4.0, foreground=PAL['band']), pe.Normal()])
    axi.text(SX + 140, SY + 75, '200 m', ha='center', va='bottom', fontsize=8, color='white', zorder=6,
             path_effects=[pe.withStroke(linewidth=3, foreground=PAL['band'])])
    fig.text(x0, y0 + IH + 0.006, f"{sq['name']}  ·  1 km × 1 km\ndensest square  ·  {sq['n']:,} buildings",
             ha='left', va='bottom', fontsize=8.4, color='white', linespacing=1.3, zorder=21,
             bbox=dict(boxstyle='square,pad=0.35', fc=PAL['band'], ec='none'))

with open(OUT_INSETS, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['inset', 'square_origin_e_m', 'square_origin_n_m', 'size_m', 'footprints_counted', 'median_footprint_m2',
                'share_200_m2_and_over_pct', 'share_500_m2_and_over_pct', 'polygons_drawn_incl_edge_crossers', 'rule'])
    rules = {'Centre': 'densest square overall',
             'West': f'densest square wholly west of E {WEST_LIMIT:,.0f}',
             'East': f'densest square wholly east of E {EAST_LIMIT:,.0f}'}
    for sq in SQUARES:
        w.writerow([sq['name'], f"{sq['x']:.0f}", f"{sq['y']:.0f}", f'{INSET_M:.0f}', sq['n'], f"{sq['median']:.1f}",
                    f"{sq['p200']:.1f}", f"{sq['p500']:.1f}", sq['drawn'], rules[sq['name']] + '; 250 m grid, footprints counted by bounding-box centre'])

# scale bar (5 km, bottom right) and north arrow (top centre, clear of the upper insets)
sx, sy = XLIM[1] - W * 0.05 - 5000, VIEW[2] + H * 0.022
ax.plot([sx, sx + 5000], [sy, sy], color='white', lw=2.2, solid_capstyle='butt', zorder=11,
        path_effects=[pe.Stroke(linewidth=4.4, foreground=PAL['band']), pe.Normal()])
for xx in (sx, sx + 5000):
    ax.plot([xx, xx], [sy - 280, sy + 280], color='white', lw=1.2, zorder=11,
            path_effects=[pe.Stroke(linewidth=3.2, foreground=PAL['band']), pe.Normal()])
ax.text(sx + 2500, sy + 520, '5 km', ha='center', va='bottom', fontsize=9, color='white', zorder=11,
        path_effects=[pe.withStroke(linewidth=3, foreground=PAL['band'])])
nx = 0.45
ax.annotate('', xy=(nx, 1 - TOP - 0.018), xytext=(nx, 1 - TOP - 0.058), xycoords=TA, zorder=11,
            arrowprops=dict(arrowstyle='-|>', color='white', lw=1.4, mutation_scale=14,
                            path_effects=[pe.Stroke(linewidth=3.4, foreground=PAL['band']), pe.Normal()]))
ax.text(nx, 1 - TOP - 0.064, 'N', transform=TA, ha='center', va='top', fontsize=10, color='white', zorder=11,
        path_effects=[pe.withStroke(linewidth=3, foreground=PAL['band'])])

# title band
ax.add_patch(Rectangle((0, 1 - TOP), 1, TOP, transform=TA, fc=PAL['band'], ec='none', zorder=12))
ax.plot([0, 1], [1 - TOP] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
ax.text(0.5, 1 - 0.022, f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', transform=TA, ha='center',
        va='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
ax.text(0.5, 1 - 0.058, ' '.join(CITY), transform=TA, ha='center', va='center', fontsize=54,
        fontweight='bold', color=PAL['ink'], zorder=13)
ax.text(0.5, 1 - 0.096, f'{N_VIEW:,} building footprints  ·  median {median_m2:.0f} m²', transform=TA,
        ha='center', va='center', fontsize=15, color=PAL['muted'], zorder=13)

# legend + notes band
ax.add_patch(Rectangle((0, 0), 1, BOT, transform=TA, fc=PAL['band'], ec='none', zorder=12))
ax.plot([0, 1], [BOT] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
cols, rows = (0.045, 0.375, 0.705), (BOT - 0.026, BOT - 0.060)
SW, SH = 0.026, 0.026 * 12 / 14                             # square swatch, equal sides on the page
for k in range(len(CLASSES)):                              # smallest first, reading order across the rows
    x0, yy = cols[k % 3], rows[k // 3]
    ax.add_patch(Rectangle((x0, yy - SH / 2 - 0.004), SW, SH, transform=TA, fc=CLASSES[k][2], ec='none', zorder=13))
    ax.text(x0 + 0.04, yy, CLASSES[k][0], transform=TA, ha='left', va='center', fontsize=11.5, color='white', zorder=13)
    ax.text(x0 + 0.04, yy - 0.0125, f'{counts[k]:,} buildings  ·  {100 * counts[k] / N_VIEW:.1f}%', transform=TA,
            ha='left', va='center', fontsize=9, color=PAL['muted'], zorder=13)
ax.text(0.045, 0.036, 'Footprints are machine-detected from satellite imagery, not a cadastre: small ones may be sheds, and dense '
        'areas can merge or split buildings. Size is footprint area, not use.', transform=TA, ha='left', va='center',
        fontsize=8.6, color=PAL['muted'], zorder=13)
ax.text(0.045, 0.018, 'BUILDINGS  Google Open Buildings  ·  AIRPORT LOCATION  SWALIM (FAO), cartographic use only  ·  '
        f'WGS 84 / UTM zone 38N (EPSG:32638)  ·  {N_OUT:,} outlying footprints beyond the frame are not drawn',
        transform=TA, ha='left', va='center', fontsize=8.0, color=PAL['muted'], zorder=13)

fig.savefig(OUT, dpi=300, facecolor=PAL['bg'])
print('saved', OUT)
print(f'footprints supplied: {N:,}; in view: {N_VIEW:,}; outside the frame (not drawn): {N_OUT:,}; in-view median {median_m2:.1f} m2')
print('class counts match v1:', V1_STATS.exists())
for sq in SQUARES:
    print(f"  {sq['name']:<7} origin ({sq['x']:.0f}, {sq['y']:.0f})  {sq['n']:>5,} footprints  median {sq['median']:5.1f} m2  "
          f">=200 m2 {sq['p200']:4.1f}%  >=500 m2 {sq['p500']:4.1f}%  polygons drawn {sq['drawn']:,}")
