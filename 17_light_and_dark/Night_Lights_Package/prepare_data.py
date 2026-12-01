"""Day 17 (Light & dark) | The Horn of Africa at night: six NASA night pictures combined into one, with coast, boundaries and places for orientation.

Run after fetch_night.py:   python -I prepare_data.py        (-I: the downloaded files are untrusted data, so Python ignores the current directory)

Inputs (read only, SHA-256 asserted)
  downloads/nasa_gibs/<day>/night.png   six pictures, 2026-11-07 to 2026-11-12, from NASA GIBS, layer VIIRS_NOAA20_DayNightBand_At_Sensor_Radiance ("At Sensor Radiance (Day/Night Band,
      VIIRS, NOAA-20)"), on the service's own 500 m grid (0.00439453125 degrees to a pixel), 3152 x 3651 px. The NOAA-20 satellite passes in the small hours, around half past one.
  downloads/nasa_gibs/colormap/VIIRS_DayNightBand_At_Sensor_Radiance.xml   NASA's colour map for the layer: which range of radiance, in nW/(cm2 sr), each of the 180 grey tones stands for.
      The scale is top-coded: the brightest tone means 38.2 or more, so the middles of large cities are all "38.2 or more".
  ../../12_power/East_Africa_Wind_Package/downloads/natural_earth/*/ne_10m_*.zip   Natural Earth 1:10m countries 5.1.1 (coast and land), boundary lines 5.1.0, populated places 5.1.2
  ../../15_inside_out/Sea_Floor_Package/downloads/natural_earth/geography_marine_polys/ne_10m_geography_marine_polys.zip   Natural Earth marine areas 5.1.0: only to check where two sea names are put
Tools: ogr2ogr, gdal_rasterize from the GDAL command-line tools (GDAL 3.13.1 was used), numpy, Pillow. No network.

Method
  radiance  every pixel's grey tone is turned back into radiance with NASA's colour map: the middle of the tone's range, and 38.2 for the top tone ("38.2 or more").
  combine   every pixel gets the median of its six nights (the mean of the two middle values). A light seen on one or two nights only (a fire, a boat, lightning) drops out, and so
            does a cloud that hides a town on one or two nights. A town hidden by cloud on three or more of the six nights comes out dimmer than it is.
  window    15.8 degrees of latitude (2.3 S to 13.5 N) on a 12 x 14 inch page, centred on 45 E, with the width chosen so that a kilometre east-west at 5.6 N is as long on the page as a
            kilometre north-south. The picture is not reprojected: its pixels stay on NASA's longitude-latitude grid (see make_map.py for what that does to the scale).
  land      Natural Earth countries burned onto the same grid; coast = the outline of all countries joined; boundary lines with Natural Earth's own class.
  places    every Natural Earth populated place in the window, with the brightest median value within 3 km and within 10 km of its point, how far the brightest pixel is from the point,
            and the middle of the light there (the radiance-weighted centre of the pixels within 10 km that are at least half as bright as the brightest one). Natural Earth's points
            are up to 7 km from the lights, so make_map.py puts each name beside the light, not beside the point.
  sea names two names are placed at points typed by hand; each point is checked to lie inside the Natural Earth marine area of that name.
Writes data/night.npz and data/prepare_log.json.
"""
import csv, hashlib, json, math, re, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent
DL, DATA = ROOT / 'downloads' / 'nasa_gibs', ROOT / 'data'
DATA.mkdir(exist_ok=True)
NIGHTS = {'2026-11-07': '7df7f8882b4f452ee1c2d738694cf6e4eb7f2c51a385802bf6fc4cb637d3a08c', '2026-11-08': 'a2e45dd919adef5eba4cfeb2244dc8b3a466ea32546368750ac005c465f4c284',
          '2026-11-09': '483ebbd37e380e1a9d75b5046e38ba0390de358e74fcff63020ffa405a30d4b4', '2026-11-10': '6fa9bd2ea1e646f93c56b15292388243cb0c75fefab23bbfcfcaeb004c31b9fa',
          '2026-11-11': '699c18656084d3ccbad6cc6f735d2e64cc3bc15ed5194dfb8857668511c8dccf', '2026-11-12': 'fe19f1a2b1985cf71404f99181980e22245f43dc2cfd606f2f24669f44fbede5'}
