"""Day 5 (Sight) | Ceerigaabo: prepare the derived data from the three downloaded files.

Run from anywhere:   python -I prepare_data.py        (-I: the downloaded files are untrusted data, so Python ignores the current directory)

Inputs (read only; each in its own folder under downloads/):
  downloads/google_open_buildings/3d9_buildings.csv.gz         Google Open Buildings v3, S2 level-4 tile 3d9 (47.7 MB)
  downloads/copernicus_dem/Copernicus_DSM_COG_10_N10_00_E047_00_DEM.tif   Copernicus GLO-30 DEM tile N10 E047 (38.6 MB, 1 arc-second)
  downloads/osm_overpass/peaks_within_45km.json                OSM natural=peak nodes within 45 km of Ceerigaabo (Overpass, 5 Nov 2026)
Uses the GDAL command-line tools (ogr2ogr, gdalwarp, gdal_translate, gdaltransform, gdal_viewshed) found on PATH; GDAL 3.13.1 was used.

Writes to data/:
  ceerigaabo_area_buildings.geojson.gz   the footprints in a 75 x 65 km box around the town, EPSG:32638, coordinates rounded to 0.1 m
  osm_peaks.csv                          the OSM peaks with UTM coordinates
  dem_utm38n_30m.tif / .npz              the DEM warped to UTM 38N at 30 m (bilinear), as GeoTIFF and as a numpy array
  town.npz                               which footprints form the town (the largest cluster linked within 150 m) and its centre
  viewshed_shimbiris_{2,20,100}m.tif / viewshed.npz   the viewsheds (255 visible, 0 hidden) from the OSM Shimbiris point, observer 2, 20 and 100 m
                                         above the ground, target height 3 m, earth curvature and refraction coefficient 0.85714
  viewshed_sensitivity.csv               how the share of town buildings in view changes with target height and observer position
No network access.
"""
import csv, gzip, json, math, shutil, subprocess, sys, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DL, DATA = ROOT / 'downloads', ROOT / 'data'
DATA.mkdir(exist_ok=True)
EPSG = 32638
FRAME_BOX_LONLAT = (47.00, 10.35, 47.75, 11.00)               # footprint cut-out: lon min, lat min, lon max, lat max
DEM_TE = (727000.0, 1158000.0, 778000.0, 1204000.0)           # DEM window in UTM 38N (frame plus a 5 km margin)
PX = 30.0
OBS_HEIGHTS = (2, 20, 100)                                    # metres above the ground at the summit
TARGET_H = 3.0                                                # a roof, metres above the ground
CC = 0.85714                                                  # GDAL's default earth curvature + refraction coefficient
MAX_DIST = 60000
PEAK_NAME, PEAK_OSM_ID = 'Shimbiris', 1401897950             # the OSM node used as the vantage point
TOWN_LINK_M = 150.0                                           # buildings closer than this (centre to centre) are in the same cluster


def tool(name):
    p = shutil.which(name)
    assert p, f'{name} not found on PATH (GDAL command-line tools are needed to prepare the data)'
    return p


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    assert r.returncode == 0, f'{cmd[0]} failed: {r.stderr[:300]}'
    return r.stdout


def read_envi_u1(path, nrow, ncol):
    a = np.fromfile(path, dtype='u1')
    assert a.size == nrow * ncol, (path, a.size)
    return a.reshape(nrow, ncol)


# ---------------------------------------------------------------- 1. footprints
src_csv = DL / 'google_open_buildings' / '3d9_buildings.csv.gz'
with tempfile.TemporaryDirectory() as tmp:
    gj = Path(tmp) / 'area.geojson'
    run([tool('ogr2ogr'), '-f', 'GeoJSON', str(gj), f'/vsigzip/{src_csv}', '-oo', 'GEOM_POSSIBLE_NAMES=geometry', '-oo', 'KEEP_GEOM_COLUMNS=NO',
         '-s_srs', 'EPSG:4326', '-t_srs', f'EPSG:{EPSG}', '-spat', *map(str, FRAME_BOX_LONLAT), '-select', 'area_in_meters,confidence,full_plus_code',
         '-lco', 'COORDINATE_PRECISION=1', '-lco', 'WRITE_BBOX=NO'])
    with open(gj, 'rb') as fi, gzip.GzipFile(DATA / 'ceerigaabo_area_buildings.geojson.gz', 'wb', compresslevel=9, mtime=0) as fo:
        shutil.copyfileobj(fi, fo)
