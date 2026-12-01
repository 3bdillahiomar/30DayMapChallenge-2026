"""Day 9 (Urban-rural), another idea | Villages follow the road: cut the buildings and the roads of the corridor between Hargeisa and Berbera and measure how far each building is from a road.

Run from anywhere:   python -I prepare_data.py        (-I: the downloaded tiles are untrusted data, so Python ignores the current directory)

Inputs (read only; SHA-256 asserted for the two tiles):
  ../../06_vintage/Berbera_Plan_Package/downloads/google_open_buildings_163/163_buildings.csv.gz    Google Open Buildings v3, S2 level-4 tile 163 (lon 39.98 to 45.0 E): Hargeisa and the west of Berbera
  ../../06_vintage/Berbera_Plan_Package/downloads/google_open_buildings/3d9_buildings.csv.gz         tile 3d9 (lon 45.0 to 50.02 E): the east of Berbera (the city lies across the boundary at 45.0 E)
  ../../../som_roads/roads_lines.shp                                                                 OpenStreetMap roads of Somalia, an `oex` export of 2026-06-22 (ODbL 1.0); the folder is beside the project folder (override with the environment variable SOM_ROADS)
  ../City_Edge_Package/data/hargeisa.npz and berbera.npz                                             the two city centres and city footprints of the first version of the "Where does the city end?" map (EPSG:32638)
Uses ogr2ogr and gdaltransform from the GDAL command-line tools found on PATH (GDAL 3.13.1 was used). No network.

Method (all distances in metres, EPSG:32638):
  corridor    the rectangle whose long side joins the two city centres and whose half-width is 25 km (141.8 km long, 50 km wide, running north-east).
  excluded    the two cities: every building within the city-edge radius of its centre (the distance holding 99 in 100 of the city's buildings, as on the City Edge map) is left out of every share.
  buildings   Google's own latitude and longitude of each footprint, converted to EPSG:32638; a footprint repeated in the two tiles (same plus code) is kept once.
  roads       three groups of OSM highway values. 'main roads': trunk, primary, secondary, tertiary (and their links). 'roads': the main roads plus unclassified, track and road, the roads and tracks that join
              places. 'streets': residential, service and living_street, which are drawn inside villages and towns; they are NOT counted as roads in the headline numbers because mappers draw them where the
              buildings already are, which would put every building near a "road" by construction (the distances to all three groups are kept, so the effect can be seen). Paths, steps, footways, planned
              (construction, proposed) and other features are in none of the groups (their counts are in the log). Each line is cut into points 25 m apart; a building's distance is to the nearest such point
              (so it is right to within about 12 m).
  land        600,000 random points over the corridor outside the two cities give the share of the land within each distance of a road; they use the same distance rule as the buildings.
  Distances beyond 4 km are recorded as 4,000 m ("4 km or more").

Writes to data/: corridor.npz (building positions, areas, distances, road lines, land-sample distances and positions along and across the corridor, and the corridor geometry) and prepare_log.json.
"""
import gzip, hashlib, json, os, shutil, subprocess, tempfile, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
DL = PROJECT / '06_vintage' / 'Berbera_Plan_Package' / 'downloads'
TILES = {'163': (DL / 'google_open_buildings_163' / '163_buildings.csv.gz', '0b041be3fa35e973abc379336818e906028a3b4420003f7986f8de0be24e97bf'),
         '3d9': (DL / 'google_open_buildings' / '3d9_buildings.csv.gz', 'a7fbbbf0ffd1b18846e92372711397ad131af1a3f416bf2a9ac21774efaeb7c4')}
ROADS = Path(os.environ.get('SOM_ROADS', PROJECT.parent / 'som_roads' / 'roads_lines.shp'))
CE = ROOT.parent / 'City_Edge_Package' / 'data'
DATA = ROOT / 'data'
DATA.mkdir(exist_ok=True)
HALF_W, MARGIN, STEP, CELL, KMAX = 25000.0, 6000.0, 25.0, 1000.0, 4
N_LAND, SEED = 600000, 20261109
MAIN = {'trunk', 'trunk_link', 'primary', 'primary_link', 'secondary', 'secondary_link', 'tertiary', 'tertiary_link'}
LINK = {'unclassified', 'track', 'road'}
STREET = {'residential', 'service', 'living_street'}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def tool(name):
    p = shutil.which(name)
    assert p, f'{name} not found on PATH (GDAL command-line tools are needed)'
    return p


