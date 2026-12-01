import csv, json, math, textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, PathPatch
from matplotlib.path import Path as MPath
from matplotlib import patheffects as pe

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
OUTPUT = ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
OUT = OUTPUT / 'Somalia_Runway_Reach_v1.png'      # v1: SWALIM named only in the DATA credit
OUT_CSV = OUTPUT / 'Somalia_Runway_Reach_Stats.csv'

DAY, PROMPT = '02', 'DISTANCE'
EXTENT = (39.4, 52.4, -1.9, 13.0)       # matches the Esri relief export
STEP = 0.02                              # analysis grid, degrees (about 2.2 km)
R_KM = 6371.0088
BANDS = [0, 25, 50, 75, 100]             # km; the last class is open-ended
CURVE_MAX = 320

# ---------------------------------------------------------------- data
runways = json.loads((DATA / 'swalim_runways.geojson').read_text())['features']
countries = json.loads((DATA / 'countries_map_extent.geojson').read_text())['features']
rw = [f['properties'] for f in runways]
xy_rw = np.array([f['geometry']['coordinates'] for f in runways])      # lon, lat
paved = np.array([p['rwy_paved'] == 'Yes' for p in rw])

assert len(runways) == 73, len(runways)
assert paved.sum() == 9, paved.sum()
assert len({p['final_id'] for p in rw}) == 73
assert all(abs(p['longitude'] - c[0]) < 1e-5 and abs(p['latitude'] - c[1]) < 1e-5 for p, c in zip(rw, xy_rw))
assert xy_rw[:, 0].min() > EXTENT[0] and xy_rw[:, 0].max() < EXTENT[1]
assert xy_rw[:, 1].min() > EXTENT[2] and xy_rw[:, 1].max() < EXTENT[3]
n_status_unknown = sum(p['status'] == 'Unknown' for p in rw)
n_closed_fw = sum(p['status'].startswith('Closed') for p in rw)

def by_name(n):
    return next(f for f in countries if f['properties']['ADMIN'] == n)

def outer_rings(f):
    g = f['geometry']
    polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    return [np.asarray(p[0]) for p in polys]

som, sol = by_name('Somalia'), by_name('Somaliland')
land_rings = outer_rings(som) + outer_rings(sol)

# ---------------------------------------------------------------- distance surface
lons = np.arange(EXTENT[0], EXTENT[1] + STEP / 2, STEP)
lats = np.arange(EXTENT[2], EXTENT[3] + STEP / 2, STEP)
LON, LAT = np.meshgrid(lons, lats)

def nearest_km(points):
    """Great-circle distance from every grid node to the nearest of `points` (lon, lat)."""
    d = np.full(LON.shape, np.inf)
    lat1, lon1 = np.radians(LAT), np.radians(LON)
    for lo, la in points:
        lat2, lon2 = math.radians(la), math.radians(lo)
        a = np.sin((lat1 - lat2) / 2) ** 2 + np.cos(lat1) * math.cos(lat2) * np.sin((lon1 - lon2) / 2) ** 2
        d = np.minimum(d, 2 * R_KM * np.arcsin(np.sqrt(a)))
    return d

D_ALL = nearest_km(xy_rw)
D_PAVED = nearest_km(xy_rw[paved])

nodes = np.c_[LON.ravel(), LAT.ravel()]
land = np.zeros(len(nodes), bool)
for r in land_rings:
    land |= MPath(r).contains_points(nodes)
land = land.reshape(LON.shape)
cell_km2 = np.cos(np.radians(LAT)) * (STEP * math.pi * R_KM / 180) ** 2     # area-weights, shrinking with latitude
w_land = cell_km2[land]

def reach_share(d, km):
    dv = d[land]
    return 100 * w_land[dv <= km].sum() / w_land.sum()

def curve(d, ts):
    order = np.argsort(d[land]); dv = d[land][order]; cw = np.cumsum(w_land[order]) / w_land.sum() * 100
    return np.array([cw[max(np.searchsorted(dv, t, 'right') - 1, 0)] for t in ts])

def farthest(d):
    i = np.argmax(np.where(land, d, -1))
    return d.ravel()[i], LON.ravel()[i], LAT.ravel()[i]

curve_x = np.arange(0, CURVE_MAX + 1, 2)
curve_all, curve_paved = curve(D_ALL, curve_x), curve(D_PAVED, curve_x)
band_share = [reach_share(D_ALL, hi) - (reach_share(D_ALL, lo) if lo else 0)
              for lo, hi in zip(BANDS, BANDS[1:] + [1e9])]
