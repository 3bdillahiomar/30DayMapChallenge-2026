"""Day 18 (NULL) | Where the sea floor has been measured: fetch a piece of GEBCO's Type Identifier grid. Needs the network. Run once:   python -I fetch_tid.py

Source: the GEBCO_2026 Type Identifier (TID) Grid, the companion of the GEBCO_2026 world sea-floor grid (GEBCO Bathymetric Compilation Group 2026). For every cell of 15 arc-seconds
(about 460 m) it says what kind of source the depth in the GEBCO grid comes from: a ship's echo-sounder, a chart, an interpolation, an estimate from satellite gravity, and so on.
The file (3.7 GB, dated 2026-04-22) is held for GEBCO at the British Oceanographic Data Centre and served by CEDA; its OPeNDAP service returns any box of it with the latitudes and
longitudes of the rows and columns, so nothing has to be placed by hand. Asked for: rows 20280 to 25799 and columns 52080 to 58079, which is 37 to 62 E, 5.5 S to 17.5 N.
Writes, each in a new folder under downloads/gebco_2026_tid/ with request.txt and headers.txt:
  box/gebco_2026_tid_37E_62E_5.5S_17.5N.dods    the box, in OPeNDAP's binary form (5520 x 6000 one-byte codes, then the latitudes and longitudes)
  das/gebco_2026_tid.das                         the file's own description, which holds the list of codes and the licence
  ascii_check/<name>.txt                         three blocks of 11 x 11 codes as plain text, for validate_measured.py
Refuses to run if downloads/gebco_2026_tid/ already exists. Nothing personal is sent: the requests carry the generic User-Agent personal-map-script/1.0 and no other details.
"""
import hashlib, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEST = ROOT / 'downloads' / 'gebco_2026_tid'
BASE = 'https://dap.ceda.ac.uk/thredds/dodsC/bodc/gebco/global/gebco_2026/type_identifier_grid/netcdf/gebco_2026_tid.nc'
I0, I1, J0, J1 = 20280, 25799, 52080, 58079                                                         # latitude rows counted from 90 S, longitude columns counted from 180 W, both ends included
BLOCKS = {'off_berbera': (24187, 53995), 'open_ocean': (22795, 56395), 'west_gulf_of_aden': (24475, 53635)}   # first row and first column of each 11 x 11 block
UA = 'personal-map-script/1.0'
assert not DEST.exists(), f'{DEST} exists already: this script does not overwrite a download'


def get(url, folder, name, start):
    folder.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=600) as r:
        status, headers, body = r.status, dict(r.headers.items()), r.read()
    assert status == 200 and body.startswith(start), (name, status, body[:200])
    (folder / name).write_bytes(body)
    when = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    with open(folder / 'request.txt', 'a', encoding='utf-8') as fh:
        fh.write(f'GET {url}\nUser-Agent: {UA}\nfetched: {when}\n  -> {name}, {len(body)} bytes, sha256 {hashlib.sha256(body).hexdigest()}\n')
    with open(folder / 'headers.txt', 'a', encoding='utf-8') as fh:
        fh.write(f'{name}: HTTP {status}\n' + ''.join(f'  {k}: {v}\n' for k, v in headers.items()))
    print(f'{folder.name}/{name}: {len(body)} bytes, sha256 {hashlib.sha256(body).hexdigest()}', flush=True)


get(f'{BASE}.das', DEST / 'das', 'gebco_2026_tid.das', b'Attributes {')
for name, (i, j) in BLOCKS.items():
    get(f'{BASE}.ascii?tid%5B{i}:1:{i + 10}%5D%5B{j}:1:{j + 10}%5D', DEST / 'ascii_check', f'{name}.txt', b'Dataset {')
    time.sleep(0.5)
get(f'{BASE}.dods?tid%5B{I0}:1:{I1}%5D%5B{J0}:1:{J1}%5D', DEST / 'box', 'gebco_2026_tid_37E_62E_5.5S_17.5N.dods', b'Dataset {')
