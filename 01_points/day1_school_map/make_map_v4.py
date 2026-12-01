"""#30DayMapChallenge 2026 | Day 1: Points | Hargeisa's schools (a new Day 1, alongside the posted Day 1 maps).

Version 4: the urban polygon outline is very light (thin, pale, low opacity, no dark edge).
Version 3: the subtitle reads "Hargeisa primary and secondary schools map" (the private-share headline is no longer on the map).
Version 2: no country name on the map (the polygon is simply called "Urban Area Polygon") and a stronger polygon outline.

Draws one dot per placed school, coloured public or private, circles for primary and diamonds for secondary schools,
arranged inside the 0.01-degree cell (about 1.1 km) that the source coordinates are rounded to. Context: building
footprints (grey) over a toned Esri World Imagery basemap, in the Day 3 v4 template, with one zoom inset on the densest
block of schools. Reads the name-free files in data/ made by prepare_schools.py, the Day 3 building footprints and the
Esri JPEGs; writes outputs/Hargeisa_Schools_Day01_Points_v4[_600dpi].png. Needs only numpy and matplotlib (with its Pillow
dependency, for JPEG); no downloads. Set MAP_DPI (default 300) to export at another resolution, e.g. MAP_DPI=600.
"""
import csv, gzip, json, math, os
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
DPI = int(os.environ.get('MAP_DPI', '300'))      # 300 gives 3600 x 4200 px, 600 gives 7200 x 8400 px
OUT = OUTPUT / ('Hargeisa_Schools_Day01_Points_v4.png' if DPI == 300 else f'Hargeisa_Schools_Day01_Points_v4_{DPI}dpi.png')

DAY, PROMPT = '01', 'POINTS'                       # official 2026 list: Day 1 = Points
CITY = 'HARGEISA'
N_FOOTPRINTS = 190035                              # footprints in the Day 3 file

# ---------------------------------------------------------------- frame: the same as Days 2 and 3 (WGS 84 / UTM 38N, metres)
CRS_EPSG = 32638
CX, CY = 397000.0, 1055636.2
W = 27000.0
H = W * 7 / 6                                      # 6:7 portrait = 3600 x 4200 px at 300 dpi
XLIM = (CX - W / 2, CX + W / 2)
YLIM = (CY - H / 2, CY + H / 2)
TOP, BOT = 0.115, 0.135
VIEW = (XLIM[0], XLIM[1], YLIM[0] + H * BOT, YLIM[1] - H * TOP)    # the map window between the bands (xmin, xmax, ymin, ymax)

# Day 3 v4 template palette (neutral charcoal)
PAL = dict(bg='#242424', band='#141414', ink='#F2F2F2', muted='#A0A0A0', teal='#7DD8C8', rule='#3F3F3F')
PUBLIC, PRIVATE = '#7DD8C8', '#F0836B'             # teal and coral from the template ramp
TONE_MAP = dict(desat=0.85, strength=0.34)         # basemap toning, as Day 3 v4
OUTLINE = os.environ.get('OUTLINE_COLOUR', '#F4B860')       # urban polygon outline colour: pale amber from the template ramp
OUTLINE_LW = float(os.environ.get('OUTLINE_LW', '1.0'))        # line width in points
OUTLINE_ALPHA = float(os.environ.get('OUTLINE_ALPHA', '0.40'))  # opacity on the map; low, so the outline stays in the background
FOOT = (0.72, 0.72, 0.72)                          # building footprints: light grey, drawn faint

# ---------------------------------------------------------------- data + checks
def load_geojson(name):
    gj = json.loads((DATA / name).read_text())
    assert str(CRS_EPSG) in json.dumps(gj['crs']), (name, gj.get('crs'))
    return gj

cells = load_geojson('hargeisa_school_cells.geojson')['features']
urban = load_geojson('hargeisa_urban_area.geojson')['features'][0]['geometry']
totals = json.loads((DATA / 'hargeisa_school_totals.json').read_text())
with open(DATA / 'hargeisa_schools_placed.csv', newline='', encoding='utf-8') as fh:
    placed = list(csv.DictReader(fh))
assert 'name' not in ' '.join(placed[0].keys()).lower(), 'the placed-schools file must not carry school names'

