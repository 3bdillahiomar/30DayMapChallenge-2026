"""#30DayMapChallenge 2026 | Day 29: Raster | How green the land was after the rains. Step 2: join the two passes of each day, compute the greenness, mask clouds, count. No network.   ../../.venv/bin/python -I prepare_ndvi.py

Reads (SHA-256 asserted against downloads/sentinel2/files.csv)
  downloads/sentinel2/<scene>_B04_30m.tif, _B08_30m.tif   red and near-infrared surface reflectance x 10,000, every cell the mean of nine 10 m pixels, on the grid of tile 38PLR (3,660 x 3,660 cells of 30 m, EPSG:32638); 0 = no data
  downloads/sentinel2/<scene>_SCL_20m.tif                  the scene classification of the Level-2A product (20 m)
  downloads/osm_places/places.json                         towns of OpenStreetMap in the tile (labels only)
For each day (10 June 2026, 11 January 2026):
  - the wide pass is used wherever it has data; the other pass fills the rest (the western strip). Where both have data the wide pass is kept and the two are compared (that comparison is the measure of how well they fit).
  - greenness = NDVI = (near infrared - red) / (near infrared + red), from the 30 m means.
  - a cell is MASKED if any of its 10 m area is classed by the product as no data, defective, cloud shadow, cloud (medium or high probability), thin cirrus or snow (SCL 0, 1, 3, 8, 9, 10, 11); the 20 m classes are spread onto the 10 m grid and counted in the 30 m cell. A cell is WATER if half or more of it is SCL class 6.
Numbers are over the cells that are unmasked on BOTH days and not water: the share that is green (NDVI 0.3 or more; also 0.2 and 0.4), the medians, the share that greened by 0.1 or more, and the same inside 15 km of Hargeisa and of Gabiley (OpenStreetMap's points).
"Green" at 0.3 is a common rule of thumb for clearly vegetated ground, not a law: the other thresholds are given beside it.
Writes data/ndvi.npz (both days, masks, which pass each cell comes from), data/places.csv (the labelled towns, projected), data/ndvi_log.json.
Tools: gdal_translate and gdaltransform (GDAL command-line tools); numpy.
"""
import csv, hashlib, json, math, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DL, DATA = ROOT / 'downloads', ROOT / 'data'; S2 = DL / 'sentinel2'
PATH = '/opt/homebrew/bin:/usr/bin:/bin'; ENV = {'PATH': PATH, 'GDAL_PAM_ENABLED': 'NO'}          # a clean environment: the settings used for remote reads break local conversions
GTR, GTF = shutil.which('gdal_translate', path=PATH), shutil.which('gdaltransform', path=PATH)
X0, Y1, CELL, NPX = 300000.0, 1100040.0, 30.0, 3660
DAYS = {'june': ('2026-06-10', 'S2B_38PLR_20260610_0_L2A', 'S2A_38PLR_20260610_1_L2A'), 'january': ('2026-01-11', 'S2B_38PLR_20260111_0_L2A', 'S2A_38PLR_20260111_1_L2A')}
BAD = (0, 1, 3, 8, 9, 10, 11); WATER = 6
LABELS = {'Hargeysa هرجيسا': 'Hargeisa', 'Arabsiyo عربسيو': 'Arabsiyo', 'Gebiley غبيلي': 'Gabiley', 'Wajaale وجاله': 'Tog Wajaale', 'بوراما Borama': 'Borama', 'Baligubadle ባሊጉባድል بليغوبادلة': 'Baligubadle'}     # OSM name -> its own name:en, the label drawn
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
files = {r['file']: r for r in csv.DictReader(open(S2 / 'files.csv', newline='', encoding='utf-8'))}
def read(name, dtype, n):
    p = S2 / name; assert sha(p) == files[name]['sha256'], name
    with tempfile.TemporaryDirectory() as td:
        b = Path(td) / 'a.bin'; r = subprocess.run([GTR, '-q', '-of', 'ENVI', str(p), str(b)], capture_output=True, text=True, env=ENV); assert r.returncode == 0, r.stderr[:300]
        a = np.fromfile(b, dtype=dtype); assert a.size == n * n, (name, a.size); return a.reshape(n, n)
