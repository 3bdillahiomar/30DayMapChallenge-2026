"""Day 15, The sea floor off the Horn of Africa: check the depth grid made by prepare_data.py against the Natural Earth layers by another route. Writes data/validation_log.json.

Run from anywhere:   python -I validate_depth.py

prepare_data.py clips the layers to a box, projects them and burns them onto the grid. Here 600 random cells are taken (fixed seed), each cell centre is converted back to longitude and
latitude, and the ORIGINAL layers (not clipped, not projected) are asked which of them contain that point (a point-in-polygon test done by GDAL's SQLite dialect). The deepest layer that
contains the point gives the band, which is compared with the band the grid has in that cell. A cell centre that lies within a few metres of a band's edge can fall on the other side after
projection, so a few disagreements at edges are expected; each one is listed with the two bands, which must be neighbours.
Also recounts the area of each band from the grid.
"""
import csv, hashlib, json, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
log = json.loads((ROOT / 'data' / 'prepare_log.json').read_text(encoding='utf-8'))
BATH = ROOT / 'downloads' / 'natural_earth' / 'bathymetry_all' / 'ne_10m_bathymetry_all.zip'
assert hashlib.sha256(BATH.read_bytes()).hexdigest() == log['inputs_sha256'][BATH.name]
LAYERS = ['L_0', 'K_200', 'J_1000', 'I_2000', 'H_3000', 'G_4000', 'F_5000']
env = {'GDAL_PAM_ENABLED': 'NO', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin', 'OGR_SQLITE_CACHE': '512'}
def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, **kw); assert r.returncode == 0, (cmd[:3], r.stderr[:500]); return r
tool = lambda n: shutil.which(n, path=env['PATH'])
z = np.load(ROOT / 'data' / 'grid.npz'); dc = z['depth_class']
X0, X1, Y0, Y1, CELL = (float(v) for v in z['frame']); NY, NX = dc.shape
rng = np.random.default_rng(20261115)
pick = rng.choice(NX * NY, 600, replace=False); r, c = np.divmod(pick, NX)
xm, ym = X0 + (c + 0.5) * CELL, Y1 - (r + 0.5) * CELL
ll = [l.split()[:2] for l in run([tool('gdaltransform'), '-s_srs', log['projection'], '-t_srs', '+proj=longlat +datum=WGS84'], input='\n'.join(f'{a} {b}' for a, b in zip(xm, ym)) + '\n').stdout.strip().splitlines()]
deepest = np.zeros(600, int)
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    with open(td / 'pts.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh); w.writerow(['id', 'WKT'])
        for i, (lo, la) in enumerate(ll):
            w.writerow([i, f'POINT ({lo} {la})'])
    g = td / 'v.gpkg'
    run([tool('ogr2ogr'), '-q', '-f', 'GPKG', str(g), str(td / 'pts.csv'), '-oo', 'GEOM_POSSIBLE_NAMES=WKT', '-oo', 'KEEP_GEOM_COLUMNS=NO', '-a_srs', 'EPSG:4326', '-nln', 'pts'])
    for k, lay in enumerate(LAYERS):
        run([tool('ogr2ogr'), '-q', '-f', 'GPKG', '-update', str(g), f'/vsizip/{BATH}/ne_10m_bathymetry_{lay}.shp', '-spat', '30', '-14', '70', '26', '-nln', lay, '-nlt', 'PROMOTE_TO_MULTI'])
        out = run([tool('ogr2ogr'), '-q', '-f', 'CSV', '/vsistdout/', str(g), '-dialect', 'SQLITE', '-sql', f'SELECT DISTINCT p.id AS id FROM pts p JOIN "{lay}" b ON ST_Contains(b.geom, p.geom)']).stdout.strip().splitlines()[1:]
        for i in out:
            j = int(i.strip().strip('"'))                                                               # the id comes back as quoted text
            deepest[j] = max(deepest[j], k + 1)
grid = dc[r, c].astype(int)
diff = np.flatnonzero(grid != deepest)
cell_km2 = CELL * CELL / 1e6
out = {'cells_tested': 600, 'same_band_by_both_routes': int((grid == deepest).sum()), 'different': [{'lon_lat': [round(float(ll[i][0]), 4), round(float(ll[i][1]), 4)], 'grid_band': int(grid[i]), 'by_point_test': int(deepest[i])} for i in diff],
       'land_cells_in_the_sample': int((grid == 0).sum()), 'area_km2_by_band_recounted': {str(k): round(float((dc == k).sum()) * cell_km2, 1) for k in range(8)}}
assert all(abs(d['grid_band'] - d['by_point_test']) == 1 for d in out['different']) and len(diff) <= 6, out['different']
assert [out['area_km2_by_band_recounted'][str(k)] for k in range(1, 8)] == [v['km2'] for v in log['classes'].values()]
(ROOT / 'data' / 'validation_log.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8')
print(json.dumps(out, indent=1))
