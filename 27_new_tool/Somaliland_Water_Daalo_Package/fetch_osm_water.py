"""#30DayMapChallenge 2026 | Day 27 (extra films for two areas of Somaliland) | Step 1a: named water bodies, dams and the places called Dacar/Da'ar in OpenStreetMap.   python3 -I fetch_osm_water.py   (network; plain Python)

One Overpass request for the box 8.0 to 11.6 N, 42.4 to 49.3 E (a box that holds Somaliland and some of its neighbours; nothing is cut to a border here): dams, water=reservoir/lake/pond/basin, landuse=reservoir, natural=water WITH a name, and places whose name looks like Dacar budhuq or Da'ar buduq.
Writes downloads/osm_overpass/water.json (answer as served), query.txt, request.txt (time, bytes, SHA-256, the server's data time). (c) OpenStreetMap contributors, ODbL. Client name personal-map-script/1.0."""
import hashlib, json, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path
OUT = Path(__file__).resolve().parent / 'downloads' / 'osm_overpass'; OUT.mkdir(parents=True, exist_ok=True)
B = '8.0,42.4,11.6,49.3'
Q = f'[out:json][timeout:120];(nwr["waterway"="dam"]({B});nwr["water"~"reservoir|lake|pond|basin"]({B});nwr["landuse"="reservoir"]({B});nwr["natural"="water"]["name"]({B});nwr["place"]["name"~"Dacar|Da.ar|Budhuq|Buduq",i]({B}););out center tags;'          # lighter than the first try (which timed out): only named water, dams, reservoirs and the places called Dacar/Da'ar
(OUT / 'query.txt').write_text(Q + '\n', encoding='utf-8')
ENDPOINTS = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter', 'https://overpass.private.coffee/api/interpreter']                 # the main server is often busy (502): the others serve the same data
body = None; used = None
for k in range(9):
    url = ENDPOINTS[k % len(ENDPOINTS)]
    try:
        req = urllib.request.Request(url, data=urllib.parse.urlencode({'data': Q}).encode(), headers={'User-Agent': 'personal-map-script/1.0'})
        with urllib.request.urlopen(req, timeout=150) as r: body = r.read(); used = url; break
    except Exception as e: print('  retry', k + 1, url.split('/')[2], repr(e)[:80], flush=True); time.sleep(8 * (1 + k // 3))
if body is None: raise SystemExit('gave up')
(OUT / 'water.json').write_bytes(body); J = json.loads(body)
(OUT / 'request.txt').write_text(f"POST {used}\n{Q}\n{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\nbytes {len(body)}\nsha256 {hashlib.sha256(body).hexdigest()}\nosm_base {J.get('osm3s', {}).get('timestamp_osm_base')}\nelements {len(J['elements'])}\n", encoding='utf-8')
print('elements', len(J['elements']), 'bytes', len(body), 'osm_base', J.get('osm3s', {}).get('timestamp_osm_base'))
