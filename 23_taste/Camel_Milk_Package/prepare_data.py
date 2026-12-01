"""#30DayMapChallenge 2026 | Day 23: Taste | Where the world's camel milk comes from (FAO, 2024). No network.   python -I prepare_data.py

Reads (SHA-256 asserted)
  downloads/faostat/production_crops_livestock/Production_Crops_Livestock_E_All_Data_(Normalized).zip   FAOSTAT "Crops and livestock products", bulk file made 2025-12-23 (fetch_faostat.py)
  downloads/faostat/extracted_production/Production_Crops_Livestock_E_All_Data_(Normalized).csv         the same file unpacked (SHA-256 asserted)
  downloads/natural_earth/countries, boundary_lines, land                                                 Natural Earth 1:10m countries, 1:10m land boundary lines, 1:50m land (copies of the files used on Days 7 and 12)
From the FAOSTAT file: item 1130 "Raw milk of camel", year 2024, element 5510 Production (tonnes) and element 5318 Milk Animals (head), with FAO's flag of each value (A official figure, E estimated value, I value imputed by a receiving agency, X external organisation).
Aggregates (area codes of 5000 and above) are left out, and "China" (code 351, the sum of mainland China, Hong Kong, Macao and Taiwan) is left out in favour of "China, mainland" (code 41); the 29 countries must add up to FAO's own "World" row.
Each country is joined to Natural Earth by its UN M49 number (FAO "Area Code (M49)" = Natural Earth ISO_N3); no names are matched. FAO reports Somalia as one country, so Somalia is drawn from Natural Earth's polygons SOM and SOL together
and the line between the two is not drawn.
A country's circle sits at the area-weighted centroid of its largest polygon (of the two largest, weighted by area, for Somalia), or at Natural Earth's label point if the centroid falls outside the polygon. The circle marks the country, not the place of production.
The Russian Federation (28 tonnes) is outside the frame and is not drawn. Projection: Lambert azimuthal equal-area on a sphere of radius 6,371,007.181 m, centred on 45 E, 20 N, written out below (validate_camel.py compares it with PROJ).
Writes data/camel_milk_2024.csv, data/geometry.npz (projected land rings, boundary lines, circle positions), data/camel_milk_log.json.
"""
import csv, hashlib, json, math, re, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DL, DATA = ROOT / 'downloads', ROOT / 'data'
FZ = DL / 'faostat' / 'production_crops_livestock' / 'Production_Crops_Livestock_E_All_Data_(Normalized).zip'
FC = DL / 'faostat' / 'extracted_production' / 'Production_Crops_Livestock_E_All_Data_(Normalized).csv'
NEC, NEB, NEL = DL / 'natural_earth' / 'countries' / 'ne_10m_admin_0_countries.zip', DL / 'natural_earth' / 'boundary_lines' / 'ne_10m_admin_0_boundary_lines_land.zip', DL / 'natural_earth' / 'land' / 'ne_50m_land.geojson'
SHA = {FZ: 'c5835418c18f9322e7decbd6800f93a216eaae3cdfa31acb08f0518c0c6d6853', FC: 'c4ff713e4b8e0f30eadf5a37632ede4faf95bb8e60c12becd16ef793b0cbac01', NEC: 'ce1ac7036499a0edd641fbc093cd209a98f96a49d2eca8480aaacad35138a7f6', NEB: '16ead035f539c8b6c23650c5845d86ad3556553e7456bdf9b4730210f26aacbe',
       NEL: 'e874b27a51d146452be360cafb3cc50c86001074a67d534113e6534682f9826b'}
