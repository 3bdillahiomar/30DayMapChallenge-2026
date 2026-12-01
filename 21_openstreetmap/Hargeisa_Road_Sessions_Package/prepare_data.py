"""Day 21 (OpenStreetMap), third map | When Hargeisa's roads were added to OpenStreetMap: join each road that exists today to the edit that created it. No network.   python -I prepare_data.py

Reads
  ../Hargeisa_Street_Names_Package/data/ways.csv and ways.npz   the 10,342 ways tagged highway in the box 43.95 to 44.17 E, 9.45 to 9.66 N on 18 November 2026 (first map of the day; their SHA-256 are asserted against
                                                                that package's SOURCE_METADATA.json) and are copied to data/street_ways.csv and street_ways.npz
  downloads/ohsome/contrib_*.json and fetch_log.json             every contribution (new version) to a road in the box, 2007-10-08 to 2026-07-27 09:00 UTC (made by fetch_roads.py)
For each road that exists today: the time and changeset of its creation (the first creation contribution of its id). A changeset is the numbered batch of edits that holds a contribution; no editor name is used.
The creation of a way is not always the drawing of it: splitting a road makes new ways (new ids) at the time of the split, so a road can carry the date of a later edit that split an older one.
A road with no contribution at all in the history is one that is newer than the history: its id is larger than every id the history holds, so it was created after 2026-07-27 09:00 UTC (checked).
Bursts (a plain rule, stated on the map): a day is "busy" if at least 100 of today's roads were created on it; busy days that lie 8 days or less apart form one burst; a road belongs to a burst if its creation day lies
from the burst's first busy day to its last. Every other road created before the end of the history belongs to "other days".
Replay: the roads present in the box at the dates of the ohsome history (1 January 2012 to 2026 and 2026-07-27) are counted from the contributions, to be compared (validate_roads.py) with ohsome's own counts.
Writes data/roads.csv (one row a road), data/bursts.csv, data/monthly.csv, data/roads_log.json.
"""
import collections, csv, hashlib, json, shutil
from datetime import date
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
OH, DATA = ROOT / 'downloads' / 'ohsome', ROOT / 'data'
SP = ROOT.parent / 'Hargeisa_Street_Names_Package'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
meta = json.loads((SP / 'SOURCE_METADATA.json').read_text(encoding='utf-8'))['data_files']
for n in ('ways.csv', 'ways.npz'):
    assert sha(SP / 'data' / n) == meta[n]['sha256'], f'{n} is not the file the first map was built from'
    shutil.copyfile(SP / 'data' / n, DATA / f'street_{n}')
rows = list(csv.DictReader(open(DATA / 'street_ways.csv', newline='', encoding='utf-8'))); info = {int(r['id']): r for r in rows}
fl = json.loads((OH / 'fetch_log.json').read_text(encoding='utf-8')); ev = collections.defaultdict(list)
for w in fl['windows']:
    stem = f"contrib_{w['from'].replace('-', '').replace(':', '')}_{w['to'].replace('-', '').replace(':', '')}"
    got = json.loads((OH / f'{stem}.json').read_text(encoding='utf-8'))['features']; assert len(got) == w['contributions'] == w['count_before'] == w['count_after']
    for f in got:
        p = f['properties']; ev[int(p['@osmId'].split('/')[1])].append((p['@timestamp'], p['@version'], 'creation' if p.get('@creation') else 'deletion' if p.get('@deletion') else 'change', p['@changesetId']))
assert sum(len(v) for v in ev.values()) == fl['count_of_the_whole_period'] == fl['sum_of_windows']
max_id = max(ev)
first, new = {}, []
for i in info:
    L = sorted(ev.get(i, [])); c = [e for e in L if e[2] == 'creation']
    if c: first[i] = c[0]
    else:
        assert not L, i; new.append(i)                                                                   # no contribution at all
assert all(i > max_id for i in new), 'a road without a history is older than the newest road in the history'
# bursts
day = collections.Counter(first[i][0][:10] for i in first); busy = sorted(d for d, n in day.items() if n >= 100); D = date.fromisoformat
bursts = []; cur = [busy[0]]
for d in busy[1:]:
    if (D(d) - D(cur[-1])).days <= 8: cur.append(d)
    else: bursts.append(cur); cur = [d]
bursts.append(cur)
def burst_of(d):
    for k, b in enumerate(bursts, 1):
        if b[0] <= d <= b[-1]: return k
    return 0
