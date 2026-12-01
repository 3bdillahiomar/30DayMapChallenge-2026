"""Day 15 (Inside out) | The sea floor off the Horn of Africa: Natural Earth depth bands on one 500 m equal-area grid, with the land left blank.

Run from anywhere:   python -I prepare_data.py        (-I: the downloaded files are untrusted data, so Python ignores the current directory)

Inputs (read only, SHA-256 asserted, read straight from the zips)
  downloads/natural_earth/bathymetry_all/ne_10m_bathymetry_all.zip                Natural Earth 1:10m bathymetry 4.1.0: twelve layers of nested polygons, one for each depth (0, 200, 1,000,
      2,000 ... 10,000 m), each covering the sea that is at least that deep. Natural Earth says they were "created from SRTM Plus", that the 200 m layer "is buffered slightly around all
      coastlines to avoid coastline overlaps", and that the lines near islands, seamounts and steep slopes "received considerable manual generalization". So these are drawn bands, not soundings.
  downloads/natural_earth/geography_marine_polys/ne_10m_geography_marine_polys.zip   Natural Earth 1:10m marine areas 5.1.0: used only for the names of the seas
  ../../12_power/East_Africa_Wind_Package/downloads/natural_earth/admin_0_countries/ne_10m_admin_0_countries.zip   Natural Earth countries 5.1.1 (downloaded for Day 12): used only for the coastline
Tools: ogr2ogr, gdal_rasterize, gdal_translate, gdaltransform from the GDAL command-line tools on PATH (GDAL 3.13.1 was used), numpy. No network.

Method
  grid     Lambert azimuthal equal-area centred on 49.5 E, 6 N, 500 m cells, a window of 2,560 km by 2,404.5 km (5,120 x 4,809 cells): the page window's proportions.
  depth    the layers that reach the window (0 to 5,000 m; nothing here is 6,000 m deep in this data) are clipped to a longitude-latitude box, projected, and burned onto the grid by cell centre
           in order of depth, so every cell ends with the number of the deepest layer that covers it: 0 = not sea (land), 1 = 0 to 200 m, 2 = 200 to 1,000 m ... 7 = 5,000 m and deeper.
  coast    the outline of all countries joined together, as a line. It is only drawn; land is whatever the depth layers do not cover.
  names    three sea names are placed at points typed by hand; each point is checked to lie inside the Natural Earth marine area of that name.

Writes data/grid.npz (depth class as uint8, the frame, the coast line, the name points) and data/prepare_log.json.
"""
import csv, hashlib, json, re, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
NE = ROOT / 'downloads' / 'natural_earth'
INPUTS = {'bathymetry': (NE / 'bathymetry_all' / 'ne_10m_bathymetry_all.zip', '9c5ea31402e5eb322a49f56136bfdc2732ab4e60c85720a4f83606f08088e5c2'),
          'marine': (NE / 'geography_marine_polys' / 'ne_10m_geography_marine_polys.zip', 'a2d3395904c41e718e02c3ec5bc988712164c524c236fad32d95d282ca303b2a'),
          'countries': (ROOT.parents[1] / '12_power' / 'East_Africa_Wind_Package' / 'downloads' / 'natural_earth' / 'admin_0_countries' / 'ne_10m_admin_0_countries.zip',
                        'ce1ac7036499a0edd641fbc093cd209a98f96a49d2eca8480aaacad35138a7f6')}
LAYERS = [('L_0', 0), ('K_200', 200), ('J_1000', 1000), ('I_2000', 2000), ('H_3000', 3000), ('G_4000', 4000), ('F_5000', 5000)]   # class number = position + 1
DEEPER = [('E_6000', 6000)]                                                                         # must have nothing in the window
NAMES = {'Gulf of Aden': (47.6, 12.7), 'Arabian Sea': (58.2, 13.2), 'INDIAN OCEAN': (55.5, -0.8)}   # Natural Earth name -> a point typed by hand (lon, lat) where the label goes
DATA = ROOT / 'data'
DATA.mkdir(exist_ok=True)
PROJ = '+proj=laea +lat_0=6 +lon_0=49.5 +datum=WGS84 +units=m'
CELL, NX, NY = 500.0, 5120, 4809
X0, Y0 = -NX * CELL / 2, -NY * CELL / 2; X1, Y1 = X0 + NX * CELL, Y0 + NY * CELL
BOX = ('30', '-14', '70', '26')                                                                     # lon/lat box that contains the whole window; shapes are clipped to it before projecting
TE = (str(X0), str(Y0), str(X1), str(Y1))
env = {'GDAL_PAM_ENABLED': 'NO', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin', 'OGR_SQLITE_CACHE': '512'}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for name, (p, h) in INPUTS.items():
    assert sha(p) == h, f'{p.name} is not the file this package was built from'
vz = lambda key, shp: f'/vsizip/{INPUTS[key][0]}/{shp}'
csv.field_size_limit(10 ** 9)


def tool(n):
    p = shutil.which(n, path=env['PATH'])
    assert p, f'{n} (GDAL command-line tools) is needed'
    return p


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, **kw)
    assert r.returncode == 0, (cmd[:3], r.stderr[:600])
    return r


