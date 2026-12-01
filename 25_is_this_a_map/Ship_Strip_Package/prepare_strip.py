"""#30DayMapChallenge 2026 | Day 25: Is this a map? | A strip of ships: lay IMF PortWatch's daily ship counts for the Bab el-Mandeb Strait on a calendar (a year in each row, a day in each column), and prepare the little locator map. No network.   python -I prepare_strip.py

Reads (SHA-256 asserted)
  downloads/portwatch_daily_chokepoints/rows.json     one row for each day, 2019-01-01 to the day of the request, of the chokepoint 'Bab el-Mandeb Strait' (portid chokepoint4): n_container, n_dry_bulk, n_general_cargo, n_roro, n_tanker, n_cargo, n_total, capacity_*
  downloads/portwatch_chokepoint_point/row.json       the chokepoint's row in PortWatch's database, with its point (lat, lon)
  downloads/portwatch_dataset_description/metadata.xml   the service's own description of the data (what a transit is, what n_total is)
  downloads/natural_earth/countries/                  Natural Earth 1:10m admin_0 countries (a copy of the file that Days 12 and 24 used), for the locator only
What is checked on the way: the dates run without a gap or a repeat from the first to the last day; every count is a whole number of at least 0; n_total is the sum of the five types in every row (as the description says: n_cargo is the sum without tankers and is not added again).
The calendar: row = year, column = the day in a leap year's calendar (1 January is column 1, 29 February column 60, 31 December column 366). A year that is not a leap year leaves column 60 empty; the days after the last day of the series stay empty. The colour is n_total, the number of ships that crossed the strait that day.
Statistics for the README and the post: mean, median, least and most for each year; the mean for each month; the three days on which PortWatch says its ship-tracking source had a blackout (12 May 2022, 14 February 2023 and 9 January 2024) beside the days around them.
The locator: Natural Earth's land (the countries joined as one shape, so that no border is drawn) in the box 32 to 54 E, 6 to 24 N, and the chokepoint's point. Equirectangular, true scale at 15 N, centred on 43 E (x = R cos(15 N) (lon - 43 E), y = R lat; R = 6,371 km).
Writes data/daily.csv, data/grid.npz, data/locator.npz and data/strip_log.json.
Tools: ogr2ogr from the GDAL command-line tools on PATH; numpy.
"""
import csv, datetime, hashlib, html, json, math, re, shutil, statistics, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DL, DATA = ROOT / 'downloads', ROOT / 'data'
ROWS, POINT, DESC = DL / 'portwatch_daily_chokepoints' / 'rows.json', DL / 'portwatch_chokepoint_point' / 'row.json', DL / 'portwatch_dataset_description' / 'metadata.xml'
NEC = DL / 'natural_earth' / 'countries' / 'ne_10m_admin_0_countries.zip'
SHA = {ROWS: 'e879b63ab180a8c4e963b5ae0c1c5a1bf53f38083b6e17c773b1a395ac91c2c1', POINT: '127221b379ac83836548d7a323cc5878339173183e49fcfb9ac50ceccef5ddbb', DESC: 'aece38fe05d071f32f90ebdb71210a0f90d9b42c686ce40f5124829ada04daf4', NEC: 'ce1ac7036499a0edd641fbc093cd209a98f96a49d2eca8480aaacad35138a7f6'}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for p, h in SHA.items():
    assert sha(p) == h, f'{p.name} is not the file this package was built from'
csv.field_size_limit(10 ** 9)
OGR = shutil.which('ogr2ogr', path='/opt/homebrew/bin:/usr/bin:/bin'); assert OGR, 'ogr2ogr (GDAL command-line tools) is needed'
TYPES = ('n_container', 'n_dry_bulk', 'n_general_cargo', 'n_roro', 'n_tanker')
LOC = (32.0, 54.0, 6.0, 24.0); R, LON0, LAT0 = 6371.0, 43.0, 15.0
BLACKOUTS = ('2022-05-12', '2023-02-14', '2024-01-09')

