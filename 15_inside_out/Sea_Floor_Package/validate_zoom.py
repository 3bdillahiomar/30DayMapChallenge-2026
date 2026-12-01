"""Day 15 (Inside out), the close-up of the Gulf of Aden: check the finer grid (ETOPO 2022) by other routes.

Run after prepare_zoom.py and fetch_etopo_check.py:   python -I validate_zoom.py

Three checks that must pass
 1. bands     600 random sea cells of the box. The cell centre is converted to longitude and latitude, the ETOPO height there is worked out again from the raw values of the downloaded
              file with a bilinear interpolation written here (not GDAL's warp), and cut into bands. It must give the band stored in data/zoom.npz, except within 1 m of a band limit.
 2. placement the downloaded piece was written by the server's coverage service. Three blocks of 11 x 11 values fetched through its other service (OPeNDAP), which returns each value
              with the file's own latitude and longitude, must be the same numbers in the same places; and must not be if the piece were one cell off in any direction.
 3. coast     land and sea in ETOPO (height 0 or above, or below) against land and sea in the Natural Earth grid, an independent source: the share of cells where they differ must be
              smallest with the ETOPO grid where it is, not shifted by one to four cells north, south, east or west.
One comparison that is only reported
 4. the ETOPO1 values (NOAA, 2009, 1 arc-minute) fetched on 6 November for the Day 7 Berbera map, against ETOPO 2022 at the same points, and how far from the Berbera piers the sea
    first reaches 200 m and 1,000 m in each source. The two NOAA models differ a good deal near this shore; this script records by how much. It is not a test: neither is a survey.
Writes data/zoom_validation_log.json and stops if a check fails. Needs numpy and the GDAL command-line tools. No network.
"""
import csv, hashlib, json, re, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
ETOPO = (ROOT / 'downloads' / 'etopo2022' / 'gulf_of_aden_30s' / 'ETOPO_2022_v1_30s_surface_40.5E_53.5E_6.5N_17.5N.tif', '80826aef2c8c67881e4199176e58a7d11bffb10675296d90cab2a19553e41a5f')
SAMPLES = {'berbera': '90b2ae0b0b1b4fa5e6caa16f2b9625e7c705615eb00f8dbcdd9ae5c49a1a4657', 'deep_east': 'e6ac28c64825b0460403bf99f0c2a73c839c3c146571ff4b5aa3ff67398acf5e',
           'red_sea': '70f2f58da2dbbc52ec92a4fe2442857edd9ac1081409b93710b15020e489fc93'}
SAMPLE_DIR = ROOT / 'downloads' / 'etopo2022' / 'opendap_check'
ETOPO1 = ROOT.parents[1] / '07_10_minute_map' / 'Berbera_Sea_Package' / 'downloads' / 'etopo1_erddap' / 'etopo1_berbera.csv'
PIERS = (44.969, 10.4255)                                                                            # the Berbera point of the Day 7 map (mean of the pier nodes), lon, lat
PROJ = '+proj=laea +lat_0=6 +lon_0=49.5 +datum=WGS84 +units=m'
LL = '+proj=longlat +datum=WGS84'
EDGES = np.array([200.0, 1000.0, 2000.0, 3000.0, 4000.0, 5000.0])
N, CELL = 600, 500.0
env = {'GDAL_PAM_ENABLED': 'NO', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(ETOPO[0]) == ETOPO[1]
for name, h in SAMPLES.items():
    assert sha(SAMPLE_DIR / f'{name}.txt') == h, name


def tool(n):
    p = shutil.which(n, path=env['PATH'])
    assert p, f'{n} (GDAL command-line tools) is needed'
    return p


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, **kw)
    assert r.returncode == 0, (cmd[:3], r.stderr[:600])
    return r


def transform(src, dst, pts):
    pts = list(pts)
    out = run([tool('gdaltransform'), '-s_srs', src, '-t_srs', dst], input=''.join(f'{float(a)!r} {float(b)!r}\n' for a, b in pts)).stdout.strip().splitlines()
    a = np.array([[float(t) for t in l.split()[:2]] for l in out]); assert len(a) == len(pts)
    return a


info = json.loads(run([tool('gdalinfo'), '-json', str(ETOPO[0])]).stdout)
gt = info['geoTransform']; W, H = info['size']
assert abs(gt[1] - 1 / 120) < 1e-12 and abs(gt[5] + 1 / 120) < 1e-12 and gt[2] == 0 and gt[4] == 0, gt
with tempfile.TemporaryDirectory() as td:
    run([tool('gdal_translate'), '-q', '-of', 'ENVI', '-ot', 'Float32', str(ETOPO[0]), str(Path(td) / 'raw.bin')])
    assert 'byte order = 0' in (Path(td) / 'raw.hdr').read_text()
    raw = np.fromfile(Path(td) / 'raw.bin', '<f4').reshape(H, W).astype(np.float64)                 # row 0 = north; the values as downloaded
