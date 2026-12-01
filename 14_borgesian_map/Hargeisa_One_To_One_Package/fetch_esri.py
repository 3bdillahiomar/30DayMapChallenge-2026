"""Day 14, Hargeisa down to one to one: fetch Esri World Imagery for the close views (still version 5, video version 4). Uses the network.

Run from anywhere:   python -I fetch_esri.py        (refuses to run if the download folders already exist, so saved files are never replaced)

Source: Esri World Imagery, the public map service https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer, through its "export" operation, the way the Day 3 map got its
basemap. Two pictures are asked for, both centred on the corner chosen by prepare_data_v2.py and both 1,680 x 1,680 pixels in EPSG:32638:
  spot_504m_60cm/     1,008 m square at 0.60 m a pixel   (the 1:10,000 view and everything closer)
  spot_2520m_3m/      5,040 m square at 3.00 m a pixel   (only the video, between the Sentinel-2 image and the 60 cm picture)
0.60 m is as fine as the service goes here: on 2026-11-15 its cache had real tiles down to level 18 (0.589 m on the ground at this latitude) and only empty placeholder tiles at levels 19 and 20,
and the export operation answered with a server error for anything finer than 0.6 m a pixel (0.55 m and below were tried).
Esri's server resamples its imagery onto these grids, so a pixel here is a 60 cm (or 3 m) sample of the service's picture, not a pixel of the original satellite image.
The script also asks the service for its credit line and for the source and date of the imagery under the two squares (metadata layers), and writes everything it asked and received,
with checksums, to downloads/esri_world_imagery/fetch_log.json. No login; the client name is "personal-map-script/1.0"; no personal detail is sent.

Terms: Esri's terms for static maps (read on 2026-11-15) list personal use with a credit on or near the image. The pictures themselves are Esri's and its licensors'. Do not pass the
saved JPEGs on; the finished map carries the credit.
"""
import hashlib, json, sys, time, urllib.error, urllib.parse, urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DL = ROOT / 'downloads' / 'esri_world_imagery'
SERVICE = 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer'
HEADERS = {'User-Agent': 'personal-map-script/1.0'}
EPSG, PX = 32638, 1680
CX, CY = json.loads((ROOT / 'data' / 'prepare_log_clean.json').read_text(encoding='utf-8'))['corner']['utm_e_n']
JOBS = [('spot_504m_60cm', 504.0), ('spot_2520m_3m', 2520.0)]                                   # folder, half-width in metres
if DL.exists():
    sys.exit('the download folder already exists; nothing fetched')


def http(url, tries=4):
    for i in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=150).read()
        except urllib.error.HTTPError as e:                                                         # retry server-side errors only
            if e.code < 500 or i == tries - 1:
                raise
            time.sleep(4 * (i + 1))


def vintage(layer, bbox):
    """Distinct imagery sources (name, provider, source date, source resolution) under the box, from one of the service's metadata layers."""
    q = dict(geometry=','.join(f'{v:.3f}' for v in bbox), geometryType='esriGeometryEnvelope', inSR=EPSG, spatialRel='esriSpatialRelIntersects', outFields='NICE_NAME,NICE_DESC,SRC_DATE,SRC_RES',
             returnGeometry='false', f='json')
    d = json.loads(http(f'{SERVICE}/{layer}/query?' + urllib.parse.urlencode(q)))
    c = Counter((a['attributes'].get('NICE_NAME'), a['attributes'].get('NICE_DESC'), a['attributes'].get('SRC_DATE'), a['attributes'].get('SRC_RES')) for a in d.get('features', []))
    return [dict(name=k[0], provider=k[1], source_date=k[2], source_res_m=k[3], features=v) for k, v in c.most_common()]


svc = json.loads(http(f'{SERVICE}?f=json'))
assert svc.get('maxImageWidth', 0) >= PX and svc.get('maxImageHeight', 0) >= PX, (svc.get('maxImageWidth'), svc.get('maxImageHeight'))
log = dict(retrieved_utc=datetime.now(timezone.utc).isoformat(timespec='seconds'), service=SERVICE, service_copyright_text=svc.get('copyrightText'),
           service_max_image_px=[svc.get('maxImageWidth'), svc.get('maxImageHeight')], metadata_layers={str(l['id']): l['name'] for l in svc.get('layers', [])},
           terms=['https://goto.arcgisonline.com/maps/World_Imagery', 'https://doc.esri.com/en/arcgis-online/latest/reference/static-maps.html'], corner_utm_e_n=[CX, CY], images=[])
for folder, half in JOBS:
    bbox = (CX - half, CY - half, CX + half, CY + half)
    params = dict(bbox=','.join(f'{v:.3f}' for v in bbox), bboxSR=EPSG, imageSR=EPSG, size=f'{PX},{PX}', format='jpg', compressionQuality=92, transparent='false', f='image')
    url = f'{SERVICE}/export?' + urllib.parse.urlencode(params)
    body = http(url)
    assert body[:3] == b'\xff\xd8\xff', f'not a JPEG: {body[:200]!r}'
    (DL / folder).mkdir(parents=True)
    (DL / folder / 'world_imagery.jpg').write_bytes(body)
    found = {}
    for lid in (4, 9, 10, 11):                                                                      # citations, and the 30 cm, 60 cm and 1.2 m metadata layers
        try:
            found[str(lid)] = vintage(lid, bbox)
        except Exception as e:                                                                      # a layer that does not answer is recorded, not fatal
            found[str(lid)] = f'no answer: {type(e).__name__}'
    log['images'].append(dict(folder=folder, file=f'downloads/esri_world_imagery/{folder}/world_imagery.jpg', bbox_epsg32638=list(bbox), size_px=[PX, PX], metres_per_pixel=2 * half / PX, url=url,
                              bytes=len(body), sha256=hashlib.sha256(body).hexdigest(), imagery_under_the_square=found))
    print(f'{folder}: {len(body) / 1e6:.2f} MB, {2 * half / PX:.2f} m per pixel, sha256 {hashlib.sha256(body).hexdigest()}', flush=True)
(DL / 'fetch_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print('credit line from the service:', log['service_copyright_text'])
for im in log['images']:
    print(im['folder'], json.dumps(im['imagery_under_the_square'])[:600])
