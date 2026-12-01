"""Day 12 (Power) | Wind power in East Africa: Global Wind Atlas mean wind power density at 100 m for ten countries on one 500 m equal-area grid, with Natural Earth shapes.

Run from anywhere:   python -I prepare_data.py        (-I: the downloaded files are untrusted data, so Python ignores the current directory)

Inputs (read only, SHA-256 asserted)
  downloads/global_wind_atlas/<ISO3>/<ISO3>_power-density_100m.tif   nine country files (DJI, RWA, BDI, ERI, UGA, SSD, KEN, TZA, ETH) fetched on 2026-11-12 from globalwindatlas.info
  ../Wind_Power_Package/downloads/global_wind_atlas/SOM_power-density_100m.tif   the Somalia file of the national map, read by path
      all ten: mean power density at 100 m above ground, W/m2, EPSG:4326, 0.0025 degree cells on one common global lattice, Float32, NaN = no data.
      They are served from a folder named country_tifs_v4 and dated 12 and 13 June 2025; Global Wind Atlas 4.0 was released on 18 June 2025, so they are taken to be version 4.0.
  downloads/natural_earth/*/ne_10m_*.zip   Natural Earth 1:10m (read straight from the zip): admin_0_countries 5.1.1, admin_0_boundary_lines_land 5.1.0, lakes 5.0.0, populated_places_simple 5.1.2
Tools: gdalbuildvrt, gdalwarp, ogr2ogr, gdal_rasterize, gdal_translate from the GDAL command-line tools on PATH (GDAL 3.13.1 was used), numpy. No network.

Which countries
  "East Africa" here is the Horn and the core of the East African Community: Eritrea, Djibouti, Ethiopia, Somalia, South Sudan, Kenya, Uganda, Rwanda, Burundi and Tanzania.
  Natural Earth draws Somaliland as a unit of its own, so the region is eleven Natural Earth units; the Atlas's Somalia file covers both. Natural Earth's own "Eastern Africa" label (the UN list)
  would add Malawi, Mozambique, Zambia, Zimbabwe, Madagascar and the island states; Sudan and the DR Congo are in neither list. Change REGION and WIND to map another set.

Method
  grid     Lambert azimuthal equal-area centred on 3 N, 37.5 E, 500 m cells, a window of 3,705 km by 3,480 km (7,410 x 6,960 cells) that leaves room for the neighbours and the sea.
  wind     the ten Atlas files are joined as one mosaic (they share one lattice, so nothing is resampled at that step) and warped to the grid by cell averaging.
  shapes   Natural Earth countries are clipped to 15-65 E, 20 S-26 N, projected and burned onto the grid by cell centre: 1..11 for the region's units, 100 for other land, then 200 for Natural Earth lakes.
           "Land" in every statistic is a region cell that is not a lake. Wind is kept only on that land.
  lines    coast = outline of all countries joined together; boundary lines with Natural Earth's own class (international, disputed, indefinite); lake shores; twelve cities for orientation.

Writes data/grid.npz (pd as float32 with NaN outside the region's land, unit as uint8, the frame, the line work and the cities) and data/prepare_log.json.
"""
import csv, hashlib, json, re, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DL = ROOT / 'downloads'
GWA, NE = DL / 'global_wind_atlas', DL / 'natural_earth'
SOM = ROOT.parent / 'Wind_Power_Package' / 'downloads' / 'global_wind_atlas' / 'SOM_power-density_100m.tif'
WIND = {'SOM': (SOM, 'ca82f6a528b5cf13e7fb53bd93029432ca1e610a68231f0df070efafd7d0962b')}
WIND_SHA = {'DJI': 'd6e3a88590e9c2e1e2b4726de8fd95165f44a28881bdb990173a791c4b35e093', 'RWA': '06a8791fa9ba8f1497edbc09059c0c92289db9be50629ccf134c8fde452b45bb', 'BDI': 'c88712cefa9dd6bee338cc130c86d40d3df0f4b7cdded4c82ca45c9abc7b2d0d', 'ERI': '1ae862d7c2829e39251c8b741e592a5e637275db8b50bdd934a4bb0ada2d74c4', 'UGA': 'd052ce7169f23012fa0d6b14b1015b60b2b931345a20fa0c792c7db07304d975', 'SSD': 'a5c7d179651411b094daa50e966bf466a765970020f9f8c1f148badbba103a15', 'KEN': 'cec89b250c71bb8597188b247cb8ba23f714f73cf1a441fe6b6e5cb2fc6f8cf9', 'TZA': '8e040b1f669abac42f97cc73b70d0e506cdbf3fb9751f7a074fd268f1eaeba31', 'ETH': 'a80d61dcc0dc9032f49668e88cc1d304256b94165363e94aef66315283f66dec'}
for c, h in WIND_SHA.items():
    WIND[c] = (GWA / c / f'{c}_power-density_100m.tif', h)