def count(src, layer=None, where=None, spat=None):
    cmd = [tool('ogrinfo'), '-ro', '-so', '-al', src]
    if where: cmd += ['-where', where]
    if spat: cmd += ['-spat', *spat]
    return int(re.search(r'Feature Count: (\d+)', run(cmd).stdout)[1])


with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    # the lon/lat corners of the window, to make sure the clip box contains it and for the "nothing deeper" check
    cs = run([tool('gdaltransform'), '-s_srs', PROJ, '-t_srs', '+proj=longlat +datum=WGS84'], input='\n'.join(f'{x} {y}' for x in (X0, 0.0, X1) for y in (Y0, 0.0, Y1)) + '\n').stdout.strip().splitlines()
    ll = np.array([[float(v) for v in l.split()[:2]] for l in cs])
    assert ll[:, 0].min() > float(BOX[0]) + 1 and ll[:, 0].max() < float(BOX[2]) - 1 and ll[:, 1].min() > float(BOX[1]) + 1 and ll[:, 1].max() < float(BOX[3]) - 1, ll
    first = True; feats = {}
    for i, (lay, depth) in enumerate(LAYERS):
        g = td / f'{lay}.gpkg'
        run([tool('ogr2ogr'), '-q', '-f', 'GPKG', str(g), vz('bathymetry', f'ne_10m_bathymetry_{lay}.shp'), '-clipsrc', *BOX, '-t_srs', PROJ, '-select', 'depth', '-nln', 'b', '-nlt', 'PROMOTE_TO_MULTI'])
        feats[lay] = count(str(g))
        if first:
            run([tool('gdal_rasterize'), '-q', '-l', 'b', '-burn', str(i + 1), '-init', '0', '-ot', 'Byte', '-te', *TE, '-tr', str(CELL), str(CELL), '-of', 'GTiff', '-co', 'COMPRESS=DEFLATE', str(g), str(td / 'd.tif')]); first = False
        else:
            run([tool('gdal_rasterize'), '-q', '-l', 'b', '-burn', str(i + 1), str(g), str(td / 'd.tif')])
        # each layer on its own as well, to check afterwards that the layers really are nested
        run([tool('gdal_rasterize'), '-q', '-l', 'b', '-burn', '1', '-init', '0', '-ot', 'Byte', '-te', *TE, '-tr', str(CELL), str(CELL), '-of', 'ENVI', str(g), str(td / f'{lay}.bin')])
    for lay, depth in DEEPER:
        g = td / f'{lay}.gpkg'
        run([tool('ogr2ogr'), '-q', '-f', 'GPKG', str(g), vz('bathymetry', f'ne_10m_bathymetry_{lay}.shp'), '-clipsrc', *BOX, '-t_srs', PROJ, '-clipdst', *TE, '-select', 'depth', '-nln', 'b', '-nlt', 'PROMOTE_TO_MULTI'])
        feats[lay] = count(str(g)); assert feats[lay] == 0, f'{lay} reaches the window: add it to LAYERS'
    run([tool('gdal_translate'), '-q', '-of', 'ENVI', str(td / 'd.tif'), str(td / 'd.bin')])
    depth_class = np.fromfile(td / 'd.bin', np.uint8).reshape(NY, NX).copy()                        # row 0 = the northern edge
    single = {lay: np.fromfile(td / f'{lay}.bin', np.uint8).reshape(NY, NX).astype(bool) for lay, _ in LAYERS}
    # coast: outline of all countries joined, and the same countries burned as "land" for the consistency check
    run([tool('ogr2ogr'), '-q', '-f', 'GPKG', str(td / 'c.gpkg'), vz('countries', 'ne_10m_admin_0_countries.shp'), '-clipsrc', *BOX, '-t_srs', PROJ, '-select', 'ADM0_A3', '-nln', 'countries', '-nlt', 'PROMOTE_TO_MULTI'])
    run([tool('ogr2ogr'), '-q', '-f', 'CSV', str(td / 'coast.csv'), str(td / 'c.gpkg'), '-dialect', 'SQLITE', '-sql', 'SELECT ST_Boundary(ST_Union(geom)) AS geom FROM countries', '-clipdst', *TE, '-lco', 'GEOMETRY=AS_WKT'])
    run([tool('gdal_rasterize'), '-q', '-l', 'countries', '-burn', '1', '-init', '0', '-ot', 'Byte', '-te', *TE, '-tr', str(CELL), str(CELL), '-of', 'ENVI', str(td / 'c.gpkg'), str(td / 'land.bin')])
    land = np.fromfile(td / 'land.bin', np.uint8).reshape(NY, NX).astype(bool)
    coast = []
    with open(td / 'coast.csv', newline='', encoding='utf-8') as fh:
        rd = csv.reader(fh); next(rd)
        for row in rd:
            for part in re.findall(r'\(([^()]+)\)', row[0]):
                a = np.array([[float(v) for v in pt.split()[:2]] for pt in part.split(',')], dtype=np.float64)
                if len(a) >= 2:
                    coast.append(a)
    # names: each typed point must lie inside the Natural Earth marine area of that name
    pts = {}
    for name, (lon, lat) in NAMES.items():
        n_in = count(vz('marine', 'ne_10m_geography_marine_polys.shp'), where=f"name = '{name}'", spat=(str(lon - 1e-6), str(lat - 1e-6), str(lon + 1e-6), str(lat + 1e-6)))
        assert n_in == 1, f'the point typed for {name} is not inside the Natural Earth area of that name'
        x, y = (float(v) for v in run([tool('gdaltransform'), '-s_srs', '+proj=longlat +datum=WGS84', '-t_srs', PROJ], input=f'{lon} {lat}\n').stdout.split()[:2])
        assert X0 < x < X1 and Y0 < y < Y1
        pts[name] = (x, y)

