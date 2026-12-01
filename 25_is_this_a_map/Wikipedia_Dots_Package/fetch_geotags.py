"""#30DayMapChallenge 2026 | Day 25: Is this a map? | A map of dots only: fetch the table of coordinates of the English Wikipedia.   python -I fetch_geotags.py

Wikimedia publishes a database dump of every wiki. The file enwiki-latest-geo_tags.sql.gz is the table `geo_tags` of the English Wikipedia: one row for every coordinate that an article carries
(the {{coord}} template), with the page id, the globe, whether it is the article's primary coordinate, and latitude and longitude. No login. The request carries the generic User-Agent personal-map-script/1.0.
The page that tells what the file is (dump date, status) is fetched too: https://dumps.wikimedia.org/enwiki/ (the directory listing) and the file's own headers.
Writes downloads/enwiki_geo_tags/enwiki-latest-geo_tags.sql.gz, request.txt (url and time), headers.txt, and the directory listing as dumps_index.html.
Resumes nothing: the file is 54 MB and is fetched in one request; an existing file is kept.
"""
import hashlib, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
D = ROOT / 'downloads' / 'enwiki_geo_tags'; D.mkdir(parents=True, exist_ok=True)
URL = 'https://dumps.wikimedia.org/enwiki/latest/enwiki-latest-geo_tags.sql.gz'
UA = {'User-Agent': 'personal-map-script/1.0'}
f = D / 'enwiki-latest-geo_tags.sql.gz'
if not f.exists():
    t = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    with urllib.request.urlopen(urllib.request.Request(URL, headers=UA), timeout=300) as r:
        h = ''.join(f'{k}: {v}\n' for k, v in r.headers.items()); body = r.read()
    f.write_bytes(body); (D / 'headers.txt').write_text(h, encoding='utf-8'); (D / 'request.txt').write_text(URL + '\n' + t + '\n', encoding='utf-8')
    with urllib.request.urlopen(urllib.request.Request('https://dumps.wikimedia.org/enwiki/', headers=UA), timeout=120) as r: (D / 'dumps_index.html').write_bytes(r.read())
b = f.read_bytes(); print(f.name, len(b), 'bytes, SHA-256', hashlib.sha256(b).hexdigest()); print((D / 'headers.txt').read_text(encoding='utf-8'))