R, LON0, LAT0 = 6371007.181, 45.0, 20.0
YEAR, ITEM = '2024', '1130'
MAX_EDGE_DEG = 0.25
WINDOW = (-30.0, -25.0, 130.0, 65.0)                                   # lon/lat window: polygons and lines that touch it are kept (whole)
FLAGS = {'A': 'Official figure', 'E': 'Estimated value', 'I': 'Value imputed by a receiving agency', 'M': 'Missing value; data cannot exist', 'X': 'Figure from external organization'}
OUT_OF_FRAME = {'643'}                                                 # Russian Federation (M49 643): 28 tonnes, centroid far outside the frame
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for p, h in SHA.items():
    assert sha(p) == h, f'{p.name} is not the file this package was built from'
csv.field_size_limit(10 ** 9)
OGR = shutil.which('ogr2ogr', path='/opt/homebrew/bin:/usr/bin:/bin'); assert OGR, 'ogr2ogr (GDAL command-line tools) is needed'


def laea(lon, lat):
    p, p0, dl = np.radians(lat), math.radians(LAT0), np.radians(lon - LON0)
    k = np.sqrt(2.0 / (1.0 + math.sin(p0) * np.sin(p) + math.cos(p0) * np.cos(p) * np.cos(dl)))
    return R * k * np.cos(p) * np.sin(dl), R * k * (math.cos(p0) * np.sin(p) - math.sin(p0) * np.cos(p) * np.cos(dl))


def ogr_csv(src, out, *extra):
    r = subprocess.run([OGR, '-q', '-f', 'CSV', str(out), str(src), *extra], capture_output=True, text=True, env={'PATH': '/opt/homebrew/bin:/usr/bin:/bin', 'GDAL_PAM_ENABLED': 'NO'})
    assert r.returncode == 0, r.stderr[:500]


def densify(a):
    out = [a[:1]]
    for u, v in zip(a[:-1], a[1:]):
        n = int(math.ceil(max(abs(v[0] - u[0]), abs(v[1] - u[1])) / MAX_EDGE_DEG))
        if n > 1: out.append(u + (v - u) * (np.arange(1, n) / n)[:, None])
        out.append(v[None, :])
    return np.concatenate(out)


def parse_poly_wkt(wkt):
    """[[ring, ring, ...] per polygon] as arrays of lon, lat; works for POLYGON, MULTIPOLYGON, LINESTRING and MULTILINESTRING (each line is a one-ring 'polygon')."""
    if wkt.startswith('MULTIPOLYGON'): parts = re.findall(r'\(\((?:[^()]|\)\s*,\s*\()*\)\)', wkt)
    elif wkt.startswith('POLYGON'): parts = [wkt[wkt.index('('):]]
    else: parts = [wkt[wkt.index('('):]]
    return [[np.array([[float(v) for v in pt.split()[:2]] for pt in ring.split(',')], dtype=np.float64) for ring in re.findall(r'\(([^()]+)\)', pw)] for pw in parts]


def area_centroid(xy):
    x, y = xy[:, 0], xy[:, 1]; c = x[:-1] * y[1:] - x[1:] * y[:-1]; a = 0.5 * c.sum()
    return a, ((x[:-1] + x[1:]) * c).sum() / (6 * a), ((y[:-1] + y[1:]) * c).sum() / (6 * a)


def inside(pt, ring):
    x, y = pt; xs, ys = ring[:, 0], ring[:, 1]; x1, y1, x2, y2 = xs[:-1], ys[:-1], xs[1:], ys[1:]
    cond = ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / np.where(y2 == y1, 1, (y2 - y1)) + x1)
    return bool(cond.sum() % 2)


# ---- FAOSTAT
areas = {r['Area Code']: r for r in csv.DictReader(open(FC.parent / 'Production_Crops_Livestock_E_AreaCodes.csv', newline='', encoding='utf-8-sig'))}
prod, anim, world = {}, {}, None
with open(FC, newline='', encoding='utf-8-sig') as fh:
    for r in csv.DictReader(fh):
        if r['Item Code'] != ITEM or r['Year'] != YEAR: continue
        if r['Area'] == 'World' and r['Element Code'] == '5510': world = (float(r['Value']), r['Flag'])
        if int(r['Area Code']) >= 5000 or r['Area Code'] == '351': continue
        if r['Element Code'] == '5510': prod[r['Area Code']] = r
        if r['Element Code'] == '5318': anim[r['Area Code']] = r
