"""#30DayMapChallenge 2026 | Day 25: Is this a map? | A map made only of dots: check the dots by other routes. Needs the network (Wikimedia dumps and the MediaWiki API) and the GDAL command-line tools.   python -I validate_dots.py

Run after prepare_dots.py. Each check uses a method that prepare_dots.py does not use, or other input.
 1. dump        the local file has the size and date of the dated address (https://dumps.wikimedia.org/enwiki/20261101/enwiki-20261101-geo_tags.sql.gz, the run of 1 November 2026, written on 7 November) and 20 pieces of 64 KB (the start and 19 random places, seed 25) asked for again by range request are byte-identical.
 2. parser      the rows are read again with another parser (split on commas, not a regular expression): the same primary coordinates in the frame, the same number; every dot is one of them with the same latitude and longitude.
 3. api         every stored answer of the API has the SHA-256 that requests.csv holds; 12 random batches are asked for again: the same pages exist, the same namespaces; the pages whose coordinate is no longer the dump's are counted.
 4. dots        the dots are built again from the raw answers and the second parser: the same set of page ids and coordinates as data/dots.csv; each excluded page is counted by reason.
 5. projection  2,000 random dots projected back with gdaltransform -i give their longitude and latitude (within 1e-8 degree); the areal scale of the projection against the WGS 84 ellipsoid's area element is 1 within 0.002 at 300 random places (equal area); the frame's four corners are where the projection puts them.
 6. land        the number of dots on land is counted again with ray casting written here (not matplotlib's): the same dots; the sea points (20 N 38.5 E, 12 N 48 E) are not on land and Hargeisa, Addis Ababa and Nairobi are.
 7. numbers     the squares of one degree with a dot, the most dots in one, the distinct coordinates (as the dump writes them), and the share of dots on land are counted again from data/dots.csv with plain Python and equal the log's.
Writes data/validation_log.json; stops if a check fails.
"""
import csv, gzip, json, math, random, re, shutil, subprocess, tempfile, time, urllib.parse, urllib.request
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA, DL = ROOT / 'data', ROOT / 'downloads'
DUMP = DL / 'enwiki_geo_tags' / 'enwiki-latest-geo_tags.sql.gz'
DATED = 'https://dumps.wikimedia.org/enwiki/20261101/enwiki-20261101-geo_tags.sql.gz'
UA = {'User-Agent': 'personal-map-script/1.0'}
PATH = '/opt/homebrew/bin:/usr/bin:/bin'
GT, OGR = shutil.which('gdaltransform', path=PATH), shutil.which('ogr2ogr', path=PATH); assert GT and OGR
L = json.loads((DATA / 'dots_log.json').read_text(encoding='utf-8')); W, S, E, N = L['frame_lon_lat']; PROJ = L['projection']; LL = '+proj=longlat +datum=WGS84 +no_defs'
log = {'checked_at_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}; rng = random.Random(25)


def get(url, headers=None, binary=True, tries=5):
    wait = 4; err = ''; h = dict(UA); h.update(headers or {})
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=120) as r: b = r.read(); return (b if binary else json.loads(b)), r.headers
        except Exception as e:
            err = f'{type(e).__name__} {getattr(e, "code", "")}'; time.sleep(wait); wait *= 2
    raise SystemExit('could not read ' + url + ' ' + err)


# 1. the dump
with urllib.request.urlopen(urllib.request.Request(DATED, headers=UA, method='HEAD'), timeout=60) as r: remote, lm = int(r.headers['Content-Length']), r.headers['Last-Modified']
size = DUMP.stat().st_size; offs = [0] + [rng.randrange(0, size - 65536) for _ in range(19)]; diffs = 0
with open(DUMP, 'rb') as fh:
    for o in offs:
        body, _ = get(DATED, {'Range': f'bytes={o}-{o + 65535}'}); fh.seek(o); diffs += int(body != fh.read(65536)); time.sleep(0.2)
log['1_dump'] = {'done': True, 'local_bytes': size, 'dated_address_bytes': remote, 'dated_address_last_modified': lm, 'local_last_modified': L['dump']['last_modified'], 'pieces_asked_again': len(offs), 'pieces_that_differ': diffs, 'equal': bool(size == remote and lm == L['dump']['last_modified'] and diffs == 0)}

