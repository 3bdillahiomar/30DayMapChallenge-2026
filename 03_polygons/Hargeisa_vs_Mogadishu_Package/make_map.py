"""#30DayMapChallenge 2026 | Day 3: Polygons | Hargeisa vs Mogadishu, building footprints at one scale, version 1.

A comparison of the two Day 3 maps. Both cities are drawn from their Google Open Buildings footprints at the SAME scale (1 inch of
page = 4 km, so the 5 km bars are the same length), in the same six size classes, on the Day 3 charcoal template with no basemap
(so the panels carry no imagery of different dates). Beside each city the densest 1 km x 1 km square is drawn at one scale for both
(1 km = 3.08 in), with the same four numbers under it.

Reads data/hargeisa_buildings.geojson.gz, data/mogadishu_buildings.geojson.gz and the two airport files (copies of the files in the
two Day 3 packages, EPSG:32638). Writes to outputs/: the PNG, Hargeisa_vs_Mogadishu_Stats.csv and Hargeisa_vs_Mogadishu_Key_numbers.json.
No downloads. Needs only numpy and matplotlib. Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives
7200 x 8400 px and a file name ending _600dpi).
"""
import csv, gzip, json, os
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Rectangle, Polygon
from matplotlib import patheffects as pe

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Hargeisa_vs_Mogadishu_Buildings_Day03_Polygons_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
OUT_STATS = OUTPUT / 'Hargeisa_vs_Mogadishu_Stats.csv'
OUT_KEY = OUTPUT / 'Hargeisa_vs_Mogadishu_Key_numbers.json'

DAY, PROMPT = '03', 'POLYGONS'
CRS_EPSG = 32638
PAL = dict(bg='#242424', band='#141414', ink='#F2F2F2', muted='#A0A0A0', teal='#7DD8C8', rule='#3F3F3F')   # Day 3 v4 'neutral'
CLASSES = [('Under 25 m²', 0, '#3A6B83'), ('25–50 m²', 25, '#4C93A6'), ('50–100 m²', 50, '#5FBDB6'),
           ('100–200 m²', 100, '#9BE0CB'), ('200–500 m²', 200, '#F4B860'), ('500 m² and over', 500, '#F0836B')]
LOWER = [c[1] for c in CLASSES]
INSET_M, CELL = 1000.0, 250.0

# ---------------------------------------------------------------- page layout (inches on a 12 x 14 in page)
PW, PH = 12.0, 14.0
TOP, BOT = 0.115, 0.135                      # title band and legend band, as fractions of the page height (as Days 1 to 4)
M_PER_IN = 4000.0                            # ONE scale for both cities: 1 inch of page = 4 km
MAP_X, MAP_W, ROW_H = 0.30, 8.12, 5.10       # each map panel is 8.12 x 5.10 in = 32,480 x 20,400 m
COL_X, COL_W = 8.62, 3.08                    # right column: name, densest square, numbers
ROW_TOP = (PH * (1 - TOP) - 0.075, PH * (1 - TOP) - 0.075 - ROW_H - 0.15)      # top edge of row 1 and row 2
assert abs(COL_X + COL_W - (PW - 0.30)) < 1e-9 and abs(MAP_X + MAP_W + 0.20 - COL_X) < 1e-9
assert ROW_TOP[1] - ROW_H > PH * BOT, 'panels run into the legend band'

CITIES = [
    dict(name='Hargeisa', file='hargeisa_buildings.geojson.gz', n=190035, km2_expected=16.217, airport='hargeisa_airport.geojson',
         centre=(396000.0, 1055750.0)),      # centre chosen to keep the most footprints inside the panel (189,692 of 190,035)
    dict(name='Mogadishu', file='mogadishu_buildings.geojson.gz', n=536960, km2_expected=39.561, airport='mogadishu_airport.geojson',
         centre=(539200.0, 227850.0)),       # all 536,960 footprints inside the panel
]
for k, ct in enumerate(CITIES):
    ct['row_top'] = ROW_TOP[k]
    w, h = MAP_W * M_PER_IN, ROW_H * M_PER_IN
    ct['xlim'] = (ct['centre'][0] - w / 2, ct['centre'][0] + w / 2)
    ct['ylim'] = (ct['centre'][1] - h / 2, ct['centre'][1] + h / 2)