# ---- the series
j = json.loads(ROWS.read_text(encoding='utf-8')); assert not j.get('exceededTransferLimit'); rows = [f['attributes'] for f in j['features']]
assert all(r['portid'] == 'chokepoint4' and r['portname'] == 'Bab el-Mandeb Strait' for r in rows)
dates = [datetime.date.fromisoformat(r['date'][:10]) for r in rows]
assert dates == sorted(dates) and all((b - a).days == 1 for a, b in zip(dates, dates[1:])), 'a gap or a repeat in the dates'
assert all(isinstance(r[k], int) and r[k] >= 0 for r in rows for k in TYPES + ('n_cargo', 'n_total'))
assert all(r['n_total'] == sum(r[k] for k in TYPES) and r['n_cargo'] == r['n_total'] - r['n_tanker'] for r in rows), 'n_total is not the sum of the types'
assert all(r['year'] == d.year and r['month'] == d.month and r['day'] == d.day for r, d in zip(rows, dates))
nt = np.array([r['n_total'] for r in rows]); n = len(rows)
with open(DATA / 'daily.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['date', 'n_total', *TYPES, 'n_cargo'])
    for r, d in zip(rows, dates): w.writerow([d.isoformat(), r['n_total'], *[r[k] for k in TYPES], r['n_cargo']])

# ---- the calendar
Y0, Y1 = dates[0].year, dates[-1].year; years = np.arange(Y0, Y1 + 1)
slot_of = lambda d: datetime.date(2020, d.month, d.day).timetuple().tm_yday                   # the day in a leap year's calendar
grid = np.full((len(years), 366), -1, np.int16)
for d, v in zip(dates, nt): grid[d.year - Y0, slot_of(d) - 1] = v
assert int((grid >= 0).sum()) == n and not (grid[:, 59][[y % 4 != 0 for y in years]] >= 0).any()
month_slot = [slot_of(datetime.date(2020, m, 15)) for m in range(1, 13)]

# ---- statistics
by_year = {}
for y in years:
    v = nt[[d.year == y for d in dates]]; by_year[int(y)] = {'days': int(len(v)), 'mean': float(v.mean()), 'median': float(np.median(v)), 'min': int(v.min()), 'max': int(v.max())}
by_month = {}
for d, v in zip(dates, nt): by_month.setdefault(f'{d.year}-{d.month:02d}', []).append(int(v))
by_month = {k: {'days': len(v), 'mean': statistics.mean(v)} for k, v in by_month.items()}
di = {d.isoformat(): i for i, d in enumerate(dates)}
blackouts = {b: {'n_total': int(nt[di[b]]), 'two_days_before_to_two_days_after': [int(v) for v in nt[di[b] - 2:di[b] + 3]]} for b in BLACKOUTS}
imax, imin = int(nt.argmax()), int(nt.argmin())
desc = html.unescape(re.sub(r'<[^>]+>', ' ', html.unescape(DESC.read_text(encoding='utf-8')))); desc = re.sub(r'\s+', ' ', desc)

# ---- the locator
def parse_wkt(wkt):
    parts = re.findall(r'\(\((?:[^()]|\)\s*,\s*\()*\)\)', wkt) if wkt.startswith('MULTI') else [wkt[wkt.index('('):]]
    return [[np.array([[float(v) for v in pt.split()[:2]] for pt in ring.split(',')], dtype=np.float64) for ring in re.findall(r'\(([^()]+)\)', pw)] for pw in parts]
def proj(lon, lat): return R * 1000 * math.cos(math.radians(LAT0)) * np.radians(np.asarray(lon) - LON0), R * 1000 * np.radians(np.asarray(lat))
def densify(a, step=0.1):
    out = [a[:1]]
    for u, v in zip(a[:-1], a[1:]):
        k = int(math.ceil(max(abs(v[0] - u[0]), abs(v[1] - u[1])) / step))
        if k > 1: out.append(u + (v - u) * (np.arange(1, k) / k)[:, None])
        out.append(v[None, :])
    return np.concatenate(out)
def projd(a): d = densify(a); x, y = proj(d[:, 0], d[:, 1]); return np.column_stack([x, y]).astype(np.float64)
def pack(arrs): return np.concatenate(arrs), np.concatenate([[0], np.cumsum([len(a) for a in arrs])]).astype(np.int64)
with tempfile.TemporaryDirectory() as td:
    td = Path(td); box = [str(LOC[0] - 1), str(LOC[2] - 1), str(LOC[1] + 1), str(LOC[3] + 1)]
    env = {'PATH': '/opt/homebrew/bin:/usr/bin:/bin', 'GDAL_PAM_ENABLED': 'NO'}
    r = subprocess.run([OGR, '-q', '-f', 'GPKG', str(td / 'c.gpkg'), f'/vsizip/{NEC}/ne_10m_admin_0_countries.shp', '-clipsrc', *box, '-select', 'ADM0_A3', '-nln', 'countries', '-nlt', 'PROMOTE_TO_MULTI'], capture_output=True, text=True, env=env); assert r.returncode == 0, r.stderr[:400]
    r = subprocess.run([OGR, '-q', '-f', 'CSV', str(td / 'u.csv'), str(td / 'c.gpkg'), '-dialect', 'SQLITE', '-sql', 'SELECT ST_Union(geom) AS geom FROM countries', '-lco', 'GEOMETRY=AS_WKT'], capture_output=True, text=True, env=env); assert r.returncode == 0, r.stderr[:400]
    urows = list(csv.DictReader(open(td / 'u.csv', newline='', encoding='utf-8'))); assert len(urows) == 1
land = [ring for poly in parse_wkt(urows[0]['geom']) for k, ring in enumerate(poly) if len(ring) >= 4]; assert land
pt = json.loads(POINT.read_text(encoding='utf-8'))['features'][0]; plat, plon = pt['attributes']['lat'], pt['attributes']['lon']
assert abs(pt['geometry']['x'] - plon) < 1e-6 and abs(pt['geometry']['y'] - plat) < 1e-6 and pt['attributes']['portid'] == 'chokepoint4'
land_xy, land_off = pack([projd(r_).astype(np.float32) for r_ in land]); px, py = proj(plon, plat)
np.savez_compressed(DATA / 'locator.npz', land_xy=land_xy, land_off=land_off, point_xy=np.array([px, py]), box=np.array(LOC), projection=np.array([R, LON0, LAT0]))
np.savez_compressed(DATA / 'grid.npz', grid=grid, years=years, month_slot=np.array(month_slot))

log = {'series': {'rows': n, 'first_date': dates[0].isoformat(), 'last_date': dates[-1].isoformat(), 'days_between_inclusive': (dates[-1] - dates[0]).days + 1, 'mean': float(nt.mean()), 'median': float(np.median(nt)), 'min': int(nt.min()), 'min_date': dates[imin].isoformat(), 'max': int(nt.max()), 'max_date': dates[imax].isoformat(),
                 'n_total_is_the_sum_of_the_five_types_in_every_row': True, 'requested_at_utc': (DL / 'portwatch_daily_chokepoints' / 'request.txt').read_text(encoding='utf-8').splitlines()[1]},
       'by_year': by_year, 'by_month': by_month, 'blackout_days_named_by_portwatch': blackouts, 'point': {'lat': plat, 'lon': plon, 'name': pt['attributes']['fullname']},
       'description_found': {'48_hours': '48 hours' in desc, 'sum_sentence': bool(re.search(r'sum of\s*n_container,\s*n_dry_bulk,\s*n_general_cargo,\s*n_roro\s*and\s*n_tanker', desc)), 'transit_sentence': 'a transit call is defined when a ship transits through the chokepoint boundary' in desc},
       'locator': {'box_lon_lat': list(LOC), 'projection': {'name': 'equirectangular, true scale at 15 N', 'radius_km': R, 'lon0': LON0, 'lat0': LAT0}, 'land_rings': len(land)}, 'grid': {'years': [int(years[0]), int(years[-1])], 'columns': 366, 'cells_with_a_count': int((grid >= 0).sum())}}
(DATA / 'strip_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps({k: log[k] for k in ('series', 'description_found', 'point')}, indent=1)); print({y: round(v['mean'], 1) for y, v in by_year.items()}); print(blackouts)
