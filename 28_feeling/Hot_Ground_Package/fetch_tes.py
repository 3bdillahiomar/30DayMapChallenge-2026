"""#30DayMapChallenge 2026 | Day 28: Feeling | How hot the ground gets in East Africa. Step 1b: fetch the same twelve months of a SECOND NASA layer, for the comparison in validate_lst.py.   python3 -I fetch_tes.py   (network; 13 requests, no login)

Layer MODIS_Aqua_L3_Land_Surface_Temp_Monthly_CMG_Day_TES of NASA GIBS: the same instrument and satellite, but the temperature is worked out by another method (product MYD21C3, the "TES" method) than the layer of the map (product MYD11C3, the "split-window" method).
Same box, same grid, same colour map as fetch_lst.py (read from downloads/gibs_lst/grid.json). Writes downloads/gibs_tes/tes_2025-MM.png, layer.json and files.csv.
"""
import csv, hashlib, json, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parent; OUT = ROOT / 'downloads' / 'gibs_tes'; OUT.mkdir(parents=True, exist_ok=True)
LAYER = 'MODIS_Aqua_L3_Land_Surface_Temp_Monthly_CMG_Day_TES'; UA = 'personal-map-script/1.0'
G = json.loads((ROOT / 'downloads' / 'gibs_lst' / 'grid.json').read_text(encoding='utf-8')); BW, BS, BE, BN = G['box_west_south_east_north']; WIDTH, HEIGHT = G['width'], G['height']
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
save('layer.json', f'https://gibs.earthdata.nasa.gov/layer-metadata/v1.0/{LAYER}.json')
for m in range(1, 13):
    save(f'tes_2025-{m:02d}.png', f'https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1&LAYERS={LAYER}&SRS=EPSG:4326&BBOX={BW!r},{BS!r},{BE!r},{BN!r}&WIDTH={WIDTH}&HEIGHT={HEIGHT}&FORMAT=image/png&TIME=2025-{m:02d}-01&STYLES=')
with open(OUT / 'files.csv', 'w', newline='', encoding='utf-8') as fh: w = csv.writer(fh, lineterminator='\n'); w.writerow(['file', 'bytes', 'sha256', 'source', 'checked_utc']); w.writerows(rows)
print('done', len(rows), 'files')