nodata = info['bands'][0].get('noDataValue')
assert np.isfinite(raw).all() and (nodata is None or not (raw == nodata).any()), 'the downloaded piece has empty cells'


def etopo_at(lon, lat, dj=0, di=0):
    """Height at lon/lat by bilinear interpolation between the four nearest cell centres; dj, di move the grid by whole cells east and south (for the placement tests)."""
    fj = (np.asarray(lon) - gt[0]) / gt[1] - 0.5 - dj; fi = (np.asarray(lat) - gt[3]) / gt[5] - 0.5 - di
    j0 = np.floor(fj).astype(int); i0 = np.floor(fi).astype(int)
    assert j0.min() >= 0 and j0.max() < W - 1 and i0.min() >= 0 and i0.max() < H - 1, 'a point is outside the downloaded piece'
    a, b = fj - j0, fi - i0
    return raw[i0, j0] * (1 - a) * (1 - b) + raw[i0, j0 + 1] * a * (1 - b) + raw[i0 + 1, j0] * (1 - a) * b + raw[i0 + 1, j0 + 1] * a * b


# ---------------------------------------------------------------- 1. the stored bands against a second calculation
z = np.load(DATA / 'grid.npz'); zz = np.load(DATA / 'zoom.npz')
fine = zz['fine_class']; BX0, BX1, BY0, BY1 = (float(v) for v in zz['extent']); c0, c1, r0, r1 = (int(v) for v in zz['box'])
ne = z['depth_class'][r0:r1, c0:c1]
rng = np.random.default_rng(15)
rr, cc = np.nonzero(fine > 0)
pick = rng.choice(len(rr), N, replace=False)
ll = transform(PROJ, LL, zip(BX0 + (cc[pick] + 0.5) * CELL, BY1 - (rr[pick] + 0.5) * CELL))
depth = -etopo_at(ll[:, 0], ll[:, 1])
diff = np.flatnonzero(np.digitize(depth, EDGES) + 1 != fine[rr[pick], cc[pick]].astype(int))
near = np.abs(depth[diff, None] - EDGES[None, :]).min(axis=1) if len(diff) else np.array([])
ok1 = bool(len(diff) == 0 or near.max() < 1.0)

# ---------------------------------------------------------------- 2. the same numbers in the same places as the server's other service gives
blocks = {}
for name in SAMPLES:
    s = (SAMPLE_DIR / f'{name}.txt').read_text(encoding='utf-8')
    lat = np.array([float(v) for v in re.search(r'^lat\[\d+\]\n([^\n]+)', s, flags=re.M)[1].split(',')]); lon = np.array([float(v) for v in re.search(r'^lon\[\d+\]\n([^\n]+)', s, flags=re.M)[1].split(',')])
    val = np.array([[float(v) for v in l.split(',')[1:]] for l in re.findall(r'^\[\d+\],[^\n]+', s, flags=re.M)])
    assert val.shape == (11, 11) and len(lat) == 11 and len(lon) == 11, (name, val.shape)
    fj = (lon - gt[0]) / gt[1] - 0.5; fi = (lat - gt[3]) / gt[5] - 0.5
    j = np.rint(fj).astype(int); i = np.rint(fi).astype(int)
    assert np.abs(fj - j).max() < 1e-6 and np.abs(fi - i).max() < 1e-6, 'the sample points are not cell centres of the downloaded piece'
    here = float(np.abs(raw[i[:, None], j[None, :]] - val).max())
    off = {k: float(np.abs(raw[(i + di)[:, None], (j + dj)[None, :]] - val).max()) for k, (di, dj) in {'one cell north': (-1, 0), 'one cell south': (1, 0), 'one cell west': (0, -1), 'one cell east': (0, 1)}.items()}
    blocks[name] = {'lon_range': [round(float(lon.min()), 4), round(float(lon.max()), 4)], 'lat_range': [round(float(lat.min()), 4), round(float(lat.max()), 4)], 'values': 121,
                    'largest_difference_m': round(here, 4), 'largest_difference_m_if_the_piece_were': {k: round(v, 1) for k, v in off.items()}}
ok2 = all(b['largest_difference_m'] < 0.001 and min(b['largest_difference_m_if_the_piece_were'].values()) > 1.0 for b in blocks.values())

# ---------------------------------------------------------------- 3. land and sea against the Natural Earth grid, with the ETOPO grid moved about
step = 4
gr, gc = np.mgrid[0:r1 - r0:step, 0:c1 - c0:step]
ll3 = transform(PROJ, LL, zip(BX0 + (gc.ravel() + 0.5) * CELL, BY1 - (gr.ravel() + 0.5) * CELL))
ne_land = (ne == 0)[gr.ravel(), gc.ravel()]
mis = {(dj, di): float(((etopo_at(ll3[:, 0], ll3[:, 1], dj, di) >= 0) != ne_land).mean() * 100) for dj in range(-4, 5) for di in range(-4, 5)}
best3 = min(mis, key=mis.get)
ok3 = best3 == (0, 0)

