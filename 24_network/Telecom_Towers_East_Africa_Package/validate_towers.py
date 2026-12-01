"""#30DayMapChallenge 2026 | Day 24: Network | The communication towers of East Africa in OpenStreetMap. Independent checks.   ../../.venv/bin/python -I validate_towers.py   (network for checks 2 and 3; GDAL/PROJ tools for check 4)

  1  files: the nine Overpass answers equal requests.csv (SHA-256), none carries a remark (a time-out or memory message), and the drawn objects recounted here from the raw answers with a second, separately written rule give the same set of OSM ids.
  2  the server's own counts: one Overpass request with three "out count" statements for the whole frame (not the nine boxes): (a) towers, masts, communications towers and antennas with tower:type=communication, (b) man_made=communications_tower, (c) man_made=antenna.
     They must equal the counts of the same tags in the downloaded objects within 1 per cent (the map changes between the two requests: the database times of both are written down).
  3  40 drawn objects, chosen at random, are read again one by one from the OpenStreetMap API (api.openstreetmap.org/api/0.6/<type>/<id>.json, one request a second): still there, still man_made tower/mast/communications_tower/antenna, and for nodes at the same position (1e-6 degree). At most 2 may have changed.
  4  the projection: 2,000 drawn objects through PROJ (+proj=eqc +lat_ts=3 +lon_0=37.5 +R=6371000) equal the x, y of towers.npz within 0.01 m.
  5  the units: point in polygon by ray casting written here (not matplotlib) for 3,000 drawn objects against the unit code of towers.csv; all drawn objects lie in the frame; the counts by unit add up to the total.
  6  places and squares: for 2,000 drawn objects a brute-force search over ALL drawn objects says whether another lies within 25 m; it must agree with "the object shares its place" in towers.csv; the one-degree squares with a tower and the number of squares that hold half are recounted with numpy.
Writes data/validation_log.json (passed, checks_done, results); make_map.py refuses to run unless it says passed.
"""
import csv, hashlib, json, math, shutil, subprocess, time, urllib.parse, urllib.request
from collections import Counter
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DL, DATA, IN = ROOT / 'downloads' / 'osm_overpass', ROOT / 'data', ROOT / 'inputs'
W, S, E, N = 23.0, -12.5, 52.0, 18.8; UA = 'personal-map-script/1.0'
rng = np.random.default_rng(24); res = {}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
L = json.loads((DATA / 'towers_log.json').read_text(encoding='utf-8')); rows = list(csv.DictReader(open(DATA / 'towers.csv', newline='', encoding='utf-8')))
lat = np.array([float(r['latitude']) for r in rows]); lon = np.array([float(r['longitude']) for r in rows]); assert len(rows) == L['drawn']

# ---- 1 files and a second classification
reqs = list(csv.DictReader(open(DL / 'requests.csv', newline='', encoding='utf-8'))); assert len(reqs) == 9
seen = {}
for r in reqs:
    p = DL / f"box_{r['box']}.json"; assert sha(p) == r['sha256'], p; j = json.loads(p.read_bytes()); assert 'remark' not in j, j.get('remark')
    for e in j['elements']:
        c = e if e['type'] == 'node' else e.get('center')
        if c and 'lat' in c: seen[(e['type'], e['id'])] = (c['lat'], c['lon'], e.get('tags', {}))
def is_comm(t):                                                        # written apart from prepare_towers.classify: sets instead of a chain of ifs
    kinds = set(t.get('man_made', '').replace(' ', '').split(';')) & {'tower', 'mast', 'communications_tower', 'antenna'}
    if not kinds: return False
    first = [m for m in t.get('man_made', '').replace(' ', '').split(';') if m in kinds][0]
    reasons = {t.get('tower:type') == 'communication', first in ('communications_tower', 'antenna'), any(k[:14] == 'communication:' and str(v).lower() not in ('no', 'false', '0') for k, v in t.items())}
    return True in reasons
