"""Day 20 (Hexagons) | Earthquakes in the Horn of Africa and Arabia, 1973 to 2025: check the catalogue and the hexagons by other routes. Needs the network.   python -I validate_events.py

Run after prepare_data.py and prepare_geometry.py. The earthquakes were fetched in windows of five years (fetch_usgs.py). These checks ask the service other questions and compare the answers with the table:
 1. years      the service's own count for each calendar year 1973 to 2025 (53 questions, a different split of time from the windows) must equal the number of events of that year in data/events.csv, exactly.
 2. magnitude  the service's count of events at or above 5.0, 5.5, 6.0 and 6.5 must equal the table's.
 3. frame      the service's count for the frame box itself (28 to 62 E, 5 S to 24 N) must equal the number of table events inside that box.
 4. spot check 40 events drawn at random (fixed seed) are fetched one by one by id (a different answer: GeoJSON) and their time, position, depth and magnitude must equal the table's.
 5. hexagons   with no network: the counts of the hexagons add up to all events; the independent nearest-centre assignment was identical (asserted in prepare_geometry.py); the number of hexagons whose centre lies in
               the frame is what the frame's area divided by a cell's area gives (within 1 per cent); and the projected frame has the area the box has on the WGS84 ellipsoid.
Events are revised in the catalogue from time to time; a difference caused by a revision after the fetch would show here and the log says which. Writes data/validation_log.json; stops if a check fails.
Requests carry the generic User-Agent personal-map-script/1.0.
"""
import csv, json, math, random, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA, D = ROOT / 'data', ROOT / 'downloads' / 'usgs'
API, UA = 'https://earthquake.usgs.gov/fdsnws/event/1', {'User-Agent': 'personal-map-script/1.0'}
fetch = json.loads((D / 'fetch_log.json').read_text(encoding='utf-8')); BASE = dict(fetch['base_filters'])
ev = list(csv.DictReader(open(DATA / 'events.csv', newline='', encoding='utf-8')))
glog = json.loads((DATA / 'geometry_log.json').read_text(encoding='utf-8'))


def get(path, params, timeout=120):
    url = f'{API}/{path}?{urllib.parse.urlencode(params)}'
    for k in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read().decode('utf-8')
        except Exception:
            time.sleep(8 * (k + 1))
    raise SystemExit(f'STOP: {url} failed')


count = lambda **kw: int(get('count', {**BASE, **kw}))
log = {'checked_at_utc': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 'fetched': [fetch['first_window_fetched'], fetch['last_window_fetched']]}
# 1. calendar years
mine = {}
for e in ev: mine[int(e['time'][:4])] = mine.get(int(e['time'][:4]), 0) + 1
yr, bad = {}, []
for y in range(1973, 2026):
    n = count(starttime=f'{y}-01-01', endtime=f'{y + 1}-01-01'); yr[y] = n; time.sleep(0.15)
    if n != mine.get(y, 0): bad.append({'year': y, 'service': n, 'table': mine.get(y, 0)})
log['1_calendar_years'] = {'years': len(yr), 'sum_of_service_counts': sum(yr.values()), 'events_in_table': len(ev), 'mismatches': bad, 'equal': bool(not bad and sum(yr.values()) == len(ev))}
# 2. magnitude thresholds
mag = {}
for m in (5.0, 5.5, 6.0, 6.5):
    n = count(starttime='1973-01-01', endtime='2026-01-01', minmagnitude=str(m)); t = sum(float(e['mag']) >= m for e in ev); mag[str(m)] = {'service': n, 'table': t}; time.sleep(0.15)
log['2_magnitude_thresholds'] = {'at_or_above': mag, 'equal': all(v['service'] == v['table'] for v in mag.values())}
# 3. the frame box
fr = {'minlatitude': '-5', 'maxlatitude': '24', 'minlongitude': '28', 'maxlongitude': '62', 'starttime': '1973-01-01', 'endtime': '2026-01-01'}
n_fr = count(**fr); t_fr = sum(28.0 <= float(e['longitude']) <= 62.0 and -5.0 <= float(e['latitude']) <= 24.0 for e in ev)
log['3_frame_box'] = {'service': n_fr, 'table': t_fr, 'equal': bool(n_fr == t_fr)}
# 4. spot check by id
rnd = random.Random(20); sample = rnd.sample(ev, 40); diffs = []
for e in sample:
    g = json.loads(get('query', {'eventid': e['id'], 'format': 'geojson'}))
    lo, la, dp = g['geometry']['coordinates']; pr = g['properties']
    got = {'time': datetime.fromtimestamp(pr['time'] / 1000, tz=timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z', 'latitude': la, 'longitude': lo, 'depth': dp, 'mag': pr['mag']}
    want = {'time': e['time'], 'latitude': float(e['latitude']), 'longitude': float(e['longitude']), 'depth': float(e['depth_km']), 'mag': float(e['mag'])}
    ok = got['time'] == want['time'] and all(abs(got[k] - want[k]) < 1e-6 for k in ('latitude', 'longitude', 'depth', 'mag'))
    if not ok: diffs.append({'id': e['id'], 'table': want, 'service': got})
    time.sleep(0.2)
log['4_spot_check'] = {'events_checked': len(sample), 'seed': 20, 'differences': diffs, 'equal': bool(not diffs)}
# 5. hexagons and frame, no network
z = np.load(DATA / 'base.npz'); fr_xy = z['frame_xy'].astype(float); hn = z['hex_n']
A, F = 6378137.0, 1 / 298.257223563; E2 = F * (2 - F); E = math.sqrt(E2)
q = lambda p: (1 - E2) * (math.sin(p) / (1 - E2 * math.sin(p) ** 2) - (1 / (2 * E)) * math.log((1 - E * math.sin(p)) / (1 + E * math.sin(p))))
lo0, lo1, la0, la1 = (math.radians(v) for v in (28.0, 62.0, -5.0, 24.0)); area_ell = A * A / 2 * (lo1 - lo0) * (q(la1) - q(la0))
x, y = fr_xy[:, 0], fr_xy[:, 1]; area_fr = 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))
cell = glog['hexagons']['area_km2'] * 1e6; n_exp = area_fr / cell; n_got = glog['hexagons']['cells_in_the_frame_by_centre']
log['5_hexagons_and_frame'] = {'counts_add_up_to_all_events': bool(int(hn.sum()) == len(ev)), 'independent_assignment_identical': bool(glog['hexagons']['independent_nearest_centre_assignment_identical']),
                               'cells_in_the_frame_by_centre': n_got, 'frame_area_over_cell_area': round(n_exp, 1), 'cells_within_1_percent': bool(abs(n_got - n_exp) / n_exp < 0.01),
                               'area_of_the_box_on_the_ellipsoid_km2': round(area_ell / 1e6), 'area_of_the_projected_frame_km2': round(area_fr / 1e6), 'frame_area_equal': bool(abs(area_fr - area_ell) / area_ell < 0.0005)}
log['5_hexagons_and_frame']['equal'] = bool(all(v for k, v in log['5_hexagons_and_frame'].items() if isinstance(v, bool)))
log['passed'] = bool(log['1_calendar_years']['equal'] and log['2_magnitude_thresholds']['equal'] and log['3_frame_box']['equal'] and log['4_spot_check']['equal'] and log['5_hexagons_and_frame']['equal'])
(DATA / 'validation_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps({k: v for k, v in log.items()}, indent=1)[:3500])
assert log['passed'], 'a check failed: see data/validation_log.json'