COLORMAP = (DL / 'colormap' / 'VIIRS_DayNightBand_At_Sensor_Radiance.xml', 'ee7d4269eef5006e2206e12d74b5b00bccefee960e96e4ca4eac88f3fdd08cf0')
NE = ROOT.parents[1] / '12_power' / 'East_Africa_Wind_Package' / 'downloads' / 'natural_earth'
INPUTS = {'countries': (NE / 'admin_0_countries' / 'ne_10m_admin_0_countries.zip', 'ce1ac7036499a0edd641fbc093cd209a98f96a49d2eca8480aaacad35138a7f6'),
          'borders': (NE / 'admin_0_boundary_lines_land' / 'ne_10m_admin_0_boundary_lines_land.zip', '16ead035f539c8b6c23650c5845d86ad3556553e7456bdf9b4730210f26aacbe'),
          'places': (NE / 'populated_places_simple' / 'ne_10m_populated_places_simple.zip', '2963ee08f7743f13f37d5243acd77a2f7a510e26a36c7e04b920f1b381f2b251'),
          'marine': (ROOT.parents[1] / '15_inside_out' / 'Sea_Floor_Package' / 'downloads' / 'natural_earth' / 'geography_marine_polys' / 'ne_10m_geography_marine_polys.zip',
                     'a2d3395904c41e718e02c3ec5bc988712164c524c236fad32d95d282ca303b2a')}
SEA_NAMES = {'Gulf of Aden': (47.6, 12.7), 'INDIAN OCEAN': (49.6, 5.4)}                             # Natural Earth name -> a point typed by hand (lon, lat) where the name goes
BORDER_CLASS = {'International boundary (verify)': 0, 'Disputed (please verify)': 1, 'Indefinite (please verify)': 2}
TOP = 38.2                                                                                          # nW/(cm2 sr): the top tone means this or more
LAT_S, LAT_N, LON_C, LAT_TRUE = -2.3, 13.5, 45.0, 5.6
PAGE_W, PAGE_H = 12.0, 14.0
env = {'GDAL_PAM_ENABLED': 'NO', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin', 'OGR_SQLITE_CACHE': '512'}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for d, h in NIGHTS.items():
    assert sha(DL / d / 'night.png') == h, f'{d}/night.png is not the file this package was built from'
for p, h in [COLORMAP] + list(INPUTS.values()):
    assert sha(p) == h, f'{p.name} is not the file this package was built from'
vz = lambda key, shp: f'/vsizip/{INPUTS[key][0]}/{shp}'
csv.field_size_limit(10 ** 9)
flog = json.loads((DL / 'fetch_log.json').read_text(encoding='utf-8'))
G = flog['degrees_per_pixel']; C0, C1 = flog['columns_from_180W']; R0, R1 = flog['rows_from_90N']; W, H = flog['size_px']; BBOX = flog['bbox_lon_lat']
assert list(NIGHTS) == flog['days'] and (W, H) == (C1 - C0, R1 - R0)


def tool(n):
    p = shutil.which(n, path=env['PATH'])
    assert p, f'{n} (GDAL command-line tools) is needed'
    return p


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, **kw)
    assert r.returncode == 0, (cmd[:3], r.stderr[:600])
    return r


def wkt_lines(path, keep=()):
    out = []
    with open(path, newline='', encoding='utf-8') as fh:
        rd = csv.reader(fh); head = next(rd)                                                        # the shape is the first column, whatever it is called
        for row in rd:
            for part in re.findall(r'\(([^()]+)\)', row[0]):
                a = np.array([[float(v) for v in pt.split()[:2]] for pt in part.split(',')], dtype=np.float64)
                if len(a) >= 2:
                    out.append((a, tuple(row[head.index(k)] for k in keep)))
    return out


# ---------------------------------------------------------------- the window: equal lengths on the page for a kilometre east-west (at 5.6 N) and a kilometre north-south
f = math.radians(LAT_TRUE)
M_LAT = 111132.954 - 559.822 * math.cos(2 * f) + 1.175 * math.cos(4 * f)                             # metres in a degree of latitude there (WGS84)
M_LON = 111412.84 * math.cos(f) - 93.5 * math.cos(3 * f) + 0.118 * math.cos(5 * f)                   # metres in a degree of longitude there
DLON = PAGE_W / PAGE_H * (LAT_N - LAT_S) * M_LAT / M_LON
LON_W, LON_E = LON_C - DLON / 2, LON_C + DLON / 2
KM_PER_INCH = (LAT_N - LAT_S) * M_LAT / 1000.0 / PAGE_H
assert BBOX[0] < LON_W - 0.05 and BBOX[2] > LON_E + 0.05 and BBOX[1] < LAT_S - 0.05 and BBOX[3] > LAT_N + 0.05, 'the pictures do not cover the window'

