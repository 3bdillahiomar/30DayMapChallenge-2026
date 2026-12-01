"""Day 11 (Senses: Sound), second map | The road hum of Mogadishu: an ESTIMATE of how far the hum of the main roads reaches, from distance to the nearest main road. It is not a noise measurement or a noise model.

Run from anywhere:   python -I prepare_data.py        (-I: the input files are untrusted data, so Python ignores the current directory)

Inputs (read only, SHA-256 asserted):
  ../../03_polygons/Mogadishu_Buildings_Package/data/mogadishu_buildings.geojson.gz   536,960 Google Open Buildings-style footprints of Mogadishu in EPSG:32638 (made by the Day 4 package from Buildingfootprint_Mogadishu.shp)
  ../../../som_roads/roads_lines.shp                                                  OpenStreetMap roads of Somalia, an `oex` export of 2026-06-22 (ODbL 1.0); beside the project folder (override with the environment variable SOM_ROADS)
Tools: ogr2ogr, gdal_rasterize, gdal_translate and gdal_proximity.py from the GDAL command-line tools on PATH (GDAL 3.13.1 was used), numpy. No network.

Method (all distances in metres, EPSG:32638 = WGS 84 / UTM zone 38N)
  frame      E 524,000 to 548,000 and N 218,500 to 237,500, on a 5 m grid (4,800 x 3,800 cells).
  main road  an OSM highway value of trunk, primary, secondary or tertiary (or their _link roads), as tagged by the mappers. Nothing was checked against traffic counts.
  distance   the main roads are rasterised onto the 5 m grid (a line touches the cells it crosses) and gdal_proximity.py gives each cell the distance in metres to the nearest road cell, up to 250 m
             (the newer `gdal raster proximity` of this GDAL version wrote 0 to every cell in range and was not used). Bands: within 25 m, 25 to 50 m, 50 to 100 m, 100 to 200 m. The bands double in distance because a steady line of traffic is usually put at about 3 dB less sound each time the
             distance doubles (a textbook rule of thumb, not checked in this session).
  streets    the other mapped roads (unclassified, residential, service, living_street) are kept only to draw as thin lines; they make no hum in this estimate.
  buildings  the bounding-box centre of each footprint's first outer ring (the point Day 3 used); its band is read from the raster; footprints outside the frame are counted separately.
  density    footprint centres counted in 100 m cells, drawn faintly to show where the city is.

Writes data/grid.npz (band raster, building density, street and main-road lines, frame) and data/prepare_log.json.
"""
import csv, gzip, hashlib, json, os, re, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
FOOT = PROJECT / '03_polygons' / 'Mogadishu_Buildings_Package' / 'data' / 'mogadishu_buildings.geojson.gz'
FOOT_SHA = 'f910e5034a5da6b5b45e180f0705ec0d7f72f0eab057a6c49eafe6e1827f6355'
ROADS = Path(os.environ.get('SOM_ROADS', PROJECT.parent / 'som_roads' / 'roads_lines.shp'))
ROADS_SHA = '4402dfa6a1d806e26b69971eea50478f65864ff5e6fa825235345f2e4ecbd955'
DATA = ROOT / 'data'
DATA.mkdir(exist_ok=True)
X0, X1, Y0, Y1, CELL = 524000.0, 548000.0, 218500.0, 237500.0, 5.0
NX, NY = int(round((X1 - X0) / CELL)), int(round((Y1 - Y0) / CELL))
BANDS = [25.0, 50.0, 100.0, 200.0]
MAIN = ('trunk', 'trunk_link', 'primary', 'primary_link', 'secondary', 'secondary_link', 'tertiary', 'tertiary_link')
STREET = ('unclassified', 'residential', 'service', 'living_street')
N_EXPECTED = 536960
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
env = {'GDAL_PAM_ENABLED': 'NO', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}
assert sha(FOOT) == FOOT_SHA, 'the footprints are not the file this package was built from'
assert sha(ROADS) == ROADS_SHA, 'the roads are not the file this package was built from'


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env)
    assert r.returncode == 0, (cmd[:3], r.stderr[:500])
    return r


def tool(n):
    p = shutil.which(n, path=env['PATH'])
    assert p, f'{n} (GDAL command-line tools) is needed'
    return p


def read_envi(path):
    hdr = Path(str(path) + '.hdr')
    if not hdr.exists():
        hdr = Path(str(path).rsplit('.', 1)[0] + '.hdr')
    h = {a.strip(): b.strip() for a, b in (l.split('=', 1) for l in hdr.read_text().splitlines() if '=' in l)}
    assert int(h['samples']) == NX and int(h['lines']) == NY, h
    return h


def lines_of(csv_path):
    """The lines of a CSV with the geometry as WKT in the first column, as one array with NaN rows between lines, and the class of each line."""
    csv.field_size_limit(10 ** 9)
    pts, cls, n = [], [], 0
    reader = csv.DictReader(open(csv_path, encoding='utf-8'))
    gcol = reader.fieldnames[0]                                                                 # ogr2ogr writes the WKT first (the column is named after the source geometry column)
    assert gcol != 'highway', reader.fieldnames
    for row in reader:
        for part in re.findall(r'\(([^()]*)\)', row[gcol]):
            a = np.array([[float(v) for v in p.split()[:2]] for p in part.split(',')])
            pts.append(a); pts.append(np.full((1, 2), np.nan)); cls.append(row['highway']); n += 1
    return (np.vstack(pts) if pts else np.zeros((0, 2))), cls, n


