"""#30DayMapChallenge 2026 | Prompting only | Africa, drawn by water: the continent from its rivers and lakes alone.

Made from a single prompt (see README.md). Run from anywhere:   python -I africa_water_map.py        (-I: the downloaded files are untrusted data, so Python ignores the current directory)

Inputs (read only, SHA-256 asserted), both from hydrosheds.org:
  downloads/hydrorivers_africa/HydroRIVERS_v10_af_shp.zip    HydroRIVERS v1.0, Africa (1,527,551 river reaches; Madagascar included)
  downloads/hydrolakes/HydroLAKES_polys_v10_shp.zip          HydroLAKES v1.0, lake polygons of the world
Tools: ogr2ogr from the GDAL command-line tools found on PATH (GDAL 3.13.1 was used), numpy and matplotlib. No network access.

Method
  projection   Lambert azimuthal equal-area centred on 5 N, 20 E (done by ogr2ogr while reading)
  rivers       stream order (ORD_STRA) 3 and above everywhere; in the arid belts, where few streams reach order 3, order 1 and above (the Sahara, and the dry south-west), so that the water network does not leave a hole
  lakes        HydroLAKES polygons of 10 square kilometres or more whose Continent field says Africa (Madagascar included)
  drawing      width and brightness follow the long-term mean discharge of each reach (DIS_AV_CMS, on a log scale): faint blue-grey threads for small streams up to bright cyan-white trunks; lakes are filled with the
               brightest colour; the lines are slightly transparent and drawn from the smallest to the largest, so dense basins glow. No coastline, borders, land fill, basemap or graticule
  labels       the Nile, Congo, Niger, Zambezi and Orange sit beside the highest-discharge reach nearest to a given point; the lakes are labelled at the centre of the HydroLAKES polygon of that name

Writes outputs/Africa_Water_Day10_Prompting_v1.png (3600 x 4500 px, 300 dpi, 4:5), Africa_Water_Counts.csv and Africa_Water_Key_numbers.json.
"""
import csv, hashlib, json, os, re, shutil, subprocess, tempfile, time
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib import patheffects as pe

csv.field_size_limit(10 ** 9)                                                                                   # lake outlines are long WKT strings
ROOT = Path(__file__).resolve().parent
RIV_ZIP, LAK_ZIP = ROOT / 'downloads' / 'hydrorivers_africa' / 'HydroRIVERS_v10_af_shp.zip', ROOT / 'downloads' / 'hydrolakes' / 'HydroLAKES_polys_v10_shp.zip'
RIV_SHP, LAK_SHP = 'HydroRIVERS_v10_af_shp/HydroRIVERS_v10_af.shp', 'HydroLAKES_polys_v10_shp/HydroLAKES_polys_v10.shp'
RIV_SHA = '63cc615134d8812b73f27ee9dfd9d790c520af96bc609dfc97bcd47811fec125'
LAK_SHA = '9ef63498569dd7ccd0b8d8852da026e009a75f42d293f00e483f3b9fcfe8e1f9'
OUTPUT = ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
STEM = 'Africa_Water_Day10_Prompting_v1'
DPI, PW, PH = 300, 12.0, 15.0
BG = '#0b0f14'
LAEA = '+proj=laea +lat_0=5 +lon_0=20 +x_0=0 +y_0=0 +datum=WGS84 +units=m +no_defs'
MIN_ORDER = 3                                                                                    # stream order kept everywhere
ARID_BOXES = {'Sahara': (-18.0, 14.0, 37.0, 34.0), 'south-west': (11.0, -33.0, 28.0, -17.0)}   # lon/lat boxes where order 1 and above is kept
LAKE_MIN_KM2 = 10.0
AFRICA_BOX = (-20.0, -36.0, 56.0, 38.0)
t0 = time.time()
ogr2ogr = shutil.which('ogr2ogr'); assert ogr2ogr, 'ogr2ogr (GDAL command-line tools) is needed'
assert hashlib.sha256(RIV_ZIP.read_bytes()).hexdigest() == RIV_SHA, 'the HydroRIVERS file is not the one this script was built for'
if LAK_SHA:
    assert hashlib.sha256(LAK_ZIP.read_bytes()).hexdigest() == LAK_SHA, 'the HydroLAKES file is not the one this script was built for'


