"""Day 16 (Collaborative map) | Africa's big cities and the people who mapped them: the base map and the city positions. No network.   python -I prepare_geometry.py

Inputs (read only, SHA-256 asserted; Natural Earth files downloaded for Day 12, read by path)
  countries 5.1.1 (which units are African; land), boundary lines 5.1.0 (borders), lakes 5.0.0, and data/cities.json made by select_cities.py
Tools: ogr2ogr and gdaltransform from the GDAL command-line tools, Python standard library, numpy.
Method
  projection  Lambert azimuthal equal-area centred on 20 E, 2 N (areas are true; distances and shapes are bent a little away from the centre).
  land        the exterior rings of Natural Earth's African country units (Natural Earth puts Somaliland in its own unit; every unit is drawn the same way).
  coast       the outline of all African units joined, as a line, so no line is drawn between Africa and its neighbours except where the sea is.
  borders     boundary lines whose two sides are both African units, with Natural Earth's own class (international: solid; the lines it classes as disputed or indefinite: dashed, with no words on the map).
  lakes       Natural Earth lakes that touch the African box, exterior rings only (islands inside lakes are not drawn).
  cities      the Natural Earth point of each kept city, projected.
Writes data/base.npz and data/geometry_log.json.
"""
import csv, hashlib, json, re, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
NE = ROOT.parents[1] / '12_power' / 'East_Africa_Wind_Package' / 'downloads' / 'natural_earth'
IN = {'countries': (NE / 'admin_0_countries' / 'ne_10m_admin_0_countries.zip', 'ce1ac7036499a0edd641fbc093cd209a98f96a49d2eca8480aaacad35138a7f6', 'ne_10m_admin_0_countries.shp'),
      'borders': (NE / 'admin_0_boundary_lines_land' / 'ne_10m_admin_0_boundary_lines_land.zip', '16ead035f539c8b6c23650c5845d86ad3556553e7456bdf9b4730210f26aacbe', 'ne_10m_admin_0_boundary_lines_land.shp'),
      'lakes': (NE / 'lakes' / 'ne_10m_lakes.zip', '0803a06f', 'ne_10m_lakes.shp')}
PROJ = '+proj=laea +lat_0=2 +lon_0=20 +datum=WGS84 +units=m'
LL = '+proj=longlat +datum=WGS84'
BOX = ('-26', '-40', '60', '42')
CLASS = {'International boundary (verify)': 0, 'Disputed (please verify)': 1, 'Indefinite (please verify)': 2, 'Line of control (please verify)': 1}                 # classes 1 and 2 are drawn dashed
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
    up = wkt.lstrip().upper(); out = []
    body = wkt[wkt.index('('):]
    polys, depth, cur, buf = [], 0, None, ''
    # split on polygon level: in a MULTIPOLYGON a polygon is at depth 2, a ring at depth 3
    multi = up.startswith('MULTIPOLYGON'); pd = 2 if multi else 1; rd = pd + 1
    i = 0; rings = None; ring_start = None
    for i, ch in enumerate(body):
        if ch == '(':
            depth += 1
            if depth == pd: rings = []
            if depth == rd: ring_start = i + 1
        elif ch == ')':
            if depth == rd:
                pts = np.array([[float(v) for v in p.split()[:2]] for p in body[ring_start:i].split(',')], dtype=np.float64); rings.append(pts)
            if depth == pd and rings is not None:
                polys.append(rings); rings = None
            depth -= 1
    return polys


