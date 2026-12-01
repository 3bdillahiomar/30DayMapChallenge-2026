"""#30DayMapChallenge 2026 | Day 5: Sight | Hargeisa: what can you see from Naasa Hablood? Version 2 (the simple one).

v2 = v1 without the extras. The data, frame, hillshade, vantage point and viewshed are the same as in v1 (make_map.py, which is not touched); what is
left is one observer (standing on the summit, 2 m above the ground), land in sight tinted mint and land out of sight grey, the Google Open Buildings
footprints coloured coral (in sight) or slate (out of sight), and one big number. The 20 m and 100 m viewsheds, the two zoom and profile insets and
the extra peak labels are gone.

Reads data/ (made by prepare_data.py for v1): hargeisa_buildings.geojson.gz, dem_utm38n_30m.npz, viewshed.npz, city.npz, osm_peaks.csv,
viewshed_sensitivity.csv. Writes outputs/Hargeisa_Viewshed_Day05_Sight_v2.png, Hargeisa_Viewshed_Stats_v2.csv and Hargeisa_Viewshed_Key_numbers_v2.json.
No downloads. Needs only numpy and matplotlib. Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px and a
file name ending _600dpi).
"""
import csv, gzip, json, os
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Rectangle
from matplotlib import patheffects as pe

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Hargeisa_Viewshed_Day05_Sight_v2'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
OUT_STATS, OUT_KEY = OUTPUT / 'Hargeisa_Viewshed_Stats_v2.csv', OUTPUT / 'Hargeisa_Viewshed_Key_numbers_v2.json'

DAY, PROMPT, CITY = '05', 'SIGHT', 'HARGEISA'
PAL = dict(bg='#242424', band='#141414', ink='#F2F2F2', muted='#A0A0A0', teal='#7DD8C8', rule='#3F3F3F')      # Day 3 v4 'neutral'
TINT_SEEN = (0.49, 0.85, 0.78)                                          # land in sight: #7DD8C8
HIDDEN = (0.33, 0.33, 0.33)                                             # land out of sight
CORAL, SLATE = '#F0836B', '#59646D'                                     # buildings in sight / out of sight (as v1's 'standing' and 'never' colours)
HEIGHT = 2                                                              # observer height above the ground, metres
TARGET_H, CC = 3.0, 0.85714                                             # as used by gdal_viewshed in prepare_data.py
VANTAGE = 'Buur Naaso Hablood Koonfur-Bari'

# ---------------------------------------------------------------- page and frame (identical to v1)
PW, PH = 12.0, 14.0
TOP, BOT = 0.115, 0.17
W_M = 36000.0
M_PER_IN = W_M / PW                                                     # 3,000 m per inch
WIN_B, WIN_T = PH * BOT, PH * (1 - TOP)                                 # map window between the bands, inches from the bottom
H_M = (WIN_T - WIN_B) * M_PER_IN                                        # 30 km
CX, CY = 398000.0, 1056000.0
XLIM, YLIM = (CX - W_M / 2, CX + W_M / 2), (CY - H_M / 2, CY + H_M / 2)

# ---------------------------------------------------------------- data
d = np.load(DATA / 'dem_utm38n_30m.npz'); dem = d['dem']; X0, Y0, PX = float(d['x0']), float(d['y0']), float(d['px'])
nrow, ncol = dem.shape
vs = np.load(DATA / 'viewshed.npz'); OX, OY = float(vs['ox']), float(vs['oy'])
assert float(vs['tz']) == TARGET_H and abs(float(vs['cc']) - CC) < 1e-9
V2 = vs['v2'] == 255
assert X0 <= XLIM[0] and XLIM[1] <= X0 + ncol * PX and Y0 - nrow * PX <= YLIM[0] and YLIM[1] <= Y0, 'frame is outside the DEM'
tw = np.load(DATA / 'city.npz'); town = tw['city']
gj = json.load(gzip.open(DATA / 'hargeisa_buildings.geojson.gz', 'rt', encoding='utf-8'))
assert '32638' in json.dumps(gj['crs'])
feats = gj['features']; N = len(feats); assert len(town) == N == 190035
rings, cx, cy = [], np.empty(N), np.empty(N)
for i, f in enumerate(feats):
    g = f['geometry']
    r = np.asarray((g['coordinates'] if g['type'] == 'Polygon' else g['coordinates'][0])[0], float)
    rings.append(r); cx[i], cy[i] = (r[:, 0].min() + r[:, 0].max()) / 2, (r[:, 1].min() + r[:, 1].max()) / 2