far_all, far_paved = farthest(D_ALL), farthest(D_PAVED)
s50_all, s50_paved = reach_share(D_ALL, 50), reach_share(D_PAVED, 50)

print(f'runways {len(runways)} ({paved.sum()} paved, status unknown {n_status_unknown}, closed to fixed wing {n_closed_fw})')
print(f'land area on grid: {w_land.sum():,.0f} km2')
print('share of land per band:', [f'{s:.1f}' for s in band_share], 'sum', round(sum(band_share), 1))
print(f'within 50 km: any {s50_all:.1f}%  paved {s50_paved:.1f}%')
print(f'farthest from any runway {far_all[0]:.0f} km at ({far_all[1]:.2f}E, {far_all[2]:.2f}N)')
print(f'farthest from a paved runway {far_paved[0]:.0f} km at ({far_paved[1]:.2f}E, {far_paved[2]:.2f}N)')
assert D_ALL[land].min() >= 0 and np.isfinite(D_ALL).all() and np.isfinite(D_PAVED).all()
assert abs(sum(band_share) - 100) < 1e-6

with OUT_CSV.open('w', newline='') as fh:
    wr = csv.writer(fh)
    wr.writerow(['distance_km', 'land_share_within_any_runway_pct', 'land_share_within_paved_runway_pct'])
    for t in (10, 25, 50, 75, 100, 150, 200, 250, 300):
        wr.writerow([t, f'{reach_share(D_ALL, t):.1f}', f'{reach_share(D_PAVED, t):.1f}'])

# ---------------------------------------------------------------- style
BG = '#081D2A'; WHITE = '#F0F4EC'; MUTED = '#99B2B8'; CYAN = '#7DDBCC'; ORANGE = '#F28B65'
DIM = '#06151F'
RAMP = ['#12566B', '#1F8A8A', '#5FB79A', '#9CCB8F', '#F6E48A']          # near -> far, light = far
plt.rcParams.update({'font.family': 'DejaVu Sans', 'text.color': WHITE, 'axes.labelcolor': MUTED})
fig = plt.figure(figsize=(12, 14), facecolor=BG)
ax = fig.add_axes([.075, .19, .595, .60], facecolor=BG)
ax.set_anchor('NW')

coslat = math.cos(math.radians(7.5)); kmdeg = math.pi * R_KM / 180
def xy(lon, lat): return np.asarray(lon) * coslat, np.asarray(lat)

# Relief is context only: dimmed so the distance surface carries the message.
e = json.loads((DATA / 'esri_shaded_relief_export.json').read_text())['response']['extent']
ax.imshow(plt.imread(DATA / 'esri_shaded_relief.png'), extent=[e['xmin'] * coslat, e['xmax'] * coslat, e['ymin'], e['ymax']],
          origin='upper', zorder=0, interpolation='bilinear')
x0m, x1m = EXTENT[0] * coslat, EXTENT[1] * coslat
ax.add_patch(Rectangle((x0m, EXTENT[2]), x1m - x0m, EXTENT[3] - EXTENT[2], facecolor=DIM, alpha=.74, zorder=1, lw=0))

# Quiet graticule.
for lon in [40, 44, 48, 52]:
    ax.plot(*xy([lon, lon], [EXTENT[2], EXTENT[3]]), color='#9FB4BB', alpha=.12, lw=.5, zorder=1.5)
    ax.text(lon * coslat, -1.67, f'{lon}°E', ha='center', fontsize=8, color='#6F8A94')
for lat in [0, 4, 8, 12]:
    ax.plot(*xy([EXTENT[0], EXTENT[1]], [lat, lat]), color='#9FB4BB', alpha=.12, lw=.5, zorder=1.5)
    ax.text(39.47 * coslat, lat + .06, f'{lat}°' + ('N' if lat else ''), fontsize=8, color='#6F8A94')

# Distance classes, clipped to Somalia + Somaliland so the coastline stays vector-crisp.
parts = []
for ring in land_rings:
    px, py = xy(ring[:, 0], ring[:, 1])
    parts.append((np.c_[px, py], [MPath.MOVETO] + [MPath.LINETO] * (len(px) - 2) + [MPath.CLOSEPOLY]))
land_path = MPath(np.vstack([p[0] for p in parts]), [c for p in parts for c in p[1]])
clip = PathPatch(land_path, transform=ax.transData, facecolor='none', edgecolor='none')
levels = [-1] + BANDS[1:] + [1e4]
fill = ax.contourf(lons * coslat, lats, D_ALL, levels=levels, colors=RAMP, alpha=.92, zorder=2)
fill.set_clip_path(clip)
lines = ax.contour(lons * coslat, lats, D_ALL, levels=BANDS[1:], colors=BG, linewidths=.45, alpha=.55, zorder=3)
lines.set_clip_path(clip)