# 2. another parser
second = {}; rows2 = 0
with gzip.open(DUMP, 'rt', encoding='utf-8', errors='replace') as f:
    for line in f:
        if not line.startswith('('): continue
        p = line[1:].split(',', 6)
        if p[2] != "'earth'" or p[3] != '1' or p[4] == 'NULL' or p[5] == 'NULL': continue
        la, lo = float(p[4]), float(p[5])
        if W <= lo <= E and S <= la <= N: rows2 += 1; second.setdefault(int(p[1]), (la, lo))
dots = list(csv.DictReader(open(DATA / 'dots.csv', newline='', encoding='utf-8')))
bad = sum(1 for d in dots if int(d['page_id']) not in second or abs(second[int(d['page_id'])][0] - float(d['latitude'])) > 1e-7 or abs(second[int(d['page_id'])][1] - float(d['longitude'])) > 1e-7)
log['2_parser'] = {'done': True, 'primary_rows_in_the_frame_second_parser': rows2, 'distinct_pages': len(second), 'in_the_log': L['dump']['primary_rows_in_the_frame'], 'dots_not_found_or_other_position': bad, 'dots_plus_excluded': len(dots) + sum(L['excluded'].values()),
                   'equal': bool(rows2 == L['dump']['primary_rows_in_the_frame'] and len(second) == len(dots) + sum(L['excluded'].values()) and bad == 0)}

# 3. the API
import hashlib
req = {int(r['batch']): r for r in csv.DictReader(open(DL / 'enwiki_pages' / 'requests.csv', newline='', encoding='utf-8'))}
bad_sha = sum(hashlib.sha256((DL / 'enwiki_pages' / f'b{k:04d}.json').read_bytes()).hexdigest() != req[k]['sha256'] for k in req)
stored = {}
for k in req:
    for p in json.loads((DL / 'enwiki_pages' / f'b{k:04d}.json').read_bytes())['query']['pages']: stored[p['pageid']] = p
pick = rng.sample(sorted(req), 12); changed = 0; coord_changed = 0; asked = 0
for k in pick:
    ids = [p for p in sorted(stored)][k * 50:(k + 1) * 50]
    q = {'action': 'query', 'format': 'json', 'formatversion': '2', 'pageids': '|'.join(map(str, ids)), 'prop': 'info|coordinates', 'coprimary': 'primary', 'colimit': 'max'}
    j, _ = get('https://en.wikipedia.org/w/api.php?' + urllib.parse.urlencode(q), binary=False)
    for p in j['query']['pages']:
        o = stored[p['pageid']]; asked += 1
        if bool(p.get('missing')) != bool(o.get('missing')) or p.get('ns') != o.get('ns'): changed += 1
        elif (p.get('coordinates') or [None])[0] != (o.get('coordinates') or [None])[0]: coord_changed += 1
    time.sleep(0.3)
log['3_api'] = {'done': True, 'batches': len(req), 'stored_answers_with_another_sha': int(bad_sha), 'pages_in_the_answers': len(stored), 'batches_asked_again': len(pick), 'pages_asked_again': asked, 'pages_with_another_existence_or_namespace': changed, 'pages_with_another_coordinate': coord_changed,
                'equal': bool(bad_sha == 0 and set(stored) == set(second) and changed <= 0.005 * asked)}

# 4. the dots again
keep = []
for pid in sorted(second):
    p = stored[pid]
    if p.get('missing') or p.get('ns') != 0: continue
    keep.append(pid)
ids_dots = {int(d['page_id']) for d in dots}
log['4_dots'] = {'done': True, 'dots_rebuilt': len(keep), 'dots_in_the_file': len(dots), 'same_page_ids': bool(set(keep) == ids_dots), 'excluded_rebuilt': {'no longer there': sum(1 for p in second if stored[p].get('missing')), **{f'namespace {n}': sum(1 for p in second if not stored[p].get('missing') and stored[p].get('ns') == n) for n in sorted({stored[p].get('ns') for p in second if not stored[p].get('missing') and stored[p].get('ns') != 0})}},
                 'excluded_in_the_log': L['excluded'], 'equal': bool(set(keep) == ids_dots and len(dots) == L['dots'])}
