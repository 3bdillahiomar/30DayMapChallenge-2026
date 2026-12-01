"""#30DayMapChallenge 2026 | Day 3: Polygons | Hargeisa building footprints, version 4.

v4 = v3 with a neutral charcoal page colour in place of navy (saturated blue reads as water on a land map, and it
tinted the imagery blue). Only the palette changes; the footprint colours, frame, insets and legend are as in v3.
v3 = v2 (three insets) on an Esri World Imagery basemap, under the main map and under each inset. The
footprints, frame, size classes, insets and legend are unchanged. The imagery is toned down (desaturated and
darkened toward the page colour) so the size colours stay readable. Courtyards are now true holes, so the imagery
shows through them.

Reads data/hargeisa_buildings.geojson.gz, data/hargeisa_airport.geojson, the Esri JPEGs in data/ and
data/esri_imagery_log.json (all made by fetch_esri_imagery.py). Writes outputs/Hargeisa_Buildings_Day03_Polygons_v4.png.
The v1, v2 and v3 scripts and outputs are not touched. Needs only numpy and matplotlib (with its Pillow
dependency, for JPEG); no downloads.
Optional environment variables: MAP_DPI (default 300; 600 gives a 7200 x 8400 px page), MAP_BASEMAP ('standard', the
default, or 'hires', the 3.75 m per pixel tiles made by fetch_esri_imagery_hires.py) and MAP_PDF (1 also writes a vector
PDF). With none set, the output is the reviewed v4 PNG.
"""
import csv, gzip, json, os
from collections import defaultdict
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection, PatchCollection
from matplotlib.patches import Rectangle, PathPatch
from matplotlib.path import Path as MPath
from matplotlib import patheffects as pe

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
OUTPUT = ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))     # export resolution: 300 gives 3600 x 4200 px, 600 gives 7200 x 8400 px
BASEMAP = os.environ.get('MAP_BASEMAP', 'standard')   # 'standard': 7.5 m per pixel tiles (as v3); 'hires': 3.75 m per pixel
assert BASEMAP in ('standard', 'hires'), BASEMAP
MAKE_PDF = os.environ.get('MAP_PDF', '0') == '1'      # also write a vector PDF
USE_MOSAIC = BASEMAP == 'hires' or MAKE_PDF           # one image instead of tiles, so PDF viewers show no seams
STEM = 'Hargeisa_Buildings_Day03_Polygons_v4'
TAG = ('' if DPI == 300 else f'_{DPI}dpi') + ('_hires-basemap' if BASEMAP == 'hires' else '')
OUT = OUTPUT / f'{STEM}{TAG}.png'
OUT_PDF = OUTPUT / (STEM + ('_hires-basemap' if BASEMAP == 'hires' else '') + '.pdf')
V1_STATS = OUTPUT / 'Hargeisa_Buildings_Stats.csv'          # written by make_map.py; read as a cross-check only
V2_INSETS = OUTPUT / 'Hargeisa_Buildings_Insets_v2.csv'     # written by make_map_v2.py; read as a cross-check only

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

# page colours: bg = map background and the colour the imagery is toned toward; band = title and legend bands;
# rule = thin lines; ink / muted / teal = text. 'navy' is the v1-v3 palette, kept for comparison.
PALETTES = {
    'navy':    dict(bg='#0B2436', band='#06141E', ink='#F2F5EF', muted='#8FA8B8', teal='#7DD8C8', rule='#2A4557'),
    'cool':    dict(bg='#262A2E', band='#15181B', ink='#F2F5EF', muted='#9BA4AA', teal='#7DD8C8', rule='#3C4349'),
    'warm':    dict(bg='#2B2927', band='#181716', ink='#F3F1EC', muted='#A59F96', teal='#7DD8C8', rule='#47433E'),
    'neutral': dict(bg='#242424', band='#141414', ink='#F2F2F2', muted='#A0A0A0', teal='#7DD8C8', rule='#3F3F3F'),
}
PALETTE = 'neutral'
PAL = PALETTES[PALETTE]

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

# basemap toning: share of colour removed (1 = greyscale) and how much imagery shows through (1 = untouched)
TONE_MAP = dict(desat=0.85, strength=0.34)
TONE_INSET = dict(desat=0.80, strength=0.55)
INSET_ALPHA = 0.85                   # footprint opacity in the insets, so the imagery shows through slightly

# ---------------------------------------------------------------- data + checks (as v1/v2)
with gzip.open(DATA / 'hargeisa_buildings.geojson.gz', 'rt', encoding='utf-8') as fh:
    gj = json.load(fh)
assert str(CRS_EPSG) in json.dumps(gj['crs']), gj.get('crs')
feats = gj['features']
N = len(feats)
assert N == N_EXPECTED, f'expected {N_EXPECTED} footprints, found {N}'

