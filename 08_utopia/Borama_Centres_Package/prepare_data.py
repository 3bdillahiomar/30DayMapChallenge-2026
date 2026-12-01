"""Day 8 (Utopia) | Borama: cut the town's footprints out of the Google Open Buildings tile and find the town.

Run from anywhere:   python -I prepare_data.py        (-I: the downloaded tile is untrusted data, so Python ignores the current directory)

Input (read only): Google Open Buildings v3, S2 level-4 tile 163 (327.8 MB), the file downloaded for the Day 6 Berbera package:
  ../../06_vintage/Berbera_Plan_Package/downloads/google_open_buildings_163/163_buildings.csv.gz   (its SHA-256 is asserted below)
Uses the GDAL command-line tool ogr2ogr found on PATH (GDAL 3.13.1 was used). No network access.

Writes to data/:
  borama_buildings.geojson.gz   the footprints in a box around Borama (43.05 to 43.35 E, 9.80 to 10.05 N), EPSG:32638, coordinates rounded to 0.1 m
  town.npz                      which footprints form the town (the largest cluster of centres linked within 150 m) and its centre
  prepare_log.json              counts and checks
"""
import gzip, hashlib, json, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
TILE = ROOT.parent.parent / '06_vintage' / 'Berbera_Plan_Package' / 'downloads' / 'google_open_buildings_163' / '163_buildings.csv.gz'
TILE_SHA = '0b041be3fa35e973abc379336818e906028a3b4420003f7986f8de0be24e97bf'
DATA = ROOT / 'data'
DATA.mkdir(exist_ok=True)
EPSG = 32638
CUT_LONLAT = (43.05, 9.80, 43.35, 10.05)
TOWN_LINK_M = 150.0
assert TILE.exists(), f'missing {TILE}'
assert hashlib.sha256(TILE.read_bytes()).hexdigest() == TILE_SHA, 'the tile is not the file recorded in the Berbera package'
ogr2ogr = shutil.which('ogr2ogr'); assert ogr2ogr, 'ogr2ogr (GDAL) not found on PATH'
with tempfile.TemporaryDirectory() as tmp:
    gj = Path(tmp) / 'area.geojson'
    r = subprocess.run([ogr2ogr, '-f', 'GeoJSON', str(gj), f'/vsigzip/{TILE}', '-oo', 'GEOM_POSSIBLE_NAMES=geometry', '-oo', 'KEEP_GEOM_COLUMNS=NO', '-s_srs', 'EPSG:4326', '-t_srs', f'EPSG:{EPSG}',
                        '-spat', *map(str, CUT_LONLAT), '-select', 'area_in_meters,confidence,full_plus_code', '-lco', 'COORDINATE_PRECISION=1', '-lco', 'WRITE_BBOX=NO'],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[:300]
    feats = json.load(open(gj))['features']
n = len(feats)
codes = [f['properties']['full_plus_code'] for f in feats]
with gzip.GzipFile(DATA / 'borama_buildings.geojson.gz', 'wb', compresslevel=9, mtime=0) as fo:
    fo.write(json.dumps({'type': 'FeatureCollection', 'crs': {'type': 'name', 'properties': {'name': 'urn:ogc:def:crs:EPSG::32638'}}, 'features': feats}, separators=(',', ':')).encode('utf-8'))
cx, cy = np.empty(n), np.empty(n)
for i, f in enumerate(feats):
    g = f['geometry']
    ring = np.asarray((g['coordinates'] if g['type'] == 'Polygon' else g['coordinates'][0])[0], float)
    cx[i], cy[i] = (ring[:, 0].min() + ring[:, 0].max()) / 2, (ring[:, 1].min() + ring[:, 1].max()) / 2
par = np.arange(n)
def find(i):
    while par[i] != i:
        par[i] = par[par[i]]; i = par[i]
    return i
cells = {}
for i in range(n):
    cells.setdefault((int(cx[i] // TOWN_LINK_M), int(cy[i] // TOWN_LINK_M)), []).append(i)
for (gx, gy), idx in cells.items():
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for j in cells.get((gx + dx, gy + dy), ()):
                for i in idx:
                    if i < j and (cx[i] - cx[j]) ** 2 + (cy[i] - cy[j]) ** 2 < TOWN_LINK_M ** 2:
                        a, b = find(i), find(j)
                        if a != b:
                            par[a] = b
roots = np.array([find(i) for i in range(n)])
vals, counts = np.unique(roots, return_counts=True)
town = roots == vals[np.argmax(counts)]
TX, TY = float(np.median(cx[town])), float(np.median(cy[town]))
np.savez_compressed(DATA / 'town.npz', town=town, tx=TX, ty=TY)
lonlat = subprocess.run([shutil.which('gdaltransform'), '-s_srs', f'EPSG:{EPSG}', '-t_srs', 'EPSG:4326'], input=f'{TX} {TY}\n', capture_output=True, text=True).stdout.split()
log = dict(tile_sha256=TILE_SHA, cut_lonlat=CUT_LONLAT, footprints_in_cutout=n, repeated_plus_codes=len(codes) - len(set(codes)), town_footprints=int(town.sum()),
           next_largest_cluster=int(sorted(counts)[-2]), town_centre_e_n_m=[round(TX), round(TY)], town_centre_lon_lat=[round(float(lonlat[0]), 4), round(float(lonlat[1]), 4)],
           town_extent_e_m=[round(float(cx[town].min())), round(float(cx[town].max()))], town_extent_n_m=[round(float(cy[town].min())), round(float(cy[town].max()))],
           footprint_extent_e_m=[round(float(cx.min())), round(float(cx.max()))], footprint_extent_n_m=[round(float(cy.min())), round(float(cy.max()))])
(DATA / 'prepare_log.json').write_text(json.dumps(log, indent=2), encoding='utf-8')
print(json.dumps(log, indent=1))