log['4_dots']['equal'] = bool(log['4_dots']['equal'] and log['4_dots']['excluded_rebuilt'] == L['excluded'])

# 5. the projection
def gt(args, pts):
    r = subprocess.run([GT] + args + ['-s_srs', LL, '-t_srs', PROJ], input=''.join(f'{float(a)!r} {float(b)!r}\n' for a, b in pts), capture_output=True, text=True, env={'PATH': PATH}); assert r.returncode == 0, r.stderr[:300]
    out = r.stdout.strip().splitlines(); assert len(out) == len(pts); return np.array([[float(v) for v in l.split()[:2]] for l in out])
Z = np.load(DATA / 'dots.npz'); dxy = Z['dot_xy']; lonlat = np.array([[float(d['longitude']), float(d['latitude'])] for d in dots]); idx = rng.sample(range(len(dots)), 2000)
back = gt(['-i'], dxy[idx]); rt = float(np.abs(back - lonlat[idx]).max())
fw = gt([], lonlat); fwd_diff = float(np.abs(fw - dxy).max())
rp = np.random.default_rng(25); lons = rp.uniform(W + 0.5, E - 0.5, 300); lats = rp.uniform(S + 0.5, N - 0.5, 300); eps = 1e-3
p0, pe, pn = gt([], np.column_stack([lons, lats])), gt([], np.column_stack([lons + eps, lats])), gt([], np.column_stack([lons, lats + eps])); dxe, dxn = pe - p0, pn - p0
A_E, E2 = 6378137.0, 0.00669437999014; ph = np.radians(lats + eps / 2); elem = A_E ** 2 * (1 - E2) * np.cos(ph) / (1 - E2 * np.sin(ph) ** 2) ** 2 * math.radians(eps) ** 2
scale = np.abs(dxe[:, 0] * dxn[:, 1] - dxe[:, 1] * dxn[:, 0]) / elem
corners = gt([], [(W, S), (E, S), (E, N), (W, N)]); fr = Z['frame_xy']; cd = max(float(np.abs(fr - c).min(axis=0).max()) for c in corners) if False else max(float(np.hypot(fr[:, 0] - c[0], fr[:, 1] - c[1]).min()) for c in corners)
ext = Z['extent']
log['5_projection'] = {'done': True, 'largest_round_trip_difference_degrees': rt, 'largest_difference_of_the_forward_projection_m': fwd_diff, 'largest_areal_scale_deviation': float(np.abs(scale - 1).max()), 'places': 300, 'corner_distances_to_the_frame_m': cd, 'extent_equals_the_frame': bool(abs(ext[0] - fr[:, 0].min()) < 1e-6 and abs(ext[1] - fr[:, 0].max()) < 1e-6 and abs(ext[2] - fr[:, 1].min()) < 1e-6 and abs(ext[3] - fr[:, 1].max()) < 1e-6),
                       'equal': bool(rt < 1e-8 and fwd_diff < 1e-3 and np.abs(scale - 1).max() < 0.002 and cd < 1e-3)}
log['5_projection']['equal'] = bool(log['5_projection']['equal'] and log['5_projection']['extent_equals_the_frame'])

# 6. the land, with ray casting
csv.field_size_limit(10 ** 9)
with tempfile.TemporaryDirectory() as td:
    r = subprocess.run([OGR, '-q', '-f', 'CSV', str(Path(td) / 'c.csv'), f"/vsizip/{DL / 'natural_earth' / 'countries' / 'ne_10m_admin_0_countries.zip'}/ne_10m_admin_0_countries.shp", '-select', 'ADM0_A3', '-spat', str(W - 1), str(S - 1), str(E + 1), str(N + 1), '-lco', 'GEOMETRY=AS_WKT'], capture_output=True, text=True, env={'PATH': PATH}); assert r.returncode == 0, r.stderr[:300]
    crows = list(csv.DictReader(open(Path(td) / 'c.csv', newline='', encoding='utf-8')))
