"""Day 18 (NULL), where the sea floor has been measured: fetch three small samples of GEBCO's Type Identifier grid by the server's plain-text route, for validate_measured.py. Needs the network.
Run once, after fetch_tid.py:   python -I fetch_tid_check.py

fetch_tid.py got its box in OPeNDAP's binary form. Three of the samples it fetched with it turned out to be useless for a placement check (two hold one code only). These three were chosen
from the downloaded box because they lie on real edges, where moving the block by one cell would change most of its 121 values: a speckled zone off the Kenyan coast (the "mixed" block),
a coast on the Red Sea shore of Yemen with land in it (the "coast" block), and the edge of a survey track in the Gulf of Aden (the "track" block). Each is asked for as 11 x 11 codes, and the
server returns with them the latitude of every row and the longitude of every column.
Writes downloads/gebco_2026_tid/ascii_check_edges/<name>.txt with request.txt, and refuses to run if that folder already exists.
Nothing personal is sent: the requests carry the generic User-Agent personal-map-script/1.0 and no other details.
"""
import hashlib, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEST = ROOT / 'downloads' / 'gebco_2026_tid' / 'ascii_check_edges'
BASE = 'https://dap.ceda.ac.uk/thredds/dodsC/bodc/gebco/global/gebco_2026/type_identifier_grid/netcdf/gebco_2026_tid.nc'
BLOCKS = {'mixed': (21052, 53094), 'coast': (25278, 53435), 'track': (24825, 53437)}                 # first latitude row (from 90 S) and first longitude column (from 180 W) of each 11 x 11 block
UA = 'personal-map-script/1.0'
assert not DEST.exists(), f'{DEST} exists already: this script does not overwrite a download'
DEST.mkdir(parents=True)
lines = []
for name, (i, j) in BLOCKS.items():
    url = f'{BASE}.ascii?tid%5B{i}:1:{i + 10}%5D%5B{j}:1:{j + 10}%5D'
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=180) as r:
        status, body = r.status, r.read()
    assert status == 200 and body.startswith(b'Dataset {'), (name, status, body[:80])
    (DEST / f'{name}.txt').write_bytes(body)
    lines.append(f'GET {url}\n  -> {name}.txt, {len(body)} bytes, sha256 {hashlib.sha256(body).hexdigest()}\n')
    print(name, len(body), 'bytes', hashlib.sha256(body).hexdigest())
    time.sleep(0.5)
(DEST / 'request.txt').write_text(f"User-Agent: {UA}\nfetched: {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\n" + ''.join(lines), encoding='utf-8')
