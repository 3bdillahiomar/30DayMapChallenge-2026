"""#30DayMapChallenge 2026 | Day 22: Projections | The world measured from Hargeisa: project the land and the cities onto an azimuthal equidistant map centred on Hargeisa. No network.   python -I prepare_data.py

Reads (SHA-256 asserted; copies of the files in the Day 7 and Day 12 packages, Natural Earth, public domain; terms page read 2026-11-18)
  downloads/natural_earth/land/ne_50m_land.geojson                                  Natural Earth 1:50m land (1,420 polygons)
  downloads/natural_earth/populated_places_simple/ne_10m_populated_places_simple.zip   Natural Earth 1:10m populated places, version 5.1.2 (7,342 points)
The centre is Natural Earth's own point for Hargeisa (9.560022 N, 44.065310 E). The projection is the azimuthal equidistant projection on a sphere of radius 6,371,007.181 m (the authalic radius of the WGS 84 ellipsoid), written out below:
for a point at angular distance c and azimuth az from the centre, x = R c sin(az), y = R c cos(az). Distance and direction from the centre are true; every straight line through the centre is a great circle.
Rings of land are cut into pieces of at most 0.25 degrees (the edges of the data are straight in longitude and latitude) before they are projected. Land is kept as polygons with their holes.
Tools: ogr2ogr from the GDAL command-line tools on PATH, numpy.
Writes data/land.npz (projected rings in metres), data/cities.csv (the labelled places: position, bearing, distance by the projection), data/projection_log.json.
"""
import csv, hashlib, json, math, re, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
NE, DATA = ROOT / 'downloads' / 'natural_earth', ROOT / 'data'
LAND = NE / 'land' / 'ne_50m_land.geojson'
PLACES = NE / 'populated_places_simple' / 'ne_10m_populated_places_simple.zip'
SHA = {LAND: 'e874b27a51d146452be360cafb3cc50c86001074a67d534113e6534682f9826b', PLACES: '2963ee08f7743f13f37d5243acd77a2f7a510e26a36c7e04b920f1b381f2b251'}
R = 6371007.181                                                       # m, authalic radius of WGS 84
MAX_EDGE_DEG = 0.25
CITIES = [('Nairobi', 'KEN'), ('Cairo', 'EGY'), ('Dubai', 'ARE'), ('Mumbai', 'IND'), ('Johannesburg', 'ZAF'), ('Lagos', 'NGA'), ('London', 'GBR'), ('Moscow', 'RUS'), ('Beijing', 'CHN'), ('Tokyo', 'JPN'),
          ('Sydney', 'AUS'), ('São Paulo', 'BRA'), ('Toronto', 'CAN'), ('Los Angeles', 'USA')]      # my selection, not a ranking and not a sample; (Natural Earth name, ADM0_A3)
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for p, h in SHA.items():
    assert sha(p) == h, f'{p.name} is not the file this package was built from'
OGR = shutil.which('ogr2ogr', path='/opt/homebrew/bin:/usr/bin:/bin'); assert OGR, 'ogr2ogr (GDAL command-line tools) is needed'
csv.field_size_limit(10 ** 9)


def ogr_csv(src, out, *extra):
    r = subprocess.run([OGR, '-q', '-f', 'CSV', str(out), str(src), *extra], capture_output=True, text=True, env={'PATH': '/opt/homebrew/bin:/usr/bin:/bin', 'GDAL_PAM_ENABLED': 'NO'})
    assert r.returncode == 0, r.stderr[:500]


def project(lon, lat, lon0, lat0):
    """Azimuthal equidistant on the sphere. lon, lat in degrees (arrays); returns x, y in metres and the angular distance c in radians."""
    p, p0, dl = np.radians(lat), math.radians(lat0), np.radians(lon - lon0)
    a = np.cos(p) * np.sin(dl)
    b = math.cos(p0) * np.sin(p) - math.sin(p0) * np.cos(p) * np.cos(dl)
    cosc = math.sin(p0) * np.sin(p) + math.cos(p0) * np.cos(p) * np.cos(dl)
    c = np.arctan2(np.hypot(a, b), cosc)                              # stable for small and for large c
    az = np.arctan2(a, b)
    return R * c * np.sin(az), R * c * np.cos(az), c


def densify(ring):
    """Insert points so that no edge is longer than MAX_EDGE_DEG in longitude or latitude."""
    out = [ring[:1]]
    for a, b in zip(ring[:-1], ring[1:]):
        n = int(math.ceil(max(abs(b[0] - a[0]), abs(b[1] - a[1])) / MAX_EDGE_DEG))
        if n > 1:
            t = (np.arange(1, n) / n)[:, None]; out.append(a + (b - a) * t)
        out.append(b[None, :])
    return np.concatenate(out)