def ogr(src, where, spat, select, dst):
    cmd = [ogr2ogr, '-f', 'CSV', str(dst), src, '-t_srs', LAEA, '-select', select, '-lco', 'GEOMETRY=AS_WKT']
    if where:
        cmd += ['-where', where]
    if spat:
        cmd += ['-spat', *[str(v) for v in spat]]
    r = subprocess.run(cmd, capture_output=True, text=True, env=dict(os.environ, GDAL_PAM_ENABLED='NO'))
    assert r.returncode == 0, r.stderr[:400]
    with open(dst, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh))


def line_xy(wkt):
    return np.fromstring(wkt[wkt.index('(') + 1:wkt.rindex(')')].replace(',', ' '), sep=' ').reshape(-1, 2)


def ring_xy(wkt):
    out = []
    for poly in re.findall(r'\(\(([^()]*(?:\),\s*\([^()]*)*)\)\)', wkt):
        out.append(np.fromstring(poly.split('),')[0].replace('(', '').replace(')', '').replace(',', ' '), sep=' ').reshape(-1, 2))
    return out


# ---------------------------------------------------------------- data
src_r = f'/vsizip/{RIV_ZIP}/{RIV_SHP}'
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    main = ogr(src_r, f'ORD_STRA >= {MIN_ORDER}', None, 'HYRIV_ID,ORD_STRA,DIS_AV_CMS', tmp / 'r3.csv')
    arid = []
    for name, box in ARID_BOXES.items():
        arid += ogr(src_r, 'ORD_STRA < %d' % MIN_ORDER, box, 'HYRIV_ID,ORD_STRA,DIS_AV_CMS', tmp / f'a_{name}.csv')
    lakes = ogr(f'/vsizip/{LAK_ZIP}/{LAK_SHP}', f"Lake_area >= {LAKE_MIN_KM2} AND Continent = 'Africa'", AFRICA_BOX, 'Hylak_id,Lake_name,Lake_area,Continent', tmp / 'lakes.csv')
seen, rows = set(), []
for r in main + arid:
    if r['HYRIV_ID'] not in seen:
        seen.add(r['HYRIV_ID']); rows.append(r)
n_main, n_arid = len(main), len(rows) - len(main)
RIV = [line_xy(r['WKT']) for r in rows]
Q = np.array([float(r['DIS_AV_CMS']) for r in rows]); ORD = np.array([int(r['ORD_STRA']) for r in rows])
LAK, LAK_A, LAK_N = [], [], []
for r in lakes:
    for g in ring_xy(r['WKT']):
        LAK.append(g); LAK_A.append(float(r['Lake_area'])); LAK_N.append(r['Lake_name'])
