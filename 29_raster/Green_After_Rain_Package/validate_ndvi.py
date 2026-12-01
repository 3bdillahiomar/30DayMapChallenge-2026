"""#30DayMapChallenge 2026 | Day 29: Raster | How green the land was after the rains. Independent checks.   ../../.venv/bin/python -I validate_ndvi.py   (network for checks 1 and 2: 4 catalogue records and 8 small windows of the 10 m data)

  1  files: the 16 downloaded files have the SHA-256 of files.csv; the four catalogue records, asked again, still point to the same band files and have the same acquisition time.
  2  the 30 m means: for every scene and both bands a window of 300 x 300 pixels of the 10 m data is read straight from the archive, at a random place that has data, and averaged here in blocks of 3 x 3; every 30 m value whose nine pixels all have data must equal the downloaded 30 m value within 0.51 (the download rounds to whole numbers).
  3  the cloud mask: the share of cloud classes (SCL 8, 9, 10) among the pixels with data, counted here in each SCL file, equals the cloud cover that the catalogue states for the scene, within 0.05 percentage points.
  4  the two passes of a day: in the cells that both passes saw clear, the greenness differs on average by less than 0.02 on both days (recomputed here from the files, not taken from the log); every greenness value lies between -1 and 1; no cell of the tile is without data.
  5  the towns: the UTM position of each town computed here with the Krüger series (written out, no PROJ) equals places.csv within 0.01 m, and every town lies inside the tile.
  6  the numbers: the shares of green land on both days (NDVI 0.2, 0.3, 0.4), the medians, the share that greened and the green areas are recounted from data/ndvi.npz (the stored whole numbers, another route than the log's) and must agree within 0.02 percentage points.
Writes data/validation_log.json (passed, checks_done, results); make_map.py refuses to run unless it says passed.
"""
import csv, hashlib, json, math, os, shutil, subprocess, tempfile, urllib.request
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent; DL, DATA = ROOT / 'downloads', ROOT / 'data'; S2 = DL / 'sentinel2'
PATH = '/opt/homebrew/bin:/usr/bin:/bin'; CLEAN = {'PATH': PATH, 'GDAL_PAM_ENABLED': 'NO'}; UA = 'personal-map-script/1.0'
REMOTE = {**CLEAN, 'GDAL_DISABLE_READDIR_ON_OPEN': 'EMPTY_DIR', 'CPL_VSIL_CURL_ALLOWED_EXTENSIONS': '.tif', 'GDAL_HTTP_USERAGENT': UA, 'GDAL_HTTP_TIMEOUT': '120', 'GDAL_HTTP_MAX_RETRY': '4'}
GTR = shutil.which('gdal_translate', path=PATH); NPX = 3660; rng = np.random.default_rng(29); res = {}
SCENES = ['S2B_38PLR_20260610_0_L2A', 'S2A_38PLR_20260610_1_L2A', 'S2B_38PLR_20260111_0_L2A', 'S2A_38PLR_20260111_1_L2A']
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
L = json.loads((DATA / 'ndvi_log.json').read_text(encoding='utf-8'))
def local(path, dtype, shape):
    with tempfile.TemporaryDirectory() as td:
        b = Path(td) / 'a.bin'; r = subprocess.run([GTR, '-q', '-of', 'ENVI', str(path), str(b)], capture_output=True, text=True, env=CLEAN); assert r.returncode == 0, r.stderr[:200]; return np.fromfile(b, dtype=dtype).reshape(shape)

# ---- 1 files and catalogue records
files = list(csv.DictReader(open(S2 / 'files.csv', newline='', encoding='utf-8'))); assert len(files) == 16
for f in files: assert sha(S2 / f['file']) == f['sha256'], f['file']
same = 0
for s in SCENES:
    old = json.loads((S2 / f'{s}.json').read_bytes())
    with urllib.request.urlopen(urllib.request.Request('https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/' + s, headers={'User-Agent': UA}), timeout=90) as r: new = json.loads(r.read())
    assert all(new['assets'][k]['href'] == old['assets'][k]['href'] for k in ('red', 'nir', 'scl')) and new['properties']['datetime'] == old['properties']['datetime'], s; same += 1