def signed2(r):
    return np.dot(r[:-1, 0], r[1:, 1]) - np.dot(r[1:, 0], r[:-1, 1])


def load(path, n_expected):
    """Outer rings, courtyard rings and per-footprint attributes. cx, cy = bounding-box centre of the first outer ring."""
    with gzip.open(path, 'rt', encoding='utf-8') as fh:
        gj = json.load(fh)
    assert str(CRS_EPSG) in json.dumps(gj['crs']), gj.get('crs')
    feats = gj['features']
    n = len(feats)
    assert n == n_expected, f'{path.name}: expected {n_expected} footprints, found {n}'
    outer, outer_feat, holes, hole_feat = [], [], [], []
    area_geom, area_src = np.zeros(n), np.empty(n)
    cx, cy = np.zeros(n), np.zeros(n)
    for i, f in enumerate(feats):
        g = f['geometry']
        polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        a = 0.0
        for p, rings in enumerate(polys):
            for k, r in enumerate(rings):
                r = np.asarray(r, float)[:, :2]
                assert np.allclose(r[0], r[-1]), 'unclosed ring'
                s = abs(signed2(r)) / 2
                if k == 0:
                    outer.append(r); outer_feat.append(i); a += s
                    if p == 0:
                        cx[i], cy[i] = (r[:, 0].min() + r[:, 0].max()) / 2, (r[:, 1].min() + r[:, 1].max()) / 2
                else:
                    holes.append(r); hole_feat.append(i); a -= s
        area_geom[i] = a
        pr = f['properties']
        area_src[i] = pr['area_in_me']
    del gj, feats
    assert (area_geom > 0).all() and not np.isnan(area_src).any()
    ratio = float(np.median(area_geom / area_src))
    assert 0.98 < ratio < 1.02, ratio                   # the source area field agrees with the geometry
    return SimpleNamespace(n=n, outer=outer, outer_feat=np.asarray(outer_feat), holes=holes, hole_feat=np.asarray(hole_feat),
                           area=area_src, cx=cx, cy=cy, ratio=ratio,
                           bb=np.array([[r[:, 0].min(), r[:, 0].max(), r[:, 1].min(), r[:, 1].max()] for r in outer]))


def densest_square(cx, cy):
    """The densest 1 km square on a 250 m grid of footprint centres (all footprints of the city)."""
    ex = np.arange(np.floor(cx.min() / CELL) * CELL, cx.max() + CELL, CELL)
    ey = np.arange(np.floor(cy.min() / CELL) * CELL, cy.max() + CELL, CELL)
    Hh, _, _ = np.histogram2d(cx, cy, bins=[ex, ey])
    m = int(INSET_M / CELL)
    S = np.zeros((Hh.shape[0] - m + 1, Hh.shape[1] - m + 1))
    for di in range(m):
        for dj in range(m):
            S += Hh[di:di + S.shape[0], dj:dj + S.shape[1]]
    i, j = np.unravel_index(np.argmax(S), S.shape)
    x, y, n = float(ex[i]), float(ey[j]), int(S[i, j])
    assert int(((cx >= x) & (cx < x + INSET_M) & (cy >= y) & (cy < y + INSET_M)).sum()) == n
    return x, y, n