peaks = {r['name']: r for r in csv.DictReader(open(DATA / 'osm_peaks.csv', encoding='utf-8')) if r['name']}
vant = peaks[VANTAGE]
assert abs(float(vant['e_m']) - OX) < 1 and abs(float(vant['n_m']) - OY) < 1
sens = list(csv.DictReader(open(DATA / 'viewshed_sensitivity.csv', encoding='utf-8')))
srow = {s['variant']: s for s in sens}
col = lambda h: f'town_buildings_visible_pct_observer_{h}m' if f'town_buildings_visible_pct_observer_{h}m' in sens[0] else f'city_buildings_visible_pct_observer_{h}m'

ii, jj = ((Y0 - cy) / PX).astype(int), ((cx - X0) / PX).astype(int)
in_dem = (ii >= 0) & (ii < nrow) & (jj >= 0) & (jj < ncol)
ii, jj = np.clip(ii, 0, nrow - 1), np.clip(jj, 0, ncol - 1)
seen = V2[ii, jj] & in_dem                                              # a 3 m roof at the footprint centre can be seen from 2 m above the summit
in_frame = (cx >= XLIM[0]) & (cx <= XLIM[1]) & (cy >= YLIM[0]) & (cy <= YLIM[1])
assert in_frame.all() and in_dem.all(), 'the frame holds every footprint'
nt = int(town.sum())
n_seen_city, n_hidden_city = int((seen & town).sum()), int((~seen & town).sum())
share_seen, share_hidden = 100 * n_seen_city / nt, 100 * n_hidden_city / nt
assert n_seen_city + n_hidden_city == nt
assert abs(float(srow['main run'][col(2)]) - share_seen) < 0.06, 'the share in sight differs from v1 (the main run of the sensitivity table)'
n_other = int((in_frame & ~town).sum())
r0, r1 = int((Y0 - YLIM[1]) / PX), int((Y0 - YLIM[0]) / PX)
c0, c1 = int((XLIM[0] - X0) / PX), int((XLIM[1] - X0) / PX)
land_seen_km2 = float(V2[r0:r1, c0:c1].sum() * PX * PX / 1e6)
frame_km2 = (r1 - r0) * (c1 - c0) * PX * PX / 1e6
share_land = 100 * land_seen_km2 / frame_km2

# ---------------------------------------------------------------- terrain: hillshade (Horn, sun from the north-west), as v1
z = dem.astype(float) * 4.0                                              # vertical exaggeration 4 (the relief here is low)
dzdx = ((z[:-2, 2:] + 2 * z[1:-1, 2:] + z[2:, 2:]) - (z[:-2, :-2] + 2 * z[1:-1, :-2] + z[2:, :-2])) / (8 * PX)
dzdy = ((z[2:, :-2] + 2 * z[2:, 1:-1] + z[2:, 2:]) - (z[:-2, :-2] + 2 * z[:-2, 1:-1] + z[:-2, 2:])) / (8 * PX)
slope, aspect = np.arctan(np.hypot(dzdx, dzdy)), np.arctan2(dzdy, -dzdx)
az, alt = np.radians(315), np.radians(40)
hs = np.clip(np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect), 0, 1)
IMG_EXT = (X0 + PX, X0 + (ncol - 1) * PX, Y0 - (nrow - 1) * PX, Y0 - PX)
shade = 0.50 + 0.50 * hs[..., None]
rgb = np.array(HIDDEN)[None, None, :] * (0.25 + 0.95 * hs[..., None])
rgb = np.clip(np.where(V2[1:-1, 1:-1][..., None], np.array(TINT_SEEN)[None, None, :] * shade, rgb), 0, 1)

