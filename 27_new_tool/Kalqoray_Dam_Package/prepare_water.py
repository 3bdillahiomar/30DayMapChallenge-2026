"""#30DayMapChallenge 2026 | Day 27 (Kalqoray dam film) | Step 3: the water of the dam in every Sentinel-2 scene, and the dates of the film.   ../../.venv/bin/python -I prepare_water.py   (no network; numpy, matplotlib and the GDAL command-line tools)

Reads downloads/s2/<scene>_B03.tif, _B08.tif, _SCL.tif (SHA-256 asserted against files.csv) for the 237 scenes of downloads/stac/scenes.csv with 40 per cent cloud or less over the whole scene.
For every scene, in the 8 x 8 km window (800 x 800 pixels of 10 m):
  water  = valid pixel (B03 and B08 not 0) whose near-infrared reflectance is below 0.15 (dry ground in the zone is 0.35 or more) and whose NDWI = (green - near infrared) / (green + near infrared) is above -0.05. (The scene classification's own water class is NOT used: on 6 January 2026 it marks 16 pixels where this rule finds 2,000 or more, all one pond.
           A first rule, NDWI above 0.1, missed the reservoir on three dates in July-August 2026 when its water was olive green: the near infrared stays dark, 0.10 to 0.11, but NDWI falls to 0.05-0.12, so the NDWI limit was lowered to -0.05 and the near-infrared limit does the work.)
  zone   = a square of 150 x 150 pixels (1.5 km) round the reservoir, x 330-479, y 330-479 of the window; the water area counted for the dam is the water in the zone.
  cloud  = share of the zone that the scene classification calls cloud shadow, cloud (medium, high) or thin cirrus (classes 3, 8, 9, 10).
  clear  = cloud in the zone of 5 per cent or less and every pixel of the zone valid (at least 99 per cent).
  suspect = a clear scene whose water area is below 0.75 times the smaller of its two neighbouring clear scenes, when both are above 0.05 km2 (a dip that the real water does not make in a few days: haze, dust, a missed cloud or shadow; the dates and the pictures of these scenes are listed in the README).
Film dates = clear, not suspect, from 2025-04-01, plus two dry "before" dates (the clear scenes nearest to 2024-09-15 and 2025-03-15).
Writes data/water_timeseries.csv (every scene), data/water_frequency.npy (share of clear scenes in which each pixel is water, 0-255), data/film_dates.csv, data/prepare_log.json."""
import csv, hashlib, json, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent; D, DATA = ROOT / 'downloads' / 's2', ROOT / 'data'; DATA.mkdir(exist_ok=True)
ENV = {'PATH': '/opt/homebrew/bin:/usr/bin:/bin', 'GDAL_PAM_ENABLED': 'NO'}; GTR = shutil.which('gdal_translate', path=ENV['PATH']); sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
NDWI_T, NIR_MAX, ZX, ZY, ZN, PIX = -0.05, 1500, 330, 330, 150, 100.0
files = {r['file']: r['sha256'] for r in csv.DictReader(open(D / 'files.csv', newline='', encoding='utf-8'))}
sc = [r for r in csv.DictReader(open(ROOT / 'downloads' / 'stac' / 'scenes.csv', newline='', encoding='utf-8')) if float(r['cloud_cover']) <= 40]
def rd(name, dt, n):
    assert sha(D / name) == files[name], name
    with tempfile.TemporaryDirectory() as td:
        b = Path(td) / 'a.bin'; r = subprocess.run([GTR, '-q', '-of', 'ENVI', str(D / name), str(b)], capture_output=True, text=True, env=ENV); assert r.returncode == 0, r.stderr[:200]
        a = np.fromfile(b, dtype=dt); assert a.size == n * n, (name, a.size); return a.reshape(n, n)