print(f'{len(RIV):,} river reaches ({n_main:,} of order {MIN_ORDER}+ and {n_arid:,} smaller ones in the arid boxes), {len(LAK):,} lake polygons of {LAKE_MIN_KM2:.0f} km2 or more ({time.time() - t0:.0f} s)')
# ---------------------------------------------------------------- frame
allx = np.concatenate([g[:, 0] for g in RIV]); ally = np.concatenate([g[:, 1] for g in RIV])
M_L, M_R, M_T, M_B = 0.55, 0.55, 0.75, 0.55
ex, ey = (allx.min(), allx.max()), (ally.min(), ally.max())
M_PER_IN = max((ex[1] - ex[0]) / (PW - M_L - M_R), (ey[1] - ey[0]) / (PH - M_T - M_B))
X0 = ex[0] - M_L * M_PER_IN - ((PW - M_L - M_R) * M_PER_IN - (ex[1] - ex[0])) / 2                 # centred sideways
Y1 = ey[1] + M_T * M_PER_IN                                                                         # the north edge of the data sits M_T inches below the top
XL, YL = (X0, X0 + PW * M_PER_IN), (Y1 - PH * M_PER_IN, Y1)
print(f'{M_PER_IN / 1000:.0f} km per inch; Africa spans {(ex[1] - ex[0]) / 1000:,.0f} x {(ey[1] - ey[0]) / 1000:,.0f} km')
# ---------------------------------------------------------------- colours and widths from discharge
lq = np.log10(np.maximum(Q, 0.01)); lo, hi = np.percentile(lq, 2), lq.max()
tt = np.clip((lq - lo) / (hi - lo), 0, 1)
STOPS = [(0.0, '#2E4560'), (0.35, '#34708F'), (0.68, '#3FB4D3'), (1.0, '#EAFCFF')]               # one cool hue: dim blue-grey to bright cyan-white
hexrgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
cols = np.stack([np.interp(tt, [s[0] for s in STOPS], [hexrgb(s[1])[c] for s in STOPS]) for c in range(3)], 1)
alpha = 0.42 + 0.50 * tt
widths = 0.16 + 2.7 * tt ** 1.7
order = np.argsort(Q)                                                                               # smallest first, so the largest rivers are on top
rgba = np.column_stack([cols, alpha])
# ---------------------------------------------------------------- draw
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=BG)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_axis_off(); ax.set_xlim(*XL); ax.set_ylim(*YL); ax.set_aspect('equal', adjustable='box')
ax.add_collection(PolyCollection(LAK, facecolors=STOPS[-1][1], edgecolors=STOPS[-1][1], linewidths=0.3, alpha=0.92, zorder=2))
ax.add_collection(LineCollection([RIV[i] for i in order], colors=rgba[order], linewidths=widths[order], capstyle='round', joinstyle='round', zorder=3))
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
to_pg = lambda x, y: ((x - XL[0]) / M_PER_IN, (y - YL[0]) / M_PER_IN)
LABEL_COL = '#CFDCE8'
HALO = [pe.withStroke(linewidth=2.6, foreground=BG)]
spaced = lambda s: ' '.join(list(s.replace(' ', '  ')))                              # letter-spaced: a thin space between letters, two non-breaking spaces between words
def label(txt, x, y, ang=0.0, size=8.6):
    px_, py_ = to_pg(x, y)
    pg.text(px_, py_, spaced(txt), fontsize=size, style='italic', color=LABEL_COL, ha='center', va='center', rotation=ang, rotation_mode='anchor', path_effects=HALO, zorder=9)
# the lake labels: the centre of the largest polygon of that name
LAKE_LABELS = {'Victoria': 'Lake Victoria', 'Tanganyika': 'Lake Tanganyika', 'Chad': 'Lake Chad'}
found_lakes = {}
for key, text in LAKE_LABELS.items():
    cand = [i for i, n in enumerate(LAK_N) if n == key or n == f'Lake {key}']
    assert cand, f'no HydroLAKES polygon named {key}'
    i = max(cand, key=lambda k: LAK_A[k]); g = LAK[i]
    found_lakes[key] = (float(g[:, 0].mean()), float(g[:, 1].mean()), LAK_A[i])
# the river labels: the highest-discharge reach within a radius of a given point (longitude, latitude of the point are given by hand), then the direction of the river there
def to_laea(lon, lat):
    r = subprocess.run(['gdaltransform', '-s_srs', 'EPSG:4326', '-t_srs', LAEA], input=f'{lon} {lat}\n', capture_output=True, text=True); assert r.returncode == 0
    return np.array(r.stdout.split()[:2], float)