assert world and len(prod) == 29, (world, len(prod))
total = sum(float(r['Value']) for r in prod.values()); assert abs(total - world[0]) < 1.0, (total, world)
assert all(r['Unit'] == 't' for r in prod.values()) and all(r['Flag'] in FLAGS for r in prod.values())

# ---- Natural Earth countries: positions of the circles
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    ogr_csv(f'/vsizip/{NEC}/ne_10m_admin_0_countries.shp', td / 'c.csv', '-select', 'ISO_N3,ADM0_A3,NAME,LABEL_X,LABEL_Y', '-lco', 'GEOMETRY=AS_WKT')
    ogr_csv(f'/vsizip/{NEB}/ne_10m_admin_0_boundary_lines_land.shp', td / 'b.csv', '-select', 'ADM0_A3_L,ADM0_A3_R,FEATURECLA', '-lco', 'GEOMETRY=AS_WKT')
    ogr_csv(NEL, td / 'l.csv', '-lco', 'GEOMETRY=AS_WKT')
    crows = list(csv.DictReader(open(td / 'c.csv', newline='', encoding='utf-8')))
    brows = list(csv.DictReader(open(td / 'b.csv', newline='', encoding='utf-8')))
    lrows = list(csv.reader(open(td / 'l.csv', newline='', encoding='utf-8')))[1:]
by_n3 = {}
for r in crows: by_n3.setdefault(r['ISO_N3'].strip(), []).append(r)
sol = [r for r in crows if r['ADM0_A3'] == 'SOL']; assert len(sol) == 1 and sol[0]['ISO_N3'].strip() == '-99'


def country_point(rows_):
    """Area-weighted centroid (projected) of the largest polygon of each given Natural Earth row, in lon/lat; the method used."""
    top = []
    for r in rows_:
        cand = []
        for poly in parse_poly_wkt(r['WKT']):
            ll = densify(poly[0]); x, y = laea(ll[:, 0], ll[:, 1]); a, cx, cy = area_centroid(np.column_stack([x, y])); cand.append((abs(a), cx, cy, np.column_stack([x, y])))
        top.append(max(cand, key=lambda t: t[0]))                                          # the largest polygon of each row
    tot = sum(t[0] for t in top); cx = sum(t[0] * t[1] for t in top) / tot; cy = sum(t[0] * t[2] for t in top) / tot
    if any(inside((cx, cy), t[3]) for t in top): return cx, cy, 'centroid'
    lx, ly = laea(np.array([float(rows_[0]['LABEL_X'])]), np.array([float(rows_[0]['LABEL_Y'])])); return float(lx[0]), float(ly[0]), 'natural earth label point'


out_rows = []
for code, r in sorted(prod.items(), key=lambda kv: -float(kv[1]['Value'])):
    n3 = r['Area Code (M49)'].lstrip("'")
    nes = by_n3.get(n3, []); assert len(nes) == 1, (r['Area'], n3, len(nes))
    rows_ = nes + (sol if n3 == '706' else [])
    if n3 in OUT_OF_FRAME: x = y = None; how = 'not drawn (outside the frame)'
    else: x, y, how = country_point(rows_)
    a = anim.get(code)
    out_rows.append({'area': r['Area'], 'fao_area_code': code, 'm49': n3, 'ne_adm0_a3': nes[0]['ADM0_A3'] + ('+SOL' if n3 == '706' else ''), 'tonnes': float(r['Value']), 'flag': r['Flag'], 'flag_description': FLAGS[r['Flag']],
                     'milk_animals': float(a['Value']) if a else '', 'milk_animals_flag': a['Flag'] if a else '', 'x_m': '' if x is None else round(float(x), 1), 'y_m': '' if y is None else round(float(y), 1), 'position': how})
