"""#30DayMapChallenge 2026 | Day 18: NULL | Where no species has been recorded: turn GBIF's density tiles into squares of about 10 km, find the squares of East Africa's land that have no record, measure them. No network.   python -I prepare_cells.py

Reads (SHA-256 asserted)
  downloads/gbif_tiles/*.mvt                 42 GBIF density tiles (made by fetch_gbif_tiles.py): zoom 5, EPSG:4326 pyramid, 64 x 64 square bins per tile; tiles.csv lists the SHA-256 of each
  downloads/gbif_search_frame/*.json         the search API's counts for the frame (kept for the log; validate_cells.py uses the live API)
  downloads/natural_earth/                   1:10m countries, land boundary lines and lakes (copies of files that Day 12 and Day 24 used)
The squares. A tile is a Mapbox vector tile; mvt_reader.py reads it (protobuf, written here, checked against GDAL's MVT driver by validate_cells.py). Each feature is one square bin with a property "total": the number of GBIF occurrence records with a coordinate in the square.
The counts are stored as zigzag-encoded signed integers (vector tile value type sint64), which mvt_reader.py decodes; validate_cells.py checks the counts against the search API in sampled squares and against GDAL's reader. A square is 64 / 4096 of a 5.625 degree tile: 0.087890625 degree on each side (9.78 km north to south;
9.77 km east to west at the equator, 9.6 km at 12.5 S, 9.2 km at 18.8 N), column c has its west edge at 180 W + c x 0.087890625 and row r its north edge at 90 N - r x 0.087890625. A square that does not appear in any tile has no record.
East Africa here is the eleven units that the Day 12 and Day 24 maps used, as Natural Earth has them: Eritrea, Djibouti, Ethiopia, Somaliland, Somalia, South Sudan, Kenya, Uganda, Rwanda, Burundi and Tanzania (ADM0_A3 ERI, DJI, ETH, SOL, SOM, SDS, KEN, UGA, RWA, BDI, TZA).
A square is counted if its centre lies in one of the eleven units and not in a Natural Earth lake (an island in a lake counts as land). Everything else in the frame is not counted: the neighbouring land, the sea and the lakes.
The record classes: none (blank), 1, 2 to 9, 10 to 99, 100 to 999, 1,000 or more. Areas are on a sphere of 6,371 km: R^2 x d(lon) x (sin(lat2) - sin(lat1)) for each square.
The largest blank patch is the largest set of blank counted squares joined by their sides (4-neighbours), by area.
Projection of the map: equirectangular, true scale at 3 N: x = R cos(3 N) (lon - 37.5 E), y = R lat, in metres (as the Day 24 map).
Writes data/cells.csv (every counted square: column, row, centre, unit, records, class), data/units.csv, data/grid.npz (the records of every square of the frame and the counted mask), data/geometry.npz (land, units, coast, lakes and boundary lines, projected), data/gaps_log.json.
Tools: ogr2ogr from the GDAL command-line tools on PATH; numpy; matplotlib (point-in-polygon only).
"""
import csv, hashlib, json, math, re, shutil, subprocess, sys, tempfile
from collections import deque
from pathlib import Path
import numpy as np
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))                                                   # python -I does not look in the script's folder
import mvt_reader as mvt
DL, DATA = ROOT / 'downloads', ROOT / 'data'
TILES = DL / 'gbif_tiles'
NEC, NEB, NEK = (DL / 'natural_earth' / 'countries' / 'ne_10m_admin_0_countries.zip', DL / 'natural_earth' / 'boundary_lines' / 'ne_10m_admin_0_boundary_lines_land.zip', DL / 'natural_earth' / 'lakes' / 'ne_10m_lakes.zip')
SHA = {NEC: 'ce1ac7036499a0edd641fbc093cd209a98f96a49d2eca8480aaacad35138a7f6', NEB: '16ead035f539c8b6c23650c5845d86ad3556553e7456bdf9b4730210f26aacbe', NEK: '0803a06f9c3cb4671d89b68c48b142aad9366ba40f665245e12a913fbc61722a'}
UNITS = [('ERI', 'Eritrea'), ('DJI', 'Djibouti'), ('ETH', 'Ethiopia'), ('SOL', 'Somaliland'), ('SOM', 'Somalia'), ('SDS', 'South Sudan'), ('KEN', 'Kenya'), ('UGA', 'Uganda'), ('RWA', 'Rwanda'), ('BDI', 'Burundi'), ('TZA', 'Tanzania')]
UNIT_CODES = [u[0] for u in UNITS]; UNIT_NAME = dict(UNITS)
W, S, E, N = 23.0, -12.5, 52.0, 18.8                                          # the frame of the Day 24 map
R, LON0, LAT0 = 6371.0, 37.5, 3.0
Z, XS, YS = 5, range(36, 42), range(12, 19)
D = 180.0 / 2 ** Z / 64                                                       # the side of a square in degrees: 0.087890625
KNOWN_CLASS = 'International boundary (verify)'
CLASSES = [('none', 0, 0), ('1', 1, 1), ('2 to 9', 2, 9), ('10 to 99', 10, 99), ('100 to 999', 100, 999), ('1,000 or more', 1000, 10 ** 12)]
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for p, h in SHA.items():
    assert sha(p) == h, f'{p.name} is not the file this package was built from'
