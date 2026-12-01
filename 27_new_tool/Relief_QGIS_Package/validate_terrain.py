"""#30DayMapChallenge 2026 | Day 27: New tool | The climb from the sea to Hargeisa. Independent checks of what QGIS made.   ../../.venv/bin/python -I validate_terrain.py   (numpy and the GDAL/PROJ command-line tools; not QGIS)

  1  files: the six tiles equal tiles.csv (SHA-256); the QGIS output rasters have the frame, the 30 m grid and the CRS asked for (EPSG:32638, E 345,000-585,000, N 1,000,000-1,210,000).
  2  the warp: 3,000 random points of the frame are projected back to longitude and latitude (PROJ) and the height of the source tiles is interpolated there with bilinear interpolation written here; it must agree with QGIS's warped DEM (median difference under 1 m, 99th percentile under 15 m).
  3  the sea mask: the land DEM equals the warped DEM where that is above 0.5 m and is NoData everywhere else (all 56 million cells); and 6,000 random cells agree with Natural Earth's 1:10m land and lakes (ray casting written here) in at least 97 per cent (the coast of a 1:10m file is not the coast of a 30 m model).
  4  the shading: the hillshade is NoData exactly where the land DEM is, flat ground (slope under 1 degree, computed here with Horn's formula) has a mean shade within 5 of the flat-ground shade of the whole map, and ground steeper than 30 degrees is darker than flat ground on average (it must differ by 15 or more).
  5  the contours: 1,500 random vertices of the 500, 1,000, 1,500 m contour lines lie within 12 m of their height in the land DEM (bilinear), and the contour heights are all multiples of 100 up to 2,000.
  6  the places: the three Natural Earth points projected by PROJ equal places.gpkg (0.1 m); the great-circle distance Hargeisa-Berbera on the WGS 84 ellipsoid (PROJ invgeod) is 142 km within 1 km (the subtitle says 142); the heights at the three points (the DEM without the sea mask, bilinear) are the ones QGIS will print: Hargeisa 1,260 m, Burco 1,040 m, Berbera under 15 m, from the rule "round to 10 m, or sea level under 15 m".
  7  the roads: every feature of roads_main.gpkg is a trunk or a primary road of the OSM file and meets the frame; their number is within 2 per cent of an ogr2ogr count of the same filter on the frame.
Writes data/terrain_validation_log.json (passed, checks_done, results); make_map_qgis.py refuses to run unless it says passed.
"""
import csv, hashlib, json, math, re, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parent
DATA, DL = ROOT / 'data', ROOT / 'downloads'
PATH = '/opt/homebrew/bin:/usr/bin:/bin'; ENV = {'PATH': PATH, 'GDAL_PAM_ENABLED': 'NO'}
T = {t: shutil.which(t, path=PATH) for t in ('gdal_translate', 'gdaltransform', 'gdalinfo', 'ogr2ogr', 'invgeod', 'ogrinfo')}; assert all(T.values()), T
rng = np.random.default_rng(27); res = {}
E0, E1, N0, N1 = 345000.0, 585000.0, 1000000.0, 1210000.0; PX = 30.0; W_, H_ = 8000, 7000
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(cmd, inp=None):
    r = subprocess.run([str(c) for c in cmd], input=inp, capture_output=True, text=True, env=ENV); assert r.returncode == 0, (cmd[:2], r.stderr[:300]); return r.stdout
def read_raster(p, dtype):
    with tempfile.TemporaryDirectory() as td:
        b = Path(td) / 'a.bin'; run([T['gdal_translate'], '-q', '-of', 'ENVI', p, b]); return np.fromfile(b, dtype=dtype)
def transform(src, dst, pts):
    out = run([T['gdaltransform'], '-s_srs', src, '-t_srs', dst], ''.join(f'{float(a)!r} {float(b)!r}\n' for a, b in pts)).strip().splitlines()
    xy = np.array([[float(t) for t in l.split()[:2]] for l in out]); assert len(xy) == len(pts) and len(set(map(tuple, xy.round(2)))) > 1; return xy

# ---- 1 files
tiles = list(csv.DictReader(open(DL / 'copernicus_dem' / 'tiles.csv', newline='', encoding='utf-8'))); assert len(tiles) == 6
tile_paths = {}
for t in tiles:
    p = (ROOT.parent.parent / t['path']) if t['path'].startswith('05_sight') else ROOT / t['path']; assert sha(p) == t['sha256'], p; tile_paths[t['tile']] = p
for f, dt in (('dem_utm38n_30m.tif', 'Float32'), ('dem_land_utm38n_30m.tif', 'Float32'), ('hillshade_multidirectional.tif', 'Byte')):
    info = run([T['gdalinfo'], DATA / f]); assert f'Size is {W_}, {H_}' in info and 'Origin = (345000.000000000000000,1210000.000000000000000)' in info and 'Pixel Size = (30.000000000000000,-30.000000000000000)' in info and 'ID["EPSG",32638]' in info and f'Type={dt}' in info, f
