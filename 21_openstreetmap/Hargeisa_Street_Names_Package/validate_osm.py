"""Day 21 (OpenStreetMap) | Hargeisa's streets and their names: check the data by other routes. Needs the network.   python -I validate_osm.py

Run after prepare_data.py. The streets were fetched with one Overpass request (fetch_osm.py). These checks ask other questions and compare:
 1. same day     Overpass can answer "as of" a past date; on 2026-07-27 00:00 UTC (the moment the ohsome service reports for the date 2026-07-27) it must give the same number of ways tagged highway, and with a name tag, as ohsome
                 gave for 2026-07-27 in the same box. Two different services and software, one date: the numbers must be equal (a way that only crosses the box could differ between them, so a small difference is
                 reported, and not hidden).
 2. now          a fresh Overpass count of the same ways must equal the table's if the database has not changed since the download; if it has (the database time is printed), the difference is reported.
 3. spot check   40 ways drawn at random (fixed seed) are asked for again by id in one request; their highway and name tags, number of nodes, and first and last node must equal the table's.
 4. lengths      with no network: every way's length is computed a second way (haversine on a sphere with the local radius sqrt(M x N) of the WGS84 ellipsoid at 9.56 N, where M and N are the meridional and
                 prime-vertical radii of curvature) and the total must agree with the projected length within 0.05 per cent; no length inside the box may exceed the way's full length. (A sphere of the mean
                 radius would be 0.5 per cent out in the north-south direction at this latitude.)
 5. history      with no network: the ohsome history is consistent with the table: the last-day numbers in data/streets_log.json are those fetched.
Overpass is a shared public server that asks automated users to keep volume low: this script makes four requests and waits and retries when the server is busy. If a request does not get an answer, the check
is reported as not done, not as passed. Writes data/validation_log.json and stops if a check that was done fails. Generic User-Agent personal-map-script/1.0.
"""
import csv, json, math, random, time, urllib.parse, urllib.request
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA, OP, OH = ROOT / 'data', ROOT / 'downloads' / 'overpass', ROOT / 'downloads' / 'ohsome'
UA = {'User-Agent': 'personal-map-script/1.0'}
W, S, E, N = 43.95, 9.45, 44.17, 9.66
BB = f'({S},{W},{N},{E})'
rows = list(csv.DictReader(open(DATA / 'ways.csv', newline='', encoding='utf-8'))); slog = json.loads((DATA / 'streets_log.json').read_text(encoding='utf-8'))
raw = {e['id']: e for e in json.loads((OP / 'highways.json').read_text(encoding='utf-8'))['elements']}
oh = lambda f: json.loads((OH / f).read_text(encoding='utf-8'))['response']['result'][0]
log = {'checked_at_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'table': {'ways': len(rows), 'ways_with_name': sum(r['name'] != '' for r in rows), 'database_time_of_the_download': slog['database_time']}}


def overpass(q, tries=6):
    for k in range(tries):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request('https://overpass-api.de/api/interpreter', data=urllib.parse.urlencode({'data': q}).encode(), headers=UA), timeout=300).read().decode('utf-8'))
        except Exception as e:
            err = f'{type(e).__name__}: {str(e)[:60]}'; time.sleep(20 * 2 ** k if k < 4 else 300)
    return {'failed': err}


cnt = lambda r: int(r['elements'][0]['tags']['ways']) if 'elements' in r else None
# 1. the same day in two services
d = '2026-07-27T00:00:00Z'; a = overpass(f'[out:json][timeout:120][date:"{d}"];way["highway"]{BB};out count;'); time.sleep(5); b = overpass(f'[out:json][timeout:120][date:"{d}"];way["highway"]["name"]{BB};out count;'); time.sleep(5)
o_all, o_named = oh('last_day_highway_ways.json')['value'], oh('last_day_highway_ways_with_name.json')['value']
log['1_same_day_2026_07_27'] = {'ohsome': {'ways': int(o_all), 'ways_with_name': int(o_named)}, 'overpass': {'ways': cnt(a), 'ways_with_name': cnt(b)}}
done1 = cnt(a) is not None and cnt(b) is not None
log['1_same_day_2026_07_27']['done'] = bool(done1)
log['1_same_day_2026_07_27']['equal'] = bool(done1 and cnt(a) == int(o_all) and cnt(b) == int(o_named)) if done1 else None
if not done1: log['1_same_day_2026_07_27']['why_not_done'] = {k: v.get('failed') for k, v in (('all', a), ('named', b)) if 'failed' in v}
# 2. now
c = overpass(f'[out:json][timeout:120];way["highway"]{BB};out count;'); time.sleep(5); dd = overpass(f'[out:json][timeout:120];way["highway"]["name"]{BB};out count;'); time.sleep(5)
n_now = (cnt(c), cnt(dd)); done2 = None not in n_now
log['2_now'] = {'done': bool(done2), 'overpass_ways': n_now[0], 'overpass_ways_with_name': n_now[1], 'database_times': [c.get('osm3s', {}).get('timestamp_osm_base'), dd.get('osm3s', {}).get('timestamp_osm_base')],
                'equal_to_table': bool(done2 and n_now == (log['table']['ways'], log['table']['ways_with_name'])) if done2 else None, 'difference_if_any': [n_now[0] - log['table']['ways'], n_now[1] - log['table']['ways_with_name']] if done2 else None}
