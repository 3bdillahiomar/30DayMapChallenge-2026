"""#30DayMapChallenge 2026 | Day 7: 10-minute map | The sea off Berbera: how fast does the sea floor fall away? Version 2: the same map, recoloured.

One data layer (the ETOPO1 global relief model, 1 arc-minute, for the Gulf off Berbera) and one script. Depth is shaded from light (shallow) to dark (deep),
land is cream and shaded by its relief, contours mark 100 to 1,500 m, rings show the distance from Berbera's piers, and a profile runs due north from the
piers out to sea. The depth is from a global model, not a nautical chart; it is accurate to about the grid size (1.85 km) at best.

Run with:  python -I make_map.py     (-I: the downloaded files are untrusted data, so Python ignores the current directory)
Reads downloads/etopo1_erddap/etopo1_berbera.csv and downloads/osm_overpass/berbera_osm.json (only for where the piers are).
Writes outputs/Berbera_Sea_Day07_10MinuteMap_v2.png and Berbera_Sea_Key_numbers_v2.json; stops if Berbera_Sea_Stats.csv or the key numbers differ from version 1. No network. Needs only numpy and matplotlib.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).

Version 2 changes colours only: a light cream page with navy, ochre, teal, terracotta and purple (picked from a friend's two sample maps; the same palette as Day 8 version 2). Data, method, layout and
text are those of version 1, so every number is the same; the script checks this against version 1's files and does not rewrite them.
"""
import csv, io, json, math, os
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib import patheffects as pe

ROOT = Path(__file__).resolve().parent
GRID, OSM, OUTPUT = ROOT / 'downloads' / 'etopo1_erddap' / 'etopo1_berbera.csv', ROOT / 'downloads' / 'osm_overpass' / 'berbera_osm.json', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Berbera_Sea_Day07_10MinuteMap_v2'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
OUT_STATS, OUT_KEY = OUTPUT / 'Berbera_Sea_Stats.csv', OUTPUT / 'Berbera_Sea_Key_numbers.json'                  # version 1's files: read and compared, never written
OUT_KEY2 = OUTPUT / 'Berbera_Sea_Key_numbers_v2.json'

DAY, PROMPT = '07', '10-MINUTE MAP'
# light palette read from two sample maps: page cream FBF8F1, land cream F0E9DF, navy ink 182A36, ochre C68A0C, teal 1E788A, terracotta C05436, purple 5A369C, stone C6C3B4, grey-brown 96907E, sea E2EAEC.
# 'muted' is the sample's grey-brown made darker, and 'amber_text' / 'amber_small' are the sample's ochre made darker, so text reaches a contrast of 4.5:1 or more on the cream page.
PAL = dict(bg='#FBF8F1', band='#FBF8F1', ink='#182A36', muted='#6F6A5B', teal='#1E788A', rule='#D8CFBC', amber='#C68A0C', amber_text='#AE7200', amber_small='#9A6400')
INK = PAL['ink']
SEA_STOPS = [(0, '#DCE8EA'), (100, '#B9D3D8'), (300, '#8DB9C3'), (700, '#4F94A6'), (1200, '#1E788A'), (2000, '#182A36')]      # depth in metres -> colour: pale sea, teal, navy
LAND_STOPS = [(0, '#EFE9DA'), (300, '#E4DCC9'), (1000, '#D0C8B3'), (1800, '#B8B09B'), (2600, '#96907E')]                          # height in metres -> colour: cream to grey-brown
CONTOURS = [100, 200, 500, 1000, 1500]
R_EARTH = 6371.0088

def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def ramp(v, stops):
    xs = [s[0] for s in stops]; cs = np.array([hexrgb(s[1]) for s in stops])
    return np.stack([np.interp(v, xs, cs[:, c]) for c in range(3)], axis=-1)

