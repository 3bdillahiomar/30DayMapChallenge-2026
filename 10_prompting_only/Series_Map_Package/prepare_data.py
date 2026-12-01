"""Day 10 (Prompting only) | A map of this series: make the thumbnails and find where each place is.

Run from anywhere:   python -I prepare_data.py

Inputs (read only):
  series.csv                                    one row per day: theme, the map's title, the places it is about and the final LinkedIn PNG (edit this file to change what the map shows)
  ../../<image path in series.csv>              the nine posting PNGs of Days 1 to 9 (each 3600 x 4200 px); their SHA-256 is written to the log
  ../09_urban_rural/Built_Land_Package/data/urban_centres_mollweide.geojson     the GHSL urban-centre polygons (ESRI:54009); a place's position is the vertex mean of its polygon
Uses the GDAL command-line tool gdaltransform found on PATH (GDAL 3.13.1 was used) and Pillow (installed with matplotlib). No network access.

Writes to data/: thumbs/day01.png ... day09.png (1200 x 1400 px), places.json (lon, lat of each place) and prepare_log.json.
"""
import csv, hashlib, json, shutil, subprocess
from pathlib import Path
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
DATA = ROOT / 'data'
(DATA / 'thumbs').mkdir(parents=True, exist_ok=True)
UC = ROOT.parent.parent / '09_urban_rural' / 'Built_Land_Package' / 'data' / 'urban_centres_mollweide.geojson'
GHSL_NAME = {'Hargeisa': 'Hargeisa', 'Borama': 'Borama', 'Berbera': 'Berbera', 'Burco': 'Burao', 'Ceerigaabo': 'Erigavo', 'Mogadishu': 'Mogadishu'}      # the map's spelling -> the layer's spelling
TW, TH = 1200, 1400                                                 # thumbnail size: 6:7, like every poster (2.0 x 2.33 in at 600 dpi)
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()

with open(ROOT / 'series.csv', encoding='utf-8', newline='') as fh:
    rows = list(csv.DictReader(fh))
assert [int(r['day']) for r in rows] == list(range(1, 10))
log = {'thumbnails': {}, 'places': {}}
for r in rows:
    src = PROJECT / r['image_path_from_project_root']
    im = Image.open(src).convert('RGB')
    assert abs(im.size[0] / im.size[1] - 6 / 7) < 0.01, f'{src.name} is not 6:7: {im.size}'
    th = im.resize((TW, TH), Image.LANCZOS)
    out = DATA / 'thumbs' / f"day{int(r['day']):02d}.png"
    th.save(out, optimize=False, compress_level=9)
    log['thumbnails'][out.name] = {'source': r['image_path_from_project_root'], 'source_sha256': sha(src), 'source_size_px': list(im.size), 'thumbnail_sha256': sha(out)}
# places
fc = json.loads(UC.read_text(encoding='utf-8'))
need = sorted({p for r in rows for p in r['places'].split(';')})
assert set(need) <= set(GHSL_NAME), set(need) - set(GHSL_NAME)
pts = []
for name in need:
    f = [x for x in fc['features'] if x['properties']['gc_ucn_mai'] == GHSL_NAME[name]]
    assert len(f) == 1, name
    g = f[0]['geometry']
    ring = np.array(g['coordinates'][0] if g['type'] == 'Polygon' else g['coordinates'][0][0])
    pts.append(tuple(float(v) for v in ring.mean(0)))
out = subprocess.run([shutil.which('gdaltransform'), '-s_srs', 'ESRI:54009', '-t_srs', 'EPSG:4326'], input=''.join(f'{x!r} {y!r}\n' for x, y in pts), capture_output=True, text=True)
assert out.returncode == 0, out.stderr[:300]
ll = [tuple(map(float, l.split()[:2])) for l in out.stdout.strip().splitlines()]
assert len(ll) == len(need)
places = {n: {'lon': round(lo, 5), 'lat': round(la, 5), 'ghsl_name': GHSL_NAME[n], 'polygon_area_km2': float(f_['properties']['gc_uca_km2'])}
          for n, (lo, la) in zip(need, ll) for f_ in [[x for x in fc['features'] if x['properties']['gc_ucn_mai'] == GHSL_NAME[n]][0]]}
assert all(40 < v['lon'] < 52 and -2 < v['lat'] < 12 for v in places.values())
(DATA / 'places.json').write_text(json.dumps(places, indent=1) + '\n', encoding='utf-8')
log['places'] = places
log['urban_centres_file_sha256'] = sha(UC)
(DATA / 'prepare_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps(places, indent=1)); print(len(log['thumbnails']), 'thumbnails')
