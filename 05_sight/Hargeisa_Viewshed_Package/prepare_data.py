"""Day 5 (Sight) | Hargeisa: prepare the derived data for the Naasa Hablood viewshed.

Run from anywhere:   python -I prepare_data.py        (-I: the downloaded files are untrusted data, so Python ignores the current directory)

Inputs:
  data/hargeisa_buildings.geojson.gz    the 190,035 footprints used on Days 3 and 4 (a copy of the file in 03_polygons/Hargeisa_Buildings_Package/data;
                                        Google Open Buildings from a supplied shapefile, EPSG:32638); its checksum is asserted below
  downloads/copernicus_dem_N09_E043/...tif, downloads/copernicus_dem_N09_E044/...tif    Copernicus GLO-30 tiles (35.9 and 36.2 MB), read only
  downloads/osm_overpass/peaks_near_hargeisa.json    OSM peaks and Naasa Hablood nodes within 45 km of Hargeisa (Overpass, 5 Nov 2026), read only
Uses the GDAL command-line tools (gdalwarp, gdal_translate, gdaltransform, gdal_viewshed) found on PATH; GDAL 3.13.1 was used.

Writes to data/:
  osm_peaks.csv                          the OSM nodes with UTM coordinates
  dem_utm38n_30m.tif / .npz              the two DEM tiles mosaicked and warped to UTM 38N at 30 m (bilinear), as GeoTIFF and as a numpy array
  city.npz                               which footprints form the city (the largest cluster linked within 150 m) and its centre
  viewshed_naasa_hablood_{2,20,100}m.tif / viewshed.npz   viewsheds (255 visible, 0 hidden) from the OSM node Buur Naaso Hablood Koonfur-Bari, observer
                                         2, 20 and 100 m above the ground, target height 3 m, curvature + refraction coefficient 0.85714
  viewshed_sensitivity.csv               how the share of city buildings in view changes with target height and observer position
No network access.
"""
import csv, gzip, hashlib, json, math, shutil, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
import matplotlib.tri as mtri

ROOT = Path(__file__).resolve().parent
DL, DATA = ROOT / 'downloads', ROOT / 'data'
EPSG = 32638
FOOTPRINTS = DATA / 'hargeisa_buildings.geojson.gz'
FOOTPRINTS_SHA256 = '46df0e487e8481c5d9d5dd95827b2d3467684245d186eb58f38856e1fb2a2359'      # as recorded by the Day 3 package
N_EXPECTED = 190035
# the map frame (see make_map.py): 36 x 30 km, centred here; the DEM window is the frame plus a 5 km margin
CX, CY, FRAME_W, FRAME_H = 398000.0, 1056000.0, 36000.0, 30000.0
DEM_TE = (CX - FRAME_W / 2 - 5000, CY - FRAME_H / 2 - 5000, CX + FRAME_W / 2 + 5000, CY + FRAME_H / 2 + 5000)
PX = 30.0
OBS_HEIGHTS = (2, 20, 100)
TARGET_H = 3.0
CC = 0.85714
MAX_DIST = 60000
PEAK_NAME, PEAK_OSM_ID = 'Buur Naaso Hablood Koonfur-Bari', 1401898289
CITY_LINK_M = 150.0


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


# ---------------------------------------------------------------- 1. footprints and the city
assert hashlib.sha256(FOOTPRINTS.read_bytes()).hexdigest() == FOOTPRINTS_SHA256, 'footprints differ from the Day 3 file'
feats = json.load(gzip.open(FOOTPRINTS, 'rt', encoding='utf-8'))['features']
n = len(feats)
assert n == N_EXPECTED, n
cx, cy = np.empty(n), np.empty(n)
for i, f in enumerate(feats):
    g = f['geometry']
    r = np.asarray((g['coordinates'] if g['type'] == 'Polygon' else g['coordinates'][0])[0], float)
    cx[i], cy[i] = (r[:, 0].min() + r[:, 0].max()) / 2, (r[:, 1].min() + r[:, 1].max()) / 2
print(f'footprints: {n:,}')

