"""#30DayMapChallenge 2026 | Day 25: Is this a map? | The sky above Hargeisa: fetch the star and constellation data. Needs the network.   python -I fetch_sky_data.py

What is asked (every answer is saved as received in its own new directory under downloads/, with request.txt: the URL and the time of the request, and headers.txt):
 1. d3_celestial/   Olaf Frohn's d3-celestial repository (BSD 3-clause licence), pinned to one commit: the stars to magnitude 6 (stars.6.json; XHIP, the extended Hipparcos compilation), the star names (starnames.json), the constellation names and label positions
                    (constellations.json), the constellation lines (constellations.lines.json) and the constellation boundaries of Davenhall and Leggett 1989 (constellations.bounds.json), all at the J2000 epoch, with the licence and the readme that name the sources.
 2. hyg/            the HYG star database v4.1 (astronexus/HYG-Database, CC BY-SA 4.0), pinned to one commit: a second compilation of the same stars, used ONLY to check the first (validate_sky.py), not drawn and not redistributed.
The CDS VizieR service (the primary source of XHIP, Hipparcos and the boundaries) did not answer on 2026-11-18 ("The database is not currently reachable"; both the Strasbourg server and the Harvard mirror), so the compilations on GitHub are used.
The requests carry the generic User-Agent personal-map-script/1.0 and nothing else about the sender. No login is used. A directory that already holds its file is not fetched again.
"""
import time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DL = ROOT / 'downloads'
UA = {'User-Agent': 'personal-map-script/1.0'}
D3, HYG = '7e720a3de062059d4c5400a379146a601d9010e0', 'c7f7f883fe678cc7680169a50ccd7dcc49b060ce'          # commits of ofrohn/d3-celestial (2022-07-05) and astronexus/HYG-Database (2025-02-14)
FILES = [('d3_celestial', f'https://raw.githubusercontent.com/ofrohn/d3-celestial/{D3}/data/stars.6.json', 'stars.6.json'), ('d3_celestial_names', f'https://raw.githubusercontent.com/ofrohn/d3-celestial/{D3}/data/starnames.json', 'starnames.json'),
         ('d3_celestial_constellations', f'https://raw.githubusercontent.com/ofrohn/d3-celestial/{D3}/data/constellations.json', 'constellations.json'), ('d3_celestial_lines', f'https://raw.githubusercontent.com/ofrohn/d3-celestial/{D3}/data/constellations.lines.json', 'constellations.lines.json'),
         ('d3_celestial_bounds', f'https://raw.githubusercontent.com/ofrohn/d3-celestial/{D3}/data/constellations.bounds.json', 'constellations.bounds.json'), ('d3_celestial_licence', f'https://raw.githubusercontent.com/ofrohn/d3-celestial/{D3}/LICENSE', 'LICENSE'),
         ('d3_celestial_readme', f'https://raw.githubusercontent.com/ofrohn/d3-celestial/{D3}/readme.md', 'readme.md'), ('d3_celestial_data_readme', f'https://raw.githubusercontent.com/ofrohn/d3-celestial/{D3}/data/readme.md', 'data_readme.md'),
         ('hyg', f'https://raw.githubusercontent.com/astronexus/HYG-Database/{HYG}/hyg/CURRENT/hygdata_v41.csv', 'hygdata_v41.csv'), ('hyg_licence', f'https://raw.githubusercontent.com/astronexus/HYG-Database/{HYG}/LICENSE', 'LICENSE'),
         ('hyg_readme', f'https://raw.githubusercontent.com/astronexus/HYG-Database/{HYG}/README.md', 'README.md')]


def get(url, tries=4, timeout=170):
    wait = 5
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return r.read(), dict(r.headers)
        except Exception as e:
            code = getattr(e, 'code', None)
            if code is not None and code < 500: raise
            print(f'  retry {k + 1} after {type(e).__name__} {code or ""}; waiting {wait} s'); time.sleep(wait); wait *= 2
    raise SystemExit('could not fetch ' + url)


for name, url, fname in FILES:
    d = DL / name; f = d / fname
    if f.exists(): print('already fetched:', name); continue
    body, headers = get(url); d.mkdir(parents=True, exist_ok=False); f.write_bytes(body)
    (d / 'headers.txt').write_text(''.join(f'{k}: {v}\n' for k, v in headers.items()), encoding='utf-8'); (d / 'request.txt').write_text(url + '\n' + time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()) + '\n', encoding='utf-8')
    print('fetched', name, len(body), 'bytes')
