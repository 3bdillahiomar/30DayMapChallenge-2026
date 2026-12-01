"""Day 15, the film that moves in on the Gulf of Aden: fetch the finer sea-floor grid used for the close-up. Needs the network. Run once:   python -I fetch_etopo.py

ETOPO 2022 (NOAA National Centers for Environmental Information), the 30 arc-second "surface" grid: heights in metres relative to the EGM2008 geoid, about 0.9 km between values here,
one global file of 1.6 GB on NOAA's THREDDS server. Only the box 40.5 to 53.5 E, 6.5 to 17.5 N is asked for, through the server's coverage service (WCS 1.0.0, GetCoverage, GeoTIFF_Float):
the server cuts the box out of its file and returns those values as they are.
Writes downloads/etopo2022/gulf_of_aden_30s/ETOPO_2022_v1_30s_surface_40.5E_53.5E_6.5N_17.5N.tif with request.txt and headers.txt, and refuses to run if that folder already exists.
Nothing personal is sent: the request carries the generic User-Agent personal-map-script/1.0 and no other details.
"""
import hashlib, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEST = ROOT / 'downloads' / 'etopo2022' / 'gulf_of_aden_30s'
NAME = 'ETOPO_2022_v1_30s_surface_40.5E_53.5E_6.5N_17.5N.tif'
URL = ('https://www.ngdc.noaa.gov/thredds/wcs/global/ETOPO2022/30s/30s_surface_elev_netcdf/ETOPO_2022_v1_30s_N90W180_surface.nc'
       '?service=WCS&version=1.0.0&request=GetCoverage&coverage=z&bbox=40.5,6.5,53.5,17.5&format=GeoTIFF_Float')
UA = 'personal-map-script/1.0'
assert not DEST.exists(), f'{DEST} exists already: this script does not overwrite a download'
DEST.mkdir(parents=True)
req = urllib.request.Request(URL, headers={'User-Agent': UA})
with urllib.request.urlopen(req, timeout=300) as r:
    status, headers, body = r.status, dict(r.headers.items()), r.read()
assert status == 200 and body[:2] in (b'MM', b'II'), (status, body[:60])                             # a TIFF starts with MM or II
(DEST / NAME).write_bytes(body)
when = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
(DEST / 'request.txt').write_text(f'GET {URL}\nUser-Agent: {UA}\nfetched: {when}\nbytes: {len(body)}\nsha256: {hashlib.sha256(body).hexdigest()}\n', encoding='utf-8')
(DEST / 'headers.txt').write_text(f'HTTP {status}\n' + ''.join(f'{k}: {v}\n' for k, v in headers.items()), encoding='utf-8')
print(NAME, len(body), 'bytes', hashlib.sha256(body).hexdigest())
