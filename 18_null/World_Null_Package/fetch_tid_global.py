"""#30DayMapChallenge 2026 | Day 18: NULL | The sea floor nobody has measured (world version): fetch GEBCO_2026's whole Type Identifier (TID) grid. Needs the network (3.7 GB).   python -I fetch_tid_global.py

What is asked (every answer is saved as received in its own new directory under downloads/, with request.txt: the URL and the time of the request, and headers.txt):
 1. downloads/gebco_2026_tid/gebco_2026_tid.nc     the whole grid as one classic netCDF file (86,400 x 43,200 cells of 15 arc seconds, one signed byte each), from CEDA's THREDDS file server (it answers HTTP range requests), fetched in 64 MB pieces over 8 connections
                                                   and written in place; an unfinished download is resumed from downloads/gebco_2026_tid/pieces_done.txt. The file's size must equal the server's Content-Length.
 2. downloads/gebco_2026_tid_das/gebco_2026_tid.das   the file's own attribute list from the OPeNDAP service (the list of codes and the licence text), as received.
The requests carry the generic User-Agent personal-map-script/1.0 and nothing else about the sender. No login is used.
"""
import os, threading, time, urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parent
DL = ROOT / 'downloads'
UA = {'User-Agent': 'personal-map-script/1.0'}
URL = 'https://dap.ceda.ac.uk/thredds/fileServer/bodc/gebco/global/gebco_2026/type_identifier_grid/netcdf/gebco_2026_tid.nc'
DAS = 'https://dap.ceda.ac.uk/thredds/dodsC/bodc/gebco/global/gebco_2026/type_identifier_grid/netcdf/gebco_2026_tid.nc.das'
PIECE, WORKERS = 64 * 1024 * 1024, 8


def req(url, headers=None, method='GET', timeout=120):
    h = dict(UA); h.update(headers or {})
    return urllib.request.urlopen(urllib.request.Request(url, headers=h, method=method), timeout=timeout)


def stamp(): return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


d = DL / 'gebco_2026_tid_das'
if not (d / 'gebco_2026_tid.das').exists():
    with req(DAS) as r: body, hdr = r.read(), dict(r.headers)
    d.mkdir(parents=True, exist_ok=False); (d / 'gebco_2026_tid.das').write_bytes(body); (d / 'headers.txt').write_text(''.join(f'{k}: {v}\n' for k, v in hdr.items()), encoding='utf-8'); (d / 'request.txt').write_text(DAS + '\n' + stamp() + '\n', encoding='utf-8'); print('fetched the .das', len(body), 'bytes')
d = DL / 'gebco_2026_tid'; d.mkdir(parents=True, exist_ok=True); f = d / 'gebco_2026_tid.nc'; done_f = d / 'pieces_done.txt'
with req(URL, method='HEAD') as r: head = dict(r.headers); size = int(r.headers['Content-Length'])
if not (d / 'request.txt').exists(): (d / 'headers.txt').write_text(''.join(f'{k}: {v}\n' for k, v in head.items()), encoding='utf-8'); (d / 'request.txt').write_text(URL + '\n' + stamp() + '\n', encoding='utf-8')
n_pieces = (size + PIECE - 1) // PIECE; done = set(int(x) for x in done_f.read_text().split()) if done_f.exists() else set()
if not f.exists() or f.stat().st_size != size:
    with open(f, 'wb') as fh: fh.truncate(size)
    done = set()
lock = threading.Lock(); t0 = time.time()
fd = os.open(f, os.O_WRONLY)
def get_piece(k):
    a, b = k * PIECE, min(size, (k + 1) * PIECE) - 1; wait = 5
    for attempt in range(6):
        try:
            with req(URL, {'Range': f'bytes={a}-{b}'}, timeout=180) as r:
                data = r.read()
            assert len(data) == b - a + 1, (k, len(data), b - a + 1)
            os.pwrite(fd, data, a)
            with lock:
                done.add(k); done_f.write_text(' '.join(str(x) for x in sorted(done)) + '\n')
                if len(done) % 5 == 0 or len(done) == n_pieces: print(f'{len(done)}/{n_pieces} pieces, {len(done) * PIECE / 1e9:.2f} GB, {time.time() - t0:.0f} s', flush=True)
            return
        except Exception as e:
            print(f'  piece {k} retry {attempt + 1} after {type(e).__name__}; waiting {wait} s', flush=True); time.sleep(wait); wait *= 2
    raise SystemExit(f'could not fetch piece {k}')
todo = [k for k in range(n_pieces) if k not in done]
print(f'{len(todo)} of {n_pieces} pieces to fetch', flush=True)
with ThreadPoolExecutor(max_workers=WORKERS) as ex: list(ex.map(get_piece, todo))
os.close(fd)
assert f.stat().st_size == size and len(done) == n_pieces, (f.stat().st_size, size, len(done))
print('complete:', f, size, 'bytes in', round(time.time() - t0), 's')
