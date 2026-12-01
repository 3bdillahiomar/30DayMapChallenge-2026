"""#30DayMapChallenge 2026 | Day 3: Polygons | Mogadishu building footprints, version 1.

The Mogadishu counterpart of the Hargeisa Day 3 map (Hargeisa v4 look: neutral charcoal page, Esri World Imagery toned down under
the map and the insets, three 1 km insets, size classes in six colours). Footprints are drawn on top of the imagery; courtyards
are true holes, so the imagery shows through them.

Reads data/mogadishu_buildings.geojson.gz, data/mogadishu_airport.geojson, data/inset_squares.csv, the Esri JPEGs in data/,
data/esri_imagery_log.json (all made by find_insets.py and fetch_esri_imagery.py) and data/esri_imagery_dates_summary.json
(made by imagery_dates.py). Writes to outputs/: the PNG, Mogadishu_Buildings_Stats.csv, Mogadishu_Buildings_Insets.csv and
Mogadishu_Buildings_Key_numbers.json. No downloads. Needs only numpy and matplotlib (with its Pillow dependency, for JPEG).

Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px and a file name ending _600dpi).
With it unset, the output is the reviewed v1 PNG.
"""
import csv, json, os
from collections import defaultdict
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection, PatchCollection
from matplotlib.patches import Rectangle, PathPatch
from matplotlib.path import Path as MPath
from matplotlib import patheffects as pe
import common as c

DATA, OUTPUT, ROOT = c.DATA, c.OUTPUT, c.ROOT
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Mogadishu_Buildings_Day03_Polygons_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
OUT_STATS = OUTPUT / 'Mogadishu_Buildings_Stats.csv'
OUT_INSETS = OUTPUT / 'Mogadishu_Buildings_Insets.csv'
OUT_KEY = OUTPUT / 'Mogadishu_Buildings_Key_numbers.json'

XLIM, YLIM, VIEW, W, H, TOP, BOT = c.XLIM, c.YLIM, c.VIEW, c.W, c.H, c.TOP, c.BOT
CLASSES, LOWER, INSET_M = c.CLASSES, c.LOWER, c.INSET_M

# page colours (the Day 3 v4 'neutral' charcoal template): bg = map background and the colour the imagery is toned toward;
# band = title and legend bands; rule = thin lines; ink / muted / teal = text.
PAL = dict(bg='#242424', band='#141414', ink='#F2F2F2', muted='#A0A0A0', teal='#7DD8C8', rule='#3F3F3F')

# basemap toning: share of colour removed (1 = greyscale) and how much imagery shows through (1 = untouched)
TONE_MAP = dict(desat=0.85, strength=0.34)
TONE_INSET = dict(desat=0.80, strength=0.55)
INSET_ALPHA = 0.85                   # footprint opacity in the insets, so the imagery shows through slightly

# ---------------------------------------------------------------- data + checks
fp = c.load_footprints()
N = fp.n
outer, outer_feat, holes, hole_feat = fp.outer, fp.outer_feat, fp.holes, fp.hole_feat
area_geom, area_src, cx, cy = fp.area_geom, fp.area_src, fp.cx, fp.cy
ratio = float(np.median(area_geom / area_src))
assert 0.98 < ratio < 1.02, ratio                      # the source area field agrees with the geometry

has_hole = np.zeros(N, bool)
has_hole[hole_feat] = True
bb = np.array([[r[:, 0].min(), r[:, 0].max(), r[:, 1].min(), r[:, 1].max()] for r in outer])   # bounding box of every outer ring

# Footprints with courtyards become compound paths (outer rings counter-clockwise, holes clockwise), so the basemap shows
# through the holes. Every other footprint is a plain polygon.
def oriented(r, ccw):
    return r if (c.signed2(r) > 0) == ccw else r[::-1]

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