# ---------------------------------------------------------------- data, statistics
for ct in CITIES:
    fp = load(DATA / ct['file'], ct['n'])
    ct['fp'] = fp
    ct['cls'] = np.digitize(fp.area, LOWER[1:])
    ct['counts'] = np.bincount(ct['cls'], minlength=len(CLASSES))
    ct['km2_class'] = np.array([fp.area[ct['cls'] == k].sum() for k in range(len(CLASSES))]) / 1e6
    ct['km2'] = float(fp.area.sum() / 1e6)
    assert abs(ct['km2'] - ct['km2_expected']) < 0.0015, (ct['name'], ct['km2'])      # equals the area in the city's own package
    ct['median'] = float(np.median(fp.area))
    ct['share_u50'] = 100 * float((fp.area < 50).mean())
    ct['share_500'] = 100 * float((fp.area >= 500).mean())
    ct['share_500_area'] = 100 * float(ct['km2_class'][5] / ct['km2'])
    drawn = (fp.cx >= ct['xlim'][0]) & (fp.cx <= ct['xlim'][1]) & (fp.cy >= ct['ylim'][0]) & (fp.cy <= ct['ylim'][1])
    ct['drawn'], ct['n_drawn'], ct['n_not_drawn'] = drawn, int(drawn.sum()), int((~drawn).sum())
    ct['sq'] = densest_square(fp.cx, fp.cy)
    air = json.loads((DATA / ct['airport']).read_text())['features'][0]
    ct['air_xy'], ct['air'] = air['geometry']['coordinates'], air['properties']
    assert ct['xlim'][0] < ct['air_xy'][0] < ct['xlim'][1] and ct['ylim'][0] < ct['air_xy'][1] < ct['ylim'][1]
    sx, sy, sn = ct['sq']
    assert ct['xlim'][0] < sx and sx + INSET_M < ct['xlim'][1] and ct['ylim'][0] < sy and sy + INSET_M < ct['ylim'][1]
assert (CITIES[0]['sq'][0], CITIES[0]['sq'][1], CITIES[0]['sq'][2]) == (397250.0, 1057500.0, 4942), 'Hargeisa square differs from the Day 3 map'
assert (CITIES[1]['sq'][0], CITIES[1]['sq'][1], CITIES[1]['sq'][2]) == (531500.0, 225750.0, 9008), 'Mogadishu square differs from the Day 3 map'
assert CITIES[0]['n_drawn'] == 189692 and CITIES[1]['n_drawn'] == 536960

with open(OUT_STATS, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['city', 'size_class', 'lower_m2_inclusive', 'buildings', 'share_of_city_pct', 'footprint_km2', 'share_of_footprint_area_pct'])
    for ct in CITIES:
        for k, (label, lo, _) in enumerate(CLASSES):
            w.writerow([ct['name'], label, lo, ct['counts'][k], f"{100 * ct['counts'][k] / ct['fp'].n:.1f}",
                        f"{ct['km2_class'][k]:.3f}", f"{100 * ct['km2_class'][k] / ct['km2']:.1f}"])
        w.writerow([ct['name'], 'All footprints supplied', 0, ct['fp'].n, '100.0', f"{ct['km2']:.3f}", '100.0'])

# ---------------------------------------------------------------- draw
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
page = fig.add_axes([0, 0, 1, 1])
page.set_axis_off(); page.set_xlim(0, 1); page.set_ylim(0, 1)
TA = page.transAxes


def fr(x, y, w, h):
    return [x / PW, y / PH, w / PW, h / PH]


STROKE = lambda lw: [pe.Stroke(linewidth=lw, foreground=PAL['band']), pe.Normal()]
LW_CITY = 0.25                                      # outline in points: wider than the footprints at this scale, so the smallest still show

