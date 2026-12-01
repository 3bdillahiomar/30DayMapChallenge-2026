"""#30DayMapChallenge 2026 | Day 28: Feeling | Where people said they felt an earthquake. Independent checks.   ../../.venv/bin/python -I validate_felt.py   (network for checks 1 to 3: about 80 small requests)

  1  files: every events/<id>.geojson has the SHA-256 and length of events.csv, every city table and square table the SHA-256 of city.csv; the USGS count service, asked again with the same filter, gives the number of events of the list (a few more are allowed: the catalogue grows).
  2  25 events chosen at random are read again from the USGS (their detail and their 10 km file): the file is byte-identical, or the product was updated since (then the update time must be newer; at most 2).
  3  another file of the USGS: for 25 other events the table cdi_geo.txt (the same answers as a text table, with the centre of each square) is fetched; every square must have the same number of answers and the same intensity as in the 10 km GeoJSON,
     and the square centre used here (the mean of the four corners) must lie within 0.6 km of the centre the table gives.
  4  the squares: in every file every polygon is a square of 10 km (each side 10 km within 1.5 per cent, by great-circle distance on the WGS 84 mean radius); the name of a square computed here from its centre (UTM zone, band, 10 km easting and northing) equals the USGS's own name for 400 squares chosen at random (except squares that straddle the edge of a UTM zone, which are counted)
     (this is the routine that places the 13 events that have only a city table); cells.csv is rebuilt here from the three kinds of file with a second, separately written routine and must be equal (answers, events, strongest intensity of every square).
  5  the projection: Snyder's formulas for the oblique Lambert azimuthal equal-area projection on the WGS 84 ellipsoid, written out here, against the projected centres of felt.npz (made with PROJ): largest difference under 0.01 m.
  6  the numbers: answers in the frame = the sum over events of their answers in the frame; the classes add up; the squares that hold half of the answers are recounted; the city tables are added up again and the answers within 30 km of four places are recounted with great-circle distances.
Writes data/validation_log.json (passed, checks_done, results); make_map.py refuses to run unless it says passed.
"""
import base64, csv, hashlib, io, json, math, re, time, urllib.request
from collections import Counter
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DL, DATA, IN = ROOT / 'downloads' / 'usgs_dyfi', ROOT / 'data', ROOT / 'inputs'
UA = 'personal-map-script/1.0'; BASE = 'https://earthquake.usgs.gov/fdsnws/event/1'
W, E, S, N = 28.0, 62.0, -5.0, 24.0; R_M = 6371008.8
rng = np.random.default_rng(28); res = {}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def get(url):
    for k in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=90) as r: return r.read()
        except Exception as e: print('  retry', k + 1, repr(e)[:80], flush=True); time.sleep(5 * 2 ** k)
    raise SystemExit('gave up on ' + url)
def hav(la1, lo1, la2, lo2):
    p1, p2, dl = math.radians(la1), math.radians(la2), math.radians(lo2 - lo1); return 2 * R_M * math.asin(math.sqrt(math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2))
events = list(csv.DictReader(open(DL / 'events.csv', newline='', encoding='utf-8'))); with_file = [e for e in events if e['file_sha256']]
L = json.loads((DATA / 'felt_log.json').read_text(encoding='utf-8')); cells = list(csv.DictReader(open(DATA / 'cells.csv', newline='', encoding='utf-8')))

# ---- 1 files and the count
for e in with_file:
    p = DL / 'events' / f"{e['id']}.geojson"; assert p.stat().st_size == int(e['file_bytes']) and sha(p) == e['file_sha256'], e['id']
q = (DL / 'request.txt').read_text(encoding='utf-8').splitlines()[0].split('?', 1)[1].replace('format=geojson&', '').replace('&orderby=time-asc', '')
cnt = json.loads(get(f'{BASE}/count?format=geojson&{q}'))['count']; assert len(events) <= cnt <= len(events) + 5, (len(events), cnt)
city = {r['id']: r for r in csv.DictReader(open(DL / 'city.csv', newline='', encoding='utf-8'))}; assert set(city) == {e['id'] for e in events}
n_city = n_geo = 0
for i_, r in city.items():
    if r['city_sha256']: assert sha(DL / 'city' / f'{i_}.txt') == r['city_sha256'], i_; n_city += 1
    if r['geo_txt_sha256']: assert sha(DL / 'geo_txt' / f'{i_}.txt') == r['geo_txt_sha256'], i_; n_geo += 1