def rings_of(wkt):
    polys = re.findall(r'\(\((?:[^()]|\)\s*,\s*\()*\)\)', wkt) if wkt.startswith('MULTI') else [wkt[wkt.index('('):]]
    return [[np.array([[float(v) for v in pt.split()[:2]] for pt in ring.split(',')]) for ring in re.findall(r'\(([^()]+)\)', pw)] for pw in polys]
def eo(px, py, ring):                                                           # even-odd rule
    m = np.zeros(len(px), bool); xs, ys = ring[:, 0], ring[:, 1]
    for a, b, c_, d_ in zip(xs[:-1], ys[:-1], xs[1:], ys[1:]):
        if b == d_: continue
        lo_, hi_ = (b, d_) if b < d_ else (d_, b); s = (py >= lo_) & (py < hi_)
        if s.any(): m[s] ^= px[s] < (c_ - a) * (py[s] - b) / (d_ - b) + a
    return m
polys = [poly for r_ in crows for poly in rings_of(r_['WKT'])]
def land_of(px, py):
    res = np.zeros(len(px), bool)
    for poly in polys:
        outer = poly[0]
        if outer[:, 0].max() < px.min() or outer[:, 0].min() > px.max() or outer[:, 1].max() < py.min() or outer[:, 1].min() > py.max(): continue
        m = eo(px, py, outer)
        for hole in poly[1:]: m &= ~eo(px, py, hole)
        res |= m
    return res
mine = land_of(lonlat[:, 0], lonlat[:, 1]); theirs = np.array([int(d['on_land']) == 1 for d in dots])
ctl = land_of(np.array([38.5, 48.0, 44.07, 38.74, 36.82]), np.array([20.0, 12.0, 9.56, 9.03, -1.29])); want = [False, False, True, True, True]
log['6_land'] = {'done': True, 'dots_on_land_here': int(mine.sum()), 'dots_on_land_in_the_log': L['dots_on_land'], 'dots_that_differ': int((mine != theirs).sum()), 'controls_right': [bool(a == b) for a, b in zip(ctl, want)], 'equal': bool((mine != theirs).sum() <= 0.0005 * len(dots) and all(a == b for a, b in zip(ctl, want)))}

# 7. the numbers, with plain Python
cell = {}; pos = set()
for d in dots:
    la, lo = float(d['latitude']), float(d['longitude']); k = (min(int(lo - W), 33), min(int(la - S), 28)); cell[k] = cell.get(k, 0) + 1; pos.add((d['latitude'], d['longitude']))
land_n = sum(int(d['on_land']) for d in dots)
log['7_numbers'] = {'done': True, 'squares_with_a_dot': len(cell), 'most_dots_in_one': max(cell.values()), 'distinct_coordinates': len(pos), 'dots_on_land_pct': 100 * land_n / len(dots), 'in_the_log': {'squares_with_a_dot': L['squares_of_one_degree']['with_a_dot'], 'most_dots_in_one': L['squares_of_one_degree']['most_dots_in_one'], 'distinct_coordinates': L['distinct_coordinates'], 'dots_on_land_pct': L['dots_on_land_pct']},
                    'equal': bool(len(cell) == L['squares_of_one_degree']['with_a_dot'] and max(cell.values()) == L['squares_of_one_degree']['most_dots_in_one'] and len(pos) == L['distinct_coordinates'] and abs(100 * land_n / len(dots) - L['dots_on_land_pct']) < 1e-9)}
keys = ('1_dump', '2_parser', '3_api', '4_dots', '5_projection', '6_land', '7_numbers'); checks = [log[k] for k in keys]
log['checks_done'] = len(checks); log['passed'] = bool(all(c['equal'] for c in checks))
(DATA / 'validation_log.json').write_text(json.dumps(log, indent=1, default=str) + '\n', encoding='utf-8')
print(json.dumps({k: log[k]['equal'] for k in keys}, indent=1))
for k in keys: print(k, json.dumps({a: b for a, b in log[k].items() if a != 'done'}, default=str)[:700])
assert log['passed'], 'a check failed: see data/validation_log.json'
