"""#30DayMapChallenge 2026 | Day 23: Taste | How salty the sea is around the Horn of Africa. No network.   python -I prepare_data.py

Reads (SHA-256 asserted)
  downloads/woa23/<name>/<name>.tif   NOAA World Ocean Atlas 2023, salinity, annual 1991-2020, surface (0 m), as GeoTIFFs of floats made by fetch_woa.py: regional_0.25_s_an, regional_0.25_s_mn, regional_0.25_s_dd (26 to 80 E, 20 S to 34 N, 0.25 degree squares) and global_1.00_s_an (1 degree squares)
  downloads/natural_earth/            1:50m land, 1:10m marine polygons (named seas), 1:10m populated places (copies of the files used on Days 15, 7 and 12)
What the three regional variables are (from the files' own descriptions):
  s_an  objectively analysed mean: NOAA's analysis of the measurements, a value for every sea square, also where the square itself holds no measurement
  s_mn  average of the measurements in the square, only for squares that contain at least one
  s_dd  number of observations in the square (-32767 on land)
The GeoTIFF writer of the server replaces the missing values by a value that it also writes as the file's NoData tag (32.243813 for s_an, 31.099998 for s_mn; for s_dd the tag says -32768 but the land value is -32767). Here the sea is s_dd >= 0, and it is asserted that exactly the land squares hold the tag in s_an,
that exactly the land squares and the sea squares with s_dd = 0 hold the tag in s_mn, and that no sea square holds it by chance.
Each sea square is given to the first of these Natural Earth polygons that holds its centre: Gulf of Aden, Gulf of Oman, Persian Gulf, Red Sea, Arabian Sea (the overlaps are counted and reported).
The world average is the mean of the 1 degree analysed field over all sea squares, weighted by the cosine of latitude.
Writes data/cells.csv (one row a sea square of 0.25 degrees), data/places.csv, data/geometry.npz (land rings projected, places projected), data/salinity_log.json.
Tools: gdal_translate, gdalinfo and ogr2ogr from the GDAL command-line tools on PATH; numpy; matplotlib (point-in-polygon only).
"""
import csv, hashlib, json, math, re, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parent
DL, DATA = ROOT / 'downloads', ROOT / 'data'
W = DL / 'woa23'
NE = DL / 'natural_earth'
TIF = {n: W / n / f'{n}.tif' for n in ('regional_0.25_s_an', 'regional_0.25_s_mn', 'regional_0.25_s_dd', 'global_1.00_s_an')}
LAND, MARINE, PLACES = NE / 'land' / 'ne_50m_land.geojson', NE / 'marine_polys' / 'ne_10m_geography_marine_polys.zip', NE / 'populated_places_simple' / 'ne_10m_populated_places_simple.zip'
SHA = {TIF['regional_0.25_s_an']: 'db9ad027fdb28ecf4da9a81fa37cf2e81aab27aff265fff625a9643e9ad079b9', TIF['regional_0.25_s_mn']: 'c1d940eaa2024ff79b2f26046478a6622463d2caab77aba208eec0f622222dc5', TIF['regional_0.25_s_dd']: '50024786fcee5ef591be0eaf4d2ab1ee08f7056f657c09dfcc1114597d3fd83b', TIF['global_1.00_s_an']: 'de197cb4d34a6c8c65461537d6236400799b37f1380104bbe66efd35df28f2e3',
       LAND: 'e874b27a51d146452be360cafb3cc50c86001074a67d534113e6534682f9826b', MARINE: 'a2d3395904c41e718e02c3ec5bc988712164c524c236fad32d95d282ca303b2a', PLACES: '2963ee08f7743f13f37d5243acd77a2f7a510e26a36c7e04b920f1b381f2b251'}
R, LON0, LAT0 = 6371007.181, 52.0, 11.0                                      # sphere of the WGS 84 authalic radius; Lambert azimuthal equal-area centred on 52 E, 11 N
WINDOW = (22.0, -16.0, 84.0, 38.0)                                           # lon/lat window: land polygons that touch it are kept whole
SEAS = ['Gulf of Aden', 'Gulf of Oman', 'Persian Gulf', 'Red Sea', 'Arabian Sea']      # the first polygon that holds a square's centre names it
PLACE_NAMES = [('Berbera', 'SOL'), ('Hargeisa', 'SOL'), ('Djibouti', 'DJI'), ('Aden', 'YEM'), ('Mogadishu', 'SOM'), ('Port Sudan', 'SDN'), ('Jeddah', 'SAU'), ('Suez', 'EGY'), ('Massawa', 'ERI'), ('Mombasa', 'KEN'), ('Muscat', 'OMN'), ('Doha', 'QAT'), ('Mumbai', 'IND'), ('Eyl', 'SOM')]
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for p, h in SHA.items():
    assert sha(p) == h, f'{p.name} is not the file this package was built from'