def scene(s):
    red = read(f'{s}_B04_30m.tif', '<u2', NPX).astype(np.float64); nir = read(f'{s}_B08_30m.tif', '<u2', NPX).astype(np.float64); scl = read(f'{s}_SCL_20m.tif', 'u1', 5490)
    have = (red > 0) & (nir > 0)
    up = np.repeat(np.repeat(scl, 2, axis=0), 2, axis=1)                                          # 20 m classes on the 10 m grid (10,980 x 10,980)
    bad = np.isin(up, BAD).reshape(NPX, 3, NPX, 3).any(axis=(1, 3)); water = (up == WATER).reshape(NPX, 3, NPX, 3).mean(axis=(1, 3)) >= 0.5
    it = json.loads((S2 / f'{s}.json').read_bytes())['properties']
    return dict(red=red, nir=nir, have=have, bad=bad, water=water, cloud_cover=it.get('eo:cloud_cover'), datetime=it['datetime'], nodata_pct=it.get('s2:nodata_pixel_percentage'), platform=it.get('platform'), baseline=it.get('s2:processing_baseline'), sun_elevation=it.get('view:sun_elevation'))
def ndvi_of(red, nir): return (nir - red) / np.maximum(nir + red, 1e-9)

log = {'tile': '38PLR', 'crs': 'EPSG:32638', 'extent_m': [X0, Y1 - NPX * CELL, X0 + NPX * CELL, Y1], 'cell_m': CELL, 'cells': [NPX, NPX], 'area_km2': (NPX * CELL / 1000) ** 2, 'masked_scl_classes': list(BAD), 'water_scl_class': WATER, 'days': {}}
out = {}
for key, (date, wide, strip) in DAYS.items():
    A, B = scene(wide), scene(strip); src = np.where(A['have'], 1, np.where(B['have'], 2, 0)).astype(np.uint8)
    red = np.where(src == 1, A['red'], B['red']); nir = np.where(src == 1, A['nir'], B['nir']); nd = np.where(src > 0, ndvi_of(red, nir), np.nan)
    bad = np.where(src == 1, A['bad'], B['bad']) | (src == 0); water = np.where(src == 1, A['water'], B['water']) & ~bad
    both = A['have'] & B['have'] & ~A['bad'] & ~B['bad']; da = ndvi_of(A['red'], A['nir'])[both] - ndvi_of(B['red'], B['nir'])[both]
    out[key] = dict(ndvi=nd, bad=bad, water=water, src=src)
    log['days'][key] = {'date': date, 'wide_pass': {'scene': wide, **{k: A[k] for k in ('datetime', 'platform', 'cloud_cover', 'nodata_pct', 'baseline', 'sun_elevation')}}, 'filling_pass': {'scene': strip, **{k: B[k] for k in ('datetime', 'platform', 'cloud_cover', 'nodata_pct', 'baseline', 'sun_elevation')}},
                        'cells_from_the_wide_pass': int((src == 1).sum()), 'cells_from_the_filling_pass': int((src == 2).sum()), 'cells_with_no_data': int((src == 0).sum()), 'cells_masked': int(bad.sum()), 'masked_share_pct': round(100 * float(bad.mean()), 3), 'cells_water': int(water.sum()),
                        'overlap_of_the_two_passes': {'cells': int(both.sum()), 'mean_difference_ndvi': round(float(da.mean()), 5), 'mean_absolute_difference_ndvi': round(float(np.abs(da).mean()), 5), 'p95_absolute_difference_ndvi': round(float(np.percentile(np.abs(da), 95)), 5)}}