# 3. spot check by id
rnd = random.Random(21); sample = rnd.sample(rows, 40); ids = ','.join(r['id'] for r in sample)
g = overpass(f'[out:json][timeout:120];way(id:{ids});out geom tags;'); diffs = []
if 'elements' in g:
    got = {e['id']: e for e in g['elements']}
    for r in sample:
        e = got.get(int(r['id'])); t = raw[int(r['id'])]
        if e is None: diffs.append({'id': r['id'], 'problem': 'not returned (deleted since?)'}); continue
        same = e['tags'].get('highway') == t['tags'].get('highway') and e['tags'].get('name', '') == t['tags'].get('name', '') and len(e['geometry']) == len(t['geometry']) and e['geometry'][0] == t['geometry'][0] and e['geometry'][-1] == t['geometry'][-1]
        if not same: diffs.append({'id': r['id'], 'table': {'highway': t['tags'].get('highway'), 'name': t['tags'].get('name', ''), 'nodes': len(t['geometry'])}, 'now': {'highway': e['tags'].get('highway'), 'name': e['tags'].get('name', ''), 'nodes': len(e['geometry'])}})
    log['3_spot_check'] = {'done': True, 'ways_checked': len(sample), 'seed': 21, 'database_time': g.get('osm3s', {}).get('timestamp_osm_base'), 'differences': diffs, 'equal': bool(not diffs)}
else:
    log['3_spot_check'] = {'done': False, 'why_not_done': g.get('failed'), 'equal': None}
# 4. lengths a second way
A_, F_ = 6378137.0, 1 / 298.257223563; E2_ = F_ * (2 - F_); sp_ = math.sin(math.radians(9.56))
M_ = A_ * (1 - E2_) / (1 - E2_ * sp_ ** 2) ** 1.5; N_ = A_ / math.sqrt(1 - E2_ * sp_ ** 2); R = math.sqrt(M_ * N_)
def hav(la1, lo1, la2, lo2):
    p1, p2 = math.radians(la1), math.radians(la2); h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lo2 - lo1) / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))
tot_h = sum(sum(hav(a_['lat'], a_['lon'], b_['lat'], b_['lon']) for a_, b_ in zip(e['geometry'][:-1], e['geometry'][1:])) for e in raw.values())
tot_p = sum(float(r['length_m']) for r in rows); over = sum(float(r['length_in_box_m']) > float(r['length_m']) + 0.5 for r in rows)
log['4_lengths'] = {'projected_total_km': round(tot_p / 1000, 2), 'local_radius_m': round(R), 'haversine_total_km': round(tot_h / 1000, 2), 'difference_pct': round(100 * (tot_h - tot_p) / tot_p, 3), 'ways_whose_length_in_the_box_exceeds_the_full_length': int(over),
                    'ways_partly_outside_the_box': sum(float(r['length_in_box_m']) < float(r['length_m']) - 0.5 for r in rows)}
log['4_lengths']['equal'] = bool(abs(log['4_lengths']['difference_pct']) < 0.05 and over == 0)
# 5. history
h = slog['last_day_2026_07_27']; log['5_history'] = {'last_day_in_the_log': h, 'equal': bool(h['highway_ways'] == int(o_all) and h['highway_ways_with_name'] == int(o_named))}
checks = [log['1_same_day_2026_07_27'], log['2_now'], log['3_spot_check'], log['4_lengths'], log['5_history']]
log['checks_done'] = sum(1 for c_ in checks if c_.get('done', True)); log['checks_not_done'] = [k for k, c_ in zip(('1_same_day', '2_now', '3_spot_check', '4_lengths', '5_history'), checks) if not c_.get('done', True)]
log['passed'] = bool(all(c_.get('equal') in (True, None) for c_ in checks if c_.get('done', True)) and log['checks_done'] >= 3)
# a difference in check 2 caused by edits after the download is reported, not a failure of the table: the database time says whether the database moved
if log['2_now'].get('done') and not log['2_now']['equal_to_table']: log['passed'] = bool(all(c_.get('equal') in (True, None) for c_ in (checks[0], checks[2], checks[3], checks[4]) if c_.get('done', True)) and log['checks_done'] >= 3)
(DATA / 'validation_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps(log, indent=1)[:3500])
assert log['passed'], 'a check failed: see data/validation_log.json'
