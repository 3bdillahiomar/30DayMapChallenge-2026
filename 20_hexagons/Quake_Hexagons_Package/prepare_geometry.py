"""Day 20 (Hexagons) | Earthquakes in the Horn of Africa and Arabia, 1973 to 2025: the base map and the hexagons. No network.   python -I prepare_geometry.py

Inputs (read only, SHA-256 asserted; Natural Earth files downloaded earlier in this series and read by path)
  ../../12_power/East_Africa_Wind_Package/downloads/natural_earth/   admin_0_countries, admin_0_boundary_lines_land, lakes, populated_places_simple (Day 12)
  ../../15_inside_out/Sea_Floor_Package/downloads/natural_earth/geography_marine_polys/   sea names (Day 15)
Tools: ogr2ogr and gdaltransform from the GDAL command-line tools, Python standard library, numpy.
Method
  frame       the box of the map: 28 to 62 E, 5 S to 24 N (the same frame as Day 19). Its edges are densified (a point every 0.1 degree) and projected, so the frame is the true box. The earthquakes were asked for in a
              larger box (see fetch_usgs.py) so that every hexagon that touches the frame is counted in full; hexagons are drawn clipped to the frame.
  projection  Lambert azimuthal equal-area centred on 45 E, 9.5 N, the middle of the box (areas are true; shapes and distances are bent a little away from the centre).
  land        exterior rings of every Natural Earth country unit inside a margin box (20 to 70 E, 15 S to 32 N), projected. Natural Earth puts Somaliland in its own unit; every unit is drawn the same way.
  coast       the outline of all those units joined, as a line.
  borders     Natural Earth's land boundary lines inside the margin box with its own class (international: solid; the lines it classes as disputed, indefinite or line of control: dashed, with no words).
  lakes       Natural Earth lakes inside the margin box, exterior rings only.
  hexagons    a grid of regular hexagons, flat side up, with a side of HEX_SIDE_KM (so every cell has the same area, 3 x sqrt(3) / 2 x side squared) laid on the projected plane with a cell centre at the projection's
              origin. Each earthquake of data/events.csv is projected and put in the hexagon that contains it (axial coordinates, cube rounding). The count in each hexagon, its largest magnitude, and the first and
              last year are kept. As an independent check, every event is also given to the nearest hexagon centre by brute force; the two assignments must be identical.
  names       six places and the island of Socotra (positions from Natural Earth's places file, projected) and four sea names at positions chosen by hand and asserted to lie inside the Natural Earth
              area of that name (Socotra: inside the Yemen unit).
Writes data/base.npz and data/geometry_log.json.
"""
import csv, hashlib, json, re, shutil, subprocess, tempfile
from pathlib import Path
import math
import numpy as np
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parent
NE12 = ROOT.parents[1] / '12_power' / 'East_Africa_Wind_Package' / 'downloads' / 'natural_earth'
NE15 = ROOT.parents[1] / '15_inside_out' / 'Sea_Floor_Package' / 'downloads' / 'natural_earth'
IN = {'countries': (NE12 / 'admin_0_countries' / 'ne_10m_admin_0_countries.zip', 'ce1ac7036499a0edd641fbc093cd209a98f96a49d2eca8480aaacad35138a7f6', 'ne_10m_admin_0_countries'),
      'borders': (NE12 / 'admin_0_boundary_lines_land' / 'ne_10m_admin_0_boundary_lines_land.zip', '16ead035f539c8b6c23650c5845d86ad3556553e7456bdf9b4730210f26aacbe', 'ne_10m_admin_0_boundary_lines_land'),
      'lakes': (NE12 / 'lakes' / 'ne_10m_lakes.zip', '0803a06f', 'ne_10m_lakes'),
      'places': (NE12 / 'populated_places_simple' / 'ne_10m_populated_places_simple.zip', '2963ee08f7743f13f37d5243acd77a2f7a510e26a36c7e04b920f1b381f2b251', 'ne_10m_populated_places_simple'),
      'seas': (NE15 / 'geography_marine_polys' / 'ne_10m_geography_marine_polys.zip', 'a2d3395904c41e718e02c3ec5bc988712164c524c236fad32d95d282ca303b2a', 'ne_10m_geography_marine_polys')}