DATA.mkdir(exist_ok=True)
with open(DATA / 'camel_milk_2024.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(out_rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(out_rows)

# ---- land and boundary lines, projected
def touches(ll):
    return bool(((ll[:, 0] >= WINDOW[0]) & (ll[:, 0] <= WINDOW[2]) & (ll[:, 1] >= WINDOW[1]) & (ll[:, 1] <= WINDOW[3])).any())
land = []
for row in lrows:
    for poly in parse_poly_wkt(row[0]):
        ring = poly[0]
        if len(ring) >= 4 and touches(ring): land.append(ring)
land_xy = []
for ring in land:
    ll = densify(ring); x, y = laea(ll[:, 0], ll[:, 1]); land_xy.append(np.column_stack([x, y]).astype(np.float32))
lines, skipped, classes = [], 0, {}
for r in brows:
    pair = {r['ADM0_A3_L'], r['ADM0_A3_R']}
    if pair == {'SOM', 'SOL'}: skipped += 1; continue
    for poly in parse_poly_wkt(r['WKT']):
        ll = poly[0]
        if len(ll) >= 2 and touches(ll):
            d = densify(ll); x, y = laea(d[:, 0], d[:, 1]); lines.append(np.column_stack([x, y]).astype(np.float32)); classes[r['FEATURECLA']] = classes.get(r['FEATURECLA'], 0) + 1
assert skipped >= 1, 'the Somalia-Somaliland line was not found'
pack = lambda arrs: (np.concatenate(arrs), np.concatenate([[0], np.cumsum([len(a) for a in arrs])]).astype(np.int64))
lxy, loff = pack(land_xy); bxy, boff = pack(lines)
np.savez_compressed(DATA / 'geometry.npz', land_xy=lxy, land_off=loff, line_xy=bxy, line_off=boff)

top2 = out_rows[0]['tonnes'] + out_rows[1]['tonnes']; off_t = sum(r['tonnes'] for r in out_rows if r['flag'] == 'A')
log = {'fao_item': 'Raw milk of camel (1130)', 'year': int(YEAR), 'countries': len(out_rows), 'world_t': world[0], 'world_flag': world[1], 'sum_of_countries_t': round(total, 2), 'flags': {f: sum(1 for r in out_rows if r['flag'] == f) for f in FLAGS if any(r['flag'] == f for r in out_rows)},
       'official_countries': [r['area'] for r in out_rows if r['flag'] == 'A'], 'official_t': round(off_t, 2), 'official_share_pct': round(100 * off_t / total, 1), 'two_largest': [out_rows[0]['area'], out_rows[1]['area']], 'two_largest_t': round(top2, 2),
       'two_largest_share_pct': round(100 * top2 / total, 1), 'two_largest_flags': [out_rows[0]['flag'], out_rows[1]['flag']], 'not_drawn': [r['area'] for r in out_rows if r['x_m'] == ''], 'positions_by_label_point': [r['area'] for r in out_rows if r['position'] == 'natural earth label point'],
       'projection': {'name': 'Lambert azimuthal equal-area, sphere', 'radius_m': R, 'lon0': LON0, 'lat0': LAT0}, 'land_rings': len(land_xy), 'land_vertices': int(loff[-1]), 'boundary_lines': len(lines), 'boundary_line_classes': classes, 'somalia_somaliland_lines_not_drawn': skipped,
       'faostat_flags': FLAGS}
(DATA / 'camel_milk_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps({k: v for k, v in log.items() if k != 'faostat_flags'}, indent=1))
for r in out_rows: print(f"{r['area']:24s}{r['tonnes']:>12,.0f} {r['flag']}  {r['ne_adm0_a3']:8s} {r['position']:28s} x {r['x_m']!s:>10} y {r['y_m']!s:>10}")