CLASSES = (('primary', 'public'), ('primary', 'private'), ('secondary', 'public'), ('secondary', 'private'))
cell_rows = []
for f in cells:
    ring = np.asarray(f['geometry']['coordinates'][0])
    p = f['properties']
    n = {c: p[f'{c[0]}_{c[1]}'] for c in CLASSES}
    assert sum(n.values()) == p['schools']
    cell_rows.append(dict(id=p['cell_id'], i=round(p['lon'] * 100), j=round(p['lat'] * 100), n=n,
                          x0=ring[:, 0].min(), x1=ring[:, 0].max(), y0=ring[:, 1].min(), y1=ring[:, 1].max()))
for r in cell_rows:
    r['cx'], r['cy'] = (r['x0'] + r['x1']) / 2, (r['y0'] + r['y1']) / 2
n_placed = sum(sum(r['n'].values()) for r in cell_rows)
assert n_placed == len(placed) == totals['placed_schools'], (n_placed, len(placed), totals['placed_schools'])
per_class = {c: sum(r['n'][c] for r in cell_rows) for c in CLASSES}
for lv in ('primary', 'secondary'):                # the cells carry exactly what prepare_schools.py counted
    for ow in ('public', 'private'):
        assert per_class[(lv, ow)] == totals['levels'][lv]['placed_ownership'].get(ow.capitalize(), 0)
in_view = [VIEW[0] < r['cx'] < VIEW[1] and VIEW[2] < r['cy'] < VIEW[3] for r in cell_rows]
n_outside = sum(sum(r['n'].values()) for r, v in zip(cell_rows, in_view) if not v)
cell_rows = [r for r, v in zip(cell_rows, in_view) if v]
n_drawn = sum(sum(r['n'].values()) for r in cell_rows)
assert n_drawn + n_outside == n_placed

listed = {lv: totals['levels'][lv]['hargeisa_listed'] for lv in ('primary', 'secondary')}
own = {lv: totals['levels'][lv]['hargeisa_ownership'] for lv in ('primary', 'secondary')}
share_private = {lv: 100 * own[lv]['Private'] / listed[lv] for lv in listed}
n_listed = sum(listed.values())
somaliland_private = {lv: 100 * totals['levels'][lv]['somaliland_ownership']['Private'] / sum(totals['levels'][lv]['somaliland_ownership'].values())
                      for lv in listed}

# ---------------------------------------------------------------- waffle layout of the dots inside each cell
def grid_dims(k):
    cols = math.ceil(math.sqrt(k)); rows = math.ceil(k / cols)
    return cols, rows

max_cols = max(grid_dims(sum(r['n'].values()))[0] for r in cell_rows)
STEP = min(250.0, 1000.0 / max_cols)               # metres between dots; the same everywhere, so dot size is comparable
DIAM = 0.84 * STEP                                 # dot diameter in metres

def waffle(rs):
    """Dot positions per class for the given cells: one dot per school, in a small grid centred in its cell."""
    out = {c: [] for c in CLASSES}
    for r in rs:
        seq = [c for c in CLASSES for _ in range(r['n'][c])]        # primary public, primary private, secondary public, secondary private
        cols, rows = grid_dims(len(seq))
        for i, c in enumerate(seq):
            col, row = i % cols, i // cols
            out[c].append((r['cx'] + (col - (cols - 1) / 2) * STEP, r['cy'] + ((rows - 1) / 2 - row) * STEP))
    return out

dots = waffle(cell_rows)
assert sum(len(v) for v in dots.values()) == n_drawn

# ---------------------------------------------------------------- the zoom inset: the densest 3 x 3 block of cells, whole cells only
by_ij = {(r['i'], r['j']): r for r in cell_rows}
best = max(((sum(sum(by_ij[(i + di, j + dj)]['n'].values()) for di in (-1, 0, 1) for dj in (-1, 0, 1) if (i + di, j + dj) in by_ij), i, j)
            for (i, j) in by_ij), key=lambda t: t[0])
BLOCK_N, ci, cj = best
inset_cells = [by_ij[(ci + di, cj + dj)] for di in (-1, 0, 1) for dj in (-1, 0, 1) if (ci + di, cj + dj) in by_ij]
bx0, bx1 = min(r['x0'] for r in inset_cells), max(r['x1'] for r in inset_cells)
by0, by1 = min(r['y0'] for r in inset_cells), max(r['y1'] for r in inset_cells)
INSET_M = max(bx1 - bx0, by1 - by0) + 120.0                       # the block plus a 60 m margin, as a square
SQ_X, SQ_Y = (bx0 + bx1) / 2 - INSET_M / 2, (by0 + by1) / 2 - INSET_M / 2
assert VIEW[0] < SQ_X and SQ_X + INSET_M < VIEW[1] and VIEW[2] < SQ_Y and SQ_Y + INSET_M < VIEW[3]
n_inset = sum(sum(r['n'].values()) for r in inset_cells)
assert n_inset == BLOCK_N

