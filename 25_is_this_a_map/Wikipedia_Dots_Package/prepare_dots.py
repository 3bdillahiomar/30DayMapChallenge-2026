"""#30DayMapChallenge 2026 | Day 25: Is this a map? | A map made only of dots: every English Wikipedia article that has a coordinate in the Horn of Africa and southern Arabia, one dot each. No network.   python -I prepare_dots.py

Reads (SHA-256 asserted)
  downloads/enwiki_geo_tags/enwiki-latest-geo_tags.sql.gz   the table geo_tags of the English Wikipedia (the run of 1 November 2026, written on 7 November), one row for each coordinate that a page carries: page id, globe, primary (1) or not, latitude, longitude
  downloads/enwiki_pages/b<nnnn>.json                       the MediaWiki API's answer, for the page ids that have a primary coordinate in the frame: does the page still exist, its namespace (0 = an article), and its current primary coordinate (made by fetch_pages.py)
  downloads/natural_earth/countries/                        Natural Earth 1:10m admin_0 countries (a copy of the file that Days 12 and 24 used), used for one number only: how many dots lie on land. Nothing of it is drawn.
The frame is the one of the Day 19 and Day 20 maps: 28 to 62 E, 5 S to 24 N, in a Lambert azimuthal equal-area projection centred on 45 E, 9.5 N (PROJ: +proj=laea +lat_0=9.5 +lon_0=45 +datum=WGS84 +units=m), with the true box as the frame (its edges densified every 0.1 degree).
A dot is an article: a page that exists, is in namespace 0, and has a primary coordinate on Earth in the frame in the dump. The dump's coordinate is the one drawn (the API's coordinate, asked for later, is compared with it by validate_dots.py).
Pages that are left out are counted by reason: no longer there (deleted since the dump), another namespace (talk pages, user pages, drafts).
No title, name or text of any page is kept in data/ or in the outputs; only the page id and the coordinate.
Numbers for the README and the post: dots, distinct coordinates (as the dump writes them, 8 decimals), dots on land (Natural Earth's countries, even-odd point in polygon), squares of one degree that hold a dot, the largest number of dots in one square of one degree.
Writes data/dots.csv (page_id, latitude, longitude, on_land), data/dots.npz (projected dots and frame), data/dots_log.json.
Tools: gdaltransform and ogr2ogr from the GDAL command-line tools on PATH; numpy; matplotlib (point-in-polygon only).
"""
import csv, gzip, hashlib, json, re, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parent
DL, DATA = ROOT / 'downloads', ROOT / 'data'
DUMP = DL / 'enwiki_geo_tags' / 'enwiki-latest-geo_tags.sql.gz'; PAGES = DL / 'enwiki_pages'
NEC = DL / 'natural_earth' / 'countries' / 'ne_10m_admin_0_countries.zip'
SHA = {DUMP: 'f175e9237727654224061541ef67c32f04de22905cddaa74b47b04993ddf7edf', NEC: 'ce1ac7036499a0edd641fbc093cd209a98f96a49d2eca8480aaacad35138a7f6'}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for p, h in SHA.items():
    assert sha(p) == h, f'{p.name} is not the file this package was built from'
DUMP_RUN = '20261101'                                                           # the run of the dump whose file is on disk: validate_dots.py checks the size, the date and 20 pieces against https://dumps.wikimedia.org/enwiki/20261101/enwiki-20261101-geo_tags.sql.gz
W, E, S, N = 28.0, 62.0, -5.0, 24.0
LL, PROJ = '+proj=longlat +datum=WGS84 +no_defs', '+proj=laea +lat_0=9.5 +lon_0=45 +datum=WGS84 +units=m'
PAT = re.compile(r"^\((\d+),(\d+),'([^']*)',(\d),(-?\d+\.\d+|NULL),(-?\d+\.\d+|NULL),")
csv.field_size_limit(10 ** 9)
OGR = shutil.which('ogr2ogr', path='/opt/homebrew/bin:/usr/bin:/bin'); GT = shutil.which('gdaltransform', path='/opt/homebrew/bin:/usr/bin:/bin'); assert OGR and GT
ENV = {'PATH': '/opt/homebrew/bin:/usr/bin:/bin', 'GDAL_PAM_ENABLED': 'NO'}