in_view = c.in_view_mask(cx, cy)                       # "in view" = bounding-box centre inside the map window between the bands
N_VIEW = int(in_view.sum())
N_OUT = N - N_VIEW
cls = np.digitize(area_src, LOWER[1:])                 # 0..5
counts = np.bincount(cls[in_view], minlength=len(CLASSES))
assert counts.sum() == N_VIEW
km2 = np.array([area_src[(cls == k) & in_view].sum() for k in range(len(CLASSES))]) / 1e6
median_m2 = float(np.median(area_src[in_view]))
n_dup_codes = N - len(set(fp.codes))
n_repeated_codes, n_identical_pairs = c.repeated_codes(fp)
assert n_repeated_codes == n_dup_codes                 # every repeated code occurs exactly twice

with open(OUT_STATS, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['size_class', 'lower_m2_inclusive', 'upper_m2_exclusive', 'buildings', 'share_of_in_view_pct',
                'footprint_km2', 'share_of_footprint_area_pct'])
    for k, (label, lo, _) in enumerate(CLASSES):
        hi = LOWER[k + 1] if k + 1 < len(CLASSES) else ''
        w.writerow([label, lo, hi, counts[k], f'{100 * counts[k] / N_VIEW:.1f}', f'{km2[k]:.3f}', f'{100 * km2[k] / km2.sum():.1f}'])
    w.writerow(['All footprints in the map window', 0, '', N_VIEW, '100.0', f'{km2.sum():.3f}', '100.0'])
    w.writerow(['Outside the map window (not drawn)', '', '', N_OUT, '', f'{area_src[~in_view].sum() / 1e6:.3f}', ''])
    w.writerow(['All footprints supplied', '', '', N, '', f'{area_src.sum() / 1e6:.3f}', ''])

# ---------------------------------------------------------------- the three insets
SQUARES = c.find_squares(cx, cy, in_view)
with open(DATA / 'inset_squares.csv', encoding='utf-8') as fh:                # the squares the imagery was fetched for
    saved = [(r['inset'], float(r['square_origin_e_m']), float(r['square_origin_n_m']), int(r['footprints_counted']))
             for r in csv.DictReader(fh)]
assert saved == [(s['name'], s['x'], s['y'], s['n']) for s in SQUARES], 'insets differ from data/inset_squares.csv; re-run fetch_esri_imagery.py'

air = json.loads((DATA / 'mogadishu_airport.geojson').read_text())['features'][0]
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

tiles = [e for e in log['images'] if e['role'].startswith('map window tile')]
assert len(tiles) == 9, len(tiles)
bx = np.array([e['bbox_epsg32638'] for e in tiles])
assert np.allclose([bx[:, 0].min(), bx[:, 1].min(), bx[:, 2].max(), bx[:, 3].max()], [VIEW[0], VIEW[2], VIEW[1], VIEW[3]], atol=0.01), \
    'imagery tiles do not cover the map window exactly; re-run fetch_esri_imagery.py'
inset_img = {e['role'].split()[0]: e for e in log['images'] if e['role'].endswith('inset (1 km square)')}
for sq in SQUARES:
    assert np.allclose(inset_img[sq['name']]['bbox_epsg32638'], [sq['x'], sq['y'], sq['x'] + INSET_M, sq['y'] + INSET_M], atol=0.01)
dates = json.loads((DATA / 'esri_imagery_dates_summary.json').read_text())        # imagery source years under the footprints
assert dates['footprints'] == N and dates['footprints_under_no_polygon'] == 0
Y0, Y1 = dates['first_year'], dates['last_year']

# ---------------------------------------------------------------- draw
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(12, 14), dpi=DPI, facecolor=PAL['bg'])
ax = fig.add_axes([0, 0, 1, 1])
ax.set_axis_off()
TA = ax.transAxes

for e in tiles:                                                                       # basemap: nine tiles drawn at their own extents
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