# ---------------------------------------------------------------- building footprints (context only)
with gzip.open(DATA / 'hargeisa_buildings.geojson.gz', 'rt', encoding='utf-8') as fh:
    gj = json.load(fh)
assert str(CRS_EPSG) in json.dumps(gj['crs']) and len(gj['features']) == N_FOOTPRINTS
outer = []
for f in gj['features']:
    g = f['geometry']
    for rings in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]):
        outer.append(np.asarray(rings[0], float)[:, :2])        # outer ring only; courtyards do not matter for context
del gj
bb = np.array([[r[:, 0].min(), r[:, 0].max(), r[:, 1].min(), r[:, 1].max()] for r in outer])
mid_x, mid_y = (bb[:, 0] + bb[:, 1]) / 2, (bb[:, 2] + bb[:, 3]) / 2
foot_main = [outer[k] for k in np.flatnonzero((mid_x > VIEW[0]) & (mid_x < VIEW[1]) & (mid_y > VIEW[2]) & (mid_y < VIEW[3]))]
foot_inset = [outer[k] for k in np.flatnonzero((bb[:, 1] > SQ_X) & (bb[:, 0] < SQ_X + INSET_M) & (bb[:, 3] > SQ_Y) & (bb[:, 2] < SQ_Y + INSET_M))]

# ---------------------------------------------------------------- basemap imagery (Esri World Imagery, tiles saved in data/)
log = json.loads((DATA / 'esri_imagery_log.json').read_text())
ATTRIBUTION = log['service_copyright_text']
assert ATTRIBUTION and 'Esri' in ATTRIBUTION
BG_RGB = np.array([int(PAL['bg'][i:i + 2], 16) for i in (1, 3, 5)]) / 255.0

def tone(arr, desat, strength):
    """Desaturate, then blend toward the page colour so the dots stay readable."""
    img = arr.astype(float) / 255.0
    lum = img @ np.array([0.299, 0.587, 0.114])
    base = (1 - desat) * img + desat * lum[..., None]
    return np.clip(BG_RGB * (1 - strength) + base * strength, 0, 1)

tiles = [e for e in log['images'] if e['role'].startswith('map window tile')]
assert len(tiles) == 9
bx = np.array([e['bbox_epsg32638'] for e in tiles])
assert np.allclose([bx[:, 0].min(), bx[:, 1].min(), bx[:, 2].max(), bx[:, 3].max()], [VIEW[0], VIEW[2], VIEW[1], VIEW[3]], atol=0.01), \
    'the imagery tiles do not cover this map window; this map uses the Day 3 frame'
vint = [v['source_date'] for v in log['imagery_under_map_window']['sixty_cm_metadata_layer_10'] if v['source_date']]
Y0, Y1 = str(min(vint))[:4], str(max(vint))[:4]

# ---------------------------------------------------------------- draw
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(12, 14), dpi=DPI, facecolor=PAL['bg'])
ax = fig.add_axes([0, 0, 1, 1])
ax.set_axis_off()
TA = ax.transAxes

for e in tiles:                                    # basemap: nine tiles drawn at their own extents
    arr = plt.imread(DATA / Path(e['file']).name)
    assert arr.shape == (e['size_px'][1], e['size_px'][0], 3), (e['file'], arr.shape)
    x0_, y0_, x1_, y1_ = e['bbox_epsg32638']
    ax.imshow(tone(arr, **TONE_MAP), extent=(x0_, x1_, y0_, y1_), origin='upper', zorder=1, interpolation='antialiased')
ax.set_xlim(*XLIM); ax.set_ylim(*YLIM)
ax.set_aspect('equal')

ax.add_collection(PolyCollection(foot_main, facecolors=FOOT + (0.30,), edgecolors=FOOT + (0.30,), linewidths=0.1, zorder=2))
polys = urban['coordinates'] if urban['type'] == 'MultiPolygon' else [urban['coordinates']]
for p in polys:                                    # urban-area outline: the area schools were placed in
    for ring in p:
        ring = np.asarray(ring)
        ax.plot(ring[:, 0], ring[:, 1], color=OUTLINE, lw=OUTLINE_LW, alpha=OUTLINE_ALPHA, ls=(0, (6, 3)), zorder=2.5)
