"""#30DayMapChallenge 2026 | Day 27 (extra films for two areas of Somaliland) | Step 1c: Copernicus GLO-30 elevation tiles (1 x 1 degree, 30 m).   python3 -I fetch_dem.py N10_E047 [N09_E044 ...]   (network; plain Python)

Tiles come from the open bucket https://copernicus-dem-30m.s3.amazonaws.com/ (no login). Writes downloads/copernicus_dem/<name>.tif and appends to tiles.csv (bytes, SHA-256, address, time, Last-Modified).
Credit: produced using Copernicus WorldDEM-30 (c) DLR e.V. 2010-2014 and (c) Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved (wording as on the Day 5 and Day 27 maps; the licence document itself was not opened). Client name personal-map-script/1.0."""
import csv, hashlib, sys, urllib.request
from datetime import datetime, timezone
from pathlib import Path
OUT = Path(__file__).resolve().parent / 'downloads' / 'copernicus_dem'; OUT.mkdir(parents=True, exist_ok=True); TAB = OUT / 'tiles.csv'
rows = list(csv.reader(open(TAB, newline='', encoding='utf-8')))[1:] if TAB.exists() else []; have = {r[0] for r in rows}
for t in sys.argv[1:]:
    ns, ew = t.split('_'); name = f'Copernicus_DSM_COG_10_{ns}_00_{ew}_00_DEM'; url = f'https://copernicus-dem-30m.s3.amazonaws.com/{name}/{name}.tif'; p = OUT / f'{name}.tif'
    if t in have and p.exists(): print('have', t); continue
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'personal-map-script/1.0'}), timeout=600) as r: lm = r.headers.get('Last-Modified'); data = r.read()
    p.write_bytes(data); rows.append([t, p.stat().st_size, hashlib.sha256(data).hexdigest(), url, datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), lm]); print(t, p.stat().st_size, flush=True)
with open(TAB, 'w', newline='', encoding='utf-8') as fh: w = csv.writer(fh, lineterminator='\n'); w.writerow(['tile', 'bytes', 'sha256', 'source', 'checked_utc', 'last_modified']); w.writerows(rows)