# ---------------------------------------------------------------- NASA's colour map: grey tone -> range of radiance
cm = COLORMAP[0].read_text(encoding='utf-8')
lo = np.full(256, np.nan); hi = np.full(256, np.nan)
for r, g, b, tr, a, c in re.findall(r'<ColorMapEntry rgb="(\d+),(\d+),(\d+)" transparent="(\w+)" sourceValue="[^"]*" value="[\[\(]([-\d.]+),([-\d.]+)[\]\)]"', cm):
    if tr == 'true':
        continue                                                                                    # the "no data" entry
    assert r == g == b and np.isnan(lo[int(r)]), (r, g, b)
    lo[int(r)], hi[int(r)] = float(a), float(c)
tones = np.flatnonzero(~np.isnan(lo))
assert len(tones) == 180 and lo[tones[0]] == 0.0 and lo[255] == TOP and np.all(np.diff(lo[tones]) > 0) and np.allclose(hi[tones[:-1]], lo[tones[1:]]), 'the colour map is not the one this script was written for'
mid = np.where(np.isnan(lo), np.nan, (lo + np.minimum(hi, TOP)) / 2); mid[255] = TOP              # radiance used for each tone

# ---------------------------------------------------------------- the six nights
rad = np.empty((len(NIGHTS), H, W), np.float32); nights = {}
for k, d in enumerate(NIGHTS):
    a = np.asarray(Image.open(DL / d / 'night.png').convert('RGBA'))
    assert a.shape == (H, W, 4), a.shape
    grey = a[..., 0]
    assert (a[..., 0] == a[..., 1]).all() and (a[..., 1] == a[..., 2]).all(), f'{d}: the picture is not grey'
    assert (a[..., 3] == 255).all(), f'{d}: the picture has empty pixels'
    assert np.isin(grey, tones).all(), f'{d}: the picture has tones that are not in the colour map (resampled on the way?)'
    rad[k] = mid[grey]
    nights[d] = {'pct_in_the_darkest_tone': round(100 * float((grey == tones[0]).mean()), 2), 'pixels_in_the_top_tone': int((grey == 255).sum()), 'pct_at_1_or_more': round(100 * float((rad[k] >= 1.0).mean()), 3)}
srt = np.sort(rad, axis=0)
median = ((srt[2] + srt[3]) / 2).astype(np.float32)
del srt

with tempfile.TemporaryDirectory() as td:
    td = Path(td); BIG = ('34', '-7', '56', '18'); TE = [repr(float(v)) for v in BBOX]
    run([tool('ogr2ogr'), '-q', '-f', 'GPKG', str(td / 'c.gpkg'), vz('countries', 'ne_10m_admin_0_countries.shp'), '-clipsrc', *BIG, '-select', 'ADM0_A3', '-nln', 'countries', '-nlt', 'PROMOTE_TO_MULTI'])
    run([tool('gdal_rasterize'), '-q', '-l', 'countries', '-burn', '1', '-init', '0', '-ot', 'Byte', '-te', *TE, '-ts', str(W), str(H), '-of', 'ENVI', str(td / 'c.gpkg'), str(td / 'land.bin')])
    land = np.fromfile(td / 'land.bin', np.uint8).reshape(H, W).copy()
    run([tool('ogr2ogr'), '-q', '-f', 'CSV', str(td / 'coast.csv'), str(td / 'c.gpkg'), '-dialect', 'SQLITE', '-sql', 'SELECT ST_Boundary(ST_Union(geom)) AS geom FROM countries', '-clipdst', *TE, '-lco', 'GEOMETRY=AS_WKT'])
    run([tool('ogr2ogr'), '-q', '-f', 'CSV', str(td / 'borders.csv'), vz('borders', 'ne_10m_admin_0_boundary_lines_land.shp'), '-clipsrc', *TE, '-select', 'FEATURECLA', '-lco', 'GEOMETRY=AS_WKT'])
    run([tool('ogr2ogr'), '-q', '-f', 'CSV', str(td / 'places.csv'), vz('places', 'ne_10m_populated_places_simple.shp'), '-spat', repr(LON_W), repr(LAT_S), repr(LON_E), repr(LAT_N),
         '-select', 'name,nameascii,adm0name,pop_max,featurecla', '-lco', 'GEOMETRY=AS_XY'])
    coast = wkt_lines(td / 'coast.csv'); borders = wkt_lines(td / 'borders.csv', keep=('FEATURECLA',))
    for name, (lon, lat) in SEA_NAMES.items():
        out = run([tool('ogrinfo'), '-ro', '-so', '-al', vz('marine', 'ne_10m_geography_marine_polys.shp'), '-where', f"name = '{name}'", '-spat', repr(lon - 1e-6), repr(lat - 1e-6), repr(lon + 1e-6), repr(lat + 1e-6)]).stdout
        assert int(re.search(r'Feature Count: (\d+)', out)[1]) == 1, f'the point typed for {name} is not inside the Natural Earth area of that name'
        assert LON_W < lon < LON_E and LAT_S < lat < LAT_N
    with open(td / 'places.csv', newline='', encoding='utf-8') as fh:
        places = list(csv.DictReader(fh))
