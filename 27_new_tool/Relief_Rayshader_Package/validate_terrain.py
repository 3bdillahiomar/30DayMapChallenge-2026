"""#30DayMapChallenge 2026 | Day 27: New tool | The climb from the sea to Hargeisa, made in R with rayshader. Step 2: checks of the terrain that R made, WITHOUT R.   ../../.venv/bin/python -I validate_terrain.py   (numpy and the GDAL/PROJ tools of Homebrew; no network)

Five checks; make_map.R refuses to run unless all five passed (data/validation_log.json).
 1. Files and geometry of the strip: the six tiles have the SHA-256 of their list; strip_heights.bin has 1,953 x 1,100 values; the two direction vectors of strip.json are unit vectors at right angles, the second to the right of the first;
    the corners follow from them.
 2. Positions and the distance: Berbera and Hargeisa projected to UTM zone 38N by the Krüger series written out here (no PROJ) equal R's within 1 cm; the distance between them on the WGS 84 ellipsoid by Vincenty's formula,
    written out here, rounds to 142 km.
 3. Heights against the QGIS map's elevation raster (../Relief_QGIS_Package/data/dem_utm38n_30m.tif, made by QGIS from the same tiles by another route): at 20,000 random land cells of the strip that lie inside that raster, the strip's value against the
    mean of the 3 x 3 cells of 30 m around the cell's centre. Median absolute difference at most 1.5 m, 99th percentile at most 25 m (steep ground: two ways of averaging a 30 m model differ there).
 4. Heights against the tiles themselves: at 400 random land cells the strip's value against the single 1 arc second cell of the tile at that point (gdallocationinfo; positions turned to longitude and latitude by Homebrew's PROJ,
    another build than the one inside R). Median absolute difference at most 3 m.
 5. The sea and the places: every flagged sea cell is 0 and no land cell is at or under 0.5 m; the sea share equals the log; the two places sit on the middle line of the strip, 25 km and 25 km + the line's length from the sea end; their
    heights from the tiles (read here) equal R's within 1 m and round to the same 10 m as on the QGIS map (Hargeisa 1,260 m).
"""
import csv, hashlib, json, math, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent; DATA = ROOT / 'data'; QGIS = ROOT.parent / 'Relief_QGIS_Package'; SERIES = ROOT.parent.parent
PATH = '/opt/homebrew/bin:/usr/bin:/bin'; ENV = {'PATH': PATH, 'GDAL_PAM_ENABLED': 'NO'}
tool = lambda n: shutil.which(n, path=PATH)
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
S = json.loads((DATA / 'strip.json').read_text(encoding='utf-8')); L = json.loads((DATA / 'terrain_log.json').read_text(encoding='utf-8')); rng = np.random.default_rng(27)
log = {'checks_done': 0, 'passed': False, 'checks': {}}
def done(n, name, **kw): log['checks'][str(n)] = {'name': name, **kw}; log['checks_done'] = n; print(f'check {n} passed: {name}', json.dumps(kw)[:400], flush=True)

# ---------------------------------------------------------------- 1. files and geometry
tiles = list(csv.DictReader(open(QGIS / 'downloads' / 'copernicus_dem' / 'tiles.csv', newline='', encoding='utf-8'))); assert len(tiles) == 6
paths = [(QGIS if t['path'].startswith('downloads/') else SERIES) / t['path'] for t in tiles]
for t, p in zip(tiles, paths): assert sha(p) == t['sha256'], t['tile']
NS, NT, CELL = S['rows_along'], S['columns_across'], S['cell_m']; h = np.fromfile(DATA / 'strip_heights.bin', dtype='<f4'); assert h.size == NS * NT == 1953 * 1100; h = h.reshape(NS, NT).astype(np.float64)
B, Hg, u, v = (np.array(S[k], float) for k in ('berbera_xy', 'hargeisa_xy', 'unit_along', 'unit_across_right'))
assert abs(np.hypot(*u) - 1) < 1e-12 and abs(np.hypot(*v) - 1) < 1e-12 and abs(u @ v) < 1e-12 and (u[0] * v[1] - u[1] * v[0]) < 0          # v is to the right of u
assert abs(np.hypot(*(Hg - B)) - S['line_length_grid_m']) < 1e-6 and np.allclose((Hg - B) / S['line_length_grid_m'], u) and u[0] < 0 and u[1] < 0 and v[0] < 0 and v[1] > 0    # the line runs south-west; right is north-west
s = -S['before_berbera_m'] + (np.arange(NS) + 0.5) * CELL; t_ = -S['half_width_m'] + (np.arange(NT) + 0.5) * CELL
def xy_of(i, j): return B[0] + s[i] * u[0] + t_[j] * v[0], B[1] + s[i] * u[1] + t_[j] * v[1]
for k, (i, j) in {'sea_left': (0, 0), 'sea_right': (0, NT - 1), 'far_left': (NS - 1, 0), 'far_right': (NS - 1, NT - 1)}.items(): assert np.allclose(xy_of(i, j), S['corners_xy'][k], atol=1e-6), k
done(1, 'files and the geometry of the strip', tiles=6, cells=[NS, NT], strip_km=[NS * CELL / 1000, NT * CELL / 1000])

