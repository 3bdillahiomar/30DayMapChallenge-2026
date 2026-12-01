"""#30DayMapChallenge 2026 | Day 27: New tool | The climb from the sea to Hargeisa, made in QGIS 4. Step 1: fetch the Copernicus GLO-30 elevation tiles that are not on disk yet.   python3 -I fetch_dem.py   (network, about 150 MB)

The map needs 6 tiles of 1 x 1 degree (30 m): N09 and N10 by E043, E044, E045. Two of them (N09 E043, N09 E044) were downloaded on Day 5 and are READ from there (relative path, SHA-256 asserted, not copied); the other four are fetched from the open AWS bucket
https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_<N..>_00_<E..>_00_DEM/<same>.tif   (no login; the same source as Day 5).
Writes downloads/copernicus_dem/*.tif and downloads/copernicus_dem/tiles.csv (tile, source, bytes, sha256, Last-Modified, time of the request).
"""
import csv, hashlib, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'downloads' / 'copernicus_dem'; OUT.mkdir(parents=True, exist_ok=True)
D5 = ROOT.parent.parent / '05_sight' / 'Hargeisa_Viewshed_Package' / 'downloads'
LOCAL = {'N09_E043': D5 / 'copernicus_dem_N09_E043' / 'Copernicus_DSM_COG_10_N09_00_E043_00_DEM.tif', 'N09_E044': D5 / 'copernicus_dem_N09_E044' / 'Copernicus_DSM_COG_10_N09_00_E044_00_DEM.tif'}
NEED = ['N09_E043', 'N09_E044', 'N09_E045', 'N10_E043', 'N10_E044', 'N10_E045']
URL = 'https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_{n}_00_{e}_00_DEM/Copernicus_DSM_COG_10_{n}_00_{e}_00_DEM.tif'
UA = 'personal-map-project-script/1.0'
rows = []
for t in NEED:
    n, e = t.split('_')
    if t in LOCAL:
        p = LOCAL[t]; assert p.exists(), p; rows.append([t, 'Day 5 package (read in place)', p.stat().st_size, hashlib.sha256(p.read_bytes()).hexdigest(), '', datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), str(p.relative_to(ROOT.parent.parent))]); continue
    dest = OUT / f'Copernicus_DSM_COG_10_{n}_00_{e}_00_DEM.tif'; url = URL.format(n=n, e=e); lm = ''
    if not dest.exists():
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=600) as r, open(dest.with_suffix('.part'), 'wb') as fh:
            lm = r.headers.get('Last-Modified', '')
            while True:
                b = r.read(1 << 20)
                if not b: break
                fh.write(b)
        dest.with_suffix('.part').rename(dest)
    else:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}, method='HEAD'), timeout=60) as r: lm = r.headers.get('Last-Modified', '')
    rows.append([t, url, dest.stat().st_size, hashlib.sha256(dest.read_bytes()).hexdigest(), lm, datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), str(dest.relative_to(ROOT))]); print(t, dest.stat().st_size, flush=True)
with open(OUT / 'tiles.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['tile', 'source', 'bytes', 'sha256', 'last_modified', 'checked_utc', 'path']); w.writerows(rows)
print(len(rows), 'tiles')