mine = {k for k, (la, lo, t) in seen.items() if S <= la <= N and W <= lo <= E and is_comm(t)}; theirs = {(r['osm_type'], int(r['osm_id'])) for r in rows}
assert mine == theirs, (len(mine), len(theirs), list(mine ^ theirs)[:5])
res['1_files'] = {'answers': 9, 'sha256_equal': 9, 'remarks': 0, 'drawn_objects_by_the_second_rule': len(mine), 'same_ids': True}; print('1 ok', res['1_files'], flush=True)

# ---- 2 the server's counts for the whole frame
def overpass(q):
    for attempt in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request('https://overpass-api.de/api/interpreter', data=urllib.parse.urlencode({'data': q}).encode(), headers={'User-Agent': UA}), timeout=400) as r: j = json.loads(r.read())
            assert 'remark' not in j, j.get('remark'); return j
        except Exception as e:
            print(f'  overpass try {attempt + 1} failed ({repr(e)[:80]}); waiting', flush=True); time.sleep(20 * 2 ** min(attempt, 5))
    raise SystemExit('the count request could not be made')
B = f'{S},{W},{N},{E}'
q = (f'[out:json][timeout:300];nwr["man_made"~"^(tower|mast|communications_tower|antenna)$"]["tower:type"="communication"]({B});out count;nwr["man_made"="communications_tower"]({B});out count;nwr["man_made"="antenna"]({B});out count;')
j = overpass(q); cnt = [int(e['tags']['total']) for e in j['elements'] if e['type'] == 'count']; assert len(cnt) == 3, j
inframe = {k: v for k, v in seen.items() if S <= v[0] <= N and W <= v[1] <= E}
local = [sum(1 for la, lo, t in inframe.values() if t.get('man_made') in ('tower', 'mast', 'communications_tower', 'antenna') and t.get('tower:type') == 'communication'), sum(1 for la, lo, t in inframe.values() if t.get('man_made') == 'communications_tower'), sum(1 for la, lo, t in inframe.values() if t.get('man_made') == 'antenna')]
for a, b in zip(cnt, local): assert abs(a - b) <= max(3, 0.01 * b), (cnt, local)
res['2_server_counts'] = {'server': dict(zip(('typed_communication', 'communications_tower', 'antenna'), cnt)), 'downloaded': dict(zip(('typed_communication', 'communications_tower', 'antenna'), local)), 'server_database_time': j['osm3s']['timestamp_osm_base'], 'download_database_times': [L['osm_base_first'], L['osm_base_last']]}
print('2 ok', res['2_server_counts'], flush=True)

# ---- 3 forty objects from the OSM API
pick = rng.choice(len(rows), 40, replace=False); changed = []; read_ok = 0
for i in pick:
    r = rows[int(i)]; url = f"https://api.openstreetmap.org/api/0.6/{r['osm_type']}/{r['osm_id']}.json"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=60) as resp: e = json.loads(resp.read())['elements'][0]
    except urllib.error.HTTPError as err:
        changed.append((r['osm_type'], r['osm_id'], f'HTTP {err.code}')); time.sleep(1); continue
    read_ok += 1; t = e.get('tags', {}); ok = bool(set(t.get('man_made', '').split(';')) & {'tower', 'mast', 'communications_tower', 'antenna'})
    if e['type'] == 'node': ok = ok and abs(e['lat'] - float(r['latitude'])) < 1e-6 and abs(e['lon'] - float(r['longitude'])) < 1e-6
    if not ok: changed.append((r['osm_type'], r['osm_id'], 'tags or position differ'))
    time.sleep(1)
assert len(changed) <= 2 and read_ok >= 38, changed
res['3_osm_api'] = {'objects_read_again': 40, 'unchanged': 40 - len(changed), 'changed_or_gone': changed}; print('3 ok', res['3_osm_api'], flush=True)