# ---------------------------------------------------------------- draw
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
page = fig.add_axes([0, 0, 1, 1]); page.set_axis_off(); page.set_xlim(0, 1); page.set_ylim(0, 1); page.set_zorder(0)
TA = page.transAxes
top = fig.add_axes([0, 0, 1, 1]); top.set_axis_off(); top.set_xlim(0, 1); top.set_ylim(0, 1); top.set_zorder(30)
fr = lambda x, y, w, h: [x / PW, y / PH, w / PW, h / PH]
STROKE = lambda lw: [pe.Stroke(linewidth=lw, foreground=PAL['band']), pe.Normal()]
HALO = lambda lw=3: [pe.withStroke(linewidth=lw, foreground=PAL['band'])]

axm = fig.add_axes(fr(0, WIN_B, PW, WIN_T - WIN_B), facecolor=PAL['bg']); axm.set_zorder(1)
axm.imshow(rgb, extent=IMG_EXT, origin='upper', interpolation='bilinear', zorder=1)
xs_c = X0 + (np.arange(ncol) + 0.5) * PX; ys_c = Y0 - (np.arange(nrow) + 0.5) * PX
axm.contour(xs_c, ys_c, dem, levels=np.arange(1000, 1600, 50), colors='white', linewidths=0.18, alpha=0.13, zorder=2)
axm.set_xlim(*XLIM); axm.set_ylim(*YLIM); axm.set_aspect('equal'); axm.set_axis_off()
for k, (colour, mask) in enumerate(((SLATE, ~seen), (CORAL, seen))):        # out of sight first, in sight on top
    js = np.flatnonzero(mask)
    axm.add_collection(PolyCollection([rings[j] for j in js], facecolors=colour, edgecolors=colour, linewidths=0.25, zorder=5 + k * 0.1))

axm.scatter([OX], [OY], s=70, marker='^', facecolor='white', edgecolor=PAL['band'], linewidth=1.2, zorder=12)
ele = int(float(vant['ele_osm_m']))
axm.annotate(f'{VANTAGE}  ·  {ele:,} m', xy=(OX, OY), xytext=(12, -8), textcoords='offset points', ha='left', va='top', fontsize=9.2, color='white',
             zorder=13, fontweight='bold', bbox=dict(boxstyle='square,pad=0.28', fc=PAL['band'], ec='none', alpha=0.9))
axm.annotate('', xy=(XLIM[0] + 0.55 * M_PER_IN, YLIM[1] - 0.35 * M_PER_IN), xytext=(XLIM[0] + 0.55 * M_PER_IN, YLIM[1] - 0.85 * M_PER_IN), zorder=11,
             arrowprops=dict(arrowstyle='-|>', color='white', lw=1.4, mutation_scale=14, path_effects=STROKE(3.4)))
axm.text(XLIM[0] + 0.55 * M_PER_IN, YLIM[1] - 0.92 * M_PER_IN, 'N', ha='center', va='top', fontsize=10, color='white', zorder=11, path_effects=HALO())
sbx, sby = XLIM[0] + 0.45 * M_PER_IN, YLIM[0] + 0.40 * M_PER_IN                    # 5 km scale bar, lower left
axm.plot([sbx, sbx + 5000], [sby, sby], color='white', lw=2.2, solid_capstyle='butt', zorder=11, path_effects=STROKE(4.4))
for xx in (sbx, sbx + 5000):
    axm.plot([xx, xx], [sby - 250, sby + 250], color='white', lw=1.2, zorder=11, path_effects=STROKE(3.2))
