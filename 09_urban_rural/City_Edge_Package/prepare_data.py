"""Day 9 (Urban-rural), second map | Where does the city end? Cut Hargeisa, Borama and Berbera out of the Google Open Buildings tiles the same way.

Run from anywhere:   python -I prepare_data.py        (-I: the downloaded tiles are untrusted data, so Python ignores the current directory)

Inputs (read only, in the Day 6 Berbera package; their SHA-256 is asserted below):
  ../../06_vintage/Berbera_Plan_Package/downloads/google_open_buildings_163/163_buildings.csv.gz   Google Open Buildings v3, S2 level-4 tile 163 (327.8 MB)
  ../../06_vintage/Berbera_Plan_Package/downloads/google_open_buildings/3d9_buildings.csv.gz       tile 3d9 (47.7 MB)
  ../../06_vintage/Berbera_Plan_Package/downloads/google_tiles_index/tiles.geojson                 the tile index (used only to check which tiles cover each city)
Uses the GDAL command-line tools ogr2ogr and gdaltransform found on PATH (GDAL 3.13.1 was used). No network access.

Why the tiles and not the files of Days 3 to 8: the files were cut for other purposes (the Berbera cut-out reaches only about 7 km from the centre; the Hargeisa file may be clipped to
a boundary, which was not checked). To compare how far buildings extend, all three cities are cut the same way: a square of 28 km x 28 km (+-14 km) around a seed point in EPSG:32638.

For each city it writes to data/:
  <city>_buildings.geojson.gz   the footprints in the square, EPSG:32638, coordinates rounded to 0.1 m (area_in_meters, confidence, full_plus_code kept)
  <city>.npz                    cx, cy (centre of each footprint's bounding box), area, confidence, city (the largest group of centres linked within 150 m), city_l100 and city_l250 (the same
                                with 100 m and 250 m, only for a sensitivity test), centre (the median of the city's positions, from the 150 m group)
and prepare_log.json with counts and checks.
"""
import gzip, hashlib, json, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DL = ROOT.parents[1] / '06_vintage' / 'Berbera_Plan_Package' / 'downloads'
DATA = ROOT / 'data'
DATA.mkdir(exist_ok=True)
TILES = {'163': (DL / 'google_open_buildings_163' / '163_buildings.csv.gz', '0b041be3fa35e973abc379336818e906028a3b4420003f7986f8de0be24e97bf'),
         '3d9': (DL / 'google_open_buildings' / '3d9_buildings.csv.gz', 'a7fbbbf0ffd1b18846e92372711397ad131af1a3f416bf2a9ac21774efaeb7c4')}
INDEX = DL / 'google_tiles_index' / 'tiles.geojson'
INDEX_SHA = 'f63227f3da41a40381d16b5bf6a9a1101a3a462650a69ff3049c6d775e6f1e77'
SEEDS = {'Hargeisa': (397330.0, 1057526.0), 'Borama': (300975.0, 1099023.0), 'Berbera': (501440.0, 1153760.0)}     # E, N in EPSG:32638: the town centres found for Days 6, 8 and 8b
TILES_OF = {'Hargeisa': ['163'], 'Borama': ['163'], 'Berbera': ['163', '3d9']}                                     # found with the tile index; re-checked below
HALF_M = 14000.0                                                                                                   # the cut is a square of +-14 km around the seed
LINK_M = 150.0                                                                                                     # buildings closer than this are in the same cluster
LINK_TESTS = (100.0, 250.0)                                                                                        # other link distances, only to test how much the city edge depends on the 150 m
DLON, DLAT = 0.145, 0.14                                                                                           # half-size of each city's lon/lat box in degrees (15.9 km x 15.5 km)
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


for tid, (p, want) in TILES.items():
    assert sha(p) == want, f'tile {tid} is not the file this package was built from'
assert sha(INDEX) == INDEX_SHA
log = {'tiles_sha256': {k: v[1] for k, v in TILES.items()}, 'half_square_m': HALF_M, 'link_m': LINK_M, 'cities': {}}

# ---- 1. each city's lon/lat box and a check of the tiles that cover it
boxes = {}
for name, (e, n) in SEEDS.items():
    (lon, lat), = transform([(e, n)], 'EPSG:32638', 'EPSG:4326')
    boxes[name] = (lon - DLON, lat - DLAT, lon + DLON, lat + DLAT)
    corners = [(e + sx * HALF_M, n + sy * HALF_M) for sx in (-1, 1) for sy in (-1, 1)]
    for (clon, clat) in transform(corners, 'EPSG:32638', 'EPSG:4326'):
        assert boxes[name][0] <= clon <= boxes[name][2] and boxes[name][1] <= clat <= boxes[name][3], f'the +-14 km square of {name} leaves its lon/lat box'
    ids = sorted(l.strip('"') for l in run([tool('ogr2ogr'), '-f', 'CSV', '/vsistdout/', INDEX, '-spat', *boxes[name], '-select', 'tile_id']).splitlines()[1:])
    assert ids == sorted(TILES_OF[name]), f'{name}: the tile index says {ids}'
    log['cities'][name] = {'seed_e_n_m': [e, n], 'seed_lon_lat': [round(lon, 5), round(lat, 5)], 'lonlat_box': [round(v, 4) for v in boxes[name]], 'tiles_covering_box': ids}