# airport (label placed over the sea, clear of the buildings)
ax.scatter([AX], [AY], s=70, marker='o', facecolor='white', edgecolor=PAL['band'], linewidth=1.6, zorder=9)
ax.annotate(f"{ap['air_name']}\n{ap['rwy_len_m']:,.0f} m paved runway", xy=(AX, AY), xytext=(38, -34),
            textcoords='offset points', ha='left', va='center', fontsize=8.6, color='white', linespacing=1.25,
            zorder=10, bbox=dict(boxstyle='square,pad=0.35', fc=PAL['band'], ec='none'),
            arrowprops=dict(arrowstyle='-', color='white', lw=0.7, alpha=0.7, shrinkA=0, shrinkB=4))

# insets: each is the densest 1 km square of its area, drawn at large scale in a page corner (the lower left is the city's
# south-west end, so it is not used)
IW, IH = 2.9 / 12, 2.9 / 14                                   # 2.9 in square, as page fractions
MX = 0.02                                                     # page margin
LAYOUT = {'Densest': (MX, 1 - TOP - 0.075 - IH),              # upper left, just above the square
          'North':   (1 - MX - IW, 1 - TOP - 0.075 - IH),     # upper right
          'East':    (1 - MX - IW, BOT + 0.065)}              # lower right, over the sea

def to_page(x, y):
    return (x - XLIM[0]) / W, (y - YLIM[0]) / H

hidden = np.zeros(N, bool)                                    # footprints (by centre) lying under an inset box on the main map
# (the Densest box covers part of the city's north-western fringe; the North and East boxes cover its sparse north-eastern edge)
for sq in SQUARES:
    x0, y0 = LAYOUT[sq['name']]
    SX, SY = sq['x'], sq['y']
    bx0, by0 = XLIM[0] + x0 * W, YLIM[0] + y0 * H
    hidden |= in_view & (cx >= bx0) & (cx <= bx0 + IW * W) & (cy >= by0) & (cy <= by0 + IH * H)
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
    fig.text(x0, y0 + IH + 0.006, f"{sq['name']}  ·  1 km × 1 km\n{sq['label2']}  ·  {sq['n']:,} buildings",
             ha='left', va='bottom', fontsize=8.4, color='white', linespacing=1.3, zorder=21,
             bbox=dict(boxstyle='square,pad=0.35', fc=PAL['band'], ec='none'))
N_HIDDEN = int(hidden.sum())

# scale bar (5 km, bottom right, below the lower-right inset) and north arrow (top centre, clear of the upper insets)
sx, sy = XLIM[1] - W * 0.05 - 5000, VIEW[2] + H * 0.020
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
ax.text(0.5, 1 - 0.022, f'#30DAYMAPCHALLENGE 2026  ·  DAY {c.DAY}  ·  {c.PROMPT}', transform=TA, ha='center',
        va='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
ax.text(0.5, 1 - 0.058, ' '.join(c.CITY), transform=TA, ha='center', va='center', fontsize=54,
        fontweight='bold', color=PAL['ink'], zorder=13)
ax.text(0.5, 1 - 0.096, f'{N_VIEW:,} building footprints  ·  median {median_m2:.0f} m²', transform=TA,
        ha='center', va='center', fontsize=15, color=PAL['muted'], zorder=13)

# legend + notes band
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
    f'BUILDINGS  Google Open Buildings  ·  BASEMAP  Esri World Imagery, toned down; source dates under the city vary, {Y0}–{Y1}'
    '  ·  AIRPORT LOCATION  SWALIM (FAO), cartographic use only',
    f'{ATTRIBUTION}  ·  WGS 84 / UTM 38N (EPSG:32638)  ·  all {N_VIEW:,} footprints are inside the frame; '
    f'the insets cover {N_HIDDEN:,} of them ({100 * N_HIDDEN / N_VIEW:.1f}%)',
)
assert N_OUT == 0, 'some footprints lie outside the frame; the third note line says all are inside'
for txt, yy, fs_ in zip(notes, (0.047, 0.030, 0.013), (8.6, 8.0, 8.0)):
    ax.text(0.045, yy, txt, transform=TA, ha='left', va='center', fontsize=fs_, color=PAL['muted'], zorder=13)

fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)

# ---------------------------------------------------------------- tables for the README and the metadata
with open(OUT_INSETS, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['inset', 'square_origin_e_m', 'square_origin_n_m', 'size_m', 'footprints_counted', 'median_footprint_m2',
                'share_200_m2_and_over_pct', 'share_500_m2_and_over_pct', 'polygons_drawn_incl_edge_crossers', 'rule'])
    for sq in SQUARES:
        inside = in_view & (cx >= sq['x']) & (cx < sq['x'] + INSET_M) & (cy >= sq['y']) & (cy < sq['y'] + INSET_M)
        a = area_src[inside]
        sq['median'], sq['s200'], sq['s500'] = float(np.median(a)), 100 * float((a >= 200).mean()), 100 * float((a >= 500).mean())
        w.writerow([sq['name'], f"{sq['x']:.0f}", f"{sq['y']:.0f}", f'{INSET_M:.0f}', sq['n'], f"{sq['median']:.1f}",
                    f"{sq['s200']:.1f}", f"{sq['s500']:.1f}", sq['drawn'],
                    sq['rule'] + '; 250 m grid, footprints counted by bounding-box centre'])
key = dict(footprints_supplied=N, footprints_in_view=N_VIEW, footprints_outside_frame=N_OUT, multipart=fp.n_multi,
           courtyard_holes=len(holes), footprints_with_courtyards=len(holed_path), duplicate_plus_codes=n_dup_codes,
           duplicate_pairs_with_identical_outline=n_identical_pairs,
           confidence_range=[round(float(fp.conf.min()), 3), round(float(fp.conf.max()), 3)],
           median_footprint_m2=round(median_m2, 1), total_footprint_km2=round(float(km2.sum()), 3),
           computed_over_source_area_ratio_median=round(ratio, 4),
           share_under_50_m2_pct=round(100 * float(counts[:2].sum()) / N_VIEW, 1),
           share_of_footprint_area_in_500_and_over_pct=round(100 * float(km2[5] / km2.sum()), 1),
           densest_square_share_of_footprints_pct=round(100 * SQUARES[0]['n'] / N_VIEW, 2),
           footprints_under_inset_boxes=N_HIDDEN, footprints_under_inset_boxes_pct=round(100 * N_HIDDEN / N_VIEW, 2),
           imagery_years_under_footprints=[Y0, Y1], dpi=DPI, png=OUT.name,
           insets=[{k: sq[k] for k in ('name', 'x', 'y', 'n', 'drawn', 'median', 's200', 's500', 'rule')} for sq in SQUARES])
OUT_KEY.write_text(json.dumps(key, indent=2), encoding='utf-8')
print(f'footprints supplied: {N:,} ({fp.n_multi} multipart, {len(holes)} courtyard holes); repeated plus codes: {n_dup_codes} '
      f'({n_identical_pairs} of the pairs have identical outlines; all kept)')
print(f'in view: {N_VIEW:,}; outside the frame: {N_OUT:,}; median {median_m2:.1f} m2; total footprint {km2.sum():.2f} km2; '
      f'computed/source area ratio {ratio:.4f}')
for k, (label, lo, _) in enumerate(CLASSES):
    print(f'  {label:<18}{counts[k]:>9,}  {100 * counts[k] / N_VIEW:5.1f}%  {km2[k]:7.3f} km2')
for sq in SQUARES:
    print(f"  inset {sq['name']:<8} E {sq['x']:,.0f} N {sq['y']:,.0f}  {sq['n']:,} footprints, {sq['drawn']:,} polygons drawn, median {sq['median']:.1f} m2")
print(f'footprints under the inset boxes on the main map: {N_HIDDEN:,} ({100 * N_HIDDEN / N_VIEW:.2f}%)')
print(f'imagery source years under the footprints: {Y0}-{Y1}; attribution: {ATTRIBUTION}')