csv.field_size_limit(10 ** 9)
PATH = '/opt/homebrew/bin:/usr/bin:/bin'
GT, GI, OGR = (shutil.which(t, path=PATH) for t in ('gdal_translate', 'gdalinfo', 'ogr2ogr')); assert GT and GI and OGR, 'the GDAL command-line tools are needed'


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, env={'PATH': PATH, 'GDAL_PAM_ENABLED': 'NO'}); assert r.returncode == 0, r.stderr[:400]
    return r.stdout


def read_grid(tif):
    """Float32 array (rows from the north), the geotransform and the NoData tag of one GeoTIFF."""
    info = json.loads(run([GI, '-json', str(tif)]))
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / 'a.bin'; run([GT, '-q', '-a_nodata', 'none', '-of', 'ENVI', str(tif), str(out)])
        h = (Path(td) / 'a.hdr').read_text(); g = lambda k: re.search(k + r'\s*=\s*(\S+)', h).group(1)
        assert int(g('data type')) == 4 and int(g('byte order')) == 0 and int(g('bands')) == 1
        arr = np.fromfile(out, dtype='<f4').reshape(int(g('lines')), int(g('samples')))
    gt = info['geoTransform']; assert gt[2] == 0 and gt[4] == 0 and gt[5] < 0
    return arr, gt, info['bands'][0].get('noDataValue')


def laea(lon, lat):
    p, p0, dl = np.radians(lat), math.radians(LAT0), np.radians(lon - LON0)
    k = np.sqrt(2.0 / (1.0 + math.sin(p0) * np.sin(p) + math.cos(p0) * np.cos(p) * np.cos(dl)))
    return R * k * np.cos(p) * np.sin(dl), R * k * (math.cos(p0) * np.sin(p) - math.sin(p0) * np.cos(p) * np.cos(dl))


def parse_wkt(wkt):
    parts = re.findall(r'\(\((?:[^()]|\)\s*,\s*\()*\)\)', wkt) if wkt.startswith('MULTI') else [wkt[wkt.index('('):]]
    return [[np.array([[float(v) for v in pt.split()[:2]] for pt in ring.split(',')], dtype=np.float64) for ring in re.findall(r'\(([^()]+)\)', pw)] for pw in parts]


def densify(a, step=0.25):
    out = [a[:1]]
    for u, v in zip(a[:-1], a[1:]):
        n = int(math.ceil(max(abs(v[0] - u[0]), abs(v[1] - u[1])) / step))
        if n > 1: out.append(u + (v - u) * (np.arange(1, n) / n)[:, None])
        out.append(v[None, :])
    return np.concatenate(out)


# ---- the regional grid (0.25 degree)
an, gt, tag_an = read_grid(TIF['regional_0.25_s_an']); mn, gt2, tag_mn = read_grid(TIF['regional_0.25_s_mn']); dd, gt3, tag_dd = read_grid(TIF['regional_0.25_s_dd'])
assert an.shape == mn.shape == dd.shape == (217, 217) and gt == gt2 == gt3 and abs(gt[1] - 0.25) < 1e-12 and abs(gt[5] + 0.25) < 1e-12
x0, y0 = gt[0], gt[3]; assert (x0, y0) == (26.0, 34.25)
lon1 = x0 + 0.25 * (np.arange(an.shape[1]) + 0.5); lat1 = y0 - 0.25 * (np.arange(an.shape[0]) + 0.5); LON, LAT = np.meshgrid(lon1, lat1)       # square centres
sea = dd >= 0; assert set(np.unique(dd[~sea]).tolist()) == {-32767.0} and np.array_equal(dd[sea], np.round(dd[sea]))
tan, tmn = np.float32(tag_an), np.float32(tag_mn)
assert np.array_equal(an == tan, ~sea), 'the s_an tag value is not exactly the land'
assert np.array_equal(mn == tmn, ~sea | (dd == 0)), 's_mn is missing in other squares than land and squares without a measurement'
assert (an[sea] > tan).all() and (mn[sea & (dd > 0)] > tmn).all()                    # the tag values are the minimum minus 1: no sea square can be mistaken for them
n_sea = int(sea.sum()); no_obs = sea & (dd == 0)