with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    # the roads of the frame (plus 2 km), reprojected to UTM 38N
    box = (45.10, 1.85, 45.55, 2.25)                                                          # lon/lat box that covers the frame
    run([tool('ogr2ogr'), '-f', 'GPKG', str(td / 'roads.gpkg'), str(ROADS), 'roads_lines', '-spat', *map(str, box), '-t_srs', 'EPSG:32638', '-nln', 'roads', '-select', 'highway'])
    clip = ['-clipsrc', str(X0 - 2000), str(Y0 - 2000), str(X1 + 2000), str(Y1 + 2000)]
    classes = {}
    for key, vals in (('main', MAIN), ('street', STREET)):
        where = 'highway IN (' + ','.join(f"'{v}'" for v in vals) + ')'
        run([tool('ogr2ogr'), '-f', 'CSV', str(td / f'{key}.csv'), str(td / 'roads.gpkg'), 'roads', '-where', where, '-lco', 'GEOMETRY=AS_WKT', *clip])
        classes[key] = lines_of(td / f'{key}.csv')
    main_xy, main_cls, n_main = classes['main']
    street_xy, street_cls, n_street = classes['street']
    assert n_main > 100, n_main
    # rasterise the main roads (5 m, ENVI) and measure the distance to the nearest road cell
    where = 'highway IN (' + ','.join(f"'{v}'" for v in MAIN) + ')'
    run([tool('gdal_rasterize'), '-q', '-of', 'GTiff', '-ot', 'Byte', '-init', '0', '-burn', '1', '-where', where, '-te', str(X0), str(Y0), str(X1), str(Y1), '-tr', str(CELL), str(CELL), str(td / 'roads.gpkg'), str(td / 'roads.tif')])
    run([tool('gdal_proximity.py'), '-q', str(td / 'roads.tif'), str(td / 'prox.tif'), '-of', 'GTiff', '-distunits', 'GEO', '-maxdist', '250', '-nodata', '9999', '-values', '1', '-ot', 'Float32'])
    run([tool('gdal_translate'), '-q', '-of', 'ENVI', str(td / 'prox.tif'), str(td / 'prox.bin')])
    read_envi(td / 'prox.bin')
    dist = np.fromfile(td / 'prox.bin', dtype='<f4').reshape(NY, NX)                           # row 0 = the northern edge (gdal writes north-up)
    road_cells = int((dist == 0).sum())
band = np.zeros((NY, NX), np.uint8)
for k, d in reversed(list(enumerate(BANDS))):
    band[dist <= d] = k + 1                                                                    # 1 = within 25 m ... 4 = within 200 m (written from far to near so the nearest band wins)
assert (band[dist > 200] == 0).all()
cell_km2 = CELL * CELL / 1e6
band_km2 = [float((band == k).sum()) * cell_km2 for k in range(1, 5)]

# buildings
with gzip.open(FOOT, 'rt', encoding='utf-8') as fh:
    gj = json.load(fh)
assert len(gj['features']) == N_EXPECTED
cx = np.zeros(N_EXPECTED); cy = np.zeros(N_EXPECTED)
for i, f in enumerate(gj['features']):
    g = f['geometry']
    r = np.asarray((g['coordinates'] if g['type'] == 'Polygon' else g['coordinates'][0])[0], float)
    cx[i], cy[i] = (r[:, 0].min() + r[:, 0].max()) / 2, (r[:, 1].min() + r[:, 1].max()) / 2
del gj
inside = (cx >= X0) & (cx < X1) & (cy >= Y0) & (cy < Y1)
col = ((cx[inside] - X0) // CELL).astype(int); row = ((Y1 - cy[inside]) // CELL).astype(int)      # row 0 = north
b = band[row, col]
n_in = int(inside.sum())
counts = [int((b == k).sum()) for k in range(0, 5)]                                            # 0 = farther than 200 m
within = [sum(counts[1:k + 1]) for k in range(1, 5)]                                           # cumulative within 25, 50, 100, 200 m
DC = 100.0
dens, _, _ = np.histogram2d(cy[inside], cx[inside], bins=[np.arange(Y0, Y1 + DC, DC), np.arange(X0, X1 + DC, DC)])
dens = dens[::-1].astype(np.int32)                                                             # row 0 = north
log = {'inputs_sha256': {'footprints': FOOT_SHA, 'roads': ROADS_SHA},
       'frame': {'x_m': [X0, X1], 'y_m': [Y0, Y1], 'cell_m': CELL, 'size': [NX, NY], 'crs': 'EPSG:32638'},
       'main_road_lines_in_frame_plus_2km': n_main, 'main_road_classes': {k: main_cls.count(k) for k in sorted(set(main_cls))},
       'street_lines_in_frame_plus_2km': n_street, 'street_classes': {k: street_cls.count(k) for k in sorted(set(street_cls))},
       'road_cells_5m': road_cells, 'band_limits_m': BANDS, 'band_area_km2': [round(a, 3) for a in band_km2],
       'footprints_total': N_EXPECTED, 'footprints_in_frame': n_in, 'footprints_outside_frame': N_EXPECTED - n_in,
       'footprints_by_band_in_frame': {'beyond_200m': counts[0], 'within_25m_only': counts[1], '25_to_50m': counts[2], '50_to_100m': counts[3], '100_to_200m': counts[4]},
       'footprints_within_m': {str(int(d)): w for d, w in zip(BANDS, within)},
       'share_of_frame_footprints_within_pct': {str(int(d)): round(100 * w / n_in, 2) for d, w in zip(BANDS, within)}}
np.savez_compressed(DATA / 'grid.npz', band=band, dens=dens, main_xy=main_xy, street_xy=street_xy, frame=np.array([X0, X1, Y0, Y1, CELL]))
(DATA / 'prepare_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps({k: log[k] for k in ('main_road_classes', 'street_classes', 'band_area_km2', 'footprints_in_frame', 'footprints_outside_frame', 'footprints_by_band_in_frame', 'share_of_frame_footprints_within_pct')}, indent=1))
