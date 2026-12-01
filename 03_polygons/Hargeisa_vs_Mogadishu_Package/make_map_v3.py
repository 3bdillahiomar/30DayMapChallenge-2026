"""#30DayMapChallenge 2026 | Day 3: Polygons | Hargeisa vs Mogadishu, building footprints at one scale, version 3.

v3 = v2 (no data numbers on the page) on an Esri World Imagery basemap, in the look of the Hargeisa Day 3 v4 map: the imagery is
desaturated and darkened toward the page colour under each map panel and under each densest-square inset, so the size colours stay
readable; footprints are drawn on top (85% opaque in the insets, where courtyards are true holes). Frame, scale, colours, squares
and data are unchanged from v1 and v2. The Esri credit and the imagery dates under each city's footprints are printed in the notes.

Reads the footprint and airport files and the Esri JPEGs and log in data/ (made by fetch_esri_imagery.py) and
data/esri_imagery_dates_summary.json (made by imagery_dates.py). Writes outputs/Hargeisa_vs_Mogadishu_Buildings_Day03_Polygons_v3.png.
No downloads. Needs only numpy and matplotlib (with its Pillow dependency, for JPEG). Optional environment variable MAP_DPI
(default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px and a file name ending _600dpi).
"""
import json, os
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
STEM = 'Hargeisa_vs_Mogadishu_Buildings_Day03_Polygons_v3'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL, CLASSES, LOWER, INSET_M = c.PAL, c.CLASSES, c.LOWER, c.INSET_M
PW, PH, TOP, BOT, M_PER_IN = c.PW, c.PH, c.TOP, c.BOT, c.M_PER_IN
MAP_X, MAP_W, ROW_H, COL_X, COL_W = c.MAP_X, c.MAP_W, c.ROW_H, c.COL_X, c.COL_W
CITIES = c.CITIES
assert abs(COL_X + COL_W - (PW - 0.30)) < 1e-9 and abs(MAP_X + MAP_W + 0.20 - COL_X) < 1e-9
assert c.ROW_TOP[1] - ROW_H > PH * BOT, 'panels run into the legend band'

# basemap toning: share of colour removed (1 = greyscale) and how much imagery shows through (1 = untouched); as Hargeisa v4
TONE_MAP = dict(desat=0.85, strength=0.34)
TONE_INSET = dict(desat=0.80, strength=0.55)
INSET_ALPHA = 0.85                                   # footprint opacity in the insets, so the imagery shows through slightly
LW_CITY = float(os.environ.get('MAP_LW', '0.2'))     # footprint outline on the panels, points (wider than the footprints at this scale)

# ---------------------------------------------------------------- data + checks
for ct in CITIES:
    fp = c.load(DATA / ct['file'], ct['n'])
    ct['fp'] = fp
    ct['cls'] = np.digitize(fp.area, LOWER[1:])
    ct['km2'] = float(fp.area.sum() / 1e6)
    assert abs(ct['km2'] - ct['km2_expected']) < 0.0015, (ct['name'], ct['km2'])
    drawn = (fp.cx >= ct['xlim'][0]) & (fp.cx <= ct['xlim'][1]) & (fp.cy >= ct['ylim'][0]) & (fp.cy <= ct['ylim'][1])
    ct['drawn'], ct['n_drawn'], ct['n_not_drawn'] = drawn, int(drawn.sum()), int((~drawn).sum())
    ct['sq'] = c.densest_square(fp.cx, fp.cy)
    assert ct['sq'] == ct['sq_expected'], (ct['name'], ct['sq'])        # the same square as on the Day 3 single-city map
    air = json.loads((DATA / ct['airport']).read_text())['features'][0]
    ct['air_xy'], ct['air'] = air['geometry']['coordinates'], air['properties']
    assert ct['xlim'][0] < ct['air_xy'][0] < ct['xlim'][1] and ct['ylim'][0] < ct['air_xy'][1] < ct['ylim'][1]
key = json.loads((OUTPUT / 'Hargeisa_vs_Mogadishu_Key_numbers.json').read_text())['cities']          # v1's record of the frames
for ct in CITIES:                                                           # the panels are exactly those of v1 and v2
    assert [round(v, 1) for v in ct['xlim']] == key[ct['name']]['panel_xlim_m'] and [round(v, 1) for v in ct['ylim']] == key[ct['name']]['panel_ylim_m']
    assert ct['n_drawn'] == key[ct['name']]['drawn_in_panel'] and ct['n_not_drawn'] == key[ct['name']]['not_drawn']