# Outlines: neighbours quiet; Somalia / Somaliland coast solid; their shared de facto line dashed.
def draw_edges(ring, other_edges, solid_kw, dash_kw):
    shared = False; run = [ring[0]]
    pts = [tuple(p) for p in ring]
    for p, q in zip(pts[:-1], pts[1:]):
        is_shared = frozenset((p, q)) in other_edges
        if is_shared != shared and len(run) > 1:
            xr, yr = xy(*np.asarray(run).T); ax.plot(xr, yr, **(dash_kw if shared else solid_kw))
            run = [p]
        shared = is_shared
        run.append(q)
    if len(run) > 1:
        xr, yr = xy(*np.asarray(run).T); ax.plot(xr, yr, **(dash_kw if shared else solid_kw))

def edge_set(f):
    out = set()
    for r in outer_rings(f):
        t = [tuple(p) for p in r]; out |= {frozenset(pq) for pq in zip(t[:-1], t[1:])}
    return out

for f in countries:
    if f['properties']['ADMIN'] in ('Somalia', 'Somaliland'): continue
    for r in outer_rings(f):
        ax.add_patch(Polygon(np.c_[xy(r[:, 0], r[:, 1])], closed=True, facecolor='none', edgecolor='#8CA2AA', lw=.5, alpha=.7, zorder=3))
solid = dict(color='#DDE7EA', lw=.75, zorder=4, solid_capstyle='round')
dash = dict(color='#DDE7EA', lw=.8, ls=(0, (3, 3)), zorder=4)
for r in outer_rings(som): draw_edges(r, edge_set(sol), solid, dash)
for r in outer_rings(sol): draw_edges(r, edge_set(som), solid, {**dash, 'alpha': 0})   # dashed line drawn once, from Somalia's side

for name, lon, lat in [('ETHIOPIA', 42.9, 6.9), ('KENYA', 40.4, .2), ('YEMEN', 48.3, 12.55), ('DJIBOUTI', 42.55, 11.45)]:
    ax.text(*xy(lon, lat), name, ha='center', fontsize=11 if name != 'DJIBOUTI' else 8, color='#8FA6AE', fontweight='medium', zorder=5,
            path_effects=[pe.withStroke(linewidth=2.4, foreground=DIM)])
ax.text(*xy(47.4, 11.85), 'G U L F   O F   A D E N', fontsize=9, color='#6C8EA2', ha='center', zorder=5)
ax.text(*xy(50.65, 4.2), 'INDIAN\nOCEAN', fontsize=15, color='#6C8EA2', ha='center', va='center', linespacing=1.8, fontstyle='italic', alpha=.9, zorder=5)

# Runways: every verified location in white, paved runways emphasised.
ox, oy = xy(xy_rw[~paved, 0], xy_rw[~paved, 1])
ax.scatter(ox, oy, s=20, c=WHITE, edgecolor=BG, linewidth=.6, zorder=8)
px_, py_ = xy(xy_rw[paved, 0], xy_rw[paved, 1])
ax.scatter(px_, py_, s=250, color=ORANGE, alpha=.18, edgecolor='none', zorder=8.5)
ax.scatter(px_, py_, s=92, c=ORANGE, edgecolor=WHITE, linewidth=1.5, zorder=9)

labels = {   # SWALIM air_name -> (map label, label lon, label lat, ha)
    'Egal International': ('Hargeisa', 43.15, 8.85, 'right'),
    'Berbera': ('Berbera', 45.0, 11.25, 'center'),
    'Bossaso': ('Bosaso', 49.5, 12.1, 'left'),
    'Garoowe': ('Garowe', 47.95, 7.7, 'right'),
    'Abdullahi Yusef': ('Galkayo', 46.65, 7.2, 'right'),
    'Baidoa': ('Baidoa', 42.45, 3.8, 'right'),
    'Baledogle': ('Baledogle', 43.7, 1.75, 'right'),
    'Aden Adde International': ('Mogadishu', 46.4, 1.3, 'left'),
    'Kisimayu': ('Kismayo', 43.2, -.2, 'left'),
}
halo = [pe.withStroke(linewidth=3.2, foreground=DIM)]
for p, c in zip(rw, xy_rw):
    if p['air_name'] in labels:
        text, lx, ly, ha = labels[p['air_name']]
        ax.annotate(text, xy=xy(*c), xytext=xy(lx, ly), fontsize=10.5, ha=ha, va='center', color=WHITE, fontweight='medium',
                    arrowprops={'arrowstyle': '-', 'color': '#C9D6DA', 'linewidth': .65, 'shrinkA': 4, 'shrinkB': 7},
                    path_effects=halo, zorder=10)