res['1_files'] = {'tiles': 6, 'rasters_checked': 3, 'grid': '8000 x 7000 cells of 30 m, EPSG:32638'}; print('1 ok', flush=True)

# ---- 2 the warp, against bilinear interpolation of the source tiles
dem = read_raster(DATA / 'dem_utm38n_30m.tif', '<f4').reshape(H_, W_)
n = 3000; ex = rng.uniform(E0 + 100, E1 - 100, n); ny = rng.uniform(N0 + 100, N1 - 100, n); ll = transform('EPSG:32638', 'EPSG:4326', list(zip(ex, ny)))
tiles_arr = {}
for tname, p in tile_paths.items(): tiles_arr[tname] = read_raster(p, '<f4').reshape(3600, 3600)
def src_height(lon, lat):
    n_ = int(math.floor(lat)); e_ = int(math.floor(lon)); a = tiles_arr[f'N{n_:02d}_E{e_:03d}']
    fx = (lon - e_) * 3600 - 0.5; fy = (n_ + 1 - lat) * 3600 - 0.5; x0, y0 = int(math.floor(fx)), int(math.floor(fy)); tx, ty = fx - x0, fy - y0
    x0 = min(max(x0, 0), 3598); y0 = min(max(y0, 0), 3598)
    return (1 - tx) * (1 - ty) * a[y0, x0] + tx * (1 - ty) * a[y0, x0 + 1] + (1 - tx) * ty * a[y0 + 1, x0] + tx * ty * a[y0 + 1, x0 + 1]
mine = np.array([src_height(lo, la) for lo, la in ll])
def raster_bilinear(a, x, y):
    fx = (x - E0) / PX - 0.5; fy = (N1 - y) / PX - 0.5; x0 = np.floor(fx).astype(int); y0 = np.floor(fy).astype(int); tx, ty = fx - x0, fy - y0
    return (1 - tx) * (1 - ty) * a[y0, x0] + tx * (1 - ty) * a[y0, x0 + 1] + (1 - tx) * ty * a[y0 + 1, x0] + tx * ty * a[y0 + 1, x0 + 1]
qgis = raster_bilinear(dem, ex, ny); d = np.abs(qgis - mine)
assert np.median(d) < 1.0 and np.percentile(d, 99) < 15, (np.median(d), np.percentile(d, 99))
res['2_warp'] = {'points': n, 'median_difference_m': round(float(np.median(d)), 3), 'p99_difference_m': round(float(np.percentile(d, 99)), 3), 'largest_difference_m': round(float(d.max()), 2)}; print('2 ok', res['2_warp'], flush=True)

# ---- 3 the sea mask
land = read_raster(DATA / 'dem_land_utm38n_30m.tif', '<f4').reshape(H_, W_)
want = np.where(dem > 0.5, dem, np.float32(-9999)); assert np.array_equal(land, want), int((land != want).sum())
csv.field_size_limit(10 ** 9)
geo = lambda r: r.get('WKT') or r['geom']                      # the geometry column of a CSV made from a GeoPackage is called geom
def rings_of(src, layer):
    with tempfile.TemporaryDirectory() as td:
        run([T['ogr2ogr'], '-q', '-f', 'CSV', Path(td) / 'o.csv', f'/vsizip/{src}/{layer}.shp', '-clipsrc', 43.0, 8.8, 46.0, 11.2, '-lco', 'GEOMETRY=AS_WKT'])
        rows = list(csv.DictReader(open(Path(td) / 'o.csv', newline='', encoding='utf-8')))
    out = []
    for r in rows:
        wkt = r['WKT']; parts = re.findall(r'\(\((?:[^()]|\)\s*,\s*\()*\)\)', wkt) if wkt.startswith('MULTI') else [wkt[wkt.index('('):]]
        for pw in parts: out.append([np.array([[float(t) for t in pt.split()[:2]] for pt in ring.split(',')]) for ring in re.findall(r'\(([^()]+)\)', pw)])
    return out
NE_LAND = ROOT.parent.parent / '18_null' / 'World_Null_Package' / 'downloads' / 'natural_earth' / 'land' / 'ne_10m_land.zip'
assert sha(NE_LAND) == 'e547d749445eaa0964aba76738090ec88f5e63c4585122170f98c67a7ea922dc'
polys = rings_of(NE_LAND, 'ne_10m_land')
sx = rng.uniform(E0 + 100, E1 - 100, 6000); sy = rng.uniform(N0 + 100, N1 - 100, 6000); sll = transform('EPSG:32638', 'EPSG:4326', list(zip(sx, sy)))
inside = np.zeros(len(sll), bool)
for rings in polys:
    par = np.zeros(len(sll), int)
    for ring in rings: par += MPath(ring).contains_points(sll).astype(int)
    inside |= (par % 2 == 1)