assert CITIES[1]['n_not_drawn'] == 0, 'the notes say only Hargeisa has footprints beyond its panel'

# ---------------------------------------------------------------- basemap imagery (Esri World Imagery, from the log)
log = json.loads((DATA / 'esri_imagery_log.json').read_text())
ATTRIBUTION = log['service_copyright_text']
assert ATTRIBUTION and 'Esri' in ATTRIBUTION
dates = json.loads((DATA / 'esri_imagery_dates_summary.json').read_text())
BG_RGB = np.array([int(PAL['bg'][i:i + 2], 16) for i in (1, 3, 5)]) / 255.0


def tone(arr, desat, strength):
    """Desaturate, then blend toward the page colour so the footprint colours stay readable."""
    img = arr.astype(float) / 255.0
    lum = img @ np.array([0.299, 0.587, 0.114])
    base = (1 - desat) * img + desat * lum[..., None]
    return np.clip(BG_RGB * (1 - strength) + base * strength, 0, 1)


def load_img(entry):
    arr = plt.imread(ROOT / entry['file'])
    assert arr.shape == (entry['size_px'][1], entry['size_px'][0], 3), (entry['file'], arr.shape)
    return arr, entry['bbox_epsg32638']


for ct in CITIES:
    ct['tiles'] = [e for e in log['images'] if e['role'].startswith(f"{ct['name']} map panel tile")]
    assert len(ct['tiles']) == 12, (ct['name'], len(ct['tiles']))
    bx = np.array([e['bbox_epsg32638'] for e in ct['tiles']])
    assert np.allclose([bx[:, 0].min(), bx[:, 1].min(), bx[:, 2].max(), bx[:, 3].max()],
                       [ct['xlim'][0], ct['ylim'][0], ct['xlim'][1], ct['ylim'][1]], atol=0.01), \
        f"{ct['name']}: imagery tiles do not cover the panel exactly; re-run fetch_esri_imagery.py"
    ct['inset_img'] = next(e for e in log['images'] if e['role'] == f"{ct['name']} densest square inset (1 km square)")
    sx, sy, _ = ct['sq']
    assert np.allclose(ct['inset_img']['bbox_epsg32638'], [sx, sy, sx + INSET_M, sy + INSET_M], atol=0.01)
    assert dates[ct['name']]['footprints_drawn'] == ct['n_drawn'] and dates[ct['name']]['footprints_under_no_polygon'] == 0
    ct['years'] = (dates[ct['name']]['first_year'], dates[ct['name']]['last_year'])


def oriented(r, ccw):
    return r if (c.signed2(r) > 0) == ccw else r[::-1]


# ---------------------------------------------------------------- draw
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
page = fig.add_axes([0, 0, 1, 1])
page.set_axis_off(); page.set_xlim(0, 1); page.set_ylim(0, 1)
TA = page.transAxes


def fr(x, y, w, h):
    return [x / PW, y / PH, w / PW, h / PH]


STROKE = lambda lw: [pe.Stroke(linewidth=lw, foreground=PAL['band']), pe.Normal()]

