"""#30DayMapChallenge 2026 | Day 29: Raster | The Kalqoray dam, month by month. Step 2: independent checks of what prepare_trend.py made.   ../../.venv/bin/python -I validate_trend.py   (no network; numpy, pillow and the GDAL command-line tools)

prepare_trend.py reads the Sentinel-2 windows with gdal_translate -of ENVI and np.fromfile and tests the water rule in floating point. These checks go another way: gdal_translate -of PNG read with Pillow, and the rule in whole numbers
(NDWI = (g - n) / (g + n) > -0.05 is the same as 21 g > 19 n; and n < 1500), so a wrong band order, offset or sign would show as a difference. Seven checks; make_map.py refuses to run unless all seven passed (data/validation_log.json) on the very data it reads.
 1. Files: every Sentinel-2 file used (the 4 bands of the 20 pictures, B03 and B08 of the 117 pictures of the large picture, the scene classification of every candidate of the 20 months) has the SHA-256 and size of the film package's files.csv; the film package's own checks passed 7 of 7.
 2. The 20 pictures: for every month April 2025 to November 2026 the pick is recomputed (the scene classification read again by another route; the smallest cloud share in the 2 km square, then the day nearest to the 15th, then the scene name); the picked picture is clear (at most 2 % cloud, shadow or cirrus in the square).
 3. Water and areas: the water mask of each of the 20 pictures is recomputed with whole numbers and equals data/panels.npz pixel for pixel; the pixel counts equal the series (water_timeseries.csv) and the areas equal pixels x 100 m2.
 4. Outlines: the red line of each picture has as many pixel edges as 4 x water pixels - 2 x neighbouring water pairs (two ways of counting); the dry picture of April 2025 has none.
 5. The large picture: the counts of the 117 pictures from 13 May 2025 (and, per pixel, of the pictures that have a value there: three pictures have 3 or 4 single pixels without value) are recomputed with whole numbers and equal data/panels.npz; the areas that are water in at least 95 %, at least half, and at least once, and always, equal data/trend_log.json; every clear picture before 13 May has less than 0.01 km2 of water.
 6. Geometry: the window grid is EPSG:32638 with 10 m pixels, the square's corner is E 390,460 N 1,081,800, the true-colour squares of all 20 pictures equal a second read, and the middle of the pixels that are water in half of the pictures falls at the dam centre of the film (44.010 E, 9.776 N).
 7. The chart: the series used (122 clear pictures from April 2025) holds the 20 pictures with the same areas, dates increase, and the Agency page says that the dam was filled on 22 May 2025.
Writes data/validation_log.json."""
import csv, datetime as dt, hashlib, json, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent; DATA = ROOT / 'data'; K = ROOT.parent.parent / '27_new_tool' / 'Kalqoray_Dam_Package'; S2 = K / 'downloads' / 's2'
ENV = {'PATH': '/opt/homebrew/bin:/usr/bin:/bin', 'GDAL_PAM_ENABLED': 'NO'}; GT, GI, GX = (shutil.which(t, path=ENV['PATH']) for t in ('gdal_translate', 'gdalinfo', 'gdaltransform'))
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
X0, Y0, N = 306, 300, 200; ZX, ZY, ZN = 330, 330, 150; ZXC, ZYC = ZX - X0, ZY - Y0; MONTHS = [f'{y}-{m:02d}' for y, m in [(2025, k) for k in range(4, 13)] + [(2026, k) for k in range(1, 12)]]
LOG = {}; ok = lambda i, name, **kw: (LOG.__setitem__(str(i), {'name': name, **kw}), print(f'check {i} passed: {name}  {json.dumps(kw)[:230]}'))

series = list(csv.DictReader(open(K / 'data' / 'water_timeseries.csv', newline='', encoding='utf-8'))); used = [r for r in series if r['use'] == '1']; by_scene = {r['scene']: r for r in series}
picks = list(csv.DictReader(open(DATA / 'picks.csv', newline='', encoding='utf-8'))); log = json.loads((DATA / 'trend_log.json').read_text(encoding='utf-8')); Z = np.load(DATA / 'panels.npz')
fr = sorted((r for r in used if r['date'] >= '2025-05-13'), key=lambda r: r['date'])
files = {r['file']: r for r in csv.DictReader(open(S2 / 'files.csv', newline='', encoding='utf-8'))}

def png(name, win):                                                                                            # another route than prepare_trend.py: PNG, read with Pillow (16-bit and 8-bit PNG are exact)
    with tempfile.TemporaryDirectory() as td:
        o = Path(td) / 'a.png'; r = subprocess.run([GT, '-q', '-of', 'PNG', '-srcwin', *map(str, win), str(S2 / name), str(o)], capture_output=True, text=True, env=ENV); assert r.returncode == 0, r.stderr[:200]
        with Image.open(o) as im: return np.array(im)
def zone_mask():
    z = np.zeros((N, N), bool); z[ZYC:ZYC + ZN, ZXC:ZXC + ZN] = True; return z
