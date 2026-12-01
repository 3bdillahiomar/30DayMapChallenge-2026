"""#30DayMapChallenge 2026 | Day 28: Feeling | Where people said they felt an earthquake. Step 1b: fetch the city-level tables of the USGS "Did You Feel It?" reports.   python3 -I fetch_dyfi_city.py   (network; about 700 small requests; it can be stopped and started again)

Why: the 10 km squares (fetch_dyfi.py) hold only the answers the USGS could place to an address; every answer is also added up by city in the table cdi_zip.txt, and 13 events of 2011-2012 have ONLY that table (one of them, near Baki on 2 August 2011, holds the only answers from Hargeisa and Borama).
For every event of downloads/usgs_dyfi/events.csv the table cdi_zip.txt of its DYFI product is saved as downloads/usgs_dyfi/city/<id>.txt; for an event with no 10 km GeoJSON the table cdi_geo.txt (the same squares as a text table), if the product has one, is saved as downloads/usgs_dyfi/geo_txt/<id>.txt.
The address of a product file is https://earthquake.usgs.gov/product/dyfi/<code>/<source>/<update time>/<file>; code and update time are in events.csv, the source is tried as "us" first and read from the event's detail if that fails.
Writes downloads/usgs_dyfi/city.csv (id, which files, bytes, sha256, time). Generic client name personal-map-script/1.0, one request at a time with a pause of 0.25 s.
"""
import csv, hashlib, json, time, urllib.error, urllib.request
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parent; DL = ROOT / 'downloads' / 'usgs_dyfi'; CITY, GEO = DL / 'city', DL / 'geo_txt'; CITY.mkdir(exist_ok=True); GEO.mkdir(exist_ok=True)
UA = 'personal-map-script/1.0'; BASE = 'https://earthquake.usgs.gov/fdsnws/event/1/query'
def get(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=90) as r: return r.read()
        except urllib.error.HTTPError as e:
            if 400 <= e.code < 500 and e.code != 429: return None                 # the file is not there (the server answers 404, or 403 for a file a product never had)
            time.sleep(5 * 2 ** k)
        except Exception as e: print('  retry', k + 1, repr(e)[:80], flush=True); time.sleep(5 * 2 ** k)
    raise SystemExit('gave up on ' + url)
events = list(csv.DictReader(open(DL / 'events.csv', newline='', encoding='utf-8'))); rows = []
FIELDS = ['id', 'city_bytes', 'city_sha256', 'geo_txt_bytes', 'geo_txt_sha256', 'via', 'note', 'fetched_utc']
for n, e in enumerate(events):
    cp, gp = CITY / f"{e['id']}.txt", GEO / f"{e['id']}.txt"; row = dict(id=e['id'], city_bytes='', city_sha256='', geo_txt_bytes='', geo_txt_sha256='', via='', note='', fetched_utc='')
    want_geo = not e['file_sha256']
    if not cp.exists() or (want_geo and not gp.exists() and not (DL / 'city.csv').exists()):
        b = None; g = None
        if e['dyfi_code'] and e['dyfi_update_ms']:
            b = get(f"https://earthquake.usgs.gov/product/dyfi/{e['dyfi_code']}/us/{e['dyfi_update_ms']}/cdi_zip.txt"); time.sleep(0.25); row['via'] = 'address built from events.csv'
            if b is not None and want_geo: g = get(f"https://earthquake.usgs.gov/product/dyfi/{e['dyfi_code']}/us/{e['dyfi_update_ms']}/cdi_geo.txt"); time.sleep(0.25)
        if b is None:
            d = json.loads(get(f"{BASE}?eventid={e['id']}&format=geojson")); time.sleep(0.25); pr = d['properties'].get('products', {}).get('dyfi', []); row['via'] = 'address from the event detail'
            if pr:
                c = pr[0]['contents']
                if 'cdi_zip.txt' in c: b = get(c['cdi_zip.txt']['url']); time.sleep(0.25)
                if want_geo and 'cdi_geo.txt' in c: g = get(c['cdi_geo.txt']['url']); time.sleep(0.25)
        if b is not None: cp.write_bytes(b)
        if g is not None: gp.write_bytes(g)
    if cp.exists(): row['city_bytes'] = cp.stat().st_size; row['city_sha256'] = hashlib.sha256(cp.read_bytes()).hexdigest()
    else: row['note'] = 'no cdi_zip.txt'
    if gp.exists(): row['geo_txt_bytes'] = gp.stat().st_size; row['geo_txt_sha256'] = hashlib.sha256(gp.read_bytes()).hexdigest()
    row['fetched_utc'] = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'); rows.append(row)
    if n % 50 == 0: print(f'{n + 1} of {len(events)}', flush=True)
with open(DL / 'city.csv', 'w', newline='', encoding='utf-8') as fh: w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator='\n'); w.writeheader(); w.writerows(rows)
print('done:', sum(1 for r in rows if r['city_sha256']), 'city tables,', sum(1 for r in rows if r['geo_txt_sha256']), 'square tables,', sum(1 for r in rows if r['note']), 'events with no city table')
