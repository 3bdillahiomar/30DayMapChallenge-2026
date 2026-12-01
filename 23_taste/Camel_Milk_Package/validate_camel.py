"""#30DayMapChallenge 2026 | Day 23: Taste | Where the world's camel milk comes from: check the table and the projection by other routes. Local tools only; no network.   python -I validate_camel.py

Run after prepare_data.py.
 1. projection  PROJ's own `laea` (gdaltransform, same sphere, same centre) projects 3,000 random places (fixed seed) in the lon/lat window of the map: the positions must equal the numpy ones used by prepare_data.py within 1 m.
 2. aggregates  FAO's own regional rows in the same file ("Eastern Africa", "Southern Asia", "Africa", "Asia", "Europe", "World") must equal the sum of the country rows of this table that Natural Earth places in that region or continent
                (Natural Earth's SUBREGION and CONTINENT fields, joined by UN M49 number). This tests the join and the choice of rows, not FAO's numbers.
 3. circles     every drawn circle lies inside a polygon of its own country (Natural Earth; Somalia: SOM or SOL), or the exception is listed.
 4. headline    the shares in the log are recomputed from the CSV: two largest producers, official share.
 5. api         FAO's live data service was tried as a second source of the numbers: it answers HTTP 401 (it needs an authorisation header, not available here), so this check is recorded as not done.
Writes data/validation_log.json; stops if a check that was done fails.
"""
import csv, json, math, re, shutil, subprocess, tempfile, time, urllib.request
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA, DL = ROOT / 'data', ROOT / 'downloads'
PATH = '/opt/homebrew/bin:/usr/bin:/bin'
GT, OGR = shutil.which('gdaltransform', path=PATH), shutil.which('ogr2ogr', path=PATH); assert GT and OGR
FC = DL / 'faostat' / 'extracted_production' / 'Production_Crops_Livestock_E_All_Data_(Normalized).csv'
NEC = DL / 'natural_earth' / 'countries' / 'ne_10m_admin_0_countries.zip'
plog = json.loads((DATA / 'camel_milk_log.json').read_text(encoding='utf-8')); R, LON0, LAT0 = plog['projection']['radius_m'], plog['projection']['lon0'], plog['projection']['lat0']
rows = list(csv.DictReader(open(DATA / 'camel_milk_2024.csv', newline='', encoding='utf-8')))
csv.field_size_limit(10 ** 9)
log = {'checked_at_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}


def laea(lon, lat):
    p, p0, dl = np.radians(lat), math.radians(LAT0), np.radians(lon - LON0)
    k = np.sqrt(2.0 / (1.0 + math.sin(p0) * np.sin(p) + math.cos(p0) * np.cos(p) * np.cos(dl)))
    return R * k * np.cos(p) * np.sin(dl), R * k * (math.cos(p0) * np.sin(p) - math.sin(p0) * np.cos(p) * np.cos(dl))


# 1. projection by PROJ
rng = np.random.default_rng(23); lon = rng.uniform(-30, 130, 3000); lat = rng.uniform(-25, 65, 3000)
src, dst = f'+proj=longlat +R={R} +no_defs', f'+proj=laea +lat_0={LAT0} +lon_0={LON0} +R={R} +x_0=0 +y_0=0 +units=m +no_defs'
r = subprocess.run([GT, '-s_srs', src, '-t_srs', dst], input=''.join(f'{float(a)!r} {float(b)!r}\n' for a, b in zip(lon, lat)), capture_output=True, text=True, env={'PATH': PATH}); assert r.returncode == 0, r.stderr[:300]   # float(): repr of a numpy float is 'np.float64(...)'
v = np.array([[float(t) for t in l.split()[:2]] for l in r.stdout.strip().splitlines()]); assert len(v) == len(lon) and len(np.unique(v[:, 0])) > 1500, 'gdaltransform did not answer for every place'
x, y = laea(lon, lat); d = np.hypot(x - v[:, 0], y - v[:, 1])
log['1_projection'] = {'done': True, 'points': int(len(lon)), 'max_difference_m': round(float(d.max()), 6), 'equal': bool(d.max() < 1.0)}

# Natural Earth country attributes and polygons
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    r = subprocess.run([OGR, '-q', '-f', 'CSV', str(td / 'c.csv'), f'/vsizip/{NEC}/ne_10m_admin_0_countries.shp', '-select', 'ISO_N3,ADM0_A3,NAME,CONTINENT,SUBREGION', '-lco', 'GEOMETRY=AS_WKT'], capture_output=True, text=True, env={'PATH': PATH}); assert r.returncode == 0, r.stderr[:300]
    ne = list(csv.DictReader(open(td / 'c.csv', newline='', encoding='utf-8')))
by_n3 = {c['ISO_N3'].strip(): c for c in ne}; sol = next(c for c in ne if c['ADM0_A3'] == 'SOL')

# 2. FAO aggregates against the sums of country rows
agg = {}
with open(FC, newline='', encoding='utf-8-sig') as fh:
    for rr in csv.DictReader(fh):
        if rr['Item Code'] == '1130' and rr['Year'] == '2024' and rr['Element Code'] == '5510' and rr['Area'] in ('Eastern Africa', 'Southern Asia', 'Africa', 'Asia', 'Europe', 'World'): agg[rr['Area']] = float(rr['Value'])
assert len(agg) == 6, agg
def region_sum(field, value): return sum(float(r['tonnes']) for r in rows if by_n3[r['m49']][field] == value)
cmp = {'Eastern Africa': region_sum('SUBREGION', 'Eastern Africa'), 'Southern Asia': region_sum('SUBREGION', 'Southern Asia'), 'Africa': region_sum('CONTINENT', 'Africa'), 'Asia': region_sum('CONTINENT', 'Asia'), 'Europe': region_sum('CONTINENT', 'Europe'),
       'World': sum(float(r['tonnes']) for r in rows)}
log['2_aggregates'] = {'done': True, 'rows': {k: {'fao_row_t': agg[k], 'sum_of_countries_t': round(cmp[k], 2)} for k in agg}, 'equal': bool(all(abs(agg[k] - cmp[k]) < 1.0 for k in agg))}

# 3. circles inside their own country
def polys(wkt):
    parts = re.findall(r'\(\((?:[^()]|\)\s*,\s*\()*\)\)', wkt) if wkt.startswith('MULTI') else [wkt[wkt.index('('):]]
    return [np.array([[float(t) for t in pt.split()[:2]] for pt in re.findall(r'\(([^()]+)\)', pw)[0].split(',')]) for pw in parts]
def inside(pt, ring):
    xs, ys = ring[:, 0], ring[:, 1]; x1, y1, x2, y2 = xs[:-1], ys[:-1], xs[1:], ys[1:]
    return bool((((y1 > pt[1]) != (y2 > pt[1])) & (pt[0] < (x2 - x1) * (pt[1] - y1) / np.where(y2 == y1, 1, (y2 - y1)) + x1)).sum() % 2)
out = []
for r in rows:
    if r['x_m'] == '': continue
    cs = [by_n3[r['m49']]] + ([sol] if r['m49'] == '706' else [])
    ok = False
    for c in cs:
        for ring in polys(c['WKT']):
            px, py = laea(ring[:, 0], ring[:, 1]); ok = ok or inside((float(r['x_m']), float(r['y_m'])), np.column_stack([px, py]))
    if not ok: out.append(r['area'])
log['3_circles_inside_country'] = {'done': True, 'drawn': sum(1 for r in rows if r['x_m'] != ''), 'outside_their_country': out, 'equal': bool(not out)}

# 4. headline numbers
t = sorted((float(r['tonnes']), r['area'], r['flag']) for r in rows)[::-1]; tot = sum(a for a, _, _ in t); off = sum(float(r['tonnes']) for r in rows if r['flag'] == 'A')
log['4_headline'] = {'done': True, 'two_largest': [t[0][1], t[1][1]], 'two_largest_share_pct': round(100 * (t[0][0] + t[1][0]) / tot, 1), 'two_largest_flags': [t[0][2], t[1][2]], 'official_share_pct': round(100 * off / tot, 1), 'countries_with_an_official_figure': sum(1 for r in rows if r['flag'] == 'A'),
                         'equal': bool(round(100 * (t[0][0] + t[1][0]) / tot, 1) == plog['two_largest_share_pct'] and round(100 * off / tot, 1) == plog['official_share_pct'])}

# 5. FAO live API (second source): tried
try:
    code = urllib.request.urlopen(urllib.request.Request('https://faostatservices.fao.org/api/v1/en/data/QCL?area=706&item=1130&element=5510&year=2024', headers={'User-Agent': 'personal-map-script/1.0'}), timeout=60).status
except urllib.error.HTTPError as e: code = e.code
except Exception as e: code = f'{type(e).__name__}'
log['5_fao_live_api'] = {'done': False, 'http_status': code, 'note': 'needs an authorisation header; not available, so the table has no second source of FAO numbers beyond the internal aggregates in check 2'}
checks = [log[k] for k in ('1_projection', '2_aggregates', '3_circles_inside_country', '4_headline')]
log['checks_done'] = len(checks); log['checks_not_done'] = ['5_fao_live_api']; log['passed'] = bool(all(c['equal'] for c in checks))
(DATA / 'validation_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps(log, indent=1))
assert log['passed'], 'a check failed: see data/validation_log.json'