assert coast and borders and all(att[0] in BORDER_CLASS for _, att in borders), sorted({att[0] for _, att in borders})

# ---------------------------------------------------------------- places: is there a light, and where
km_lat = M_LAT / 1000.0; km_lon = M_LON / 1000.0
def around(lon, lat, km):
    """Brightest median value within km of the point, and how far (km) its pixel is from the point."""
    n = int(math.ceil(km / (G * km_lon))) + 1
    c = int((lon + 180) / G) - C0; r = int((90 - lat) / G) - R0
    rr, cc = np.mgrid[max(r - n, 0):min(r + n + 1, H), max(c - n, 0):min(c + n + 1, W)]
    plon = -180 + (C0 + cc + 0.5) * G; plat = 90 - (R0 + rr + 0.5) * G
    dist = np.hypot((plon - lon) * km_lon * math.cos(math.radians(lat)) / math.cos(f), (plat - lat) * km_lat)
    v = np.where(dist <= km, median[rr, cc], -1.0); k = int(np.argmax(v))
    lit = (v >= max(1.0, v.max() / 2)); centre = (float((plon[lit] * v[lit]).sum() / v[lit].sum()), float((plat[lit] * v[lit]).sum() / v[lit].sum())) if lit.any() else (float('nan'), float('nan'))
    return float(v.flat[k]), float(dist.flat[k]), [float(np.where(dist <= km, rad[i][rr, cc], -1.0).max()) for i in range(len(NIGHTS))], centre
table = []
for p in places:
    lon, lat = float(p['X']), float(p['Y'])
    v3, _, per, _ = around(lon, lat, 3.0); v10, off, _, centre = around(lon, lat, 10.0)
    table.append({'name': p['name'], 'nameascii': p['nameascii'], 'adm0name': p['adm0name'], 'pop_max': int(float(p['pop_max'])), 'lon': round(lon, 5), 'lat': round(lat, 5),
                  'median_within_3_km': round(v3, 2), 'median_within_10_km': round(v10, 2), 'brightest_pixel_km_from_the_point': round(off, 2), 'middle_of_the_light_lon_lat': [round(centre[0], 5), round(centre[1], 5)] if v10 >= 1.0 else None,
                  'each_night_within_3_km': [round(v, 2) for v in per]})
table.sort(key=lambda t: -t['pop_max'])

def box(arr, w, s, e, n):
    return arr[int((90 - n) / G) - R0:int((90 - s) / G) - R0, int((w + 180) / G) - C0:int((e + 180) / G) - C0]
dark = {}
for name, b in (('open ocean, 47 to 51 E, 2 S to 1 N', (47, -2, 51, 1)), ('inland, 46.5 to 48.5 E, 5.2 to 6.2 N', (46.5, 5.2, 48.5, 6.2))):
    v = box(median, *b); dark[name] = {'median': round(float(np.median(v)), 3), 'pct_99': round(float(np.percentile(v, 99)), 3), 'pct_99_9': round(float(np.percentile(v, 99.9)), 3), 'highest': round(float(v.max()), 2)}