axm.text(sbx + 2500, sby + 450, '5 km', ha='center', va='bottom', fontsize=9, color='white', zorder=11, path_effects=HALO())

# the big number, lower right (a dark box over the empty hills south-east of the city)
BW, BH = 5.1, 1.55
BX, BY = PW - 0.2 - BW, WIN_B + 0.2
x_in = lambda v: XLIM[0] + v * M_PER_IN                                             # page inches (from the left) -> map metres
y_in = lambda v: YLIM[0] + (v - WIN_B) * M_PER_IN                                   # page inches (from the bottom) -> map metres
n_under_box = int(((cx >= x_in(BX)) & (cx <= x_in(BX + BW)) & (cy >= y_in(BY)) & (cy <= y_in(BY + BH))).sum())
top.add_patch(Rectangle((BX / PW, BY / PH), BW / PW, BH / PH, transform=top.transAxes, fc=PAL['band'], ec=PAL['rule'], lw=1.0, alpha=0.95))
top.text((BX + 0.22) / PW, (BY + BH - 0.10) / PH, f'{share_seen:.0f}%', transform=top.transAxes, ha='left', va='top', fontsize=54, fontweight='bold', color=CORAL)
for k, s in enumerate(("of the city's buildings", 'are in sight from the', 'summit, standing there')):
    top.text((BX + 2.25) / PW, (BY + BH - 0.30 - 0.29 * k) / PH, s, transform=top.transAxes, ha='left', va='top', fontsize=12.5, color='white')
top.text((BX + 0.22) / PW, (BY + 0.16) / PH, f'{share_land:.0f}% of the land in this frame is in sight too', transform=top.transAxes, ha='left', va='bottom', fontsize=10, color=PAL['muted'])