def signed2(r):                       # twice the signed area; positive = counter-clockwise
    return np.dot(r[:-1, 0], r[1:, 1]) - np.dot(r[1:, 0], r[:-1, 1])

outer, outer_feat, holes, hole_feat = [], [], [], []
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
            s = abs(signed2(r)) / 2
            if k == 0:
                outer.append(r); outer_feat.append(i); a += s
            else:
                holes.append(r); hole_feat.append(i); a -= s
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
hole_feat = np.asarray(hole_feat)
has_hole = np.zeros(N, bool)
has_hole[hole_feat] = True
bb = np.array([[r[:, 0].min(), r[:, 0].max(), r[:, 1].min(), r[:, 1].max()] for r in outer])
cx = np.zeros(N); cy = np.zeros(N)
first = {}
for j, i in enumerate(outer_feat):
    first.setdefault(i, j)
for i, j in first.items():
    cx[i], cy[i] = (bb[j, 0] + bb[j, 1]) / 2, (bb[j, 2] + bb[j, 3]) / 2

# Footprints with courtyards become compound paths (outer rings counter-clockwise, holes clockwise), so the
# basemap shows through the holes. Every other footprint is a plain polygon.
def oriented(r, ccw):
    return r if (signed2(r) > 0) == ccw else r[::-1]

rings_of = defaultdict(list)
for j, i in enumerate(outer_feat):
    if has_hole[i]:
        rings_of[i].append(oriented(outer[j], True))
for h, i in zip(holes, hole_feat):
    rings_of[i].append(oriented(h, False))
holed_path = {}
for i, rings in rings_of.items():
    verts = np.concatenate(rings)
    codes_ = np.concatenate([[MPath.MOVETO] + [MPath.LINETO] * (len(r) - 2) + [MPath.CLOSEPOLY] for r in rings])
    holed_path[i] = MPath(verts, codes_)
assert len(holed_path) == int(has_hole.sum())

# "in view" = bounding-box centre inside the map window between the bands (as v1/v2)
in_view = (cx > VIEW[0]) & (cx < VIEW[1]) & (cy > VIEW[2]) & (cy < VIEW[3])
N_VIEW = int(in_view.sum())
N_OUT = N - N_VIEW

cls = np.digitize(area_src, LOWER[1:])                 # 0..5
counts = np.bincount(cls[in_view], minlength=len(CLASSES))
assert counts.sum() == N_VIEW
median_m2 = float(np.median(area_src[in_view]))
n_dup_codes = N - len(set(codes))

if V1_STATS.exists():                                  # the data must be exactly what v1 and v2 were built from
    with open(V1_STATS, encoding='utf-8') as fh:
        v1 = list(csv.DictReader(fh))
    assert [int(r['buildings']) for r in v1[:len(CLASSES)]] == counts.tolist(), 'class counts differ from v1'
    assert int(v1[len(CLASSES)]['buildings']) == N_VIEW, 'in-view count differs from v1'

# ---------------------------------------------------------------- the three insets (as v2)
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
    SQUARES.append(dict(name=name, x=x, y=y, n=n))
    assert VIEW[0] < x and x + INSET_M < VIEW[1] and VIEW[2] < y and y + INSET_M < VIEW[3]
assert (SQUARES[0]['x'], SQUARES[0]['y'], SQUARES[0]['n']) == (397250.0, 1057500.0, 4942), 'central inset differs from v1'
if V2_INSETS.exists():                                  # same three squares as v2
    with open(V2_INSETS, encoding='utf-8') as fh:
        v2 = list(csv.DictReader(fh))
    assert [(r['inset'], float(r['square_origin_e_m']), float(r['square_origin_n_m']), int(r['footprints_counted'])) for r in v2] == \
           [(s['name'], s['x'], s['y'], s['n']) for s in SQUARES], 'insets differ from v2'

air = json.loads((DATA / 'hargeisa_airport.geojson').read_text())['features'][0]
AX, AY = air['geometry']['coordinates']
ap = air['properties']
assert VIEW[0] < AX < VIEW[1] and VIEW[2] < AY < VIEW[3]

# ---------------------------------------------------------------- basemap imagery (Esri World Imagery, from the log)
log = json.loads((DATA / 'esri_imagery_log.json').read_text())
ATTRIBUTION = log['service_copyright_text']
assert ATTRIBUTION and 'Esri' in ATTRIBUTION
BG_RGB = np.array([int(PAL['bg'][i:i + 2], 16) for i in (1, 3, 5)]) / 255.0

def tone(arr, desat, strength):
    """Desaturate, then blend toward the page colour so the footprint colours stay readable."""
    img = arr.astype(float) / 255.0
    lum = img @ np.array([0.299, 0.587, 0.114])
    base = (1 - desat) * img + desat * lum[..., None]
    return np.clip(BG_RGB * (1 - strength) + base * strength, 0, 1)