NEZ = {'countries': (NE / 'admin_0_countries' / 'ne_10m_admin_0_countries.zip', 'ce1ac7036499a0edd641fbc093cd209a98f96a49d2eca8480aaacad35138a7f6'),
       'borders': (NE / 'admin_0_boundary_lines_land' / 'ne_10m_admin_0_boundary_lines_land.zip', '16ead035f539c8b6c23650c5845d86ad3556553e7456bdf9b4730210f26aacbe'),
       'lakes': (NE / 'lakes' / 'ne_10m_lakes.zip', '0803a06f9c3cb4671d89b68c48b142aad9366ba40f665245e12a913fbc61722a'),
       'places': (NE / 'populated_places_simple' / 'ne_10m_populated_places_simple.zip', '2963ee08f7743f13f37d5243acd77a2f7a510e26a36c7e04b920f1b381f2b251')}
REGION = [('ERI', 'Eritrea'), ('DJI', 'Djibouti'), ('ETH', 'Ethiopia'), ('SOL', 'Somaliland'), ('SOM', 'Somalia'), ('SDS', 'South Sudan'), ('KEN', 'Kenya'), ('UGA', 'Uganda'),
          ('RWA', 'Rwanda'), ('BDI', 'Burundi'), ('TZA', 'Tanzania')]                                # Natural Earth ADM0_A3 and the name used in the tables; unit number = position + 1
CITIES = ['Asmara', 'Djibouti', 'Addis Ababa', 'Hargeisa', 'Mogadishu', 'Juba', 'Kampala', 'Nairobi', 'Kigali', 'Bujumbura', 'Dodoma', 'Dar es Salaam']
DATA = ROOT / 'data'
DATA.mkdir(exist_ok=True)
PROJ = '+proj=laea +lat_0=3 +lon_0=37.5 +datum=WGS84 +units=m'
X0, X1, Y0, Y1, CELL = -1622000.0, 2083000.0, -1725000.0, 1755000.0, 500.0
NX, NY = int(round((X1 - X0) / CELL)), int(round((Y1 - Y0) / CELL))
BBOX = ('15', '-20', '65', '26')                                                                   # lon/lat box that contains the whole window; shapes are clipped to it before projecting
TE = (str(X0), str(Y0), str(X1), str(Y1))
env = {'GDAL_PAM_ENABLED': 'NO', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin', 'OGR_SQLITE_CACHE': '512'}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for name, (p, h) in {**WIND, **NEZ}.items():
    assert sha(p) == h, f'{p.name} is not the file this package was built from'
vz = lambda key, shp: f'/vsizip/{NEZ[key][0]}/{shp}'


def tool(n):
    p = shutil.which(n, path=env['PATH'])
    assert p, f'{n} (GDAL command-line tools) is needed'
    return p


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, **kw)
    assert r.returncode == 0, (cmd[:3], r.stderr[:600])
    return r


def envi(path, dtype):
    hdr = Path(str(path) + '.hdr')
    if not hdr.exists():
        hdr = Path(str(path).rsplit('.', 1)[0] + '.hdr')
    h = {a.strip(): b.strip() for a, b in (l.split('=', 1) for l in hdr.read_text().splitlines() if '=' in l)}
    assert int(h['samples']) == NX and int(h['lines']) == NY, h
    return np.fromfile(path, dtype=dtype).reshape(NY, NX)                                          # row 0 = the northern edge


def wkt_lines(path, keep=()):
    """Every ring or line of a CSV written by ogr2ogr with GEOMETRY=AS_WKT, as arrays of x, y; plus the kept attribute columns of its feature."""
    csv.field_size_limit(10 ** 9)
    out = []
    with open(path, newline='', encoding='utf-8') as fh:
        rd = csv.reader(fh); head = next(rd); iw = head.index('WKT') if 'WKT' in head else 0
        for row in rd:
            att = tuple(row[head.index(k)] for k in keep)
            for part in re.findall(r'\(([^()]+)\)', row[iw]):
                a = np.array([[float(v) for v in pt.split()[:2]] for pt in part.split(',')], dtype=np.float64)
                if len(a) >= 2:
                    out.append((a, att))
    return out


def pack(lines):
    xy = np.concatenate([a for a, _ in lines]).astype(np.float32) if lines else np.zeros((0, 2), np.float32)
    off = np.concatenate([[0], np.cumsum([len(a) for a, _ in lines])]).astype(np.int64)
    return xy, off