LON0, LON1, LAT0, LAT1 = 28.0, 62.0, -5.0, 24.0                                  # the box of the records
MARGIN = ('20', '-15', '70', '32')
PROJ = '+proj=laea +lat_0=9.5 +lon_0=45 +datum=WGS84 +units=m'
LL = '+proj=longlat +datum=WGS84'
CLASS = {'International boundary (verify)': 0, 'Disputed (please verify)': 1, 'Indefinite (please verify)': 2, 'Line of control (please verify)': 1}   # classes 1 and 2 are drawn dashed
PLACES = ['Hargeisa', 'Addis Ababa', 'Mogadishu', 'Nairobi', 'Khartoum', 'Sanaa', 'Salalah', 'Juba']
HEX_SIDE_KM = 50.0
SEAS = {'Red Sea': (38.8, 20.2), 'Gulf of Aden': (47.2, 12.3), 'Arabian Sea': (58.0, 14.0), 'INDIAN OCEAN': (55.5, -1.5)}          # name in Natural Earth: a point inside its area
SOCOTRA = (54.0, 12.5)
env = {'GDAL_PAM_ENABLED': 'NO', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for k, (p, h, _) in IN.items():
    assert sha(p).startswith(h), f'{p.name} is not the file this package was built from'
csv.field_size_limit(10 ** 9)
tool = lambda n: shutil.which(n, path=env['PATH'])
assert tool('ogr2ogr') and tool('gdaltransform')


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, **kw)
    assert r.returncode == 0, (cmd[:4], r.stderr[:500])
    return r


def polygons(wkt):
    """[[ring, hole, ...], ...] as arrays, from a POLYGON / MULTIPOLYGON string (parentheses counted)."""
    body = wkt[wkt.index('('):]; multi = wkt.lstrip().upper().startswith('MULTIPOLYGON'); pd = 2 if multi else 1; rd = pd + 1
    polys, depth, rings, ring_start = [], 0, None, None
    for i, ch in enumerate(body):
        if ch == '(':
            depth += 1
            if depth == pd: rings = []
            if depth == rd: ring_start = i + 1
        elif ch == ')':
            if depth == rd: rings.append(np.array([[float(v) for v in p.split()[:2]] for p in body[ring_start:i].split(',')], dtype=np.float64))
            if depth == pd and rings is not None: polys.append(rings); rings = None
            depth -= 1
    return polys


def lines(wkt):
    return [np.array([[float(v) for v in p.split()[:2]] for p in part.split(',')], dtype=np.float64) for part in re.findall(r'\(([^()]+)\)', wkt)]


def project(pts_lonlat):
    out = run(['gdaltransform', '-s_srs', LL, '-t_srs', PROJ], input=''.join(f'{float(a)!r} {float(b)!r}\n' for a, b in pts_lonlat)).stdout.strip().splitlines()
    return np.array([[float(v) for v in l.split()[:2]] for l in out])


def unproject(pts_xy):
    out = run(['gdaltransform', '-s_srs', PROJ, '-t_srs', LL], input=''.join(f'{float(a)!r} {float(b)!r}\n' for a, b in pts_xy)).stdout.strip().splitlines()
    return np.array([[float(v) for v in l.split()[:2]] for l in out])


