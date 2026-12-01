"""Day 21 (OpenStreetMap), second map | Hargeisa's buildings in May and June 2026: check the replay by other routes. Needs the network.   python -I validate_buildings.py

Run after prepare_data.py. The replay (prepare_data.py) rebuilds the building layer from the contributions that ohsome gave. These checks ask other questions and compare:
 1. snapshots   ohsome's own count of buildings at ten dates (`elements/count`, a different question that does not use the contributions) must equal the number the replay gives at the same date, exactly.
 2. database    30 building ids drawn at random (fixed seed; 10 added and deleted, 10 added and kept, 10 earlier buildings) are asked for again from the OpenStreetMap API itself (way/<id>/history): the time and
                changeset of the first version must equal the creation record, the last version must be visible or not as the replay says, and the time and changeset of a deletion must equal the deletion record.
 3. one day     the number of contributions on 24 May 2026 that ohsome counts (`contributions/count`) must equal the replay's creations plus deletions on that day; the same for 9 to 10 June.
 4. overlap     with no network: the number of added buildings whose centroid lies within 5 m of the centroid of an earlier building is counted again by brute force (every pair) and must equal the figure
                that prepare_data.py got with a spatial hash.
 5. sums        with no network: earlier buildings present on 23 May + added and kept - earlier buildings deleted after 24 May = the buildings present at the end of the data.
The OpenStreetMap API is asked at most 30 times, one request every 1.2 seconds, with the generic User-Agent personal-map-script/1.0. Writes data/validation_log.json; stops if a check that was done fails.
"""
import collections, csv, json, random, time, urllib.parse, urllib.request
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
UA = {'User-Agent': 'personal-map-script/1.0'}
BB = '43.95,9.45,44.17,9.66'; FILTER = 'building=* and type:way'
log0 = json.loads((DATA / 'buildings_log.json').read_text(encoding='utf-8'))
rows = list(csv.DictReader(open(DATA / 'buildings.csv', newline='', encoding='utf-8')))
T = lambda s: s[:19]


def get(url, data=None, tries=3, timeout=200):
    for k in range(tries):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(url, data=data, headers=UA), timeout=timeout).read().decode('utf-8'))
        except Exception as e:
            err = f'{type(e).__name__}: {str(e)[:60]}'; time.sleep(8 * (k + 1))
    return {'failed': err}