# ---------------------------------------------------------------- 2. positions by the Krüger series, distance by Vincenty
def utm38(lon, lat):
    a, f = 6378137.0, 1 / 298.257223563; n = f / (2 - f); A = a / (1 + n) * (1 + n * n / 4 + n ** 4 / 64); al = (n / 2 - 2 * n * n / 3 + 5 * n ** 3 / 16, 13 * n * n / 48 - 3 * n ** 3 / 5, 61 * n ** 3 / 240)
    phi, lam = math.radians(lat), math.radians(lon - 45.0); c = 2 * math.sqrt(n) / (1 + n); t = math.sinh(math.atanh(math.sin(phi)) - c * math.atanh(c * math.sin(phi))); xi = math.atan2(t, math.cos(lam)); eta = math.atanh(math.sin(lam) / math.sqrt(1 + t * t))
    return (500000 + 0.9996 * A * (eta + sum(al[j] * math.cos(2 * (j + 1) * xi) * math.sinh(2 * (j + 1) * eta) for j in range(3))), 0.9996 * A * (xi + sum(al[j] * math.sin(2 * (j + 1) * xi) * math.cosh(2 * (j + 1) * eta) for j in range(3))))
def vincenty(lon1, lat1, lon2, lat2):
    a, f = 6378137.0, 1 / 298.257223563; b = a * (1 - f); U1, U2 = math.atan((1 - f) * math.tan(math.radians(lat1))), math.atan((1 - f) * math.tan(math.radians(lat2))); Lg = math.radians(lon2 - lon1); lam = Lg
    for _ in range(200):
        ss = math.hypot(math.cos(U2) * math.sin(lam), math.cos(U1) * math.sin(U2) - math.sin(U1) * math.cos(U2) * math.cos(lam)); cs = math.sin(U1) * math.sin(U2) + math.cos(U1) * math.cos(U2) * math.cos(lam); sg = math.atan2(ss, cs)
        sa = math.cos(U1) * math.cos(U2) * math.sin(lam) / ss; c2 = 1 - sa * sa; cm = cs - 2 * math.sin(U1) * math.sin(U2) / c2; C = f / 16 * c2 * (4 + f * (4 - 3 * c2)); new = Lg + (1 - C) * f * sa * (sg + C * ss * (cm + C * cs * (-1 + 2 * cm * cm)))
        if abs(new - lam) < 1e-13: lam = new; break
        lam = new
    u2 = c2 * (a * a - b * b) / (b * b); A_ = 1 + u2 / 16384 * (4096 + u2 * (-768 + u2 * (320 - 175 * u2))); B_ = u2 / 1024 * (256 + u2 * (-128 + u2 * (74 - 47 * u2)))
    return b * A_ * (sg - B_ * ss * (cm + B_ / 4 * (cs * (-1 + 2 * cm * cm) - B_ / 6 * cm * (-3 + 4 * ss * ss) * (-3 + 4 * cm * cm))))
P = {r['name']: r for r in csv.DictReader(open(DATA / 'places.csv', newline='', encoding='utf-8'))}; assert set(P) == {'Berbera', 'Hargeisa'}
dmax = 0.0
for nm, ref in (('Berbera', B), ('Hargeisa', Hg)): E, N_ = utm38(float(P[nm]['longitude']), float(P[nm]['latitude'])); dmax = max(dmax, math.hypot(E - ref[0], N_ - ref[1]), math.hypot(E - float(P[nm]['x']), N_ - float(P[nm]['y'])))
assert dmax < 0.01, dmax
geod = vincenty(float(P['Berbera']['longitude']), float(P['Berbera']['latitude']), float(P['Hargeisa']['longitude']), float(P['Hargeisa']['latitude'])); assert round(geod / 1000) == 142, geod
done(2, 'positions (Krüger series) and distance (Vincenty)', largest_position_difference_m=round(dmax, 4), berbera_to_hargeisa_ellipsoid_km=round(geod / 1000, 2), on_the_utm_grid_km=round(S['line_length_grid_m'] / 1000, 2))

# ---------------------------------------------------------------- 3. against the QGIS map's 30 m raster
def envi(path, shape):
    with tempfile.TemporaryDirectory() as td:
        b = Path(td) / 'a.bin'; r = subprocess.run([tool('gdal_translate'), '-q', '-of', 'ENVI', '-ot', 'Float32', str(path), str(b)], capture_output=True, text=True, env=ENV); assert r.returncode == 0, r.stderr[:300]
        a = np.fromfile(b, dtype='<f4'); assert a.size == shape[0] * shape[1], a.size; return a.reshape(shape)
