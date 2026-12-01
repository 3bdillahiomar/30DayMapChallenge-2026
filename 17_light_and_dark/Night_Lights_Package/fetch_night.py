"""Day 17 (Light & dark) | The Horn of Africa at night: fetch NASA's night pictures. Needs the network. Run once:   python -I fetch_night.py

Source: NASA Global Imagery Browse Services (GIBS), layer VIIRS_NOAA20_DayNightBand_At_Sensor_Radiance, "At Sensor Radiance (Day/Night Band, VIIRS, NOAA-20)": one picture for every
day, about 490 m to a pixel here (the service's 500 m grid, 0.00439453125 degrees). Each grey tone stands for a range of radiance in nW/(cm2 sr); NASA's colour map says which.
Asked for: the six days NASA files as 2026-11-07 to 2026-11-12, around the new moon of 9 November, so the land is not lit by the moon. The box is the map window plus a margin,
with its edges on the service's own pixel grid and one picture pixel for every service pixel, so that nothing has to be resampled on the way.
Writes, each in a new folder under downloads/nasa_gibs/ with request.txt and headers.txt:
  <date>/night.png      the picture of that day (through the WMS route)
  colormap/VIIRS_DayNightBand_At_Sensor_Radiance.xml    which radiance each grey tone stands for
  wmts_check/tile_2026-11-09_7_<row>_<col>.png           one tile of the same layer fetched through the tile route (WMTS), for validate_night.py
Refuses to run if downloads/nasa_gibs/ already exists. Nothing personal is sent: the requests carry the generic User-Agent personal-map-script/1.0 and no other details.
"""
import hashlib, json, math, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEST = ROOT / 'downloads' / 'nasa_gibs'
LAYER = 'VIIRS_NOAA20_DayNightBand_At_Sensor_Radiance'
DAYS = ['2026-11-07', '2026-11-08', '2026-11-09', '2026-11-10', '2026-11-11', '2026-11-12']
G = 360.0 / 81920                                                                                   # degrees per pixel of the service's 500 m grid (level 7: 160 x 80 tiles of 512 px)
WINDOW = (38.196, -2.3, 51.804, 13.5)                                                               # lon/lat of the map window (west, south, east, north); see prepare_data.py
MARGIN = 0.12
C0, C1 = math.floor((WINDOW[0] - MARGIN + 180) / G), math.ceil((WINDOW[2] + MARGIN + 180) / G)       # pixel columns counted from 180 W
R0, R1 = math.floor((90 - (WINDOW[3] + MARGIN)) / G), math.ceil((90 - (WINDOW[1] - MARGIN)) / G)     # pixel rows counted from 90 N
W, H = C1 - C0, R1 - R0
BBOX = (-180 + C0 * G, 90 - R1 * G, -180 + C1 * G, 90 - R0 * G)
UA = 'personal-map-script/1.0'
WMS = 'https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi'
assert not DEST.exists(), f'{DEST} exists already: this script does not overwrite a download'


def get(url, folder, name, magic):
    folder.mkdir(parents=True)
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=300) as r:
        status, headers, body = r.status, dict(r.headers.items()), r.read()
    assert status == 200 and body.startswith(magic), (name, status, body[:300])
    (folder / name).write_bytes(body)
    when = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    (folder / 'request.txt').write_text(f'GET {url}\nUser-Agent: {UA}\nfetched: {when}\nbytes: {len(body)}\nsha256: {hashlib.sha256(body).hexdigest()}\n', encoding='utf-8')
    (folder / 'headers.txt').write_text(f'HTTP {status}\n' + ''.join(f'{k}: {v}\n' for k, v in headers.items()), encoding='utf-8')
    print(f'{folder.name}/{name}: {len(body)} bytes, sha256 {hashlib.sha256(body).hexdigest()}', flush=True)


print(f'box {BBOX}, {W} x {H} px, columns {C0}..{C1}, rows {R0}..{R1}', flush=True)
for day in DAYS:
    url = (f'{WMS}?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1&LAYERS={LAYER}&SRS=EPSG:4326&BBOX={BBOX[0]!r},{BBOX[1]!r},{BBOX[2]!r},{BBOX[3]!r}'
           f'&WIDTH={W}&HEIGHT={H}&FORMAT=image/png&TIME={day}&STYLES=')
    get(url, DEST / day, 'night.png', b'\x89PNG')
    time.sleep(1.0)
get('https://gibs.earthdata.nasa.gov/colormaps/v1.3/VIIRS_DayNightBand_At_Sensor_Radiance.xml', DEST / 'colormap', 'VIIRS_DayNightBand_At_Sensor_Radiance.xml', b'<')
# one tile through the tile route: the level-7 tile that holds Hargeisa (44.065 E, 9.56 N)
trow, tcol = int((90 - 9.56) / (512 * G)), int((44.065 + 180) / (512 * G))
get(f'https://gibs.earthdata.nasa.gov/wmts/epsg4326/best/{LAYER}/default/2026-11-09/500m/7/{trow}/{tcol}.png', DEST / 'wmts_check', f'tile_2026-11-09_7_{trow}_{tcol}.png', b'\x89PNG')
(DEST / 'fetch_log.json').write_text(json.dumps({'layer': LAYER, 'days': DAYS, 'degrees_per_pixel': G, 'window_lon_lat': WINDOW, 'margin_degrees': MARGIN, 'columns_from_180W': [C0, C1], 'rows_from_90N': [R0, R1],
                                                 'size_px': [W, H], 'bbox_lon_lat': BBOX, 'wmts_tile_level_row_col': [7, trow, tcol]}, indent=1) + '\n', encoding='utf-8')