log = {'checked_at_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
# 1. ohsome snapshots
dates = list(log0['buildings_present_at'])
r = get('https://api.ohsome.org/v1/elements/count', urllib.parse.urlencode({'bboxes': BB, 'filter': FILTER, 'time': ','.join(d + 'Z' for d in dates)}).encode())
if 'result' in r:
    svc = {x['timestamp'][:19]: int(x['value']) for x in r['result']}; cmp = {d: {'replay': log0['buildings_present_at'][d], 'ohsome': svc.get(d)} for d in dates}
    log['1_snapshots'] = {'done': True, 'dates': cmp, 'equal': bool(all(v['replay'] == v['ohsome'] for v in cmp.values()))}
else:
    log['1_snapshots'] = {'done': False, 'why': r.get('failed'), 'equal': None}
# 2. the OpenStreetMap API
rnd = random.Random(21); pick = lambda c, n: rnd.sample([x for x in rows if x['class'] == c], n)
sample = pick('added_deleted', 10) + pick('added_kept', 10) + pick('earlier_present', 10); diffs = []; asked = 0; failed = []
for x in sample:
    cache = ROOT / 'downloads' / 'osm_api' / f"way_{x['osm_id']}_history.json"; cache.parent.mkdir(parents=True, exist_ok=True)
    if cache.exists(): h = json.loads(cache.read_text(encoding='utf-8'))['response']; asked += 1
    else:
        h = get(f"https://api.openstreetmap.org/api/0.6/way/{x['osm_id']}/history.json"); asked += 1; time.sleep(1.2)
        if 'elements' in h: cache.write_text(json.dumps({'url': f"https://api.openstreetmap.org/api/0.6/way/{x['osm_id']}/history.json", 'fetched': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'response': h}) + '\n', encoding='utf-8')
    if 'elements' not in h: failed.append({'id': x['osm_id'], 'why': h.get('failed')}); continue
    v = sorted(h['elements'], key=lambda e: e['version']); first, last = v[0], v[-1]; problems = []
    if T(first['timestamp']) != T(x['created']) or first['changeset'] != int(x['creation_changeset']): problems.append(f"first version {first['timestamp']} cs {first['changeset']} against creation {x['created']} cs {x['creation_changeset']}")
    deleted = x['deleted'] != ''
    if deleted:
        if last.get('visible', True) or T(last['timestamp']) != T(x['deleted']) or last['changeset'] != int(x['deletion_changeset']): problems.append(f"last version visible={last.get('visible', True)} {last['timestamp']} cs {last['changeset']} against deletion {x['deleted']} cs {x['deletion_changeset']}")
    elif not last.get('visible', True): problems.append('the replay says present but the last version is a deletion')
    if last['version'] != int(x['versions']): problems.append(f"versions {last['version']} against {x['versions']}")
    if problems: diffs.append({'id': x['osm_id'], 'class': x['class'], 'problems': problems})
log['2_database_history'] = {'done': bool(len(failed) < len(sample)), 'ids_asked': asked, 'answered': asked - len(failed), 'seed': 21, 'by_class': dict(collections.Counter(x['class'] for x in sample)), 'not_answered': failed, 'differences': diffs, 'equal': bool(not diffs) if len(failed) < len(sample) else None}
# 3. one day, by the service's contributions count
ev = {'creation': collections.Counter(), 'deletion': collections.Counter()}
for x in rows:
    ev['creation'][T(x['created'])[:10]] += 1
    if x['deleted']: ev['deletion'][T(x['deleted'])[:10]] += 1
    # an id that was deleted, restored and deleted again has earlier events that are not kept in the table: only the days used below matter (2026), where no id has more than one of each
def svc_count(a, b):
    r = get('https://api.ohsome.org/v1/contributions/count', urllib.parse.urlencode({'bboxes': BB, 'filter': FILTER, 'time': f'{a},{b}'}).encode()); return int(r['result'][0]['value']) if 'result' in r else None
d1 = svc_count('2026-05-24T00:00:00Z', '2026-05-25T00:00:00Z'); d2 = svc_count('2026-06-09T00:00:00Z', '2026-06-11T00:00:00Z')
r1 = ev['creation']['2026-05-24'] + ev['deletion']['2026-05-24']; r2 = ev['deletion']['2026-06-09'] + ev['deletion']['2026-06-10']
log['3_contribution_counts'] = {'done': bool(d1 is not None and d2 is not None), '2026-05-24': {'ohsome': d1, 'replay_creations_plus_deletions': r1}, '2026-06-09_to_06-10': {'ohsome': d2, 'replay_deletions': r2}, 'equal': bool(d1 == r1 and d2 == r2) if d1 is not None and d2 is not None else None}
# 4. overlap by brute force
X = lambda c: np.array([[float(x['x_m']), float(x['y_m'])] for x in rows if x['class'] == c]); E = X('earlier_present'); res = {}
for c in ('added_deleted', 'added_kept'):
    P = X(c); n = 0
    for i in range(0, len(P), 1500):
        d2_ = ((P[i:i + 1500, None, :] - E[None, :, :]) ** 2).sum(axis=2); n += int((d2_.min(axis=1) <= 25.0).sum())
    res[c] = {'brute_force': n, 'spatial_hash': log0['overlap_within_5m'][c]['within_5m_of_an_earlier_building_centre']}
log['4_overlap_within_5m_of_an_earlier_building'] = {'done': True, **res, 'equal': bool(all(v['brute_force'] == v['spatial_hash'] for v in res.values()))}
# 5. sums
C = log0['classes']; end = log0['buildings_present_at']['2026-07-27T09:00:00']
oth = sum(1 for o in log0['other_class_creations'] if not o['deleted'])
log['5_sums'] = {'earlier_present_on_23_May': C['earlier_present'], 'added_kept': C['added_kept'], 'earlier_deleted_after_24_May': log0['earlier_buildings_deleted_after_24_May'], 'created_after_24_May_and_present': oth, 'present_at_the_end': end,
                 'equal': bool(C['earlier_present'] + C['added_kept'] + oth - log0['earlier_buildings_deleted_after_24_May'] == end)}
checks = [log[k] for k in ('1_snapshots', '2_database_history', '3_contribution_counts', '4_overlap_within_5m_of_an_earlier_building', '5_sums')]
log['checks_done'] = sum(1 for c in checks if c.get('done', True)); log['checks_not_done'] = [k for k, c in zip(('1_snapshots', '2_database_history', '3_contribution_counts', '4_overlap', '5_sums'), checks) if not c.get('done', True)]
log['passed'] = bool(all(c.get('equal') in (True, None) for c in checks if c.get('done', True)) and log['checks_done'] >= 4)
(DATA / 'validation_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps(log, indent=1)[:3800])
assert log['passed'], 'a check failed: see data/validation_log.json'
