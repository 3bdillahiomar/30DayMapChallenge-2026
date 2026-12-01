"""#30DayMapChallenge 2026 | Day 29: Raster | Step 1b: the towns in the tile, from OpenStreetMap (one Overpass request).   python3 -I fetch_places.py   (network)
Asks for every node tagged place = city or town in the box that holds tile 38PLR (8.94 to 9.96 N, 43.16 to 44.20 E). Only the name and the position are used, as labels. © OpenStreetMap contributors, ODbL.
Writes downloads/osm_places/places.json and request.txt. The public server is often busy: the script waits and tries again."""
import hashlib, json, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path
OUT = Path(__file__).resolve().parent / 'downloads' / 'osm_places'; OUT.mkdir(parents=True, exist_ok=True)
Q = '[out:json][timeout:120];node["place"~"^(city|town)$"](8.94,43.16,9.96,44.20);out body;'
for k in range(8):
    try:
        with urllib.request.urlopen(urllib.request.Request('https://overpass-api.de/api/interpreter', data=urllib.parse.urlencode({'data': Q}).encode(), headers={'User-Agent': 'personal-map-script/1.0'}), timeout=200) as r: b = r.read()
        j = json.loads(b); assert 'elements' in j and 'remark' not in j; (OUT / 'places.json').write_bytes(b); break
    except Exception as e: print('  try', k + 1, 'failed', repr(e)[:80], flush=True); time.sleep(20 * 2 ** min(k, 5))
else: raise SystemExit('the places could not be fetched')
(OUT / 'request.txt').write_text('POST https://overpass-api.de/api/interpreter\n' + Q + '\n' + datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') + '\nsha256 ' + hashlib.sha256(b).hexdigest() + '\n', encoding='utf-8')
for e in sorted(j['elements'], key=lambda e: e['tags'].get('name', '')): print(e['tags'].get('place'), '|', e['tags'].get('name'), '|', e['tags'].get('name:en'), '|', e['tags'].get('name:so'), '|', e['lat'], e['lon'], '| pop', e['tags'].get('population'))
print('database time', j['osm3s']['timestamp_osm_base'])