with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    src = lambda k: f'/vsizip/{IN[k][0]}/{IN[k][2]}'
    run(['ogr2ogr', '-q', '-f', 'GPKG', str(td / 'c.gpkg'), src('countries'), '-where', "CONTINENT='Africa'", '-clipsrc', *BOX, '-t_srs', PROJ, '-select', 'ADM0_A3,NAME', '-nln', 'countries', '-nlt', 'PROMOTE_TO_MULTI'])
    run(['ogr2ogr', '-q', '-f', 'CSV', str(td / 'land.csv'), str(td / 'c.gpkg'), '-lco', 'GEOMETRY=AS_WKT', '-select', 'ADM0_A3'])
    run(['ogr2ogr', '-q', '-f', 'CSV', str(td / 'coast.csv'), str(td / 'c.gpkg'), '-dialect', 'SQLITE', '-sql', 'SELECT ST_Boundary(ST_Union(geom)) AS geom FROM countries', '-lco', 'GEOMETRY=AS_WKT'])
    african = [r['ADM0_A3'] for r in csv.DictReader(open(td / 'land.csv', newline='', encoding='utf-8'))]
    names = ','.join(f"'{a}'" for a in sorted(set(african)))
    run(['ogr2ogr', '-q', '-f', 'CSV', str(td / 'borders.csv'), src('borders'), '-clipsrc', *BOX, '-t_srs', PROJ, '-where', f'ADM0_A3_L IN ({names}) AND ADM0_A3_R IN ({names})', '-select', 'FEATURECLA', '-lco', 'GEOMETRY=AS_WKT'])
    run(['ogr2ogr', '-q', '-f', 'CSV', str(td / 'lakes.csv'), src('lakes'), '-clipsrc', *BOX, '-t_srs', PROJ, '-select', 'name', '-lco', 'GEOMETRY=AS_WKT'])
    def read(name, key=None):
        out = []
        with open(td / name, newline='', encoding='utf-8') as fh:
            rd = csv.reader(fh); head = next(rd)
            for row in rd:
                out.append((row[0], row[head.index(key)] if key else None))
        return out
    land = [polygons(w)[k][0] for w, _ in read('land.csv') for k in range(len(polygons(w)))]
    lakes = [pg[0] for w, _ in read('lakes.csv') for pg in polygons(w)]
    coast = []
    for w, _ in read('coast.csv'):
        coast += [np.array([[float(v) for v in p.split()[:2]] for p in part.split(',')], dtype=np.float64) for part in re.findall(r'\(([^()]+)\)', w)]
    borders, bclass = [], []
    for w, cl in read('borders.csv', 'FEATURECLA'):
        for part in re.findall(r'\(([^()]+)\)', w):
            borders.append(np.array([[float(v) for v in p.split()[:2]] for p in part.split(',')], dtype=np.float64)); bclass.append(CLASS[cl])
    cities = json.loads((ROOT / 'data' / 'cities.json').read_text(encoding='utf-8'))['cities']
    pts = run(['gdaltransform', '-s_srs', LL, '-t_srs', PROJ], input=''.join(f"{c['lon']!r} {c['lat']!r}\n" for c in cities)).stdout.strip().splitlines()
    cxy = np.array([[float(v) for v in l.split()[:2]] for l in pts]); assert len(cxy) == len(cities)

pack = lambda arrs: (np.concatenate(arrs).astype(np.float32), np.concatenate([[0], np.cumsum([len(a) for a in arrs])]).astype(np.int64))
lx, lo = pack(land); kx, ko = pack(lakes); cx, co = pack(coast); bx, bo = pack(borders)
allc = np.concatenate(coast); ext = [float(allc[:, 0].min()), float(allc[:, 0].max()), float(allc[:, 1].min()), float(allc[:, 1].max())]
np.savez_compressed(ROOT / 'data' / 'base.npz', land_xy=lx, land_off=lo, lake_xy=kx, lake_off=ko, coast_xy=cx, coast_off=co, border_xy=bx, border_off=bo, border_class=np.array(bclass, np.uint8), city_xy=cxy, city_id=np.array([c['id'] for c in cities]), extent=np.array(ext))
log = {'projection': PROJ, 'african_units_drawn': len(set(african)), 'land_rings': len(land), 'lakes': len(lakes), 'coast_lines': len(coast), 'border_lines_by_class_0_solid_1_2_dashed': {str(v): int(sum(1 for c in bclass if c == v)) for v in (0, 1, 2)},
       'africa_extent_m': {'x': ext[:2], 'y': ext[2:]}, 'extent_km': [round((ext[1] - ext[0]) / 1000), round((ext[3] - ext[2]) / 1000)], 'cities_projected': len(cxy), 'inputs_sha256': {IN[k][0].name: sha(IN[k][0]) for k in IN}}
(ROOT / 'data' / 'geometry_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps(log, indent=1))
