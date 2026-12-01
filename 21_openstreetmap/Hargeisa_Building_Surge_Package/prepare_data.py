"""Day 21 (OpenStreetMap), second map | What happened to Hargeisa's buildings in OpenStreetMap in May and June 2026: replay the history. No network (gdaltransform projects the points).   python -I prepare_data.py

Reads downloads/ohsome/contrib_*.json and *.request.json and fetch_log.json (made by fetch_buildings.py).
Replays every contribution to a building way in the box 43.95 to 44.17 E, 9.45 to 9.66 N, in time order, one OSM id at a time. An id is "present" from its creation (or any later change) until its deletion.
Checks: the windows add up to the count of the whole period; no contribution is repeated (same id, version, time); every id begins with a creation; no id changes after its deletion; every creation has a position.
Position of a building: the centroid of its latest version before deletion (a deletion record has no position).
Classes (by what happened to each building id; "24 May" is the UTC day 2026-05-24):
  earlier_present  created before 24 May 2026 and present on 23 May 2026
  earlier_gone     created before 24 May 2026 and already deleted by 23 May 2026 (not drawn)
  added_deleted    created on 24 May 2026 and absent at the end of the data (27 July 2026)
  added_kept       created on 24 May 2026 and present at the end of the data
  other            any other creation (counted and listed)
An id that was deleted and later restored (the history has 150-odd such ids, all from 2013 to 2020) is present again after the restoration; its first creation sets its class.
Overlap (a plain measure, not a claim about cause): for each building added on 24 May, the distance from its centroid to the nearest centroid of another building that was present on 23 May 2026 (the "earlier"
buildings), and to the nearest centroid of another building added on 24 May; the shares within 5 m are reported.
Writes data/buildings.csv (one row an id), data/buildings_log.json, data/daily_counts.csv (buildings present at the end of each day from 2026-04-15 to 2026-07-27), data/timeline.csv (the count after every
minute that holds an event, from 2026-04-15) and, in the log, the hours of the creations and the deletions.
"""
import collections, csv, json, math, shutil, subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
OH, DATA = ROOT / 'downloads' / 'ohsome', ROOT / 'data'
PROJ = '+proj=laea +lat_0=9.56 +lon_0=44.06 +datum=WGS84 +units=m'; LL = '+proj=longlat +datum=WGS84'
env = {'GDAL_PAM_ENABLED': 'NO', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}
fl = json.loads((OH / 'fetch_log.json').read_text(encoding='utf-8'))
T = lambda s: s[:19]                                                                          # compare ISO strings of the form 2026-05-24T15:31:30Z by their first 19 characters
feats = []
for w in fl['windows']:
    stem = f"contrib_{w['from'].replace('-', '').replace(':', '')}_{w['to'].replace('-', '').replace(':', '')}"
    got = json.loads((OH / f'{stem}.json').read_text(encoding='utf-8'))['features']; assert len(got) == w['contributions'] == w['count_before'] == w['count_after']
    feats += got
assert len(feats) == fl['count_of_the_whole_period'] == fl['sum_of_windows']
seen, ev = set(), collections.defaultdict(list); n_type = collections.Counter()
for f in feats:
    p = f['properties']; oid = int(p['@osmId'].split('/')[1]); assert p['@osmId'].startswith('way/')
    kind = 'creation' if p.get('@creation') else 'deletion' if p.get('@deletion') else 'change'; assert not (p.get('@creation') and p.get('@deletion'))
    key = (oid, p['@version'], kind, p['@timestamp']); assert key not in seen, key; seen.add(key); n_type[kind] += 1
    if kind != 'deletion': assert f['geometry'] is not None and f['geometry']['type'] == 'Point', key
    ev[oid].append((p['@timestamp'], p['@version'], kind, p['@changesetId'], tuple(f['geometry']['coordinates']) if f['geometry'] else None))
rows = []; odd = collections.Counter(); undeleted = 0
for oid, L in ev.items():
    L.sort(key=lambda e: (e[0], e[1]))
    if L[0][2] != 'creation': odd['does not begin with a creation'] += 1
    created = L[0]; final_absent = L[-1][2] == 'deletion'; last_del = [e for e in L if e[2] == 'deletion'][-1] if final_absent else None
    undeleted += any(e[2] != 'deletion' and any(d[2] == 'deletion' and (d[0], d[1]) < (e[0], e[1]) for d in L) for e in L)          # restored after a deletion (an id that was deleted and came back)
    pos = [e for e in L if e[4] is not None][-1][4]
    rows.append({'osm_id': oid, 'created': created[0], 'creation_changeset': created[3], 'deleted': last_del[0] if final_absent else '', 'deletion_changeset': last_del[3] if final_absent else '', 'versions': max(e[1] for e in L),
                 'lon': pos[0], 'lat': pos[1], 'events': [(e[0], e[2]) for e in L]})
