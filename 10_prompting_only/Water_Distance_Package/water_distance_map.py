"""#30DayMapChallenge 2026 | Day 10: Prompting only | Every mapped building in Somalia, coloured by distance to the nearest mapped water point.

Made from a single prompt (see README.md). Run from anywhere:   python -I water_distance_map.py        (-I: the downloaded file is untrusted data, so Python ignores the current directory)

Input (read only, SHA-256 asserted):  downloads/geofabrik_somalia/somalia-261109.osm.pbf   the OpenStreetMap extract for Somalia made by Geofabrik on 9 November 2026 (ODbL 1.0)
Tools: ogr2ogr and gdaltransform from the GDAL command-line tools found on PATH (GDAL 3.13.1 was used), numpy and matplotlib. No network access.

Method
  buildings     every OSM feature tagged building=* (except building=no), one point per building: the centroid of its footprint
  water points  OSM points tagged man_made = water_well, water_tap, borehole or water_point; amenity = drinking_water or water_point; natural = spring; or any pump=* tag
  coastline     OSM ways tagged natural=coastline
  projection    all three layers are reprojected from WGS 84 to UTM zone 38N (EPSG:32638), as asked; Somalia reaches about 6.4 degrees east of that zone's central meridian (45 E), where distances
                are stretched by about 0.6 per cent, and about 4 degrees west of it (0.2 per cent)
  distance      straight-line distance in metres from every building to the nearest water point (exact, brute force)
  classes       five quantile classes: each holds one fifth of the buildings (the edges are the 20th, 40th, 60th and 80th percentiles of the distances)
  drawing       one pixel grid; each pixel takes the colour of the class that most of its buildings belong to, and its brightness grows with the number of buildings; dark background, no basemap

Writes outputs/Somalia_Water_Distance_Day10_Prompting_v1.png (3600 x 4500 px, 300 dpi, 4:5), Somalia_Water_Distance_Classes.csv and Somalia_Water_Distance_Key_numbers.json.
"""
import csv, hashlib, json, os, re, shutil, subprocess, tempfile, time
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib import patheffects as pe

ROOT = Path(__file__).resolve().parent
PBF = ROOT / 'downloads' / 'geofabrik_somalia' / 'somalia-261109.osm.pbf'
PBF_SHA = 'e95a125a7b7f207ba41524a6722b89d5c783e738ac13866cb244c1c8a8ad0142'
OUTPUT = ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
STEM = 'Somalia_Water_Distance_Day10_Prompting_v1'
DPI, PW, PH = 300, 12.0, 15.0                                                                      # 4:5 portrait, 3600 x 4500 px
PAL = dict(bg='#0a0e13', ink='#EAEFF4', muted='#8E9BA8', rule='#2A3440', coast='#7B93AB', water='#58A6D8')
RAMP = ['#5573BB', '#21918C', '#5EC962', '#BDDF26', '#FDE725']                                     # viridis from 0.25 to 1 (the first step lightened to stand out on the dark page): near water is cool, far from water is warm and bright
t0 = time.time()
assert hashlib.sha256(PBF.read_bytes()).hexdigest() == PBF_SHA, 'the OSM file is not the one this script was built for'
GDAL = {n: shutil.which(n) for n in ('ogr2ogr', 'gdaltransform')}
assert all(GDAL.values()), 'the GDAL command-line tools ogr2ogr and gdaltransform are needed'


def ogr(sql, dst):
    r = subprocess.run([GDAL['ogr2ogr'], '-f', 'CSV', str(dst), str(PBF), '-dialect', 'SQLite', '-sql', sql], capture_output=True, text=True, env=dict(os.environ, GDAL_PAM_ENABLED='NO'))
    assert r.returncode == 0, r.stderr[:400]


