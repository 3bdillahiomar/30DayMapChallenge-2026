"""#30DayMapChallenge 2026 | Day 27: New tool | The climb from the sea to Hargeisa, made in QGIS 4. Step 2: the terrain, with QGIS 4.0.3's own algorithms, run headless with qgis_process.   python3 -I process_terrain.py   (QGIS 4 app, no network)

Frame (EPSG:32638, WGS 84 / UTM zone 38N, metres): E 345,000 to 585,000, N 1,000,000 to 1,210,000 (240 x 210 km), the sea of the Gulf of Aden in the north, Hargeisa at the lower left, Berbera at the upper right, Burco at the lower right.
Reads downloads/copernicus_dem/tiles.csv and the six Copernicus GLO-30 tiles it lists (SHA-256 asserted), the OSM roads of the HOT export (../../../hotosm_som_roads_osm_shp next to the series folder, snapshot of 2026-06-22, read only) and Natural Earth 1:10m populated places (copy of Day 22's file).
QGIS algorithms used (every call is written to data/process_log.json with its parameters):
  gdal:buildvirtualraster  the six tiles as one raster;        gdal:warpreproject  to EPSG:32638 at 30 m, bilinear, Float32;       gdal:rastercalculator  sea = every cell at or under 0.5 m is NoData (the Copernicus model holds the sea at 0);
  gdal:hillshade  multidirectional shading, Horn's formula, z factor 1.5;        gdal:contour  a line every 100 m;       native:extractbyexpression, native:reprojectlayer, native:extractbyextent  the trunk and primary roads of OSM in the frame.
Also written: the three places (Hargeisa, Berbera, Burco: Natural Earth's own names and points; Natural Earth lists them under the code SOL) from Natural Earth, with their positions in EPSG:32638 (ogr2ogr, GDAL command-line tool).
Writes data/dem_land_utm38n_30m.tif, data/hillshade_multidirectional.tif, data/contours_100m.gpkg, data/roads_main.gpkg, data/places.gpkg, data/process_log.json.
"""
import csv, hashlib, json, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from qgis_env import run_algorithm, qgis_version, ENV

ROOT = Path(__file__).resolve().parent
DATA, DL = ROOT / 'data', ROOT / 'downloads'
EXTENT = '345000,585000,1000000,1210000'; CRS = 'EPSG:32638'
ROADS = ROOT.parents[2] / 'hotosm_som_roads_osm_shp' / 'roads_lines.shp'                 # the HOT export next to the series folder (read only)
PLACES_ZIP = DL / 'natural_earth' / 'populated_places_simple' / 'ne_10m_populated_places_simple.zip'
PLACES_SHA = '2963ee08f7743f13f37d5243acd77a2f7a510e26a36c7e04b920f1b381f2b251'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(PLACES_ZIP) == PLACES_SHA
tiles = list(csv.DictReader(open(DL / 'copernicus_dem' / 'tiles.csv', newline='', encoding='utf-8'))); assert len(tiles) == 6
paths = []
for t in tiles:
    p = (ROOT.parent.parent / t['path']) if t['path'].startswith('05_sight') else ROOT / t['path']; assert sha(p) == t['sha256'], p; paths.append(p)
log = {'qgis': qgis_version(), 'frame_epsg32638': EXTENT, 'steps': []}
def step(name, alg, **params):
    t0 = time.time(); out = run_algorithm(alg, **params); log['steps'].append({'step': name, 'algorithm': alg, 'parameters': {k: (v if isinstance(v, (int, float, list)) else str(v)) for k, v in params.items()}, 'seconds': round(time.time() - t0, 1)}); print(f'{name}: {alg} ({time.time() - t0:.0f} s)', flush=True); return out
DATA.mkdir(exist_ok=True)
vrt = DATA / 'dem_tiles.vrt'
step('mosaic of the six tiles', 'gdal:buildvirtualraster', INPUT=[str(p) for p in paths], RESOLUTION=0, SEPARATE=0, PROJ_DIFFERENCE=0, ADD_ALPHA=0, OUTPUT=vrt)
dem = DATA / 'dem_utm38n_30m.tif'
step('warp to UTM 38N, 30 m', 'gdal:warpreproject', INPUT=vrt, SOURCE_CRS='EPSG:4326', TARGET_CRS=CRS, RESAMPLING=1, TARGET_RESOLUTION=30, DATA_TYPE=6, TARGET_EXTENT=f'{EXTENT} [{CRS}]', CREATION_OPTIONS='COMPRESS=DEFLATE|PREDICTOR=3|TILED=YES', OUTPUT=dem)
land = DATA / 'dem_land_utm38n_30m.tif'
step('sea to NoData', 'gdal:rastercalculator', INPUT_A=dem, BAND_A=1, FORMULA='"A*(A>0.5)-9999.0*(A<=0.5)"'.strip('"'), NO_DATA=-9999, RTYPE=5, CREATION_OPTIONS='COMPRESS=DEFLATE|PREDICTOR=3|TILED=YES', OUTPUT=land)
hill = DATA / 'hillshade_multidirectional.tif'
step('hillshade', 'gdal:hillshade', INPUT=land, BAND=1, Z_FACTOR=1.5, SCALE=1, AZIMUTH=315, ALTITUDE=45, COMPUTE_EDGES=1, ZEVENBERGEN=0, COMBINED=0, MULTIDIRECTIONAL=1, CREATION_OPTIONS='COMPRESS=DEFLATE|TILED=YES', OUTPUT=hill)
cont = DATA / 'contours_100m.gpkg'
if cont.exists(): cont.unlink()
step('contours every 100 m', 'gdal:contour', INPUT=land, BAND=1, INTERVAL=100, FIELD_NAME='ELEV', IGNORE_NODATA=0, NODATA=-9999, OUTPUT=cont)
tmp1, tmp2, roads = DATA / 'tmp_roads_main.gpkg', DATA / 'tmp_roads_utm.gpkg', DATA / 'roads_main.gpkg'
for p in (tmp1, tmp2, roads):
    if p.exists(): p.unlink()
step('trunk and primary roads', 'native:extractbyexpression', INPUT=ROADS, EXPRESSION="\"highway\" IN ('trunk','primary')", OUTPUT=tmp1)
step('roads to UTM 38N', 'native:reprojectlayer', INPUT=tmp1, TARGET_CRS=CRS, OUTPUT=tmp2)
step('roads in the frame', 'native:extractbyextent', INPUT=tmp2, EXTENT=f'{EXTENT} [{CRS}]', CLIP=0, OUTPUT=roads)
for p in (tmp1, tmp2): p.unlink()
places = DATA / 'places.gpkg'
if places.exists(): places.unlink()
r = subprocess.run(['/opt/homebrew/bin/ogr2ogr', '-f', 'GPKG', str(places), f'/vsizip/{PLACES_ZIP}/ne_10m_populated_places_simple.shp', '-t_srs', CRS, '-nln', 'places', '-select', 'name,adm0_a3,featurecla,pop_max,latitude,longitude',
                    '-where', "name IN ('Hargeisa','Berbera','Burco') AND adm0_a3 = 'SOL'"], capture_output=True, text=True, env=ENV); assert r.returncode == 0, r.stderr[:300]
log['places_ogr2ogr'] = 'ogr2ogr -f GPKG places.gpkg ne_10m_populated_places_simple.shp -t_srs EPSG:32638 -where "name IN (Hargeisa, Berbera, Burco) AND adm0_a3 = SOL"'
(DATA / 'process_log.json').write_text(json.dumps(log, indent=1, ensure_ascii=False) + '\n', encoding='utf-8'); print('done')