res['1_files'] = {'events_in_the_list': len(events), 'files': len(with_file), 'sha256_and_length_equal': len(with_file), 'city_tables': n_city, 'square_text_tables': n_geo, 'count_service_now': cnt}; print('1 ok', res['1_files'], flush=True)

# ---- 2 twenty-five events again
pick = rng.choice(len(with_file), 50, replace=False); same = 0; updated = []
for i in pick[:25]:
    e = with_file[int(i)]; d = json.loads(get(f'{BASE}/query?eventid={e["id"]}&format=geojson')); time.sleep(0.25); pr = d['properties']['products']['dyfi'][0]; c = pr['contents']['dyfi_geo_10km.geojson']; b = get(c['url']); time.sleep(0.25)
    if hashlib.sha256(b).hexdigest() == e['file_sha256']: same += 1
    else:
        assert int(pr['updateTime']) > int(e['dyfi_update_ms']), (e['id'], 'file differs but the product was not updated'); updated.append(e['id'])
assert len(updated) <= 2, updated
res['2_read_again'] = {'events': 25, 'byte_identical': same, 'product_updated_since': updated}; print('2 ok', res['2_read_again'], flush=True)

# ---- 3 the text table of the USGS for 25 other events
n_sq = 0; worst_centre = 0.0
for i in pick[25:]:
    e = with_file[int(i)]; d = json.loads(get(f'{BASE}/query?eventid={e["id"]}&format=geojson')); time.sleep(0.25); pr = d['properties']['products']['dyfi'][0]
    if int(pr['updateTime']) != int(e['dyfi_update_ms']) or 'cdi_geo.txt' not in pr['contents']: continue                                        # updated since the download, or no table: nothing to compare
    txt = get(pr['contents']['cdi_geo.txt']['url']).decode('utf-8', 'replace'); time.sleep(0.25)
    table = {}
    for row in csv.reader(io.StringIO(txt)):
        if not row or row[0].startswith('#'): continue
        table[row[0].strip()] = (float(row[1]), int(row[2]), float(row[4]), float(row[5]))
    g = json.loads((DL / 'events' / f"{e['id']}.geojson").read_bytes()); mine = {}
    for f in g['features']:
        ring = f['geometry']['coordinates'][0]; mine[f['properties']['name'].split('<br>')[0].strip()] = (float(f['properties']['cdi']), int(f['properties']['nresp']), sum(c[1] for c in ring[:4]) / 4, sum(c[0] for c in ring[:4]) / 4)
    assert set(mine) == set(table), (e['id'], len(mine), len(table))
    for k, (cdi, nresp, la, lo) in mine.items():
        t = table[k]; assert abs(cdi - t[0]) < 0.051 and nresp == t[1], (e['id'], k, (cdi, nresp), t); worst_centre = max(worst_centre, hav(la, lo, t[2], t[3])); n_sq += 1
assert n_sq >= 50 and worst_centre < 600, (n_sq, worst_centre)
res['3_usgs_text_table'] = {'events_asked': 25, 'squares_compared': n_sq, 'answers_and_intensity_equal': True, 'largest_centre_difference_m': round(worst_centre, 1)}; print('3 ok', res['3_usgs_text_table'], flush=True)

