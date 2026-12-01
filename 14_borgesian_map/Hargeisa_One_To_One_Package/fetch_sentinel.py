"""Day 14, Hargeisa down to one to one: fetch the Sentinel-2 background. The ONLY script of this package that uses the network.

Run from anywhere:   python -I fetch_sentinel.py        (refuses to run if the download folders already exist, so saved files are never replaced)

Source: Sentinel-2 L2A true-colour images (TCI, 10 m, 8-bit) as cloud-optimised GeoTIFFs in the public "sentinel-cogs" bucket on AWS, found through the Earth Search catalogue
(https://earth-search.aws.element84.com/v1, collection sentinel-2-l2a). Four tiles of one pass on 2 November 2026 (Sentinel-2C): 38PLR, which holds Hargeisa, 38PMR to its east and 38PLS and 38PMS to the north.
The catalogue gives them 0.000%, 0.098%, 0.091% and 1.114% cloud. (28 October was tried first, but the north-west tile is not in the catalogue for that pass.) Nothing is logged in and no personal detail is sent; the client name is "personal-map-script/1.0".

What is saved (each in its own new folder under downloads/sentinel2/):
  S2C_38PLR_20261102_window10m/TCI_window_10m.tif   the native 10 m pixels of a 10.01 km square around the corner (gdal_translate -projwin on the pixel lattice: no resampling)
  S2C_20261102_mosaic40m/TCI_40m.tif                a 92 km square at 40 m, all four tiles, averaged from the 10 m pixels (gdalwarp -r average), for the 1:1,000,000 view
  the catalogue records (item_*.json) and the commands used (request.txt) beside them.
Only these windows are fetched, not the whole 110 km tiles. Whoever runs this later gets whatever the bucket serves then; prepare_sentinel.py asserts the SHA-256 of the files it was built from.
"""
import json, shutil, subprocess, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DL = ROOT / 'downloads' / 'sentinel2'
CX, CY = 397303.5, 1057562.3                                                                        # the corner, UTM 38N (from data/prepare_log.json)
log = json.loads((ROOT / 'data' / 'prepare_log.json').read_text(encoding='utf-8')); assert log['corner']['utm_e_n'] == [CX, CY]
ITEMS = ['S2C_38PLR_20261102_0_L2A', 'S2C_38PMR_20261102_0_L2A', 'S2C_38PLS_20261102_0_L2A', 'S2C_38PMS_20261102_0_L2A']   # the first holds the corner
API = 'https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/'
UA = 'personal-map-script/1.0'
env = {'PATH': '/opt/homebrew/bin:/usr/bin:/bin', 'GDAL_PAM_ENABLED': 'NO', 'GDAL_DISABLE_READDIR_ON_OPEN': 'EMPTY_DIR', 'CPL_VSIL_CURL_ALLOWED_EXTENSIONS': '.tif', 'GDAL_HTTP_USERAGENT': UA,
       'GDAL_HTTP_MAX_RETRY': '3', 'GDAL_HTTP_RETRY_DELAY': '2'}
A, B = DL / 'S2C_38PLR_20261102_window10m', DL / 'S2C_20261102_mosaic40m'
if A.exists() or B.exists():
    sys.exit('the download folders already exist; nothing fetched')
A.mkdir(parents=True); B.mkdir(parents=True)
href = {}
for it in ITEMS:
    with urllib.request.urlopen(urllib.request.Request(API + it, headers={'User-Agent': UA}), timeout=60) as r:
        rec = json.loads(r.read().decode('utf-8'))
    href[it] = rec['assets']['visual']['href']
    keep = {'id': rec['id'], 'datetime': rec['properties']['datetime'], 'platform': rec['properties'].get('platform'), 'grid_code': rec['properties'].get('grid:code'), 'cloud_cover_pct': rec['properties'].get('eo:cloud_cover'),
            'nodata_pixel_pct': rec['properties'].get('s2:nodata_pixel_percentage'), 'processing_baseline': rec['properties'].get('s2:processing_baseline'), 'product_uri': rec['properties'].get('s2:product_uri'),
            'visual_href': href[it], 'catalogue_record': API + it}
    for f in (A, B) if it == ITEMS[0] else (B,):
        (f / f'item_{it}.json').write_text(json.dumps(keep, indent=1) + '\n', encoding='utf-8')
vs = lambda u: '/vsicurl/' + u
def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env); assert r.returncode == 0, (cmd[:2], r.stderr[:500])
snap = lambda v, s: round(v / s) * s
ax0, ay1 = snap(CX - 5000, 10), snap(CY + 5000, 10) + 10                                            # the 10 m lattice; the window is 1,001 pixels each way with the corner near its middle
c1 = [shutil.which('gdal_translate', path=env['PATH']), '-q', '-projwin', str(ax0), str(ay1), str(ax0 + 10010), str(ay1 - 10010), '-of', 'GTiff', '-co', 'COMPRESS=DEFLATE', vs(href[ITEMS[0]]), str(A / 'TCI_window_10m.tif')]
bx0, by0 = snap(CX - 46000, 40), snap(CY - 46000, 40)
c2 = [shutil.which('gdalwarp', path=env['PATH']), '-q', '-te', str(bx0), str(by0), str(bx0 + 92000), str(by0 + 92000), '-tr', '40', '40', '-r', 'average', '-srcnodata', '0 0 0', '-dstnodata', '0 0 0', '-of', 'GTiff', '-co', 'COMPRESS=DEFLATE',
      vs(href[ITEMS[3]]), vs(href[ITEMS[2]]), vs(href[ITEMS[1]]), vs(href[ITEMS[0]]), str(B / 'TCI_40m.tif')]            # later files are laid over earlier ones: the tile with the corner goes last
run(c1); (A / 'request.txt').write_text(' '.join(c1[:1] + c1[1:]) + '\n', encoding='utf-8')
run(c2); (B / 'request.txt').write_text(' '.join(c2) + '\n', encoding='utf-8')
for f in (A / 'TCI_window_10m.tif', B / 'TCI_40m.tif'):
    print(f.relative_to(ROOT), f.stat().st_size, 'bytes')
