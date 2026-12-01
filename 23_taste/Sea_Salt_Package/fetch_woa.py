"""#30DayMapChallenge 2026 | Day 23: Taste | How salty the sea is around the Horn of Africa: fetch the surface salinity of NOAA's World Ocean Atlas 2023. Needs the network.   python -I fetch_woa.py

Source: NOAA National Centers for Environmental Information (NCEI) THREDDS data server, https://www.ncei.noaa.gov/thredds-ocean/ (open, no login), World Ocean Atlas 2023, salinity, annual climatology 1991 to 2020 ("decav91C0"):
  woa23_decav91C0_s00_04.nc   0.25 degree grid (the file is 950 MB; only a box is asked for, through the server's WCS service, as a GeoTIFF of floats at the surface level, vertical=0)
  woa23_decav91C0_s00_01.nc   1 degree grid (the whole globe, for the world average)
Variables: s_an (objectively analysed mean), s_mn (statistical mean of the measurements in the grid square), s_dd (number of observations in the grid square). Practical salinity (a unitless number, close to grams of salt per kilogram of water).
Every file is saved in its own new directory under downloads/woa23/ with request.txt (the URL and the time of the request) and headers.txt. A file that is already there is not fetched again.
The request carries the generic User-Agent personal-map-script/1.0 and nothing else about the sender.
"""
import time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = 'https://www.ncei.noaa.gov/thredds-ocean/wcs/woa23/DATA/salinity/netcdf/decav91C0/'
BOX = (26.0, -20.0, 80.0, 34.0)                                            # west, south, east, north (degrees): the Horn of Africa, the Red Sea, the Gulf of Aden, the Arabian Sea, the Persian Gulf, the western Indian Ocean
JOBS = [('regional_0.25_s_an', '0.25/woa23_decav91C0_s00_04.nc', 's_an', BOX), ('regional_0.25_s_mn', '0.25/woa23_decav91C0_s00_04.nc', 's_mn', BOX), ('regional_0.25_s_dd', '0.25/woa23_decav91C0_s00_04.nc', 's_dd', BOX),
        ('global_1.00_s_an', '1.00/woa23_decav91C0_s00_01.nc', 's_an', (-180.0, -90.0, 180.0, 90.0))]


def get(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'personal-map-script/1.0'}), timeout=240) as r:
                return r.read(), dict(r.headers)
        except Exception as e:
            print('  retry', k + 1, type(e).__name__, str(e)[:80]); time.sleep(5 * (k + 1))
    raise SystemExit('could not fetch ' + url)


for name, path, var, (w, s, e, n) in JOBS:
    d = ROOT / 'downloads' / 'woa23' / name; tif = d / f'{name}.tif'
    if tif.exists(): print('already fetched:', name); continue
    d.mkdir(parents=True, exist_ok=False)
    url = BASE + path + '?' + urllib.parse.urlencode({'service': 'WCS', 'version': '1.0.0', 'request': 'GetCoverage', 'coverage': var, 'bbox': f'{w},{s},{e},{n}', 'format': 'GeoTIFF_Float', 'vertical': '0'})
    body, headers = get(url); assert body[:4] in (b'II*\x00', b'MM\x00*'), ('not a TIFF', body[:200])
    tif.write_bytes(body); (d / 'headers.txt').write_text(''.join(f'{k}: {v}\n' for k, v in headers.items()), encoding='utf-8'); (d / 'request.txt').write_text(url + '\n' + time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()) + '\n', encoding='utf-8')
    print('fetched', name, len(body), 'bytes')