for ct in CITIES:
    fp, rt = ct['fp'], ct['row_top']
    rb = rt - ROW_H
    axm = fig.add_axes(fr(MAP_X, rb, MAP_W, ROW_H), facecolor=PAL['bg'])
    for e in ct['tiles']:                                                       # basemap: twelve tiles drawn at their own extents
        arr, (x0_, y0_, x1_, y1_) = load_img(e)
        axm.imshow(tone(arr, **TONE_MAP), extent=(x0_, x1_, y0_, y1_), origin='upper', zorder=1, interpolation='antialiased')
    axm.set_xlim(*ct['xlim']); axm.set_ylim(*ct['ylim']); axm.set_aspect('equal'); axm.set_xticks([]); axm.set_yticks([])
    for s in axm.spines.values():
        s.set_edgecolor(PAL['rule']); s.set_linewidth(1.0)
    rows_cls = ct['cls'][fp.outer_feat]
    on_map = ct['drawn'][fp.outer_feat]
    for k, (label, lo, colour) in enumerate(CLASSES):                         # small classes first, large on top
        js = np.flatnonzero((rows_cls == k) & on_map)
        axm.add_collection(PolyCollection([fp.outer[j] for j in js], facecolors=colour, edgecolors=colour, linewidths=LW_CITY,
                                          antialiaseds=True, zorder=3 + k * 0.1))
    sx, sy, sn = ct['sq']
    axm.add_patch(Rectangle((sx, sy), INSET_M, INSET_M, fill=False, ec='white', lw=1.3, zorder=11))
    ax_, ay_ = ct['air_xy']                                                     # airport dot and label
    axm.scatter([ax_], [ay_], s=34, marker='o', facecolor='white', edgecolor=PAL['band'], linewidth=1.2, zorder=9)
    axm.annotate(ct['air']['air_name'], xy=(ax_, ay_), xytext=(16, -18), textcoords='offset points', ha='left', va='center',
                 fontsize=7.6, color='white', zorder=10, bbox=dict(boxstyle='square,pad=0.3', fc=PAL['band'], ec='none'),
                 arrowprops=dict(arrowstyle='-', color='white', lw=0.6, alpha=0.7, shrinkA=0, shrinkB=3))
    bx, by = ct['xlim'][1] - 0.30 * M_PER_IN - 5000, ct['ylim'][0] + 0.32 * M_PER_IN      # 5 km scale bar, bottom right
    axm.plot([bx, bx + 5000], [by, by], color='white', lw=2.0, solid_capstyle='butt', zorder=11, path_effects=STROKE(4.0))
    for xx in (bx, bx + 5000):
        axm.plot([xx, xx], [by - 220, by + 220], color='white', lw=1.1, zorder=11, path_effects=STROKE(3.0))
    axm.text(bx + 2500, by + 380, '5 km', ha='center', va='bottom', fontsize=8.5, color='white', zorder=11,
             path_effects=[pe.withStroke(linewidth=3, foreground=PAL['band'])])
    nxm, nym = ct['xlim'][1] - 0.30 * M_PER_IN, ct['ylim'][1] - 0.78 * M_PER_IN             # north arrow, top right
    axm.annotate('', xy=(nxm, nym + 0.50 * M_PER_IN), xytext=(nxm, nym), zorder=11,
                 arrowprops=dict(arrowstyle='-|>', color='white', lw=1.2, mutation_scale=11, path_effects=STROKE(3.0)))
    axm.text(nxm, nym - 0.06 * M_PER_IN, 'N', ha='center', va='top', fontsize=8.5, color='white', zorder=11,
             path_effects=[pe.withStroke(linewidth=3, foreground=PAL['band'])])

    # right column: the densest square level with the bottom of the panel, the city name just above it
    page.text(COL_X / PW, (rb + COL_W + 0.62) / PH, ' '.join(ct['name'].upper()), transform=TA, ha='left', va='bottom', fontsize=17,
              fontweight='bold', color=PAL['ink'])
    it, ib = rb + COL_W, rb
    axi = fig.add_axes(fr(COL_X, ib, COL_W, COL_W), facecolor=PAL['bg'])
    arr, _ = load_img(ct['inset_img'])
    axi.imshow(tone(arr, **TONE_INSET), extent=(sx, sx + INSET_M, sy, sy + INSET_M), origin='upper', zorder=1, interpolation='antialiased')
    axi.set_xlim(sx, sx + INSET_M); axi.set_ylim(sy, sy + INSET_M); axi.set_aspect('equal'); axi.set_xticks([]); axi.set_yticks([])
    for s in axi.spines.values():
        s.set_edgecolor('white'); s.set_linewidth(1.4)
    sel = np.flatnonzero((fp.bb[:, 1] > sx) & (fp.bb[:, 0] < sx + INSET_M) & (fp.bb[:, 3] > sy) & (fp.bb[:, 2] < sy + INSET_M))
    sel_feats = {int(fp.outer_feat[j]) for j in sel}
    has_hole = {int(f) for f in fp.hole_feat} & sel_feats
    rings_of = defaultdict(list)                                                # courtyards become true holes, so the imagery shows through
    for j, f in enumerate(fp.outer_feat):
        if int(f) in has_hole:
            rings_of[int(f)].append(oriented(fp.outer[j], True))
    for h, f in zip(fp.holes, fp.hole_feat):
        if int(f) in has_hole:
            rings_of[int(f)].append(oriented(h, False))
    holed = {}
    for f, rings in rings_of.items():
        verts = np.concatenate(rings)
        codes_ = np.concatenate([[MPath.MOVETO] + [MPath.LINETO] * (len(r) - 2) + [MPath.CLOSEPOLY] for r in rings])
        holed[f] = MPath(verts, codes_)
    for k, (label, lo, colour) in enumerate(CLASSES):
        js = [j for j in sel if ct['cls'][fp.outer_feat[j]] == k and int(fp.outer_feat[j]) not in has_hole]
        axi.add_collection(PolyCollection([fp.outer[j] for j in js], facecolors=colour, edgecolors=PAL['bg'], linewidths=0.35,
                                          alpha=INSET_ALPHA, zorder=3))
        fs = sorted(f for f in has_hole if ct['cls'][f] == k)
        if fs:
            axi.add_collection(PatchCollection([PathPatch(holed[f]) for f in fs], facecolors=colour, edgecolors=PAL['bg'],
                                               linewidths=0.35, alpha=INSET_ALPHA, zorder=3))
    axi.plot([sx + 40, sx + 240], [sy + 45] * 2, color='white', lw=2.0, solid_capstyle='butt', zorder=6, path_effects=STROKE(4.0))
    axi.text(sx + 140, sy + 75, '200 m', ha='center', va='bottom', fontsize=8, color='white', zorder=6,
             path_effects=[pe.withStroke(linewidth=3, foreground=PAL['band'])])
    page.text(COL_X / PW, (it + 0.04) / PH, "Densest 1 km × 1 km square\nboxed on the map", transform=TA,
              ha='left', va='bottom', fontsize=8.4, color='white', linespacing=1.3, zorder=21,
              bbox=dict(boxstyle='square,pad=0.35', fc=PAL['band'], ec='none'))

