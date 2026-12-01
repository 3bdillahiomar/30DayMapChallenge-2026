"""#30DayMapChallenge 2026 | Day 23: Taste | How salty the sea is around the Horn of Africa: check the table by other routes. Needs the network (NOAA's OPeNDAP service) and local GDAL tools.   python -I validate_salinity.py

Run after prepare_data.py. The table was made from GeoTIFFs that the server's WCS service wrote. Here:
 1. dap_squares   60 sea squares and 10 land squares of the download, drawn at random (fixed seed), are read again through the same server's OPeNDAP service (a different way of reading the same file, with its own latitude and longitude):
                  s_an, s_mn, s_dd and the square's coordinates must equal the table's (s_an and s_mn within 0.0001; s_dd exactly; the fill value where the table has none; land squares must be fill).
 2. world_mean    the whole 1 degree surface slice of s_an is read through OPeNDAP (64,800 values) and the area-weighted world mean is computed again: it must equal the one in the log within 0.001.
 3. projection    PROJ's own `laea` (gdaltransform, same sphere, same centre) equals the numpy projection at 3,000 places within 1 m.
 4. seas          the squares of each named sea are found again with a second point-in-polygon method (ray casting) and must be the same squares as the table's (up to 3 squares on a polygon's edge).
 5. statistics    the shares and means in the log, and the shares of squares without a measurement among the squares at or above and below salinity 38 in the frame, are recomputed from data/cells.csv: they must equal the log's.
Writes data/validation_log.json; stops if a check fails.
"""
import csv, json, math, random, re, shutil, subprocess, tempfile, time, urllib.request
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA, DL = ROOT / 'data', ROOT / 'downloads'
PATH = '/opt/homebrew/bin:/usr/bin:/bin'
GT, OGR = shutil.which('gdaltransform', path=PATH), shutil.which('ogr2ogr', path=PATH); assert GT and OGR
DAP = 'https://www.ncei.noaa.gov/thredds-ocean/dodsC/woa23/DATA/salinity/netcdf/decav91C0/'
F025, F100 = DAP + '0.25/woa23_decav91C0_s00_04.nc', DAP + '1.00/woa23_decav91C0_s00_01.nc'
slog = json.loads((DATA / 'salinity_log.json').read_text(encoding='utf-8')); R, LON0, LAT0 = slog['projection']['radius_m'], slog['projection']['lon0'], slog['projection']['lat0']
cells = list(csv.DictReader(open(DATA / 'cells.csv', newline='', encoding='utf-8')))
csv.field_size_limit(10 ** 9)
log = {'checked_at_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}


def get(url, tries=4, timeout=180):
    for k in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'personal-map-script/1.0'}), timeout=timeout).read().decode('utf-8')
        except Exception as e:
            err = f'{type(e).__name__}: {str(e)[:70]}'; time.sleep(6 * (k + 1))
    raise SystemExit('could not read ' + url + ' ' + err)


