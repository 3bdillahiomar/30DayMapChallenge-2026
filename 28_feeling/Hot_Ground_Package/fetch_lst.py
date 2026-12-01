"""#30DayMapChallenge 2026 | Day 28: Feeling | How hot the ground gets in East Africa. Step 1: fetch twelve monthly pictures of daytime land surface temperature from NASA GIBS.   python3 -I fetch_lst.py   (network; 14 requests, no login)

Layer MODIS_Aqua_L3_Land_Surface_Temp_Monthly_Day of NASA's Global Imagery Browse Services (GIBS): the monthly mean daytime temperature of the land surface seen by the MODIS instrument on the Aqua satellite, served as pictures on the "2km" grid of GIBS
(0.017578125 degrees a pixel, edges at multiples of it from 180 W and 90 N). Each of the 251 colours stands for a temperature step of 0.6 K (200 K to 350 K); the colour map says which (downloads/gibs_lst/colormap.xml).
The box asked for is the frame of the East Africa maps (23 to 52 E, 12.5 S to 18.8 N) grown outward to the grid, one picture pixel for one grid pixel, so that the stored colours come back untouched (validate_lst.py compares with the tiles).
Months: January to December 2025. Request: https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1&LAYERS=<layer>&SRS=EPSG:4326&BBOX=..&WIDTH=..&HEIGHT=..&FORMAT=image/png&TIME=YYYY-MM-01&STYLES=
Writes downloads/gibs_lst/lst_2025-MM.png, colormap.xml, layer.json (the service's own description of the layer), files.csv (bytes, sha256, address, time) and grid.json (the box and size asked for).
"""
import csv, hashlib, json, math, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parent; OUT = ROOT / 'downloads' / 'gibs_lst'; OUT.mkdir(parents=True, exist_ok=True)
LAYER = 'MODIS_Aqua_L3_Land_Surface_Temp_Monthly_Day'; UA = 'personal-map-script/1.0'; RES = 0.017578125
W, S, E, N = 23.0, -12.5, 52.0, 18.8
c0, c1 = math.floor((W + 180) / RES), math.ceil((E + 180) / RES); r0, r1 = math.floor((90 - N) / RES), math.ceil((90 - S) / RES)
BW, BE, BN, BS = -180 + c0 * RES, -180 + c1 * RES, 90 - r0 * RES, 90 - r1 * RES; WIDTH, HEIGHT = c1 - c0, r1 - r0
def get(url):
    for k in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=120) as r: return r.read()
        except Exception as e: print('  retry', k + 1, repr(e)[:80], flush=True); time.sleep(5 * 2 ** k)
    raise SystemExit('gave up on ' + url)
rows = []
def save(name, url):
    p = OUT / name
    if not p.exists(): p.write_bytes(get(url)); time.sleep(1)
    rows.append([name, p.stat().st_size, hashlib.sha256(p.read_bytes()).hexdigest(), url, datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')]); print(name, p.stat().st_size, flush=True)
save('colormap.xml', 'https://gibs.earthdata.nasa.gov/colormaps/v1.3/MODIS_Land_Surface_Temp.xml')
save('layer.json', f'https://gibs.earthdata.nasa.gov/layer-metadata/v1.0/{LAYER}.json')
for m in range(1, 13):
    url = (f'https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1&LAYERS={LAYER}&SRS=EPSG:4326&BBOX={BW!r},{BS!r},{BE!r},{BN!r}&WIDTH={WIDTH}&HEIGHT={HEIGHT}&FORMAT=image/png&TIME=2025-{m:02d}-01&STYLES=')
    save(f'lst_2025-{m:02d}.png', url)
(OUT / 'grid.json').write_text(json.dumps({'layer': LAYER, 'degrees_per_pixel': RES, 'box_west_south_east_north': [BW, BS, BE, BN], 'width': WIDTH, 'height': HEIGHT, 'first_column': c0, 'first_row': r0, 'frame': [W, S, E, N]}, indent=1) + '\n', encoding='utf-8')
with open(OUT / 'files.csv', 'w', newline='', encoding='utf-8') as fh: w = csv.writer(fh, lineterminator='\n'); w.writerow(['file', 'bytes', 'sha256', 'source', 'checked_utc']); w.writerows(rows)
print('done', len(rows), 'files;', WIDTH, 'x', HEIGHT, 'pixels')