ZONE = zone_mask()
def water_int(scene):                                                                                          # whole numbers only: NDWI > -0.05  <=>  21 g > 19 n; returns the water pixels of the zone and the pixels that have a value
    g = png(f'{scene}_B03.tif', (X0, Y0, N, N)).astype(np.int64); n = png(f'{scene}_B08.tif', (X0, Y0, N, N)).astype(np.int64); assert g.shape == (N, N), scene; valid = (g > 0) & (n > 0)
    return valid & (21 * g > 19 * n) & (n < 1500) & ZONE, valid

# ---- 1. files
cand = [r for r in used if r['date'][:7] in MONTHS]; need = set()
for r in picks: need |= {f"{r['scene']}_{b}.tif" for b in ('B03', 'B08', 'SCL', 'TCI')}
for r in fr: need |= {f"{r['scene']}_{b}.tif" for b in ('B03', 'B08')}
for r in cand: need.add(f"{r['scene']}_SCL.tif")
bad = [n for n in sorted(need) if n not in files or not (S2 / n).exists() or (S2 / n).stat().st_size != int(files[n]['bytes']) or sha(S2 / n) != files[n]['sha256']]; assert not bad, bad[:3]
film = json.loads((K / 'data' / 'validation_log.json').read_text(encoding='utf-8')); assert film['passed'] and film['checks_done'] == 7
ok(1, 'files', files_checked=len(need), series_rows=len(series), series_used=len(used), series_sha256=sha(K / 'data' / 'water_timeseries.csv'), film_package_checks=f"{film['checks_done']} of 7 passed")

