"""#30DayMapChallenge 2026 | Day 24: Network | The communication towers of East Africa in OpenStreetMap. Step 1: ask OpenStreetMap (Overpass API) for every tower, mast and antenna in the frame.   python3 -I fetch_osm.py   (network; about ten requests)

Frame: 23 to 52 E, 12.5 S to 18.8 N, the frame of the Day 24 seismometer map. It is asked in nine boxes (3 x 3) to keep each answer small; an object that two boxes return is kept once (prepare_towers.py).
Query for each box (S, W, N, E):
  [out:json][timeout:300];( nwr["man_made"~"^(tower|mast|communications_tower|antenna)$"](box); nwr["tower:type"="communication"](box); nwr[~"^communication:"~"."](box); nwr["telecom"](box); ); out tags center;
that is: every man-made tower, mast, communications tower and antenna whatever its kind (the kind is sorted out later from the tags), everything tagged tower:type=communication, everything with a communication:* tag, and everything with a telecom=* tag.
The public server is often busy (HTTP 502/504/429): the script waits and tries again (20, 40, 80 ... s), one request at a time, with the generic client name personal-map-script/1.0.
Writes downloads/osm_overpass/box_<i>.json (the raw answers), requests.csv (box, bytes, sha256, the database time of the answer, the time of the request) and query.txt.
"""
import csv, hashlib, json, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'downloads' / 'osm_overpass'; OUT.mkdir(parents=True, exist_ok=True)
URL = 'https://overpass-api.de/api/interpreter'; UA = 'personal-map-script/1.0'
W, S, E, N = 23.0, -12.5, 52.0, 18.8
QUERY = '[out:json][timeout:300];(nwr["man_made"~"^(tower|mast|communications_tower|antenna)$"]({b});nwr["tower:type"="communication"]({b});nwr[~"^communication:"~"."]({b});nwr["telecom"]({b}););out tags center;'
lons = [W + (E - W) * k / 3 for k in range(4)]; lats = [S + (N - S) * k / 3 for k in range(4)]
rows = []
for i in range(3):
    for j in range(3):
        k = 3 * i + j; box = f'{lats[i]:.6f},{lons[j]:.6f},{lats[i + 1]:.6f},{lons[j + 1]:.6f}'; dest = OUT / f'box_{k}.json'; q = QUERY.format(b=box)
        if not dest.exists():
            for attempt in range(8):
                try:
                    req = urllib.request.Request(URL, data=urllib.parse.urlencode({'data': q}).encode(), headers={'User-Agent': UA})
                    with urllib.request.urlopen(req, timeout=400) as r: body = r.read()
                    j_ = json.loads(body); assert 'elements' in j_ and 'remark' not in j_, j_.get('remark')
                    dest.write_bytes(body); break
                except Exception as e:
                    print(f'  box {k}: try {attempt + 1} failed ({repr(e)[:90]}); waiting', flush=True); time.sleep(20 * 2 ** min(attempt, 5))
            else: raise SystemExit(f'box {k} could not be fetched')
            time.sleep(5)
        j_ = json.loads(dest.read_bytes())
        rows.append([k, box, dest.stat().st_size, hashlib.sha256(dest.read_bytes()).hexdigest(), j_['osm3s']['timestamp_osm_base'], len(j_['elements']), datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')]); print(f'box {k} ({box}): {len(j_["elements"]):,} objects, database time {j_["osm3s"]["timestamp_osm_base"]}', flush=True)
with open(OUT / 'requests.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['box', 'south_west_north_east', 'bytes', 'sha256', 'osm_base', 'objects', 'checked_utc']); w.writerows(rows)
(OUT / 'query.txt').write_text('POST ' + URL + '\n' + QUERY + '\n', encoding='utf-8')
print(sum(r[5] for r in rows), 'objects in nine boxes')
