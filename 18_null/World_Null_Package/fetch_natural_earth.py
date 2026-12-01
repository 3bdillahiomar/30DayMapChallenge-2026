"""#30DayMapChallenge 2026 | Day 18: NULL | The sea floor nobody has measured (world version): fetch Natural Earth's ocean, land and marine polygons. Needs the network (7 MB).   python -I fetch_natural_earth.py

Natural Earth 1:10m physical layers from naciscdn.org (public domain), each saved as received in its own new directory under downloads/natural_earth/ with request.txt (URL and time) and headers.txt:
  ocean/   ne_10m_ocean.zip: the world ocean with its marginal seas as one polygon layer (the Caspian Sea is not in it); used to tell the sea from lakes, basins below sea level and the ice-covered land of Antarctica, which GEBCO also gives a code
  land/    ne_10m_land.zip: land, used only to check GEBCO's land code
  marine/  ne_10m_geography_marine_polys.zip: named seas and oceans, used for the shares of the oceans and for the sea names
The requests carry the generic User-Agent personal-map-script/1.0. A directory that already holds its file is not fetched again.
"""
import time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DL = ROOT / 'downloads' / 'natural_earth'
UA = {'User-Agent': 'personal-map-script/1.0'}
for name, fname in (('ocean', 'ne_10m_ocean.zip'), ('land', 'ne_10m_land.zip'), ('marine', 'ne_10m_geography_marine_polys.zip')):
    d = DL / name; f = d / fname
    if f.exists(): print('already fetched:', name); continue
    url = f'https://naciscdn.org/naturalearth/10m/physical/{fname}'
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r: body, hdr = r.read(), dict(r.headers)
    d.mkdir(parents=True, exist_ok=False); f.write_bytes(body); (d / 'headers.txt').write_text(''.join(f'{k}: {v}\n' for k, v in hdr.items()), encoding='utf-8'); (d / 'request.txt').write_text(url + '\n' + time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()) + '\n', encoding='utf-8')
    print('fetched', name, len(body), 'bytes')
