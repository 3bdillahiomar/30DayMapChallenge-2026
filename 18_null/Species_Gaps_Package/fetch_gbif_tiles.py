"""#30DayMapChallenge 2026 | Day 18: NULL | Where no species has been recorded: fetch GBIF's occurrence density tiles for East Africa.   python -I fetch_gbif_tiles.py

GBIF (the Global Biodiversity Information Facility) publishes a map tile service: https://api.gbif.org/v2/map/occurrence/density/{z}/{x}/{y}.mvt, vector tiles (Mapbox vector tile, protobuf) in which every occurrence record with a coordinate
is counted in a square bin. No login. Here: the EPSG:4326 tile pyramid (srs=EPSG:4326, zoom 5: tiles of 5.625 degrees, columns x from 180 W, rows y from 90 N), bin=square and squareSize=64 (64 of the 4096 units of a tile, which is
0.087890625 degree, about 9.8 km at the equator), with no filter. Tiles x 36 to 41 and y 12 to 18 cover the frame of the Day 24 map, 23 to 52 E and 12.5 S to 18.8 N.
A tile that GBIF answers with no content (204) holds no record. Also: the search API's count of all records with a coordinate in the frame (a different route to the same records, used by validate_cells.py), and its counts by kingdom and basis of record, for the README.
Writes downloads/gbif_tiles/<z>_<x>_<y>.mvt, tiles.csv (status, bytes, SHA-256, time of each request), request.txt (the URL pattern and the time of the first request), headers.txt (the headers of the first answer), and downloads/gbif_search_frame/ (answers, request.txt).
The requests carry the generic User-Agent personal-map-script/1.0, one at a time with a pause of 0.4 s. Already fetched tiles are not fetched again (delete the folder to start again).
"""
import csv, hashlib, json, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TD = ROOT / 'downloads' / 'gbif_tiles'; SD = ROOT / 'downloads' / 'gbif_search_frame'
TD.mkdir(parents=True, exist_ok=True); SD.mkdir(parents=True, exist_ok=True)
Z, XS, YS, SQ = 5, range(36, 42), range(12, 19), 64
UA = {'User-Agent': 'personal-map-script/1.0'}
PATTERN = 'https://api.gbif.org/v2/map/occurrence/density/{z}/{x}/{y}.mvt?srs=EPSG:4326&bin=square&squareSize=%d' % SQ
sha = lambda b: hashlib.sha256(b).hexdigest()


def get(url, tries=5):
    wait = 4
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r: return r.status, dict(r.headers), r.read()
        except Exception as e:
            err = f'{type(e).__name__} {getattr(e, "code", "")}'; time.sleep(wait); wait *= 2
    raise SystemExit('could not read ' + url + ' ' + err)


rows = []; first = True
for x in XS:
    for y in YS:
        f = TD / f'{Z}_{x}_{y}.mvt'; url = PATTERN.format(z=Z, x=x, y=y)
        if f.exists():
            b = f.read_bytes(); rows.append([Z, x, y, 200 if b else 204, len(b), sha(b), 'kept']); continue
        t = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()); st, h, b = get(url); f.write_bytes(b); rows.append([Z, x, y, st, len(b), sha(b), t])
        if first:
            (TD / 'request.txt').write_text(PATTERN + '\n' + t + '\n', encoding='utf-8'); (TD / 'headers.txt').write_text(''.join(f'{k}: {v}\n' for k, v in h.items()), encoding='utf-8'); first = False
        time.sleep(0.4)
with open(TD / 'tiles.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['z', 'x', 'y', 'status', 'bytes', 'sha256', 'requested_at_utc']); w.writerows(rows)
print(len(rows), 'tiles;', sum(1 for r in rows if r[4] == 0), 'empty;', f'{sum(r[4] for r in rows) / 1e6:.1f} MB')

# the search API's counts for the frame
base = {'decimalLongitude': '23,52', 'decimalLatitude': '-12.5,18.8', 'limit': 0}
t = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()); out = {}
for name, extra in (('with_coordinate', {'hasCoordinate': 'true'}), ('with_coordinate_no_issue_present', {'hasCoordinate': 'true', 'hasGeospatialIssue': 'false', 'occurrenceStatus': 'PRESENT'}),
                    ('kingdom_facet', {'hasCoordinate': 'true', 'hasGeospatialIssue': 'false', 'occurrenceStatus': 'PRESENT', 'facet': 'kingdomKey', 'facetLimit': 20}), ('basis_facet', {'hasCoordinate': 'true', 'hasGeospatialIssue': 'false', 'occurrenceStatus': 'PRESENT', 'facet': 'basisOfRecord', 'facetLimit': 20})):
    q = dict(base); q.update(extra); url = 'https://api.gbif.org/v1/occurrence/search?' + urllib.parse.urlencode(q); st, h, b = get(url); (SD / f'{name}.json').write_bytes(b); out[name] = json.loads(b); time.sleep(0.4)
(SD / 'request.txt').write_text('https://api.gbif.org/v1/occurrence/search?decimalLongitude=23,52&decimalLatitude=-12.5,18.8&limit=0&<filters>\n' + t + '\n', encoding='utf-8')
print('records with a coordinate in the frame:', out['with_coordinate']['count'], '| present, no geospatial issue:', out['with_coordinate_no_issue_present']['count'])
