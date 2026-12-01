"""#30DayMapChallenge 2026 | Day 29: Raster | How green the land was after the rains. Step 1: read four Sentinel-2 scenes of tile 38PLR from the open archive.   python3 -I fetch_s2.py   (network; about 1 GB is read, about 150 MB is kept)

Tile 38PLR of the Sentinel-2 grid is a square of 109.8 km in UTM zone 38N (EPSG:32638): easting 300,000 to 409,800, northing 990,240 to 1,100,040; Borama is at its west edge, Hargeisa at its east edge.
No single pass covers the whole tile, but on some days two satellites pass ten minutes apart and together do. Two such days are used:
  10 June 2026 (after the Gu rains):   S2B_38PLR_20260610_0_L2A (89 per cent of the tile) and S2A_38PLR_20260610_1_L2A (the western third)
  11 January 2026 (dry season):        S2B_38PLR_20260111_0_L2A and S2A_38PLR_20260111_1_L2A
Source: the Earth Search catalogue (https://earth-search.aws.element84.com/v1, collection sentinel-2-l2a) and its files in the open bucket sentinel-cogs (Level-2A surface reflectance, cloud-optimised GeoTIFF; no login).
For every scene: the catalogue record is saved; band B04 (red) and B08 (near infrared), 10 m, are read in full and averaged to 30 m (gdalwarp -ovr NONE -r average on the tile's own grid, so every 30 m cell is the mean of its nine 10 m pixels; value 0 = no data is left out). -ovr NONE matters: without it gdalwarp reads the 20 m overview stored in the file and the result is not the mean of the 10 m pixels (validate_ndvi.py found that in the first run);
the scene classification (SCL, 20 m: cloud, shadow, water ...) is copied as it is. Reflectance = number / 10,000 (the catalogue says the offset of processing baseline 04.00 and later is already applied: earthsearch:boa_offset_applied).
Writes downloads/sentinel2/<scene>.json, <scene>_B04_30m.tif, <scene>_B08_30m.tif, <scene>_SCL_20m.tif and files.csv (name, bytes, sha256, source address, time).
"""
import csv, hashlib, json, os, subprocess, urllib.request
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parent; OUT = ROOT / 'downloads' / 'sentinel2'; OUT.mkdir(parents=True, exist_ok=True)
SCENES = ['S2B_38PLR_20260610_0_L2A', 'S2A_38PLR_20260610_1_L2A', 'S2B_38PLR_20260111_0_L2A', 'S2A_38PLR_20260111_1_L2A']
API = 'https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/'; UA = 'personal-map-script/1.0'
TE = ['300000', '990240', '409800', '1100040']
REMOTE = {**os.environ, 'PATH': '/opt/homebrew/bin:/usr/bin:/bin', 'GDAL_DISABLE_READDIR_ON_OPEN': 'EMPTY_DIR', 'CPL_VSIL_CURL_ALLOWED_EXTENSIONS': '.tif', 'GDAL_HTTP_USERAGENT': UA, 'GDAL_HTTP_TIMEOUT': '120', 'GDAL_HTTP_MAX_RETRY': '4', 'GDAL_HTTP_RETRY_DELAY': '3', 'GDAL_PAM_ENABLED': 'NO'}
def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, env=REMOTE); assert r.returncode == 0, (cmd[:3], r.stderr[-400:])
rows = []
for s in SCENES:
    jp = OUT / f'{s}.json'
    if not jp.exists():
        with urllib.request.urlopen(urllib.request.Request(API + s, headers={'User-Agent': UA}), timeout=90) as r: jp.write_bytes(r.read())
    it = json.loads(jp.read_bytes()); a = it['assets']; assert it['properties'].get('earthsearch:boa_offset_applied') is True, s
    for band, key in (('B04', 'red'), ('B08', 'nir')):
        dest = OUT / f'{s}_{band}_30m.tif'; href = a[key]['href']
        if not dest.exists():
            run(['gdalwarp', '-q', '-overwrite', '-ovr', 'NONE', '-r', 'average', '-tr', '30', '30', '-te', *TE, '-srcnodata', '0', '-dstnodata', '0', '-ot', 'UInt16', '-co', 'COMPRESS=DEFLATE', '-co', 'PREDICTOR=2', '-co', 'TILED=YES', '-wm', '1500', '/vsicurl/' + href, str(dest)])
        rows.append([dest.name, dest.stat().st_size, hashlib.sha256(dest.read_bytes()).hexdigest(), href, datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')]); print(dest.name, dest.stat().st_size, flush=True)
    dest = OUT / f'{s}_SCL_20m.tif'; href = a['scl']['href']
    if not dest.exists(): run(['gdal_translate', '-q', '-co', 'COMPRESS=DEFLATE', '-co', 'TILED=YES', '/vsicurl/' + href, str(dest)])
    rows.append([dest.name, dest.stat().st_size, hashlib.sha256(dest.read_bytes()).hexdigest(), href, datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')]); print(dest.name, dest.stat().st_size, flush=True)
    rows.append([jp.name, jp.stat().st_size, hashlib.sha256(jp.read_bytes()).hexdigest(), API + s, datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')])
with open(OUT / 'files.csv', 'w', newline='', encoding='utf-8') as fh: w = csv.writer(fh, lineterminator='\n'); w.writerow(['file', 'bytes', 'sha256', 'source', 'checked_utc']); w.writerows(rows)
print('done:', len(rows), 'files')