vx = np.concatenate([g[:, 0] for g in RIV]); vy = np.concatenate([g[:, 1] for g in RIV]); vq = np.concatenate([np.full(len(g), q) for g, q in zip(RIV, Q)])
vid = np.concatenate([np.full(len(g), i) for i, g in enumerate(RIV)])
RIVER_LABELS = [('Nile', (31.6, 25.8), 'right'), ('Congo', (22.8, 0.55), 'left'), ('Niger', (3.2, 13.1), 'left'), ('Zambezi', (27.2, -16.6), 'left'), ('Orange', (20.6, -28.7), 'left')]
placed = {}
for name, (lon, lat), side in RIVER_LABELS:
    p = to_laea(lon, lat)
    near = np.flatnonzero(np.hypot(vx - p[0], vy - p[1]) <= 140000)
    k = near[np.argmax(vq[near])]
    g = RIV[vid[k]]; j = int(np.argmin(np.hypot(g[:, 0] - vx[k], g[:, 1] - vy[k])))
    a, b = g[max(j - 2, 0)], g[min(j + 2, len(g) - 1)]
    ang = np.degrees(np.arctan2(b[1] - a[1], b[0] - a[0]))
    ang = ang + 180 if ang > 90 else (ang - 180 if ang < -90 else ang)
    nx_, ny_ = -np.sin(np.radians(ang)), np.cos(np.radians(ang))
    off = 150000 * (1 if side == 'left' else -1)
    placed[name] = dict(x=float(vx[k] + off * nx_), y=float(vy[k] + off * ny_), angle=float(ang), reach_discharge_cms=float(vq[k]))
    label(name, placed[name]['x'], placed[name]['y'], ang)
for key, text in LAKE_LABELS.items():
    cx, cy, area = found_lakes[key]
    g = LAK[max([i for i, n in enumerate(LAK_N) if n in (key, f'Lake {key}')], key=lambda k: LAK_A[k])]
    ev, evec = np.linalg.eigh(np.cov((g - g.mean(0)).T)); elong = float(np.sqrt(ev[1] / max(ev[0], 1e-9)))
    if elong > 3.0:                                                                                   # a long lake (Tanganyika): the label runs along it, on its west side
        ang = float(np.degrees(np.arctan2(evec[1, 1], evec[0, 1]))); ang = ang + 180 if ang > 90 else (ang - 180 if ang < -90 else ang)
        nx_, ny_ = -np.sin(np.radians(ang)), np.cos(np.radians(ang))
        label(text, cx - abs(nx_) * 130000 - 0.0, cy + ny_ * 0 + 0.0, ang)
    else:                                                                                             # a rounder lake: the label sits above Chad and below Victoria
        label(text, cx + (20000 if key == 'Chad' else 190000), cy + (230000 if key == 'Chad' else -250000), 0.0)
# title, subtitle and credit
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', '#EAF2F8'); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
T(0.7, 1.42, 'Africa, drawn by water', fontsize=33, fontweight='bold')
T(0.72, 0.98, f'{len(RIV):,} river segments drawn: every reach of stream order {MIN_ORDER} and above, and the small ones across the dry belts', fontsize=9.6, color='#8FA3B5')
T(0.72, 0.62, 'Data: HydroSHEDS (HydroRIVERS, HydroLAKES)', fontsize=8.4, color='#6F8497')
fig.savefig(OUTPUT / f'{STEM}.png', dpi=DPI, facecolor=BG)
print('saved', OUTPUT / f'{STEM}.png', f'({time.time() - t0:.0f} s)')
counts = dict(river_reaches_drawn=len(RIV), reaches_order_3_plus=n_main, reaches_below_order_3_in_arid_boxes=n_arid, lake_polygons_drawn=len(LAK), lake_min_km2=LAKE_MIN_KM2,
              reaches_by_order={int(o): int((ORD == o).sum()) for o in sorted(set(ORD.tolist()))}, max_discharge_cms=round(float(Q.max()), 1))
with open(OUTPUT / 'Africa_Water_Counts.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['quantity', 'value'])
    for k, v in counts.items():
        w.writerow([k, json.dumps(v) if isinstance(v, dict) else v])
(OUTPUT / 'Africa_Water_Key_numbers.json').write_text(json.dumps(dict(png=f'{STEM}.png', dpi=DPI, rivers_sha256=RIV_SHA, lakes_sha256=hashlib.sha256(LAK_ZIP.read_bytes()).hexdigest(), counts=counts, projection=LAEA, km_per_inch=round(M_PER_IN / 1000, 1),
                                                                                  river_labels=placed, lake_labels={k: dict(x=round(v[0]), y=round(v[1]), area_km2=v[2]) for k, v in found_lakes.items()}, arid_boxes=ARID_BOXES), indent=2), encoding='utf-8')
