"""Day 19 (Smell) | Where frankincense and myrrh trees have been recorded: fetch the records. Needs the network.   python -I fetch_gbif.py

Source: GBIF, the Global Biodiversity Information Facility, https://api.gbif.org/v1/ (open, no login). GBIF pools plant records from herbaria, surveys and observers (iNaturalist and others).
Records asked for (occurrence search):
  taxon       genus Boswellia (GBIF key 3190439; the frankincense trees) and genus Commiphora (key 2972896; the genus that includes the myrrh trees; most of its species are not myrrh)
  filters     hasCoordinate=true, hasGeospatialIssue=false (GBIF's own coordinate checks), occurrenceStatus=PRESENT, inside the box 28 to 62 E, 5 S to 24 N (the Horn of Africa and southern Arabia)
Writes, in downloads/gbif/:
  <Genus>/page_<offset>.json   every page of 300 records with the request, the time of the request and GBIF's whole answer (collector and identifier names are in these raw files and are not used later)
  datasets/<key>.json          the title, licence and DOI of every dataset that contributed a record (for the credits)
  fetch_log.json               what was fetched, when, how long it took, and GBIF's record counts for the same question before and after the paging
A file that exists is never fetched again. Requests carry the generic User-Agent personal-map-script/1.0 and nothing else about the sender.
GBIF gains records all the time: a later run can give more. The fetch time and the counts are stored so that the picture can be tied to the data it used.
"""
import json, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'downloads' / 'gbif'
API, UA = 'https://api.gbif.org/v1', {'User-Agent': 'personal-map-script/1.0'}
GENERA = {'Boswellia': 3190439, 'Commiphora': 2972896}
FILTERS = {'hasCoordinate': 'true', 'hasGeospatialIssue': 'false', 'occurrenceStatus': 'PRESENT', 'decimalLatitude': '-5,24', 'decimalLongitude': '28,62'}
PAGE = 300
now = lambda: datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def get(path, params, tries=3, timeout=120):
    url = f'{API}/{path}?{urllib.parse.urlencode(params)}'
    for k in range(1, tries + 1):
        t = time.time()
        try:
            r = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read().decode())
            return url, r, round(time.time() - t, 1)
        except Exception as e:
            print(f'  attempt {k} failed ({type(e).__name__}: {str(e)[:80]})', flush=True); time.sleep(10 * k)
    sys.exit(f'STOP: {url} failed {tries} times')


def count(key):
    return get('occurrence/search', {'genusKey': key, **FILTERS, 'limit': 0})[1]['count']


t0 = time.time(); log = {'started': now(), 'filters': FILTERS, 'genera': GENERA, 'page_size': PAGE, 'api_note': 'https://api.gbif.org/v1/occurrence/search', 'requests': 0, 'files_written': 0}
log['count_before'] = {g: count(k) for g, k in GENERA.items()}; print('GBIF count before:', log['count_before'], flush=True)
datasets = set()
for g, key in GENERA.items():
    d = OUT / g; d.mkdir(parents=True, exist_ok=True); off = 0; n = 0
    while True:
        f = d / f'page_{off:05d}.json'
        if f.exists():
            page = json.loads(f.read_text(encoding='utf-8'))['response']
        else:
            url, page, sec = get('occurrence/search', {'genusKey': key, **FILTERS, 'limit': PAGE, 'offset': off})
            f.write_text(json.dumps({'url': url, 'fetched': now(), 'seconds': sec, 'response': page}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8'); log['requests'] += 1; log['files_written'] += 1; time.sleep(0.3)
        n += len(page['results']); datasets |= {r['datasetKey'] for r in page['results']}
        if page['endOfRecords'] or not page['results']: break
        off += PAGE
    log.setdefault('records_fetched', {})[g] = n; print(g, n, 'records', flush=True)
(OUT / 'datasets').mkdir(exist_ok=True)
for k in sorted(datasets):
    f = OUT / 'datasets' / f'{k}.json'
    if not f.exists():
        url, r, sec = get(f'dataset/{k}', {}); f.write_text(json.dumps({'url': url, 'fetched': now(), 'response': r}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8'); log['requests'] += 1; log['files_written'] += 1; time.sleep(0.2)
log['datasets'] = len(datasets)
log['count_after'] = {g: count(k) for g, k in GENERA.items()}; log['finished'] = now(); log['seconds'] = round(time.time() - t0)
assert log['records_fetched'] == log['count_after'] == log['count_before'], ('the counts moved while fetching or do not match the records:', log['count_before'], log['records_fetched'], log['count_after'])
(OUT / 'fetch_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps(log, indent=1))