# ---------------------------------------------------------------- data
rows = list(csv.reader(open(GRID, encoding='utf-8')))[2:]
la, lo, zz = (np.array([float(r[i]) for r in rows]) for i in range(3))
lats, lons = np.unique(np.round(la, 6)), np.unique(np.round(lo, 6))
assert len(lats) * len(lons) == len(rows), (len(lats), len(lons), len(rows))
z = np.full((len(lats), len(lons)), np.nan)
z[np.searchsorted(lats, np.round(la, 6)), np.searchsorted(lons, np.round(lo, 6))] = zz
assert not np.isnan(z).any()
STEP_KM = math.radians(lats[1] - lats[0]) * R_EARTH
osm = json.load(open(OSM))
pier_pts = np.array([(p['lon'], p['lat']) for w in osm['elements'] if w.get('tags', {}).get('man_made') == 'pier' for p in w['geometry']])
BLON, BLAT = float(pier_pts[:, 0].mean()), float(pier_pts[:, 1].mean())               # Berbera: the centre of its OpenStreetMap piers
print(f'grid {z.shape[0]} x {z.shape[1]} cells of {STEP_KM:.2f} km; lat {lats[0]:.3f}-{lats[-1]:.3f}, lon {lons[0]:.3f}-{lons[-1]:.3f}; Berbera piers centre {BLON:.4f} E {BLAT:.4f} N ({len(pier_pts)} pier nodes)')

def hav(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2); dl = np.radians(lon2 - lon1)
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * R_EARTH * np.arcsin(np.sqrt(a))
LON2, LAT2 = np.meshgrid(lons, lats)
dist = hav(BLAT, BLON, LAT2, LON2)                                                   # km from Berbera to every grid cell
near = {d: float(dist[z <= -d].min()) for d in (100, 200, 500, 1000, 1500)}   # nearest cell at least this deep
zmax_i = np.unravel_index(np.argmax(z), z.shape)
zmin_i = np.unravel_index(np.argmin(z), z.shape)
land_max, sea_max = float(z[zmax_i]), float(-z[zmin_i])
print('nearest water at least this deep (km from the piers):', {k: round(v, 1) for k, v in near.items()})
print(f'highest cell {land_max:.0f} m at {lats[zmax_i[0]]:.3f} N {lons[zmax_i[1]]:.3f} E, {dist[zmax_i]:.0f} km away; deepest cell {sea_max:.0f} m at {lats[zmin_i[0]]:.3f} N {lons[zmin_i[1]]:.3f} E, {dist[zmin_i]:.0f} km away')

def bilinear(lon_, lat_):
    u = (lon_ - lons[0]) / (lons[1] - lons[0]); v = (lat_ - lats[0]) / (lats[1] - lats[0])
    j0, i0 = np.floor(u).astype(int), np.floor(v).astype(int); fu, fv = u - j0, v - i0
    return z[i0, j0] * (1 - fu) * (1 - fv) + z[i0, j0 + 1] * fu * (1 - fv) + z[i0 + 1, j0] * (1 - fu) * fv + z[i0 + 1, j0 + 1] * fu * fv
PROF_KM = 80.0
d_km = np.linspace(0, PROF_KM, 400)
p_lat = BLAT + np.degrees(d_km / R_EARTH)                                            # due north from the piers
prof = bilinear(np.full_like(d_km, BLON), p_lat)
cross = {}
for dd in (100, 200, 500, 1000, 1500):
    k = np.flatnonzero(prof <= -dd)
    cross[dd] = round(float(d_km[k[0]]), 1) if len(k) else None
print('due north: first reaches this depth at (km):', cross, f'; depth at {PROF_KM:.0f} km: {-prof[-1]:.0f} m; value at the piers: {prof[0]:.0f} m')

# ---------------------------------------------------------------- page, frame
PW, PH = 12.0, 14.0
TOP, BOT = 0.105, 0.165
WIN_B, WIN_T = PH * BOT, PH * (1 - TOP)
LON0, LON1, LAT0, LAT1 = 44.30, 45.70, 9.95, 11.65
C0 = math.cos(math.radians(10.8))
x_of = lambda lon_: (lon_ - LON0) * C0
W_U, H_U = (LON1 - LON0) * C0, LAT1 - LAT0
H_IN = WIN_T - WIN_B
W_IN = H_IN * W_U / H_U
MAP_X = PW - 0.25 - W_IN                                                             # the map sits on the right, a text panel on the left
M_PER = H_U * 111.195 / H_IN                                                         # km per inch on the map

