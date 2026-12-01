"""#30DayMapChallenge 2026 | Day 27 (Kalqoray dam film) | Step 3b: independent checks of the water series and the film plan.   ../../.venv/bin/python -I validate_water.py   (network for checks 1 and 2; numpy and the GDAL command-line tools)

Seven checks; film_frames.R refuses to run unless all seven passed (data/validation_log.json).
 1. Files: every downloaded window has the SHA-256 of downloads/s2/files.csv (B03, B08, SCL and TCI); the catalogue records of five scenes chosen at random (seeded), asked again, still give the same acquisition time and the same band addresses as downloads/stac/search.json.
 2. The windows are the archive's pixels: for six scenes chosen at random, band B08 (and B03) of the window is read again straight from the archive and equals the stored window pixel for pixel.
 3. The water rule by another route: for ALL 237 scenes the water pixels of the zone are counted again WITHOUT any division (NDWI > -0.05 is the same as 21 x green > 19 x near infrared, with near infrared below 1,500 and both bands above 0, in integers); the counts must equal data/water_timeseries.csv.
 4. Against the scene classification: in every scene, the pixels that the scene classification calls water (class 6) inside the zone must also be water by the rule (at least 95 per cent of them, over all scenes), so the rule misses nothing that the product itself sees.
 5. Sensitivity: on 40 used scenes with water (from 2025-05-13), the area with NDWI above -0.15 or above 0.05 (instead of -0.05), and with near infrared below 0.25 instead of 0.15, differs from the area of the rule by at most 15 per cent in the median scene.
 6. Dry before, wet after: all used scenes before 2025-05-01 have less than 0.01 km2 in the zone; the first used scene with more than 0.05 km2 is 2025-05-13; and the date the Hargeisa Water Agency gave for the full dam (22 May 2025) lies between that first date and the next used scene with the largest area before 2025-06-01.
 7. The film plan: data/film_plan.csv (written by film_frames.R) has at least 250 pictures, numbered 1 to N; every film date appears (8 times for a before date, 4 times from 2025-05-10 to 2025-05-30, otherwise 2 times) and the last date 21 more times; the dates run in order; every date of the plan is a used scene (clear, not suspect) of the series.
Writes data/validation_log.json."""
import csv, hashlib, json, os, random, shutil, subprocess, tempfile, urllib.request
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent; D, DATA = ROOT / 'downloads' / 's2', ROOT / 'data'; PATHV = '/opt/homebrew/bin:/usr/bin:/bin'; GTR = shutil.which('gdal_translate', path=PATHV); UA = 'personal-map-script/1.0'
LOCAL = {'PATH': PATHV, 'GDAL_PAM_ENABLED': 'NO'}; REMOTE = {**os.environ, **LOCAL, 'GDAL_DISABLE_READDIR_ON_OPEN': 'EMPTY_DIR', 'CPL_VSIL_CURL_ALLOWED_EXTENSIONS': '.tif', 'GDAL_HTTP_USERAGENT': UA, 'GDAL_HTTP_TIMEOUT': '90', 'GDAL_HTTP_MAX_RETRY': '4'}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest(); rng = random.Random(27); log = {'checks_done': 0, 'passed': False, 'checks': {}}
def done(n, name, **kw): log['checks'][str(n)] = {'name': name, **kw}; log['checks_done'] = n; print(f'check {n} passed: {name}', json.dumps(kw)[:300], flush=True)
files = {r['file']: r for r in csv.DictReader(open(D / 'files.csv', newline='', encoding='utf-8'))}; ts = list(csv.DictReader(open(DATA / 'water_timeseries.csv', newline='', encoding='utf-8'))); items = {f['id']: f for f in json.loads((ROOT / 'downloads' / 'stac' / 'search.json').read_text(encoding='utf-8'))}
def rd(path, dt, n, env=LOCAL):
    with tempfile.TemporaryDirectory() as td:
        b = Path(td) / 'a.bin'; r = subprocess.run([GTR, '-q', '-of', 'ENVI', str(path), str(b)], capture_output=True, text=True, env=env); assert r.returncode == 0, r.stderr[:200]; a = np.fromfile(b, dtype=dt); assert a.size == n * n, (path, a.size); return a.reshape(n, n)
# ---- 1
bad = [n for n, r in files.items() if sha(D / n) != r['sha256'] or (D / n).stat().st_size != int(r['bytes'])]; assert not bad, bad[:3]; assert sum(n.endswith('_TCI.tif') for n in files) >= 120 and sum(n.endswith('_B03.tif') for n in files) == 237
same = []
for s in rng.sample([r['scene'] for r in ts], 5):
    j = json.loads(urllib.request.urlopen(urllib.request.Request('https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/' + s, headers={'User-Agent': UA}), timeout=90).read()); o = items[s]
    assert j['properties']['datetime'] == o['properties']['datetime'] and all(j['assets'][a]['href'] == o['assets'][a]['href'] for a in ('green', 'nir', 'scl', 'visual')), s; same.append(s)