def load(entry):
    arr = plt.imread(ROOT / entry['file'])
    assert arr.shape == (entry['size_px'][1], entry['size_px'][0], 3), (entry['file'], arr.shape)
    return arr, entry['bbox_epsg32638']

tile_log = log if BASEMAP == 'standard' else json.loads((DATA / 'esri_imagery_log_hires.json').read_text())
assert tile_log['service_copyright_text'] == ATTRIBUTION
tiles = [e for e in tile_log['images'] if e['role'].startswith('map window tile')]
assert len(tiles) == (9 if BASEMAP == 'standard' else 36), len(tiles)
bx = np.array([e['bbox_epsg32638'] for e in tiles])
assert np.allclose([bx[:, 0].min(), bx[:, 1].min(), bx[:, 2].max(), bx[:, 3].max()], [VIEW[0], VIEW[2], VIEW[1], VIEW[3]], atol=0.01), \
    'imagery tiles do not cover the map window exactly; re-run fetch_esri_imagery.py'
inset_img = {e['role'].split()[0]: e for e in log['images'] if e['role'].endswith('inset (1 km square)')}
for sq in SQUARES:
    assert np.allclose(inset_img[sq['name']]['bbox_epsg32638'], [sq['x'], sq['y'], sq['x'] + INSET_M, sq['y'] + INSET_M], atol=0.01)
vint = [v['source_date'] for v in log['imagery_under_map_window']['sixty_cm_metadata_layer_10'] if v['source_date']]
Y0, Y1 = str(min(vint))[:4], str(max(vint))[:4]            # imagery source years under the map window

# ---------------------------------------------------------------- draw
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(12, 14), dpi=DPI, facecolor=PAL['bg'])
ax = fig.add_axes([0, 0, 1, 1])
ax.set_axis_off()
TA = ax.transAxes

if USE_MOSAIC:                                                 # basemap: all tiles merged into one image
    rows_y = sorted({round(e['bbox_epsg32638'][3], 3) for e in tiles}, reverse=True)      # top row first
    cols_x = sorted({round(e['bbox_epsg32638'][0], 3) for e in tiles})
    grid = {(rows_y.index(round(e['bbox_epsg32638'][3], 3)), cols_x.index(round(e['bbox_epsg32638'][0], 3))): e for e in tiles}
    assert len(grid) == len(tiles) == len(rows_y) * len(cols_x), 'tiles do not form a complete grid'
    mosaic = np.vstack([np.hstack([(tone(load(grid[r, c])[0], **TONE_MAP) * 255 + 0.5).astype(np.uint8)
                                   for c in range(len(cols_x))]) for r in range(len(rows_y))])
    ax.imshow(mosaic, extent=(VIEW[0], VIEW[1], VIEW[2], VIEW[3]), origin='upper', zorder=1, interpolation='antialiased')
for e in ([] if USE_MOSAIC else tiles):                                                # basemap: nine tiles drawn at their own extents
    arr, (x0_, y0_, x1_, y1_) = load(e)
    ax.imshow(tone(arr, **TONE_MAP), extent=(x0_, x1_, y0_, y1_), origin='upper', zorder=1, interpolation='antialiased')
ax.set_xlim(*XLIM); ax.set_ylim(*YLIM)
ax.set_aspect('equal')

