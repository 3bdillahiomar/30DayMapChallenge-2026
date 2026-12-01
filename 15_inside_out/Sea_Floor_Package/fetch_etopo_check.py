"""Day 15, the close-up of the Gulf of Aden: fetch three small samples of ETOPO 2022 by another route, for validate_zoom.py. Needs the network. Run once:   python -I fetch_etopo_check.py

fetch_etopo.py got its piece through the server's coverage service, which writes its own GeoTIFF. To make sure that file puts every value in the right place, three blocks of 11 x 11 values
are asked for here through the server's OPeNDAP service as plain text, which returns each value together with the file's own latitude and longitude:
  berbera    around 45.0 E, 10.8 N        deep_east    around 51.6 E, 13.76 N        red_sea    around 42.0 E, 16.5 N
Writes downloads/etopo2022/opendap_check/<name>.txt with request.txt, and refuses to run if that folder already exists.
Nothing personal is sent: the requests carry the generic User-Agent personal-map-script/1.0 and no other details.
"""
import hashlib, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEST = ROOT / 'downloads' / 'etopo2022' / 'opendap_check'
BASE = 'https://www.ngdc.noaa.gov/thredds/dodsC/global/ETOPO2022/30s/30s_surface_elev_netcdf/ETOPO_2022_v1_30s_N90W180_surface.nc.ascii'
BLOCKS = {'berbera': (12090, 26995), 'deep_east': (12446, 27787), 'red_sea': (12775, 26635)}        # first latitude index (counted from the south) and first longitude index of each block
UA = 'personal-map-script/1.0'
assert not DEST.exists(), f'{DEST} exists already: this script does not overwrite a download'
DEST.mkdir(parents=True)
lines = []
for name, (i, j) in BLOCKS.items():
    q = f'z%5B{i}:1:{i + 10}%5D%5B{j}:1:{j + 10}%5D,lat%5B{i}:1:{i + 10}%5D,lon%5B{j}:1:{j + 10}%5D'
    with urllib.request.urlopen(urllib.request.Request(f'{BASE}?{q}', headers={'User-Agent': UA}), timeout=180) as r:
        status, body = r.status, r.read()
    assert status == 200 and body.startswith(b'Dataset {'), (name, status, body[:80])
    (DEST / f'{name}.txt').write_bytes(body)
    lines.append(f'GET {BASE}?{q}\n  -> {name}.txt, {len(body)} bytes, sha256 {hashlib.sha256(body).hexdigest()}\n')
    print(name, len(body), 'bytes', hashlib.sha256(body).hexdigest())
(DEST / 'request.txt').write_text(f"User-Agent: {UA}\nfetched: {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\n" + ''.join(lines), encoding='utf-8')