csv.field_size_limit(10 ** 9)
OGR = shutil.which('ogr2ogr', path='/opt/homebrew/bin:/usr/bin:/bin'); assert OGR, 'ogr2ogr (GDAL command-line tools) is needed'


def ogr_csv(src, out, *extra):
    r = subprocess.run([OGR, '-q', '-f', 'CSV', str(out), str(src), *extra], capture_output=True, text=True, env={'PATH': '/opt/homebrew/bin:/usr/bin:/bin', 'GDAL_PAM_ENABLED': 'NO'}); assert r.returncode == 0, r.stderr[:400]


def parse_wkt(wkt):
    parts = re.findall(r'\(\((?:[^()]|\)\s*,\s*\()*\)\)', wkt) if wkt.startswith('MULTI') else [wkt[wkt.index('('):]]
    return [[np.array([[float(v) for v in pt.split()[:2]] for pt in ring.split(',')], dtype=np.float64) for ring in re.findall(r'\(([^()]+)\)', pw)] for pw in parts]


def proj(lon, lat): return R * 1000 * math.cos(math.radians(LAT0)) * np.radians(np.asarray(lon) - LON0), R * 1000 * np.radians(np.asarray(lat))


def densify(a, step=0.25):
    out = [a[:1]]
    for u, v in zip(a[:-1], a[1:]):
        n = int(math.ceil(max(abs(v[0] - u[0]), abs(v[1] - u[1])) / step))
        if n > 1: out.append(u + (v - u) * (np.arange(1, n) / n)[:, None])
        out.append(v[None, :])
    return np.concatenate(out)


def touches(a, m=0.0): return bool(a[:, 0].max() >= W - m and a[:, 0].min() <= E + m and a[:, 1].max() >= S - m and a[:, 1].min() <= N + m)