for k, (label, lo, colour) in enumerate(CLASSES):            # small first, large on top
    js = np.flatnonzero((cls[outer_feat] == k) & in_view[outer_feat] & ~has_hole[outer_feat])
    ax.add_collection(PolyCollection([outer[j] for j in js], facecolors=colour, edgecolors=colour, linewidths=0.10,
                                     antialiaseds=True, zorder=3 + k * 0.1))
    fs = np.flatnonzero(has_hole & (cls == k) & in_view)
    ax.add_collection(PatchCollection([PathPatch(holed_path[i]) for i in fs], facecolors=colour, edgecolors=colour,
                                      linewidths=0.10, zorder=3 + k * 0.1))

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
    arr, _ = load(inset_img[sq['name']])
    axi.imshow(tone(arr, **TONE_INSET), extent=(SX, SX + INSET_M, SY, SY + INSET_M), origin='upper', zorder=1,
               interpolation='antialiased')
    axi.set_xlim(SX, SX + INSET_M); axi.set_ylim(SY, SY + INSET_M); axi.set_aspect('equal')
    axi.set_xticks([]); axi.set_yticks([]); axi.set_zorder(20)
    for s in axi.spines.values():
        s.set_edgecolor('white'); s.set_linewidth(1.4)
    sel = np.flatnonzero((bb[:, 1] > SX) & (bb[:, 0] < SX + INSET_M) & (bb[:, 3] > SY) & (bb[:, 2] < SY + INSET_M))
    sq['drawn'] = len(sel)
    for k, (label, lo, colour) in enumerate(CLASSES):
        js = [j for j in sel if cls[outer_feat[j]] == k and not has_hole[outer_feat[j]]]
        axi.add_collection(PolyCollection([outer[j] for j in js], facecolors=colour, edgecolors=PAL['bg'], linewidths=0.35,
                                          alpha=INSET_ALPHA, zorder=3))
        fs = sorted({outer_feat[j] for j in sel if cls[outer_feat[j]] == k and has_hole[outer_feat[j]]})
        axi.add_collection(PatchCollection([PathPatch(holed_path[i]) for i in fs], facecolors=colour, edgecolors=PAL['bg'],
                                           linewidths=0.35, alpha=INSET_ALPHA, zorder=3))
    axi.plot([SX + 40, SX + 240], [SY + 45] * 2, color='white', lw=2.0, solid_capstyle='butt', zorder=6,
             path_effects=[pe.Stroke(linewidth=4.0, foreground=PAL['band']), pe.Normal()])
    axi.text(SX + 140, SY + 75, '200 m', ha='center', va='bottom', fontsize=8, color='white', zorder=6,
             path_effects=[pe.withStroke(linewidth=3, foreground=PAL['band'])])
    fig.text(x0, y0 + IH + 0.006, f"{sq['name']}  ·  1 km × 1 km\ndensest square  ·  {sq['n']:,} buildings",
             ha='left', va='bottom', fontsize=8.4, color='white', linespacing=1.3, zorder=21,
             bbox=dict(boxstyle='square,pad=0.35', fc=PAL['band'], ec='none'))

# scale bar (5 km, bottom right) and north arrow (top, left of centre, clear of the upper insets)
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

# legend + notes band (legend rows sit slightly higher than in v2 to make room for a third note line)
ax.add_patch(Rectangle((0, 0), 1, BOT, transform=TA, fc=PAL['band'], ec='none', zorder=12))
ax.plot([0, 1], [BOT] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
cols, rows = (0.045, 0.375, 0.705), (BOT - 0.021, BOT - 0.054)
SW, SH = 0.026, 0.026 * 12 / 14                             # square swatch, equal sides on the page
for k in range(len(CLASSES)):                              # smallest first, reading order across the rows
    x0, yy = cols[k % 3], rows[k // 3]
    ax.add_patch(Rectangle((x0, yy - SH / 2 - 0.004), SW, SH, transform=TA, fc=CLASSES[k][2], ec='none', zorder=13))
    ax.text(x0 + 0.04, yy, CLASSES[k][0], transform=TA, ha='left', va='center', fontsize=11.5, color='white', zorder=13)
    ax.text(x0 + 0.04, yy - 0.0125, f'{counts[k]:,} buildings  ·  {100 * counts[k] / N_VIEW:.1f}%', transform=TA,
            ha='left', va='center', fontsize=9, color=PAL['muted'], zorder=13)
notes = (
    'Footprints are machine-detected from satellite imagery, not a cadastre: small ones may be sheds, and dense '
    'areas can merge or split buildings. Size is footprint area, not use.',
    f'BUILDINGS  Google Open Buildings  ·  BASEMAP  Esri World Imagery, toned down; source dates vary, {Y0}–{Y1}'
    '  ·  AIRPORT LOCATION  SWALIM (FAO), cartographic use only',
    f'{ATTRIBUTION}  ·  WGS 84 / UTM zone 38N (EPSG:32638)  ·  {N_OUT:,} outlying footprints beyond the frame are not drawn',
)
for txt, yy, fs_ in zip(notes, (0.047, 0.030, 0.013), (8.6, 8.0, 8.0)):
    ax.text(0.045, yy, txt, transform=TA, ha='left', va='center', fontsize=fs_, color=PAL['muted'], zorder=13)

fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)
if MAKE_PDF:
    plt.rcParams['pdf.fonttype'] = 42                    # embed text as TrueType, so it stays selectable and editable
    fig.savefig(OUT_PDF, facecolor=PAL['bg'], metadata={'Title': 'Hargeisa building footprints | #30DayMapChallenge 2026 Day 3',
                                                       'CreationDate': None})    # no date, so the file is reproducible
    print('saved', OUT_PDF)
print(f'footprints supplied: {N:,}; in view: {N_VIEW:,}; outside the frame (not drawn): {N_OUT:,}; in-view median {median_m2:.1f} m2')
print(f'compound (courtyard) footprints: {len(holed_path)}; class counts match v1: {V1_STATS.exists()}; insets match v2: {V2_INSETS.exists()}')
print(f'imagery ({BASEMAP}): {len(tiles)} map tiles + {len(inset_img)} inset images; source dates {Y0}-{Y1}; attribution: {ATTRIBUTION}')