feats = json.load(gzip.open(DATA / 'ceerigaabo_area_buildings.geojson.gz', 'rt', encoding='utf-8'))['features']
n = len(feats)
cx, cy = np.empty(n), np.empty(n)
for i, f in enumerate(feats):
    g = f['geometry']
    r = np.asarray((g['coordinates'] if g['type'] == 'Polygon' else g['coordinates'][0])[0], float)
    cx[i], cy[i] = (r[:, 0].min() + r[:, 0].max()) / 2, (r[:, 1].min() + r[:, 1].max()) / 2
print(f'footprints in the cut-out: {n:,}')

# the town = the largest cluster of footprint centres linked within TOWN_LINK_M
par = np.arange(n)
def find(i):
    while par[i] != i:
        par[i] = par[par[i]]; i = par[i]
    return i
cells = {}
for i in range(n):
    cells.setdefault((int(cx[i] // TOWN_LINK_M), int(cy[i] // TOWN_LINK_M)), []).append(i)
for (gx, gy), idx in cells.items():
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for j in cells.get((gx + dx, gy + dy), ()):
                for i in idx:
                    if i < j and (cx[i] - cx[j]) ** 2 + (cy[i] - cy[j]) ** 2 < TOWN_LINK_M ** 2:
                        a, b = find(i), find(j)
                        if a != b:
                            par[a] = b
roots = np.array([find(i) for i in range(n)])
vals, counts = np.unique(roots, return_counts=True)
town = roots == vals[np.argmax(counts)]
TX, TY = float(np.median(cx[town])), float(np.median(cy[town]))
print(f'town = largest {TOWN_LINK_M:.0f} m cluster: {int(town.sum()):,} footprints, centre E {TX:.0f} N {TY:.0f}; next largest cluster {sorted(counts)[-2]:,}')

# ---------------------------------------------------------------- 2. OSM peaks
pk = json.loads((DL / 'osm_overpass' / 'peaks_within_45km.json').read_text())['elements']
ll = '\n'.join(f"{e['lon']} {e['lat']}" for e in pk) + '\n'
xy = run([tool('gdaltransform'), '-s_srs', 'EPSG:4326', '-t_srs', f'EPSG:{EPSG}'], input=ll).split('\n')
rows = []
for e, line in zip(pk, xy):
    x, y = map(float, line.split()[:2])
    t = e.get('tags', {})
    rows.append(dict(osm_node=e['id'], name=t.get('name', ''), ele_osm_m=t.get('ele', ''), lat=e['lat'], lon=e['lon'], e_m=round(x, 1), n_m=round(y, 1),
                     km_from_town_centre=round(math.hypot(x - TX, y - TY) / 1000, 1)))
rows.sort(key=lambda r: -(float(r['ele_osm_m']) if r['ele_osm_m'] else 0))
with open(DATA / 'osm_peaks.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
vantage = next(r for r in rows if r['osm_node'] == PEAK_OSM_ID)
assert vantage['name'] == PEAK_NAME
OX, OY = vantage['e_m'], vantage['n_m']
print(f"vantage: OSM node {PEAK_OSM_ID} {PEAK_NAME}, tagged {vantage['ele_osm_m']} m, E {OX} N {OY}, {vantage['km_from_town_centre']} km from the town centre")

# ---------------------------------------------------------------- 3. DEM
dem_tif = DATA / 'dem_utm38n_30m.tif'
run([tool('gdalwarp'), '-q', '-overwrite', '-t_srs', f'EPSG:{EPSG}', '-tr', str(PX), str(PX), '-r', 'bilinear', '-te', *map(str, DEM_TE),
     '-dstnodata', '-9999', '-co', 'COMPRESS=DEFLATE', '-co', 'TILED=YES',
     str(DL / 'copernicus_dem' / 'Copernicus_DSM_COG_10_N10_00_E047_00_DEM.tif'), str(dem_tif)])
ncol, nrow = int((DEM_TE[2] - DEM_TE[0]) / PX), int((DEM_TE[3] - DEM_TE[1]) / PX)
with tempfile.TemporaryDirectory() as tmp:
    raw = Path(tmp) / 'dem.raw'
    run([tool('gdal_translate'), '-q', '-of', 'ENVI', '-ot', 'Float32', str(dem_tif), str(raw)])
    dem = np.fromfile(raw, dtype='<f4').reshape(nrow, ncol)
assert dem.min() > -9000, 'DEM has no-data cells'
X0, Y0 = DEM_TE[0], DEM_TE[3]
def dem_at(x, y):
    return float(dem[int((Y0 - y) / PX), int((x - X0) / PX)])
print(f'DEM {ncol} x {nrow} cells, {dem.min():.0f} to {dem.max():.0f} m; at the vantage point {dem_at(OX, OY):.1f} m; at the town centre {dem_at(TX, TY):.1f} m')
r = int(500 / PX); i0, j0 = int((Y0 - OY) / PX), int((OX - X0) / PX)
win = dem[i0 - r:i0 + r + 1, j0 - r:j0 + r + 1]
mi, mj = np.unravel_index(np.argmax(win), win.shape)
HX, HY = X0 + (j0 - r + mj + 0.5) * PX, Y0 - (i0 - r + mi + 0.5) * PX          # centre of the highest DEM cell within 500 m of the OSM point
print(f'highest DEM cell within 500 m of the vantage point: {win.max():.1f} m, {math.hypot(HX - OX, HY - OY):.0f} m away')

# ---------------------------------------------------------------- 4. viewsheds
def viewshed(ox, oy, oz, tz, out):
    run([tool('gdal_viewshed'), '-q', '-ox', str(ox), '-oy', str(oy), '-oz', str(oz), '-tz', str(tz), '-md', str(MAX_DIST), '-vv', '255', '-iv', '0',
         '-ov', '2', '-cc', str(CC), '-of', 'ENVI', str(dem_tif), str(out)])
    v = read_envi_u1(out, nrow, ncol)
    assert not (v == 2).any(), 'cells beyond the maximum distance; raise MAX_DIST'
    return v

def town_share(v):
    i, j = ((Y0 - cy[town]) / PX).astype(int), ((cx[town] - X0) / PX).astype(int)
    return 100 * float((v[i, j] == 255).mean())

main = {}
with tempfile.TemporaryDirectory() as tmp:
    for h in OBS_HEIGHTS:
        raw = Path(tmp) / f'v{h}.raw'
        main[h] = viewshed(OX, OY, h, TARGET_H, raw)
        tif = DATA / f'viewshed_shimbiris_{h}m.tif'
        run([tool('gdal_viewshed'), '-q', '-ox', str(OX), '-oy', str(OY), '-oz', str(h), '-tz', str(TARGET_H), '-md', str(MAX_DIST), '-vv', '255', '-iv', '0',
             '-ov', '2', '-cc', str(CC), '-of', 'GTiff', '-co', 'COMPRESS=DEFLATE', str(dem_tif), str(tif)])
        assert np.array_equal(read_envi_u1(raw, nrow, ncol), main[h]), 'GeoTIFF and ENVI viewsheds differ'
    assert (main[2] <= main[20]).all() and (main[20] <= main[100]).all(), 'viewsheds are not nested'
    np.savez_compressed(DATA / 'dem_utm38n_30m.npz', dem=dem, x0=X0, y0=Y0, px=PX)
    np.savez_compressed(DATA / 'town.npz', town=town, tx=TX, ty=TY, link_m=TOWN_LINK_M)       # mask in the order of the footprints file
    np.savez_compressed(DATA / 'viewshed.npz', v2=main[2], v20=main[20], v100=main[100], x0=X0, y0=Y0, px=PX, ox=OX, oy=OY, tz=TARGET_H, cc=CC)
    # sensitivity: target (roof) height and exact observer position
    sens = [('main run', OX, OY, TARGET_H)]
    sens += [(f'target height {t:g} m', OX, OY, t) for t in (0.0, 6.0)]
    sens += [('observer at the highest DEM cell within 500 m', HX, HY, TARGET_H)]
    sens += [(f'observer {d} m east', OX + d, OY, TARGET_H) for d in (-100, 100)] + [(f'observer {d} m north', OX, OY + d, TARGET_H) for d in (-100, 100)]
    with open(DATA / 'viewshed_sensitivity.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh); w.writerow(['variant', 'observer_e_m', 'observer_n_m', 'target_height_m'] + [f'town_buildings_visible_pct_observer_{h}m' for h in OBS_HEIGHTS])
        for name, x, y, t in sens:
            shares = [town_share(viewshed(x, y, h, t, Path(tmp) / 's.raw')) for h in OBS_HEIGHTS]
            w.writerow([name, round(x, 1), round(y, 1), t] + [f'{s:.1f}' for s in shares]); print(f'  {name:48} ' + '  '.join(f'{s:5.1f}%' for s in shares))
print('done; wrote', *(p.name for p in sorted(DATA.iterdir())), sep='\n  ')