for r in cell_rows:                                # the 0.01-degree cells that hold schools
    ax.add_patch(Rectangle((r['x0'], r['y0']), r['x1'] - r['x0'], r['y1'] - r['y0'], fc=(1, 1, 1, 0.05), ec=(1, 1, 1, 0.42),
                           lw=0.5, zorder=3))
D_PT = DIAM / (W / (12 * 72))                      # dot diameter in points on the page
for lv, ow in CLASSES:
    xy = np.array(dots[(lv, ow)])
    ax.scatter(xy[:, 0], xy[:, 1], s=(D_PT if lv == 'primary' else 0.82 * D_PT) ** 2, marker='o' if lv == 'primary' else 'D',
               facecolor=PUBLIC if ow == 'public' else PRIVATE, edgecolor=PAL['band'], linewidth=0.45, zorder=5)

# zoom inset (lower left), with its window marked on the map
IW, IH = 2.9 / 12, 2.9 / 14
IX0, IY0 = 0.02, BOT + 0.065
ax.add_patch(Rectangle((SQ_X, SQ_Y), INSET_M, INSET_M, fill=False, ec='white', lw=1.1, zorder=11))
fx, fy = (SQ_X - XLIM[0]) / W, (SQ_Y - YLIM[0]) / H
ax.annotate('', xy=(SQ_X, SQ_Y), xycoords='data', xytext=(IX0 + IW, IY0 + IH), textcoords=TA, zorder=11,
            arrowprops=dict(arrowstyle='-', color='white', lw=0.8, alpha=0.65, shrinkA=0, shrinkB=0))
axi = fig.add_axes([IX0, IY0, IW, IH], facecolor=PAL['bg'])
for e in tiles:                                    # the same imagery under the inset
    arr = plt.imread(DATA / Path(e['file']).name)
    x0_, y0_, x1_, y1_ = e['bbox_epsg32638']
    if x1_ > SQ_X and x0_ < SQ_X + INSET_M and y1_ > SQ_Y and y0_ < SQ_Y + INSET_M:
        axi.imshow(tone(arr, **TONE_MAP), extent=(x0_, x1_, y0_, y1_), origin='upper', zorder=1, interpolation='antialiased')
axi.set_xlim(SQ_X, SQ_X + INSET_M); axi.set_ylim(SQ_Y, SQ_Y + INSET_M); axi.set_aspect('equal')
axi.set_xticks([]); axi.set_yticks([]); axi.set_zorder(20)
for s in axi.spines.values():
    s.set_edgecolor('white'); s.set_linewidth(1.4)
axi.add_collection(PolyCollection(foot_inset, facecolors=FOOT + (0.55,), edgecolors='none', zorder=2))
for r in inset_cells:
    axi.add_patch(Rectangle((r['x0'], r['y0']), r['x1'] - r['x0'], r['y1'] - r['y0'], fc=(1, 1, 1, 0.04), ec=(1, 1, 1, 0.55), lw=0.7, zorder=3))
D_PT_INSET = DIAM / (INSET_M / (2.9 * 72))
inset_dots = waffle(inset_cells)
for lv, ow in CLASSES:
    xy = np.array(inset_dots[(lv, ow)])
    if len(xy):
        axi.scatter(xy[:, 0], xy[:, 1], s=(D_PT_INSET if lv == 'primary' else 0.82 * D_PT_INSET) ** 2, marker='o' if lv == 'primary' else 'D',
                    facecolor=PUBLIC if ow == 'public' else PRIVATE, edgecolor=PAL['band'], linewidth=0.7, zorder=5)
fig.text(IX0, IY0 + IH + 0.006, f'Zoom  ·  densest 3 × 3 cells, each about 1.1 km\n{n_inset} schools placed in these 9 cells', ha='left', va='bottom',
         fontsize=8.4, color='white', linespacing=1.3, zorder=21, bbox=dict(boxstyle='square,pad=0.35', fc=PAL['band'], ec='none'))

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
ax.text(0.5, 1 - 0.096, 'Hargeisa primary and secondary schools map',
        transform=TA, ha='center', va='center', fontsize=15, color=PAL['muted'], zorder=13)