res['1_files'] = {'files': 16, 'sha256_equal': 16, 'catalogue_records_unchanged': same}; print('1 ok', res['1_files'], flush=True)

# ---- 2 a 300 x 300 window of the 10 m data for every scene and band
out2 = {}
for s in SCENES:
    it = json.loads((S2 / f'{s}.json').read_bytes())
    for band, key in (('B04', 'red'), ('B08', 'nir')):
        mine = local(S2 / f'{s}_{band}_30m.tif', '<u2', (NPX, NPX)); ok_cells = np.argwhere(mine[100:-100, 100:-100] > 0) + 100; r0, c0 = ok_cells[rng.integers(len(ok_cells))]; r0, c0 = int(r0) - 50, int(c0) - 50
        with tempfile.TemporaryDirectory() as td:
            w = Path(td) / 'w.tif'; p = subprocess.run([GTR, '-q', '-srcwin', str(c0 * 3), str(r0 * 3), '300', '300', '/vsicurl/' + it['assets'][key]['href'], str(w)], capture_output=True, text=True, env=REMOTE); assert p.returncode == 0, p.stderr[:300]
            a = local(w, '<u2', (300, 300)).astype(np.float64)
        blocks = a.reshape(100, 3, 100, 3); full = (blocks > 0).all(axis=(1, 3)); mean = blocks.mean(axis=(1, 3)); d = np.abs(mean - mine[r0:r0 + 100, c0:c0 + 100])[full]
        assert full.sum() >= 1000 and float(d.max()) <= 0.51, (s, band, int(full.sum()), float(d.max())); out2[f'{s}_{band}'] = {'cells_compared': int(full.sum()), 'largest_difference': round(float(d.max()), 3), 'window_row_col_30m': [r0, c0]}
res['2_means_from_the_10m_data'] = out2; print('2 ok', {k: v['largest_difference'] for k, v in out2.items()}, flush=True)

# ---- 3 cloud share in the SCL files against the catalogue
out3 = {}; scl = {}
for s in SCENES:
    a = local(S2 / f'{s}_SCL_20m.tif', 'u1', (5490, 5490)); scl[s] = a; data = a != 0; mine = 100 * float(np.isin(a, (8, 9, 10)).sum()) / float(data.sum()); cat = json.loads((S2 / f'{s}.json').read_bytes())['properties']['eo:cloud_cover']
    assert abs(mine - cat) < 0.05, (s, mine, cat); out3[s] = {'counted_here_pct': round(mine, 4), 'catalogue_pct': round(cat, 4), 'cloud_shadow_pct_counted_here': round(100 * float((a == 3).sum()) / float(data.sum()), 4)}
res['3_cloud_share'] = out3; print('3 ok', out3, flush=True)

# ---- 4 the two passes of a day
out4 = {}
def bad30(a): up = np.repeat(np.repeat(a, 2, axis=0), 2, axis=1); return np.isin(up, (0, 1, 3, 8, 9, 10, 11)).reshape(NPX, 3, NPX, 3).any(axis=(1, 3))
for day, wide, strip in (('june', SCENES[0], SCENES[1]), ('january', SCENES[2], SCENES[3])):
    v = {}
    for s in (wide, strip):
        r_ = local(S2 / f'{s}_B04_30m.tif', '<u2', (NPX, NPX)).astype(float); n_ = local(S2 / f'{s}_B08_30m.tif', '<u2', (NPX, NPX)).astype(float); have = (r_ > 0) & (n_ > 0); nd = np.where(have, (n_ - r_) / np.maximum(n_ + r_, 1), np.nan); v[s] = (nd, have & ~bad30(scl[s]), have)
    both = v[wide][1] & v[strip][1]; d = np.abs(v[wide][0][both] - v[strip][0][both]); union = v[wide][2] | v[strip][2]
    assert float(d.mean()) < 0.02 and union.all() and np.nanmin(v[wide][0]) >= -1 and np.nanmax(v[wide][0]) <= 1, (day, float(d.mean()), float(union.mean()))
    assert abs(float(d.mean()) - L['days'][day]['overlap_of_the_two_passes']['mean_absolute_difference_ndvi']) < 1e-4
    out4[day] = {'cells_seen_clear_by_both': int(both.sum()), 'mean_absolute_difference': round(float(d.mean()), 5), 'tile_covered': True}