# raster: sea by depth, land by height with a little relief shading
zz_ = z.copy()
rgb = np.where((zz_ < 0)[..., None], ramp(np.clip(-zz_, 0, None), SEA_STOPS), ramp(np.clip(zz_, 0, None), LAND_STOPS))
dzdy = np.gradient(np.where(zz_ > 0, zz_, 0) * 3.0, axis=0) / (STEP_KM * 1000)
dzdx = np.gradient(np.where(zz_ > 0, zz_, 0) * 3.0, axis=1) / (STEP_KM * 1000 * C0)
slope, aspect = np.arctan(np.hypot(dzdx, dzdy)), np.arctan2(dzdy, -dzdx)
hs = np.clip(np.sin(np.radians(40)) * np.cos(slope) + np.cos(np.radians(40)) * np.sin(slope) * np.cos(np.radians(315) - aspect), 0, 1)
rgb = np.where((zz_ > 0)[..., None], rgb * (0.55 + 0.6 * hs[..., None]), rgb)
rgb = np.clip(rgb, 0, 1)

plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
page = fig.add_axes([0, 0, 1, 1]); page.set_axis_off(); page.set_xlim(0, 1); page.set_ylim(0, 1)
TA = page.transAxes
axm = fig.add_axes([MAP_X / PW, WIN_B / PH, W_IN / PW, H_IN / PH], facecolor=PAL['bg'])
axm.imshow(rgb, extent=(x_of(lons[0] - 0.5 * (lons[1] - lons[0])), x_of(lons[-1] + 0.5 * (lons[1] - lons[0])), lats[0] - 0.5 * (lats[1] - lats[0]), lats[-1] + 0.5 * (lats[1] - lats[0])),
           origin='lower', interpolation='bilinear', zorder=1)
XS = (lons - LON0) * C0
cs_a = axm.contour(XS, lats, -z, levels=[c_ for c_ in CONTOURS if c_ <= 500], colors=INK, linewidths=0.55, alpha=0.5, zorder=3)          # shallow contours are navy, deep ones cream: each shows on its own water
cs_b = axm.contour(XS, lats, -z, levels=[c_ for c_ in CONTOURS if c_ > 500], colors=PAL['band'], linewidths=0.55, alpha=0.7, zorder=3)
for cs_ in (cs_a, cs_b):
    axm.clabel(cs_, fmt=lambda v: f'{v:,.0f} m', fontsize=7, inline=True)
axm.contour(XS, lats, z, levels=[0], colors=INK, linewidths=1.0, alpha=0.85, zorder=4)
bx, by = x_of(BLON), BLAT
for r_km in (10, 25, 50, 75):
    ring_ = Circle((bx, by), r_km / 111.195, fill=False, ec=INK, lw=0.8, ls=(0, (3, 3)), alpha=0.8, zorder=5)
    ring_.set_path_effects([pe.Stroke(linewidth=2.4, foreground=PAL['band'], alpha=0.6), pe.Normal()])                      # a cream edge keeps the ring visible on the deep water
    axm.add_patch(ring_)
    axm.text(bx + r_km / 111.195 * math.cos(math.radians(62)), by + r_km / 111.195 * math.sin(math.radians(62)), f'{r_km} km', color=INK, fontsize=8, ha='left', va='bottom', zorder=6,
             bbox=dict(boxstyle='square,pad=0.15', fc=PAL['band'], ec='none', alpha=0.7))
axm.plot([bx, bx], [by, by + PROF_KM / 111.195], color=PAL['amber'], lw=1.6, zorder=7)
axm.scatter([bx], [by], s=60, c='#FFFFFF', edgecolor=INK, lw=1.3, zorder=8)
axm.text(bx + 0.025, by - 0.035, 'Berbera', color=INK, fontsize=11, fontweight='bold', ha='left', va='top', zorder=8,
         bbox=dict(boxstyle='square,pad=0.25', fc=PAL['band'], ec='none', alpha=0.9))