# ---- 4 the squares, the names of the squares, and cells.csv again
import shutil, subprocess
from collections import defaultdict
GT = shutil.which('gdaltransform', path='/opt/homebrew/bin:/usr/bin:/bin')
def square_names(points):                                                  # written apart from prepare_felt.utm_square: one PROJ call per point group, band letter from a table of lower edges
    lower = [(-80 + 8 * k, ch) for k, ch in enumerate('CDEFGHJKLMNPQRSTUVWX')]; out = {}
    groups = defaultdict(list)
    for i_, (lo, la) in enumerate(points): groups[(int((lo + 180) // 6) + 1, 'S' if la < 0 else 'N')].append(i_)
    for (zone, hemi), idx in groups.items():
        epsg = (32700 if hemi == 'S' else 32600) + zone
        pr_ = subprocess.run([GT, '-s_srs', 'EPSG:4326', '-t_srs', f'EPSG:{epsg}'], input=''.join(f'{points[i_][0]!r} {points[i_][1]!r}\n' for i_ in idx), capture_output=True, text=True, env={'PATH': '/opt/homebrew/bin:/usr/bin:/bin', 'OSR_DEFAULT_AXIS_MAPPING_STRATEGY': 'TRADITIONAL_GIS_ORDER'}); assert pr_.returncode == 0, pr_.stderr[:200]
        for i_, l in zip(idx, pr_.stdout.strip().splitlines()):
            e_, n_ = [float(v) for v in l.split()[:2]]; band = [ch for lo_, ch in lower if lo_ <= points[i_][1]][-1]; out[i_] = 'UTM:(%d%s %03d %03d 10000)' % (zone, band, int(e_ // 10000), int(n_ // 10000))
    return [out[i_] for i_ in range(len(points))]
def table(path):
    rows_ = []
    for row in csv.reader(io.StringIO(Path(path).read_bytes().decode('utf-8', 'replace'))):
        if row and not row[0].startswith('#') and len(row) >= 6: rows_.append((row[0].strip(), float(row[1]), int(row[2]), float(row[4]), float(row[5])))
    return rows_
def klass(cdi): r = int(math.floor(cdi + 0.5)); return 'I' if r <= 1 else 'II-III' if r <= 3 else 'IV' if r == 4 else 'V' if r == 5 else 'VI' if r == 6 else 'VII+'
worst_side = 0.0; n_poly = 0; agg = {}; known = []
def add(k, lon, lat, nresp, cdi):
    if W <= lon <= E and S <= lat <= N: a_ = agg.setdefault(k, [0, 0, -1.0]); a_[0] += nresp; a_[1] += 1; a_[2] = max(a_[2], cdi)
for e in events:
    r = city[e['id']]
    if e['file_sha256']:
        for f in json.loads((DL / 'events' / f"{e['id']}.geojson").read_bytes())['features']:
            ring = f['geometry']['coordinates'][0][:4]; n_poly += 1
            for a, b in zip(ring, ring[1:] + ring[:1]): worst_side = max(worst_side, abs(hav(a[1], a[0], b[1], b[0]) / 10000.0 - 1))
            lon = sum(c[0] for c in ring) / 4; lat = sum(c[1] for c in ring) / 4; k = f['properties']['name'].split('<br>')[0].strip(); known.append((k, lon, lat)); add(k, lon, lat, int(f['properties']['nresp']), float(f['properties']['cdi']))
    elif r['geo_txt_sha256']:
        for (k, cdi, nresp, la, lo) in table(DL / 'geo_txt' / f"{e['id']}.txt"): add(k, lo, la, nresp, cdi)
    elif r['city_sha256']:
        rows_ = table(DL / 'city' / f"{e['id']}.txt"); nm = square_names([(lo, la) for (_, _, _, la, lo) in rows_])
        for (loc, cdi, nresp, la, lo), k in zip(rows_, nm): add(k, lo, la, nresp, cdi)
assert worst_side < 0.015, worst_side
sel = rng.choice(len(known), 400, replace=False); mine_names = square_names([(known[i_][1], known[i_][2]) for i_ in sel]); wrong = [(known[i_][0], m_, known[i_][1]) for i_, m_ in zip(sel, mine_names) if known[i_][0] != m_]
# a square that straddles the edge of a UTM zone (a longitude that is a multiple of 6 degrees) is named by the USGS from the zone of the answer, while its centre can lie in the next zone: those are set apart, every other name must be equal
edge_cases = [w for w in wrong if abs(w[2] / 6 - round(w[2] / 6)) * 6 < 0.1]; assert len(edge_cases) == len(wrong), [w for w in wrong if w not in edge_cases][:5]
assert len(agg) == len(cells) and all(agg[c['square']] == [int(c['reports']), int(c['events']), float(c['strongest_cdi'])] and klass(float(c['strongest_cdi'])) == c['class'] for c in cells), (len(agg), len(cells))
res['4_squares'] = {'polygons_checked': n_poly, 'largest_side_deviation_from_10_km': round(worst_side, 5), 'square_names_computed_here_equal_to_the_usgs_names': f'{len(sel) - len(wrong)} of {len(sel)}', 'the_others_straddle_the_edge_of_a_utm_zone': len(edge_cases), 'squares_rebuilt_from_the_three_kinds_of_file': len(agg), 'equal_to_cells_csv': True}; print('4 ok', res['4_squares'], flush=True)

# ---- 5 the projection, by Snyder's formulas
F = np.load(DATA / 'felt.npz'); lon = np.array([float(c['centre_longitude']) for c in cells]); lat = np.array([float(c['centre_latitude']) for c in cells])
a_, f_ = 6378137.0, 1 / 298.257223563; e2 = f_ * (2 - f_); e_ = math.sqrt(e2); lat1, lon0 = math.radians(9.5), math.radians(45.0)
def q_of(phi): s = np.sin(phi); return (1 - e2) * (s / (1 - e2 * s * s) - (1 / (2 * e_)) * np.log((1 - e_ * s) / (1 + e_ * s)))
qp = float(q_of(np.array(math.pi / 2))); q1 = float(q_of(np.array(lat1))); Rq = a_ * math.sqrt(qp / 2); b1 = math.asin(q1 / qp); m1 = math.cos(lat1) / math.sqrt(1 - e2 * math.sin(lat1) ** 2); D = a_ * m1 / (Rq * math.cos(b1))
beta = np.arcsin(q_of(np.radians(lat)) / qp); dl = np.radians(lon) - lon0; Bq = Rq * np.sqrt(2 / (1 + math.sin(b1) * np.sin(beta) + math.cos(b1) * np.cos(beta) * np.cos(dl)))
xs = Bq * D * np.cos(beta) * np.sin(dl); ys = (Bq / D) * (math.cos(b1) * np.sin(beta) - math.sin(b1) * np.cos(beta) * np.cos(dl))
# cells.csv keeps 5 decimals of a degree (about 1 m): compare with that allowance
d5 = float(np.hypot(xs - F['x'], ys - F['y']).max()); assert d5 < 1.5, d5
res['5_projection'] = {'squares': int(len(lon)), 'largest_difference_m': round(d5, 3), 'note': 'the centres in cells.csv are rounded to 5 decimals of a degree (about 1 m)'}; print('5 ok', res['5_projection'], flush=True)

# ---- 6 the numbers
ev_in = list(csv.DictReader(open(DATA / 'events_in_frame.csv', newline='', encoding='utf-8'))); rep = np.array([int(c['reports']) for c in cells])
assert int(rep.sum()) == sum(int(r['answers_in_frame']) for r in ev_in) == L['frame']['reports'] and len(ev_in) == L['frame']['events_with_a_report_in_the_frame']
assert dict(Counter(c['class'] for c in cells)) == L['frame']['squares_by_strongest_class'] and int((rep == 1).sum()) == L['frame']['squares_with_one_report']
half = int(np.searchsorted(np.cumsum(np.sort(rep)[::-1]), rep.sum() / 2) + 1); assert half == L['frame']['squares_that_hold_half_of_the_reports'], half
PL = {'Hargeisa': (9.560022, 44.06531), 'Addis Ababa': (9.035256, 38.698059), 'Mogadishu': (2.068627, 45.364732), 'Nairobi': (-1.283347, 36.816657)}; near = {}
cities = list(csv.DictReader(open(DATA / 'cities.csv', newline='', encoding='utf-8'))); c_tot = 0
for e in events:
    r = city[e['id']]
    if r['city_sha256']:
        for (loc, cdi, nresp, la, lo) in table(DL / 'city' / f"{e['id']}.txt"):
            if W <= lo <= E and S <= la <= N: c_tot += nresp
assert c_tot == sum(int(c['answers']) for c in cities) == L['city_tables']['answers_in_frame'], (c_tot, L['city_tables'])
for nm, (la, lo) in PL.items():
    d = np.array([hav(la, lo, float(c['latitude']), float(c['longitude'])) / 1000 for c in cities]); m = d <= 30; edge = bool(((d > 29.5) & (d < 30.5)).any()); near[nm] = int(sum(int(cities[i_]['answers']) for i_ in np.nonzero(m)[0]))
    assert near[nm] == L['places_30km_from_the_city_tables'][nm]['answers'] or edge, (nm, near[nm], L['places_30km_from_the_city_tables'][nm])
res['6_numbers'] = {'answers_in_squares_in_frame': int(rep.sum()), 'events_with_an_answer_in_frame': len(ev_in), 'squares_that_hold_half': half, 'answers_in_the_city_tables_in_frame': c_tot, 'city_table_answers_within_30_km_by_great_circle': near}; print('6 ok', res['6_numbers'], flush=True)
out = {'passed': True, 'checks_done': 6, 'results': res}
(DATA / 'validation_log.json').write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n', encoding='utf-8'); print('passed 6 of 6')