# ---- 2. the 20 pictures
assert [r['month'] for r in picks] == MONTHS and len(picks) == 20; worst = 0.0; ties = 0
for r in picks:
    mo = r['month']; rows = []
    for c in cand:
        if c['date'][:7] != mo: continue
        s = png(f"{c['scene']}_SCL.tif", (X0 // 2, Y0 // 2, N // 2, N // 2)); share = float(np.isin(s, (3, 8, 9, 10)).sum()) / s.size; rows.append((round(share, 6), abs(int(c['date'][8:10]) - 15), c['scene']))
    assert rows and len(rows) == int(r['used_scenes_that_month']), (mo, len(rows)); best = min(rows); assert best[2] == r['scene'], (mo, best, r['scene']); assert abs(best[0] - float(r['cloud_share_in_the_2km_square'])) < 1e-9
    ties += sum(1 for x in rows if x[:2] == best[:2]) - 1; worst = max(worst, best[0]); assert best[0] <= 0.02 and by_scene[r['scene']]['use'] == '1' and by_scene[r['scene']]['date'] == r['date'] and r['date'][:7] == mo
ok(2, 'the pick of each month recomputed', months=20, largest_cloud_share_of_a_pick=worst, ties_beyond_the_tie_rules=ties)

# ---- 3. water and areas
WAT = Z['water']; assert WAT.shape == (20, N, N); counts_px = []
for k, r in enumerate(picks):
    w, valid = water_int(r['scene']); assert valid.all() and (w == WAT[k]).all(), (k + 1, int((w != WAT[k]).sum())); n = int(w.sum()); counts_px.append(n); s = by_scene[r['scene']]
    assert n == int(r['water_px_zone']) == int(s['water_px_zone']) and abs(float(r['water_km2_zone']) - round(n * 100 / 1e6, 4)) < 1e-12 and abs(float(s['water_km2_zone']) - n * 100 / 1e6) < 5e-5, (k + 1, n)
ok(3, 'water masks and areas by whole numbers equal the files and the series', pictures=20, water_pixels=counts_px, largest_difference_px=0)

# ---- 4. outlines
def edges_a(m): p = np.pad(m, 1); return int((p[1:-1, :-1] != p[1:-1, 1:]).sum() + (p[:-1, 1:-1] != p[1:, 1:-1]).sum())
def edges_b(m): return int(4 * m.sum() - 2 * ((m[:, :-1] & m[:, 1:]).sum() + (m[:-1, :] & m[1:, :]).sum()))
ea = [edges_a(WAT[k]) for k in range(20)]; eb = [edges_b(WAT[k]) for k in range(20)]; assert ea == eb and ea[0] == 0 and min(ea[1:]) > 100, (ea, eb)
ok(4, 'pixel edges of the red lines counted two ways', edges=ea)

# ---- 5. the large picture
n = len(fr); assert n == 117 and int(Z['n_pictures']) == n and fr[0]['date'] == '2025-05-13' and fr[0]['water_km2_zone'] != '0.0' and fr[-1]['date'] == log['pictures_since_first_water']['last'] == '2026-11-27'
counts = np.zeros((N, N), np.int64); vc = np.zeros((N, N), np.int64); nod = []
for r in fr:
    w, valid = water_int(r['scene']); counts += w; vc += valid
    if not valid.all(): nod.append((r['scene'], int((~valid).sum())))
assert (counts == Z['counts']).all() and (vc == Z['valid_counts']).all(), (int((counts != Z['counts']).sum()), int((vc != Z['valid_counts']).sum()))
assert nod == [(x['scene'], x['pixels_without_value_in_the_square']) for x in log['pictures_with_pixels_without_value']] and len(nod) <= 3 and vc.min() >= n - 3 and vc.max() == n and (counts <= vc).all() and (counts[~ZONE] == 0).all()
q = lambda m: round(int(m.sum()) * 100 / 1e6, 4); F = log['frequency']                                       # share of the pictures that have a value: >= 95 % is 20 c >= 19 v, >= half is 2 c >= v
stats = {'km2_ever_water': q(counts > 0), 'km2_always_water': q((counts == vc) & (counts > 0)), 'km2_at_least_95_pct': q(20 * counts >= 19 * vc), 'km2_at_least_50_pct': q(2 * counts >= vc), 'km2_between_1_and_94_pct': q((counts > 0) & (20 * counts < 19 * vc))}
assert all(abs(stats[k] - F[k]) < 1e-12 for k in stats), (stats, F); assert int((counts > 0).sum()) == F['pixels_ever_water'] and int(((counts == vc) & (counts > 0)).sum()) == F['pixels_always_water']
early = [r for r in used if '2025-04-01' <= r['date'] < '2025-05-13']; assert early and all(int(r['water_px_zone']) <= 100 for r in early), [(r['date'], r['water_px_zone']) for r in early if int(r['water_px_zone']) > 100]
ok(5, 'frequency counts by whole numbers equal the file', pictures=n, first=fr[0]['date'], last=fr[-1]['date'], pictures_with_single_pixels_without_value=nod, **stats, clear_pictures_before_13_May_2025=len(early))

# ---- 6. geometry
gt0 = None
for r in picks:
    info = json.loads(subprocess.run([GI, '-json', str(S2 / f"{r['scene']}_B03.tif")], capture_output=True, text=True, env=ENV, check=True).stdout); gt = info['geoTransform']; gt0 = gt0 or gt
    assert gt == gt0 and gt[0] == 387400 and gt[3] == 1084800 and gt[1] == 10 and gt[5] == -10 and info['size'] == [800, 800] and 'UTM zone 38N' in info['coordinateSystem']['wkt'], (r['scene'], gt)
assert log['crop']['corner_E_N_epsg32638'] == [gt0[0] + X0 * 10, gt0[3] + Y0 * -10] == [390460, 1081800] and log['crop']['size_m'] == 2000 and log['zone_px'] == [ZX, ZY, ZN]
TCI = Z['tci']; assert TCI.shape == (20, N, N, 3)
for k, r in enumerate(picks): a = png(f"{r['scene']}_TCI.tif", (X0, Y0, N, N)); assert a.shape == (N, N, 3) and (a == TCI[k]).all(), k + 1
ys, xs = np.nonzero(2 * counts >= vc); E = 390460 + (xs.mean() + 0.5) * 10; Nn = 1081800 - (ys.mean() + 0.5) * 10
o = subprocess.run([GX, '-s_srs', 'EPSG:32638', '-t_srs', 'EPSG:4326'], input=f'{E} {Nn}\n', capture_output=True, text=True, env=ENV, check=True).stdout.split(); a, b = float(o[0]), float(o[1]); lon, lat = (a, b) if a > 30 else (b, a)
assert abs(lon - 44.010) < 0.0006 and abs(lat - 9.776) < 0.0006, (lon, lat)
ok(6, 'geometry, true colour and dam centre', grid='EPSG:32638, 10 m, window 800 x 800 from E 387,400 N 1,084,800', square_corner_E_N=[390460, 1081800], tci_squares_equal=20, centre_of_half_pictures_lon_lat=[round(lon, 4), round(lat, 4)])

# ---- 7. the chart
ch = [r for r in used if r['date'] >= '2025-04-01']; d = [r['date'] for r in ch]; assert len(ch) == 122 and d == sorted(d) and len(set(d)) >= 121
for r in ch: assert abs(float(r['water_km2_zone']) - int(r['water_px_zone']) * 100 / 1e6) < 5e-5, r['scene']
sc = {r['scene']: r for r in ch}; assert all(r['scene'] in sc and abs(float(sc[r['scene']]['water_km2_zone']) - float(r['water_km2_zone'])) < 5e-5 for r in picks)
page = (K / 'downloads' / 'pages' / 'largest-dam-in-somaliland-kalqoray-reaches-full-capacity.html').read_text(encoding='utf-8', errors='replace'); assert 'May 22, 2025' in page and 'successful filling of the Kalqoray Dam' in page
ok(7, 'chart series and the Agency date', chart_points=len(ch), distinct_dates=len(set(d)), picks_in_series=20, agency_page_says='22 May 2025, successful filling')

out = {'checks_done': len(LOG), 'passed': len(LOG) == 7, 'checks': LOG, 'data_sha256': {n: sha(DATA / n) for n in ('panels.npz', 'picks.csv', 'trend_log.json')}, 'validated_utc': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}
(DATA / 'validation_log.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8'); print('ALL', len(LOG), 'CHECKS PASSED' if out['passed'] else 'NOT PASSED')