with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    src = lambda k: f'/vsizip/{IN[k][0]}/{IN[k][2]}.shp'
    run(['ogr2ogr', '-q', '-f', 'GPKG', str(td / 'c.gpkg'), src('countries'), '-clipsrc', *MARGIN, '-t_srs', PROJ, '-select', 'ADM0_A3', '-nln', 'countries', '-nlt', 'PROMOTE_TO_MULTI'])
    run(['ogr2ogr', '-q', '-f', 'CSV', str(td / 'land.csv'), str(td / 'c.gpkg'), '-lco', 'GEOMETRY=AS_WKT', '-select', 'ADM0_A3'])
    run(['ogr2ogr', '-q', '-f', 'CSV', str(td / 'coast.csv'), str(td / 'c.gpkg'), '-dialect', 'SQLITE', '-sql', 'SELECT ST_Boundary(ST_Union(geom)) AS geom FROM countries', '-lco', 'GEOMETRY=AS_WKT'])
    run(['ogr2ogr', '-q', '-f', 'CSV', str(td / 'borders.csv'), src('borders'), '-clipsrc', *MARGIN, '-t_srs', PROJ, '-select', 'FEATURECLA', '-lco', 'GEOMETRY=AS_WKT'])
    run(['ogr2ogr', '-q', '-f', 'CSV', str(td / 'lakes.csv'), src('lakes'), '-clipsrc', *MARGIN, '-t_srs', PROJ, '-select', 'name', '-lco', 'GEOMETRY=AS_WKT'])
    run(['ogr2ogr', '-q', '-f', 'CSV', str(td / 'places.csv'), src('places'), '-where', 'name IN (' + ','.join(f"'{n}'" for n in PLACES) + ')', '-select', 'name,adm0name,pop_max,latitude,longitude'])
    rd = lambda n: list(csv.reader(open(td / n, newline='', encoding='utf-8')))
    land = [pg[0] for row in rd('land.csv')[1:] for pg in polygons(row[0])]
    lakes = [pg[0] for row in rd('lakes.csv')[1:] for pg in polygons(row[0])]
    coast = [a for row in rd('coast.csv')[1:] for a in lines(row[0])]
    borders, bclass = [], []
    head = rd('borders.csv')[0]
    for row in rd('borders.csv')[1:]:
        cl = CLASS[row[head.index('FEATURECLA')]]
        for a in lines(row[0]): borders.append(a); bclass.append(cl)
    pl = {r['name']: r for r in csv.DictReader(open(td / 'places.csv', newline='', encoding='utf-8'))}
    assert sorted(pl) == sorted(PLACES), sorted(pl)
    # the hand-placed names must lie inside the Natural Earth area of that name
    def inside(layer, key, lon, lat):
        sql = f"SELECT {key} FROM {layer} WHERE ST_Contains(geometry, MakePoint({lon!r},{lat!r},4326))"
        return [l for l in run(['ogr2ogr', '-q', '-f', 'CSV', '/vsistdout/', src('seas' if layer.endswith('marine_polys') else 'countries'), '-dialect', 'SQLITE', '-sql', sql]).stdout.splitlines()[1:]]
    for name, (lo, la) in SEAS.items():
        got = inside('ne_10m_geography_marine_polys', 'name', lo, la); assert name in got, (name, got)
    assert 'YEM' in inside('ne_10m_admin_0_countries', 'ADM0_A3', *SOCOTRA), 'Socotra point is not inside the Yemen unit'

edge = ([(x, LAT0) for x in np.arange(LON0, LON1, 0.1)] + [(LON1, y) for y in np.arange(LAT0, LAT1, 0.1)] + [(x, LAT1) for x in np.arange(LON1, LON0, -0.1)] + [(LON0, y) for y in np.arange(LAT1, LAT0, -0.1)])
frame = project(edge)
pxy = project([(float(pl[n]['longitude']), float(pl[n]['latitude'])) for n in PLACES])
sxy = project(list(SEAS.values())); sox = project([SOCOTRA])
ev = list(csv.DictReader(open(ROOT / 'data' / 'events.csv', newline='', encoding='utf-8')))
elog = json.loads((ROOT / 'data' / 'events_log.json').read_text(encoding='utf-8'))
assert len(ev) == elog['events']
exy = project([(float(e['longitude']), float(e['latitude'])) for e in ev]); emag = np.array([float(e['mag']) for e in ev]); eyr = np.array([int(e['time'][:4]) for e in ev])
S = HEX_SIDE_KM * 1000.0
def cell_of(x, y):
    # flat-top hexagons, axial coordinates (q, r), cube rounding
    q = (2.0 / 3.0 * x) / S; r = (-1.0 / 3.0 * x + math.sqrt(3) / 3.0 * y) / S
    cx, cz = q, r; cy = -cx - cz; rx, ry, rz = np.round(cx), np.round(cy), np.round(cz)
    dx, dy, dz = abs(rx - cx), abs(ry - cy), abs(rz - cz)
    fix_x = (dx > dy) & (dx > dz); fix_y = (~fix_x) & (dy > dz)
    rx = np.where(fix_x, -ry - rz, rx); rz = np.where(~fix_x & ~fix_y, -rx - ry, rz)
    return rx.astype(int), rz.astype(int)
centre = lambda q, r: (S * 1.5 * q, S * math.sqrt(3) * (r + q / 2.0))
eq, er = cell_of(exy[:, 0], exy[:, 1])
cells = {}
for i in range(len(ev)):
    k = (int(eq[i]), int(er[i])); c = cells.setdefault(k, [0, 0.0, 9999, 0]); c[0] += 1; c[1] = max(c[1], float(emag[i])); c[2] = min(c[2], int(eyr[i])); c[3] = max(c[3], int(eyr[i]))