def project(pts):
    r = subprocess.run([GT, '-s_srs', LL, '-t_srs', PROJ], input=''.join(f'{float(a)!r} {float(b)!r}\n' for a, b in pts), capture_output=True, text=True, env=ENV); assert r.returncode == 0, r.stderr[:300]
    out = r.stdout.strip().splitlines(); assert len(out) == len(pts); return np.array([[float(v) for v in l.split()[:2]] for l in out])


def parse_wkt(wkt):
    parts = re.findall(r'\(\((?:[^()]|\)\s*,\s*\()*\)\)', wkt) if wkt.startswith('MULTI') else [wkt[wkt.index('('):]]
    return [[np.array([[float(v) for v in pt.split()[:2]] for pt in ring.split(',')], dtype=np.float64) for ring in re.findall(r'\(([^()]+)\)', pw)] for pw in parts]


# ---- the dump: the primary coordinates in the frame
primary = {}; rows_total = 0; earth = 0; dup = 0
with gzip.open(DUMP, 'rt', encoding='utf-8', errors='replace') as f:
    for line in f:
        m = PAT.match(line)
        if not m: continue
        rows_total += 1; gid, pid, globe, prim, la, lo = m.groups()
        if globe != 'earth' or la == 'NULL' or lo == 'NULL': continue
        earth += 1
        if prim != '1': continue
        la, lo = float(la), float(lo)
        if W <= lo <= E and S <= la <= N:
            if int(pid) in primary: dup += 1; continue
            primary[int(pid)] = (la, lo)

# ---- the API's answers
req = {int(r['batch']): r for r in csv.DictReader(open(PAGES / 'requests.csv', newline='', encoding='utf-8'))}
live = {}
for k in sorted(req):
    b = (PAGES / f'b{k:04d}.json').read_bytes(); assert hashlib.sha256(b).hexdigest() == req[k]['sha256'], k
    j = json.loads(b); assert 'continue' not in j
    for p in j['query']['pages']:
        c = (p.get('coordinates') or [None])[0]
        live[p['pageid']] = {'missing': bool(p.get('missing')), 'ns': p.get('ns'), 'coord': None if c is None else (c['lat'], c['lon']), 'globe': None if c is None else c.get('globe')}
assert set(live) == set(primary), (len(live), len(primary))

# ---- the dots
excluded = {'no longer there': 0}; keep = []
for pid in sorted(primary):
    a = live[pid]
    if a['missing']: excluded['no longer there'] += 1; continue
    if a['ns'] != 0: excluded[f"namespace {a['ns']}"] = excluded.get(f"namespace {a['ns']}", 0) + 1; continue
    keep.append(pid)
la = np.array([primary[p][0] for p in keep]); lo = np.array([primary[p][1] for p in keep])
agree = [pid for pid in keep if live[pid]['coord'] is not None and abs(live[pid]['coord'][0] - primary[pid][0]) < 1e-6 and abs(live[pid]['coord'][1] - primary[pid][1]) < 1e-6]
no_live = [pid for pid in keep if live[pid]['coord'] is None]; moved = [pid for pid in keep if live[pid]['coord'] is not None and pid not in set(agree)]

# ---- Natural Earth's land, for the number of dots on land
with tempfile.TemporaryDirectory() as td:
    td = Path(td); box = [str(W - 1), str(S - 1), str(E + 1), str(N + 1)]
    r = subprocess.run([OGR, '-q', '-f', 'CSV', str(td / 'c.csv'), f'/vsizip/{NEC}/ne_10m_admin_0_countries.shp', '-select', 'ADM0_A3', '-spat', *box, '-lco', 'GEOMETRY=AS_WKT'], capture_output=True, text=True, env=ENV); assert r.returncode == 0, r.stderr[:300]
    crows = list(csv.DictReader(open(td / 'c.csv', newline='', encoding='utf-8')))