def to_utm(lon, lat):
    """WGS 84 -> EPSG:32638, in chunks through gdaltransform"""
    out = np.empty((len(lon), 2))
    for i in range(0, len(lon), 400000):
        txt = ''.join(f'{x!r} {y!r}\n' for x, y in zip(lon[i:i + 400000].tolist(), lat[i:i + 400000].tolist()))
        r = subprocess.run([GDAL['gdaltransform'], '-s_srs', 'EPSG:4326', '-t_srs', 'EPSG:32638'], input=txt, capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[:300]
        out[i:i + 400000] = np.array([l.split()[:2] for l in r.stdout.strip().splitlines()], float)
    return out


# ---------------------------------------------------------------- data
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    ogr("SELECT osm_id, ST_X(ST_Centroid(geometry)) AS lon, ST_Y(ST_Centroid(geometry)) AS lat FROM multipolygons WHERE building IS NOT NULL AND building != 'no'", tmp / 'b.csv')
    ogr("SELECT osm_id, man_made, other_tags, ST_X(geometry) AS lon, ST_Y(geometry) AS lat FROM points WHERE man_made IN ('water_well', 'water_tap', 'borehole', 'water_point') "
        "OR other_tags LIKE '%\"amenity\"=>\"drinking_water\"%' OR other_tags LIKE '%\"amenity\"=>\"water_point\"%' OR other_tags LIKE '%\"natural\"=>\"spring\"%' OR other_tags LIKE '%\"pump\"=>%'", tmp / 'w.csv')
    ogr("SELECT osm_id, AsText(geometry) AS wkt FROM lines WHERE other_tags LIKE '%\"natural\"=>\"coastline\"%'", tmp / 'c.csv')
    with open(tmp / 'b.csv', encoding='utf-8', newline='') as fh:
        b = np.array([(float(r['lon']), float(r['lat'])) for r in csv.DictReader(fh)])
    with open(tmp / 'w.csv', encoding='utf-8', newline='') as fh:
        wrows = list(csv.DictReader(fh))
    w = np.array([(float(r['lon']), float(r['lat'])) for r in wrows])
    with open(tmp / 'c.csv', encoding='utf-8', newline='') as fh:
        coast_ll = [np.array([[float(v) for v in p.split()] for p in re.findall(r'\(([^()]*)\)', r['wkt'])[0].split(',')]) for r in csv.DictReader(fh)]
NB, NW = len(b), len(w)
kinds = {}
for r in wrows:
    tags = dict(re.findall(r'"([^"]+)"=>"([^"]*)"', r['other_tags']))
    k = r['man_made'] if r['man_made'] in ('water_well', 'water_tap', 'borehole', 'water_point') else (f"amenity={tags['amenity']}" if tags.get('amenity') in ('drinking_water', 'water_point') else ('natural=spring' if tags.get('natural') == 'spring' else 'pump'))
    kinds[k] = kinds.get(k, 0) + 1
print(f'{NB:,} buildings, {NW:,} water points {kinds}, {len(coast_ll):,} coastline ways ({time.time() - t0:.0f} s)')
bu, wu = to_utm(b[:, 0], b[:, 1]), to_utm(w[:, 0], w[:, 1])
cl = np.concatenate(coast_ll); cu = to_utm(cl[:, 0], cl[:, 1]); coast_off = np.concatenate([[0], np.cumsum([len(c) for c in coast_ll])])
coast = [cu[a:b_] for a, b_ in zip(coast_off[:-1], coast_off[1:])]
# ---------------------------------------------------------------- distance and classes
dist = np.empty(NB, np.float32)
for i in range(0, NB, 4000):
    d2 = (bu[i:i + 4000, None, 0] - wu[None, :, 0]) ** 2 + (bu[i:i + 4000, None, 1] - wu[None, :, 1]) ** 2
    dist[i:i + 4000] = np.sqrt(d2.min(1))
edges = np.quantile(dist, [0.2, 0.4, 0.6, 0.8])
cls = np.searchsorted(edges, dist, side='left')                                                 # 0..4: up to the 20th percentile, ..., above the 80th
counts = np.bincount(cls, minlength=5)
print('class edges (m):', edges.round(), 'buildings per class:', counts, f'({time.time() - t0:.0f} s)')

def fmt(m):
    return f'{m:.0f} m' if m < 950 else (f'{m / 1000:.1f} km' if m < 9950 else f'{m / 1000:.0f} km')
labels = [f'up to {fmt(edges[0])}'] + [f'{fmt(edges[i])} to {fmt(edges[i + 1])}' for i in range(3)] + [f'over {fmt(edges[3])}']

# ---------------------------------------------------------------- frame: Somalia fills a 12 x 15 in page with a title strip on top
M_L, M_R, M_T, M_B = 0.4, 0.4, 2.1, 0.7
ex = (min(bu[:, 0].min(), cu[:, 0].min()), max(bu[:, 0].max(), cu[:, 0].max()))
ey = (min(bu[:, 1].min(), cu[:, 1].min()), max(bu[:, 1].max(), cu[:, 1].max()))
M_PER_IN = max((ex[1] - ex[0]) / (PW - M_L - M_R), (ey[1] - ey[0]) / (PH - M_T - M_B))
X0 = ex[0] - (PW - M_R) * M_PER_IN + (ex[1] - ex[0]) + 0.0                                         # right-aligned: the east edge of the data sits at the right margin
X0 = ex[1] - (PW - M_R) * M_PER_IN
Y1 = ey[1] + M_T * M_PER_IN                                                                         # the north edge of the data sits M_T inches below the top of the page
NPX_X, NPX_Y = int(PW * DPI), int(PH * DPI)
M_PER_PX = M_PER_IN / DPI
def to_px(xy):
    return ((xy[:, 0] - X0) / M_PER_PX).astype(int), ((Y1 - xy[:, 1]) / M_PER_PX).astype(int)
px, py = to_px(bu)
assert px.min() >= 0 and px.max() < NPX_X and py.min() >= 0 and py.max() < NPX_Y, 'the data leave the page'
print(f'{M_PER_IN / 1000:.1f} km per inch, {M_PER_PX:.0f} m per pixel')
# one grid per class, then the dominant class and the count of every pixel
flat = py * NPX_X + px
grid = np.stack([np.bincount(flat[cls == k], minlength=NPX_X * NPX_Y).reshape(NPX_Y, NPX_X) for k in range(5)]).astype(np.float32)
tot = grid.sum(0)
dom = grid.argmax(0)
# each occupied pixel is made 5 x 5 pixels big (about 2 km) so that a lone building can be seen; the brighter of the neighbouring pixels wins
R = 2
def grow(a):
    o = a.copy()
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            if dy or dx:
                s = np.roll(np.roll(a, dy, 0), dx, 1)
                o = np.maximum(o, s)
    return o
pix = tot > 0
bright_ref = np.log1p(np.quantile(tot[pix], 0.995))
bright = np.where(pix, 0.78 + 0.22 * np.clip(np.log1p(tot) / bright_ref, 0, 1), 0)
dom_g = np.where(pix, dom + 1, 0).astype(np.float32)
bright_g = grow(bright)
sel = np.zeros_like(dom_g)                                                                          # the class of the pixel that gave the larger brightness
for dy in range(-R, R + 1):
    for dx in range(-R, R + 1):
        sb, sd = np.roll(np.roll(bright, dy, 0), dx, 1), np.roll(np.roll(dom_g, dy, 0), dx, 1)
        sel = np.where(sb >= bright_g - 1e-9, np.where(sb > 0, sd, sel), sel)
img = np.zeros((NPX_Y, NPX_X, 4), np.float32)
rgb = np.array([[int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)] for h in RAMP], np.float32)
m = bright_g > 0
img[m, :3] = rgb[sel[m].astype(int) - 1] * bright_g[m, None]
img[m, 3] = 1.0
# ---------------------------------------------------------------- draw
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
axm = fig.add_axes([0, 0, 1, 1]); axm.set_axis_off()
axm.set_xlim(X0, X0 + PW * M_PER_IN); axm.set_ylim(Y1 - PH * M_PER_IN, Y1)
axm.set_aspect('equal', adjustable='box')
axm.imshow(img, extent=(X0, X0 + PW * M_PER_IN, Y1 - PH * M_PER_IN, Y1), origin='upper', interpolation='nearest', zorder=2)
for c in coast:
    axm.plot(c[:, 0], c[:, 1], color=PAL['coast'], lw=0.9, solid_joinstyle='round', zorder=3)