axm.text(x_of(44.62), 11.42, 'G U L F   O F   A D E N', color=PAL['band'], fontsize=12, style='italic', ha='left', va='center', alpha=0.9, zorder=6, rotation=0)
axm.set_xlim(0, W_U); axm.set_ylim(LAT0, LAT1); axm.set_aspect('equal'); axm.set_xticks([]); axm.set_yticks([])
for s in axm.spines.values():
    s.set_edgecolor(PAL['rule'])
# scale bar (50 km) and north arrow
sx, sy = 0.06, LAT0 + 0.06
axm.plot([sx, sx + 50 / 111.195], [sy, sy], color=INK, lw=2.2, solid_capstyle='butt', zorder=9)
for xx in (sx, sx + 50 / 111.195):
    axm.plot([xx, xx], [sy - 0.015, sy + 0.015], color=INK, lw=1.2, zorder=9)
axm.text(sx + 25 / 111.195, sy + 0.03, '50 km', color=INK, ha='center', va='bottom', fontsize=8.5, zorder=9)
axm.annotate('', xy=(W_U - 0.06, LAT1 - 0.04), xytext=(W_U - 0.06, LAT1 - 0.17), arrowprops=dict(arrowstyle='-|>', color=PAL['band'], lw=1.4, mutation_scale=14), zorder=9)
axm.text(W_U - 0.06, LAT1 - 0.185, 'N', color=PAL['band'], ha='center', va='top', fontsize=10, zorder=9)

# left panel: the headline, the profile, the colour key
PX0, PX1 = 0.25, MAP_X - 0.25
PWI = PX1 - PX0
page.add_patch(Rectangle((PX0 / PW, (WIN_T - 2.15) / PH), PWI / PW, 2.15 / PH, transform=TA, fc=PAL['band'], ec=PAL['rule'], lw=0.9))
page.text((PX0 + 0.22) / PW, (WIN_T - 0.12) / PH, f"{near[1000]:.0f} km", transform=TA, ha='left', va='top', fontsize=50, fontweight='bold', color=PAL['amber_text'])
for k, s in enumerate(("from Berbera's piers to", 'the first water 1,000 m deep', '(in any direction)')):
    page.text((PX0 + 0.24) / PW, (WIN_T - 1.05 - 0.27 * k) / PH, s, transform=TA, ha='left', va='top', fontsize=(12.2 if k < 2 else 9.8), color=(INK if k < 2 else PAL['muted']))
at_edge = zmax_i[0] <= 1 or zmax_i[0] >= len(lats) - 2
page.text((PX0 + 0.24) / PW, (WIN_T - 1.88) / PH, f"inland: {land_max:,.0f} m high{' at the edge of this map' if at_edge else ''}, {dist[zmax_i]:.0f} km away", transform=TA, ha='left', va='top', fontsize=9.0, color=PAL['muted'])

PY1 = WIN_T - 2.45                                                                   # top of the profile block, inches
PHT = 3.0
page.add_patch(Rectangle((PX0 / PW, (PY1 - PHT) / PH), PWI / PW, PHT / PH, transform=TA, fc=PAL['band'], ec=PAL['rule'], lw=0.9))
page.text((PX0 + 0.22) / PW, (PY1 - 0.14) / PH, 'DEPTH DUE NORTH (amber line)', transform=TA, ha='left', va='top', fontsize=8.0, fontweight='bold', color=PAL['teal'])
axp = fig.add_axes([(PX0 + 0.85) / PW, (PY1 - PHT + 0.62) / PH, (PWI - 1.1) / PW, (PHT - 1.05) / PH], facecolor=PAL['band'])
axp.fill_between(d_km, -prof, 2300, where=-prof > 0, color='#8DB9C3', lw=0)
axp.plot(d_km, -prof, color=INK, lw=1.1)
axp.axhline(0, color=PAL['muted'], lw=0.7)
for dd in (200, 500, 1000):
    axp.axhline(dd, color=INK, lw=0.5, ls=':', alpha=0.4)
    if cross[dd] is not None:
        axp.plot([cross[dd]], [dd], 'o', color=PAL['amber'], ms=4.5, zorder=5)
        axp.text(cross[dd] + 1.5, dd - 25, f'{dd:,} m at {cross[dd]:.0f} km', color=PAL['amber_small'], fontsize=7.8, ha='left', va='bottom')