with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    # ---- wind: one mosaic of the ten country files, then averaged onto the 500 m grid
    run([tool('gdalbuildvrt'), '-q', '-srcnodata', 'nan', '-vrtnodata', 'nan', str(td / 'wind.vrt')] + [str(WIND[c][0]) for c in sorted(WIND)])
    run([tool('gdalwarp'), '-q', '-overwrite', '-t_srs', PROJ, '-te', *TE, '-tr', str(CELL), str(CELL), '-r', 'average', '-ot', 'Float32', '-srcnodata', 'nan', '-dstnodata', 'nan',
         '-wm', '2000', '-of', 'ENVI', str(td / 'wind.vrt'), str(td / 'pd.bin')])
    pd = envi(td / 'pd.bin', '<f4').copy()
    # ---- shapes: countries clipped in longitude and latitude, projected with a unit number, burned by cell centre; lakes on top
    run([tool('ogr2ogr'), '-q', '-f', 'GPKG', str(td / 'c_ll.gpkg'), vz('countries', 'ne_10m_admin_0_countries.shp'), '-clipsrc', *BBOX, '-select', 'ADM0_A3,ADMIN', '-nln', 'countries', '-nlt', 'PROMOTE_TO_MULTI'])
    case = ' '.join(f"WHEN '{a}' THEN {i + 1}" for i, (a, _) in enumerate(REGION))
    run([tool('ogr2ogr'), '-q', '-f', 'GPKG', str(td / 'c.gpkg'), str(td / 'c_ll.gpkg'), '-t_srs', PROJ, '-nln', 'countries', '-nlt', 'PROMOTE_TO_MULTI', '-dialect', 'SQLITE',
         '-sql', f'SELECT geom, ADM0_A3, CAST(CASE ADM0_A3 {case} ELSE 100 END AS INTEGER) AS idx FROM countries'])
    run([tool('gdal_rasterize'), '-q', '-l', 'countries', '-a', 'idx', '-init', '0', '-ot', 'Byte', '-te', *TE, '-tr', str(CELL), str(CELL), '-of', 'GTiff', '-co', 'COMPRESS=DEFLATE', str(td / 'c.gpkg'), str(td / 'unit.tif')])
    run([tool('ogr2ogr'), '-q', '-f', 'GPKG', str(td / 'l.gpkg'), vz('lakes', 'ne_10m_lakes.shp'), '-clipsrc', *BBOX, '-t_srs', PROJ, '-select', 'name,featurecla,scalerank', '-nln', 'lakes', '-nlt', 'PROMOTE_TO_MULTI'])
    run([tool('gdal_rasterize'), '-q', '-l', 'lakes', '-burn', '200', str(td / 'l.gpkg'), str(td / 'unit.tif')])
    run([tool('gdal_translate'), '-q', '-of', 'ENVI', str(td / 'unit.tif'), str(td / 'unit.bin')])
    unit = envi(td / 'unit.bin', np.uint8).copy()
    # ---- line work in map coordinates, clipped to the window
    run([tool('ogr2ogr'), '-q', '-f', 'CSV', str(td / 'coast.csv'), str(td / 'c.gpkg'), '-dialect', 'SQLITE', '-sql', 'SELECT ST_Boundary(ST_Union(geom)) AS geom FROM countries', '-clipdst', *TE, '-lco', 'GEOMETRY=AS_WKT'])
    run([tool('ogr2ogr'), '-q', '-f', 'CSV', str(td / 'borders.csv'), vz('borders', 'ne_10m_admin_0_boundary_lines_land.shp'), '-clipsrc', *BBOX, '-t_srs', PROJ, '-clipdst', *TE,
         '-select', 'FEATURECLA,ADM0_A3_L,ADM0_A3_R', '-lco', 'GEOMETRY=AS_WKT'])
    run([tool('ogr2ogr'), '-q', '-f', 'CSV', str(td / 'lakes.csv'), str(td / 'l.gpkg'), '-clipdst', *TE, '-lco', 'GEOMETRY=AS_WKT'])
    names = ', '.join(f"'{c}'" for c in CITIES)
    run([tool('ogr2ogr'), '-q', '-f', 'CSV', str(td / 'cities.csv'), vz('places', 'ne_10m_populated_places_simple.shp'), '-where', f'name IN ({names})', '-t_srs', PROJ, '-select', 'name,adm0_a3,featurecla', '-lco', 'GEOMETRY=AS_XY'])
    coast = wkt_lines(td / 'coast.csv')
    borders = wkt_lines(td / 'borders.csv', keep=('FEATURECLA', 'ADM0_A3_L', 'ADM0_A3_R'))
    lakes = wkt_lines(td / 'lakes.csv', keep=('name',))
    with open(td / 'cities.csv', newline='', encoding='utf-8') as fh:
        cities = {r['name']: (float(r['X']), float(r['Y']), r['adm0_a3'], r['featurecla']) for r in csv.DictReader(fh)}