# the city = the largest cluster of footprint centres linked within CITY_LINK_M. Exact single linkage: the minimum spanning tree of a point set lies in its
# Delaunay triangulation, so the clusters made from Delaunay edges shorter than the threshold are exactly the clusters made from all pairs closer than it
# (the Day 4 clusters package validated this against brute force). Footprints with identical centres are joined by zero-length links.
uniq, first, inv = np.unique(np.stack([cx, cy], axis=1), axis=0, return_index=True, return_inverse=True)
inv = inv.ravel()
E = mtri.Triangulation(uniq[:, 0], uniq[:, 1]).edges
assert np.unique(E.ravel()).size == len(uniq), 'a distinct point was left out of the triangulation'
I, J = first[E[:, 0]], first[E[:, 1]]
L = np.hypot(cx[I] - cx[J], cy[I] - cy[J])
dup = np.flatnonzero(first[inv] != np.arange(n))
I, J, L = np.concatenate([I, first[inv[dup]]]), np.concatenate([J, dup]), np.concatenate([L, np.zeros(len(dup))])
keep = L < CITY_LINK_M
par = np.arange(n)
def find(i):
    while par[i] != i:
        par[i] = par[par[i]]; i = par[i]
    return i
for a, b in zip(I[keep].tolist(), J[keep].tolist()):
    ra, rb = find(a), find(b)
    if ra != rb:
        par[ra] = rb
roots = np.array([find(i) for i in range(n)])
vals, counts = np.unique(roots, return_counts=True)
city = roots == vals[np.argmax(counts)]
TX, TY = float(np.median(cx[city])), float(np.median(cy[city]))
second = sorted(counts)[-2]
print(f'city = largest {CITY_LINK_M:.0f} m cluster: {int(city.sum()):,} footprints, centre E {TX:.0f} N {TY:.0f}; next largest cluster {second:,}; footprints outside it {n - int(city.sum()):,}')

# ---------------------------------------------------------------- 2. OSM nodes
pk = json.loads((DL / 'osm_overpass' / 'peaks_near_hargeisa.json').read_text())['elements']
ll = '\n'.join(f"{e['lon']} {e['lat']}" for e in pk) + '\n'
xy = run([tool('gdaltransform'), '-s_srs', 'EPSG:4326', '-t_srs', f'EPSG:{EPSG}'], input=ll).split('\n')
rows = []
for e, line in zip(pk, xy):
    x, y = map(float, line.split()[:2])
    t = e.get('tags', {})
    rows.append(dict(osm_node=e['id'], name=t.get('name', ''), natural=t.get('natural', ''), ele_osm_m=t.get('ele', ''), lat=e['lat'], lon=e['lon'], e_m=round(x, 1),
                     n_m=round(y, 1), km_from_city_centre=round(math.hypot(x - TX, y - TY) / 1000, 1)))