axp.set_xlim(0, PROF_KM); axp.set_ylim(2300, -150)
axp.set_xticks([0, 20, 40, 60, 80]); axp.set_yticks([0, 500, 1000, 1500, 2000])
axp.tick_params(colors=PAL['muted'], labelsize=7.4, length=2.5)
axp.set_xlabel('distance from the piers (km)', color=PAL['muted'], fontsize=7.8, labelpad=2)
axp.set_ylabel('depth (m)', color=PAL['muted'], fontsize=7.8, labelpad=3)
for s in axp.spines.values():
    s.set_edgecolor(PAL['rule'])

KY1 = PY1 - PHT - 0.28
page.text(PX0 / PW, KY1 / PH, 'SEA DEPTH', transform=TA, ha='left', va='top', fontsize=8.4, fontweight='bold', color=PAL['teal'])
kbar = fig.add_axes([PX0 / PW, (KY1 - 0.62) / PH, PWI / PW, 0.2 / PH]); kbar.set_xticks([]); kbar.set_yticks([])
kbar.imshow(ramp(np.linspace(0, 2000, 300), SEA_STOPS)[None, :, :], aspect='auto', extent=(0, 2000, 0, 1))
for s in kbar.spines.values():
    s.set_visible(False)
for v in (0, 1000, 2000):
    page.text((PX0 + PWI * v / 2000) / PW, (KY1 - 0.68) / PH, f'{v:,} m' if v else '0', transform=TA, ha='left' if v == 0 else ('right' if v == 2000 else 'center'), va='top', fontsize=7.6, color=PAL['muted'])
page.text(PX0 / PW, (KY1 - 1.08) / PH, 'LAND HEIGHT', transform=TA, ha='left', va='top', fontsize=8.4, fontweight='bold', color=PAL['teal'])
lbar = fig.add_axes([PX0 / PW, (KY1 - 1.7) / PH, PWI / PW, 0.2 / PH]); lbar.set_xticks([]); lbar.set_yticks([])
lbar.imshow(ramp(np.linspace(0, 2600, 300), LAND_STOPS)[None, :, :], aspect='auto', extent=(0, 2600, 0, 1))
for s in lbar.spines.values():
    s.set_visible(False)
for v in (0, 1000, 2000):
    page.text((PX0 + PWI * v / 2600) / PW, (KY1 - 1.76) / PH, f'{v:,} m' if v else '0', transform=TA, ha='left' if v == 0 else 'center', va='top', fontsize=7.6, color=PAL['muted'])
TY1 = KY1 - 2.2                                                                      # a small table: the nearest water of each depth, any direction
page.text(PX0 / PW, TY1 / PH, 'NEAREST WATER THIS DEEP', transform=TA, ha='left', va='top', fontsize=8.4, fontweight='bold', color=PAL['teal'])
for k, dd in enumerate((100, 200, 500, 1000, 1500)):
    page.text((PX0 + 0.05) / PW, (TY1 - 0.34 - 0.27 * k) / PH, f'{dd:,} m deep', transform=TA, ha='left', va='top', fontsize=10, color=INK)
    page.text((PX0 + PWI - 0.05) / PW, (TY1 - 0.34 - 0.27 * k) / PH, f'{near[dd]:.0f} km from the piers', transform=TA, ha='right', va='top', fontsize=10, color=PAL['amber_small'] if dd == 1000 else PAL['muted'])