# ---- 4 projection
GT = shutil.which('gdaltransform', path='/opt/homebrew/bin:/usr/bin:/bin'); Z = np.load(DATA / 'towers.npz'); sel = rng.choice(len(rows), min(2000, len(rows)), replace=False)
p = subprocess.run([GT, '-s_srs', '+proj=longlat +R=6371000 +no_defs', '-t_srs', '+proj=eqc +lat_ts=3 +lon_0=37.5 +R=6371000 +units=m +no_defs'], input=''.join(f'{float(lon[i])!r} {float(lat[i])!r}\n' for i in sel), capture_output=True, text=True, env={'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}); assert p.returncode == 0, p.stderr[:200]
q_ = np.array([[float(t) for t in l.split()[:2]] for l in p.stdout.strip().splitlines()]); assert len(q_) == len(sel) and len(set(map(tuple, q_.round(1)))) > 1
d4 = float(np.abs(q_ - np.column_stack([Z['x'][sel], Z['y'][sel]])).max()); assert d4 < 0.01, d4
res['4_projection'] = {'objects': int(len(sel)), 'largest_difference_m': round(d4, 6)}; print('4 ok', res['4_projection'], flush=True)

# ---- 5 units by ray casting
G = np.load(IN / 'geometry.npz'); uxy, uoff, ucode = G['unit_xy'].astype(float), G['unit_off'], G['unit_code']
def ray(px, py, ring):
    x1, y1 = ring[:-1, 0], ring[:-1, 1]; x2, y2 = ring[1:, 0], ring[1:, 1]; cross = ((y1 > py) != (y2 > py)) & (px < (x2 - x1) * (py - y1) / (y2 - y1 + 1e-300) + x1); return int(cross.sum()) % 2 == 1
sel5 = rng.choice(len(rows), min(3000, len(rows)), replace=False); bad5 = 0
for i in sel5:
    code = 'other'
    for k in range(len(uoff) - 1):
        ring = uxy[uoff[k]:uoff[k + 1]]
        if ray(float(Z['x'][i]), float(Z['y'][i]), np.vstack([ring, ring[:1]])): code = str(ucode[k]); break
    if code != rows[int(i)]['unit']: bad5 += 1
assert bad5 <= 3, bad5; assert (lat >= S).all() and (lat <= N).all() and (lon >= W).all() and (lon <= E).all(); assert sum(L['by_unit'].values()) == len(rows)
res['5_units'] = {'objects_tested': int(len(sel5)), 'disagreements': bad5, 'all_in_frame': True, 'counts_by_unit_add_up': True}; print('5 ok', res['5_units'], flush=True)

# ---- 6 places and squares
plc = np.array([int(r['place']) for r in rows]); size = Counter(plc.tolist()); shares = np.array([size[p_] > 1 for p_ in plc])
sel6 = rng.choice(len(rows), min(2000, len(rows)), replace=False); bad6 = 0; la_r, lo_r = np.radians(lat), np.radians(lon)
for i in sel6:
    h = np.sin((la_r - la_r[i]) / 2) ** 2 + np.cos(la_r) * math.cos(la_r[i]) * np.sin((lo_r - lo_r[i]) / 2) ** 2; dist = 2 * 6371000.0 * np.arcsin(np.sqrt(h)); dist[i] = 1e9
    if bool((dist <= 25.0).any()) != bool(shares[i]): bad6 += 1
assert bad6 == 0, bad6
sq = Counter(zip(np.floor(lat).astype(int).tolist(), np.floor(lon).astype(int).tolist())); cs = np.sort(np.array(list(sq.values())))[::-1]; k_half = int(np.searchsorted(np.cumsum(cs), len(rows) / 2) + 1)
assert len(sq) == L['one_degree_squares']['with_a_tower'] and k_half == L['one_degree_squares']['squares_that_hold_half'] and len(size) == L['places_25m'], (len(sq), k_half, len(size))
res['6_places_and_squares'] = {'objects_tested_by_brute_force': int(len(sel6)), 'disagreements': bad6, 'places': len(size), 'squares_with_a_tower': len(sq), 'squares_that_hold_half': k_half}; print('6 ok', res['6_places_and_squares'], flush=True)
out = {'passed': True, 'checks_done': 6, 'results': res}
(DATA / 'validation_log.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8'); print('passed 6 of 6')