# ---- 2. one pass over each tile, with the union of the boxes that need it
feats_by_tile = {}
with tempfile.TemporaryDirectory() as tmp:
    for tid, (src, _) in TILES.items():
        bs = [boxes[c] for c, t in TILES_OF.items() if tid in t]
        union = (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))
        out = Path(tmp) / f'{tid}.geojson'
        run([tool('ogr2ogr'), '-f', 'GeoJSON', out, f'/vsigzip/{src}', '-oo', 'GEOM_POSSIBLE_NAMES=geometry', '-oo', 'KEEP_GEOM_COLUMNS=NO', '-s_srs', 'EPSG:4326', '-t_srs', 'EPSG:32638',
             '-spat', *union, '-select', 'area_in_meters,confidence,full_plus_code', '-lco', 'COORDINATE_PRECISION=1', '-lco', 'WRITE_BBOX=NO'])
        feats_by_tile[tid] = json.load(open(out))['features']
        print(f'tile {tid}: {len(feats_by_tile[tid]):,} footprints in the union box {[round(v, 3) for v in union]}')
        log[f'tile_{tid}_union_box'] = [round(v, 4) for v in union]
        log[f'tile_{tid}_footprints_in_union_box'] = len(feats_by_tile[tid])


def centre_of(f):
    g = f['geometry']
    r = np.asarray((g['coordinates'] if g['type'] == 'Polygon' else g['coordinates'][0])[0], float)
    return (r[:, 0].min() + r[:, 0].max()) / 2, (r[:, 1].min() + r[:, 1].max()) / 2


def largest_cluster(cx, cy, link=None):
    link = LINK_M if link is None else link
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


# ---- 3. per city: select the square, find the city and its centre
for name, (se, sn) in SEEDS.items():
    feats, from_tile = [], {}
    for tid in TILES_OF[name]:
        pos = [centre_of(f) for f in feats_by_tile[tid]]
        sel = [f for f, (x, y) in zip(feats_by_tile[tid], pos) if abs(x - se) <= HALF_M and abs(y - sn) <= HALF_M]
        from_tile[tid] = len(sel); feats += sel
    codes = [f['properties']['full_plus_code'] for f in feats]
    repeated = len(codes) - len(set(codes))
    if repeated:                                                       # a footprint on a tile edge could be in both tiles: keep the first
        seen, keep = set(), []
        for f in feats:
            c = f['properties']['full_plus_code']
            if c not in seen:
                seen.add(c); keep.append(f)
        feats = keep
    n = len(feats)
    pos = np.array([centre_of(f) for f in feats]); cx, cy = pos[:, 0], pos[:, 1]
    city, nxt = largest_cluster(cx, cy)
    tests = {int(l): largest_cluster(cx, cy, l)[0] for l in LINK_TESTS}
    centre = np.array([np.median(cx[city]), np.median(cy[city])])
    shift = centre - np.array([se, sn])
    assert np.abs(shift).max() <= 2000.0, f'{name}: the centre moved {shift} from the seed, the 12 km disc would leave the square'
    (clon, clat), = transform([tuple(centre)], 'EPSG:32638', 'EPSG:4326')
    assert abs(clon - log['cities'][name]['seed_lon_lat'][0]) < 0.05 and abs(clat - log['cities'][name]['seed_lon_lat'][1]) < 0.05, 'the centre and its seed must be close'
    area = np.array([f['properties']['area_in_meters'] for f in feats], dtype=np.float32)
    conf = np.array([f['properties']['confidence'] for f in feats], dtype=np.float32)
    gj = {'type': 'FeatureCollection', 'crs': {'type': 'name', 'properties': {'name': 'urn:ogc:def:crs:EPSG::32638'}}, 'features': feats}
    with gzip.GzipFile(DATA / f'{name.lower()}_buildings.geojson.gz', 'wb', compresslevel=9, mtime=0) as fo:
        fo.write(json.dumps(gj, separators=(',', ':')).encode('utf-8'))
    np.savez_compressed(DATA / f'{name.lower()}.npz', cx=cx, cy=cy, area=area, conf=conf, city=city, city_l100=tests[100], city_l250=tests[250], centre=centre)
    log['cities'][name].update(footprints_in_square=n, from_tile=from_tile, repeated_plus_codes=repeated, city_footprints=int(city.sum()), city_footprints_link_100_m=int(tests[100].sum()), city_footprints_link_250_m=int(tests[250].sum()), next_largest_cluster=nxt,
                               outside_the_city=int((~city).sum()), centre_e_n_m=[round(float(centre[0])), round(float(centre[1]))], centre_lon_lat=[round(clon, 5), round(clat, 5)],
                               shift_from_seed_m=[round(float(shift[0])), round(float(shift[1]))], footprint_extent_e_m=[round(float(cx.min())), round(float(cx.max()))],
                               footprint_extent_n_m=[round(float(cy.min())), round(float(cy.max()))])
    print(f"{name}: {n:,} footprints in the square (tiles {from_tile}, repeated plus codes {repeated}); city {int(city.sum()):,}, next cluster {nxt:,}; centre E {centre[0]:.0f} N {centre[1]:.0f} (seed shifted {shift.round()})")
log['earlier_packages_for_comparison'] = {'Hargeisa': {'footprints': 190035, 'city': 177316, 'note': 'Day 3 file, source file and cut not re-derived here'}, 'Borama': {'footprints': 42388, 'city': 30145},
                                          'Berbera': {'footprints': 18006, 'city': 15185}}
(DATA / 'prepare_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