pts = np.column_stack([lo, la]); on_land = np.zeros(len(pts), bool)
for r in crows:
    for poly in parse_wkt(r['WKT']):
        ring = poly[0]
        if len(ring) >= 4 and ring[:, 0].max() >= W - 1 and ring[:, 0].min() <= E + 1 and ring[:, 1].max() >= S - 1 and ring[:, 1].min() <= N + 1:
            m = MPath(ring).contains_points(pts)
            for hole in poly[1:]: m &= ~MPath(hole).contains_points(pts)
            on_land |= m

# ---- the projection and the frame
xy = project(list(zip(lo, la)))
edge = [(x, S) for x in np.arange(W, E, 0.1)] + [(E, y) for y in np.arange(S, N, 0.1)] + [(x, N) for x in np.arange(E, W, -0.1)] + [(W, y) for y in np.arange(N, S, -0.1)]
frame = project(edge); extent = [float(frame[:, 0].min()), float(frame[:, 0].max()), float(frame[:, 1].min()), float(frame[:, 1].max())]

# ---- the numbers
H, _, _ = np.histogram2d(lo, la, bins=[34, 29], range=[[W, E], [S, N]])
pos = {(f'{a:.8f}', f'{b:.8f}') for a, b in zip(la, lo)}                          # distinct coordinates, as the dump writes them (8 decimals): no rounding that two programs could do differently
with open(DATA / 'dots.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['page_id', 'latitude', 'longitude', 'on_land'])
    for p, a, b, l in zip(keep, la, lo, on_land): w.writerow([p, f'{a:.8f}', f'{b:.8f}', int(l)])
np.savez_compressed(DATA / 'dots.npz', dot_xy=xy, frame_xy=frame, extent=np.array(extent), on_land=on_land)
log = {'dump': {'run': DUMP_RUN, 'file': DUMP.name, 'bytes': DUMP.stat().st_size, 'sha256': sha(DUMP), 'last_modified': next(l.split(': ', 1)[1] for l in (DL / 'enwiki_geo_tags' / 'headers.txt').read_text(encoding='utf-8').splitlines() if l.startswith('Last-Modified')),
                 'fetched_at_utc': (DL / 'enwiki_geo_tags' / 'request.txt').read_text(encoding='utf-8').splitlines()[1], 'rows': rows_total, 'rows_on_earth': earth, 'primary_rows_in_the_frame': len(primary) + dup, 'pages_with_two_primary_rows_in_the_frame': dup},
       'api': {'batches': len(req), 'first_request_utc': (PAGES / 'request.txt').read_text(encoding='utf-8').splitlines()[1], 'pages_asked': len(live)},
       'frame_lon_lat': [W, S, E, N], 'projection': PROJ, 'frame_extent_m': extent, 'frame_extent_km': [round((extent[1] - extent[0]) / 1000), round((extent[3] - extent[2]) / 1000)],
       'dots': len(keep), 'excluded': excluded, 'distinct_coordinates': len(pos), 'dots_on_land': int(on_land.sum()), 'dots_on_land_pct': 100 * float(on_land.mean()),
       'live_coordinate': {'same_as_the_dump': len(agree), 'none_now': len(no_live), 'other_now': len(moved)},
       'squares_of_one_degree': {'total': int(H.size), 'with_a_dot': int((H > 0).sum()), 'most_dots_in_one': int(H.max())}, 'lat_range': [float(la.min()), float(la.max())], 'lon_range': [float(lo.min()), float(lo.max())]}
(DATA / 'dots_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps(log, indent=1))