for ct in CITIES:
    fp, rt = ct['fp'], ct['row_top']
    rb = rt - ROW_H
    axm = fig.add_axes(fr(MAP_X, rb, MAP_W, ROW_H), facecolor=PAL['bg'])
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

    # right column: name, count, densest square, four numbers
    page.text(COL_X / PW, (rt - 0.06) / PH, ' '.join(ct['name'].upper()), transform=TA, ha='left', va='top', fontsize=17,
              fontweight='bold', color=PAL['ink'])
    page.text(COL_X / PW, (rt - 0.47) / PH, f"{fp.n:,} building footprints", transform=TA, ha='left', va='top', fontsize=11.5,
              color=PAL['muted'])
    it, ib = rt - 1.18, rt - 1.18 - COL_W                                       # top and bottom of the inset (a square)
    axi = fig.add_axes(fr(COL_X, ib, COL_W, COL_W), facecolor=PAL['bg'])
    axi.set_xlim(sx, sx + INSET_M); axi.set_ylim(sy, sy + INSET_M); axi.set_aspect('equal'); axi.set_xticks([]); axi.set_yticks([])
    for s in axi.spines.values():
        s.set_edgecolor('white'); s.set_linewidth(1.4)
    sel = np.flatnonzero((fp.bb[:, 1] > sx) & (fp.bb[:, 0] < sx + INSET_M) & (fp.bb[:, 3] > sy) & (fp.bb[:, 2] < sy + INSET_M))
    ct['inset_polygons'] = len(sel)
    for k, (label, lo, colour) in enumerate(CLASSES):
        js = [j for j in sel if ct['cls'][fp.outer_feat[j]] == k]
        axi.add_collection(PolyCollection([fp.outer[j] for j in js], facecolors=colour, edgecolors=PAL['bg'], linewidths=0.35, zorder=3))
    sel_feats = {int(fp.outer_feat[j]) for j in sel}
    hs = [h for h, f in zip(fp.holes, fp.hole_feat) if int(f) in sel_feats]       # courtyards: the background shows through
    if hs:
        axi.add_collection(PolyCollection(hs, facecolors=PAL['bg'], edgecolors=PAL['bg'], linewidths=0.35, zorder=4))
    axi.plot([sx + 40, sx + 240], [sy + 45] * 2, color='white', lw=2.0, solid_capstyle='butt', zorder=6, path_effects=STROKE(4.0))
    axi.text(sx + 140, sy + 75, '200 m', ha='center', va='bottom', fontsize=8, color='white', zorder=6,
             path_effects=[pe.withStroke(linewidth=3, foreground=PAL['band'])])
    page.text(COL_X / PW, (it + 0.04) / PH, f"Densest 1 km × 1 km square\nboxed on the map  ·  {sn:,} buildings", transform=TA,
              ha='left', va='bottom', fontsize=8.4, color='white', linespacing=1.3, zorder=21,
              bbox=dict(boxstyle='square,pad=0.35', fc=PAL['band'], ec='none'))
    stat_rows = [('footprint area', f"{ct['km2']:.1f} km²"), ('median footprint', f"{ct['median']:.1f} m²"),
                 ('under 50 m²', f"{ct['share_u50']:.1f}%"), ('500 m² and over', f"{ct['share_500']:.1f}% of buildings")]
    for r, (lab, val) in enumerate(stat_rows):
        yy = (ib - 0.20 - 0.19 * r) / PH
        page.text(COL_X / PW, yy, lab, transform=TA, ha='left', va='center', fontsize=9.2, color=PAL['muted'])
        page.text((COL_X + COL_W) / PW, yy, val, transform=TA, ha='right', va='center', fontsize=9.8, fontweight='bold', color=PAL['ink'])