axm.scatter(wu[:, 0], wu[:, 1], s=1.3, c=PAL['water'], marker='o', linewidths=0, alpha=0.75, zorder=4)
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', PAL['ink']); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
T(M_L + 0.1, PH - 0.62, 'DISTANCE TO WATER', fontsize=38, fontweight='bold')
T(M_L + 0.1, PH - 1.15, 'Every building mapped in Somalia, coloured by how far it is', fontsize=14, color=PAL['muted'])
T(M_L + 0.1, PH - 1.45, 'from the nearest mapped water point', fontsize=14, color=PAL['muted'])
T(M_L + 0.1, PH - 1.88, f'#30DAYMAPCHALLENGE 2026  ·  DAY 10  ·  PROMPTING ONLY     {NB / 1e6:.2f} million buildings  ·  {NW:,} water points', fontsize=9, fontweight='bold', color='#7DB7D6')
# legend: compact, in the empty sea at the lower right
LX, LW, LT = PW - M_R - 3.9, 3.9, 4.05                                                              # left edge, width and top of the legend box (inches)
LB = LT - 2.5
pg.add_patch(Rectangle((LX, LB), LW, LT - LB, fc=PAL['bg'], ec=PAL['rule'], lw=0.8, alpha=0.95, zorder=8))
T(LX + 0.2, LT - 0.28, 'DISTANCE TO THE NEAREST WATER POINT', fontsize=8.6, fontweight='bold', color='#7DB7D6')
T(LX + 0.2, LT - 0.52, 'each class holds one fifth of the buildings', fontsize=8.2, color=PAL['muted'])
for k in range(5):
    yy = LT - 0.88 - 0.27 * k
    pg.add_patch(Rectangle((LX + 0.2, yy - 0.085), 0.36, 0.17, fc=RAMP[k], ec='none', zorder=9))
    T(LX + 0.72, yy, labels[k], fontsize=10.5)