assert not odd, odd
rows.sort(key=lambda r: r['osm_id'])
D24 = ('2026-05-24T00:00:00', '2026-05-25T00:00:00'); END = '2026-07-27T09:00:00'
def present_at(r, t):
    last = None
    for ts, kind in r['events']:
        if ts[:19] <= t: last = kind
        else: break
    return last is not None and last != 'deletion'
def cls(r):
    c = T(r['created'])
    if c < D24[0]: return 'earlier_present' if present_at(r, '2026-05-23T23:59:59') else 'earlier_gone'
    if D24[0] <= c < D24[1]: return 'added_deleted' if r['deleted'] else 'added_kept'
    return 'other'
for r in rows: r['class'] = cls(r)
pts = [(r['lon'], r['lat']) for r in rows]
out = subprocess.run(['gdaltransform', '-s_srs', LL, '-t_srs', PROJ], input=''.join(f'{a!r} {b!r}\n' for a, b in pts), capture_output=True, text=True, env=env); assert out.returncode == 0, out.stderr[:200]
xy = np.array([[float(v) for v in l.split()[:2]] for l in out.stdout.strip().splitlines()]); assert len(xy) == len(rows)
xy = np.round(xy, 1)                                                                          # the table keeps 0.1 m; the overlap below is computed from these same values
for r, (x, y) in zip(rows, xy): r['x_m'], r['y_m'] = float(x), float(y)
head = ['osm_id', 'class', 'created', 'creation_changeset', 'deleted', 'deletion_changeset', 'versions', 'lon', 'lat', 'x_m', 'y_m']
with open(DATA / 'buildings.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, head); w.writeheader(); w.writerows({k: r[k] for k in head} for r in rows)

# ---------------------------------------------------------------- state at a time, from a sweep through all events in time order
DATES = ['2026-05-01T00:00:00', '2026-05-23T23:59:59', '2026-05-24T00:00:00', '2026-05-25T00:00:00', '2026-06-01T00:00:00', '2026-06-09T00:00:00', '2026-06-10T00:00:00', '2026-06-11T00:00:00', '2026-07-01T00:00:00', END]
daily = [(datetime(2026, 4, 15) + timedelta(days=i)).strftime('%Y-%m-%d') for i in range((datetime(2026, 7, 27) - datetime(2026, 4, 15)).days + 1)]
marks = sorted(set(DATES + [d + 'T23:59:59' for d in daily[:-1]] + [END]))
allev = sorted(((ts[:19], i, kind) for i, r in enumerate(rows) for ts, kind in r['events']), key=lambda e: (e[0], e[1]))
state = np.zeros(len(rows), bool); cnt = 0; k = 0; at = {}
for ts, i, kind in allev:
    while k < len(marks) and marks[k] < ts: at[marks[k]] = cnt; k += 1
    now_present = kind != 'deletion'
    if now_present != state[i]: cnt += 1 if now_present else -1; state[i] = now_present
while k < len(marks): at[marks[k]] = cnt; k += 1
assert cnt == int(state.sum())
# the count after every minute that holds an event, from 2026-04-15 (for the timeline): a second sweep, with the same rule
state2 = np.zeros(len(rows), bool); c2 = 0; tl = []; cur = None; started = False
for ts, i, kind in allev:
    if not started and ts >= '2026-04-15T00:00:00': tl.append(('2026-04-15T00:00', c2)); started = True
    now_present = kind != 'deletion'
    if now_present != state2[i]: c2 += 1 if now_present else -1; state2[i] = now_present
    if started:
        m = ts[:16]
        if tl and tl[-1][0] == m: tl[-1] = (m, c2)
        else: tl.append((m, c2))
assert c2 == cnt
with open(DATA / 'timeline.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['minute_utc', 'buildings_present_after_that_minute']); w.writerows(tl)
states = {d: at[d] for d in DATES}
days = [(d, at[d + 'T23:59:59'] if d != daily[-1] else at[END]) for d in daily]
with open(DATA / 'daily_counts.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['day', 'buildings_present_at_the_end_of_the_day']); w.writerows(days)
hour = lambda ts: ts[:13]
add_h = collections.Counter(hour(r['created']) for r in rows if r['class'] in ('added_deleted', 'added_kept')); del_h = collections.Counter(hour(r['deleted']) for r in rows if r['deleted'] and T(r['deleted']) >= '2026-05-24')

# ---------------------------------------------------------------- the added buildings: changesets
C = collections.Counter(r['class'] for r in rows)
cs_add = collections.defaultdict(lambda: {'created': 0, 'deleted': 0, 'first': '9', 'last': '0'})
for r in rows:
    if r['class'] in ('added_deleted', 'added_kept'):
        c = cs_add[r['creation_changeset']]; c['created'] += 1; c['deleted'] += bool(r['deleted']); c['first'] = min(c['first'], r['created']); c['last'] = max(c['last'], r['created'])
cs_del = collections.Counter(r['deletion_changeset'] for r in rows if r['deleted'] and T(r['deleted']) >= '2026-06-09')
# ---------------------------------------------------------------- overlap: a spatial hash with 5 m cells
def nearest_within(src, dst, r=5.0, exclude_same=False):
    cell = r; grid = collections.defaultdict(list)
    for j, (x, y) in enumerate(dst): grid[(int(x // cell), int(y // cell))].append(j)
    hits = 0
    for i, (x, y) in enumerate(src):
        cx, cy = int(x // cell), int(y // cell); ok = False
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for j in grid.get((cx + a, cy + b), ()):
                    if exclude_same and j == i: continue
                    if (dst[j][0] - x) ** 2 + (dst[j][1] - y) ** 2 <= r * r: ok = True; break
                if ok: break
            if ok: break
        hits += ok
    return hits
idx = lambda c: [i for i, r in enumerate(rows) if r['class'] == c]
earlier = xy[[i for i, r in enumerate(rows) if r['class'] == 'earlier_present']]
ov = {}
for c in ('added_deleted', 'added_kept'):
    ii = idx(c); P = xy[ii]; ov[c] = {'n': len(ii), 'within_5m_of_an_earlier_building_centre': nearest_within(P, earlier), 'within_5m_of_another_building_added_on_24_May': nearest_within(P, xy[idx('added_deleted') + idx('added_kept')], exclude_same=False)}
ov['added_deleted']['within_5m_of_an_added_and_kept_building_centre'] = nearest_within(xy[idx('added_deleted')], xy[idx('added_kept')])
# the second measure above counts the building itself (distance 0): recompute excluding itself
allnew = idx('added_deleted') + idx('added_kept'); P = xy[allnew]; grid = collections.defaultdict(list)
for j, (x, y) in enumerate(P): grid[(int(x // 5), int(y // 5))].append(j)
def has_other(j):
    x, y = P[j]; cx, cy = int(x // 5), int(y // 5)
    return any(k != j and (P[k][0] - x) ** 2 + (P[k][1] - y) ** 2 <= 25 for a in (-1, 0, 1) for b in (-1, 0, 1) for k in grid.get((cx + a, cy + b), ()))
flags = np.array([has_other(j) for j in range(len(allnew))]); nd = len(idx('added_deleted'))
ov['added_deleted']['within_5m_of_another_building_added_on_24_May'] = int(flags[:nd].sum()); ov['added_kept']['within_5m_of_another_building_added_on_24_May'] = int(flags[nd:].sum())
log = {'fetched_first_to_last': [fl['windows'][0]['from'], fl['finished']], 'service_data_until': fl['service_data_until'], 'contributions': len(feats), 'by_type': dict(n_type), 'ids': len(rows), 'classes': dict(C), 'buildings_present_at': states,
       'creations_on_24_May': {'first': min(r['created'] for r in rows if r['class'] in ('added_deleted', 'added_kept')), 'last': max(r['created'] for r in rows if r['class'] in ('added_deleted', 'added_kept')), 'by_hour_utc': dict(sorted(add_h.items())[-16:])},
       'deletions_from_24_May': {'first': min(r['deleted'] for r in rows if r['deleted'] and T(r['deleted']) >= '2026-05-24'), 'last': max(r['deleted'] for r in rows if r['deleted']), 'by_hour_utc': dict(sorted(del_h.items()))},
       'earlier_buildings_deleted_after_24_May': sum(1 for r in rows if r['class'] == 'earlier_present' and r['deleted']), 'ids_restored_after_a_deletion_historical': int(undeleted),
       'creation_changesets_of_the_added': {'count': len(cs_add), 'largest': [{'changeset': k, **v} for k, v in sorted(cs_add.items(), key=lambda kv: -kv[1]['created'])[:12]]},
       'deletion_changesets': {'count': len(cs_del), 'buildings_per_changeset_median': float(np.median(list(cs_del.values()))), 'largest': cs_del.most_common(3), 'smallest': min(cs_del.values())},
       'overlap_within_5m': ov, 'other_class_creations': [{k: r[k] for k in ('osm_id', 'created', 'deleted')} for r in rows if r['class'] == 'other'][:10],
       'daily_count_first_last': [days[0], days[-1]]}
(DATA / 'buildings_log.json').write_text(json.dumps(log, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print(json.dumps({k: v for k, v in log.items() if k not in ('creations_on_24_May', 'deletions_from_24_May')}, indent=1)[:4200])
print('creations 24 May:', log['creations_on_24_May']['first'], log['creations_on_24_May']['last']); print('deletions:', log['deletions_from_24_May']['first'], log['deletions_from_24_May']['last'])