assert sorted(cities) == sorted(CITIES), sorted(cities)
classes = sorted({att[0] for _, att in borders})
KNOWN = {'International boundary (verify)': 0, 'Disputed (please verify)': 1, 'Indefinite (please verify)': 2}
assert set(classes) <= set(KNOWN), classes                                                           # a class this script does not know how to draw must stop it
bcode = np.array([KNOWN[att[0]] for _, att in borders], np.uint8)
RSET = {a for a, _ in REGION}
bregion = np.array([1 if (att[1] in RSET or att[2] in RSET) else 0 for _, att in borders], np.uint8)          # 1 = the line touches one of the region's units
special = sorted({f'{att[0]}: {att[1]}-{att[2]}' for _, att in borders if KNOWN[att[0]]})

# ---- wind only on the region's land; statistics
cell_km2 = CELL * CELL / 1e6
region = (unit >= 1) & (unit <= len(REGION))
ok = region & np.isfinite(pd)
no_value = region & ~np.isfinite(pd)
lake_in_window = int((unit == 200).sum())
pd[~ok] = np.nan
TH = [100, 200, 300, 400, 600, 800]
def stats(v):
    return {'land_km2_with_wind_value': round(float(v.size) * cell_km2, 1), 'median_w_m2': round(float(np.median(v)), 1), 'p10_w_m2': round(float(np.percentile(v, 10)), 1), 'p90_w_m2': round(float(np.percentile(v, 90)), 1),
            'mean_w_m2': round(float(v.mean()), 1), 'class_shares_pct': [round(100 * float(c) / v.size, 2) for c in np.bincount(np.digitize(v, TH), minlength=7)],
            'share_at_or_above_300_pct': round(100 * float((v >= 300).mean()), 2)}
units = {}
for i, (a3, name) in enumerate(REGION):
    m = unit == i + 1
    units[name] = {'natural_earth_adm0_a3': a3, 'land_km2': round(float(m.sum()) * cell_km2, 1), 'land_km2_without_wind_value': round(float((m & no_value).sum()) * cell_km2, 1), **stats(pd[m & ok])}
log = {'inputs_sha256': {**{p.name: h for p, h in WIND.values()}, **{p.name: h for p, h in NEZ.values()}}, 'projection': PROJ,
       'grid': {'x_m': [X0, X1], 'y_m': [Y0, Y1], 'cell_m': CELL, 'size': [NX, NY]}, 'clip_box_lon_lat': [float(v) for v in BBOX],
       'region_land_km2': round(float(region.sum()) * cell_km2, 1), 'region_land_km2_without_wind_value': round(float(no_value.sum()) * cell_km2, 1),
       'lake_km2_in_window': round(lake_in_window * cell_km2, 1), 'other_land_km2_in_window': round(float((unit == 100).sum()) * cell_km2, 1),
       'region': stats(pd[ok]), 'thresholds_w_m2': TH, 'units': units,
       'boundary_classes_in_window': {c: int((bcode == KNOWN[c]).sum()) for c in classes}, 'boundaries_not_plain_international': special,
       'line_counts': {'coast': len(coast), 'borders': len(borders), 'lake_shores': len(lakes)}, 'cities': {k: {'x_m': round(v[0], 1), 'y_m': round(v[1], 1), 'adm0_a3': v[2], 'natural_earth_class': v[3]} for k, v in cities.items()}}
cxy, coff = pack(coast); bxy, boff = pack(borders); lxy, loff = pack(lakes)
np.savez_compressed(DATA / 'grid.npz', pd=pd, unit=unit, frame=np.array([X0, X1, Y0, Y1, CELL]), coast_xy=cxy, coast_off=coff, border_xy=bxy, border_off=boff, border_class=bcode, border_region=bregion,
                    lake_xy=lxy, lake_off=loff, city_names=np.array(CITIES), city_xy=np.array([cities[c][:2] for c in CITIES], dtype=np.float64))
(DATA / 'prepare_log.json').write_text(json.dumps(log, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print(json.dumps({k: log[k] for k in ('grid', 'region_land_km2', 'region_land_km2_without_wind_value', 'lake_km2_in_window', 'region', 'boundary_classes_in_window', 'boundaries_not_plain_international', 'line_counts')}, indent=1))
for name, u in units.items():
    print(f"{name:12s} land {u['land_km2']:>11,.0f} km2  no value {u['land_km2_without_wind_value']:>7,.1f}  median {u['median_w_m2']:>6.0f}  p10 {u['p10_w_m2']:>5.0f}  p90 {u['p90_w_m2']:>6.0f}  >=300: {u['share_at_or_above_300_pct']:>5.1f}%")