yw = LT - 0.88 - 0.27 * 5 - 0.03
pg.scatter([LX + 0.38], [yw], s=16, c=PAL['water'], linewidths=0, zorder=9)
T(LX + 0.72, yw, 'a mapped water point', fontsize=10.5)
# scale bar (200 km), below the legend
sb_len = 200000.0 / M_PER_IN
sx, sy = LX + 0.2, 1.2
pg.plot([sx, sx + sb_len], [sy, sy], color=PAL['ink'], lw=2.0, solid_capstyle='butt', zorder=9)
for xx in (sx, sx + sb_len):
    pg.plot([xx, xx], [sy - 0.06, sy + 0.06], color=PAL['ink'], lw=1.2, zorder=9)
T(sx + sb_len + 0.15, sy, '200 km', fontsize=9.5, ha='left')
T(PW - M_R - 0.05, 0.42, '© OpenStreetMap contributors', fontsize=9, ha='right', color=PAL['muted'])
T(M_L + 0.1, 0.42, 'OpenStreetMap is mapped unevenly: an empty area may be unmapped, and "far" may mean no water point was mapped nearby.', fontsize=7.6, color=PAL['muted'])
fig.savefig(OUTPUT / f'{STEM}.png', dpi=DPI, facecolor=PAL['bg'])
print('saved', OUTPUT / f'{STEM}.png', f'({time.time() - t0:.0f} s)')
# ---------------------------------------------------------------- tables
with open(OUTPUT / 'Somalia_Water_Distance_Classes.csv', 'w', newline='', encoding='utf-8') as fh:
    wr = csv.writer(fh)
    wr.writerow(['class', 'label', 'from_m', 'to_m', 'buildings', 'share_pct'])
    lo = [0.0] + edges.tolist(); hi = edges.tolist() + [float(dist.max())]
    for k in range(5):
        wr.writerow([k + 1, labels[k], round(lo[k], 1), round(hi[k], 1), int(counts[k]), f'{100 * counts[k] / NB:.1f}'])
(OUTPUT / 'Somalia_Water_Distance_Key_numbers.json').write_text(json.dumps(dict(
    png=f'{STEM}.png', dpi=DPI, pbf_sha256=PBF_SHA, buildings=NB, water_points=NW, water_point_kinds=kinds, coastline_ways=len(coast_ll), class_edges_m=[round(float(e), 1) for e in edges], buildings_per_class=[int(c) for c in counts],
    median_distance_m=round(float(np.median(dist)), 1), max_distance_m=round(float(dist.max()), 1), km_per_inch=round(M_PER_IN / 1000, 2), m_per_pixel=round(M_PER_PX, 1), crs='EPSG:32638'), indent=2), encoding='utf-8')
