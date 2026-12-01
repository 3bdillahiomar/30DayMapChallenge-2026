"""#30DayMapChallenge 2026 | Day 25: Is this a map? | A map of dots only: ask the English Wikipedia which of the page ids in the frame are articles.   python -I fetch_pages.py

The table geo_tags (fetch_geotags.py) holds coordinates for page ids of every namespace: articles, but also talk pages, user pages and pages that have been deleted since. For every page id that has a primary coordinate on Earth in the frame
(28 to 62 E, 5 S to 24 N: the frame of the Day 19 and Day 20 maps) this script asks the MediaWiki API (https://en.wikipedia.org/w/api.php, action=query, prop=info|coordinates, coprimary=primary, 50 ids a request, no login) for the page's namespace, whether it
still exists, and its current primary coordinate. The answers are kept as they came, one file for each request, so that prepare_dots.py and validate_dots.py can read them. The requests carry the generic User-Agent personal-map-script/1.0 and wait 0.25 s.
Writes downloads/enwiki_pages/b<nnnn>.json, request.txt (the parameters and the time of the first request) and requests.csv (batch, ids, SHA-256 of the answer, time).
Already fetched batches are not fetched again.
"""
import csv, gzip, hashlib, json, re, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DUMP = ROOT / 'downloads' / 'enwiki_geo_tags' / 'enwiki-latest-geo_tags.sql.gz'; OUT = ROOT / 'downloads' / 'enwiki_pages'; OUT.mkdir(parents=True, exist_ok=True)
W, E, S, N = 28.0, 62.0, -5.0, 24.0
PAT = re.compile(r"^\((\d+),(\d+),'([^']*)',(\d),(-?\d+\.\d+|NULL),(-?\d+\.\d+|NULL),")
UA = {'User-Agent': 'personal-map-script/1.0'}
ids = set()
with gzip.open(DUMP, 'rt', encoding='utf-8', errors='replace') as f:
    for line in f:
        m = PAT.match(line)
        if m and m.group(3) == 'earth' and m.group(4) == '1' and m.group(5) != 'NULL' and W <= float(m.group(6)) <= E and S <= float(m.group(5)) <= N: ids.add(int(m.group(2)))
ids = sorted(ids); print(len(ids), 'page ids with a primary coordinate in the frame')
batches = [ids[i:i + 50] for i in range(0, len(ids), 50)]; rows = []; first = True
for k, b in enumerate(batches):
    f = OUT / f'b{k:04d}.json'; q = {'action': 'query', 'format': 'json', 'formatversion': '2', 'pageids': '|'.join(map(str, b)), 'prop': 'info|coordinates', 'coprimary': 'primary', 'colimit': 'max'}
    if f.exists(): body = f.read_bytes(); t = 'kept'
    else:
        t = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()); wait = 4
        for tr in range(6):
            try:
                with urllib.request.urlopen(urllib.request.Request('https://en.wikipedia.org/w/api.php?' + urllib.parse.urlencode(q), headers=UA), timeout=90) as r: body = r.read(); break
            except Exception as e:
                time.sleep(wait); wait *= 2
        else: raise SystemExit(f'batch {k} failed')
        assert 'continue' not in json.loads(body), k
        f.write_bytes(body)
        if first: (OUT / 'request.txt').write_text('https://en.wikipedia.org/w/api.php?' + urllib.parse.urlencode({**q, 'pageids': '<up to 50 ids>'}) + '\n' + t + '\n', encoding='utf-8'); first = False
        time.sleep(0.25)
    rows.append([k, len(b), hashlib.sha256(body).hexdigest(), t])
with open(OUT / 'requests.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['batch', 'ids', 'sha256', 'requested_at_utc']); w.writerows(rows)
print(len(rows), 'batches')