# 1. OPeNDAP, square by square
rng = random.Random(23); sample = rng.sample(cells, 60)
idx = lambda lat, lon: (int(round((float(lat) + 89.875) / 0.25)), int(round((float(lon) + 179.875) / 0.25)))
sea_idx = {idx(c['lat'], c['lon']) for c in cells}; land = []
while len(land) < 10:
    la = rng.uniform(-19.5, 33.5); lo = rng.uniform(26.5, 79.5); i, j = int((la + 90.0) // 0.25), int((lo + 180.0) // 0.25)
    if (i, j) not in sea_idx and (i, j) not in land: land.append((i, j))
FILL = 9.96921e36
def dap_square(i, j):
    sl = lambda v: f'{v}[0:1:0][0:1:0][{i}:1:{i}][{j}:1:{j}]'
    t = get(f'{F025}.ascii?{sl("s_an")},{sl("s_mn")},{sl("s_dd")},lat[{i}:1:{i}],lon[{j}:1:{j}]'); out = {}
    for v in ('s_an', 's_mn', 's_dd'):
        m = re.search(rf'{v}\.{v}\[[^\n]*\n\[0\]\[0\]\[0\], ([^\n]+)', t); assert m, (v, t[:300]); out[v] = float(m.group(1))
    out['lat'] = float(re.search(r'\nlat\[1\]\n([^\n]+)', t).group(1)); out['lon'] = float(re.search(r'\nlon\[1\]\n([^\n]+)', t).group(1)); return out
bad, maxd = [], 0.0
for c in sample:
    i, j = idx(c['lat'], c['lon']); d = dap_square(i, j); time.sleep(0.2)
    ok = abs(d['lat'] - float(c['lat'])) < 1e-4 and abs(d['lon'] - float(c['lon'])) < 1e-4 and d['s_dd'] == float(c['observations']) and abs(d['s_an'] - float(c['analysed_mean'])) < 1e-4
    if int(c['observations']) > 0: ok = ok and abs(d['s_mn'] - float(c['measured_mean'])) < 1e-4; maxd = max(maxd, abs(d['s_mn'] - float(c['measured_mean'])))
    else: ok = ok and d['s_mn'] > 1e30 and c['measured_mean'] == ''
    maxd = max(maxd, abs(d['s_an'] - float(c['analysed_mean'])))
    if not ok: bad.append({'lat': c['lat'], 'lon': c['lon'], 'table': c, 'dap': d})
bad_land = []
for i, j in land:
    d = dap_square(i, j); time.sleep(0.2)
    if not (d['s_an'] > 1e30 and d['s_dd'] == -32767): bad_land.append({'index': [i, j], 'dap': d})
log['1_dap_squares'] = {'done': True, 'sea_squares': len(sample), 'land_squares': len(land), 'seed': 23, 'max_difference': round(maxd, 6), 'sea_differences': bad, 'land_differences': bad_land, 'equal': bool(not bad and not bad_land)}

# 2. the world mean from the whole OPeNDAP slice
t = get(f'{F100}.ascii?s_an[0:1:0][0:1:0][0:1:179][0:1:359]', timeout=300); rows = re.findall(r'\[0\]\[0\]\[(\d+)\], ([^\n]+)', t); assert len(rows) == 180, len(rows)
gl = np.full((180, 360), np.nan)
for i, vals in rows: gl[int(i)] = [float(v) for v in vals.split(',')]
glat = -89.5 + np.arange(180); gw = np.cos(np.radians(glat))[:, None] * np.ones((1, 360)); ok_ = gl < 1e30
mean2 = float((gl * gw)[ok_].sum() / gw[ok_].sum())
log['2_world_mean'] = {'done': True, 'sea_squares': int(ok_.sum()), 'mean_by_opendap': round(mean2, 4), 'mean_in_the_log': slog['world_mean_analysed'], 'squares_in_the_log': slog['world_sea_squares_1deg'], 'equal': bool(abs(mean2 - slog['world_mean_analysed']) < 0.001 and int(ok_.sum()) == slog['world_sea_squares_1deg'])}

# 3. projection by PROJ
def laea(lon, lat):
    p, p0, dl = np.radians(lat), math.radians(LAT0), np.radians(lon - LON0)
    k = np.sqrt(2.0 / (1.0 + math.sin(p0) * np.sin(p) + math.cos(p0) * np.cos(p) * np.cos(dl)))
    return R * k * np.cos(p) * np.sin(dl), R * k * (math.cos(p0) * np.sin(p) - math.sin(p0) * np.cos(p) * np.cos(dl))
g = np.random.default_rng(23); lon = g.uniform(26, 80, 3000); lat = g.uniform(-20, 34, 3000)
src, dst = f'+proj=longlat +R={R} +no_defs', f'+proj=laea +lat_0={LAT0} +lon_0={LON0} +R={R} +x_0=0 +y_0=0 +units=m +no_defs'
r = subprocess.run([GT, '-s_srs', src, '-t_srs', dst], input=''.join(f'{float(a)!r} {float(b)!r}\n' for a, b in zip(lon, lat)), capture_output=True, text=True, env={'PATH': PATH}); assert r.returncode == 0, r.stderr[:300]   # float(): repr of a numpy float is 'np.float64(...)'
v = np.array([[float(q) for q in l.split()[:2]] for l in r.stdout.strip().splitlines()]); assert len(v) == len(lon) and len(np.unique(v[:, 0])) > 1500, 'gdaltransform did not answer for every place'
x, y = laea(lon, lat); d = np.hypot(x - v[:, 0], y - v[:, 1])
log['3_projection'] = {'done': True, 'points': 3000, 'max_difference_m': round(float(d.max()), 6), 'equal': bool(d.max() < 1.0)}

# 4. the seas by a second point-in-polygon method
def ring_contains(poly, px, py):
    xs, ys = poly[:, 0], poly[:, 1]; x1, y1, x2, y2 = xs[:-1], ys[:-1], xs[1:], ys[1:]; res = np.zeros(len(px), bool)
    for a, b, c_, d_ in zip(x1, y1, x2, y2):
        if b == d_: continue
        cond = ((b > py) != (d_ > py)) & (px < (c_ - a) * (py - b) / (d_ - b) + a); res ^= cond
    return res
def wkt_polys(wkt):
    parts = re.findall(r'\(\((?:[^()]|\)\s*,\s*\()*\)\)', wkt) if wkt.startswith('MULTI') else [wkt[wkt.index('('):]]
    return [[np.array([[float(q) for q in pt.split()[:2]] for pt in ring.split(',')]) for ring in re.findall(r'\(([^()]+)\)', pw)] for pw in parts]
with tempfile.TemporaryDirectory() as td:
    td = Path(td); r = subprocess.run([OGR, '-q', '-f', 'CSV', str(td / 'm.csv'), f'/vsizip/{DL / "natural_earth" / "marine_polys" / "ne_10m_geography_marine_polys.zip"}/ne_10m_geography_marine_polys.shp', '-select', 'name', '-lco', 'GEOMETRY=AS_WKT'], capture_output=True, text=True, env={'PATH': PATH}); assert r.returncode == 0
    mrows = {r_['name']: r_['WKT'] for r_ in csv.DictReader(open(td / 'm.csv', newline='', encoding='utf-8'))}
px = np.array([float(c['lon']) for c in cells]); py = np.array([float(c['lat']) for c in cells]); tab = np.array([c['sea'] for c in cells], dtype=object); mine = np.full(len(cells), '', dtype=object); claimed = np.zeros(len(cells), bool)
for name in slog['priority']:
    m = np.zeros(len(cells), bool)
    for poly in wkt_polys(mrows[name]):
        mm = ring_contains(poly[0], px, py)
        for hole in poly[1:]: mm &= ~ring_contains(hole, px, py)
        m |= mm
    mine[m & ~claimed] = name; claimed |= m
diff = int((mine != tab).sum())
log['4_seas'] = {'done': True, 'squares_compared': len(cells), 'squares_named_differently': diff, 'counts_by_the_table': {n: int((tab == n).sum()) for n in slog['priority']}, 'counts_by_ray_casting': {n: int((mine == n).sum()) for n in slog['priority']}, 'equal': bool(diff <= 3)}

# 5. the statistics again, from the table
st = {}
for name in slog['priority']:
    m = tab == name; obs = np.array([int(c['observations']) for c in cells])[m]; an = np.array([float(c['analysed_mean']) for c in cells])[m]; w = np.cos(np.radians(py[m]))
    st[name] = {'squares': int(m.sum()), 'share_without_a_measurement_pct': round(100 * float((obs == 0).mean()), 1), 'mean_analysed': round(float((an * w).sum() / w.sum()), 3), 'observations_total': int(obs.sum())}
cmp_ok = all(st[n]['squares'] == slog['by_sea'][n]['squares'] and st[n]['share_without_a_measurement_pct'] == slog['by_sea'][n]['share_without_a_measurement_pct'] and abs(st[n]['mean_analysed'] - slog['by_sea'][n]['mean_analysed']) < 1e-3 and st[n]['observations_total'] == slog['by_sea'][n]['observations_total'] for n in slog['priority'])
log['5_statistics'] = {'done': True, 'recomputed': st, 'equal': bool(cmp_ok)}
fr = (px >= 30) & (px <= 74) & (py >= -8) & (py <= 31); obs_all = np.array([int(c['observations']) for c in cells]); an_all = np.array([float(c['analysed_mean']) for c in cells]); bd = slog['by_salinity_band']
def band(m): return {'squares': int(m.sum()), 'share_without_a_measurement_pct': round(100 * float((obs_all[m] == 0).mean()), 1), 'observations_total': int(obs_all[m].sum())}
hi, lo = band(fr & (an_all >= bd['threshold'])), band(fr & (an_all < bd['threshold']))
log['5_statistics']['salinity_bands_recomputed'] = {'at_or_above': hi, 'below': lo}
log['5_statistics']['equal'] = bool(log['5_statistics']['equal'] and all(hi[k] == bd['at_or_above'][k] and lo[k] == bd['below'][k] for k in hi))
checks = [log[k] for k in ('1_dap_squares', '2_world_mean', '3_projection', '4_seas', '5_statistics')]
log['checks_done'] = len(checks); log['passed'] = bool(all(c['equal'] for c in checks))
(DATA / 'validation_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps(log, indent=1)[:3500])
assert log['passed'], 'a check failed: see data/validation_log.json'
