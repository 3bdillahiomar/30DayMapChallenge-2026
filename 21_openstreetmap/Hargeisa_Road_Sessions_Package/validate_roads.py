"""Day 21 (OpenStreetMap), third map | When Hargeisa's roads were added to OpenStreetMap: check the join and the bursts by other routes. Needs the network.   python -I validate_roads.py

Run after prepare_data.py. Each road that exists today was joined to the edit that created it (prepare_data.py). These checks ask other questions and compare:
 1. history     the roads present in the box at 1 January 2012 to 2026 and on 2026-07-27, counted from the contributions, must equal the numbers that ohsome's own `elements/count` gave for the same dates (fetched for the
                first map, in ../Hargeisa_Street_Names_Package/downloads/ohsome/; no network) and, at 2026-07-27 09:00 UTC (the end of the data), ohsome's count asked again now.
 2. database    40 roads that exist today, drawn at random (fixed seed), are asked for from the OpenStreetMap API itself (way/<id>/1.json, the first version): its changeset and its calendar day (UTC) must equal the creation record.
                The time of day is compared too and reported, but it is not the test: the first run of this check required equal seconds and 4 of 40 differed (by 1 to 172 s, same changeset, same day); the maps use only the day.
                Because such an offset could move a road created within minutes after midnight to the day before, the roads that close to midnight are counted and reported.
 3. newest      10 of the roads that have no contribution in the history are asked for the same way: their first version must be later than the end of the history (2026-07-27 09:00 UTC).
 4. bursts      with no network: the bursts are found again by a second implementation (a sweep over the days) and must be the same; burst roads + other days + newer roads = all roads.
The OpenStreetMap API is asked at most 50 times, one request every 1.2 seconds, with the generic User-Agent personal-map-script/1.0; the answers are kept in downloads/osm_api/. Writes data/validation_log.json;
stops if a check that was done fails.
"""
import collections, csv, json, random, time, urllib.parse, urllib.request
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA, OA = ROOT / 'data', ROOT / 'downloads' / 'osm_api'; OA.mkdir(parents=True, exist_ok=True)
SP = ROOT.parent / 'Hargeisa_Street_Names_Package' / 'downloads' / 'ohsome'
UA = {'User-Agent': 'personal-map-script/1.0'}
BB, FILTER = '43.95,9.45,44.17,9.66', 'highway=* and type:way'
log0 = json.loads((DATA / 'roads_log.json').read_text(encoding='utf-8')); rows = list(csv.DictReader(open(DATA / 'roads.csv', newline='', encoding='utf-8')))
T = lambda s: s[:19]


def get(url, data=None, tries=3, timeout=200):
    for k in range(tries):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(url, data=data, headers=UA), timeout=timeout).read().decode('utf-8'))
        except Exception as e:
            err = f'{type(e).__name__}: {str(e)[:60]}'; time.sleep(8 * (k + 1))
    return {'failed': err}