sea = depth_class > 0
nest_bad = {LAYERS[i + 1][0]: int((single[LAYERS[i + 1][0]] & ~single[LAYERS[i][0]]).sum()) for i in range(len(LAYERS) - 1)}      # cells of a deeper layer that the next shallower layer does not cover
cell_km2 = CELL * CELL / 1e6
labels = ['0 to 200', '200 to 1,000', '1,000 to 2,000', '2,000 to 3,000', '3,000 to 4,000', '4,000 to 5,000', '5,000 and deeper']
cnt = np.bincount(depth_class.ravel(), minlength=8)
cls_at = {n: int(depth_class[int((Y1 - y) // CELL), int((x - X0) // CELL)]) for n, (x, y) in pts.items()}
log = {'inputs_sha256': {p.name: h for p, h in INPUTS.values()}, 'projection': PROJ, 'grid': {'x_m': [X0, X1], 'y_m': [Y0, Y1], 'cell_m': CELL, 'size': [NX, NY]}, 'clip_box_lon_lat': [float(v) for v in BOX],
       'window_corners_and_middles_lon_lat': [[round(float(a), 2), round(float(b), 2)] for a, b in ll], 'features_in_the_clip_box': feats,
       'window_km2': round(NX * NY * cell_km2, 1), 'sea_km2': round(float(sea.sum()) * cell_km2, 1), 'not_sea_km2': round(float((~sea).sum()) * cell_km2, 1),
       'classes': {labels[k - 1]: {'km2': round(float(cnt[k]) * cell_km2, 1), 'share_of_sea_pct': round(100 * float(cnt[k]) / float(sea.sum()), 2)} for k in range(1, 8)},
       'nesting_cells_of_a_deeper_layer_outside_the_next_shallower': nest_bad,
       'coast_check_cells': {'sea_in_depth_layers_and_land_in_countries': int((sea & land).sum()), 'neither_sea_nor_land': int((~sea & ~land).sum()), 'km2_both': round(float((sea & land).sum()) * cell_km2, 1),
                             'km2_neither': round(float((~sea & ~land).sum()) * cell_km2, 1)},
       'names': {n: {'typed_lon_lat': list(NAMES[n]), 'x_m': round(x, 1), 'y_m': round(y, 1), 'inside_the_natural_earth_area_of_that_name': True, 'depth_class_under_the_point': cls_at[n]} for n, (x, y) in pts.items()},
       'coast_lines': len(coast)}
cxy = np.concatenate(coast).astype(np.float32); coff = np.concatenate([[0], np.cumsum([len(a) for a in coast])]).astype(np.int64)
np.savez_compressed(DATA / 'grid.npz', depth_class=depth_class, frame=np.array([X0, X1, Y0, Y1, CELL]), coast_xy=cxy, coast_off=coff, name_text=np.array(list(pts)), name_xy=np.array([pts[n] for n in pts], dtype=np.float64))
(DATA / 'prepare_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps(log, indent=1))