# ---- named seas
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    run([OGR, '-q', '-f', 'CSV', str(td / 'm.csv'), f'/vsizip/{MARINE}/ne_10m_geography_marine_polys.shp', '-select', 'name,featurecla,scalerank', '-lco', 'GEOMETRY=AS_WKT'])
    run([OGR, '-q', '-f', 'CSV', str(td / 'l.csv'), str(LAND), '-lco', 'GEOMETRY=AS_WKT'])
    run([OGR, '-q', '-f', 'CSV', str(td / 'p.csv'), f'/vsizip/{PLACES}/ne_10m_populated_places_simple.shp', '-select', 'name,adm0_a3,featurecla,latitude,longitude'])
    mrows = list(csv.DictReader(open(td / 'm.csv', newline='', encoding='utf-8'))); lrows = list(csv.reader(open(td / 'l.csv', newline='', encoding='utf-8')))[1:]; prows = list(csv.DictReader(open(td / 'p.csv', newline='', encoding='utf-8')))
pts = np.column_stack([LON.ravel(), LAT.ravel()]); region = np.full(an.size, '', dtype=object); inside = {}
holes = {}
for name in SEAS:
    rs = [r for r in mrows if r['name'] == name]; assert len(rs) == 1, (name, len(rs))
    polys = parse_wkt(rs[0]['WKT']); holes[name] = sum(len(p) - 1 for p in polys)
    m = np.zeros(an.size, bool)
    for poly in polys:
        m |= MPath(poly[0]).contains_points(pts)
        for h in poly[1:]: m &= ~MPath(h).contains_points(pts)
    inside[name] = m
claimed = np.zeros(an.size, bool); overlaps = {}
for name in SEAS:
    new = inside[name] & ~claimed; overlaps[name] = int((inside[name] & claimed).sum()); region[new & sea.ravel()] = name; claimed |= inside[name]
region = region.reshape(an.shape)

# ---- statistics per sea, and the whole frame
cosw = np.cos(np.radians(LAT))
def stats(mask):
    m = mask & sea; d = dd[m]
    return {'squares': int(m.sum()), 'squares_without_a_measurement': int((d == 0).sum()), 'share_without_a_measurement_pct': round(100 * float((d == 0).mean()), 1), 'share_with_3_or_more_pct': round(100 * float((d >= 3).mean()), 1), 'median_observations': float(np.median(d)),
            'mean_analysed': round(float((an[m] * cosw[m]).sum() / cosw[m].sum()), 3), 'min_analysed': round(float(an[m].min()), 3), 'max_analysed': round(float(an[m].max()), 3),
            'mean_of_measured_squares': round(float((mn[m & (dd > 0)] * cosw[m & (dd > 0)]).sum() / cosw[m & (dd > 0)].sum()), 3) if (m & (dd > 0)).any() else None, 'observations_total': int(d.sum())}
by_sea = {n: stats(region == n) for n in SEAS}
frame_mask = sea & (LON >= 30) & (LON <= 74) & (LAT >= -8) & (LAT <= 31)
whole = stats(frame_mask)
BAND = 38.0                                                                                           # the threshold of the headline: squares at or above it, and below it, in the frame
bands = {'threshold': BAND, 'at_or_above': {**stats(frame_mask & (an >= BAND)), 'in_red_sea': int((frame_mask & (an >= BAND) & (region == 'Red Sea')).sum()), 'in_persian_gulf': int((frame_mask & (an >= BAND) & (region == 'Persian Gulf')).sum())},
         'below': stats(frame_mask & (an < BAND))}

# ---- the world average, from the 1 degree analysed field
gl, ggt, tag_gl = read_grid(TIF['global_1.00_s_an']); assert gl.shape == (180, 360) and tuple(ggt[:2]) == (-180.0, 1.0) and ggt[3] == 90.0 and ggt[5] == -1.0
glat = 89.5 - np.arange(180); gw = np.cos(np.radians(glat))[:, None] * np.ones((1, 360)); gtag = np.float32(tag_gl); gsea = gl != gtag
assert int((~gsea).sum()) == int((gl == gtag).sum()) and (gl[gsea] > gtag).all()
world_mean = float((gl * gw)[gsea].sum() / gw[gsea].sum())

