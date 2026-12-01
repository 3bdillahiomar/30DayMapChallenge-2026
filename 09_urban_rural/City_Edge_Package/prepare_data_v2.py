"""Day 9 (Urban-rural), second map, version 2 | Where does the city end? Add Burco (Burao) to the three cut-outs; Berbera is replaced by Burco in version 2.

Run from anywhere:   python -I prepare_data_v2.py        (-I: the downloaded tile is untrusted data, so Python ignores the current directory)

Same rule as prepare_data.py (version 1, left unchanged): a square of +-14 km around a seed point in EPSG:32638, cut from the raw Google Open Buildings tile; each building is placed at the centre
of its footprint's bounding box; the city is the largest group of positions linked within 150 m; the centre is the median position of that group (100 m and 250 m links only as a sensitivity test).
The seed point for Burco is not taken from memory: it is the vertex mean of the 'Burao' urban-centre polygon of the GHSL layer used for the first Day 9 map
(../Built_Land_Package/data/urban_centres_mollweide.geojson), converted to EPSG:32638 and rounded to 10 m. It only fixes where the square is cut; the centre used on the map comes from the footprints.

Input (read only; SHA-256 asserted): ../../06_vintage/Berbera_Plan_Package/downloads/google_open_buildings/3d9_buildings.csv.gz (tile 3d9) and the tile index beside it. Uses ogr2ogr and gdaltransform. No network.
Writes to data/: burao_buildings.geojson.gz, burao.npz (same arrays as the other cities) and prepare_log_v2.json. The files of version 1 are not touched.
"""
import gzip, hashlib, json, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DL = ROOT.parents[1] / '06_vintage' / 'Berbera_Plan_Package' / 'downloads'
TILE = DL / 'google_open_buildings' / '3d9_buildings.csv.gz'
TILE_SHA = 'a7fbbbf0ffd1b18846e92372711397ad131af1a3f416bf2a9ac21774efaeb7c4'
INDEX = DL / 'google_tiles_index' / 'tiles.geojson'
INDEX_SHA = 'f63227f3da41a40381d16b5bf6a9a1101a3a462650a69ff3049c6d775e6f1e77'
UC = ROOT.parent / 'Built_Land_Package' / 'data' / 'urban_centres_mollweide.geojson'
DATA = ROOT / 'data'
HALF_M, LINK_M, LINK_TESTS, DLON, DLAT = 14000.0, 150.0, (100.0, 250.0), 0.145, 0.14
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def run(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
    assert r.returncode == 0, f'{cmd[0]} failed: {r.stderr[:300]}'
    return r.stdout


def tool(name):
    p = shutil.which(name)
    assert p, f'{name} not found on PATH (GDAL command-line tools are needed)'
    return p


def transform(points, s, t):
    out = run([tool('gdaltransform'), '-s_srs', s, '-t_srs', t], input=''.join(f'{float(x)!r} {float(y)!r}\n' for x, y in points))
    res = [tuple(map(float, line.split()[:2])) for line in out.strip().splitlines()]
    assert len(res) == len(points), 'gdaltransform did not return one result per point'
    return res


def centre_of(f):
    g = f['geometry']
    r = np.asarray((g['coordinates'] if g['type'] == 'Polygon' else g['coordinates'][0])[0], float)
    return (r[:, 0].min() + r[:, 0].max()) / 2, (r[:, 1].min() + r[:, 1].max()) / 2


def largest_cluster(cx, cy, link):
    n = len(cx); par = np.arange(n)
    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]; i = par[i]
        return i
    cells = {}
    for i in range(n):
        cells.setdefault((int(cx[i] // link), int(cy[i] // link)), []).append(i)
    for (gx, gy), idx in cells.items():
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j in cells.get((gx + dx, gy + dy), ()):
                    for i in idx:
                        if i < j and (cx[i] - cx[j]) ** 2 + (cy[i] - cy[j]) ** 2 < link ** 2:
                            a, b = find(i), find(j)
                            if a != b:
                                par[a] = b
    roots = np.array([find(i) for i in range(n)])
    vals, counts = np.unique(roots, return_counts=True)
    return roots == vals[np.argmax(counts)], int(sorted(counts)[-2]) if len(counts) > 1 else 0


assert sha(TILE) == TILE_SHA and sha(INDEX) == INDEX_SHA, 'the tile or its index is not the file this package was built from'
# ---- seed from the GHSL polygon
feat = [f for f in json.loads(UC.read_text(encoding='utf-8'))['features'] if f['properties']['gc_ucn_mai'] == 'Burao']
assert len(feat) == 1
g = feat[0]['geometry']
ring = np.array(g['coordinates'][0] if g['type'] == 'Polygon' else g['coordinates'][0][0])
(lon0, lat0), = transform([tuple(ring.mean(0))], 'ESRI:54009', 'EPSG:4326')
(se, sn), = transform([(lon0, lat0)], 'EPSG:4326', 'EPSG:32638')
se, sn = round(se, -1), round(sn, -1)
(lon, lat), = transform([(se, sn)], 'EPSG:32638', 'EPSG:4326')
assert 42.0 < lon < 48.0, 'the city must lie in UTM zone 38'
box = (lon - DLON, lat - DLAT, lon + DLON, lat + DLAT)
for (clon, clat) in transform([(se + sx * HALF_M, sn + sy * HALF_M) for sx in (-1, 1) for sy in (-1, 1)], 'EPSG:32638', 'EPSG:4326'):
    assert box[0] <= clon <= box[2] and box[1] <= clat <= box[3], 'the +-14 km square leaves its lon/lat box'
ids = sorted(l.strip('"') for l in run([tool('ogr2ogr'), '-f', 'CSV', '/vsistdout/', INDEX, '-spat', *box, '-select', 'tile_id']).splitlines()[1:])
assert ids == ['3d9'], f'the tile index says {ids}'
# ---- cut, select, cluster
with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp) / '3d9.geojson'
    run([tool('ogr2ogr'), '-f', 'GeoJSON', out, f'/vsigzip/{TILE}', '-oo', 'GEOM_POSSIBLE_NAMES=geometry', '-oo', 'KEEP_GEOM_COLUMNS=NO', '-s_srs', 'EPSG:4326', '-t_srs', 'EPSG:32638',
         '-spat', *box, '-select', 'area_in_meters,confidence,full_plus_code', '-lco', 'COORDINATE_PRECISION=1', '-lco', 'WRITE_BBOX=NO'])
    feats_all = json.load(open(out))['features']
pos = [centre_of(f) for f in feats_all]
feats = [f for f, (x, y) in zip(feats_all, pos) if abs(x - se) <= HALF_M and abs(y - sn) <= HALF_M]
codes = [f['properties']['full_plus_code'] for f in feats]
repeated = len(codes) - len(set(codes))
if repeated:
    seen, keep = set(), []
    for f in feats:
        c = f['properties']['full_plus_code']
        if c not in seen:
            seen.add(c); keep.append(f)
    feats = keep
n = len(feats)
p = np.array([centre_of(f) for f in feats]); cx, cy = p[:, 0], p[:, 1]
city, nxt = largest_cluster(cx, cy, LINK_M)
tests = {int(l): largest_cluster(cx, cy, l)[0] for l in LINK_TESTS}
centre = np.array([np.median(cx[city]), np.median(cy[city])])
shift = centre - np.array([se, sn])
assert np.abs(shift).max() <= 2000.0, f'the centre moved {shift} from the seed: the 12 km circle would leave the square'
(clon, clat), = transform([tuple(centre)], 'EPSG:32638', 'EPSG:4326')
assert abs(clon - lon) < 0.05 and abs(clat - lat) < 0.05
area = np.array([f['properties']['area_in_meters'] for f in feats], dtype=np.float32)
conf = np.array([f['properties']['confidence'] for f in feats], dtype=np.float32)
gj = {'type': 'FeatureCollection', 'crs': {'type': 'name', 'properties': {'name': 'urn:ogc:def:crs:EPSG::32638'}}, 'features': feats}
with gzip.GzipFile(DATA / 'burao_buildings.geojson.gz', 'wb', compresslevel=9, mtime=0) as fo:
    fo.write(json.dumps(gj, separators=(',', ':')).encode('utf-8'))
np.savez_compressed(DATA / 'burao.npz', cx=cx, cy=cy, area=area, conf=conf, city=city, city_l100=tests[100], city_l250=tests[250], centre=centre)
log = {'tile_sha256': {'3d9': TILE_SHA}, 'half_square_m': HALF_M, 'link_m': LINK_M, 'city': 'Burao (shown as Burco on the map)',
       'seed_from': 'vertex mean of the GHSL polygon Burao in ../Built_Land_Package/data/urban_centres_mollweide.geojson, rounded to 10 m', 'seed_e_n_m': [se, sn], 'seed_lon_lat': [round(lon, 5), round(lat, 5)],
       'lonlat_box': [round(v, 4) for v in box], 'tiles_covering_box': ids, 'footprints_in_box': len(feats_all), 'footprints_in_square': n, 'repeated_plus_codes': repeated,
       'city_footprints': int(city.sum()), 'city_footprints_link_100_m': int(tests[100].sum()), 'city_footprints_link_250_m': int(tests[250].sum()), 'next_largest_cluster': nxt,
       'outside_the_city': int((~city).sum()), 'centre_e_n_m': [round(float(centre[0])), round(float(centre[1]))], 'centre_lon_lat': [round(clon, 5), round(clat, 5)],
       'shift_from_seed_m': [round(float(shift[0])), round(float(shift[1]))], 'footprint_extent_e_m': [round(float(cx.min())), round(float(cx.max()))],
       'footprint_extent_n_m': [round(float(cy.min())), round(float(cy.max()))]}
(DATA / 'prepare_log_v2.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps(log, indent=1))
