"""#30DayMapChallenge 2026 | Day 5: Sight | Hargeisa: what can you see from Naasa Hablood? Version 1.

The Hargeisa counterpart of the Ceerigaabo Day 5 map (../Ceerigaabo_Viewshed_Package), in the same Day 3 v4 template. The vantage point is the
OpenStreetMap node for Buur Naaso Hablood Koonfur-Bari, one of the Naasa Hablood hills 7 km north-east of the city centre. Three nested viewsheds
are drawn on a hillshade of the Copernicus 30 m surface model: what an observer sees standing on the summit (2 m above the ground), from a 20 m mast
and from 100 m up. The Google Open Buildings footprints (the 190,035 used on Days 3 and 4) are coloured by the lowest of those heights at which each
can be seen (a 3 m roof as target). An inset zooms on the stretch of the city where most buildings are hidden from a standing observer; another shows
the terrain profile along the line of sight from the summit to the city centre.

Reads data/ (made by prepare_data.py): hargeisa_buildings.geojson.gz, dem_utm38n_30m.npz, viewshed.npz, city.npz, osm_peaks.csv, viewshed_sensitivity.csv.
Writes outputs/Hargeisa_Viewshed_Day05_Sight_v1.png, Hargeisa_Viewshed_Stats.csv and Hargeisa_Viewshed_Key_numbers.json. No downloads. Needs only
numpy and matplotlib. Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px and a file name ending _600dpi).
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
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Hargeisa_Viewshed_Day05_Sight_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
OUT_STATS, OUT_KEY = OUTPUT / 'Hargeisa_Viewshed_Stats.csv', OUTPUT / 'Hargeisa_Viewshed_Key_numbers.json'

DAY, PROMPT, CITY = '05', 'SIGHT', 'HARGEISA'
PAL = dict(bg='#242424', band='#141414', ink='#F2F2F2', muted='#A0A0A0', teal='#7DD8C8', rule='#3F3F3F')      # Day 3 v4 'neutral'
HEIGHTS = (2, 20, 100)                                                  # observer heights above the ground, metres
TINT = {2: (0.49, 0.85, 0.78), 20: (0.33, 0.64, 0.70), 100: (0.25, 0.42, 0.57)}      # land in sight: #7DD8C8, then darker blue-greens
HIDDEN = (0.33, 0.33, 0.33)                                            # land out of sight
CLS_COL = ['#F0836B', '#F4B860', '#EDE6D3', '#59646D']                  # buildings: seen standing, added at 20 m, added at 100 m, never
CLS_NAME = ['Standing (2 m)', 'From a 20 m mast', 'From 100 m up', 'Never in sight']
TARGET_H, CC, R_EARTH = 3.0, 0.85714, 6378137.0                         # as used by gdal_viewshed in prepare_data.py
VANTAGE = 'Buur Naaso Hablood Koonfur-Bari'

# ---------------------------------------------------------------- page and frame
PW, PH = 12.0, 14.0
TOP, BOT = 0.115, 0.17
W_M = 36000.0
M_PER_IN = W_M / PW                                                     # 3,000 m per inch
WIN_B, WIN_T = PH * BOT, PH * (1 - TOP)                                 # map window between the bands, inches from the bottom
H_M = (WIN_T - WIN_B) * M_PER_IN                                        # 30 km
CX, CY = 398000.0, 1056000.0                                            # frame centre (UTM 38N): holds the whole city and the Naasa Hablood hills
XLIM, YLIM = (CX - W_M / 2, CX + W_M / 2), (CY - H_M / 2, CY + H_M / 2)

# ---------------------------------------------------------------- data
d = np.load(DATA / 'dem_utm38n_30m.npz'); dem = d['dem']; X0, Y0, PX = float(d['x0']), float(d['y0']), float(d['px'])
nrow, ncol = dem.shape
vs = np.load(DATA / 'viewshed.npz'); OX, OY = float(vs['ox']), float(vs['oy'])
assert float(vs['tz']) == TARGET_H and abs(float(vs['cc']) - CC) < 1e-9
V = {2: vs['v2'] == 255, 20: vs['v20'] == 255, 100: vs['v100'] == 255}
assert (V[2] <= V[20]).all() and (V[20] <= V[100]).all()
assert X0 <= XLIM[0] and XLIM[1] <= X0 + ncol * PX and Y0 - nrow * PX <= YLIM[0] and YLIM[1] <= Y0, 'frame is outside the DEM'
tw = np.load(DATA / 'city.npz'); town, TX, TY = tw['city'], float(tw['tx']), float(tw['ty'])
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

def cell(x, y):
    return ((Y0 - y) / PX).astype(int), ((x - X0) / PX).astype(int)

ii, jj = cell(cx, cy)
in_dem = (ii >= 0) & (ii < nrow) & (jj >= 0) & (jj < ncol)
ii, jj = np.clip(ii, 0, nrow - 1), np.clip(jj, 0, ncol - 1)
see = {h: V[h][ii, jj] & in_dem for h in HEIGHTS}
cls = np.where(see[2], 0, np.where(see[20], 1, np.where(see[100], 2, 3)))              # lowest observer height at which a footprint is seen
cls = np.where(in_dem, cls, -1)
nt = int(town.sum())
town_counts = np.bincount(cls[town], minlength=4)
town_share = 100 * town_counts / nt
in_frame = (cx >= XLIM[0]) & (cx <= XLIM[1]) & (cy >= YLIM[0]) & (cy <= YLIM[1])
assert in_frame.all() and in_dem.all(), 'the frame holds every footprint'
col = lambda h: f'town_buildings_visible_pct_observer_{h}m' if f'town_buildings_visible_pct_observer_{h}m' in sens[0] else f'city_buildings_visible_pct_observer_{h}m'
main_row = srow['main run']
for h, cum in zip(HEIGHTS, np.cumsum(town_share[:3])):                      # the map's shares must equal the main run of the sensitivity table
    assert abs(float(main_row[col(h)]) - cum) < 0.06, (h, cum)
area_km2 = {h: float(V[h][(slice(int((Y0 - YLIM[1]) / PX), int((Y0 - YLIM[0]) / PX)), slice(int((XLIM[0] - X0) / PX), int((XLIM[1] - X0) / PX)))].sum() * PX * PX / 1e6)
            for h in HEIGHTS}
frame_km2 = (int((Y0 - YLIM[0]) / PX) - int((Y0 - YLIM[1]) / PX)) * (int((XLIM[1] - X0) / PX) - int((XLIM[0] - X0) / PX)) * PX * PX / 1e6

# ---------------------------------------------------------------- terrain: hillshade (Horn, sun from the north-west) and composite
z = dem.astype(float) * 4.0                                              # vertical exaggeration 4 (the relief here is low, and the plain would otherwise look flat)
dzdx = ((z[:-2, 2:] + 2 * z[1:-1, 2:] + z[2:, 2:]) - (z[:-2, :-2] + 2 * z[1:-1, :-2] + z[2:, :-2])) / (8 * PX)
dzdy = ((z[2:, :-2] + 2 * z[2:, 1:-1] + z[2:, 2:]) - (z[:-2, :-2] + 2 * z[:-2, 1:-1] + z[:-2, 2:])) / (8 * PX)
slope, aspect = np.arctan(np.hypot(dzdx, dzdy)), np.arctan2(dzdy, -dzdx)
az, alt = np.radians(315), np.radians(40)
hs = np.clip(np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect), 0, 1)
IMG_EXT = (X0 + PX, X0 + (ncol - 1) * PX, Y0 - (nrow - 1) * PX, Y0 - PX)
shade = 0.50 + 0.50 * hs[..., None]
rgb = np.array(HIDDEN)[None, None, :] * (0.25 + 0.95 * hs[..., None])
for h in (100, 20, 2):
    m = V[h][1:-1, 1:-1][..., None]
    rgb = np.where(m, np.array(TINT[h])[None, None, :] * shade, rgb)
rgb = np.clip(rgb, 0, 1)

# ---------------------------------------------------------------- terrain profile summit -> city centre (checked against gdal_viewshed)
def dem_bilinear(x, y):
    u, v = (x - X0) / PX - 0.5, (Y0 - y) / PX - 0.5
    j0, i0 = np.floor(u).astype(int), np.floor(v).astype(int); fu, fv = u - j0, v - i0
    return (dem[i0, j0] * (1 - fu) * (1 - fv) + dem[i0, j0 + 1] * fu * (1 - fv) + dem[i0 + 1, j0] * (1 - fu) * fv + dem[i0 + 1, j0 + 1] * fu * fv)

D_LINE = math.hypot(TX - OX, TY - OY)
ds = np.linspace(0, D_LINE, 800)
px_, py_ = OX + (TX - OX) * ds / D_LINE, OY + (TY - OY) * ds / D_LINE
zt = dem_bilinear(px_, py_) - CC * ds ** 2 / (2 * R_EARTH)
z_obs0 = float(dem[int((Y0 - OY) / PX), int((OX - X0) / PX)])
z_tgt = float(dem[int((Y0 - TY) / PX), int((TX - X0) / PX)])
profile = {}
for h in HEIGHTS:
    zo, zg = z_obs0 + h, z_tgt - CC * D_LINE ** 2 / (2 * R_EARTH) + TARGET_H
    line = zo + (zg - zo) * ds / D_LINE
    blocked = np.flatnonzero(zt[1:-1] > line[1:-1]) + 1
    profile[h] = dict(line=line, blocked=bool(len(blocked)), first_block=float(ds[blocked[0]]) if len(blocked) else None)
tci, tcj = int((Y0 - TY) / PX), int((TX - X0) / PX)
for h in HEIGHTS:
    nb = [bool(V[h][tci + a, tcj + b]) for a in (-1, 0, 1) for b in (-1, 0, 1)]
    profile[h]['viewshed_centre_cell'] = bool(V[h][tci, tcj]); profile[h]['viewshed_any_neighbour'] = any(nb)

# ---------------------------------------------------------------- the zoom: the 4.5 km square with the most city buildings not seen standing
BOX_M = 4500.0
cells_ = 500.0
ex = np.arange(XLIM[0], XLIM[1] + cells_, cells_); ey = np.arange(YLIM[0], YLIM[1] + cells_, cells_)
Hn, _, _ = np.histogram2d(cx[town & (cls > 0)], cy[town & (cls > 0)], bins=[ex, ey])
m_ = int(BOX_M / cells_)
S = np.zeros((Hn.shape[0] - m_ + 1, Hn.shape[1] - m_ + 1))
for di in range(m_):
    for dj in range(m_):
        S += Hn[di:di + S.shape[0], dj:dj + S.shape[1]]
bi, bj = np.unravel_index(np.argmax(S), S.shape)
bx0, by0 = float(ex[bi]), float(ey[bj])
box_not_standing = int(S[bi, bj])
box_city = int((town & (cx >= bx0) & (cx < bx0 + BOX_M) & (cy >= by0) & (cy < by0 + BOX_M)).sum())
assert box_not_standing == int((town & (cls > 0) & (cx >= bx0) & (cx < bx0 + BOX_M) & (cy >= by0) & (cy < by0 + BOX_M)).sum())

# ---------------------------------------------------------------- draw
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
page = fig.add_axes([0, 0, 1, 1]); page.set_axis_off(); page.set_xlim(0, 1); page.set_ylim(0, 1); page.set_zorder(0)
TA = page.transAxes
def overlay(zo):
    a = fig.add_axes([0, 0, 1, 1]); a.set_axis_off(); a.set_xlim(0, 1); a.set_ylim(0, 1); a.set_zorder(zo); return a
pan, top = overlay(21), overlay(30)
fr = lambda x, y, w, h: [x / PW, y / PH, w / PW, h / PH]
STROKE = lambda lw: [pe.Stroke(linewidth=lw, foreground=PAL['band']), pe.Normal()]
HALO = lambda lw=3: [pe.withStroke(linewidth=lw, foreground=PAL['band'])]

axm = fig.add_axes(fr(0, WIN_B, PW, WIN_T - WIN_B), facecolor=PAL['bg']); axm.set_zorder(1)
axm.imshow(rgb, extent=IMG_EXT, origin='upper', interpolation='bilinear', zorder=1)
xs_c = X0 + (np.arange(ncol) + 0.5) * PX; ys_c = Y0 - (np.arange(nrow) + 0.5) * PX
axm.contour(xs_c, ys_c, dem, levels=np.arange(1000, 1600, 50), colors='white', linewidths=0.18, alpha=0.13, zorder=2)
axm.set_xlim(*XLIM); axm.set_ylim(*YLIM); axm.set_aspect('equal'); axm.set_axis_off()

def add_footprints(ax, mask, lw):
    for k in (3, 2, 1, 0):                                               # never seen first, seen standing on top
        js = np.flatnonzero(mask & (cls == k))
        ax.add_collection(PolyCollection([rings[j] for j in js], facecolors=CLS_COL[k], edgecolors=CLS_COL[k], linewidths=lw, zorder=5 + (3 - k) * 0.1))
add_footprints(axm, in_frame, 0.25)

axm.plot([OX, TX], [OY, TY], color='white', lw=1.0, ls=(0, (4, 3)), alpha=0.85, zorder=9)
axm.add_patch(Rectangle((bx0, by0), BOX_M, BOX_M, fill=False, ec='white', lw=1.2, zorder=11))
def peak_label(p):
    ele = int(float(p['ele_osm_m'])) if p['ele_osm_m'] else None
    return f"{p['name']}  ·  {ele:,} m" if ele else p['name']
for name, off, ha, va, big in ((VANTAGE, (12, -8), 'left', 'top', True), ('Buur Naaso Hablood Waqooyi-Galbeed', (10, 10), 'left', 'bottom', False), ('Buur Abaarso', (-10, 6), 'right', 'bottom', False)):
    p = peaks[name]; x, y = float(p['e_m']), float(p['n_m'])
    axm.scatter([x], [y], s=54 if big else 30, marker='^', facecolor='white', edgecolor=PAL['band'], linewidth=1.1, zorder=12)
    axm.annotate(peak_label(p), xy=(x, y), xytext=off, textcoords='offset points', ha=ha, va=va, fontsize=8.6 if big else 7.8, color='white', zorder=13,
                 fontweight='bold' if big else 'normal', bbox=dict(boxstyle='square,pad=0.28', fc=PAL['band'], ec='none', alpha=0.9))
axm.annotate('', xy=(XLIM[0] + 0.55 * M_PER_IN, YLIM[1] - 0.35 * M_PER_IN), xytext=(XLIM[0] + 0.55 * M_PER_IN, YLIM[1] - 0.85 * M_PER_IN), zorder=11,
             arrowprops=dict(arrowstyle='-|>', color='white', lw=1.4, mutation_scale=14, path_effects=STROKE(3.4)))
axm.text(XLIM[0] + 0.55 * M_PER_IN, YLIM[1] - 0.92 * M_PER_IN, 'N', ha='center', va='top', fontsize=10, color='white', zorder=11, path_effects=HALO())
sbx, sby = XLIM[0] + 5.45 * M_PER_IN, YLIM[0] + 0.40 * M_PER_IN                    # 5 km scale bar, between the two lower insets
axm.plot([sbx, sbx + 5000], [sby, sby], color='white', lw=2.2, solid_capstyle='butt', zorder=11, path_effects=STROKE(4.4))
for xx in (sbx, sbx + 5000):
    axm.plot([xx, xx], [sby - 250, sby + 250], color='white', lw=1.2, zorder=11, path_effects=STROKE(3.2))
axm.text(sbx + 2500, sby + 450, '5 km', ha='center', va='bottom', fontsize=9, color='white', zorder=11, path_effects=HALO())

# ---- inset 1: the zoom, lower right
IN_W = 3.6
IX, IY = PW - 0.2 - IN_W, WIN_B + 0.17
axi = fig.add_axes(fr(IX, IY, IN_W, IN_W), facecolor=PAL['bg']); axi.set_zorder(20)
axi.imshow(rgb, extent=IMG_EXT, origin='upper', interpolation='bilinear', zorder=1)
axi.set_xlim(bx0, bx0 + BOX_M); axi.set_ylim(by0, by0 + BOX_M); axi.set_aspect('equal'); axi.set_xticks([]); axi.set_yticks([])
for s in axi.spines.values():
    s.set_edgecolor('white'); s.set_linewidth(1.4)
inbox = (cx > bx0 - 100) & (cx < bx0 + BOX_M + 100) & (cy > by0 - 100) & (cy < by0 + BOX_M + 100)
add_footprints(axi, inbox, 0.3)
axi.plot([bx0 + 150, bx0 + 1150], [by0 + 170] * 2, color='white', lw=2.2, solid_capstyle='butt', zorder=8, path_effects=STROKE(4.4))
axi.text(bx0 + 650, by0 + 260, '1 km', ha='center', va='bottom', fontsize=8.5, color='white', zorder=8, path_effects=HALO())
for (mx, my), (ix_, iy_) in (((bx0 + BOX_M, by0 + BOX_M), (IX, IY + IN_W)), ((bx0 + BOX_M, by0), (IX, IY))):
    axm.annotate('', xy=(mx, my), xycoords='data', xytext=(ix_ / PW, iy_ / PH), textcoords=TA, zorder=11,
                 arrowprops=dict(arrowstyle='-', color='white', lw=0.8, alpha=0.65, shrinkA=0, shrinkB=0))
top.text(IX / PW, (IY + IN_W + 0.05) / PH, f'{CITY.title()}  ·  4.5 km × 4.5 km, most hidden when standing\nbuildings by the lowest height that sees them', transform=top.transAxes,
         ha='left', va='bottom', fontsize=8.4, color='white', linespacing=1.3, bbox=dict(boxstyle='square,pad=0.35', fc=PAL['band'], ec='none'))

# ---- inset 2: terrain profile along the line of sight, lower left
PX0, PWD, PHT = 0.2, 4.65, 2.80
PY0 = WIN_B + 0.17
pan.add_patch(Rectangle((PX0 / PW, PY0 / PH), PWD / PW, PHT / PH, transform=pan.transAxes, fc=PAL['band'], ec=PAL['rule'], lw=1.0, alpha=0.95))
top.text((PX0 + 0.16) / PW, (PY0 + PHT - 0.14) / PH, f"Line of sight from Naasa Hablood to the city centre  ·  {D_LINE / 1000:.1f} km", transform=top.transAxes, ha='left', va='top',
         fontsize=8.4, color='white')
axp = fig.add_axes(fr(PX0 + 0.82, PY0 + 0.62, PWD - 0.82 - 0.18, PHT - 0.62 - 0.52), facecolor=PAL['band']); axp.set_zorder(22)
ymin = float(np.floor((zt.min() - 40) / 50) * 50)
ymax = float(max(z_obs0 + 100 + 30, zt.max() + 30))
axp.fill_between(ds / 1000, ymin, zt, color='#4A4A4A', lw=0)
axp.plot(ds / 1000, zt, color='white', lw=0.8)
for h in HEIGHTS:
    p = profile[h]
    axp.plot(ds / 1000, p['line'], color=TINT[h], lw=1.4, zorder=5)
    if p['blocked']:
        b_ = p['first_block'] / 1000
        axp.plot([b_], [float(np.interp(b_ * 1000, ds, p['line']))], marker='x', color=TINT[h], ms=5, mew=1.6, zorder=6, clip_on=False)
axp.plot([D_LINE / 1000], [z_tgt - CC * D_LINE ** 2 / (2 * R_EARTH) + TARGET_H], marker='o', color='white', ms=3.6, zorder=7, clip_on=False)
axp.set_xlim(0, D_LINE / 1000); axp.set_ylim(ymin, ymax)
axp.set_xticks(range(0, int(D_LINE / 1000) + 1, 2)); axp.set_yticks([v for v in range(int(math.ceil(ymin / 100) * 100), int(ymax), 100)])
axp.tick_params(colors=PAL['muted'], labelsize=7.2, length=2.5, width=0.6)
axp.set_xlabel('distance from the summit (km)', color=PAL['muted'], fontsize=7.4, labelpad=2)
axp.set_ylabel('elevation (m)', color=PAL['muted'], fontsize=7.4, labelpad=3)
for s_ in axp.spines.values():
    s_.set_edgecolor(PAL['rule'])
for k_, h in enumerate(HEIGHTS):
    state = 'blocked  (x)' if profile[h]['blocked'] else 'reaches the city'
    yy = 0.93 - 0.115 * k_
    axp.plot([0.47, 0.55], [yy, yy], transform=axp.transAxes, color=TINT[h], lw=1.6, zorder=8)
    axp.text(0.58, yy, f'{h} m up: {state}', transform=axp.transAxes, ha='left', va='center', fontsize=7.4, color='white', zorder=8)

# title band
page.add_patch(Rectangle((0, 1 - TOP), 1, TOP, transform=TA, fc=PAL['band'], ec='none', zorder=12))
page.plot([0, 1], [1 - TOP] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
page.text(0.5, 1 - 0.022, f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', transform=TA, ha='center', va='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
page.text(0.5, 1 - 0.058, ' '.join(CITY), transform=TA, ha='center', va='center', fontsize=54, fontweight='bold', color=PAL['ink'], zorder=13)
page.text(0.5, 1 - 0.096, 'What can you see from Naasa Hablood, the hills above the city?', transform=TA, ha='center', va='center', fontsize=15, color=PAL['muted'], zorder=13)

# legend + notes band
page.add_patch(Rectangle((0, 0), 1, BOT, transform=TA, fc=PAL['band'], ec='none', zorder=12))
page.plot([0, 1], [BOT] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
page.text(0.045, BOT - 0.016, 'IN SIGHT FROM THE SUMMIT, BY OBSERVER HEIGHT ABOVE THE GROUND   ·   LEFT SWATCH: LAND   ·   RIGHT SWATCH: BUILDINGS', transform=TA, ha='left', va='center',
          fontsize=8.8, fontweight='bold', color=PAL['teal'], zorder=13)
SW, SH = 0.021, 0.021 * 12 / 14
cols = (0.045, 0.285, 0.525, 0.765)
sub = [f'{town_share[0]:.1f}% of the city\'s buildings', f'a further {town_share[1]:.1f}%', f'a further {town_share[2]:.1f}%', f'{town_share[3]:.1f}%, even from 100 m']
tints = [TINT[2], TINT[20], TINT[100], HIDDEN]
for k in range(4):
    x0, yy = cols[k], BOT - 0.047
    page.add_patch(Rectangle((x0, yy - SH / 2), SW, SH, transform=TA, fc=tints[k], ec='none', zorder=13))
    page.add_patch(Rectangle((x0 + SW + 0.004, yy - SH / 2), SW, SH, transform=TA, fc=CLS_COL[k], ec='none', zorder=13))
    page.text(x0 + 2 * SW + 0.016, yy + 0.0055, CLS_NAME[k], transform=TA, ha='left', va='center', fontsize=10, color='white', zorder=13)
    page.text(x0 + 2 * SW + 0.016, yy - 0.0105, sub[k], transform=TA, ha='left', va='center', fontsize=8.8, color=PAL['muted'], zorder=13)
n_other = int((in_frame & ~town).sum())
summit_lo = min(float(srow['main run'][col(2)]), float(srow['observer at the highest DEM cell within 500 m'][col(2)]))
summit_hi = max(float(srow['main run'][col(2)]), float(srow['observer at the highest DEM cell within 500 m'][col(2)]))
far = [float(srow[f'observer 100 m {a}'][col(2)]) for a in ('east', 'north')]
notes = (
    f'In sight = a {TARGET_H:g} m-high target (a roof) can be seen from the stated height above the summit; 30 m surface model (it includes buildings), curvature and refraction applied.',
    f'Percentages are for the {nt:,} footprints in the city (the largest group linked within 150 m). The other {n_other:,} footprints in the frame are drawn but not counted.',
    f'Position matters: at the summit and at the model\'s highest cell, 30 m away, {summit_lo:.0f}–{summit_hi:.0f}% are in sight standing; 100 m down the far (east or north) slope, {min(far):.1f}–{max(far):.1f}%.',
    f"SUMMIT  OpenStreetMap contributors (ODbL), point tagged {int(float(vant['ele_osm_m'])):,} m  ·  BUILDINGS  Google Open Buildings, machine-detected, not a cadastre  ·  "
    'WGS 84 / UTM zone 38N (EPSG:32638)',
    'Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved',
)
for txt, yy, fs_ in zip(notes, (0.080, 0.064, 0.048, 0.032, 0.016), (8.1, 8.3, 8.1, 8.0, 7.2)):
    page.text(0.045, yy, txt, transform=TA, ha='left', va='center', fontsize=fs_, color=PAL['muted'], zorder=13)

fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)

# ---------------------------------------------------------------- tables
with open(OUT_STATS, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['class', 'lowest_observer_height_m', 'city_buildings', 'share_of_city_pct', 'other_footprints_in_frame'])
    names = ['seen standing on the summit', 'added from a 20 m mast', 'added from 100 m up', 'never in sight, even from 100 m']
    for k in range(4):
        w.writerow([names[k], [2, 20, 100, ''][k], int(town_counts[k]), f'{town_share[k]:.1f}', int((in_frame & ~town & (cls == k)).sum())])
    w.writerow(['All', '', nt, '100.0', n_other])
KEY = dict(dpi=DPI, png=OUT.name, scale_m_per_inch=M_PER_IN, frame_e_m=list(XLIM), frame_n_m=[round(v, 1) for v in YLIM], observer_e_n_m=[OX, OY],
           observer_osm_node=int(vant['osm_node']), observer_osm_ele_m=float(vant['ele_osm_m']), observer_dem_ground_m=round(z_obs0, 1), target_height_m=TARGET_H,
           city_footprints=nt, other_footprints_in_frame=n_other, footprints_in_frame=int(in_frame.sum()),
           city_class_counts=[int(v) for v in town_counts], city_class_share_pct=[round(float(v), 1) for v in town_share],
           city_cumulative_in_sight_pct={str(h): round(float(v), 1) for h, v in zip(HEIGHTS, np.cumsum(town_share[:3]))},
           sensitivity_pct={s['variant']: [float(s[col(h)]) for h in HEIGHTS] for s in sens},
           land_in_sight_km2_in_frame={str(h): round(area_km2[h], 1) for h in HEIGHTS}, frame_km2=round(frame_km2, 1),
           line_of_sight_km=round(D_LINE / 1000, 2), city_centre_dem_m=round(z_tgt, 1), city_centre_e_n_m=[round(TX), round(TY)],
           zoom_box=dict(origin_e_m=bx0, origin_n_m=by0, size_m=BOX_M, city_buildings=box_city, not_seen_standing=box_not_standing),
           profile={str(h): dict(blocked=profile[h]['blocked'], first_block_km=None if profile[h]['first_block'] is None else round(profile[h]['first_block'] / 1000, 2),
                                 viewshed_at_city_centre_cell=profile[h]['viewshed_centre_cell'], viewshed_any_neighbouring_cell=profile[h]['viewshed_any_neighbour']) for h in HEIGHTS})
OUT_KEY.write_text(json.dumps(KEY, indent=2), encoding='utf-8')
print(f"city {nt:,} footprints; class shares {[round(float(v), 1) for v in town_share]}; cumulative {KEY['city_cumulative_in_sight_pct']}; other in frame {n_other:,}")
print('zoom box:', KEY['zoom_box'])
print('profile checks (blocked? / viewshed at the city-centre cell / any neighbour):', {h: (profile[h]['blocked'], profile[h]['viewshed_centre_cell'], profile[h]['viewshed_any_neighbour']) for h in HEIGHTS})
print('land in sight in the frame (km2):', KEY['land_in_sight_km2_in_frame'], 'of', KEY['frame_km2'])
