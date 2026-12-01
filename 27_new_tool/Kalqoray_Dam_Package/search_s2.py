"""#30DayMapChallenge 2026 | Day 27 (Kalqoray dam film) | Step 1: list the Sentinel-2 Level-2A scenes that cover the dam, 2024-01-01 to 2026-11-28.   python3 -I search_s2.py   (network; plain Python)

Earth Search (https://earth-search.aws.element84.com/v1, collection sentinel-2-l2a; no login). The dam: about 44.010 E, 9.776 N (where Sentinel-2's own water class found water on 11 January 2026 in the Day 29 data, 24 km north of Hargeisa, as the Hargeisa Water Agency says "about 25 km north").
Search box 43.97 to 44.05 E, 9.736 to 9.816 N; scenes with 80 per cent cloud or less over the whole scene (the cloud over the dam itself is measured later, from the scene classification). Writes downloads/stac/search.json (every item as served) and scenes.csv (id, time, platform, tile, cloud, sun elevation, baseline). Client name personal-map-script/1.0."""
import csv, json, urllib.request
from pathlib import Path
OUT = Path(__file__).resolve().parent / 'downloads' / 'stac'; OUT.mkdir(parents=True, exist_ok=True)
body = {'collections': ['sentinel-2-l2a'], 'bbox': [43.97, 9.736, 44.05, 9.816], 'datetime': '2024-01-01T00:00:00Z/2026-11-28T00:00:00Z', 'limit': 100, 'query': {'eo:cloud_cover': {'lte': 80}}, 'sortby': [{'field': 'properties.datetime', 'direction': 'asc'}]}
items = []; url = 'https://earth-search.aws.element84.com/v1/search'; req_body = body
while True:
    req = urllib.request.Request(url, data=json.dumps(req_body).encode(), headers={'User-Agent': 'personal-map-script/1.0', 'Content-Type': 'application/json'}); r = json.loads(urllib.request.urlopen(req, timeout=120).read()); items += r['features']
    nxt = [l for l in r.get('links', []) if l.get('rel') == 'next']
    if not nxt or not r['features']: break
    nb = nxt[0].get('body'); 
    if not nb: break
    req_body = nb; url = nxt[0]['href']
(OUT / 'search.json').write_text(json.dumps(items), encoding='utf-8')
with open(OUT / 'scenes.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['id', 'datetime', 'platform', 'mgrs_tile', 'cloud_cover', 'sun_elevation', 'processing_baseline', 'nodata_pct'])
    for f in items: p = f['properties']; w.writerow([f['id'], p['datetime'], p.get('platform'), p.get('grid:code'), p.get('eo:cloud_cover'), p.get('view:sun_elevation'), p.get('s2:processing_baseline'), p.get('s2:nodata_pixel_percentage')])
print(len(items), 'scenes;', items[0]['properties']['datetime'][:10] if items else '-', 'to', items[-1]['properties']['datetime'][:10] if items else '-')