with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    ogr_csv(f'/vsizip/{PLACES}/ne_10m_populated_places_simple.shp', td / 'places.csv', '-select', 'name,adm0_a3,featurecla,pop_max,latitude,longitude')
    ogr_csv(LAND, td / 'land.csv', '-lco', 'GEOMETRY=AS_WKT')
    places = list(csv.DictReader(open(td / 'places.csv', newline='', encoding='utf-8')))
    land_rows = list(csv.reader(open(td / 'land.csv', newline='', encoding='utf-8')))

hg = [r for r in places if r['name'] == 'Hargeisa']; assert len(hg) == 1, hg
LAT0, LON0 = float(hg[0]['latitude']), float(hg[0]['longitude'])
rows = []
for name, a3 in CITIES:
    m = [r for r in places if r['name'] == name and r['adm0_a3'] == a3]; assert len(m) == 1, (name, a3, len(m))
    rows.append(m[0])
lon = np.array([float(r['longitude']) for r in rows]); lat = np.array([float(r['latitude']) for r in rows])
x, y, c = project(lon, lat, LON0, LAT0)
# distance a second way: haversine on the same sphere
p1, p2, dl = math.radians(LAT0), np.radians(lat), np.radians(lon - LON0)
hav = 2 * R * np.arcsin(np.sqrt(np.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2))
assert np.allclose(np.hypot(x, y), hav, atol=1.0, rtol=0), 'projected distance and haversine distance differ'
bearing = (np.degrees(np.arctan2(x, y)) + 360) % 360
DATA.mkdir(exist_ok=True)
with open(DATA / 'cities.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['name', 'adm0_a3', 'natural_earth_class', 'longitude', 'latitude', 'x_m', 'y_m', 'distance_km_sphere', 'bearing_deg'])
    for r, xx, yy, d, b in zip(rows, x, y, hav, bearing):
        w.writerow([r['name'], r['adm0_a3'], r['featurecla'], r['longitude'], r['latitude'], round(float(xx), 1), round(float(yy), 1), round(float(d) / 1000, 3), round(float(b), 2)])

# ---- land: polygons with holes, densified, projected
rings, ring_poly, ring_hole, npoly = [], [], [], 0
for row in land_rows[1:]:
    wkt = row[0]; assert wkt.startswith(('POLYGON', 'MULTIPOLYGON')), wkt[:30]
    polys = re.findall(r'\(\((?:[^()]|\)\s*,\s*\()*\)\)', wkt) if wkt.startswith('MULTI') else [wkt[wkt.index('('):]]
    for pw in polys:
        for k, part in enumerate(re.findall(r'\(([^()]+)\)', pw)):
            ll = np.array([[float(v) for v in pt.split()[:2]] for pt in part.split(',')], dtype=np.float64)
            if len(ll) < 4: continue
            ll = densify(ll); px, py, _ = project(ll[:, 0], ll[:, 1], LON0, LAT0); xy = np.column_stack([px, py])
            rings.append(xy.astype(np.float32)); ring_poly.append(npoly); ring_hole.append(k > 0)
        npoly += 1
off = np.concatenate([[0], np.cumsum([len(a) for a in rings])]).astype(np.int64)
np.savez_compressed(DATA / 'land.npz', xy=np.concatenate(rings), offsets=off, ring_poly=np.array(ring_poly, np.int32), ring_hole=np.array(ring_hole, bool))
rmax = max(float(np.hypot(a[:, 0], a[:, 1]).max()) for a in rings)
log = {'centre': {'name': 'Hargeisa', 'source': 'Natural Earth populated places 5.1.2', 'lat': LAT0, 'lon': LON0}, 'sphere_radius_m': R, 'rim_km': round(math.pi * R / 1000, 3), 'land_features': len(land_rows) - 1, 'land_polygons': npoly, 'land_rings': len(rings),
       'land_holes': int(sum(ring_hole)), 'land_vertices_after_densifying': int(off[-1]), 'max_edge_deg': MAX_EDGE_DEG, 'farthest_land_vertex_km': round(rmax / 1000, 1), 'cities': [r['name'] for r in rows],
       'antipode': {'lat': round(-LAT0, 6), 'lon': round(LON0 - 180 if LON0 > 0 else LON0 + 180, 6)}}
(DATA / 'projection_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps(log, indent=1)); print(open(DATA / 'cities.csv', encoding='utf-8').read())