def run(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
    assert r.returncode == 0, f'{cmd[0]} failed: {r.stderr[:300]}'
    return r.stdout


def transform(xy, s, t):
    out = run([tool('gdaltransform'), '-s_srs', s, '-t_srs', t], input=''.join(f'{float(x)!r} {float(y)!r}\n' for x, y in xy))
    res = np.array([[float(v) for v in l.split()[:2]] for l in out.strip().splitlines()])
    assert len(res) == len(xy), 'gdaltransform did not return one result per point'
    return res


def nearest(px, py, rx, ry):
    """Distance from each query point to the nearest road point, exact up to KMAX * CELL; points with none that close get KMAX * CELL."""
    key = lambda x, y: (np.floor(x / CELL).astype(np.int64) + 1000) * 100000 + (np.floor(y / CELL).astype(np.int64) + 1000)
    rk = key(rx, ry); order = np.argsort(rk, kind='stable'); rk, rx, ry = rk[order], rx[order], ry[order]
    uk, start = np.unique(rk, return_index=True); end = np.append(start[1:], len(rk)); where = {int(k): (int(a), int(b)) for k, a, b in zip(uk, start, end)}
    qk = key(px, py); out = np.full(len(px), KMAX * CELL, np.float64); todo = np.ones(len(px), bool)
    qorder = np.argsort(qk, kind='stable'); qs = qk[qorder]; uq, qstart = np.unique(qs, return_index=True); qend = np.append(qstart[1:], len(qs))
    for k in range(1, KMAX + 1):
        for kk, a, b in zip(uq, qstart, qend):
            idx = qorder[a:b]; idx = idx[todo[idx]]
            if not len(idx):
                continue
            gx, gy = int(kk) // 100000, int(kk) % 100000
            parts = [where[(gx + dx) * 100000 + gy + dy] for dx in range(-k, k + 1) for dy in range(-k, k + 1) if (gx + dx) * 100000 + gy + dy in where]
            if not parts:
                continue
            cx = np.concatenate([rx[s:e] for s, e in parts]); cy = np.concatenate([ry[s:e] for s, e in parts])
            for c0 in range(0, len(idx), 2000):
                ii = idx[c0:c0 + 2000]
                d = np.sqrt(((px[ii, None] - cx[None, :]) ** 2 + (py[ii, None] - cy[None, :]) ** 2).min(1))
                ok = d <= k * CELL                                     # the searched square reaches at least k * CELL from every point in the central cell
                out[ii[ok]] = d[ok]; todo[ii[ok]] = False
    return out


t0 = time.time()
for name, (p, want) in TILES.items():
    assert sha(p) == want, f'tile {name} is not the file this package was built from'
roads_sha = sha(ROADS)
# ---- the two cities and the corridor
cities = {}
for name, f in (('Hargeisa', 'hargeisa.npz'), ('Berbera', 'berbera.npz')):
    z = np.load(CE / f)
    d = np.hypot(z['cx'] - z['centre'][0], z['cy'] - z['centre'][1])
    cities[name] = {'centre': z['centre'].astype(float), 'edge_m': float(np.quantile(d[z['city']], .99))}
A, B = cities['Hargeisa']['centre'], cities['Berbera']['centre']
L = float(np.hypot(*(B - A))); u = (B - A) / L; n = np.array([-u[1], u[0]])
corners = np.array([A - HALF_W * n, B - HALF_W * n, B + HALF_W * n, A + HALF_W * n])
big = np.array([A - (HALF_W + MARGIN) * n - MARGIN * u, B - (HALF_W + MARGIN) * n + MARGIN * u, B + (HALF_W + MARGIN) * n + MARGIN * u, A + (HALF_W + MARGIN) * n - MARGIN * u])
ll = transform(big, 'EPSG:32638', 'EPSG:4326')
LON0, LAT0, LON1, LAT1 = ll[:, 0].min(), ll[:, 1].min(), ll[:, 0].max(), ll[:, 1].max()
print(f'corridor {L / 1000:.1f} km long, {2 * HALF_W / 1000:.0f} km wide; lon/lat box {LON0:.3f} {LAT0:.3f} {LON1:.3f} {LAT1:.3f}')
# ---- buildings from the two tiles
rows, per_tile = [], {}
for name, (p, _) in TILES.items():
    kept = 0
    with gzip.open(p, 'rt', encoding='utf-8') as fh:
        assert next(fh).strip().split(',')[:4] == ['latitude', 'longitude', 'area_in_meters', 'confidence']
        for line in fh:
            i = line.index(',')
            lat = float(line[:i])
            if lat < LAT0 or lat > LAT1:
                continue
            j = line.index(',', i + 1)
            lon = float(line[i + 1:j])
            if lon < LON0 or lon > LON1:
                continue
            a, c = line[j + 1:].split(',', 2)[:2]
            rows.append((lon, lat, float(a), float(c), line.rsplit(',', 1)[1].strip(), name)); kept += 1
    per_tile[name] = kept
    print(f'tile {name}: {kept:,} footprints in the lon/lat box ({time.time() - t0:.0f} s)')
seen, keep = set(), []
for r in rows:
    if r[4] not in seen:
        seen.add(r[4]); keep.append(r)
repeated = len(rows) - len(keep)
lonlat = np.array([[r[0], r[1]] for r in keep]); utm = transform(lonlat, 'EPSG:4326', 'EPSG:32638')
bx, by = utm[:, 0], utm[:, 1]
rel = np.column_stack([bx - A[0], by - A[1]]); t = rel @ u; s = rel @ n
inside = (t >= 0) & (t <= L) & (np.abs(s) <= HALF_W)
bx, by, t, s = bx[inside], by[inside], t[inside], s[inside]
area = np.array([r[2] for r, k in zip(keep, inside) if k], np.float32); conf = np.array([r[3] for r, k in zip(keep, inside) if k], np.float32)
tile = np.array([r[5] for r, k in zip(keep, inside) if k])
in_city = (np.hypot(bx - A[0], by - A[1]) < cities['Hargeisa']['edge_m']) | (np.hypot(bx - B[0], by - B[1]) < cities['Berbera']['edge_m'])
print(f'{inside.sum():,} footprints in the corridor ({repeated} repeats dropped); {in_city.sum():,} inside the two cities; {(~in_city).sum():,} outside them')
# ---- roads
with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp) / 'roads.geojson'
    run([tool('ogr2ogr'), '-f', 'GeoJSON', out, ROADS, '-spat', LON0, LAT0, LON1, LAT1, '-t_srs', 'EPSG:32638', '-select', 'highway', '-lco', 'COORDINATE_PRECISION=1', '-lco', 'WRITE_BBOX=NO'])
    feats = json.load(open(out))['features']