# ---------------------------------------------------------------- 4. reported only: the older NOAA model used on Day 7
with open(ETOPO1, newline='', encoding='utf-8') as fh:
    rd = csv.reader(fh); head = next(rd); units = next(rd)
    assert head == ['latitude', 'longitude', 'altitude'] and units[2] == 'm', (head, units)
    e1 = np.array([[float(v) for v in row] for row in rd])
sea1 = e1[e1[:, 2] < 0]
new = etopo_at(sea1[:, 1], sea1[:, 0]); d = new - sea1[:, 2]; dep1 = -sea1[:, 2]
rms = {(dj, di): float(np.sqrt(np.mean((etopo_at(sea1[:, 1], sea1[:, 0], dj, di) - sea1[:, 2]) ** 2))) for dj in range(-14, 15, 2) for di in range(-14, 15, 2)}
best4 = min(rms, key=rms.get)
px, py = transform(LL, PROJ, [PIERS])[0]
xs = BX0 + (np.arange(c1 - c0) + 0.5) * CELL; ys = BY1 - (np.arange(r1 - r0) + 0.5) * CELL
dist = np.hypot(xs[None, :] - px, ys[:, None] - py) / 1000.0
dk = np.hypot((e1[:, 1] - PIERS[0]) * 111.32 * np.cos(np.radians(PIERS[1])), (e1[:, 0] - PIERS[1]) * 110.6)   # rough kilometres, good enough over 50 km
reach = {'etopo_2022_bands': {'200_m': round(float(dist[fine >= 2].min()), 1), '1000_m': round(float(dist[fine >= 3].min()), 1)},
         'natural_earth_bands': {'200_m': round(float(dist[ne >= 2].min()), 1), '1000_m': round(float(dist[ne >= 3].min()), 1)},
         'etopo1_points_of_day_7': {'200_m': round(float(dk[e1[:, 2] <= -200].min()), 1), '1000_m': round(float(dk[e1[:, 2] <= -1000].min()), 1)}}
log = {
    '1_bands_by_a_second_calculation': {'cells_tested': N, 'same_band': int(N - len(diff)), 'different': int(len(diff)), 'different_cells_metres_from_a_band_limit': [round(float(v), 3) for v in near], 'passed': ok1},
    '2_placement_against_values_from_the_opendap_service': {'blocks': blocks, 'passed': ok2},
    '3_coast_against_natural_earth': {'cells_compared': int(len(ne_land)), 'pct_of_cells_where_land_and_sea_differ_with_no_shift': round(mis[(0, 0)], 3), 'best_shift_cells_east_south': list(best3),
                                      'pct_by_east_west_shift_in_cells': {str(dj): round(mis[(dj, 0)], 3) for dj in range(-4, 5)}, 'pct_by_north_south_shift_in_cells': {str(di): round(mis[(0, di)], 3) for di in range(-4, 5)},
                                      'passed': ok3},
    '4_reported_only_etopo_2022_against_etopo1_near_berbera': {
        'etopo1_file': str(ETOPO1.relative_to(ROOT.parents[1])), 'etopo1_sha256': sha(ETOPO1), 'etopo1_points_at_sea': int(len(sea1)),
        'lon_range': [round(float(sea1[:, 1].min()), 3), round(float(sea1[:, 1].max()), 3)], 'lat_range': [round(float(sea1[:, 0].min()), 3), round(float(sea1[:, 0].max()), 3)],
        'median_absolute_difference_m': round(float(np.median(np.abs(d))), 1), 'ninetieth_percentile_absolute_difference_m': round(float(np.percentile(np.abs(d), 90)), 1),
        'mean_difference_m_2022_minus_etopo1': round(float(d.mean()), 1), 'correlation': round(float(np.corrcoef(new, sea1[:, 2])[0, 1]), 4),
        'mean_difference_m_by_etopo1_depth': {f'{lo} to {hi} m': round(float(d[(dep1 >= lo) & (dep1 < hi)].mean()), 0) for lo, hi in ((0, 200), (200, 500), (500, 1000), (1000, 1500), (1500, 2000))},
        'rms_difference_m_with_no_shift': round(rms[(0, 0)], 1), 'best_fit_shift_of_etopo_2022_in_its_cells_east_south': list(best4), 'rms_difference_m_at_the_best_fit': round(rms[best4], 1),
        'km_from_the_berbera_piers_to_the_nearest_sea_this_deep': reach,
        'reading': 'ETOPO 2022 is deeper than ETOPO1 close to this shore (its slope starts nearer the coast): the two fit best with ETOPO 2022 moved about 9 km north. The placement checks 2 and 3 pass, so this is a difference between the models, not a misplaced file.'},
}
(DATA / 'zoom_validation_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps(log, indent=1))
assert ok1, 'the stored bands do not match the second calculation'
assert ok2, 'the downloaded piece does not hold the same values in the same places as the OPeNDAP samples'
assert ok3, 'ETOPO land and sea fit the Natural Earth grid best when shifted: check how the downloaded piece is placed'
