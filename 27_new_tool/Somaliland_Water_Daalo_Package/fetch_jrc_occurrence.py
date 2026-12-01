"""#30DayMapChallenge 2026 | Day 27 (extra films for two areas of Somaliland) | Step 1b: JRC Global Surface Water, OCCURRENCE layer, the two tiles that hold Somaliland.   python3 -I fetch_jrc_occurrence.py   (network; plain Python)

occurrence = how often there was water at a pixel over 1984-2021, in per cent (0-100; 255 = no data). Tiles of 10 x 10 degrees named by their upper-left corner: 40E_10N = 40-50 E, 0-10 N; 40E_20N = 40-50 E, 10-20 N; pixels of 0.00025 degree.
Source: EC JRC / Google, Global Surface Water v1.4 (2021 edition), https://storage.googleapis.com/global-surface-water/downloads2021/occurrence/ ; Pekel, Cottam, Gorelick, Belward (2016), Nature 540, 418-422. Free of charge (terms as read on 2026-11-21, see the series notes).
Writes downloads/jrc_gsw/occurrence_<tile>v1_4_2021.tif and files.csv (bytes, SHA-256, address, time, the server's Last-Modified). Client name personal-map-script/1.0."""
import csv, hashlib, urllib.request
from datetime import datetime, timezone
from pathlib import Path
OUT = Path(__file__).resolve().parent / 'downloads' / 'jrc_gsw'; OUT.mkdir(parents=True, exist_ok=True); rows = []
for tile in ('40E_10N', '40E_20N'):
    name = f'occurrence_{tile}v1_4_2021.tif'; url = f'https://storage.googleapis.com/global-surface-water/downloads2021/occurrence/{name}'; p = OUT / name
    if not p.exists():
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'personal-map-script/1.0'}), timeout=600) as r: lm = r.headers.get('Last-Modified'); data = r.read()
        p.write_bytes(data)
    else: lm = ''
    rows.append([name, p.stat().st_size, hashlib.sha256(p.read_bytes()).hexdigest(), url, datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), lm]); print(name, p.stat().st_size, flush=True)
with open(OUT / 'files.csv', 'w', newline='', encoding='utf-8') as fh: w = csv.writer(fh, lineterminator='\n'); w.writerow(['file', 'bytes', 'sha256', 'source', 'checked_utc', 'last_modified']); w.writerows(rows)