# ---- places: the nearest sea square of each (within 0.5 degree)
out_places = []
for name, a3 in PLACE_NAMES:
    r = [p for p in prows if p['name'] == name and p['adm0_a3'] == a3]; assert len(r) == 1, (name, a3)
    la, lo = float(r[0]['latitude']), float(r[0]['longitude']); d2 = np.where(sea, (LAT - la) ** 2 + ((LON - lo) * math.cos(math.radians(la))) ** 2, np.inf); i = np.unravel_index(np.argmin(d2), d2.shape); dist = math.sqrt(float(d2[i])) * 111.195
    x, y = laea(np.array([lo]), np.array([la]))
    out_places.append({'name': name, 'adm0_a3': a3, 'lat': la, 'lon': lo, 'x_m': round(float(x[0]), 1), 'y_m': round(float(y[0]), 1), 'sea_square_lat': round(float(LAT[i]), 3), 'sea_square_lon': round(float(LON[i]), 3), 'distance_to_square_km': round(dist, 1),
                       'analysed': round(float(an[i]), 3), 'observations': int(dd[i]), 'measured_mean': round(float(mn[i]), 3) if dd[i] > 0 else '', 'sea': str(region[i])})

# ---- tables
DATA.mkdir(exist_ok=True)
ii, jj = np.nonzero(sea)
with open(DATA / 'cells.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['lon', 'lat', 'sea', 'observations', 'measured_mean', 'analysed_mean'])
    for i, j in zip(ii, jj): w.writerow([f'{LON[i, j]:.3f}', f'{LAT[i, j]:.3f}', region[i, j], int(dd[i, j]), f'{mn[i, j]:.4f}' if dd[i, j] > 0 else '', f'{an[i, j]:.4f}'])
with open(DATA / 'places.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(out_places[0]), lineterminator='\n'); w.writeheader(); w.writerows(out_places)

# ---- land, projected
land = []
for row in lrows:
    for poly in parse_wkt(row[0]):
        ring = poly[0]
        if len(ring) >= 4 and ((ring[:, 0] >= WINDOW[0]) & (ring[:, 0] <= WINDOW[2]) & (ring[:, 1] >= WINDOW[1]) & (ring[:, 1] <= WINDOW[3])).any(): land.append(ring)
land_xy = []
for ring in land:
    d = densify(ring); x, y = laea(d[:, 0], d[:, 1]); land_xy.append(np.column_stack([x, y]).astype(np.float32))
off = np.concatenate([[0], np.cumsum([len(a) for a in land_xy])]).astype(np.int64)
np.savez_compressed(DATA / 'geometry.npz', land_xy=np.concatenate(land_xy), land_off=off)

log = {'source': 'NOAA World Ocean Atlas 2023, salinity, annual climatology 1991-2020, surface (0 m)', 'grid': {'squares_regional': [int(an.shape[1]), int(an.shape[0])], 'origin_west_north': [x0, y0], 'square_degrees': 0.25}, 'sea_squares_in_the_download': n_sea, 'land_squares': int((~sea).sum()),
       'tag_values': {'s_an': float(tan), 's_mn': float(tmn), 's_dd_land': -32767, 's_dd_tag_in_the_file': tag_dd}, 'squares_without_a_measurement_in_the_download': int(no_obs.sum()), 'frame_lon_lat': [30, -8, 74, 31], 'frame_stats': whole, 'by_salinity_band': bands, 'by_sea': by_sea, 'sea_overlaps_counted_twice_resolved_by_priority': overlaps, 'sea_polygon_holes_cut_out': holes,
       'priority': SEAS, 'squares_in_none_of_the_named_seas_in_the_frame': int((frame_mask & (region == '')).sum()), 'world_mean_analysed': round(world_mean, 3), 'world_sea_squares_1deg': int(gsea.sum()), 'world_min_max_analysed': [round(float(gl[gsea].min()), 3), round(float(gl[gsea].max()), 3)],
       'projection': {'name': 'Lambert azimuthal equal-area, sphere', 'radius_m': R, 'lon0': LON0, 'lat0': LAT0}, 'land_rings': len(land_xy), 'land_vertices': int(off[-1]), 'places': out_places}
(DATA / 'salinity_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps({k: v for k, v in log.items() if k not in ('places',)}, indent=1))
for p in out_places: print(f"{p['name']:12s} sea square {p['sea_square_lat']:7.3f},{p['sea_square_lon']:7.3f} {p['distance_to_square_km']:6.1f} km  analysed {p['analysed']:.2f}  n {p['observations']:>3}  measured mean {p['measured_mean']!s:>7}  {p['sea']}")
