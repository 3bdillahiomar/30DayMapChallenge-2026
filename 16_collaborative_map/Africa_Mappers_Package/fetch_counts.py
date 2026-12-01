"""Day 16 (Collaborative map) | Africa's big cities and the people who mapped them: fetch the mapper counts. Needs the network.   python -I fetch_counts.py

Source: the ohsome API (HeiGIT, Heidelberg Institute for Geoinformation Technology), which answers questions about the full history of OpenStreetMap. Free to use, no login. For each city's 40 km box (data/cities.json):
  ever       users/count   mappers (accounts) that edited at least one object tagged building=* or highway=* in the box at any time from 2007-10-08 (start of the data) to 2026-01-01
  yearly     users/count   the same, for each calendar year 2016 to 2025 (ten values): accounts that edited something in that year, not accounts new in that year
  buildings  elements/count  buildings drawn as areas (building=* and type:way) in the box on 2026-01-01, to show how big a place is: it does not tell hand-drawn from imported buildings
Writes, for every city and query, downloads/ohsome/<id>_<city>/<query>.json holding the request, the time of the request, the seconds it took and the whole answer; downloads/ohsome/metadata.json (what
the service says about its data and attribution); a log of the run: downloads/ohsome/fetch_log.json for the first run, and a new fetch_log_<UTC time>.json for any later run that fetched something (a log is never
overwritten; v2 added Hargeisa in a second run). A file that exists is never fetched again, so an interrupted run can be started again. The service is slow for big boxes
(30 to 150 seconds a query is normal; some time out and are retried). The requests carry the generic User-Agent personal-map-script/1.0 and nothing else about the sender.
"""
import json, sys, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'downloads' / 'ohsome'
BASE, UA = 'https://api.ohsome.org/v1', {'User-Agent': 'personal-map-script/1.0'}
QUERIES = {'ever': ('users/count', {'time': '2007-10-08,2026-01-01', 'filter': 'building=* or highway=*'}),
           'yearly': ('users/count', {'time': '2016-01-01/2026-01-01/P1Y', 'filter': 'building=* or highway=*'}),
           'buildings': ('elements/count', {'time': '2026-01-01', 'filter': 'building=* and type:way'})}
TIMEOUT, TRIES, WORKERS = 420, 3, 3
now = lambda: datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
cities = json.loads((ROOT / 'data' / 'cities.json').read_text(encoding='utf-8'))['cities']
OUT.mkdir(parents=True, exist_ok=True)
if not (OUT / 'metadata.json').exists():
    r = urllib.request.urlopen(urllib.request.Request(f'{BASE}/metadata', headers=UA), timeout=60)
    (OUT / 'metadata.json').write_text(json.dumps({'url': f'{BASE}/metadata', 'fetched': now(), 'response': json.loads(r.read().decode())}, indent=1) + '\n', encoding='utf-8')


def task(item):
    c, q = item; path_, params = QUERIES[q]
    f = OUT / f"{c['id']}_{c['city'].replace(' ', '_')}" / f'{q}.json'
    if f.exists():
        return item, 'have', 0
    p = {**params, 'bboxes': ','.join(str(v) for v in c['bbox'])}
    for attempt in range(1, TRIES + 1):
        t = time.time()
        try:
            r = json.loads(urllib.request.urlopen(urllib.request.Request(f'{BASE}/{path_}', data=urllib.parse.urlencode(p).encode(), headers=UA), timeout=TIMEOUT).read().decode())
            assert r.get('result'), 'no result'
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps({'url': f'{BASE}/{path_}', 'params': p, 'fetched': now(), 'seconds': round(time.time() - t, 1), 'response': r}, indent=1) + '\n', encoding='utf-8')
            return item, 'ok', round(time.time() - t)
        except Exception as e:
            err = f'{type(e).__name__}: {str(e)[:80]}'
            print(f"  {c['city']} {q}: attempt {attempt} failed after {time.time() - t:.0f} s ({err})", flush=True)
            time.sleep(30 * attempt)
    return item, 'FAILED', err


items = [(c, q) for c in cities for q in QUERIES]
t0 = time.time(); done = 0; failed = []; fetched = 0
with ThreadPoolExecutor(WORKERS) as ex:
    for (c, q), status, info in ex.map(task, items):
        done += 1
        if status == 'FAILED': failed.append((c['city'], q, info))
        fetched += status != 'have'
        if status != 'have': print(f"[{done}/{len(items)}] {c['city']} {q}: {status} {info}", flush=True)
if fetched:
    logf = OUT / 'fetch_log.json' if not (OUT / 'fetch_log.json').exists() else OUT / f"fetch_log_{now().replace('-', '').replace(':', '')}.json"
    logf.write_text(json.dumps({'finished': now(), 'seconds': round(time.time() - t0), 'queries': fetched, 'queries_in_the_list': len(items), 'failed': failed, 'workers': WORKERS, 'timeout_s': TIMEOUT}, indent=1) + '\n', encoding='utf-8')
    print('log:', logf.name)
else:
    print('nothing to fetch: every answer is already on disk')
print('finished;', len(failed), 'queries failed:', failed, flush=True)
sys.exit(1 if failed else 0)