out = []
for r in rows:
    i = int(r['id'])
    if i in first: ts, v, kind, cs = first[i]; b = burst_of(ts[:10]); cls = f'burst_{b}' if b else 'other_days'
    else: ts, cs, cls = '', '', 'after_the_history'
    out.append({'osm_id': i, 'highway': r['highway'], 'group': r['group'], 'length_in_box_m': r['length_in_box_m'], 'class': cls, 'created': ts, 'creation_changeset': cs, 'named': r['name'] != ''})
with open(DATA / 'roads.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, list(out[0])); w.writeheader(); w.writerows(out)
km = lambda sel: round(sum(float(o['length_in_box_m']) for o in sel) / 1000, 1)
bl = []
for k, b in enumerate(bursts, 1):
    sel = [o for o in out if o['class'] == f'burst_{k}']
    bl.append({'burst': k, 'first_day': b[0], 'last_day': b[-1], 'busy_days': len(b), 'roads': len(sel), 'km': km(sel), 'main_roads': sum(o['group'] == 'main road' for o in sel), 'changesets': len({o['creation_changeset'] for o in sel}),
               'largest_changeset': collections.Counter(o['creation_changeset'] for o in sel).most_common(1)[0]})
other = [o for o in out if o['class'] == 'other_days']; after = [o for o in out if o['class'] == 'after_the_history']
with open(DATA / 'bursts.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['burst', 'first_busy_day', 'last_busy_day', 'busy_days', 'roads_today', 'km_in_box', 'main_roads', 'changesets', 'largest_changeset', 'roads_in_the_largest_changeset'])
    for b in bl: w.writerow([b['burst'], b['first_day'], b['last_day'], b['busy_days'], b['roads'], b['km'], b['main_roads'], b['changesets'], b['largest_changeset'][0], b['largest_changeset'][1]])
mon = collections.defaultdict(collections.Counter)
for o in out:
    if o['created']: mon[o['created'][:7]][o['class']] += 1
with open(DATA / 'monthly.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['month', 'burst_class', 'roads']); [w.writerow([m, c, n]) for m in sorted(mon) for c, n in sorted(mon[m].items())]
# the replay: roads present at the dates of the ohsome history
dates = [f'{y}-01-01T00:00:00' for y in range(2012, 2027)] + ['2026-07-27T00:00:00', '2026-07-27T09:00:00']
allev = sorted(((ts[:19], i, k) for i, L in ev.items() for ts, v, k, cs in L), key=lambda e: (e[0], e[1])); state = {}; cnt = 0; k = 0; at = {}
for ts, i, kind in allev:
    while k < len(dates) and dates[k] < ts: at[dates[k]] = cnt; k += 1
    pres = kind != 'deletion'
    if pres != state.get(i, False): cnt += 1 if pres else -1; state[i] = pres
while k < len(dates): at[dates[k]] = cnt; k += 1
dated = [o for o in out if o['created']]; cs_all = collections.Counter(o['creation_changeset'] for o in dated)
in_burst = sum(1 for o in out if o['class'].startswith('burst_'))
log = {'roads_today': len(out), 'with_a_creation_record': len(dated), 'created_after_the_history': {'roads': len(after), 'km': km(after), 'smallest_id': min(new), 'largest_id_in_the_history': max_id},
       'bursts': bl, 'rule': {'busy_day_at_least_roads': 100, 'merge_busy_days_within_days': 8}, 'created_in_a_burst': {'roads': in_burst, 'share_of_dated_pct': round(100 * in_burst / len(dated), 1), 'share_of_all_today_pct': round(100 * in_burst / len(out), 1), 'km': km([o for o in out if o['class'].startswith('burst_')])},
       'other_days': {'roads': len(other), 'km': km(other)}, 'changesets_that_created_todays_roads': len(cs_all), 'largest_changesets': cs_all.most_common(5), 'busy_days': busy,
       'by_year_of_creation': dict(sorted(collections.Counter(o['created'][:4] for o in dated).items())), 'replay_roads_present_at': {d[:19]: at[d] for d in dates}, 'contributions': len(allev), 'ids_in_the_history': len(ev),
       'main_roads_by_class': {c: {'roads': sum(1 for o in out if o['class'] == c and o['group'] == 'main road'), 'of': sum(1 for o in out if o['class'] == c)} for c in sorted({o['class'] for o in out})}}
(DATA / 'roads_log.json').write_text(json.dumps(log, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print(json.dumps({k_: v for k_, v in log.items() if k_ not in ('busy_days', 'by_year_of_creation')}, indent=1, default=str)[:3600])
