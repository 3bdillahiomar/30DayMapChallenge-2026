"""#30DayMapChallenge 2026 | Day 30: Pen and paper | A sea chart of the Gulf of Aden. Step 1: cut the land and the towns out of the Natural Earth files.   ../../.venv/bin/python -I prepare_chart.py   (no network; GDAL command-line tools)

Reads two Natural Earth files that earlier days downloaded (copied here, SHA-256 compared with the source): ne_10m_land (1:10 million) and ne_10m_populated_places_simple. Natural Earth is public domain.
  data/land_frame.geojson   the land cut to the box of chart_lib.CLIP (ogr2ogr -clipsrc), lon/lat
  data/places_frame.csv     every populated place in the box with its distance to the coast (km, to the nearest point of the cut coast, point to segment in a local flat plane) and whether it is DRAWN:
                            a town is drawn when it is within 12 km of the coast and is not named like a country (the name Djibouti is left out: the user does not want country names on the maps), and has a coast of its own in the frame
  data/prepare_log.json     paths, hashes, counts"""
import csv, hashlib, json, math, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); import chart_lib as L
ROOT = Path(__file__).resolve().parent; DL = ROOT / 'downloads' / 'natural_earth'; DATA = ROOT / 'data'; S = ROOT.parent.parent
SRC = {'ne_10m_land.zip': S / '18_null' / 'World_Null_Package' / 'downloads' / 'natural_earth' / 'land' / 'ne_10m_land.zip',
       'ne_10m_populated_places_simple.zip': S / '23_taste' / 'Sea_Salt_Package' / 'downloads' / 'natural_earth' / 'populated_places_simple' / 'ne_10m_populated_places_simple.zip'}
ENV = {'PATH': '/opt/homebrew/bin:/usr/bin:/bin', 'GDAL_PAM_ENABLED': 'NO'}; OGR = shutil.which('ogr2ogr', path=ENV['PATH']); sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
COUNTRY_NAMED = {'Djibouti'}; MAX_KM = 12.0
for n, src in SRC.items():
    dst = DL / n
    if not dst.exists(): shutil.copyfile(src, dst)
    assert sha(dst) == sha(src), n
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    for n in SRC: zipfile.ZipFile(DL / n).extractall(td / n[:-4])
    x0, y0, x1, y1 = L.CLIP
    r = subprocess.run([OGR, '-q', '-f', 'GeoJSON', '-lco', 'COORDINATE_PRECISION=6', '-clipsrc', str(x0), str(y0), str(x1), str(y1), str(DATA / 'land_frame.geojson'), str(td / 'ne_10m_land' / 'ne_10m_land.shp')], capture_output=True, text=True, env=ENV); assert r.returncode == 0, r.stderr[:300]
    r = subprocess.run([OGR, '-q', '-f', 'GeoJSON', '-spat', str(x0), str(y0), str(x1), str(y1), str(td / 'places.json'), str(td / 'ne_10m_populated_places_simple' / 'ne_10m_populated_places_simple.shp')], capture_output=True, text=True, env=ENV); assert r.returncode == 0, r.stderr[:300]
    places = json.loads((td / 'places.json').read_text(encoding='utf-8'))['features']
land = json.loads((DATA / 'land_frame.geojson').read_text(encoding='utf-8'))['features']; rings = []
for f in land:
    g = f['geometry']; polys = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
    for poly in polys: assert len(poly) == 1, 'a hole in the land'; rings.append(np.array(poly[0], float))
seg_a = np.vstack([r[:-1] for r in rings]); seg_b = np.vstack([r[1:] for r in rings])
def km_to_coast(lon, lat):                                         # distance to the nearest point of the coast (point to segment, local flat plane at the town's latitude)
    k = 6371.0088 * math.pi / 180; c = math.cos(math.radians(lat)); ax, ay = (seg_a[:, 0] - lon) * c * k, (seg_a[:, 1] - lat) * k; bx, by = (seg_b[:, 0] - lon) * c * k, (seg_b[:, 1] - lat) * k
    dx, dy = bx - ax, by - ay; t = np.clip(-(ax * dx + ay * dy) / np.maximum(dx * dx + dy * dy, 1e-12), 0, 1); return float(np.hypot(ax + t * dx, ay + t * dy).min())
rows = []
for f in places:
    p = f['properties']; lon, lat = f['geometry']['coordinates']; name = p['name'] if p['name'].isascii() else p['nameascii']; d = km_to_coast(lon, lat)
    inframe = L.LON0 <= lon <= L.LON1 and L.LAT0 <= lat <= L.LAT1; drawn = inframe and d <= MAX_KM and name not in COUNTRY_NAMED
    rows.append({'name': name, 'lon': round(lon, 5), 'lat': round(lat, 5), 'pop_max': int(p['pop_max']), 'featurecla': p['featurecla'], 'distance_to_coast_km': round(d, 2), 'in_chart': int(inframe), 'drawn': int(drawn), 'note': 'left out: named like a country' if (inframe and d <= MAX_KM and name in COUNTRY_NAMED) else ''})
rows.sort(key=lambda r: -r['pop_max'])
with open(DATA / 'places_frame.csv', 'w', newline='', encoding='utf-8') as fh: w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(rows)
log = {'sources': {n: {'copy': str((DL / n).relative_to(ROOT)), 'sha256': sha(DL / n), 'bytes': (DL / n).stat().st_size, 'source_package_copy': str(SRC[n].relative_to(S))} for n in SRC}, 'clip': L.CLIP, 'land_polygons': len(rings), 'land_vertices': int(sum(len(r) for r in rings)), 'places_in_box': len(rows), 'places_in_chart': sum(r['in_chart'] for r in rows), 'places_drawn': sum(r['drawn'] for r in rows), 'max_km_to_coast': MAX_KM}
(DATA / 'prepare_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8'); print(json.dumps({k: log[k] for k in ('land_polygons', 'land_vertices', 'places_in_box', 'places_in_chart', 'places_drawn')}))
for r in rows:
    if r['in_chart'] and r['distance_to_coast_km'] < 40: print(f"{r['name']:<20}{r['distance_to_coast_km']:>7} km  pop {r['pop_max']:>8}  drawn {r['drawn']} {r['note']}")