rows.sort(key=lambda r: r['km_from_city_centre'])
with open(DATA / 'osm_peaks.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
vantage = next(r for r in rows if r['osm_node'] == PEAK_OSM_ID)
assert vantage['name'] == PEAK_NAME
OX, OY = vantage['e_m'], vantage['n_m']
print(f"vantage: OSM node {PEAK_OSM_ID} {PEAK_NAME}, tagged {vantage['ele_osm_m']} m, E {OX} N {OY}, {vantage['km_from_city_centre']} km from the city centre")

# ---------------------------------------------------------------- 3. DEM (two tiles mosaicked)
tiles = sorted(str(p) for p in DL.glob('copernicus_dem_*/*.tif'))
assert len(tiles) == 2, tiles
dem_tif = DATA / 'dem_utm38n_30m.tif'
run([tool('gdalwarp'), '-q', '-overwrite', '-t_srs', f'EPSG:{EPSG}', '-tr', str(PX), str(PX), '-r', 'bilinear', '-te', *map(str, DEM_TE), '-dstnodata', '-9999',
     '-co', 'COMPRESS=DEFLATE', '-co', 'TILED=YES', *tiles, str(dem_tif)])
ncol, nrow = int((DEM_TE[2] - DEM_TE[0]) / PX), int((DEM_TE[3] - DEM_TE[1]) / PX)
with tempfile.TemporaryDirectory() as tmp:
    raw = Path(tmp) / 'dem.raw'
    run([tool('gdal_translate'), '-q', '-of', 'ENVI', '-ot', 'Float32', str(dem_tif), str(raw)])
    dem = np.fromfile(raw, dtype='<f4').reshape(nrow, ncol)
assert dem.min() > -9000, 'DEM has no-data cells (the two tiles do not cover the window)'
X0, Y0 = DEM_TE[0], DEM_TE[3]
def dem_at(x, y):
    return float(dem[int((Y0 - y) / PX), int((x - X0) / PX)])
print(f'DEM {ncol} x {nrow} cells, {dem.min():.0f} to {dem.max():.0f} m; at the vantage point {dem_at(OX, OY):.1f} m; at the city centre {dem_at(TX, TY):.1f} m')
r = int(500 / PX); i0, j0 = int((Y0 - OY) / PX), int((OX - X0) / PX)
win = dem[i0 - r:i0 + r + 1, j0 - r:j0 + r + 1]
mi, mj = np.unravel_index(np.argmax(win), win.shape)
HX, HY = X0 + (j0 - r + mj + 0.5) * PX, Y0 - (i0 - r + mi + 0.5) * PX
print(f'highest DEM cell within 500 m of the vantage point: {win.max():.1f} m, {math.hypot(HX - OX, HY - OY):.0f} m away')

# ---------------------------------------------------------------- 4. viewsheds
def viewshed(ox, oy, oz, tz, out):
    run([tool('gdal_viewshed'), '-q', '-ox', str(ox), '-oy', str(oy), '-oz', str(oz), '-tz', str(tz), '-md', str(MAX_DIST), '-vv', '255', '-iv', '0',
         '-ov', '2', '-cc', str(CC), '-of', 'ENVI', str(dem_tif), str(out)])
    v = read_envi_u1(out, nrow, ncol)
    assert not (v == 2).any(), 'cells beyond the maximum distance; raise MAX_DIST'
    return v

def city_share(v):
    i, j = ((Y0 - cy[city]) / PX).astype(int), ((cx[city] - X0) / PX).astype(int)
    return 100 * float((v[i, j] == 255).mean())

main = {}
with tempfile.TemporaryDirectory() as tmp:
    for h in OBS_HEIGHTS:
        raw = Path(tmp) / f'v{h}.raw'
        main[h] = viewshed(OX, OY, h, TARGET_H, raw)
        tif = DATA / f'viewshed_naasa_hablood_{h}m.tif'
        run([tool('gdal_viewshed'), '-q', '-ox', str(OX), '-oy', str(OY), '-oz', str(h), '-tz', str(TARGET_H), '-md', str(MAX_DIST), '-vv', '255', '-iv', '0',
             '-ov', '2', '-cc', str(CC), '-of', 'GTiff', '-co', 'COMPRESS=DEFLATE', str(dem_tif), str(tif)])
        assert np.array_equal(read_envi_u1(raw, nrow, ncol), main[h]), 'GeoTIFF and ENVI viewsheds differ'
    assert (main[2] <= main[20]).all() and (main[20] <= main[100]).all(), 'viewsheds are not nested'
    np.savez_compressed(DATA / 'dem_utm38n_30m.npz', dem=dem, x0=X0, y0=Y0, px=PX)
    np.savez_compressed(DATA / 'city.npz', city=city, tx=TX, ty=TY, link_m=CITY_LINK_M)
    np.savez_compressed(DATA / 'viewshed.npz', v2=main[2], v20=main[20], v100=main[100], x0=X0, y0=Y0, px=PX, ox=OX, oy=OY, tz=TARGET_H, cc=CC)
    sens = [('main run', OX, OY, TARGET_H)]
    sens += [(f'target height {t:g} m', OX, OY, t) for t in (0.0, 6.0)]
    sens += [('observer at the highest DEM cell within 500 m', HX, HY, TARGET_H)]
    sens += [(f'observer {d} m east', OX + d, OY, TARGET_H) for d in (-100, 100)] + [(f'observer {d} m north', OX, OY + d, TARGET_H) for d in (-100, 100)]
    with open(DATA / 'viewshed_sensitivity.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh); w.writerow(['variant', 'observer_e_m', 'observer_n_m', 'target_height_m'] + [f'city_buildings_visible_pct_observer_{h}m' for h in OBS_HEIGHTS])
        for name, x, y, t in sens:
            shares = [city_share(viewshed(x, y, h, t, Path(tmp) / 's.raw')) for h in OBS_HEIGHTS]
            w.writerow([name, round(x, 1), round(y, 1), t] + [f'{s:.1f}' for s in shares]); print(f'  {name:48} ' + '  '.join(f'{s:5.1f}%' for s in shares))
print('done; wrote', *(p.name for p in sorted(DATA.iterdir())), sep='\n  ')