assert {p['air_name'] for p in rw if p['rwy_paved'] == 'Yes'} == set(labels)

# Where the nearest runway is farthest away.
fx, fy = xy(far_all[1], far_all[2])
ax.scatter([fx], [fy], s=46, facecolor='none', edgecolor=WHITE, linewidth=1.1, zorder=9)
ax.annotate(f'≈{round(far_all[0] / 5) * 5} km from\nany runway', xy=(fx, fy), xytext=xy(far_all[1] + .8, far_all[2] + .4), fontsize=8.5,
            ha='left', va='center', color=WHITE, linespacing=1.35, path_effects=halo,
            arrowprops={'arrowstyle': '-', 'color': '#C9D6DA', 'linewidth': .6, 'shrinkA': 2, 'shrinkB': 4}, zorder=10)

ax.set_xlim(x0m, x1m); ax.set_ylim(EXTENT[2], EXTENT[3])
ax.set_aspect('equal'); ax.axis('off')

# North arrow and a scale measured at the projection's standard parallel.
nx, ny = xy(51.7, 10.3)
ax.annotate('', xy=(nx, ny + .7), xytext=(nx, ny), arrowprops={'arrowstyle': '-|>', 'color': MUTED, 'lw': 1.1, 'mutation_scale': 12}, zorder=11)
ax.text(nx, ny + .83, 'N', ha='center', fontsize=9, color=MUTED)
sx, sy = xy(48.9, -1.15); seg = 100 / kmdeg
for i in range(3):
    ax.add_patch(Rectangle((sx + i * seg, sy), seg, .065, facecolor=MUTED if i % 2 == 0 else BG, edgecolor=MUTED, lw=.5, zorder=10))
for i in [0, 1, 3]: ax.text(sx + i * seg, sy - .22, str(i * 100) + (' km' if i == 3 else ''), ha='center', fontsize=7.5, color=MUTED)

# ---------------------------------------------------------------- editorial frame
fig.text(.075, .94, '#30DAYMAPCHALLENGE', fontsize=10, color=CYAN, fontweight='bold')
fig.text(.075, .875, 'SOMALIA', fontsize=45, fontweight='bold')
fig.text(.075, .838, 'How far is the nearest runway?', fontsize=23, color=WHITE)
fig.text(.925, .88, DAY, fontsize=72, fontweight='bold', ha='right', color='#28505D')
fig.text(.923, .838, PROMPT, fontsize=12, fontweight='bold', ha='right', color=CYAN)
rule = lambda y, x0=.075, x1=.925: fig.add_artist(plt.Line2D([x0, x1], [y, y], color='#325461', lw=.8))
rule(.814)

# Right column: legend, marker key, reach curve.
CX, CR = .708, .925
fig.text(CX, .783, 'NEAREST RUNWAY', fontsize=8.5, color=CYAN, fontweight='bold')
fig.text(CR, .783, '% OF LAND', fontsize=8.5, color=MUTED, ha='right', fontweight='bold')
edges = BANDS + [None]
for i, (col, share) in enumerate(zip(RAMP, band_share)):
    y = .745 - i * .0275
    lab = f'{edges[i]}–{edges[i + 1]} km' if edges[i + 1] else f'{edges[i]}+ km'
    fig.add_artist(Rectangle((CX, y - .0085), .018, .0155, facecolor=col, edgecolor='none', transform=fig.transFigure))
    fig.text(CX + .028, y, lab, fontsize=10, va='center')
    fig.text(CR, y, f'{share:.1f}', fontsize=10, va='center', ha='right', color=MUTED)
rule(.607, CX, CR)
fig.add_artist(plt.Line2D([CX + .009], [.58], marker='o', markersize=math.sqrt(92) * .8, markerfacecolor=ORANGE, markeredgecolor=WHITE,
                          markeredgewidth=1.3, transform=fig.transFigure))
fig.text(CX + .028, .58, f'Paved runway · {paved.sum()}', fontsize=10, va='center')
fig.add_artist(plt.Line2D([CX + .009], [.553], marker='o', markersize=math.sqrt(20) * .8, markerfacecolor=WHITE, markeredgecolor=BG,
                          transform=fig.transFigure))