classes, lines_xy, lines_cls = {}, [], []
for f in feats:
    hw = f['properties']['highway'] or ''
    classes[hw] = classes.get(hw, 0) + 1
    g = f['geometry']
    parts = [g['coordinates']] if g['type'] == 'LineString' else (g['coordinates'] if g['type'] == 'MultiLineString' else [])
    c = 0 if hw in MAIN else (1 if hw in LINK else (2 if hw in STREET else -1))
    if c < 0:
        continue
    for pl in parts:
        lines_xy.append(np.asarray(pl, float)); lines_cls.append(c)
print(f'{len(feats):,} OSM features in the box; {len(lines_xy):,} lines (main {sum(1 for c in lines_cls if c == 0):,}, other roads {sum(1 for c in lines_cls if c == 1):,}, streets {sum(1 for c in lines_cls if c == 2):,})')
pts = {0: [], 1: [], 2: []}
for xy, c in zip(lines_xy, lines_cls):
    seg = np.hypot(*np.diff(xy, axis=0).T); cum = np.concatenate([[0], np.cumsum(seg)])
    if cum[-1] == 0:
        pts[c].append(xy[:1]); continue
    k = np.arange(0, cum[-1] + STEP, STEP).clip(max=cum[-1])
    pts[c].append(np.column_stack([np.interp(k, cum, xy[:, 0]), np.interp(k, cum, xy[:, 1])]))