J, W = out['june'], out['january']; ok = ~J['bad'] & ~W['bad'] & ~J['water'] & ~W['water']; nj, nw = J['ndvi'][ok], W['ndvi'][ok]; km2 = CELL * CELL / 1e6
def stats(mask):
    a, b = J['ndvi'][mask], W['ndvi'][mask]
    return {'cells': int(mask.sum()), 'area_km2': round(float(mask.sum() * km2), 1), **{f'green_share_pct_ndvi_{int(t * 100):02d}': {'june': round(100 * float((a >= t).mean()), 2), 'january': round(100 * float((b >= t).mean()), 2)} for t in (0.2, 0.3, 0.4)},
            'median_ndvi': {'june': round(float(np.median(a)), 4), 'january': round(float(np.median(b)), 4)}, 'mean_ndvi': {'june': round(float(a.mean()), 4), 'january': round(float(b.mean()), 4)}, 'greened_by_0_1_or_more_pct': round(100 * float(((a - b) >= 0.1).mean()), 2),
            'less_green_by_0_1_or_more_pct': round(100 * float(((b - a) >= 0.1).mean()), 2), 'green_area_km2_ndvi_30': {'june': round(float((a >= 0.3).sum() * km2), 1), 'january': round(float((b >= 0.3).sum() * km2), 1)}}
log['whole_tile'] = stats(ok); log['cells_compared'] = int(ok.sum()); log['share_of_the_tile_compared_pct'] = round(100 * float(ok.mean()), 3)
# ---- the towns: OpenStreetMap points, projected to the tile's grid
pl = json.loads((DL / 'osm_places' / 'places.json').read_bytes())['elements']; rows = []
for e in pl:
    nm = e['tags'].get('name', '')
    if nm in LABELS: assert e['tags'].get('name:en') == LABELS[nm], (nm, e['tags'].get('name:en')); rows.append((LABELS[nm], e['lon'], e['lat'], e['id'], e['tags'].get('place')))
assert len(rows) == len(LABELS), [r[0] for r in rows]
r = subprocess.run([GTF, '-s_srs', 'EPSG:4326', '-t_srs', 'EPSG:32638'], input=''.join(f'{lo!r} {la!r}\n' for _, lo, la, _, _ in rows), capture_output=True, text=True, env={**ENV, 'OSR_DEFAULT_AXIS_MAPPING_STRATEGY': 'TRADITIONAL_GIS_ORDER'}); assert r.returncode == 0, r.stderr[:200]
xy = [[float(v) for v in l.split()[:2]] for l in r.stdout.strip().splitlines()]; assert len(xy) == len(rows) and len({tuple(p) for p in xy}) == len(rows)
DATA.mkdir(exist_ok=True)
with open(DATA / 'places.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['label', 'longitude', 'latitude', 'x_m', 'y_m', 'osm_node', 'osm_place'])
    for (lab, lo, la, oid, plc), (x, y) in zip(rows, xy): assert X0 <= x <= X0 + NPX * CELL and Y1 - NPX * CELL <= y <= Y1, lab; w.writerow([lab, lo, la, round(x, 3), round(y, 3), oid, plc])
yy, xx = np.mgrid[0:NPX, 0:NPX]; cx = X0 + (xx + 0.5) * CELL; cy = Y1 - (yy + 0.5) * CELL
log['around_towns_15_km'] = {}
for (lab, lo, la, oid, plc), (x, y) in zip(rows, xy):
    if lab in ('Hargeisa', 'Gabiley', 'Borama', 'Tog Wajaale'):
        m = ok & (np.hypot(cx - x, cy - y) <= 15000); log['around_towns_15_km'][lab] = stats(m)
i16 = lambda a, bad: np.where(bad | ~np.isfinite(a), -32768, np.round(np.nan_to_num(a) * 10000)).astype(np.int16)
np.savez_compressed(DATA / 'ndvi.npz', june=i16(J['ndvi'], J['bad']), january=i16(W['ndvi'], W['bad']), june_water=J['water'], january_water=W['water'], june_src=J['src'], january_src=W['src'], extent=np.array([X0, X0 + NPX * CELL, Y1 - NPX * CELL, Y1]))
(DATA / 'ndvi_log.json').write_text(json.dumps(log, indent=1, ensure_ascii=False) + '\n', encoding='utf-8'); print(json.dumps(log, indent=1, ensure_ascii=False))