# title band
page.add_patch(Rectangle((0, 1 - TOP), 1, TOP, transform=TA, fc=PAL['band'], ec='none', zorder=12))
page.plot([0, 1], [1 - TOP] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
page.text(0.5, 1 - 0.022, f'#30DAYMAPCHALLENGE 2026  ·  DAY {c.DAY}  ·  {c.PROMPT}', transform=TA, ha='center', va='center',
          fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
page.text(0.5, 1 - 0.058, ' '.join('HARGEISA') + '   vs   ' + ' '.join('MOGADISHU'), transform=TA, ha='center', va='center',
          fontsize=31, fontweight='bold', color=PAL['ink'], zorder=13)
page.text(0.5, 1 - 0.096, 'every building footprint  ·  one scale, one set of size classes',
          transform=TA, ha='center', va='center', fontsize=15, color=PAL['muted'], zorder=13)

# legend band: one set of size classes for both cities
page.add_patch(Rectangle((0, 0), 1, BOT, transform=TA, fc=PAL['band'], ec='none', zorder=12))
page.plot([0, 1], [BOT] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
cols, rows = (0.045, 0.375, 0.705), (BOT - 0.022, BOT - 0.056)
SW, SH = 0.026, 0.026 * 12 / 14
for k in range(len(CLASSES)):
    x0, yy = cols[k % 3], rows[k // 3]
    page.add_patch(Rectangle((x0, yy - SH / 2), SW, SH, transform=TA, fc=CLASSES[k][2], ec='none', zorder=13))
    page.text(x0 + 0.04, yy, CLASSES[k][0], transform=TA, ha='left', va='center', fontsize=12, color='white', zorder=13)
(hy0, hy1), (my0, my1) = CITIES[0]['years'], CITIES[1]['years']
notes = (
    'Same scale for both cities (the bars are 5 km). Footprints are machine-detected from satellite imagery, not a cadastre: '
    'size is footprint area, not use.',
    'BUILDINGS  Google Open Buildings  ·  AIRPORT LOCATIONS  SWALIM (FAO), cartographic use only  ·  Hargeisa: a few hundred '
    'outlying footprints lie beyond the panel and are not drawn',
    f'BASEMAP  Esri World Imagery, toned down; source dates under the footprints vary: Hargeisa {hy0}–{hy1}, Mogadishu {my0}–{my1}'
    '  ·  WGS 84 / UTM zone 38N (EPSG:32638)',
    ATTRIBUTION,
)
for txt, yy, fs_ in zip(notes, (0.052, 0.038, 0.024, 0.010), (8.6, 8.0, 8.0, 8.0)):
    page.text(0.045, yy, txt, transform=TA, ha='left', va='center', fontsize=fs_, color=PAL['muted'], zorder=13)

fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)
for ct in CITIES:
    print(f"{ct['name']}: {ct['fp'].n:,} footprints ({ct['n_drawn']:,} in the panel, {ct['n_not_drawn']:,} beyond it); densest square "
          f"{ct['sq'][2]:,} at E {ct['sq'][0]:,.0f} N {ct['sq'][1]:,.0f}; imagery years under the footprints {ct['years'][0]}-{ct['years'][1]}")
print(f'footprint outline {LW_CITY} pt; attribution: {ATTRIBUTION}')