# title band
page.add_patch(Rectangle((0, 1 - TOP), 1, TOP, transform=TA, fc=PAL['band'], ec='none', zorder=12))
page.plot([0, 1], [1 - TOP] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
page.text(0.5, 1 - 0.022, f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', transform=TA, ha='center', va='center',
          fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
page.text(0.5, 1 - 0.058, ' '.join('HARGEISA') + '   vs   ' + ' '.join('MOGADISHU'), transform=TA, ha='center', va='center',
          fontsize=31, fontweight='bold', color=PAL['ink'], zorder=13)
page.text(0.5, 1 - 0.096, f"{CITIES[0]['fp'].n:,} vs {CITIES[1]['fp'].n:,} building footprints  ·  one scale, one set of size classes",
          transform=TA, ha='center', va='center', fontsize=15, color=PAL['muted'], zorder=13)

# legend band: one set of classes, the share of each city's footprints in every class
page.add_patch(Rectangle((0, 0), 1, BOT, transform=TA, fc=PAL['band'], ec='none', zorder=12))
page.plot([0, 1], [BOT] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
cols, rows = (0.045, 0.375, 0.705), (BOT - 0.021, BOT - 0.054)
SW, SH = 0.026, 0.026 * 12 / 14
for k in range(len(CLASSES)):
    x0, yy = cols[k % 3], rows[k // 3]
    page.add_patch(Rectangle((x0, yy - SH / 2 - 0.004), SW, SH, transform=TA, fc=CLASSES[k][2], ec='none', zorder=13))
    page.text(x0 + 0.04, yy, CLASSES[k][0], transform=TA, ha='left', va='center', fontsize=11.5, color='white', zorder=13)
    shares = '  ·  '.join(f"{ct['name']} {100 * ct['counts'][k] / ct['fp'].n:.1f}%" for ct in CITIES)
    page.text(x0 + 0.04, yy - 0.0125, shares, transform=TA, ha='left', va='center', fontsize=9, color=PAL['muted'], zorder=13)
n_out = CITIES[0]['n_not_drawn']
notes = (
    'Same scale for both cities (the bars are 5 km). Footprints are machine-detected from satellite imagery, not a cadastre: '
    'size is footprint area, not use.',
    'BUILDINGS  Google Open Buildings  ·  AIRPORT LOCATIONS  SWALIM (FAO), cartographic use only  ·  no basemap, so neither panel '
    'carries imagery of a different date',
    f"WGS 84 / UTM zone 38N (EPSG:32638) for both  ·  Hargeisa: {n_out:,} footprints lie beyond the panel and are not drawn, "
    'but are counted in every figure',
)
assert CITIES[1]['n_not_drawn'] == 0, 'the third note line says only Hargeisa has footprints beyond its panel'
for txt, yy, fs_ in zip(notes, (0.047, 0.030, 0.013), (8.6, 8.0, 8.0)):
    page.text(0.045, yy, txt, transform=TA, ha='left', va='center', fontsize=fs_, color=PAL['muted'], zorder=13)

fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)

# ---------------------------------------------------------------- numbers for the README and the metadata
key = dict(dpi=DPI, png=OUT.name, scale_m_per_inch=M_PER_IN, panel_m=[MAP_W * M_PER_IN, ROW_H * M_PER_IN],
           cities={ct['name']: dict(footprints=ct['fp'].n, drawn_in_panel=ct['n_drawn'], not_drawn=ct['n_not_drawn'],
                                    footprint_km2=round(ct['km2'], 3), median_footprint_m2=round(ct['median'], 1),
                                    share_under_50_m2_pct=round(ct['share_u50'], 1), share_500_m2_and_over_pct=round(ct['share_500'], 2),
                                    share_of_footprint_area_in_500_and_over_pct=round(ct['share_500_area'], 1),
                                    class_counts=[int(v) for v in ct['counts']], panel_centre_e_n_m=list(ct['centre']),
                                    panel_xlim_m=[round(v, 1) for v in ct['xlim']], panel_ylim_m=[round(v, 1) for v in ct['ylim']],
                                    densest_square=dict(origin_e_m=ct['sq'][0], origin_n_m=ct['sq'][1], footprints=ct['sq'][2],
                                                        polygons_drawn=ct['inset_polygons']),
                                    airport=ct['air']['air_name'], computed_over_source_area_ratio_median=round(ct['fp'].ratio, 4))
                 for ct in CITIES},
           ratios_mogadishu_over_hargeisa=dict(
               footprints=round(CITIES[1]['fp'].n / CITIES[0]['fp'].n, 2), footprint_km2=round(CITIES[1]['km2'] / CITIES[0]['km2'], 2),
               densest_square=round(CITIES[1]['sq'][2] / CITIES[0]['sq'][2], 2)))
OUT_KEY.write_text(json.dumps(key, indent=2), encoding='utf-8')
for ct in CITIES:
    print(f"{ct['name']}: {ct['fp'].n:,} footprints ({ct['n_drawn']:,} in the panel, {ct['n_not_drawn']:,} beyond it); {ct['km2']:.3f} km2; "
          f"median {ct['median']:.1f} m2; under 50 m2 {ct['share_u50']:.1f}%; 500+ {ct['share_500']:.2f}%; densest square {ct['sq'][2]:,} at "
          f"E {ct['sq'][0]:,.0f} N {ct['sq'][1]:,.0f}")
    for k, (label, lo, _) in enumerate(CLASSES):
        print(f"    {label:<18}{ct['counts'][k]:>9,}  {100 * ct['counts'][k] / ct['fp'].n:5.1f}%  {ct['km2_class'][k]:7.3f} km2")
