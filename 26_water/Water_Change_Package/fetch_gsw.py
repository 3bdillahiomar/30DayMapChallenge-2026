"""#30DayMapChallenge 2026 | Day 26: Water | Where open water appeared and disappeared, 1984 to 2021. Step 1: fetch the JRC Global Surface Water 'change' tiles (v1.4, 2021 edition) that cover the frame.

Frame: 28 to 62 E, 5 S to 24 N (the frame of the Day 19, 20 and 25 maps). The JRC tiles are 10 x 10 degrees, named by their upper-left corner, 40,000 x 40,000 pixels of 0.00025 degree (about 28 m at the equator), one byte each.
Needed: upper-left corners 20E, 30E, 40E, 50E, 60E by 30N, 20N, 10N, 0N = 20 tiles (about 290 MB).
Source: https://storage.googleapis.com/global-surface-water/downloads2021/change/change_<lon>_<lat>v1_4_2021.tif  (no login)
Writes downloads/gsw_change/*.tif, downloads/gsw_change/tiles.csv (name, url, bytes, sha256, last-modified, time fetched) and downloads/gsw_change/request.txt.
Run:  python3 -I fetch_gsw.py      (network)
"""
import csv, hashlib, sys, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'downloads' / 'gsw_change'; OUT.mkdir(parents=True, exist_ok=True)
BASE = 'https://storage.googleapis.com/global-surface-water/downloads2021/change/change_{c}_{r}v1_4_2021.tif'
UA = 'personal-map-project-script/1.0'
rows = []
for c in ('20E', '30E', '40E', '50E', '60E'):
    for r in ('30N', '20N', '10N', '0N'):
        name = f'change_{c}_{r}v1_4_2021.tif'; dest = OUT / name; url = BASE.format(c=c, r=r)
        req = urllib.request.Request(url, headers={'User-Agent': UA})
        if not dest.exists():
            with urllib.request.urlopen(req, timeout=300) as resp, open(dest.with_suffix('.part'), 'wb') as fh:
                lm = resp.headers.get('Last-Modified', ''); n = 0
                while True:
                    b = resp.read(1 << 20)
                    if not b: break
                    fh.write(b); n += len(b)
            dest.with_suffix('.part').rename(dest)
        else:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}, method='HEAD'), timeout=60) as resp: lm = resp.headers.get('Last-Modified', '')
        h = hashlib.sha256(dest.read_bytes()).hexdigest()
        rows.append([name, url, dest.stat().st_size, h, lm, datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')])
        print(name, dest.stat().st_size, h[:12], lm, flush=True)
with open(OUT / 'tiles.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['name', 'url', 'bytes', 'sha256', 'last_modified', 'checked_utc']); w.writerows(rows)
(OUT / 'request.txt').write_text('GET ' + BASE + '\n' + datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') + '\n', encoding='utf-8')
print(len(rows), 'tiles,', sum(r[2] for r in rows), 'bytes')