Q = envi(QGIS / 'data' / 'dem_utm38n_30m.tif', (7000, 8000)); QX0, QY1 = 345000.0, 1210000.0                                     # E 345,000 to 585,000, N 1,000,000 to 1,210,000, cells of 30 m
ii = rng.integers(0, NS, 400000); jj = rng.integers(0, NT, 400000); x, y = xy_of(ii, jj); c = np.floor((x - QX0) / 30).astype(int); r = np.floor((QY1 - y) / 30).astype(int)
ok = (h[ii, jj] > 0.5) & (c >= 1) & (c < 7999) & (r >= 1) & (r < 6999); ii, jj, c, r = ii[ok][:20000], jj[ok][:20000], c[ok][:20000], r[ok][:20000]; assert ii.size == 20000
qm = np.mean([Q[r + dr, c + dc] for dr in (-1, 0, 1) for dc in (-1, 0, 1)], axis=0); d = np.abs(h[ii, jj] - qm); med, p99 = float(np.median(d)), float(np.percentile(d, 99))
assert med <= 1.5 and p99 <= 25.0, (med, p99)
done(3, "heights against the QGIS map's raster", cells_compared=20000, median_absolute_difference_m=round(med, 2), p95_m=round(float(np.percentile(d, 95)), 2), p99_m=round(p99, 2), largest_m=round(float(d.max()), 1), mean_difference_m=round(float((h[ii, jj] - qm).mean()), 3))

# ---------------------------------------------------------------- 4. against the tiles themselves (one 1 arc second cell at the point)
k = rng.choice(20000, 400, replace=False); x, y = xy_of(ii[k], jj[k])
r_ = subprocess.run([tool('gdaltransform'), '-s_srs', 'EPSG:32638', '-t_srs', 'EPSG:4326'], input=''.join(f'{a!r} {b!r}\n' for a, b in zip(x.tolist(), y.tolist())), capture_output=True, text=True, env={**ENV, 'OSR_DEFAULT_AXIS_MAPPING_STRATEGY': 'TRADITIONAL_GIS_ORDER'}); assert r_.returncode == 0, r_.stderr[:200]
ll = [[float(w) for w in line.split()[:2]] for line in r_.stdout.strip().splitlines()]; assert len(ll) == 400
with tempfile.TemporaryDirectory() as td:
    vrt = Path(td) / 'tiles.vrt'; r_ = subprocess.run([tool('gdalbuildvrt'), '-q', str(vrt)] + [str(p) for p in paths], capture_output=True, text=True, env=ENV); assert r_.returncode == 0, r_.stderr[:300]
    def at(points, extra=()):
        q = subprocess.run([tool('gdallocationinfo'), '-valonly', '-wgs84', *extra, str(vrt)], input=''.join(f'{a!r} {b!r}\n' for a, b in points), capture_output=True, text=True, env=ENV); assert q.returncode == 0, q.stderr[:300]
        return np.array([float(w) for w in q.stdout.split()])
    tv = at(ll); assert tv.size == 400
    places_bilinear = at([(float(P[nm]['longitude']), float(P[nm]['latitude'])) for nm in ('Berbera', 'Hargeisa')], ('-r', 'bilinear')); assert places_bilinear.size == 2
d4 = np.abs(h[ii[k], jj[k]] - tv); med4 = float(np.median(d4)); assert med4 <= 3.0, med4
done(4, 'heights against single cells of the tiles', points=400, median_absolute_difference_m=round(med4, 2), p95_m=round(float(np.percentile(d4, 95)), 2), largest_m=round(float(d4.max()), 1))

# ---------------------------------------------------------------- 5. the sea and the places
sea = h == 0; assert not ((h > 0) & (h <= 0.5)).any() and (h >= 0).all() and int(sea.sum()) == L['sea_cells'] and abs(100 * sea.mean() - L['sea_share_pct']) < 0.01 and abs(float(h.max()) - L['highest_m']) < 0.06
res = {}
for nm, along, hb in (('Berbera', 0.0, places_bilinear[0]), ('Hargeisa', S['line_length_grid_m'], places_bilinear[1])):
    p = P[nm]; assert abs(float(p['along_m']) - along) < 1e-4 and abs(float(p['across_m'])) < 1e-4 and abs(float(p['row']) - ((along + S['before_berbera_m']) / CELL + 0.5)) < 1e-6 and abs(float(p['col']) - (NT / 2 + 0.5)) < 1e-6
    assert abs(float(p['height_30m']) - hb) < 1.0, (nm, p['height_30m'], hb); res[nm] = {'height_from_the_tiles_here_m': round(float(hb), 1), 'height_in_R_m': round(float(p['height_30m']), 1), 'height_in_the_strip_cell_m': round(float(p['height_strip']), 1)}
K = json.loads((QGIS / 'outputs' / 'Relief_QGIS_Key_numbers.json').read_text(encoding='utf-8'))['dem_at_the_places_m']
assert round(float(P['Hargeisa']['height_30m']), -1) == round(K['Hargeisa'], -1) == 1260 and float(P['Berbera']['height_30m']) < 20 and K['Berbera'] < 20
done(5, 'the sea and the places', sea_cells=int(sea.sum()), sea_share_pct=round(100 * float(sea.mean()), 2), highest_m=round(float(h.max()), 1), places=res, qgis_map_heights_m=K)
log['passed'] = True
(DATA / 'validation_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8'); print('ALL 5 CHECKS PASSED')