res['4_two_passes'] = out4; print('4 ok', out4, flush=True)

# ---- 5 the towns, by the Krüger series
def utm38(lon, lat):
    a, f = 6378137.0, 1 / 298.257223563; n = f / (2 - f); A = a / (1 + n) * (1 + n * n / 4 + n ** 4 / 64); al = (n / 2 - 2 * n * n / 3 + 5 * n ** 3 / 16, 13 * n * n / 48 - 3 * n ** 3 / 5, 61 * n ** 3 / 240)
    phi, lam = math.radians(lat), math.radians(lon - 45.0); c = 2 * math.sqrt(n) / (1 + n); t = math.sinh(math.atanh(math.sin(phi)) - c * math.atanh(c * math.sin(phi))); xi = math.atan2(t, math.cos(lam)); eta = math.atanh(math.sin(lam) / math.sqrt(1 + t * t))
    E = 500000 + 0.9996 * A * (eta + sum(al[j] * math.cos(2 * (j + 1) * xi) * math.sinh(2 * (j + 1) * eta) for j in range(3))); N_ = 0.9996 * A * (xi + sum(al[j] * math.sin(2 * (j + 1) * xi) * math.cosh(2 * (j + 1) * eta) for j in range(3))); return E, N_
places = list(csv.DictReader(open(DATA / 'places.csv', newline='', encoding='utf-8'))); worst = 0.0
for p in places:
    E, N_ = utm38(float(p['longitude']), float(p['latitude'])); worst = max(worst, math.hypot(E - float(p['x_m']), N_ - float(p['y_m']))); assert 300000 <= E <= 409800 and 990240 <= N_ <= 1100040, p['label']
assert worst < 0.01, worst                                                           # places.csv keeps three decimals of a metre
res['5_towns'] = {'towns': len(places), 'largest_difference_m': round(worst, 3), 'all_inside_the_tile': True}; print('5 ok', res['5_towns'], flush=True)

# ---- 6 the numbers again, from the stored whole numbers
Z = np.load(DATA / 'ndvi.npz'); J, W = Z['june'], Z['january']; ok = (J != -32768) & (W != -32768) & ~Z['june_water'] & ~Z['january_water']; a, b = J[ok].astype(np.int32), W[ok].astype(np.int32); WT = L['whole_tile']; diffs = []
for t in (20, 30, 40):
    for day, arr in (('june', a), ('january', b)): diffs.append(abs(100 * float((arr >= t * 100).mean()) - WT[f'green_share_pct_ndvi_{t}'][day]))
diffs.append(abs(100 * float(((a - b) >= 1000).mean()) - WT['greened_by_0_1_or_more_pct'])); diffs.append(abs(float(np.median(a)) / 10000 - WT['median_ndvi']['june'])); diffs.append(abs(float(np.median(b)) / 10000 - WT['median_ndvi']['january']))
assert max(diffs) < 0.02 and int(ok.sum()) == L['cells_compared'], (diffs, int(ok.sum()))
area = float((a >= 3000).sum() * 0.0009); assert abs(area - WT['green_area_km2_ndvi_30']['june']) < 1.5, area
res['6_numbers'] = {'cells': int(ok.sum()), 'largest_difference_of_a_share_pct': round(max(diffs[:7]), 4), 'green_area_june_km2': round(area, 1), 'green_share_june_pct': round(100 * float((a >= 3000).mean()), 2), 'green_share_january_pct': round(100 * float((b >= 3000).mean()), 2)}; print('6 ok', res['6_numbers'], flush=True)
(DATA / 'validation_log.json').write_text(json.dumps({'passed': True, 'checks_done': 6, 'results': res}, indent=1) + '\n', encoding='utf-8'); print('passed 6 of 6')