# title band
page.add_patch(Rectangle((0, 1 - TOP), 1, TOP, transform=TA, fc=PAL['band'], ec='none', zorder=12))
page.plot([0, 1], [1 - TOP] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
page.text(0.5, 1 - 0.020, f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', transform=TA, ha='center', va='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
page.text(0.5, 1 - 0.057, 'T H E   S E A   O F   B E R B E R A', transform=TA, ha='center', va='center', fontsize=34, fontweight='bold', color=PAL['ink'], zorder=13)
page.text(0.5, 1 - 0.087, 'How fast does the sea floor fall away from the shore?', transform=TA, ha='center', va='center', fontsize=14.5, color=PAL['muted'], zorder=13)

# notes band
page.add_patch(Rectangle((0, 0), 1, BOT, transform=TA, fc=PAL['band'], ec='none', zorder=12))
page.plot([0, 1], [BOT] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
notes = (
    'A 10-minute map: one data layer and one script. The depths come from a global relief model with a 1 arc-minute grid (about 1.85 km), so read them as rough; this is not a nautical chart.',
    'Depth is metres below mean sea level and land height is metres above it. Contours at 100, 200, 500, 1,000 and 1,500 m; rings every 10 to 75 km from Berbera; plate carr\u00e9e scaled by cos 10.8\u00b0.',
    f"Berbera is the centre of its OpenStreetMap piers ({BLAT:.3f} N, {BLON:.3f} E). Distances are straight lines; 'due north' follows the meridian. The coast is the model's zero line, so it is coarser than a real shoreline.",
    'DATA  ETOPO1 Global Relief Model, Amante and Eakins 2009, NOAA NGDC, via NOAA ERDDAP (free to use; may contain inaccuracies)  ·  PIERS  OpenStreetMap contributors (ODbL)',
)
for txt, yy in zip(notes, (0.1205, 0.0975, 0.0745, 0.0515)):
    page.text(0.045, yy, txt, transform=TA, ha='left', va='center', fontsize=7.9, color=PAL['muted'], zorder=13)
page.text(0.045, 0.0245, '#30DayMapChallenge 2026  |  Day 7: 10-minute map', transform=TA, ha='left', va='center', fontsize=8.1, color=PAL['muted'], zorder=13)

fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)

# ---------------------------------------------------------------- tables
KEY = dict(dpi=DPI, png=OUT.name, grid_cells=[int(z.shape[0]), int(z.shape[1])], grid_step_km=round(STEP_KM, 3), window_lat=[float(lats[0]), float(lats[-1])], window_lon=[float(lons[0]), float(lons[-1])],
           berbera_lon_lat=[round(BLON, 5), round(BLAT, 5)], pier_nodes_used=int(len(pier_pts)),
           nearest_water_at_least_this_deep_km={str(k): round(v, 1) for k, v in near.items()},
           due_north_first_reaches_depth_km={str(k): v for k, v in cross.items()}, depth_at_80_km_north_m=round(float(-prof[-1])), model_value_at_piers_m=round(float(prof[0]), 1),
           highest_cell_m=land_max, highest_cell_lat_lon=[float(lats[zmax_i[0]]), float(lons[zmax_i[1]])], highest_cell_km_from_berbera=round(float(dist[zmax_i]), 1),
           deepest_cell_m=sea_max, deepest_cell_lat_lon=[float(lats[zmin_i[0]]), float(lons[zmin_i[1]])], deepest_cell_km_from_berbera=round(float(dist[zmin_i]), 1),
           sea_share_of_window_pct=round(100 * float((z < 0).mean()), 1))
key1 = json.loads(OUT_KEY.read_text(encoding='utf-8'))
key_now = json.loads(json.dumps(KEY))
assert {k: v for k, v in key_now.items() if k not in ('dpi', 'png')} == {k: v for k, v in key1.items() if k not in ('dpi', 'png')}, 'the key numbers differ from version 1'
buf = io.StringIO(newline=''); w = csv.writer(buf)
w.writerow(['depth_m', 'nearest_km_from_berbera_any_direction', 'first_reached_due_north_km'])
for d in (100, 200, 500, 1000, 1500):
    w.writerow([d, round(near[d], 1), cross.get(d, '')])
assert OUT_STATS.read_bytes() == buf.getvalue().encode('utf-8'), 'the stats table differs from version 1'
print('key numbers and stats table identical to version 1')
OUT_KEY2.write_text(json.dumps(dict(KEY, version=2, palette=dict(PAL, sea_stops=SEA_STOPS, land_stops=LAND_STOPS)), indent=2), encoding='utf-8')
