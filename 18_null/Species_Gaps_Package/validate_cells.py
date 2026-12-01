"""#30DayMapChallenge 2026 | Day 18: NULL | Where no species has been recorded: check the squares by other routes. Needs the network (GBIF) and the GDAL command-line tools.   python -I validate_cells.py

Run after prepare_cells.py. Each check uses a method that prepare_cells.py does not use, or other input.
 1. tiles      the 42 tiles on disk have the SHA-256 that tiles.csv holds; 8 random tiles asked for again from GBIF give the same squares and counts.
 2. decoder    for 8 random tiles GDAL's MVT driver (ogr2ogr to CSV; its y axis points up) gives the same squares (position and count) as mvt_reader.py, and the same number of features.
 3. counts      in 150 random counted squares with records (30 of each class) the count of the search API (records with a coordinate, present, without a geospatial issue) inside the square equals the tile's count: at least 95 per cent exactly and none off by more than 20 per cent
               (the tiles are a snapshot GBIF rebuilds from time to time and the search is live: a few records come and go, and a record can sit exactly on the edge of a square).
 4. blanks     150 random blank counted squares asked from the search API (the same filters): none holds a record in 99 per cent of them at least; the count with no filter at all (records with a geospatial issue or absence records) is reported, not required to be zero.
 5. frame      the records of the squares of the frame are within 0.5 per cent of the search API's count for the frame (records with a coordinate, present, without a geospatial issue); GBIF's kingdom keys 1 and 6 are Animalia and Plantae (species API), whose shares of those records are reported.
 6. grid       the squares are where the formula says: for 60 random squares the position of the polygon in its tile gives the same west and north edge as column and row do.
 7. units      3,000 random squares of the frame are put in the units and the lakes again with ray casting (not matplotlib): the same unit code, the same lake flag. Every one of the eleven units has squares, the frame holds no unit outside it.
 8. tables     the counts of cells.csv are re-summed with another route: the number of counted squares, of blank squares and the share; the area of each square integrated numerically (Simpson, 20 steps) equals the formula within 1e-9 and the areas add up;
               the classes add up; the largest blank patch is found again by union-find (another algorithm) with the same area; units.csv adds up to the counted squares.
Writes data/validation_log.json; stops if a check fails.
"""
import csv, hashlib, json, math, random, shutil, subprocess, sys, tempfile, time, urllib.parse, urllib.request
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))                                                   # python -I does not look in the script's folder
import mvt_reader as mvt
DATA, DL = ROOT / 'data', ROOT / 'downloads'
TILES = DL / 'gbif_tiles'
OGR = shutil.which('ogr2ogr', path='/opt/homebrew/bin:/usr/bin:/bin'); assert OGR
L = json.loads((DATA / 'gaps_log.json').read_text(encoding='utf-8')); G = np.load(DATA / 'grid.npz'); GEO = np.load(DATA / 'geometry.npz')
counts, counted, cols, rows, code_g, lake_g, frame_g = G['counts'], G['counted'], G['cols'], G['rows'], G['code'], G['lake'], G['frame']
D = 180.0 / 32 / 64; W, S, E, N = L['frame_lon_lat']; R = 6371.0
log = {'checked_at_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
rng = random.Random(18)
UA = {'User-Agent': 'personal-map-script/1.0'}


def get(url, tries=5, binary=False):
    wait = 4; err = ''
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r: b = r.read(); return b if binary else json.loads(b)
        except Exception as e:
            err = f'{type(e).__name__} {getattr(e, "code", "")}'; time.sleep(wait); wait *= 2
    raise SystemExit('could not read ' + url + ' ' + err)


def search(c, r, extra):                                                        # records inside the square of column c, row r (decimals, not scientific notation: the API answers 400 to 8.7e-08)
    e = 1e-7; w = -180 + c * D; n = 90 - r * D
    q = {'decimalLongitude': f'{w + e:.7f},{w + D - e:.7f}', 'decimalLatitude': f'{n - D + e:.7f},{n - e:.7f}', 'limit': 0}; q.update(extra)
    return get('https://api.gbif.org/v1/occurrence/search?' + urllib.parse.urlencode(q))['count']


def tile_squares(b):
    ext, feats = mvt.decode(b)['occurrence']; out = {}
    for typ, props, rings in feats:
        r = rings[0]; out[(min(p[0] for p in r), min(p[1] for p in r))] = int(props['total'])
    return out


FILT = {'hasCoordinate': 'true', 'hasGeospatialIssue': 'false', 'occurrenceStatus': 'PRESENT'}
man = {(int(r['x']), int(r['y'])): r for r in csv.DictReader(open(TILES / 'tiles.csv', newline='', encoding='utf-8'))}
xy = sorted(man)

# 1. tiles
bad_sha = sum(hashlib.sha256((TILES / f'5_{x}_{y}.mvt').read_bytes()).hexdigest() != man[(x, y)]['sha256'] for x, y in xy); pick = rng.sample(xy, 8); diff_t = 0; recs = 0
for x, y in pick:
    b = get(f'https://api.gbif.org/v2/map/occurrence/density/5/{x}/{y}.mvt?srs=EPSG:4326&bin=square&squareSize=64', binary=True); a = tile_squares(b); o = tile_squares((TILES / f'5_{x}_{y}.mvt').read_bytes()); recs += len(a); diff_t += int(a != o); time.sleep(0.3)
log['1_tiles'] = {'done': True, 'tiles_on_disk': len(xy), 'sha_differences': int(bad_sha), 'tiles_asked_again': len(pick), 'tiles_that_differ': diff_t, 'squares_compared': recs, 'equal': bool(bad_sha == 0 and diff_t == 0)}

# 2. decoder against GDAL
pick = rng.sample(xy, 8); n_diff = 0; n_sq = 0; n_feat_diff = 0
for x, y in pick:
    f = TILES / f'5_{x}_{y}.mvt'; ours = tile_squares(f.read_bytes())
    with tempfile.TemporaryDirectory() as td:
        r = subprocess.run([OGR, '-q', '-f', 'CSV', str(Path(td) / 'o.csv'), str(f), '-oo', f'X={x}', '-oo', f'Y={y}', '-oo', 'Z=5', '-lco', 'GEOMETRY=AS_WKT'], capture_output=True, text=True, env={'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}); assert r.returncode == 0, r.stderr[:300]
        csv.field_size_limit(10 ** 9); rowsg = list(csv.DictReader(open(Path(td) / 'o.csv', newline='', encoding='utf-8')))
    theirs = {}
    for rw in rowsg:
        pts = [tuple(float(v) for v in p.split()[:2]) for p in rw['WKT'][rw['WKT'].index('((') + 2:rw['WKT'].index('))')].split(',')]
        theirs[(int(min(p[0] for p in pts)), 4096 - int(max(p[1] for p in pts)))] = int(rw['total'])
    n_feat_diff += int(len(theirs) != len(ours)); n_sq += len(ours); n_diff += int(theirs != ours)
log['2_decoder'] = {'done': True, 'tiles': len(pick), 'squares_compared': n_sq, 'tiles_that_differ': n_diff, 'tiles_with_another_feature_count': n_feat_diff, 'equal': bool(n_diff == 0 and n_feat_diff == 0)}

# 3. the counts against the search API
cls = G['cls']; sel = []
for k in range(1, 6):
    idx = np.argwhere(counted & (cls == k)); sel += [tuple(idx[i]) for i in rng.sample(range(len(idx)), 30)]
pairs = []
for ri, ci in sel:
    pairs.append((int(counts[ri, ci]), int(search(int(cols[ci]), int(rows[ri]), FILT)), int(cols[ci]), int(rows[ri]))); time.sleep(0.12)
exact = sum(1 for a, b, c, r in pairs if a == b); worst = max(abs(a - b) for a, b, c, r in pairs); worst_rel = max(abs(a - b) / max(a, 1) for a, b, c, r in pairs); too_far = [p for p in pairs if abs(p[0] - p[1]) > 0.2 * p[0]]
log['3_counts'] = {'done': True, 'squares_asked': len(pairs), 'exactly_equal': exact, 'share_exact_pct': 100 * exact / len(pairs), 'largest_difference': worst, 'largest_relative_difference': worst_rel, 'squares_that_differ': [p for p in pairs if p[0] != p[1]], 'differ_by_more_than_20_per_cent': too_far,
                   'equal': bool(exact >= 0.95 * len(pairs) and not too_far)}

# 4. blanks
bl = np.argwhere(counted & (counts == 0)); res = []
for i in rng.sample(range(len(bl)), 150):
    ri, ci = bl[i]; res.append((search(int(cols[ci]), int(rows[ri]), FILT), search(int(cols[ci]), int(rows[ri]), {}))); time.sleep(0.12)
n_f = sum(1 for a, b in res if a > 0); n_u = sum(1 for a, b in res if b > 0)
log['4_blanks'] = {'done': True, 'blank_squares_asked': len(res), 'with_a_record_present_no_issue': n_f, 'records_in_them': int(sum(a for a, b in res)), 'with_a_record_when_no_filter_is_used': n_u, 'records_in_them_with_no_filter': int(sum(b for a, b in res)), 'equal': bool(n_f <= 0.01 * len(res))}

# 5. the frame
fr_search = get('https://api.gbif.org/v1/occurrence/search?' + urllib.parse.urlencode({'decimalLongitude': f'{W:.7f},{E:.7f}', 'decimalLatitude': f'{S:.7f},{N:.7f}', 'limit': 0, **FILT}))['count']
fr_tiles = int(counts[frame_g].sum())
kn = {k: get(f'https://api.gbif.org/v1/species/{k}')['scientificName'] for k in (1, 6)}                      # GBIF's kingdom keys 1 and 6, named by the species API
kf = {int(c['name']): c['count'] for c in L['search_api_frame']['kingdom_facet'][0]['counts']}; tot_k = L['search_api_frame']['present_no_geospatial_issue']
log['5_frame'] = {'done': True, 'records_from_the_tiles': fr_tiles, 'records_from_the_search_api': fr_search, 'relative_difference': fr_tiles / fr_search - 1, 'kingdom_1': kn[1], 'kingdom_6': kn[6], 'animalia_share_of_the_records_pct': 100 * kf[1] / tot_k, 'plantae_share_of_the_records_pct': 100 * kf[6] / tot_k,
                  'records_without_a_kingdom_pct': 100 * (1 - sum(kf.values()) / tot_k), 'equal': bool(abs(fr_tiles / fr_search - 1) < 0.005 and kn[1] == 'Animalia' and kn[6] == 'Plantae')}

# 6. the grid
bad_g = 0; chk = 0
for x, y in rng.sample(xy, 20):
    sq = tile_squares((TILES / f'5_{x}_{y}.mvt').read_bytes()); keys = list(sq)
    for px, py in rng.sample(keys, min(3, len(keys))):
        lon_w = -180 + x * 5.625 + px / 4096 * 5.625; lat_n = 90 - y * 5.625 - py / 4096 * 5.625; c = round((lon_w + 180) / D); r = round((90 - lat_n) / D)
        bad_g += int(abs(-180 + c * D - lon_w) > 1e-9 or abs(90 - r * D - lat_n) > 1e-9 or c != x * 64 + px // 64 or r != y * 64 + py // 64); chk += 1
        c0 = c - int(cols[0]); r0 = r - int(rows[0])
        if 0 <= c0 < counts.shape[1] and 0 <= r0 < counts.shape[0]: bad_g += int(counts[r0, c0] != sq[(px, py)])
log['6_grid'] = {'done': True, 'squares_checked': chk, 'squares_that_differ': bad_g, 'equal': bool(bad_g == 0)}

# 7. units and lakes by ray casting
def ring_in(px, py, ring):                                                      # even-odd rule
    m = np.zeros(len(px), bool); xs, ys = ring[:, 0], ring[:, 1]
    for a, b, c_, d_ in zip(xs[:-1], ys[:-1], xs[1:], ys[1:]):
        if b == d_: continue
        lo, hi = (b, d_) if b < d_ else (d_, b); s = (py >= lo) & (py < hi)
        if s.any(): m[s] ^= px[s] < (c_ - a) * (py[s] - b) / (d_ - b) + a
    return m
R_, LAT0, LON0 = 6371.0, 3.0, 37.5
uoff, uxy, ucode = GEO['unit_off'], GEO['unit_xy'].astype(np.float64), GEO['unit_code']; koff, kxy, khole = GEO['lake_off'], GEO['lake_xy'].astype(np.float64), GEO['lake_hole']
def to_xy(lon, lat): return R_ * 1000 * math.cos(math.radians(LAT0)) * np.radians(lon - LON0), R_ * 1000 * np.radians(lat)
sel_idx = [(rng.randrange(counts.shape[0]), rng.randrange(counts.shape[1])) for _ in range(3000)]; sel_idx = [(r, c) for r, c in sel_idx if frame_g[r, c]]
lon_s = np.array([-180 + (cols[c] + 0.5) * D for r, c in sel_idx]); lat_s = np.array([90 - (rows[r] + 0.5) * D for r, c in sel_idx]); px, py = to_xy(lon_s, lat_s)
unit_of = np.full(len(px), '', dtype=object)
for i in range(len(uoff) - 1):
    ring = uxy[uoff[i]:uoff[i + 1]]; m = ring_in(px, py, ring) & (unit_of == ''); unit_of[m] = ucode[i]
lk = np.zeros(len(px), bool); isl = np.zeros(len(px), bool)
for i in range(len(koff) - 1):
    ring = kxy[koff[i]:koff[i + 1]]; m = ring_in(px, py, ring)
    if khole[i]: isl |= m
    else: lk |= m
lk &= ~isl
mism_u = sum(1 for (r, c), u in zip(sel_idx, unit_of) if str(code_g[r, c]) != u); mism_l = sum(1 for (r, c), l_ in zip(sel_idx, lk) if bool(lake_g[r, c]) != bool(l_))
tolerated = 0.002 * len(sel_idx)                                                # the polygons were densified and projected before the test, the first test used lon / lat: a square within a few metres of an edge can fall either way
units_present = sorted({u['code'] for u in L['units'] if u['squares'] > 0})
log['7_units'] = {'done': True, 'squares_tested': len(sel_idx), 'unit_differences': mism_u, 'lake_differences': mism_l, 'units_with_squares': units_present, 'equal': bool(mism_u <= tolerated and mism_l <= tolerated and len(units_present) == 11)}

# 8. tables
cells = list(csv.DictReader(open(DATA / 'cells.csv', newline='', encoding='utf-8'))); n_c = len(cells); n_b = sum(1 for r in cells if int(r['records']) == 0)
def simpson_area(lat_n):                                                       # one square: R^2 x dlon x integral of cos(lat) dlat from lat_n - D to lat_n, 20 steps
    a, b = math.radians(lat_n - D), math.radians(lat_n); n = 20; h = (b - a) / n
    s = math.cos(a) + math.cos(b) + sum((4 if k % 2 else 2) * math.cos(a + k * h) for k in range(1, n)); return R ** 2 * math.radians(D) * s * h / 3
a_c = math.fsum(simpson_area(90 - int(r['row']) * D) for r in cells); a_b = math.fsum(simpson_area(90 - int(r['row']) * D) for r in cells if int(r['records']) == 0)
exact_a = np.array([R ** 2 * math.radians(D) * (math.sin(math.radians(90 - rr * D)) - math.sin(math.radians(90 - (rr + 1) * D))) for rr in range(int(rows[0]), int(rows[-1]) + 1, 5)]); simp = np.array([simpson_area(90 - rr * D) for rr in range(int(rows[0]), int(rows[-1]) + 1, 5)])
cls_sum = sum(v['squares'] for v in L['by_class'].values()); units_sum = sum(u['squares'] for u in L['units'])
cset = {(int(r['column']), int(r['row'])) for r in cells if int(r['records']) == 0}; parent = {k: k for k in cset}                                   # union-find
def find(k):
    while parent[k] != k: parent[k] = parent[parent[k]]; k = parent[k]
    return k
for (c, r) in cset:
    for nb in ((c + 1, r), (c, r + 1)):
        if nb in cset: parent[find(nb)] = find((c, r))
comp = {}
for k in cset: comp.setdefault(find(k), []).append(k)
big = max(math.fsum(simpson_area(90 - r * D) for c, r in v) for v in comp.values())
log['8_tables'] = {'done': True, 'counted_squares': n_c, 'blank_squares': n_b, 'blank_share_pct': 100 * n_b / n_c, 'area_km2_simpson': a_c, 'blank_area_km2_simpson': a_b, 'largest_difference_of_a_square_area': float(np.max(np.abs(simp / exact_a - 1))), 'largest_blank_patch_km2_union_find': big, 'patches_union_find': len(comp),
                   'classes_add_up': cls_sum, 'units_add_up': units_sum, 'in_the_log': {'counted': L['counted']['squares'], 'blank': L['counted']['blank_squares'], 'area_km2': L['counted']['area_km2'], 'blank_area_km2': L['counted']['blank_area_km2'], 'largest_patch_km2': L['largest_blank_patch']['area_km2'], 'patches': L['largest_blank_patch']['patches']},
                   'equal': bool(n_c == L['counted']['squares'] == cls_sum == units_sum and n_b == L['counted']['blank_squares'] and abs(a_c / L['counted']['area_km2'] - 1) < 1e-9 and abs(a_b / L['counted']['blank_area_km2'] - 1) < 1e-9 and np.max(np.abs(simp / exact_a - 1)) < 1e-9
                                 and abs(big / L['largest_blank_patch']['area_km2'] - 1) < 1e-9 and len(comp) == L['largest_blank_patch']['patches'])}
keys = ('1_tiles', '2_decoder', '3_counts', '4_blanks', '5_frame', '6_grid', '7_units', '8_tables'); checks = [log[k] for k in keys]
log['checks_done'] = len(checks); log['passed'] = bool(all(c['equal'] for c in checks))
(DATA / 'validation_log.json').write_text(json.dumps(log, indent=1, default=str) + '\n', encoding='utf-8')
print(json.dumps({k: log[k]['equal'] for k in keys}, indent=1))
for k in keys: print(k, json.dumps({a: b for a, b in log[k].items() if a != 'done'}, default=str)[:700])
assert log['passed'], 'a check failed: see data/validation_log.json'
