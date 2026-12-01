"""#30DayMapChallenge 2026 | Day 3: Polygons | Hargeisa building footprints.

Reads data/hargeisa_buildings.geojson.gz (Google Open Buildings footprints, EPSG:32638) and
data/hargeisa_airport.geojson (SWALIM airport point), draws the poster and a size-class table to
outputs/. Needs only numpy and matplotlib; no downloads.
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
OUT = OUTPUT / 'Hargeisa_Buildings_Day03_Polygons_v1.png'
OUT_CSV = OUTPUT / 'Hargeisa_Buildings_Stats.csv'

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
INSET_M = 1000.0                     # inset is a 1 km square
CELL = 250.0                         # grid used to find the densest square

# ---------------------------------------------------------------- data + checks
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
# A footprint is "in view" if its bounding-box centre lies inside the map window between the bands.
# Counts, shares and the median below are for in-view footprints, so they match what is drawn; the
# few outlying footprints beyond the frame edge are counted separately and reported, not dropped.
in_view = (cx > VIEW[0]) & (cx < VIEW[1]) & (cy > VIEW[2]) & (cy < VIEW[3])
N_VIEW = int(in_view.sum())
N_OUT = N - N_VIEW

cls = np.digitize(area_src, LOWER[1:])                 # 0..5
counts = np.bincount(cls[in_view], minlength=len(CLASSES))
assert counts.sum() == N_VIEW
km2 = np.array([area_src[(cls == k) & in_view].sum() for k in range(len(CLASSES))]) / 1e6
total_km2 = km2.sum()
median_m2 = float(np.median(area_src[in_view]))
n_dup_codes = N - len(set(codes))

with open(OUT_CSV, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['size_class', 'lower_m2_inclusive', 'upper_m2_exclusive', 'buildings', 'share_of_in_view_pct',
                'footprint_km2', 'share_of_footprint_area_pct'])
    for k, (label, lo, _) in enumerate(CLASSES):
        hi = LOWER[k + 1] if k + 1 < len(CLASSES) else ''
        w.writerow([label, lo, hi, counts[k], f'{100 * counts[k] / N_VIEW:.1f}', f'{km2[k]:.3f}',
                    f'{100 * km2[k] / total_km2:.1f}'])
    w.writerow(['All footprints in the map window', 0, '', N_VIEW, '100.0', f'{total_km2:.3f}', '100.0'])
    w.writerow(['Outside the map window (not drawn)', '', '', N_OUT, '', f'{area_src[~in_view].sum() / 1e6:.3f}', ''])
    w.writerow(['All footprints supplied', '', '', N, '', f'{area_src.sum() / 1e6:.3f}', ''])

# densest 1 km square, on a 250 m grid (centroid counts, in-view footprints)
ex = np.arange(np.floor(cx[in_view].min() / CELL) * CELL, cx[in_view].max() + CELL, CELL)
ey = np.arange(np.floor(cy[in_view].min() / CELL) * CELL, cy[in_view].max() + CELL, CELL)
Hh, _, _ = np.histogram2d(cx[in_view], cy[in_view], bins=[ex, ey])
m = int(INSET_M / CELL)
S = np.zeros((Hh.shape[0] - m + 1, Hh.shape[1] - m + 1))
for di in range(m):
    for dj in range(m):
        S += Hh[di:di + S.shape[0], dj:dj + S.shape[1]]
bi, bj = np.unravel_index(np.argmax(S), S.shape)
SQ_X, SQ_Y, SQ_N = ex[bi], ey[bj], int(S[bi, bj])
assert VIEW[0] < SQ_X and SQ_X + INSET_M < VIEW[1] and VIEW[2] < SQ_Y and SQ_Y + INSET_M < VIEW[3]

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

# inset: densest 1 km square, drawn at large scale
IW = 3.5 / 12; IH = 3.5 / 14                                  # 3.5 in square, as page fractions
IX0, IY0 = 0.04, BOT + 0.055
ax.add_patch(Rectangle((SQ_X, SQ_Y), INSET_M, INSET_M, fill=False, ec='white', lw=1.1, zorder=11))
ax.annotate('', xy=(SQ_X, SQ_Y), xycoords='data', xytext=(IX0 + IW, IY0 + IH), textcoords=TA, zorder=11,
            arrowprops=dict(arrowstyle='-', color='white', lw=0.8, alpha=0.65, shrinkA=0, shrinkB=0))
axi = fig.add_axes([IX0, IY0, IW, IH], facecolor=PAL['bg'])
axi.set_xlim(SQ_X, SQ_X + INSET_M); axi.set_ylim(SQ_Y, SQ_Y + INSET_M); axi.set_aspect('equal')
axi.set_xticks([]); axi.set_yticks([]); axi.set_zorder(20)
for s in axi.spines.values():
    s.set_edgecolor('white'); s.set_linewidth(1.4)
sel = np.flatnonzero((bb[:, 1] > SQ_X) & (bb[:, 0] < SQ_X + INSET_M) & (bb[:, 3] > SQ_Y) & (bb[:, 2] < SQ_Y + INSET_M))
for k, (label, lo, colour) in enumerate(CLASSES):
    polys = [outer[j] for j in sel if cls[outer_feat[j]] == k]
    axi.add_collection(PolyCollection(polys, facecolors=colour, edgecolors=PAL['bg'], linewidths=0.35, zorder=3))
hsel = [h for h in holes if SQ_X < h[:, 0].mean() < SQ_X + INSET_M and SQ_Y < h[:, 1].mean() < SQ_Y + INSET_M]
axi.add_collection(PolyCollection(hsel, facecolors=PAL['bg'], edgecolors='none', zorder=4))
axi.plot([SQ_X + 40, SQ_X + 240], [SQ_Y + 45] * 2, color='white', lw=2.0, solid_capstyle='butt', zorder=6,
         path_effects=[pe.Stroke(linewidth=4.0, foreground=PAL['band']), pe.Normal()])
axi.text(SQ_X + 140, SQ_Y + 75, '200 m', ha='center', va='bottom', fontsize=8, color='white', zorder=6,
         path_effects=[pe.withStroke(linewidth=3, foreground=PAL['band'])])
fig.text(IX0, IY0 + IH + 0.006, f'1 km × 1 km  ·  densest square  ·  {SQ_N:,} buildings', ha='left', va='bottom',
         fontsize=8.6, color='white', zorder=21,
         bbox=dict(boxstyle='square,pad=0.35', fc=PAL['band'], ec='none'))

# scale bar (5 km, bottom right) and north arrow (top right)
sx, sy = XLIM[1] - W * 0.05 - 5000, VIEW[2] + H * 0.022
ax.plot([sx, sx + 5000], [sy, sy], color='white', lw=2.2, solid_capstyle='butt', zorder=11,
        path_effects=[pe.Stroke(linewidth=4.4, foreground=PAL['band']), pe.Normal()])
for xx in (sx, sx + 5000):
    ax.plot([xx, xx], [sy - 280, sy + 280], color='white', lw=1.2, zorder=11,
            path_effects=[pe.Stroke(linewidth=3.2, foreground=PAL['band']), pe.Normal()])
ax.text(sx + 2500, sy + 520, '5 km', ha='center', va='bottom', fontsize=9, color='white', zorder=11,
        path_effects=[pe.withStroke(linewidth=3, foreground=PAL['band'])])
nx = 0.935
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
print(f'footprints supplied: {N:,} ({n_multi} multipart, {len(holes)} courtyard holes); duplicate plus codes: {n_dup_codes}')
print(f'in view: {N_VIEW:,}; outside the frame (not drawn): {N_OUT:,} ({100 * N_OUT / N:.2f}%)')
print(f'in-view median {median_m2:.1f} m2; total footprint {total_km2:.2f} km2; computed/source area ratio median {ratio:.4f}')
for k, (label, lo, _) in enumerate(CLASSES):
    print(f'  {label:<22}{counts[k]:>8,}  {100 * counts[k] / N_VIEW:5.1f}%  {km2[k]:7.3f} km2')
print(f'densest 1 km square: origin ({SQ_X:.0f}, {SQ_Y:.0f}), {SQ_N:,} footprints; polygons drawn in inset: {len(sel):,}')
