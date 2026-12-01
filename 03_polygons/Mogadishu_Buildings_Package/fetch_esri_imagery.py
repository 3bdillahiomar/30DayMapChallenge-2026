"""Fetch the Esri World Imagery basemap images used by make_map.py (Day 3, Mogadishu).

Writes twelve JPEGs to data/ (the map window as a 3 x 3 grid of tiles, because Esri times out on one large request, plus the
three 1 km inset squares listed in data/inset_squares.csv) and a log, data/esri_imagery_log.json, with the service, attribution
text, every request, the retrieval time, the imagery vintage found by querying Esri's metadata layers, and checksums.

This is the only script in the package that uses the network. make_map.py itself only reads the saved files. Re-running this
script fetches whatever imagery Esri serves today, which may differ from the saved files; keep the saved files if you need the
identical map. Run find_insets.py first. Standard library only (plus common.py).
"""
import csv, hashlib, json, time, urllib.error, urllib.parse, urllib.request
from collections import Counter
from datetime import datetime, timezone
import common as c

DATA = c.DATA
SERVICE = 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer'
HEADERS = {'User-Agent': 'Mozilla/5.0 (30DayMapChallenge personal map; contact: project owner)'}
VIEW = c.VIEW                 # xmin, xmax, ymin, ymax; the export boxes below are (xmin, ymin, xmax, ymax)
TILES = (3, 3)                # map window split into columns x rows; each tile is 1200 x 1050 px (about 9.03 m per pixel),
TILE_PX = (1200, 1050)        # so the mosaic is 3600 x 3150 px, the same size as the 3600 px page width
INSET_PX = 1600               # 0.625 m per pixel for each 1 km inset square


def http(url, tries=4):
    for i in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=150).read()
        except urllib.error.HTTPError as e:                  # retry server-side errors only
            if e.code < 500 or i == tries - 1:
                raise
            time.sleep(4 * (i + 1))


def export(bbox, size, out):
    params = dict(bbox=','.join(f'{v:.3f}' for v in bbox), bboxSR=c.CRS_EPSG, imageSR=c.CRS_EPSG, size=f'{size[0]},{size[1]}',
                  format='jpg', compressionQuality=90, transparent='false', f='image')
    url = f'{SERVICE}/export?' + urllib.parse.urlencode(params)
    body = http(url)
    assert body[:3] == b'\xff\xd8\xff', f'not a JPEG: {body[:200]!r}'
    (DATA / out).write_bytes(body)
    return dict(file=f'data/{out}', bbox_epsg32638=list(bbox), size_px=list(size), url=url,
                bytes=len(body), sha256=hashlib.sha256(body).hexdigest())


def vintage(layer, bbox):
    """Distinct imagery sources (name, source date, source resolution) under the bbox, from an Esri metadata layer."""
    q = dict(geometry=','.join(f'{v:.3f}' for v in bbox), geometryType='esriGeometryEnvelope', inSR=c.CRS_EPSG,
             spatialRel='esriSpatialRelIntersects', outFields='NICE_NAME,NICE_DESC,SRC_DATE,SRC_RES', returnGeometry='false', f='json')
    d = json.loads(http(f'{SERVICE}/{layer}/query?' + urllib.parse.urlencode(q)))
    cnt = Counter((a['attributes'].get('NICE_NAME'), a['attributes'].get('NICE_DESC'), a['attributes'].get('SRC_DATE'),
                   a['attributes'].get('SRC_RES')) for a in d.get('features', []))
    return [dict(name=k[0], provider=k[1], source_date=k[2], source_res_m=k[3], features=v) for k, v in cnt.most_common()]


svc = json.loads(http(f'{SERVICE}?f=json'))
log = dict(retrieved_utc=datetime.now(timezone.utc).isoformat(timespec='seconds'), service=SERVICE,
           service_copyright_text=svc.get('copyrightText'), service_max_image_px=[svc.get('maxImageWidth'), svc.get('maxImageHeight')],
           terms='https://goto.arcgisonline.com/maps/World_Imagery', images=[])

xs = [VIEW[0] + (VIEW[1] - VIEW[0]) * i / TILES[0] for i in range(TILES[0] + 1)]
ys = [VIEW[3] - (VIEW[3] - VIEW[2]) * j / TILES[1] for j in range(TILES[1] + 1)]      # row 0 is the top row
for row in range(TILES[1]):
    for col in range(TILES[0]):
        bbox = (xs[col], ys[row + 1], xs[col + 1], ys[row])
        log['images'].append(dict(role=f'map window tile, row {row} (top = 0), column {col}',
                                  **export(bbox, TILE_PX, f'esri_world_imagery_map_r{row}c{col}.jpg')))
with open(DATA / 'inset_squares.csv', encoding='utf-8') as fh:
    for r in csv.DictReader(fh):
        x, y, s = float(r['square_origin_e_m']), float(r['square_origin_n_m']), float(r['size_m'])
        sq = (x, y, x + s, y + s)
        log['images'].append(dict(role=f'{r["inset"]} inset (1 km square)',
                                  **export(sq, (INSET_PX, INSET_PX), f'esri_world_imagery_inset_{r["inset"].lower()}.jpg'),
                                  imagery_under_square=vintage(10, sq)))
view_box = (VIEW[0], VIEW[2], VIEW[1], VIEW[3])
log['imagery_under_map_window'] = dict(citations_layer_4=vintage(4, view_box), sixty_cm_metadata_layer_10=vintage(10, view_box))
(DATA / 'esri_imagery_log.json').write_text(json.dumps(log, indent=2), encoding='utf-8')

print('retrieved', log['retrieved_utc'], '|', log['service_copyright_text'])
for im in log['images']:
    print(f"  {im['file']:<46}{im['size_px'][0]}x{im['size_px'][1]}  {im['bytes'] / 1e6:5.2f} MB")
for layer, rows in log['imagery_under_map_window'].items():
    print(layer)
    for r in rows:
        print('   ', r)