keys = sorted(cells)
hq = np.array([k[0] for k in keys]); hr = np.array([k[1] for k in keys]); hxy = np.array([centre(*k) for k in keys]); hll = unproject(hxy); hn = np.array([cells[k][0] for k in keys]); hmax = np.array([cells[k][1] for k in keys]); hy0 = np.array([cells[k][2] for k in keys]); hy1 = np.array([cells[k][3] for k in keys])
# independent check: nearest hexagon centre by brute force among all centres in a window around the events
qs, rs = np.meshgrid(np.arange(eq.min() - 2, eq.max() + 3), np.arange(er.min() - 2, er.max() + 3)); allc = np.array([centre(q, r) for q, r in zip(qs.ravel(), rs.ravel())]); allk = list(zip(qs.ravel().tolist(), rs.ravel().tolist()))
near = np.argmin(((exy[:, None, :] - allc[None, :, :]) ** 2).sum(axis=2), axis=1); nk = [allk[j] for j in near]
assert nk == list(zip(eq.tolist(), er.tolist())), 'the axial assignment and the nearest-centre assignment differ'
frame_path = MPath(frame)
cell_area_km2 = 1.5 * math.sqrt(3) * HEX_SIDE_KM ** 2
inside_frame = int(sum(frame_path.contains_point(centre(q, r)) for q, r in allk))
inside_with_events = int(sum(frame_path.contains_point(tuple(xy)) for xy in hxy))

pack = lambda arrs: (np.concatenate(arrs).astype(np.float32), np.concatenate([[0], np.cumsum([len(a) for a in arrs])]).astype(np.int64))
lx, lo = pack(land); kx, ko = pack(lakes); cx, co = pack(coast); bx, bo = pack(borders)
np.savez_compressed(ROOT / 'data' / 'base.npz', land_xy=lx, land_off=lo, lake_xy=kx, lake_off=ko, coast_xy=cx, coast_off=co, border_xy=bx, border_off=bo, border_class=np.array(bclass, np.uint8), frame_xy=frame,
                    place_names=np.array(PLACES), place_xy=pxy, sea_names=np.array(list(SEAS)), sea_xy=sxy, socotra_xy=sox, hex_q=hq, hex_r=hr, hex_xy=hxy, hex_lonlat=hll, hex_n=hn, hex_max_mag=hmax, hex_first_year=hy0, hex_last_year=hy1, event_xy=exy, event_mag=emag, event_year=eyr, event_q=eq, event_r=er)
ext = [float(frame[:, 0].min()), float(frame[:, 0].max()), float(frame[:, 1].min()), float(frame[:, 1].max())]
log = {'projection': PROJ, 'frame_box_lonlat': [LON0, LON1, LAT0, LAT1], 'frame_points': len(frame), 'frame_extent_m': {'x': ext[:2], 'y': ext[2:]}, 'frame_extent_km': [round((ext[1] - ext[0]) / 1000), round((ext[3] - ext[2]) / 1000)],
       'land_rings': len(land), 'lakes': len(lakes), 'coast_lines': len(coast), 'border_lines_by_class_0_solid_1_2_dashed': {str(v): int(sum(1 for c in bclass if c == v)) for v in (0, 1, 2)},
       'places': {n: {'country_unit': pl[n]['adm0name'], 'pop_max': int(float(pl[n]['pop_max'])), 'lat': float(pl[n]['latitude']), 'lon': float(pl[n]['longitude'])} for n in PLACES},
       'hexagons': {'side_km': HEX_SIDE_KM, 'area_km2': round(cell_area_km2, 1), 'cells_with_events': len(keys), 'events': int(hn.sum()), 'most_events_in_one_cell': int(hn.max()), 'cells_with_events_inside_the_frame_by_centre': inside_with_events,
                 'cells_in_the_frame_by_centre': inside_frame, 'independent_nearest_centre_assignment_identical': True, 'count_distribution': {str(k): int(v) for k, v in sorted(__import__('collections').Counter(hn.tolist()).items())}},
       'sea_name_points_lonlat': {k: list(v) for k, v in SEAS.items()}, 'socotra_point_lonlat': list(SOCOTRA), 'names_asserted_inside_their_natural_earth_area': True,
       'inputs_sha256': {IN[k][0].name: sha(IN[k][0]) for k in IN}}
(ROOT / 'data' / 'geometry_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps({k: v for k, v in log.items() if k not in ('inputs_sha256', 'places')}, indent=1))