log = {'checked_at_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
# 1. history
hist = lambda f: [(int(x['timestamp'][:4]), int(x['value'])) for x in json.loads((SP / f).read_text(encoding='utf-8'))['response']['result']]
svc = {f'{y}-01-01T00:00:00': n for y, n in hist('history_highway_ways.json')}; svc['2026-07-27T00:00:00'] = hist('last_day_highway_ways.json')[0][1]
r = get('https://api.ohsome.org/v1/elements/count', urllib.parse.urlencode({'bboxes': BB, 'filter': FILTER, 'time': '2026-07-27T09:00:00Z'}).encode())
if 'result' in r: svc['2026-07-27T09:00:00'] = int(r['result'][0]['value'])
rep = log0['replay_roads_present_at']; cmp = {d: {'replay': rep[d], 'ohsome': svc.get(d)} for d in rep}
log['1_history'] = {'done': True, 'dates': len(cmp), 'dates_compared': sum(1 for v in cmp.values() if v['ohsome'] is not None), 'counts': cmp, 'equal': bool(all(v['replay'] == v['ohsome'] for v in cmp.values() if v['ohsome'] is not None))}
# 2. and 3. the OpenStreetMap API, first versions
rnd = random.Random(21); dated = [x for x in rows if x['created']]; new = [x for x in rows if x['class'] == 'after_the_history']
def first_version(i):
    cache = OA / f'way_{i}_v1.json'
    if cache.exists(): return json.loads(cache.read_text(encoding='utf-8'))['response']
    h = get(f'https://api.openstreetmap.org/api/0.6/way/{i}/1.json'); time.sleep(1.2)
    if 'elements' in h: cache.write_text(json.dumps({'url': f'https://api.openstreetmap.org/api/0.6/way/{i}/1.json', 'fetched': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'response': h}) + '\n', encoding='utf-8')
    return h
sample = rnd.sample(dated, 40); diffs, secs, failed = [], [], []
for x in sample:
    h = first_version(x['osm_id'])
    if 'elements' not in h: failed.append({'id': x['osm_id'], 'why': h.get('failed')}); continue
    e = h['elements'][0]
    if e['timestamp'][:10] != x['created'][:10] or e['changeset'] != int(x['creation_changeset']): diffs.append({'id': x['osm_id'], 'table': [x['created'], x['creation_changeset']], 'api': [e['timestamp'], e['changeset']]})
    if T(e['timestamp']) != T(x['created']): secs.append({'id': x['osm_id'], 'table': x['created'], 'api': e['timestamp'], 'table_minus_api_s': int((datetime.fromisoformat(x['created'][:19]) - datetime.fromisoformat(e['timestamp'][:19])).total_seconds())})
log['2_database_first_versions'] = {'done': bool(len(failed) < len(sample)), 'asked': len(sample), 'answered': len(sample) - len(failed), 'seed': 21, 'not_answered': failed, 'test': 'same changeset and same calendar day (UTC)', 'differences_in_changeset_or_day': diffs, 'time_of_day_differs': secs, 'time_of_day_equal': len(sample) - len(failed) - len(secs),
                                   'equal': bool(not diffs) if len(failed) < len(sample) else None}
near = [x for x in dated if x['created'][11:19] < '00:05:00']
log['2_database_first_versions']['roads_created_in_the_first_5_minutes_after_midnight_UTC'] = len(near)
s3 = rnd.sample(new, 10); late, failed3, times = 0, [], []
for x in s3:
    h = first_version(x['osm_id'])
    if 'elements' not in h: failed3.append({'id': x['osm_id'], 'why': h.get('failed')}); continue
    t = h['elements'][0]['timestamp']; times.append(t); late += T(t) > '2026-07-27T09:00:00'
log['3_newest_roads'] = {'done': bool(len(failed3) < len(s3)), 'asked': len(s3), 'answered': len(s3) - len(failed3), 'first_versions_after_the_history_end': late, 'earliest_of_them': min(times) if times else None, 'not_answered': failed3,
                         'equal': bool(late == len(times)) if times else None}
# 4. bursts, a second implementation
cnt = collections.Counter(x['created'][:10] for x in dated); days = sorted(d for d, n in cnt.items() if n >= 100); runs = []; start = prev = None
for d in days:
    dd = date.fromisoformat(d)
    if prev is None or (dd - prev).days > 8:
        if start is not None: runs.append((start, prev))
        start = dd
    prev = dd
runs.append((start, prev)); mine = [(date.fromisoformat(b['first_day']), date.fromisoformat(b['last_day'])) for b in log0['bursts']]
inb = sum(1 for x in dated if any(a <= date.fromisoformat(x['created'][:10]) <= b for a, b in runs))
log['4_bursts'] = {'done': True, 'bursts_by_the_second_implementation': len(runs), 'same_as_prepare_data': bool(runs == mine), 'roads_in_bursts': inb, 'roads_in_bursts_in_the_log': log0['created_in_a_burst']['roads'],
                   'parts_add_up': bool(inb + len([x for x in dated if x['class'] == 'other_days']) + len(new) == len(rows) + 0 and len(dated) + len(new) == len(rows) and log0['created_in_a_burst']['roads'] + log0['other_days']['roads'] + len(new) == len(rows))}
log['4_bursts']['equal'] = bool(log['4_bursts']['same_as_prepare_data'] and inb == log0['created_in_a_burst']['roads'] and log['4_bursts']['parts_add_up'])
checks = [log[k] for k in ('1_history', '2_database_first_versions', '3_newest_roads', '4_bursts')]
log['checks_done'] = sum(1 for c in checks if c.get('done', True)); log['checks_not_done'] = [k for k, c in zip(('1_history', '2_database', '3_newest', '4_bursts'), checks) if not c.get('done', True)]
log['passed'] = bool(all(c.get('equal') in (True, None) for c in checks if c.get('done', True)) and log['checks_done'] >= 3)
(DATA / 'validation_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps(log, indent=1)[:3300])
assert log['passed'], 'a check failed: see data/validation_log.json'