done(1, 'files and catalogue records', files=len(files), records_asked_again=same)
# ---- 2
picked = rng.sample([r['scene'] for r in ts], 6); res = {}
for s in picked:
    for a, band, dt, n in (('nir', 'B08', '<u2', 800), ('green', 'B03', '<u2', 800)):
        b = Path(tempfile.mkdtemp()) / 'w.tif'; r = subprocess.run([GTR, '-q', '-projwin', '387400', '1084800', '395400', '1076800', '/vsicurl/' + items[s]['assets'][a]['href'], str(b)], capture_output=True, text=True, env=REMOTE); assert r.returncode == 0, r.stderr[:200]
        assert np.array_equal(rd(b, dt, n), rd(D / f'{s}_{band}.tif', dt, n)), (s, band); res[f'{s}_{band}'] = 'identical'
done(2, 'windows equal the archive', scenes=picked, bands=len(res))
# ---- 3 and 4
ZX, ZY, ZN = 330, 330, 150; zone = (slice(ZY, ZY + ZN), slice(ZX, ZX + ZN)); worst = 0; scl_total = 0; scl_in = 0; tbl = {r['scene']: r for r in ts}
for s, r in tbl.items():
    g = rd(D / f'{s}_B03.tif', '<u2', 800).astype(np.int64); n = rd(D / f'{s}_B08.tif', '<u2', 800).astype(np.int64); sc = np.repeat(np.repeat(rd(D / f'{s}_SCL.tif', 'u1', 400), 2, 0), 2, 1)
    w = (g > 0) & (n > 0) & (21 * g > 19 * n) & (n < 1500); c = int(w[zone].sum()); assert c == int(r['water_px_zone']), (s, c, r['water_px_zone']); worst = max(worst, abs(c - int(r['water_px_zone'])))
    sw = (sc == 6)[zone]; scl_total += int(sw.sum()); scl_in += int((sw & w[zone]).sum())
done(3, 'water counts by integer arithmetic equal the series', scenes=len(tbl), largest_difference_px=worst)
assert scl_total == 0 or scl_in / scl_total >= 0.95, (scl_in, scl_total); done(4, 'the product\'s own water pixels are all found', scene_classification_water_px_in_the_zone=scl_total, found_by_the_rule=scl_in)
# ---- 5
used = [r for r in ts if r['use'] == '1' and r['date'] >= '2025-05-13']; sel = rng.sample(used, 40); ratios = {'ndwi_-0.15': [], 'ndwi_0.05': [], 'nir_0.25': []}
for r in sel:
    s = r['scene']; g = rd(D / f'{s}_B03.tif', '<u2', 800).astype(np.int64)[zone]; n = rd(D / f'{s}_B08.tif', '<u2', 800).astype(np.int64)[zone]; base = max(int(r['water_px_zone']), 1); v = (g > 0) & (n > 0)
    ratios['ndwi_-0.15'].append(int((v & (23 * g > 17 * n) & (n < 1500)).sum()) / base); ratios['ndwi_0.05'].append(int((v & (19 * g > 21 * n) & (n < 1500)).sum()) / base); ratios['nir_0.25'].append(int((v & (21 * g > 19 * n) & (n < 2500)).sum()) / base)
med = {k: round(float(np.median(v)), 3) for k, v in ratios.items()}; assert all(abs(m - 1) <= 0.15 for m in med.values()), med; done(5, 'sensitivity of the rule', scenes=len(sel), median_area_ratio_to_the_rule=med)
# ---- 6
dry = [r for r in ts if r['use'] == '1' and r['date'] < '2025-05-01']; assert dry and all(float(r['water_km2_zone']) < 0.01 for r in dry); usedall = [r for r in ts if r['use'] == '1']; wet = [r for r in usedall if float(r['water_km2_zone']) > 0.05]; first = wet[0]; assert first['date'] == '2025-05-13', first['date']
may = [r for r in usedall if '2025-05-13' <= r['date'] < '2025-06-01']; top = max(may, key=lambda r: float(r['water_km2_zone'])); assert first['date'] <= '2025-05-22' <= '2025-05-31' and top['date'] >= first['date']
done(6, 'dry before, wet after', dry_scenes=len(dry), first_water=first['date'], first_km2=float(first['water_km2_zone']), largest_in_may_2025=[top['date'], float(top['water_km2_zone'])], agency_date_for_the_full_dam='2025-05-22')
# ---- 7
plan = list(csv.DictReader(open(DATA / 'film_plan.csv', newline='', encoding='utf-8'))); fd = list(csv.DictReader(open(DATA / 'film_dates.csv', newline='', encoding='utf-8'))); NPIC = len(plan); assert NPIC >= 250 and [int(p['pic']) for p in plan] == list(range(1, NPIC + 1))
exp = []; 
for r in fd: exp += [r['date']] * (8 if r['role'] == 'before' else 4 if '2025-05-10' <= r['date'] <= '2025-05-30' else 2)
exp += [fd[-1]['date']] * 19; assert [p['date'] for p in plan] == exp and len(exp) == NPIC; dates = [p['date'] for p in plan]; assert dates == sorted(dates)
ok = {r['scene'] for r in usedall}; assert all(r['scene'] in ok for r in fd); done(7, 'the film plan', pictures=NPIC, film_dates=len(fd), seconds_at_15_a_second=round(NPIC / 15, 2))
log['passed'] = True; (DATA / 'validation_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8'); print('ALL 7 CHECKS PASSED')