main_pts = np.concatenate(pts[0]); link_pts = np.concatenate(pts[0] + pts[1]); all_pts = np.concatenate(pts[0] + pts[1] + pts[2])
print(f'{len(main_pts):,} main-road points, {len(link_pts):,} road points and {len(all_pts):,} points with the streets, {STEP:.0f} m apart ({time.time() - t0:.0f} s)')
# ---- distances of the buildings and of the land
ob = ~in_city
d_main, d_link, d_all = (np.full(len(bx), np.nan, np.float32) for _ in range(3))
for arr, P in ((d_main, main_pts), (d_link, link_pts), (d_all, all_pts)):
    arr[ob] = nearest(bx[ob], by[ob], P[:, 0], P[:, 1])
rng = np.random.default_rng(SEED)
lx, ly, lt, ls = [], [], [], []
while sum(len(v) for v in lx) < N_LAND:
    tt, ss = rng.uniform(0, L, 400000), rng.uniform(-HALF_W, HALF_W, 400000)
    x, y = A[0] + tt * u[0] + ss * n[0], A[1] + tt * u[1] + ss * n[1]
    ok = (np.hypot(x - A[0], y - A[1]) >= cities['Hargeisa']['edge_m']) & (np.hypot(x - B[0], y - B[1]) >= cities['Berbera']['edge_m'])
    lx.append(x[ok]); ly.append(y[ok]); lt.append(tt[ok]); ls.append(ss[ok])
lx, ly, lt, ls = (np.concatenate(v)[:N_LAND] for v in (lx, ly, lt, ls))
l_main, l_link, l_all = (nearest(lx, ly, P[:, 0], P[:, 1]).astype(np.float32) for P in (main_pts, link_pts, all_pts))
print(f'distances done ({time.time() - t0:.0f} s)')
off = np.concatenate([[0], np.cumsum([len(l) for l in lines_xy])])
np.savez_compressed(DATA / 'corridor.npz', bx=bx.astype(np.float32), by=by.astype(np.float32), area=area, conf=conf, tile=tile, in_city=in_city, d_main=d_main, d_link=d_link, d_all=d_all, t=t.astype(np.float32), s=s.astype(np.float32),
                    land_d_main=l_main, land_d_link=l_link, land_d_all=l_all, land_t=lt.astype(np.float32), land_s=ls.astype(np.float32), road_xy=np.concatenate(lines_xy).astype(np.float32), road_off=off, road_cls=np.array(lines_cls, np.int8),
                    A=A, B=B, u=u, n=n, L=L, half_w=HALF_W, edge_a=cities['Hargeisa']['edge_m'], edge_b=cities['Berbera']['edge_m'], corners=corners)
log = {'tiles_sha256': {k: v[1] for k, v in TILES.items()}, 'roads_file': 'som_roads/roads_lines.shp (OSM export, oex, 2026-06-22)', 'roads_sha256': roads_sha,
       'corridor': {'length_m': round(L, 1), 'half_width_m': HALF_W, 'centre_hargeisa_e_n_m': [round(float(A[0]), 1), round(float(A[1]), 1)], 'centre_berbera_e_n_m': [round(float(B[0]), 1), round(float(B[1]), 1)],
                    'city_edge_radius_m': {k: round(v['edge_m'], 1) for k, v in cities.items()}, 'lonlat_box': [round(float(v), 4) for v in (LON0, LAT0, LON1, LAT1)]},
       'footprints_in_lonlat_box_by_tile': per_tile, 'repeated_plus_codes_dropped': repeated, 'footprints_in_corridor': int(inside.sum()), 'in_the_two_cities': int(in_city.sum()), 'outside_the_cities': int((~in_city).sum()),
       'osm_features_in_box': len(feats), 'highway_values_in_box': dict(sorted(classes.items(), key=lambda kv: -kv[1])), 'main_classes': sorted(MAIN), 'link_classes': sorted(LINK), 'street_classes': sorted(STREET),
       'road_lines': {'main': int(sum(1 for c in lines_cls if c == 0)), 'other_roads': int(sum(1 for c in lines_cls if c == 1)), 'streets': int(sum(1 for c in lines_cls if c == 2))}, 'road_points': {'main': int(len(main_pts)), 'roads': int(len(link_pts)), 'with_streets': int(len(all_pts))},
       'land_sample': N_LAND, 'seed': SEED, 'step_m': STEP, 'cell_m': CELL, 'max_distance_m': KMAX * CELL, 'seconds': round(time.time() - t0)}
(DATA / 'prepare_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps({k: log[k] for k in ('footprints_in_corridor', 'in_the_two_cities', 'outside_the_cities', 'road_lines')}))
