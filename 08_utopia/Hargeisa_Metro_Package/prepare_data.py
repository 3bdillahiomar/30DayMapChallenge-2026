"""Day 8 (Utopia) | A metro for Hargeisa: copy the footprints from the Day 3 package, find the city, and place Berbera.

Run from anywhere:   python -I prepare_data.py
Input (read only): ../../03_polygons/Hargeisa_Buildings_Package/data/hargeisa_buildings.geojson.gz (the 190,035 Google Open Buildings footprints of Days 3 to 5, EPSG:32638;
its SHA-256 is asserted below). Uses gdaltransform from the GDAL command-line tools to put Berbera's piers in UTM 38N. No network access.
Writes to data/: hargeisa_buildings.geojson.gz (a copy), city.npz (which footprints form the city: the largest cluster of centres linked within 150 m, and its centres),
prepare_log.json.
"""
import gzip, hashlib, json, shutil, subprocess
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
SRC = ROOT.parent.parent / '03_polygons' / 'Hargeisa_Buildings_Package' / 'data' / 'hargeisa_buildings.geojson.gz'
SRC_SHA = '46df0e487e8481c5d9d5dd95827b2d3467684245d186eb58f38856e1fb2a2359'
DATA = ROOT / 'data'
DATA.mkdir(exist_ok=True)
CITY_LINK_M = 150.0
BERBERA_LON_LAT = (44.9694, 10.4255)                              # the centre of Berbera's OpenStreetMap piers (Day 7, Berbera_Sea_Package)
assert hashlib.sha256(SRC.read_bytes()).hexdigest() == SRC_SHA, 'the footprint file is not the Day 3 file'
shutil.copyfile(SRC, DATA / 'hargeisa_buildings.geojson.gz')
feats = json.load(gzip.open(DATA / 'hargeisa_buildings.geojson.gz', 'rt', encoding='utf-8'))['features']
n = len(feats); assert n == 190035
cx, cy = np.empty(n), np.empty(n)
for i, f in enumerate(feats):
    g = f['geometry']
    r = np.asarray((g['coordinates'] if g['type'] == 'Polygon' else g['coordinates'][0])[0], float)
    cx[i], cy[i] = (r[:, 0].min() + r[:, 0].max()) / 2, (r[:, 1].min() + r[:, 1].max()) / 2
par = np.arange(n)
def find(i):
    while par[i] != i:
        par[i] = par[par[i]]; i = par[i]
    return i
cells = {}
for i in range(n):
    cells.setdefault((int(cx[i] // CITY_LINK_M), int(cy[i] // CITY_LINK_M)), []).append(i)
for (gx, gy), idx in cells.items():
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for j in cells.get((gx + dx, gy + dy), ()):
                for i in idx:
                    if i < j and (cx[i] - cx[j]) ** 2 + (cy[i] - cy[j]) ** 2 < CITY_LINK_M ** 2:
                        a, b = find(i), find(j)
                        if a != b:
                            par[a] = b
roots = np.array([find(i) for i in range(n)])
vals, counts = np.unique(roots, return_counts=True)
city = roots == vals[np.argmax(counts)]
bx, by = map(float, subprocess.run([shutil.which('gdaltransform'), '-s_srs', 'EPSG:4326', '-t_srs', 'EPSG:32638'], input=f'{BERBERA_LON_LAT[0]} {BERBERA_LON_LAT[1]}\n',
                                   capture_output=True, text=True).stdout.split()[:2])
np.savez_compressed(DATA / 'city.npz', city=city, cx=cx, cy=cy, berbera=np.array([bx, by]))
log = dict(source_sha256=SRC_SHA, footprints=n, city_footprints=int(city.sum()), next_largest_cluster=int(sorted(counts)[-2]), outside_the_city=int((~city).sum()),
           city_extent_e_m=[round(float(cx[city].min())), round(float(cx[city].max()))], city_extent_n_m=[round(float(cy[city].min())), round(float(cy[city].max()))],
           city_median_e_n_m=[round(float(np.median(cx[city]))), round(float(np.median(cy[city])))], berbera_lon_lat=BERBERA_LON_LAT, berbera_e_n_m=[round(bx), round(by)])
(DATA / 'prepare_log.json').write_text(json.dumps(log, indent=2), encoding='utf-8')
print(json.dumps(log, indent=1))
