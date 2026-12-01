"""#30DayMapChallenge 2026 | Day 27 (Kalqoray dam film) | Step 2: read a small window of every Sentinel-2 scene of scenes.csv (cloud over the scene 40 per cent or less) from the open archive.   python3 -I fetch_s2_windows.py [green nir scl visual]   (network; GDAL command-line tools)

The window: easting 387,400 to 395,400, northing 1,076,800 to 1,084,800 (EPSG:32638, UTM zone 38N): 8 x 8 km around the dam, 800 x 800 pixels of 10 m (400 x 400 of 20 m for the scene classification); its edges are on the grid of tile 38PLR.
Assets (all in the open bucket sentinel-cogs, Level-2A, cloud-optimised GeoTIFF, no login): green = B03, nir = B08 (10 m, reflectance x 10,000, 0 = no data), scl = scene classification (20 m), visual = TCI true colour (8-bit RGB, 10 m).
Default: green nir scl. Pass `visual` to also read the true-colour window (only for the scenes named in data/film_dates.csv and the suspect scenes of data/water_timeseries.csv if those files exist, otherwise for all).
Writes downloads/s2/<scene>_<asset>.tif (copied window, DEFLATE) and files.csv (name, bytes, SHA-256, address, time). Client name personal-map-script/1.0; four reads at a time."""
import csv, hashlib, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parent; OUT = ROOT / 'downloads' / 's2'; OUT.mkdir(parents=True, exist_ok=True); UA = 'personal-map-script/1.0'
ENV = {**os.environ, 'PATH': '/opt/homebrew/bin:/usr/bin:/bin', 'GDAL_DISABLE_READDIR_ON_OPEN': 'EMPTY_DIR', 'CPL_VSIL_CURL_ALLOWED_EXTENSIONS': '.tif', 'GDAL_HTTP_USERAGENT': UA, 'GDAL_HTTP_TIMEOUT': '90', 'GDAL_HTTP_MAX_RETRY': '4', 'GDAL_HTTP_RETRY_DELAY': '3', 'GDAL_PAM_ENABLED': 'NO'}
WIN = ['387400', '1084800', '395400', '1076800']                     # ulx uly lrx lry
assets = sys.argv[1:] or ['green', 'nir', 'scl']; ext = {'green': 'B03', 'nir': 'B08', 'scl': 'SCL', 'visual': 'TCI'}
items = {f['id']: f for f in json.loads((ROOT / 'downloads' / 'stac' / 'search.json').read_text(encoding='utf-8'))}
scenes = [r['id'] for r in csv.DictReader(open(ROOT / 'downloads' / 'stac' / 'scenes.csv', newline='', encoding='utf-8')) if float(r['cloud_cover']) <= 40]
fd = ROOT / 'data' / 'film_dates.csv'
if 'visual' in assets and fd.exists(): keep = {r['scene'] for r in csv.DictReader(open(fd, newline='', encoding='utf-8'))} | {r['scene'] for r in csv.DictReader(open(ROOT / 'data' / 'water_timeseries.csv', newline='', encoding='utf-8')) if r['suspect'] == '1'}                # the film dates and the suspect scenes (to look at them)
else: keep = None
jobs = [(s, a) for s in scenes for a in assets if (a != 'visual' or keep is None or s in keep)]
def get(job):
    s, a = job; href = items[s]['assets'][a]['href']; dest = OUT / f'{s}_{ext[a]}.tif'
    if dest.exists() and dest.stat().st_size > 0: return job, None
    tmp = dest.with_suffix('.part.tif'); r = subprocess.run(['gdal_translate', '-q', '-projwin', *WIN, '-co', 'COMPRESS=DEFLATE', '-co', 'TILED=YES', '/vsicurl/' + href, str(tmp)], capture_output=True, text=True, env=ENV)
    if r.returncode != 0: return job, r.stderr[-200:]
    tmp.rename(dest); return job, None
fail = []; n = 0
with ThreadPoolExecutor(4) as ex:
    for job, err in ex.map(get, jobs):
        n += 1
        if err: fail.append((job, err)); print('FAIL', job, err[:100], flush=True)
        elif n % 25 == 0: print(n, 'of', len(jobs), flush=True)
rows = []
for s, a in jobs:
    d = OUT / f'{s}_{ext[a]}.tif'
    if d.exists(): rows.append([d.name, d.stat().st_size, hashlib.sha256(d.read_bytes()).hexdigest(), items[s]['assets'][a]['href'], datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')])
old = []
if (OUT / 'files.csv').exists(): old = [r for r in csv.reader(open(OUT / 'files.csv', newline='', encoding='utf-8'))][1:]; names = {r[0] for r in rows}; old = [r for r in old if r[0] not in names]
with open(OUT / 'files.csv', 'w', newline='', encoding='utf-8') as fh: w = csv.writer(fh, lineterminator='\n'); w.writerow(['file', 'bytes', 'sha256', 'source', 'checked_utc']); w.writerows(old + rows)
print('done:', len(jobs), 'reads;', len(fail), 'failed;', len(rows), 'files')