rows = []; freq = np.zeros((800, 800), np.int32); nclear = 0; zone = (slice(ZY, ZY + ZN), slice(ZX, ZX + ZN))
for r in sc:
    i = r['id']; g = rd(f'{i}_B03.tif', '<u2', 800).astype(np.float64); n = rd(f'{i}_B08.tif', '<u2', 800).astype(np.float64); s = np.repeat(np.repeat(rd(f'{i}_SCL.tif', 'u1', 400), 2, 0), 2, 1)
    valid = (g > 0) & (n > 0); ndwi = (g - n) / np.maximum(g + n, 1); water = valid & (ndwi > NDWI_T) & (n < NIR_MAX); cl = np.isin(s, (3, 8, 9, 10))
    cz = float(cl[zone].mean()); vz = float(valid[zone].mean()); clear = cz <= 0.05 and vz >= 0.99
    if clear: freq += water; nclear += 1
    rows.append({'scene': i, 'date': r['datetime'][:10], 'time_utc': r['datetime'][11:19], 'platform': r['platform'], 'scene_cloud_pct': float(r['cloud_cover']), 'zone_cloud_share': round(cz, 4), 'zone_valid_share': round(vz, 4), 'water_px_zone': int(water[zone].sum()), 'water_km2_zone': round(float(water[zone].sum()) * PIX / 1e6, 4), 'water_km2_window': round(float(water.sum()) * PIX / 1e6, 4), 'clear': int(clear)})
rows.sort(key=lambda r: r['scene'].split('_')[2] + r['scene'])                                                      # by date
cidx = [k for k, r in enumerate(rows) if r['clear']]
for r in rows: r['suspect'] = 0
for j, k in enumerate(cidx):
    prev = rows[cidx[j - 1]]['water_km2_zone'] if j > 0 else None; nxt = rows[cidx[j + 1]]['water_km2_zone'] if j + 1 < len(cidx) else None; nb = [v for v in (prev, nxt) if v is not None]
    if len(nb) == 2 and min(nb) > 0.05 and rows[k]['water_km2_zone'] < 0.75 * min(nb): rows[k]['suspect'] = 1
for r in rows: r['use'] = int(r['clear'] and not r['suspect'])
with open(DATA / 'water_timeseries.csv', 'w', newline='', encoding='utf-8') as fh: w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(rows)
np.save(DATA / 'water_frequency.npy', np.round(255 * freq / max(nclear, 1)).astype(np.uint8))
used = [r for r in rows if r['use']]; before = [min((r for r in used if r['date'] < '2025-04-01'), key=lambda r: abs((np.datetime64(r['date']) - np.datetime64(d)).astype(int))) for d in ('2024-09-15', '2025-03-15')]
film = before + [r for r in used if r['date'] >= '2025-04-01']
with open(DATA / 'film_dates.csv', 'w', newline='', encoding='utf-8') as fh: w = csv.writer(fh, lineterminator='\n'); w.writerow(['scene', 'date', 'water_km2_zone', 'role']); [w.writerow([r['scene'], r['date'], r['water_km2_zone'], 'before' if r in before else 'film']) for r in film]
wet = used and [r for r in used if r['water_km2_zone'] > 0.05]; first = wet[0]; mx = max(used, key=lambda r: r['water_km2_zone'])
log = {'scenes_read': len(rows), 'clear': len(cidx), 'suspect': sum(r['suspect'] for r in rows), 'used': len(used), 'film_dates': len(film), 'thresholds': {'ndwi_above': NDWI_T, 'nir_reflectance_x10000_below': NIR_MAX}, 'zone_px': [ZX, ZY, ZN], 'first_used_scene_with_water': {'date': first['date'], 'km2': first['water_km2_zone']}, 'last_used_dry_scene_before': max((r for r in used if r['water_km2_zone'] <= 0.05 and r['date'] < first['date']), key=lambda r: r['date'])['date'],
       'largest_used': {'date': mx['date'], 'km2': mx['water_km2_zone']}, 'smallest_used_after_first_water': min((r['water_km2_zone'], r['date']) for r in used if r['date'] >= first['date']),
       'suspect_dates': [(r['date'], r['water_km2_zone']) for r in rows if r['suspect']], 'cloudy_dates_not_used': sum(1 for r in rows if not r['clear']), 'frequency_pixels_ge_half': int((np.load(DATA / 'water_frequency.npy') >= 128).sum())}
(DATA / 'prepare_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8'); print(json.dumps(log, indent=1))
