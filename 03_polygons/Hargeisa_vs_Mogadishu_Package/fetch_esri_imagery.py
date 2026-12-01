"""Fetch the Esri World Imagery basemap images used by make_map_v3.py.

Writes to data/:
  esri_world_imagery_{hargeisa,mogadishu}_r{0-2}c{0-3}.jpg   each map panel as 4 columns x 3 rows of 1200 x 1005 px tiles (about 6.77 m per
                                                              pixel, so a panel is a 4800 x 3015 px mosaic, enough for the 600 dpi page);
                                                              fetched in small tiles because Esri times out on one large request
  esri_world_imagery_inset_{hargeisa,mogadishu}.jpg           the 1 km x 1 km close-ups (1600 x 1600 px, 0.625 m per pixel). These are NOT
                                                              fetched again: they are the images already fetched for the two single-city
                                                              Day 3 packages, copied after their checksums are checked against those
                                                              packages' logs (same squares, same service)
  esri_imagery_log.json                                       the service, attribution text, every request, the retrieval time, checksums

This is the only script in the package that downloads imagery. make_map_v3.py only reads the saved files. Re-running this script
fetches whatever imagery Esri serves today, which may differ from the saved files; keep the saved files if you need the identical
map. Standard library only (plus common.py).
"""
import hashlib, json, shutil, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
import common as c

DATA = c.DATA
SERVICE = 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer'
HEADERS = {'User-Agent': 'Mozilla/5.0 (30DayMapChallenge personal map; contact: project owner)'}
TILES = (4, 3)                # panel split into columns x rows: each tile 8,120 x 6,800 m
TILE_PX = (1200, 1005)        # 6.77 m per pixel in both directions (8120/1200 = 6.767, 6800/1005 = 6.766)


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


svc = json.loads(http(f'{SERVICE}?f=json'))
log = dict(retrieved_utc=datetime.now(timezone.utc).isoformat(timespec='seconds'), service=SERVICE,
           service_copyright_text=svc.get('copyrightText'), service_max_image_px=[svc.get('maxImageWidth'), svc.get('maxImageHeight')],
           terms='https://goto.arcgisonline.com/maps/World_Imagery', images=[])

for ct in c.CITIES:
    x0, x1 = ct['xlim']
    y0, y1 = ct['ylim']
    xs = [x0 + (x1 - x0) * i / TILES[0] for i in range(TILES[0] + 1)]
    ys = [y1 - (y1 - y0) * j / TILES[1] for j in range(TILES[1] + 1)]          # row 0 is the top row
    for row in range(TILES[1]):
        for col in range(TILES[0]):
            bbox = (xs[col], ys[row + 1], xs[col + 1], ys[row])
            log['images'].append(dict(role=f"{ct['name']} map panel tile, row {row} (top = 0), column {col}",
                                      **export(bbox, TILE_PX, f"esri_world_imagery_{ct['key']}_r{row}c{col}.jpg")))
    # the close-up of the densest square: reuse the single-city package's image after checking it against that package's log
    src_dir = c.ROOT / ct['inset_from'] / 'data'
    src_log = json.loads((src_dir / 'esri_imagery_log.json').read_text())
    entry = next(e for e in src_log['images'] if e['role'] == ct['inset_role'])
    assert src_log['service'] == SERVICE and src_log['service_copyright_text'] == log['service_copyright_text']
    src = src_dir / ct['inset_file']
    assert hashlib.sha256(src.read_bytes()).hexdigest() == entry['sha256'], f'{src} does not match its package log'
    sx, sy, sn = ct['sq_expected']
    assert all(abs(a - b) < 0.01 for a, b in zip(entry['bbox_epsg32638'], [sx, sy, sx + c.INSET_M, sy + c.INSET_M])), 'not the densest square'
    out = f"esri_world_imagery_inset_{ct['key']}.jpg"
    shutil.copyfile(src, DATA / out)
    assert hashlib.sha256((DATA / out).read_bytes()).hexdigest() == entry['sha256']
    log['images'].append(dict(role=f"{ct['name']} densest square inset (1 km square)", file=f'data/{out}',
                              bbox_epsg32638=entry['bbox_epsg32638'], size_px=entry['size_px'], url=entry['url'],
                              bytes=entry['bytes'], sha256=entry['sha256'],
                              copied_from=f"{ct['inset_from']}/data/{ct['inset_file']}",
                              retrieved_utc_in_source_log=src_log['retrieved_utc'],
                              imagery_under_square_in_source_log=entry.get('imagery_under_square')))
(DATA / 'esri_imagery_log.json').write_text(json.dumps(log, indent=2), encoding='utf-8')

print('retrieved', log['retrieved_utc'], '|', log['service_copyright_text'])
tot = 0
for im in log['images']:
    tot += im['bytes']
    print(f"  {im['file']:<56}{im['size_px'][0]}x{im['size_px'][1]}  {im['bytes'] / 1e6:5.2f} MB" + ('  (copied)' if 'copied_from' in im else ''))
print(f'{len(log["images"])} images, {tot / 1e6:.1f} MB')