win = box(median, LON_W, LAT_S, LON_E, LAT_N); win_land = box(land, LON_W, LAT_S, LON_E, LAT_N) > 0
log = {'inputs_sha256': {**{f'{d}/night.png': h for d, h in NIGHTS.items()}, COLORMAP[0].name: COLORMAP[1], **{p.name: h for p, h in INPUTS.values()}},
       'layer': flog['layer'], 'grid': {'degrees_per_pixel': G, 'columns_from_180W': [C0, C1], 'rows_from_90N': [R0, R1], 'size_px': [W, H], 'bbox_lon_lat': BBOX},
       'window_lon_lat': {'west': round(LON_W, 5), 'south': LAT_S, 'east': round(LON_E, 5), 'north': LAT_N, 'true_scale_latitude': LAT_TRUE, 'km_per_inch_on_a_12_x_14_inch_page': round(KM_PER_INCH, 3),
                          'metres_per_degree_at_that_latitude': {'latitude': round(M_LAT, 1), 'longitude': round(M_LON, 1)}},
       'radiance_units': 'nW/(cm2 sr)', 'top_coded_at': TOP, 'tones_in_the_colour_map': int(len(tones)), 'nights': nights,
       'combined': {'rule': 'median of the six nights (mean of the two middle values) of the radiance at the middle of each tone',
                    'in_the_window': {'pct_of_pixels_at_0_5_or_more': round(100 * float((win >= 0.5).mean()), 3), 'pct_at_1_or_more': round(100 * float((win >= 1.0).mean()), 3),
                                      'pct_at_5_or_more': round(100 * float((win >= 5.0).mean()), 4), 'pixels_at_the_top': int((win >= TOP).sum()),
                                      'pct_of_land_pixels_at_0_5_or_more': round(100 * float((win[win_land] >= 0.5).mean()), 3), 'pct_of_sea_pixels_at_0_5_or_more': round(100 * float((win[~win_land] >= 0.5).mean()), 3)},
                    'dark_places_for_reference': dark},
       'sea_names': {k: {'typed_lon_lat': list(v), 'inside_the_natural_earth_area_of_that_name': True} for k, v in SEA_NAMES.items()},
       'coast_lines': len(coast), 'boundary_lines': {k: sum(att[0] == k for _, att in borders) for k in BORDER_CLASS}, 'places': table}
cxy = np.concatenate([a for a, _ in coast]).astype(np.float32); coff = np.concatenate([[0], np.cumsum([len(a) for a, _ in coast])]).astype(np.int64)
bxy = np.concatenate([a for a, _ in borders]).astype(np.float32); boff = np.concatenate([[0], np.cumsum([len(a) for a, _ in borders])]).astype(np.int64)
np.savez_compressed(DATA / 'night.npz', median=median, land=land, bbox=np.array(BBOX), window=np.array([LON_W, LAT_S, LON_E, LAT_N]), km_per_inch=np.array([KM_PER_INCH]),
                    coast_xy=cxy, coast_off=coff, border_xy=bxy, border_off=boff, border_class=np.array([BORDER_CLASS[att[0]] for _, att in borders], np.uint8),
                    place_name=np.array([t['nameascii'] for t in table]), place_xy=np.array([[t['lon'], t['lat']] for t in table]), place_light=np.array([t['median_within_10_km'] for t in table]),
                    place_light_xy=np.array([t['middle_of_the_light_lon_lat'] or [np.nan, np.nan] for t in table], dtype=np.float64),
                    sea_name=np.array(list(SEA_NAMES)), sea_xy=np.array([SEA_NAMES[k] for k in SEA_NAMES], dtype=np.float64))
(DATA / 'prepare_log.json').write_text(json.dumps(log, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print(json.dumps({k: log[k] for k in ('window_lon_lat', 'nights', 'combined', 'coast_lines', 'boundary_lines')}, indent=1))
print(f"{'place':20}{'pop_max':>9} {'3 km':>6} {'10 km':>6} {'off km':>7}")
for t in table[:40]:
    print(f"{t['nameascii'][:19]:20}{t['pop_max']:>9} {t['median_within_3_km']:>6} {t['median_within_10_km']:>6} {t['brightest_pixel_km_from_the_point']:>7}")