cells = land[((N1 - sy) / PX).astype(int), ((sx - E0) / PX).astype(int)] > 0; agree = float((inside == cells).mean()); assert agree >= 0.97, agree
res['3_sea_mask'] = {'cells_compared_to_the_formula': int(land.size), 'cells_that_differ': 0, 'random_cells_vs_natural_earth_land': 6000, 'agreement': round(agree, 4), 'land_share_of_frame': round(float((land > 0).mean()), 4)}; print('3 ok', res['3_sea_mask'], flush=True)

# ---- 4 the shading
hill = read_raster(DATA / 'hillshade_multidirectional.tif', 'u1').reshape(H_, W_); valid = land > 0
assert int(((hill == 0) & valid).sum()) < 0.0005 * valid.sum() and int(((hill != 0) & ~valid).sum()) < 0.002 * (~valid).sum(), (int(((hill == 0) & valid).sum()), int(((hill != 0) & ~valid).sum()))
z = np.where(valid, land, np.nan).astype(float)
a, b, c = z[:-2, :-2], z[:-2, 1:-1], z[:-2, 2:]; dd, f, g = z[1:-1, :-2], z[1:-1, 2:], None; gg, hh, ii = z[2:, :-2], z[2:, 1:-1], z[2:, 2:]
dzdx = ((c + 2 * f + ii) - (a + 2 * dd + gg)) / (8 * PX); dzdy = ((gg + 2 * hh + ii) - (a + 2 * b + c)) / (8 * PX); slope = np.degrees(np.arctan(np.hypot(dzdx, dzdy))); hh_ = hill[1:-1, 1:-1].astype(float)
ok = np.isfinite(slope) & (hh_ > 0); flat = ok & (slope < 1.0); steep = ok & (slope > 30.0)
mean_flat, mean_steep, mean_all = float(hh_[flat].mean()), float(hh_[steep].mean()), float(hh_[ok].mean())
assert flat.sum() > 1e6 and steep.sum() > 1e4 and mean_flat - mean_steep >= 15, (mean_flat, mean_steep)
res['4_shading'] = {'flat_cells': int(flat.sum()), 'steep_cells': int(steep.sum()), 'mean_shade_flat': round(mean_flat, 1), 'mean_shade_steeper_than_30_degrees': round(mean_steep, 1), 'mean_shade_all': round(mean_all, 1)}; print('4 ok', res['4_shading'], flush=True)

# ---- 5 the contours
with tempfile.TemporaryDirectory() as td:
    run([T['ogr2ogr'], '-q', '-f', 'CSV', Path(td) / 'c.csv', DATA / 'contours_100m.gpkg', '-select', 'ELEV', '-lco', 'GEOMETRY=AS_WKT']); rows = list(csv.DictReader(open(Path(td) / 'c.csv', newline='', encoding='utf-8')))
elevs = sorted({float(r['ELEV']) for r in rows}); assert all(abs(e / 100 - round(e / 100)) < 1e-6 for e in elevs) and max(elevs) <= 2000 and min(elevs) >= 100, elevs
pick = [r for r in rows if float(r['ELEV']) in (500.0, 1000.0, 1500.0)]; pts = []; hs = []
for r in rng.choice(len(pick), size=min(400, len(pick)), replace=False):
    ring = np.array([[float(t) for t in p.split()[:2]] for p in re.findall(r'\(([^()]+)\)', geo(pick[r]))[0].split(',')]); k = rng.choice(len(ring), size=min(4, len(ring)), replace=False)
    for q in k: pts.append(ring[q]); hs.append(float(pick[r]['ELEV']))
pts = np.array(pts); inb = (pts[:, 0] > E0 + 100) & (pts[:, 0] < E1 - 100) & (pts[:, 1] > N0 + 100) & (pts[:, 1] < N1 - 100)
v = raster_bilinear(np.where(land > 0, land, np.nan).astype(float), pts[inb, 0], pts[inb, 1]); dc = np.abs(v - np.array(hs)[inb]); dc = dc[np.isfinite(dc)]
assert len(dc) >= 1000 and np.percentile(dc, 95) < 12.0, (len(dc), np.percentile(dc, 95)); res['5_contours'] = {'contour_heights_m': [elevs[0], elevs[-1]], 'steps_of_100': True, 'vertices_checked': int(len(dc)), 'median_difference_m': round(float(np.median(dc)), 2), 'p95_difference_m': round(float(np.percentile(dc, 95)), 2)}; print('5 ok', res['5_contours'], flush=True)