# ---- the tiles -> the records of every square (global column, row)
man = {(int(r['x']), int(r['y'])): r for r in csv.DictReader(open(TILES / 'tiles.csv', newline='', encoding='utf-8'))}; assert len(man) == 42
rec = {}; n_feat = 0; tile_sum = 0
for x in XS:
    for y in YS:
        b = (TILES / f'{Z}_{x}_{y}.mvt').read_bytes(); assert hashlib.sha256(b).hexdigest() == man[(x, y)]['sha256'], (x, y)
        ext, feats = mvt.decode(b)['occurrence']; assert ext == 4096
        for typ, props, rings in feats:
            assert typ == 3 and len(rings) == 1; r = rings[0]; px, py = min(p[0] for p in r), min(p[1] for p in r)
            assert max(p[0] for p in r) - px == 64 and max(p[1] for p in r) - py == 64 and px % 64 == 0 and py % 64 == 0 and len(r) == 4
            t = int(props['total']); assert t > 0; n_feat += 1; tile_sum += t; key = (x * 64 + px // 64, y * 64 + py // 64); assert key not in rec; rec[key] = t

# ---- the squares of the frame
c_lo, c_hi = int(math.floor((W + 180) / D)) - 1, int(math.ceil((E + 180) / D)) + 1; r_lo, r_hi = int(math.floor((90 - N) / D)) - 1, int(math.ceil((90 - S) / D)) + 1
cols = np.arange(c_lo, c_hi + 1); rows = np.arange(r_lo, r_hi + 1)
lon_c = -180 + (cols + 0.5) * D; lat_c = 90 - (rows + 0.5) * D
in_frame_c = (lon_c >= W) & (lon_c <= E); in_frame_r = (lat_c >= S) & (lat_c <= N)
counts = np.zeros((len(rows), len(cols)), np.uint32)
for (c, r), v in rec.items():
    if c_lo <= c <= c_hi and r_lo <= r <= r_hi: counts[r - r_lo, c - c_lo] = v
frame = in_frame_r[:, None] & in_frame_c[None, :]
LON, LAT = np.meshgrid(lon_c, lat_c)

# ---- Natural Earth: the countries, the boundary lines with their class, the lakes
with tempfile.TemporaryDirectory() as td:
    td = Path(td); box = [str(W - 3), str(S - 3), str(E + 3), str(N + 3)]
    ogr_csv(f'/vsizip/{NEC}/ne_10m_admin_0_countries.shp', td / 'c.csv', '-select', 'ADM0_A3,ADMIN', '-spat', *box, '-lco', 'GEOMETRY=AS_WKT')
    ogr_csv(f'/vsizip/{NEB}/ne_10m_admin_0_boundary_lines_land.shp', td / 'b.csv', '-select', 'ADM0_A3_L,ADM0_A3_R,FEATURECLA', '-spat', *box, '-lco', 'GEOMETRY=AS_WKT')
    ogr_csv(f'/vsizip/{NEK}/ne_10m_lakes.shp', td / 'k.csv', '-select', 'name', '-spat', *box, '-lco', 'GEOMETRY=AS_WKT')
    r = subprocess.run([OGR, '-q', '-f', 'GPKG', str(td / 'c.gpkg'), f'/vsizip/{NEC}/ne_10m_admin_0_countries.shp', '-clipsrc', *box, '-select', 'ADM0_A3', '-nln', 'countries', '-nlt', 'PROMOTE_TO_MULTI'], capture_output=True, text=True, env={'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}); assert r.returncode == 0, r.stderr[:400]
    ogr_csv(td / 'c.gpkg', td / 'coast.csv', '-dialect', 'SQLITE', '-sql', 'SELECT ST_Boundary(ST_Union(geom)) AS geom FROM countries', '-lco', 'GEOMETRY=AS_WKT')
    crows = list(csv.DictReader(open(td / 'c.csv', newline='', encoding='utf-8'))); brows = list(csv.DictReader(open(td / 'b.csv', newline='', encoding='utf-8'))); krows = list(csv.DictReader(open(td / 'k.csv', newline='', encoding='utf-8')))
    coast_rows = list(csv.DictReader(open(td / 'coast.csv', newline='', encoding='utf-8'))); assert len(coast_rows) == 1
ctry = {}
for r in crows: ctry.setdefault(r['ADM0_A3'], (r['ADMIN'], []))[1].extend(poly[0] for poly in parse_wkt(r['WKT']))
assert all(u in ctry for u in UNIT_CODES)
for code in UNIT_CODES:                                                         # every unit lies wholly inside the frame
    a = np.concatenate([r_ for r_ in ctry[code][1] if len(r_) >= 4]); assert W <= a[:, 0].min() and a[:, 0].max() <= E and S <= a[:, 1].min() and a[:, 1].max() <= N, code

pts = np.column_stack([LON.ravel(), LAT.ravel()]); code_of = np.full(len(pts), '', dtype=object)
for code in UNIT_CODES:
    m = np.zeros(len(pts), bool)
    for ring in ctry[code][1]:
        if len(ring) >= 4: m |= MPath(ring).contains_points(pts)
    code_of[m & (code_of == '')] = code
lake = np.zeros(len(pts), bool); island = np.zeros(len(pts), bool); n_lakes = 0
for r in krows:
    for poly in parse_wkt(r['WKT']):
        for k, ring in enumerate(poly):
            if len(ring) < 4 or not touches(ring, 2): continue
            m = MPath(ring).contains_points(pts)
            if k == 0: lake |= m; n_lakes += 1
            else: island |= m
lake &= ~island
code_of = code_of.reshape(LON.shape); lake = lake.reshape(LON.shape)
counted = frame & (code_of != '') & ~lake
blank = counted & (counts == 0)

# ---- areas, classes, units
edge_n = np.radians(90 - rows * D); edge_s = np.radians(90 - (rows + 1) * D)
area_row = R ** 2 * math.radians(D) * (np.sin(edge_n) - np.sin(edge_s)); AREA = np.repeat(area_row[:, None], len(cols), axis=1)           # km2 of each square
def cls_of(v): return next(i for i, (_, lo, hi) in enumerate(CLASSES) if lo <= v <= hi)
cls_grid = np.zeros(counts.shape, np.int8)
for i, (_, lo, hi) in enumerate(CLASSES): cls_grid[(counts >= lo) & (counts <= min(hi, 4 * 10 ** 9))] = i
n_c, n_b = int(counted.sum()), int(blank.sum()); a_c, a_b = float(AREA[counted].sum()), float(AREA[blank].sum())
by_class = {name: {'squares': int((counted & (cls_grid == i)).sum()), 'area_km2': float(AREA[counted & (cls_grid == i)].sum()), 'records': int(counts[counted & (cls_grid == i)].sum())} for i, (name, _, _) in enumerate(CLASSES)}
units = []
for code in UNIT_CODES:
    mu = counted & (code_of == code); mb = blank & (code_of == code)
    units.append({'code': code, 'unit': UNIT_NAME[code], 'squares': int(mu.sum()), 'recorded': int((mu & (counts > 0)).sum()), 'blank': int(mb.sum()), 'blank_share_pct': round(100 * mb.sum() / mu.sum(), 2), 'area_km2': round(float(AREA[mu].sum()), 0), 'blank_area_km2': round(float(AREA[mb].sum()), 0), 'records': int(counts[mu].sum()), 'records_per_1000_km2': round(1000 * counts[mu].sum() / AREA[mu].sum(), 1)})
with open(DATA / 'units.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(list(units[0].keys())); [w.writerow(list(u.values())) for u in units]
with open(DATA / 'cells.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['column', 'row', 'centre_lon', 'centre_lat', 'unit', 'records', 'class'])
    for ri, ci in zip(*np.nonzero(counted)): w.writerow([int(cols[ci]), int(rows[ri]), round(float(lon_c[ci]), 6), round(float(lat_c[ri]), 6), code_of[ri, ci], int(counts[ri, ci]), CLASSES[int(cls_grid[ri, ci])][0]])

# ---- the largest blank patch (4-neighbours)
lab = np.zeros(blank.shape, np.int32); sizes = []; nxt = 0
for r0, c0 in zip(*np.nonzero(blank)):
    if lab[r0, c0]: continue
    nxt += 1; q = deque([(r0, c0)]); lab[r0, c0] = nxt; a = 0.0; n = 0; rr = []; cc = []
    while q:
        r_, c_ = q.popleft(); a += AREA[r_, c_]; n += 1; rr.append(r_); cc.append(c_)
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            r2, c2 = r_ + dr, c_ + dc
            if 0 <= r2 < blank.shape[0] and 0 <= c2 < blank.shape[1] and blank[r2, c2] and not lab[r2, c2]: lab[r2, c2] = nxt; q.append((r2, c2))
    sizes.append((a, n, nxt, rr, cc))
sizes.sort(key=lambda t: -t[0]); a1, n1, id1, rr1, cc1 = sizes[0]
units_in_patch = sorted({code_of[r_, c_] for r_, c_ in zip(rr1, cc1)})
patch = {'squares': n1, 'area_km2': a1, 'centre_lon': float(np.mean(lon_c[cc1])), 'centre_lat': float(np.mean(lat_c[rr1])), 'west': float(lon_c[min(cc1)] - D / 2), 'east': float(lon_c[max(cc1)] + D / 2), 'south': float(lat_c[max(rr1)] - D / 2), 'north': float(lat_c[min(rr1)] + D / 2), 'units': units_in_patch,
         'share_of_all_blank_area_pct': 100 * a1 / a_b, 'patches': len(sizes), 'patches_over_10000_km2': int(sum(1 for t in sizes if t[0] > 10000)), 'area_in_patches_over_10000_km2_pct': 100 * sum(t[0] for t in sizes if t[0] > 10000) / a_b}

# ---- geometry, projected: land (all countries in the frame), the eleven units, coast, lakes, boundary lines with their class
def pack(arrs): return (np.concatenate(arrs), np.concatenate([[0], np.cumsum([len(a) for a in arrs])]).astype(np.int64))
def projd(a): d = densify(a); x, y = proj(d[:, 0], d[:, 1]); return np.column_stack([x, y]).astype(np.float32)
land_xy = [projd(ring) for code in ctry for ring in ctry[code][1] if len(ring) >= 4 and touches(ring, 1)]
unit_xy, unit_code = [], []
for code in UNIT_CODES:
    for ring in ctry[code][1]:
        if len(ring) >= 4: unit_xy.append(projd(ring)); unit_code.append(code)
coast_xy = [projd(ln) for part in parse_wkt(coast_rows[0]['geom']) for ln in part if len(ln) >= 2 and touches(ln, 1)]
lake_xy, lake_hole = [], []
for r in krows:
    for poly in parse_wkt(r['WKT']):
        for k, ring in enumerate(poly):
            if len(ring) >= 4 and touches(ring, 2): lake_xy.append(projd(ring)); lake_hole.append(k > 0)
line_xy, line_cls, line_pair, cls_count = [], [], [], {}
for r in brows:
    c = 0 if r['FEATURECLA'] == KNOWN_CLASS else 1; cls_count[r['FEATURECLA']] = cls_count.get(r['FEATURECLA'], 0) + 1
    for part in parse_wkt(r['WKT']):
        for ln in part:
            if len(ln) >= 2 and touches(ln, 2): line_xy.append(projd(ln)); line_cls.append(c); line_pair.append(f"{r['ADM0_A3_L']}|{r['ADM0_A3_R']}|{r['FEATURECLA']}")
lxy, loff = pack(land_xy); uxy, uoff = pack(unit_xy); cxy, coff = pack(coast_xy); kxy, koff = pack(lake_xy); bxy, boff = pack(line_xy)
np.savez_compressed(DATA / 'geometry.npz', land_xy=lxy, land_off=loff, unit_xy=uxy, unit_off=uoff, unit_code=np.array(unit_code), coast_xy=cxy, coast_off=coff, lake_xy=kxy, lake_off=koff, lake_hole=np.array(lake_hole, bool), line_xy=bxy, line_off=boff, line_class=np.array(line_cls, np.int8), line_pair=np.array(line_pair))
np.savez_compressed(DATA / 'grid.npz', counts=counts, counted=counted, cls=cls_grid, cols=cols, rows=rows, code=code_of.astype('U3'), frame=frame, lake=lake)

# ---- the log
sa = {k: json.loads((DL / 'gbif_search_frame' / f'{k}.json').read_text(encoding='utf-8')) for k in ('with_coordinate', 'with_coordinate_no_issue_present', 'kingdom_facet', 'basis_facet')}
frame_rec = int(counts[frame].sum())
log = {'tiles': {'zoom': Z, 'columns': [XS[0], XS[-1]], 'rows': [YS[0], YS[-1]], 'tiles': len(man), 'squares_with_a_record_in_the_tiles': n_feat, 'sum_of_counts_in_the_tiles': tile_sum, 'square_side_degrees': D,
                'requested_at_utc': (TILES / 'request.txt').read_text(encoding='utf-8').splitlines()[1]},
       'frame_lon_lat': [W, S, E, N], 'frame_squares': int(frame.sum()), 'frame_squares_with_a_record': int((frame & (counts > 0)).sum()), 'frame_records_from_the_tiles': frame_rec,
       'search_api_frame': {'with_coordinate': sa['with_coordinate']['count'], 'present_no_geospatial_issue': sa['with_coordinate_no_issue_present']['count'], 'kingdom_facet': sa['kingdom_facet']['facets'], 'basis_facet': sa['basis_facet']['facets']},
       'counted': {'squares': n_c, 'area_km2': a_c, 'recorded_squares': n_c - n_b, 'blank_squares': n_b, 'blank_share_of_squares_pct': 100 * n_b / n_c, 'blank_area_km2': a_b, 'blank_share_of_area_pct': 100 * a_b / a_c, 'records': int(counts[counted].sum()), 'lake_squares_in_the_units': int((frame & (code_of != '') & lake).sum()), 'lakes_used': n_lakes},
       'by_class': by_class, 'units': units, 'largest_blank_patch': patch, 'projection': {'name': 'equirectangular, true scale at 3 N', 'radius_km': R, 'lon0': LON0, 'lat0': LAT0},
       'records_in_squares_not_counted_in_the_frame': frame_rec - int(counts[counted].sum()), 'boundary_line_classes_in_the_box': cls_count, 'land_rings': len(land_xy), 'unit_rings': len(unit_xy), 'coast_lines': len(coast_xy), 'lakes': len(lake_xy), 'boundary_lines': len(line_xy)}
(DATA / 'gaps_log.json').write_text(json.dumps(log, indent=1, default=str) + '\n', encoding='utf-8')
print(json.dumps({k: log[k] for k in ('frame_squares', 'frame_squares_with_a_record', 'frame_records_from_the_tiles', 'counted', 'by_class', 'largest_blank_patch')}, indent=1, default=str))
for u in units: print(u['code'], u['unit'], u['squares'], u['blank_share_pct'], u['records'])