# title band
page.add_patch(Rectangle((0, 1 - TOP), 1, TOP, transform=TA, fc=PAL['band'], ec='none', zorder=12))
page.plot([0, 1], [1 - TOP] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
page.text(0.5, 1 - 0.022, f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', transform=TA, ha='center', va='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
page.text(0.5, 1 - 0.058, ' '.join(CITY), transform=TA, ha='center', va='center', fontsize=54, fontweight='bold', color=PAL['ink'], zorder=13)
page.text(0.5, 1 - 0.096, 'What can you see from Naasa Hablood, the hills above the city?', transform=TA, ha='center', va='center', fontsize=15, color=PAL['muted'], zorder=13)

# legend + notes band
page.add_patch(Rectangle((0, 0), 1, BOT, transform=TA, fc=PAL['band'], ec='none', zorder=12))
page.plot([0, 1], [BOT] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
page.text(0.045, BOT - 0.016, f'STANDING ON THE SUMMIT, {HEIGHT} M ABOVE THE GROUND   ·   LEFT SWATCH: LAND   ·   RIGHT SWATCH: BUILDINGS', transform=TA, ha='left', va='center',
          fontsize=8.8, fontweight='bold', color=PAL['teal'], zorder=13)
SW, SH = 0.021, 0.021 * 12 / 14
for x0, tint, colour, name, sub in ((0.045, TINT_SEEN, CORAL, 'In sight', f'{share_seen:.1f}% of the city\'s buildings ({n_seen_city:,})'),
                                    (0.470, HIDDEN, SLATE, 'Out of sight', f'{share_hidden:.1f}% of the city\'s buildings ({n_hidden_city:,})')):
    yy = BOT - 0.047
    page.add_patch(Rectangle((x0, yy - SH / 2), SW, SH, transform=TA, fc=tint, ec='none', zorder=13))
    page.add_patch(Rectangle((x0 + SW + 0.004, yy - SH / 2), SW, SH, transform=TA, fc=colour, ec='none', zorder=13))
    page.text(x0 + 2 * SW + 0.016, yy + 0.0055, name, transform=TA, ha='left', va='center', fontsize=10, color='white', zorder=13)
    page.text(x0 + 2 * SW + 0.016, yy - 0.0105, sub, transform=TA, ha='left', va='center', fontsize=8.8, color=PAL['muted'], zorder=13)
far = [float(srow[f'observer 100 m {a}'][col(2)]) for a in ('east', 'north')]
hi = float(srow['observer at the highest DEM cell within 500 m'][col(2)])
box_note = 'The number box covers no footprint.' if n_under_box == 0 else f'The number box covers {n_under_box} footprints.'
notes = (
    f'In sight = a {TARGET_H:g} m-high target (a roof) can be seen from {HEIGHT} m above the summit; 30 m surface model (it includes buildings), curvature and refraction applied.',
    f'Percentages are for the {nt:,} footprints in the city (the largest group linked within 150 m); the other {n_other:,} in the frame are drawn but not counted. {box_note}',
    f'Position matters: at the summit and at the model\'s highest cell, 30 m away, {min(share_seen, hi):.0f}–{max(share_seen, hi):.0f}% are in sight; 100 m down the far (east or north) slope, {min(far):.1f}–{max(far):.1f}%.',
    f"SUMMIT  OpenStreetMap contributors (ODbL), point tagged {ele:,} m  ·  BUILDINGS  Google Open Buildings, machine-detected, not a cadastre  ·  WGS 84 / UTM zone 38N (EPSG:32638)",
    'Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved',
)
for txt, yy, fs_ in zip(notes, (0.080, 0.064, 0.048, 0.032, 0.016), (8.1, 8.1, 8.1, 8.0, 7.2)):
    page.text(0.045, yy, txt, transform=TA, ha='left', va='center', fontsize=fs_, color=PAL['muted'], zorder=13)

fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)

# ---------------------------------------------------------------- tables
with open(OUT_STATS, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['class', 'city_buildings', 'share_of_city_pct', 'other_footprints_in_frame'])
    w.writerow([f'in sight from the summit, standing ({HEIGHT} m)', n_seen_city, f'{share_seen:.1f}', int((in_frame & ~town & seen).sum())])
    w.writerow(['out of sight when standing', n_hidden_city, f'{share_hidden:.1f}', int((in_frame & ~town & ~seen).sum())])
    w.writerow(['All', nt, '100.0', n_other])
KEY = dict(dpi=DPI, png=OUT.name, scale_m_per_inch=M_PER_IN, frame_e_m=list(XLIM), frame_n_m=[round(v, 1) for v in YLIM], observer_e_n_m=[OX, OY],
           observer_osm_node=int(vant['osm_node']), observer_osm_ele_m=float(vant['ele_osm_m']), observer_height_m=HEIGHT, target_height_m=TARGET_H,
           city_footprints=nt, other_footprints_in_frame=n_other, footprints_in_frame=int(in_frame.sum()),
           city_in_sight=n_seen_city, city_in_sight_pct=round(share_seen, 1), city_out_of_sight=n_hidden_city, city_out_of_sight_pct=round(share_hidden, 1),
           land_in_sight_km2_in_frame=round(land_seen_km2, 1), frame_km2=round(frame_km2, 1), land_in_sight_pct_of_frame=round(share_land, 1),
           highest_dem_cell_variant_pct=round(hi, 1), far_slope_variants_pct={'100 m east': far[0], '100 m north': far[1]},
           number_box_inches=dict(x=BX, y_from_window_bottom=0.2, w=BW, h=BH), footprints_under_number_box=n_under_box)
OUT_KEY.write_text(json.dumps(KEY, indent=2), encoding='utf-8')
print(f'city {nt:,} footprints: in sight standing {n_seen_city:,} ({share_seen:.1f}%), out of sight {n_hidden_city:,} ({share_hidden:.1f}%); other in frame {n_other:,}')
print(f'land in sight {land_seen_km2:.0f} of {frame_km2:.0f} km2 ({share_land:.1f}%); footprints under the number box: {n_under_box}')