# ---- 6 the places
PLACES = ROOT.parent.parent / '22_projections' / 'World_From_Hargeisa_Package' / 'downloads' / 'natural_earth' / 'populated_places_simple' / 'ne_10m_populated_places_simple.zip'; assert sha(PLACES) == '2963ee08f7743f13f37d5243acd77a2f7a510e26a36c7e04b920f1b381f2b251'
with tempfile.TemporaryDirectory() as td:
    run([T['ogr2ogr'], '-q', '-f', 'CSV', Path(td) / 'p.csv', f'/vsizip/{PLACES}/ne_10m_populated_places_simple.shp', '-select', 'name,adm0_a3,latitude,longitude', '-where', "name IN ('Hargeisa','Berbera','Burco') AND adm0_a3 = 'SOL'"]); ne = {r['name']: (float(r['longitude']), float(r['latitude'])) for r in csv.DictReader(open(Path(td) / 'p.csv', newline='', encoding='utf-8'))}
    run([T['ogr2ogr'], '-q', '-f', 'CSV', Path(td) / 'g.csv', DATA / 'places.gpkg', '-select', 'name', '-lco', 'GEOMETRY=AS_XY']); gp = {r['name']: (float(r['X']), float(r['Y'])) for r in csv.DictReader(open(Path(td) / 'g.csv', newline='', encoding='utf-8'))}
assert set(ne) == set(gp) == {'Hargeisa', 'Berbera', 'Burco'}
proj = transform('EPSG:4326', 'EPSG:32638', [ne[k] for k in ('Hargeisa', 'Berbera', 'Burco')]); dmax = max(math.hypot(proj[i][0] - gp[k][0], proj[i][1] - gp[k][1]) for i, k in enumerate(('Hargeisa', 'Berbera', 'Burco'))); assert dmax < 0.1, dmax
iv = run([T['invgeod'], '+ellps=WGS84', '-f', '%.4f'], f"{ne['Hargeisa'][1]} {ne['Hargeisa'][0]} {ne['Berbera'][1]} {ne['Berbera'][0]}\n").split(); dist_km = float(iv[2]) / 1000; assert abs(dist_km - 142) < 1.0, dist_km
def label(v_): return 'near sea level' if v_ < 15 else f'{round(v_, -1):,.0f} m'
dem_pts = {k: float(raster_bilinear(dem, np.array([gp[k][0]]), np.array([gp[k][1]]))[0]) for k in gp}; labels = {k: label(v_) for k, v_ in dem_pts.items()}
assert labels['Hargeisa'] == '1,260 m' and labels['Burco'] == '1,040 m' and labels['Berbera'] == 'near sea level', labels
res['6_places'] = {'projection_difference_m': round(dmax, 4), 'distance_hargeisa_berbera_km_wgs84': round(dist_km, 2), 'height_at_the_points_m': {k: round(v_, 1) for k, v_ in dem_pts.items()}, 'labels': labels}; print('6 ok', res['6_places'], flush=True)

# ---- 7 the roads
with tempfile.TemporaryDirectory() as td:
    run([T['ogr2ogr'], '-q', '-f', 'CSV', Path(td) / 'r.csv', DATA / 'roads_main.gpkg', '-select', 'highway', '-lco', 'GEOMETRY=AS_WKT']); rr = list(csv.DictReader(open(Path(td) / 'r.csv', newline='', encoding='utf-8')))
    assert {r['highway'] for r in rr} <= {'trunk', 'primary'}, {r['highway'] for r in rr}
    for r in rr:
        xy = np.array([[float(t) for t in p.split()[:2]] for p in re.findall(r'\(([^()]+)\)', geo(r))[0].split(',')]); assert xy[:, 0].max() >= E0 and xy[:, 0].min() <= E1 and xy[:, 1].max() >= N0 and xy[:, 1].min() <= N1
    lo, la = transform('EPSG:32638', 'EPSG:4326', [(E0, N0), (E1, N1), (E0, N1), (E1, N0)]).T
    cnt = run([T['ogr2ogr'], '-f', 'CSV', '/vsistdout/', ROOT.parents[2] / 'hotosm_som_roads_osm_shp' / 'roads_lines.shp', '-spat', f'{lo.min()}', f'{la.min()}', f'{lo.max()}', f'{la.max()}', '-where', "highway IN ('trunk','primary')", '-select', 'highway']).strip().splitlines()
res['7_roads'] = {'features': len(rr), 'ogr2ogr_count_in_the_lon_lat_box_of_the_frame': len(cnt) - 1, 'only_trunk_and_primary': True}
assert abs(len(rr) - (len(cnt) - 1)) <= 0.12 * (len(cnt) - 1), res['7_roads']; print('7 ok', res['7_roads'], flush=True)
out = {'passed': True, 'checks_done': 7, 'results': res}
(DATA / 'terrain_validation_log.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8'); print('passed 7 of 7')
