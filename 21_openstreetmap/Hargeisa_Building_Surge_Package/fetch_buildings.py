"""Day 21 (OpenStreetMap), second map | What happened to Hargeisa's buildings in OpenStreetMap in May and June 2026: fetch every contribution to a building in the box. Needs the network.   python -I fetch_buildings.py

Source: the ohsome API (HeiGIT, Heidelberg Institute for Geoinformation Technology), https://api.ohsome.org/v1/contributions/centroid (open, no login; data until 2026-07-27). A "contribution" is one new version
of one OpenStreetMap object (a creation, a change of geometry or tags, or a deletion). For every way tagged building=* in the box 43.95 to 44.17 E, 9.45 to 9.66 N, from 2007-10-08 to 2026-07-27 09:00 UTC (the end of the service's data):
  the OSM id, the version, the time, the changeset number (the numbered batch of edits that holds the contribution), whether it is a creation or a deletion, and the centroid (a deletion has no position).
No editor's name is asked for or kept.
The history is fetched in windows of time. A window is asked for with `contributions/count` first and, if it holds more than 25,000 contributions, split in two by time (the same rule, recursively), so that one answer is
never very large; the count is asked again after the download and must equal the number of rows. All windows together must hold as many contributions as one count of the whole period (checked in prepare_data.py).
Writes downloads/ohsome/contrib_<from>_<to>.json (the answer as received) with contrib_<from>_<to>.request.json (the request, the time of the request, the seconds it took, and the counts), and fetch_log.json.
A window that has been fetched is never fetched again. Requests carry the generic User-Agent personal-map-script/1.0 and nothing else about the sender.
"""
import json, sys, time, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OH = ROOT / 'downloads' / 'ohsome'; OH.mkdir(parents=True, exist_ok=True)
UA = {'User-Agent': 'personal-map-script/1.0'}
BBOX, FILTER, LIMIT = '43.95,9.45,44.17,9.66', 'building=* and type:way', 25000
T0, T1 = '2007-10-08T00:00:00Z', '2026-07-27T09:00:00Z'                  # the start of the history, and the end of the service's data (2026-07-27 09:00 UTC)
now = lambda: datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
iso = lambda s: datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
fmt = lambda d: d.strftime('%Y-%m-%dT%H:%M:%SZ')


def post(path, tries=4, timeout=600, **p):
    data = urllib.parse.urlencode({'bboxes': BBOX, 'filter': FILTER, **p}).encode()
    for k in range(1, tries + 1):
        t = time.time()
        try:
            txt = urllib.request.urlopen(urllib.request.Request('https://api.ohsome.org/v1/' + path, data=data, headers=UA), timeout=timeout).read().decode('utf-8')
            return txt, round(time.time() - t, 1)
        except Exception as e:
            print(f'  attempt {k} failed ({type(e).__name__}: {str(e)[:70]})', flush=True); time.sleep(15 * k)
    sys.exit('STOP: ohsome did not answer')


def n_of(a, b):
    return int(json.loads(post('contributions/count', time=f'{a},{b}')[0])['result'][0]['value'])


def windows():
    base = [(T0, '2019-01-01T00:00:00Z')] + [(f'{y}-01-01T00:00:00Z', f'{y + 1}-01-01T00:00:00Z') for y in range(2019, 2026)] + [('2026-01-01T00:00:00Z', '2026-05-24T00:00:00Z'), ('2026-05-24T00:00:00Z', '2026-05-25T00:00:00Z'),
            ('2026-05-25T00:00:00Z', '2026-06-09T00:00:00Z'), ('2026-06-09T00:00:00Z', '2026-06-11T00:00:00Z'), ('2026-06-11T00:00:00Z', T1)]
    out = []
    def split(a, b):
        n = n_of(a, b)
        if n <= LIMIT: out.append((a, b, n)); return
        mid = fmt(iso(a) + (iso(b) - iso(a)) / 2).replace('.000000', ''); mid = mid[:19] + 'Z'
        split(a, mid); split(mid, b)
    for a, b in base: split(a, b)
    return out


log = {'bbox': BBOX, 'filter': FILTER, 'limit_per_window': LIMIT, 'windows': [], 'requests_this_run': 0}
t0 = time.time()
for a, b, n in windows():
    stem = f"contrib_{a.replace('-', '').replace(':', '')}_{b.replace('-', '').replace(':', '')}"; f, fq = OH / f'{stem}.json', OH / f'{stem}.request.json'
    if f.exists() and fq.exists():
        log['windows'].append(json.loads(fq.read_text(encoding='utf-8'))['window']); continue
    txt, sec = post('contributions/centroid', time=f'{a},{b}', properties='metadata'); rows = len(json.loads(txt)['features']); after = n_of(a, b)
    assert rows == n == after, (a, b, n, rows, after)
    f.write_text(txt, encoding='utf-8')
    w = {'from': a, 'to': b, 'contributions': rows, 'count_before': n, 'count_after': after}
    fq.write_text(json.dumps({'url': 'https://api.ohsome.org/v1/contributions/centroid', 'params': {'bboxes': BBOX, 'filter': FILTER, 'time': f'{a},{b}', 'properties': 'metadata'}, 'fetched': now(), 'seconds': sec, 'bytes': len(txt.encode('utf-8')), 'window': w}, indent=1) + '\n', encoding='utf-8')
    log['windows'].append(w); log['requests_this_run'] += 3; print(f"{a[:19]} to {b[:19]}: {rows:,} contributions, {sec} s", flush=True); time.sleep(1)
total = n_of(T0, T1); log['count_of_the_whole_period'] = total; log['sum_of_windows'] = sum(w['contributions'] for w in log['windows']); log['seconds_this_run'] = round(time.time() - t0); log['finished'] = now()
assert total == log['sum_of_windows'], (total, log['sum_of_windows'])
meta = json.loads(urllib.request.urlopen(urllib.request.Request('https://api.ohsome.org/v1/metadata', headers=UA), timeout=60).read().decode('utf-8')); log['service_data_until'] = meta['extractRegion']['temporalExtent']['toTimestamp']; log['service_version'] = meta.get('apiVersion')
(OH / 'fetch_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps({k: v for k, v in log.items() if k != 'windows'}, indent=1))