fig.text(CX + .028, .553, f'Other runway · {(~paved).sum()}', fontsize=10, va='center')
rule(.522, CX, CR)

fig.text(CX, .495, 'SHARE OF LAND WITHIN REACH', fontsize=8.5, color=CYAN, fontweight='bold')
cax = fig.add_axes([CX + .018, .318, CR - CX - .03, .145], facecolor='none')
cax.plot(curve_x, curve_all, color=CYAN, lw=2); cax.plot(curve_x, curve_paved, color=ORANGE, lw=2)
cax.set_xlim(0, CURVE_MAX); cax.set_ylim(0, 100)
cax.set_xticks([0, 100, 200, 300]); cax.set_yticks([0, 50, 100]); cax.set_yticklabels(['0', '50', '100%'])
cax.tick_params(colors='#8CA6AE', labelsize=8, length=2.5, width=.6)
cax.grid(color='#54717A', alpha=.25, lw=.5)
for s in ('top', 'right'): cax.spines[s].set_visible(False)
for s in ('left', 'bottom'): cax.spines[s].set_color('#54717A'); cax.spines[s].set_linewidth(.6)
cax.axvline(50, color=WHITE, lw=.7, ls=(0, (2, 2)), alpha=.7)
cax.scatter([50, 50], [s50_all, s50_paved], s=22, c=[CYAN, ORANGE], edgecolor=BG, linewidth=.8, zorder=5)
cax.text(58, s50_all - 5, f'{s50_all:.0f}%', color=CYAN, fontsize=9, fontweight='bold', va='top')
cax.text(58, s50_paved - 6, f'{s50_paved:.0f}%', color=ORANGE, fontsize=9, fontweight='bold', va='center')
cax.set_xlabel('km to nearest runway', fontsize=8, color=MUTED, labelpad=3)
for x, col, lab in [(CX + .018, CYAN, 'Any runway'), (CX + .105, ORANGE, 'Paved runway only')]:
    fig.add_artist(plt.Line2D([x, x + .014], [.4755, .4755], color=col, lw=2, transform=fig.transFigure))
    fig.text(x + .019, .4755, lab, fontsize=8.5, color=col, va='center')
assert 45 < s50_all < 55       # the callout below says "about half"
NB = ' '
callout = textwrap.fill(f'About half of the land is within 50{NB}km of a runway. Only {s50_paved:.0f}% is within 50{NB}km of a paved one.', 32)
fig.text(CX, .243, callout, fontsize=10.5, color=WHITE, linespacing=1.45, va='top')

# Bottom band: counts, farthest distances, notes and sources.
rule(.18)
fig.text(.075, .141, f'{len(runways)}', fontsize=36, fontweight='bold', color=WHITE)
fig.text(.16, .1485, 'verified runway\nlocations', fontsize=11, color=MUTED, linespacing=1.5, va='center')
fig.text(.355, .141, f'{round(far_all[0] / 5) * 5}', fontsize=36, fontweight='bold', color=CYAN)
fig.text(.455, .1485, 'km from any runway at\nthe most remote point', fontsize=11, color=MUTED, linespacing=1.5, va='center')
fig.text(.66, .141, f'{round(far_paved[0] / 5) * 5}', fontsize=36, fontweight='bold', color=ORANGE)
fig.text(.76, .1485, 'km from a paved runway\nat the most remote point', fontsize=11, color=MUTED, linespacing=1.5, va='center')
fig.text(.075, .108, 'Straight-line (great-circle) distance from land to the nearest of the 73 verified runway locations; not travel time or road access.', fontsize=9, color=MUTED)
fig.text(.075, .09, f'All locations are included: operating status is unknown for {n_status_unknown} and {n_closed_fw} are closed to fixed-wing aircraft. '
         'Cartographic use only, not for aviation or flight planning.', fontsize=9, color=MUTED)
fig.text(.075, .061, 'DATA  SWALIM (FAO)  ·  Somalia Airfields and Airports: Verified Runway Locations and Aviation Codes, 2026  ·  BOUNDARIES  Natural Earth (de facto)', fontsize=8, color='#8CA6AE')
fig.text(.075, .045, 'BASEMAP / RELIEF  Esri Shaded Relief · © 2014 Esri · Source elevation: USGS', fontsize=8, color='#8CA6AE')
fig.text(.075, .025, 'Equidistant cylindrical · WGS 84 · 7.5° N standard parallel · distances on a 0.02° grid, area-weighted', fontsize=8, color='#8CA6AE')

fig.savefig(OUT, dpi=300, facecolor=BG)
print(OUT)
print('Dimensions: 3600 x 4200 px')
