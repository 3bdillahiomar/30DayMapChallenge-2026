"""#30DayMapChallenge 2026 | Day 28: Feeling | Where people said they felt an earthquake. Step 1: fetch the USGS "Did You Feel It?" (DYFI) reports.   python3 -I fetch_dyfi.py   (network; about 1,400 small requests, 15 minutes; it can be stopped and started again)

"Did You Feel It?" is the USGS web form where anybody can report what an earthquake felt like; the USGS turns the answers into a community intensity (CDI, on the Modified Mercalli scale) and publishes them added up in squares of 10 km (no single answer is published).
1. the list: every event of the USGS catalogue (ComCat, FDSN event service) that has a DYFI product and at least one felt report, with its epicentre in 20 to 67 E, 15 S to 29 N (the map frame 28-62 E, 5 S-24 N plus 5 degrees and more on every side), from 1990-01-01 to 2026-11-25:
   https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&producttype=dyfi&minfelt=1&...   -> downloads/usgs_dyfi/list.geojson
2. for each event its detail (…/query?eventid=<id>&format=geojson) is read for the preferred DYFI product, and the file dyfi_geo_10km.geojson of that product is saved as downloads/usgs_dyfi/events/<id>.geojson; its length and SHA-256 are checked against the product's own listing.
   One line per event goes to downloads/usgs_dyfi/events.csv (id, time, magnitude, epicentre, place, felt, cdi, product code and update time, file length, sha256, or the reason there is no file).
Requests carry the generic client name personal-map-script/1.0, one at a time with a pause of 0.25 s.
"""
import base64, csv, hashlib, json, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'downloads' / 'usgs_dyfi'; EV = OUT / 'events'; EV.mkdir(parents=True, exist_ok=True)
UA = 'personal-map-script/1.0'; BASE = 'https://earthquake.usgs.gov/fdsnws/event/1/query'
LIST_Q = 'format=geojson&minlatitude=-15&maxlatitude=29&minlongitude=20&maxlongitude=67&producttype=dyfi&starttime=1990-01-01&endtime=2026-11-25&minfelt=1&orderby=time-asc'
def get(url, tries=5):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=90) as r: return r.read()
        except Exception as e:
            print('  retry', k + 1, repr(e)[:80], flush=True); time.sleep(5 * 2 ** k)
    raise SystemExit('gave up on ' + url)
lst = OUT / 'list.geojson'
if not lst.exists():
    lst.write_bytes(get(f'{BASE}?{LIST_Q}')); (OUT / 'request.txt').write_text(f'GET {BASE}?{LIST_Q}\n' + datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') + '\n', encoding='utf-8')
feats = json.loads(lst.read_bytes())['features']; print(len(feats), 'events in the list', flush=True)
done = {}
if (OUT / 'events.csv').exists(): done = {r['id']: r for r in csv.DictReader(open(OUT / 'events.csv', newline='', encoding='utf-8'))}
FIELDS = ['id', 'time_utc', 'magnitude', 'longitude', 'latitude', 'depth_km', 'place', 'felt', 'cdi', 'dyfi_code', 'dyfi_update_ms', 'file_bytes', 'file_sha256', 'note', 'fetched_utc']
rows = []
for n, f in enumerate(feats):
    eid = f['id']; p = f['properties']; lon, lat, dep = f['geometry']['coordinates']
    if eid in done and (done[eid]['note'] or (EV / f'{eid}.geojson').exists()): rows.append(done[eid]); continue
    row = dict(id=eid, time_utc=datetime.fromtimestamp(p['time'] / 1000, timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), magnitude=p['mag'], longitude=lon, latitude=lat, depth_km=dep, place=p['place'], felt=p.get('felt'), cdi=p.get('cdi'), dyfi_code='', dyfi_update_ms='', file_bytes='', file_sha256='', note='', fetched_utc='')
    d = json.loads(get(f'{BASE}?eventid={eid}&format=geojson')); time.sleep(0.25)
    prods = d['properties'].get('products', {}).get('dyfi', [])
    if not prods: row['note'] = 'no dyfi product in the detail'
    else:
        pr = prods[0]; c = pr['contents'].get('dyfi_geo_10km.geojson'); row['dyfi_code'] = pr.get('code', ''); row['dyfi_update_ms'] = pr.get('updateTime', '')
        if c is None: row['note'] = 'no dyfi_geo_10km.geojson in the product'
        else:
            b = get(c['url']); time.sleep(0.25); h = hashlib.sha256(b).digest()
            assert len(b) == int(c['length']), (eid, len(b), c['length'])
            if c.get('sha256'): assert base64.b64encode(h).decode() == c['sha256'], (eid, 'sha256 differs from the product listing')
            (EV / f'{eid}.geojson').write_bytes(b); row['file_bytes'] = len(b); row['file_sha256'] = h.hex()
    row['fetched_utc'] = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'); rows.append(row)
    if n % 25 == 0 or n == len(feats) - 1:
        with open(OUT / 'events.csv', 'w', newline='', encoding='utf-8') as fh: w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator='\n'); w.writeheader(); w.writerows(rows + [done[x['id']] for x in feats[n + 1:] if x['id'] in done])
        print(f'{n + 1} of {len(feats)}', flush=True)
with open(OUT / 'events.csv', 'w', newline='', encoding='utf-8') as fh: w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator='\n'); w.writeheader(); w.writerows(rows)
print('done:', sum(1 for r in rows if r['file_sha256']), 'files,', sum(1 for r in rows if r['note']), 'events without a file')