# legend + notes band
ax.add_patch(Rectangle((0, 0), 1, BOT, transform=TA, fc=PAL['band'], ec='none', zorder=12))
ax.plot([0, 1], [BOT] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
cols, rows = (0.045, 0.375, 0.705), (BOT - 0.021, BOT - 0.054)
items = [
    ('marker', 'o', PUBLIC, 'Public primary', f"{per_class[('primary', 'public')]} placed  ·  {own['primary']['Public']} listed"),
    ('marker', 'o', PRIVATE, 'Private primary', f"{per_class[('primary', 'private')]} placed  ·  {own['primary']['Private']} listed"),
    ('cell', None, None, '1 km cell', 'the source rounds coordinates to 0.01°'),
    ('marker', 'D', PUBLIC, 'Public secondary', f"{per_class[('secondary', 'public')]} placed  ·  {own['secondary']['Public']} listed"),
    ('marker', 'D', PRIVATE, 'Private secondary', f"{per_class[('secondary', 'private')]} placed  ·  {own['secondary']['Private']} listed"),
    ('dash', None, None, 'Urban Area Polygon', 'schools are placed only inside it'),
]
for k, (kind, mk, colr, label, sub) in enumerate(items):
    x0, yy = cols[k % 3], rows[k // 3]
    xm, ym = x0 + 0.013, yy - 0.004
    if kind == 'marker':
        ax.plot([xm], [ym], marker=mk, markersize=11 if mk == 'o' else 9, markerfacecolor=colr, markeredgecolor=PAL['band'],
                markeredgewidth=0.6, linestyle='none', transform=TA, zorder=13)
    elif kind == 'cell':
        ax.add_patch(Rectangle((xm - 0.0115, ym - 0.0115 * 12 / 14), 0.023, 0.023 * 12 / 14, transform=TA, fc=(1, 1, 1, 0.07),
                               ec=(1, 1, 1, 0.55), lw=0.8, zorder=13))
    else:
        ax.plot([xm - 0.015, xm + 0.015], [ym, ym], color=OUTLINE, lw=1.2, alpha=0.75, ls=(0, (6, 3)), transform=TA, zorder=13)
    ax.text(x0 + 0.04, yy, label, transform=TA, ha='left', va='center', fontsize=11.5, color='white', zorder=13)
    ax.text(x0 + 0.04, yy - 0.0125, sub, transform=TA, ha='left', va='center', fontsize=9, color=PAL['muted'], zorder=13)
notes = (
    f'Coordinates are rounded to 0.01° (about 1.1 km), so each dot sits inside its cell, not at the school. {n_placed} of the {n_listed} '
    f'listed schools could be placed, public ones less often.',
    f'SCHOOLS  Lists compiled for the authors’ climate-education study  ·  BUILDINGS  Google Open Buildings (grey, context only)'
    f'  ·  BASEMAP  Esri World Imagery, toned down; dates vary, {Y0}–{Y1}',
    f'{ATTRIBUTION}  ·  WGS 84 / UTM zone 38N (EPSG:32638)  ·  Urban Area Polygon',
)
for txt, yy, fs_ in zip(notes, (0.047, 0.030, 0.013), (8.6, 8.0, 8.0)):
    ax.text(0.045, yy, txt, transform=TA, ha='left', va='center', fontsize=fs_, color=PAL['muted'], zorder=13)

fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)
print(f'listed for Hargeisa district: {n_listed} (primary {listed["primary"]}, secondary {listed["secondary"]}); placed {n_placed} in {len(cells)} cells; '
      f'drawn {n_drawn}; placed but outside the frame {n_outside}')
for c in CLASSES:
    print(f'  {c[0]:<9} {c[1]:<8} placed {per_class[c]:>3}')
print(f"private share, Hargeisa district listing: primary {share_private['primary']:.1f}%, secondary {share_private['secondary']:.1f}%; "
      f"Somaliland-wide: primary {somaliland_private['primary']:.1f}%, secondary {somaliland_private['secondary']:.1f}%")
print(f'dot grid: spacing {STEP:.0f} m, diameter {DIAM:.0f} m = {D_PT:.1f} pt; busiest cell {max(sum(r["n"].values()) for r in cell_rows)} schools')
print(f'inset: {INSET_M / 1000:.2f} km square at E {SQ_X:.0f} / N {SQ_Y:.0f} around the densest 3 x 3 block of cells ({len(inset_cells)} cells, {n_inset} schools)')
